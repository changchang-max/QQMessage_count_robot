"""
消息批处理模块
用于将用户连续发送的多条消息合并为一个整体，减少大模型调用次数
"""

import asyncio
from typing import Dict, List, Optional, Callable
from datetime import datetime
from .logger import get_logger


class MessageBatch:
    """消息批次"""
    
    def __init__(self, user_qq: int):
        """
        初始化消息批次
        
        Args:
            user_qq: 用户QQ号
        """
        self.user_qq = user_qq
        self.messages: List[str] = []
        self.timestamps: List[str] = []
        self.created_at = datetime.now()
    
    def add_message(self, message: str, timestamp: str) -> None:
        """
        添加消息到批次
        
        Args:
            message: 消息内容
            timestamp: 消息时间戳
        """
        self.messages.append(message)
        self.timestamps.append(timestamp)
    
    def get_combined_message(self) -> str:
        """
        获取合并后的消息内容
        
        Returns:
            str: 合并后的消息（用换行符分隔）
        """
        return "\n".join(self.messages)
    
    def get_first_timestamp(self) -> str:
        """
        获取第一条消息的时间戳
        
        Returns:
            str: 第一条消息的时间戳
        """
        return self.timestamps[0] if self.timestamps else ""
    
    def message_count(self) -> int:
        """
        获取消息数量
        
        Returns:
            int: 消息数量
        """
        return len(self.messages)
    
    def is_empty(self) -> bool:
        """
        判断批次是否为空
        
        Returns:
            bool: 是否为空
        """
        return len(self.messages) == 0


class MessageBatcher:
    """消息批处理器"""
    
    def __init__(self, batch_wait_time: float = 3.0):
        """
        初始化消息批处理器
        
        Args:
            batch_wait_time: 批处理等待时间（秒），默认3.0秒
        """
        self.batch_wait_time = batch_wait_time
        self.logger = get_logger()
        
        # 用户消息批次缓存 {user_qq: MessageBatch}
        self._batches: Dict[int, MessageBatch] = {}
        
        # 用户定时器任务 {user_qq: asyncio.Task}
        self._timers: Dict[int, asyncio.Task] = {}
        
        # 批次处理回调函数
        self.on_batch_ready: Optional[Callable] = None
        
        self.logger.info(f"消息批处理器初始化完成 (等待时间: {batch_wait_time}秒)")
    
    async def add_message(self, user_qq: int, message: str, timestamp: str) -> None:
        """
        添加消息到批处理器
        
        当用户发送消息时调用此方法。如果用户正在连续发送消息，
        会将消息添加到当前批次并重置定时器；否则创建新批次。
        
        Args:
            user_qq: 用户QQ号
            message: 消息内容
            timestamp: 消息时间戳
        """
        # 取消现有定时器（如果存在）
        await self._cancel_timer(user_qq)
        
        # 获取或创建批次
        if user_qq not in self._batches:
            self._batches[user_qq] = MessageBatch(user_qq)
            self.logger.debug(f"创建新消息批次 [{user_qq}]")
        
        # 添加消息到批次
        batch = self._batches[user_qq]
        batch.add_message(message, timestamp)
        
        self.logger.debug(
            f"添加消息到批次 [{user_qq}]: '{message[:30]}' "
            f"(当前批次: {batch.message_count()} 条)"
        )
        
        # 启动新的定时器
        self._timers[user_qq] = asyncio.create_task(
            self._batch_timer(user_qq)
        )
    
    async def _batch_timer(self, user_qq: int) -> None:
        """
        批次定时器
        
        等待指定时间后触发批次处理
        
        Args:
            user_qq: 用户QQ号
        """
        try:
            await asyncio.sleep(self.batch_wait_time)
            
            # 定时器到期，处理批次
            await self._process_batch(user_qq)
        
        except asyncio.CancelledError:
            # 定时器被取消（用户发送了新消息）
            self.logger.debug(f"批次定时器被取消 [{user_qq}]")
        except Exception as e:
            self.logger.error(f"批次定时器异常 [{user_qq}]: {e}")
    
    async def _process_batch(self, user_qq: int) -> None:
        """
        处理批次
        
        将批次中的消息合并，调用回调函数处理
        
        Args:
            user_qq: 用户QQ号
        """
        try:
            # 获取批次
            batch = self._batches.get(user_qq)
            if not batch or batch.is_empty():
                self.logger.warning(f"批次为空或不存在 [{user_qq}]")
                return
            
            # 获取合并后的消息
            combined_message = batch.get_combined_message()
            first_timestamp = batch.get_first_timestamp()
            message_count = batch.message_count()
            
            self.logger.info(
                f"批次准备完成 [{user_qq}]: 合并 {message_count} 条消息 "
                f"(内容: {combined_message[:50]})"
            )
            
            # 清理批次和定时器
            self._batches.pop(user_qq, None)
            self._timers.pop(user_qq, None)
            
            # 调用回调函数处理批次
            if self.on_batch_ready:
                await self.on_batch_ready(
                    user_qq,
                    combined_message,
                    first_timestamp,
                    message_count
                )
            else:
                self.logger.warning(f"批次处理回调未设置 [{user_qq}]")
        
        except Exception as e:
            self.logger.error(f"处理批次失败 [{user_qq}]: {e}")
            # 清理失败的批次
            self._batches.pop(user_qq, None)
            self._timers.pop(user_qq, None)
    
    async def _cancel_timer(self, user_qq: int) -> None:
        """
        取消用户的定时器
        
        Args:
            user_qq: 用户QQ号
        """
        timer = self._timers.get(user_qq)
        if timer and not timer.done():
            timer.cancel()
            try:
                await timer
            except asyncio.CancelledError:
                pass
    
    async def force_process_all(self) -> None:
        """强制处理所有待处理的批次"""
        user_qqs = list(self._batches.keys())
        
        for user_qq in user_qqs:
            await self._cancel_timer(user_qq)
            await self._process_batch(user_qq)
        
        self.logger.info(f"强制处理了 {len(user_qqs)} 个批次")
    
    def get_pending_batches(self) -> List[int]:
        """
        获取所有待处理的批次
        
        Returns:
            List[int]: 待处理批次的用户QQ号列表
        """
        return list(self._batches.keys())
    
    def get_batch_info(self, user_qq: int) -> Optional[dict]:
        """
        获取指定用户的批次信息
        
        Args:
            user_qq: 用户QQ号
        
        Returns:
            Optional[dict]: 批次信息，如果不存在返回None
        """
        batch = self._batches.get(user_qq)
        if not batch:
            return None
        
        return {
            "user_qq": user_qq,
            "message_count": batch.message_count(),
            "messages": batch.messages,
            "created_at": batch.created_at.strftime("%Y-%m-%d %H:%M:%S")
        }
