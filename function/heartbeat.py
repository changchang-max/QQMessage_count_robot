import asyncio
import threading
import time
from enum import Enum
from typing import Callable, Optional
from .logger import get_logger

logger = get_logger()


class HeartbeatState(Enum):
    MONITORING = "MONITORING"
    ALERTING = "ALERTING"


class HeartbeatMonitor:
    """
    独立线程心跳监控器
    
    运行在独立线程中，确保不会被主线程的大模型调用阻塞
    """
    def __init__(self, interval: Optional[int] = None, reply_timeout: Optional[int] = None):
        try:
            import config
            self._interval = interval or getattr(config, "HEARTBEAT_INTERVAL", 300)
            self._reply_timeout = reply_timeout or getattr(config, "HEARTBEAT_REPLY_TIMEOUT", 120)
        except (ImportError, AttributeError):
            self._interval = interval or 300
            self._reply_timeout = reply_timeout or 120

        self._state = HeartbeatState.MONITORING
        self._running = False
        self._thread = None
        
        # 使用线程锁保护共享状态
        self._lock = threading.Lock()

        self.on_send_alert: Optional[Callable[[], Optional[tuple[int, int, str]]]] = None
        self.on_send_email: Optional[Callable[[], None]] = None

        self._alert_group_id = None
        self._alert_target_qq = None
        self._elapsed = 0
        self._email_sent_for_current_alert = False
        
        # 记录最后一次通知的时间戳（用于日志去重）
        self._last_log_time = 0

    @property
    def state(self) -> str:
        with self._lock:
            return self._state.value

    def notify(self):
        """通知心跳：收到消息"""
        with self._lock:
            if self._state == HeartbeatState.MONITORING:
                self._elapsed = 0
                # 避免频繁日志
                current_time = time.time()
                if current_time - self._last_log_time > 10:  # 每10秒最多记录一次
                    logger.info(f"心跳: 收到消息，重置静默计时器 [state={self._state.value}]")
                    self._last_log_time = current_time
            elif self._state == HeartbeatState.ALERTING:
                logger.info("心跳: 恢复 MONITORING (收到消息)")
                self._reset_to_monitoring()

    def notify_reply(self, group_id: int, user_id: int):
        """通知心跳：收到指定用户的回复"""
        with self._lock:
            if self._state == HeartbeatState.ALERTING:
                if group_id == self._alert_group_id and user_id == self._alert_target_qq:
                    logger.info(f"心跳: 收到目标回复 群:{group_id} QQ:{user_id}，恢复 MONITORING")
                    self._reset_to_monitoring()
                else:
                    logger.info(f"心跳: 忽略非目标回复 群:{group_id} QQ:{user_id} [state={self._state.value}]")

    def _reset_to_monitoring(self):
        """重置为监控状态（需要持有锁）"""
        self._state = HeartbeatState.MONITORING
        self._elapsed = 0
        self._alert_group_id = None
        self._alert_target_qq = None
        self._email_sent_for_current_alert = False

    async def start(self):
        """启动心跳监控（兼容async接口）"""
        self.start_sync()

    def start_sync(self):
        """启动心跳监控（同步方法）"""
        if self._running:
            logger.warning("心跳监控已在运行，跳过启动")
            return
        
        self._running = True
        self._thread = threading.Thread(target=self._run_thread, daemon=True, name="HeartbeatMonitor")
        self._thread.start()
        logger.info(f"心跳监控已启动 (独立线程) [interval={self._interval}s, reply_timeout={self._reply_timeout}s]")

    async def stop(self):
        """停止心跳监控（兼容async接口）"""
        self.stop_sync()

    def stop_sync(self):
        """停止心跳监控（同步方法）"""
        if not self._running:
            return
        
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2)
        logger.info("心跳监控已停止")

    def _run_thread(self):
        """
        独立线程运行的心跳监控循环
        
        关键改进：
        1. 使用独立线程，不依赖asyncio事件循环
        2. 使用threading.Lock保护共享状态
        3. 邮件发送在独立线程中执行，不会被主线程阻塞
        """
        logger.info("心跳监控线程已启动")
        
        while self._running:
            time.sleep(1)
            
            with self._lock:
                self._elapsed += 1
                current_state = self._state
                current_elapsed = self._elapsed

            if current_state == HeartbeatState.MONITORING:
                if current_elapsed >= self._interval:
                    logger.warning(f"心跳: 静默 {self._interval}s，触发告警")
                    
                    try:
                        alert_cb = self.on_send_alert
                        if alert_cb:
                            # 调用告警回调（这会在主线程的事件循环中执行）
                            result = alert_cb()
                            
                            if result and len(result) == 3:
                                with self._lock:
                                    self._alert_group_id, self._alert_target_qq, _ = result
                                    self._state = HeartbeatState.ALERTING
                                    self._elapsed = 0
                                    self._email_sent_for_current_alert = False
                                
                                logger.info(f"心跳: MONITORING -> ALERTING (等待回复 群:{self._alert_group_id} QQ:{self._alert_target_qq})")
                                continue
                    except Exception as e:
                        logger.error(f"心跳: on_send_alert 回调异常: {e}")
                        import traceback
                        traceback.print_exc()
                    
                    with self._lock:
                        self._elapsed = 0

            elif current_state == HeartbeatState.ALERTING:
                with self._lock:
                    email_sent = self._email_sent_for_current_alert
                
                if current_elapsed >= self._reply_timeout and not email_sent:
                    logger.warning(f"心跳: 回复超时 {self._reply_timeout}s，发送邮件告警")
                    
                    # 在独立线程中发送邮件，不会被主线程阻塞
                    try:
                        email_cb = self.on_send_email
                        if email_cb:
                            logger.info("心跳: 开始发送邮件...")
                            email_cb()
                            logger.info("心跳: 邮件发送完成")
                        else:
                            logger.warning("心跳: on_send_email 回调未设置")
                    except Exception as e:
                        logger.error(f"心跳: on_send_email 回调异常: {e}")
                        import traceback
                        traceback.print_exc()
                    
                    with self._lock:
                        self._email_sent_for_current_alert = True
                    
                    logger.info("心跳: 邮件已发送标记，等待目标用户回复...")
        
        logger.info("心跳监控线程已退出")
