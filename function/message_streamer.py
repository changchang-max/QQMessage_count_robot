"""
消息流式输出模块
实现分句输出和模拟打字速度的功能
"""

import re
import random
import asyncio
from typing import AsyncGenerator, List, Tuple

# 处理导入兼容性
try:
    from .logger import get_logger
except ImportError:
    # 如果是直接运行或测试场景，使用简单的日志函数
    def get_logger():
        import logging
        return logging.getLogger(__name__)


class MessageStreamer:
    """
    消息流式输出器
    
    功能：
    1. 将长消息按句子分割
    2. 计算每句的输出延迟（基于句子长度）
    3. 逐句发送消息
    """
    
    # 句子分割规则
    SENTENCE_PATTERN = re.compile(r'[。！？\n]+')
    
    # 参数配置（默认值，会被实例初始化时的参数覆盖）
    # 每个字符平均打字时间（秒）
    TIME_PER_CHAR = 0.1
    # 最小延迟（秒）
    MIN_DELAY = 0.5
    # 最大延迟（秒）
    MAX_DELAY = 5.0
    # 随机波动范围（秒）
    RANDOM_RANGE = 0.3
    
    def __init__(self, logger=None, time_per_char=None, min_delay=None, 
                 max_delay=None, random_range=None):
        """
        初始化消息流式输出器
        
        Args:
            logger: 日志记录器
            time_per_char: 每个字符的平均打字时间（秒），如果为None则使用类默认值
            min_delay: 最小延迟（秒），如果为None则使用类默认值
            max_delay: 最大延迟（秒），如果为None则使用类默认值
            random_range: 随机波动范围（秒），如果为None则使用类默认值
        """
        self.logger = logger or get_logger()
        
        # 使用提供的参数或类默认值
        self.time_per_char = time_per_char if time_per_char is not None else self.TIME_PER_CHAR
        self.min_delay = min_delay if min_delay is not None else self.MIN_DELAY
        self.max_delay = max_delay if max_delay is not None else self.MAX_DELAY
        self.random_range = random_range if random_range is not None else self.RANDOM_RANGE
    
    @staticmethod
    def split_sentences(text: str) -> List[str]:
        """
        将文本按句子分割
        
        规则：
        - 以 。！？ 或换行符结尾为一个句子
        - 连续相同的标点符号（如 ？？？）视为一个整体
        - 保留分割符
        - 忽略空字符串
        
        Args:
            text: 待分割的文本
        
        Returns:
            List[str]: 句子列表
        """
        if not text or not text.strip():
            return []
        
        # 先处理换行符 - 每行作为一个单位
        lines = text.split('\n')
        sentences = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # 对每一行，按标点符号分割
            # 但要将连续的相同标点符号保留在一起
            # 使用正则表达式匹配连续的标点符号
            parts = re.split(r'([。！？]+)', line)
            
            current_sentence = ""
            for i, part in enumerate(parts):
                if not part:
                    continue
                
                current_sentence += part
                
                # 如果是标点符号组（一个或多个），则完成一个句子
                if re.match(r'^[。！？]+$', part):
                    if current_sentence.strip():
                        sentences.append(current_sentence.strip())
                    current_sentence = ""
            
            # 剩余的内容作为一个句子
            if current_sentence.strip():
                sentences.append(current_sentence.strip())
        
        return sentences
    
    def calculate_delay(self, sentence: str) -> float:
        """
        计算句子的输出延迟
        
        逻辑：
        - 基础延迟 = 句子长度 * time_per_char
        - 限制在 [min_delay, max_delay] 之间
        - 加入随机波动
        
        Args:
            sentence: 句子内容
        
        Returns:
            float: 延迟时间（秒）
        """
        # 基础延迟：按配置的每个字符时间计算
        base_delay = len(sentence) * self.time_per_char
        
        # 限制延迟范围
        delay = max(self.min_delay, min(base_delay, self.max_delay))
        
        # 加入随机波动（±random_range秒）
        random_offset = random.uniform(-self.random_range, self.random_range)
        final_delay = delay + random_offset
        
        # 确保延迟不为负数
        return max(0.1, final_delay)
    
    async def stream_message(self, text: str) -> AsyncGenerator[Tuple[str, float], None]:
        """
        异步流式输出消息
        
        Args:
            text: 待输出的文本
        
        Yields:
            Tuple[str, float]: (句子内容, 延迟时间)
        
        Example:
            async for sentence, delay in streamer.stream_message("你好。再见！"):
                print(f"发送: {sentence} (延迟: {delay}s)")
                await websocket.send(sentence)
                await asyncio.sleep(delay)
        """
        sentences = self.split_sentences(text)
        
        if not sentences:
            self.logger.warning(f"消息分割为空: {text[:50]}")
            return
        
        self.logger.debug(f"消息分割成 {len(sentences)} 句: {sentences}")
        
        for sentence in sentences:
            delay = self.calculate_delay(sentence)
            yield sentence, delay
    
    async def stream_message_with_callback(self, text: str, 
                                          send_callback,
                                          delay_callback=None) -> None:
        """
        流式输出消息并调用回调函数
        
        Args:
            text: 待输出的文本
            send_callback: 发送函数，接收 (sentence, user_qq) 参数
                          应该是 async 函数或返回 Coroutine 的函数
            delay_callback: 延迟回调函数（可选），接收 (delay) 参数
        
        Example:
            async def send_msg(sentence, user_qq):
                await websocket.send(json.dumps({
                    "action": "send_private_msg",
                    "params": {"user_id": user_qq, "message": sentence}
                }))
            
            streamer = MessageStreamer()
            await streamer.stream_message_with_callback(
                "你好。再见！",
                send_msg
            )
        """
        sentences = self.split_sentences(text)
        
        if not sentences:
            self.logger.warning(f"消息分割为空: {text[:50]}")
            return
        
        self.logger.info(f"开始流式输出消息，共 {len(sentences)} 句")
        
        for i, sentence in enumerate(sentences):
            delay = self.calculate_delay(sentence)
            
            self.logger.debug(f"发送第 {i+1}/{len(sentences)} 句: '{sentence}' (延迟: {delay:.2f}s)")
            
            # 调用发送回调
            if asyncio.iscoroutinefunction(send_callback):
                await send_callback(sentence)
            else:
                result = send_callback(sentence)
                if asyncio.iscoroutine(result):
                    await result
            
            # 调用延迟回调（如果提供）
            if delay_callback:
                if asyncio.iscoroutinefunction(delay_callback):
                    await delay_callback(delay)
                else:
                    result = delay_callback(delay)
                    if asyncio.iscoroutine(result):
                        await result
            
            # 等待指定的延迟时间
            if delay > 0:
                await asyncio.sleep(delay)
        
        self.logger.info("流式输出完成")
    
    @staticmethod
    def format_output(sentence: str, user_qq: int, delay: float) -> str:
        """
        格式化输出信息（用于日志）
        
        Args:
            sentence: 句子内容
            user_qq: 用户QQ号
            delay: 延迟时间
        
        Returns:
            str: 格式化后的字符串
        """
        return f"[{user_qq}] 发送: '{sentence}' (延迟: {delay:.2f}s)"
