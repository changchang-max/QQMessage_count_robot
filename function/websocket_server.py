import asyncio
import websockets
import json
import os
import sys
from datetime import datetime
from .heartbeat import HeartbeatMonitor
from .email_sender import send_email
from .logger import get_logger
from .chat_manager import ChatManager
from .message_streamer import MessageStreamer
from .friend_request_handler import FriendRequestHandler
from .message_batcher import MessageBatcher

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import config
    HAS_CONFIG = True
except ImportError:
    HAS_CONFIG = False

class WebSocketServer:
    def __init__(self, host: str = None, port: int = None, token: str = None,
                 use_session_mode: bool = True):
        # 使用配置文件或默认值
        if HAS_CONFIG:
            self.host = host or config.WS_HOST
            self.port = port or config.WS_PORT
            self.token = token or config.WS_TOKEN
        else:
            self.host = host or "0.0.0.0"
            self.port = port or 9001
            self.token = token or "napcat_token_070421"
        
        self.use_session_mode = use_session_mode
        self.heartbeat = HeartbeatMonitor()
        self.heartbeat.on_send_alert = self._heartbeat_send_alert
        self.heartbeat.on_send_email = self._heartbeat_send_email
        self._current_websocket = None
        self.logger = get_logger()
        
        # 初始化消息批处理器
        batch_wait_time = config.MESSAGE_BATCH_WAIT_TIME if HAS_CONFIG else 3.0
        self.message_batcher = MessageBatcher(batch_wait_time)
        self.message_batcher.on_batch_ready = self._handle_message_batch
        self.logger.info(f"消息批处理器初始化完成 (等待时间: {batch_wait_time}秒)")
        
        # 初始化消息流式输出器
        self.message_streamer = MessageStreamer(self.logger)
        
        # 初始化好友请求处理器
        try:
            auto_accept = config.AUTO_ACCEPT_FRIEND if HAS_CONFIG else True
            blacklist = config.FRIEND_BLACKLIST if HAS_CONFIG else []
            whitelist = config.FRIEND_WHITELIST if HAS_CONFIG else []
            reject_message = config.FRIEND_REJECT_MESSAGE if HAS_CONFIG else ""
            
            self.friend_request_handler = FriendRequestHandler(
                auto_accept=auto_accept,
                blacklist=blacklist,
                whitelist=whitelist,
                reject_message=reject_message
            )
            print("[WebSocketServer] 好友请求处理器初始化成功 [OK]")
            self.logger.info(f"好友请求处理器初始化成功 (自动通过: {auto_accept})")
        except Exception as e:
            print(f"[WebSocketServer] 好友请求处理器初始化失败 [ERROR]: {type(e).__name__}: {e}")
            self.logger.error(f"好友请求处理器初始化失败: {e}")
            self.friend_request_handler = None
        
        # 初始化聊天管理器
        try:
            print("[WebSocketServer] 开始初始化ChatManager...")
            self.chat_manager = ChatManager(use_session_mode=self.use_session_mode)
            # 连接心跳重置回调
            self.chat_manager.on_heartbeat_reset = self.heartbeat.notify
            mode_str = "会话模式（独立线程）" if self.use_session_mode else "传统模式"
            print(f"[WebSocketServer] ChatManager初始化成功 [OK] [{mode_str}]")
            self.logger.info(f"ChatManager初始化成功 [{mode_str}]")
        except Exception as e:
            print(f"[WebSocketServer] ChatManager初始化失败 [ERROR]: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            self.logger.error(f"ChatManager初始化失败: {e}")
            self.chat_manager = None
    
    async def handler(self, websocket):
        """WebSocket连接处理器"""
        # 获取请求头
        auth = websocket.request.headers.get("Authorization")
        
        # 校验 token
        if auth != f"Bearer {self.token}":
            self.logger.warning(f"Token验证失败: {auth}")
            await websocket.close()
            return
        
        self.logger.info("NapCat WebSocket连接已建立")
        self._current_websocket = websocket
        
        try:
            async for message in websocket:
                await self._process_message(websocket, message)
                
        except websockets.ConnectionClosed:
            self.logger.info("WebSocket连接已关闭")
        except Exception as e:
            self.logger.error(f"WebSocket处理异常: {e}")
    
    async def _process_message(self, websocket, message):
        """处理接收到的消息"""
        try:
            # 解析消息
            message_data = json.loads(message)
            
            # 调试打印：收到原始消息
            print(f"[_process_message] 收到消息: {message_data}")
            
            # 获取post_type判断消息类型
            post_type = message_data.get("post_type")
            msg_type = message_data.get("message_type")
            
            print(f"[_process_message] post_type: {post_type}, message_type: {msg_type}")
            
            self.logger.debug("收到消息", {"post_type": post_type, "msg_type": msg_type})

            # 通知心跳 - 收到任何消息都重置计时器
            if "user_id" in message_data or "group_id" in message_data:
                self.heartbeat.notify()

            # 处理好友申请事件
            if post_type == "request" and message_data.get("request_type") == "friend":
                print(f"[_process_message] 识别为好友申请")
                await self._handle_friend_request(websocket, message_data)
                return
            
            # 处理私聊文本消息 - 新增聊天功能
            if msg_type == "private":
                print(f"[_process_message] 识别为私聊消息")
                
                if self.chat_manager is None:
                    print(f"[_process_message] ERROR: chat_manager is None")
                    self.logger.error("chat_manager未初始化")
                else:
                    print(f"[_process_message] chat_manager已初始化，准备处理私聊")
                    await self._handle_private_chat(websocket, message_data)
            else:
                print(f"[_process_message] 非私聊消息，跳过处理 (类型: {msg_type})")

        except json.JSONDecodeError as e:
            print(f"[_process_message] JSON解析错误: {e}")
            self.logger.error(f"JSON解析错误: {e}", {"raw_message": message[:200]})
        except Exception as e:
            print(f"[_process_message] 异常: {e}")
            self.logger.error(f"处理消息时出错: {e}")
    
    async def _handle_private_chat(self, websocket, message_data):
        """处理私聊消息 - 添加到批处理器"""
        try:
            user_qq = message_data.get("user_id")
            if not user_qq:
                return
            
            # 提取文本内容
            text_content = self._extract_text_message(message_data)
            if not text_content:
                # 非文本消息，跳过
                return
            
            # 获取时间戳
            timestamp = datetime.now().strftime("%H:%M:%S")
            
            print(f"[WebSocket] 接收到私聊消息: [{user_qq}] {text_content}")
            self.logger.info(f"接收到私聊消息 [{user_qq}]: {text_content[:50]}")
            
            # 添加消息到批处理器（不立即处理）
            await self.message_batcher.add_message(user_qq, text_content, timestamp)
            
            print(f"[WebSocket] 消息已加入批处理队列 [{user_qq}]")
        
        except Exception as e:
            self.logger.error(f"处理私聊出错: {e}")
    
    async def _handle_message_batch(self, user_qq: int, combined_message: str, 
                                     first_timestamp: str, message_count: int) -> None:
        """
        处理消息批次 - 当用户停止发送消息后调用
        
        Args:
            user_qq: 用户QQ号
            combined_message: 合并后的消息内容
            first_timestamp: 第一条消息的时间戳
            message_count: 消息数量
        """
        try:
            print(f"[WebSocket] 开始处理消息批次: [{user_qq}] 共{message_count}条消息")
            self.logger.info(
                f"处理消息批次 [{user_qq}]: {message_count}条消息, "
                f"内容: {combined_message[:50]}"
            )
            
            # 调用ChatManager处理消息
            bot_reply = await self.chat_manager.handle_private_message(
                user_qq,
                combined_message
            )
            
            if bot_reply:
                # 使用流式输出发送回复
                await self._stream_send_reply(
                    self._current_websocket, 
                    user_qq, 
                    bot_reply
                )
                
                print(f"[WebSocket] 批次处理完成 [{user_qq}]")
            else:
                self.logger.warning(f"批次处理未生成回复 [{user_qq}]")
        
        except Exception as e:
            self.logger.error(f"处理消息批次出错 [{user_qq}]: {e}")
            import traceback
            traceback.print_exc()
    
    async def _handle_friend_request(self, websocket, message_data):
        """处理好友申请事件"""
        try:
            if self.friend_request_handler is None:
                self.logger.warning("好友请求处理器未初始化，跳过处理")
                return
            
            user_id = message_data.get("user_id")
            flag = message_data.get("flag")
            comment = message_data.get("comment", "")
            
            print(f"[WebSocket] 收到好友申请: QQ={user_id}, 留言={comment[:30]}")
            self.logger.info(f"收到好友申请 [QQ: {user_id}] 留言: {comment[:50]}")
            
            # 调用好友请求处理器
            result = await self.friend_request_handler.handle_friend_request(
                message_data,
                websocket
            )
            
            if result:
                action_str = "通过" if result["accept"] else "拒绝"
                print(f"[WebSocket] 好友申请已自动{action_str}: QQ={user_id}")
        
        except Exception as e:
            self.logger.error(f"处理好友申请出错: {e}")
            print(f"[WebSocket] 处理好友申请出错: {e}")
    
    async def _stream_send_reply(self, websocket, user_qq: int, bot_reply: str) -> None:
        """
        流式发送回复消息
        
        将回复分句输出，模拟正常打字速度
        
        Args:
            websocket: WebSocket连接
            user_qq: 用户QQ号
            bot_reply: 机器人回复文本
        """
        try:
            sentences = self.message_streamer.split_sentences(bot_reply)
            
            if not sentences:
                self.logger.warning(f"回复消息分割为空 [{user_qq}]")
                return
            
            print(f"[WebSocket] [{user_qq}] 开始流式发送回复，共 {len(sentences)} 句")
            self.logger.info(f"开始流式发送回复 [{user_qq}]: {len(sentences)} 句")
            
            for i, sentence in enumerate(sentences):
                # 计算延迟
                delay = self.message_streamer.calculate_delay(sentence)
                
                # 构建消息
                reply = {
                    "action": "send_private_msg",
                    "params": {
                        "user_id": user_qq,
                        "message": sentence
                    }
                }
                
                # 发送消息
                await websocket.send(json.dumps(reply, ensure_ascii=False))
                
                print(f"[WebSocket] [{user_qq}] 发送第 {i+1}/{len(sentences)} 句: '{sentence}' (延迟: {delay:.2f}s)")
                self.logger.debug(f"已发送 [{user_qq}] {i+1}/{len(sentences)}: '{sentence}'")
                
                # 等待延迟时间后发送下一句
                if i < len(sentences) - 1:  # 最后一句不需要等待
                    await asyncio.sleep(delay)
            
            print(f"[WebSocket] [{user_qq}] 流式发送完成")
            self.logger.info(f"流式发送完成 [{user_qq}]: {bot_reply[:50]}")
        
        except Exception as e:
            self.logger.error(f"流式发送回复失败 [{user_qq}]: {e}")
            # 降级处理：一次性发送整个回复
            try:
                reply = {
                    "action": "send_private_msg",
                    "params": {
                        "user_id": user_qq,
                        "message": bot_reply
                    }
                }
                await websocket.send(json.dumps(reply, ensure_ascii=False))
                self.logger.warning(f"已降级为一次性发送 [{user_qq}]")
            except Exception as e2:
                self.logger.error(f"降级发送也失败 [{user_qq}]: {e2}")
    
    def _extract_text_message(self, message_data: dict) -> str:
        """
        从message_data中提取纯文本内容
        
        支持CQ码格式的消息解析
        
        Args:
            message_data: NapCat消息数据
        
        Returns:
            str: 提取的文本内容
        """
        message = message_data.get("message", "")
        
        if isinstance(message, str):
            # 简单情况：直接是字符串
            return message.strip()
        
        elif isinstance(message, list):
            # CQ码格式：消息是列表
            text_parts = []
            for item in message:
                if isinstance(item, dict):
                    # 仅提取文本类型
                    if item.get("type") == "text":
                        text = item.get("data", {}).get("text", "")
                        if text:
                            text_parts.append(text)
                elif isinstance(item, str):
                    text_parts.append(item)
            
            return "".join(text_parts).strip()
        
        return ""
    
    def _heartbeat_send_alert(self):
        """
        发送心跳告警消息
        
        注意：此方法在心跳监控的独立线程中调用
        需要线程安全地向WebSocket发送消息
        """
        group_id = int(config.HEARTBEAT_GROUP_ID) if HAS_CONFIG and config.HEARTBEAT_GROUP_ID else 0
        target_qq = int(config.HEARTBEAT_TARGET_QQ) if HAS_CONFIG and config.HEARTBEAT_TARGET_QQ else 0
        send_message = config.HEARTBEAT_SEND_MESSAGE if HAS_CONFIG else "心跳告警"
        
        if not group_id or not target_qq:
            self.logger.warning("心跳告警: 未配置 HEARTBEAT_GROUP_ID 或 HEARTBEAT_TARGET_QQ，无法发送告警消息")
            return None
        
        message = f"{send_message}"
        ws = self._current_websocket
        
        if ws and hasattr(self, '_main_loop'):
            action = {
                "action": "send_group_msg",
                "params": {"group_id": group_id, "message": f"[CQ:at,qq={target_qq}] {message}"},
            }
            
            # 使用run_coroutine_threadsafe确保线程安全
            # 从独立线程向主事件循环提交任务
            try:
                asyncio.run_coroutine_threadsafe(
                    ws.send(json.dumps(action, ensure_ascii=False)),
                    self._main_loop
                )
                self.logger.info(f"心跳告警已发送 [群:{group_id} QQ:{target_qq}]")
            except Exception as e:
                self.logger.error(f"发送心跳告警失败: {e}")
        else:
            self.logger.warning("心跳告警: WebSocket未连接或事件循环未初始化，无法发送消息")
        
        return (group_id, target_qq, message)

    def _heartbeat_send_email(self):
        """发送邮件通知"""
        try:
            send_email(
                subject="QQ机器人心跳告警",
                content="心跳告警已发送但未收到目标用户回复，请检查机器人状态。",
            )
        except Exception as e:
            self.logger.error(f"发送邮件失败: {e}")

    async def start(self):
        """启动WebSocket服务器"""
        self.logger.info(f"启动WebSocket服务器，监听 {self.host}:{self.port}")
        
        # 保存主事件循环引用，供独立线程使用
        self._main_loop = asyncio.get_event_loop()
        
        server = await websockets.serve(
            self.handler,
            self.host,
            self.port
        )
        
        mode_str = "会话模式（独立线程，3分钟超时）" if self.use_session_mode else "传统模式"
        self.logger.info(f"服务器已启动，监听 {self.host}:{self.port}")
        self.logger.info(f"Token: {self.token}")
        self.logger.info(f"运行模式: {mode_str}")
        self.logger.info("心跳监控已启动，等待连接...")
        
        # 启动定时提纯任务
        if self.chat_manager:
            try:
                await self.chat_manager.start_refine_scheduler()
            except Exception as e:
                self.logger.error(f"启动定时提纯任务失败: {e}")

        # 启动心跳监控（独立线程）
        await self.heartbeat.start()
        
        await server.wait_closed()
    
    def run(self):
        """运行服务器"""
        try:
            asyncio.run(self.start())
        except KeyboardInterrupt:
            self.logger.info("收到键盘中断信号，正在关闭服务器...")
        except Exception as e:
            self.logger.error(f"服务器运行异常: {e}")
        finally:
            # 清理资源
            self._cleanup()
    
    def _cleanup(self):
        """清理所有资源"""
        self.logger.info("正在清理资源...")
        
        # 关闭聊天管理器（包括所有会话）
        if self.chat_manager:
            try:
                self.chat_manager.shutdown()
            except Exception as e:
                self.logger.error(f"关闭ChatManager失败: {e}")
        
        # 停止定时提纯任务
        if self.chat_manager:
            try:
                asyncio.run(self.chat_manager.stop_refine_scheduler())
            except Exception as e:
                self.logger.error(f"停止定时提纯任务失败: {e}")
        
        # 停止心跳监控
        try:
            asyncio.run(self.heartbeat.stop())
        except Exception as e:
            self.logger.error(f"停止心跳监控失败: {e}")
        
        self.logger.info("资源清理完成")
        self.logger.info("服务器已停止")
