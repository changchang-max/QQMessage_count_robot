"""
聊天业务管理模块
协调各个模块，处理用户消息的完整流程
"""

from datetime import datetime
from typing import Optional, Callable
import asyncio
from pathlib import Path

from .env_config import EnvConfig
from .skill_loader import SkillLoader
from .memory_manager import MemoryManager
from .agent_pool import AgentPool
from .logger import get_logger


class ChatManager:
    """聊天业务管理器"""
    
    def __init__(self, env_config: Optional[EnvConfig] = None, 
                 use_session_mode: bool = True):
        """
        初始化ChatManager
        
        Args:
            env_config: 环境配置实例，如果为None则自动加载
            use_session_mode: 是否使用会话模式（为每个用户创建独立线程）
        """
        if env_config is None:
            env_config = EnvConfig.load()
        
        self.env_config = env_config
        self.logger = get_logger()
        self.use_session_mode = use_session_mode
        
        # 初始化各个模块
        self.skill_loader = SkillLoader(env_config.SKILLS_DIR)
        self.memory_manager = MemoryManager(env_config.USER_MESSAGES_DIR)
        
        # 将memory_manager传递给llm_client（后续）
        self.agent_pool = AgentPool(
            self.skill_loader,
            self.memory_manager,
            env_config,
            use_session_mode=use_session_mode
        )
        
        # 定时任务相关
        self._refine_scheduler_task: Optional[asyncio.Task] = None
        self.on_heartbeat_reset: Optional[Callable] = None
        
        mode_str = "会话模式（独立线程）" if use_session_mode else "传统模式"
        self.logger.info(f"ChatManager初始化完成 [{mode_str}]")
    
    async def handle_private_message(self, user_qq: int,
                                     message: str,
                                     skill_name: str = "songong") -> Optional[str]:
        """
        处理用户私聊消息的主流程
        
        流程:
        1. 验证消息是否为纯文本 (不存储图片/视频/表情)
        2. 获取或创建Agent
        3. 调用Agent生成回复
        4. 保存对话记录到MD
        5. 重置用户心跳 (调用on_heartbeat_reset)
        6. 返回回复内容
        
        异常处理:
        - 消息为空/不是文本: 返回None
        - LLM调用失败: 记录日志，返回友好提示
        - 文件保存失败: 记录日志，但仍返回回复
        
        Args:
            user_qq: 用户QQ号
            message: 用户消息内容
            skill_name: 使用的skill名称，默认为"songong"
        
        Returns:
            Optional[str]: 机器人回复，失败返回None
        """
        # 验证消息
        if not message or not isinstance(message, str):
            self.logger.debug(f"忽略非文本消息 [{user_qq}]")
            return None
        
        message = message.strip()
        if not message:
            return None
        
        try:
            # 获取时间戳
            timestamp = datetime.now().strftime("%H:%M:%S")
            
            # 调试打印：接收消息
            print(f"接收消息: [{user_qq}] {message}")
            self.logger.info(f"处理私聊消息 [{user_qq}]: {message[:50]}")
            
            # 调试打印：调用大模型中
            print(f"[{user_qq}] 调用大模型中...")
            
            # 获取Agent生成回复
            bot_reply = await self.agent_pool.get_agent_response(
                user_qq,
                message,
                skill_name
            )
            
            if not bot_reply:
                self.logger.warning(f"Agent未生成回复 [{user_qq}]")
                return None
            
            # 调试打印：大模型输出结果
            print(f"[{user_qq}] 大模型输出结果: {bot_reply}")
            
            # 保存对话记录
            try:
                self.memory_manager.save_conversation(
                    user_qq,
                    timestamp,
                    message,
                    bot_reply
                )
                
                # 更新Agent记忆上下文
                self.agent_pool.update_agent_memory(user_qq, skill_name)
            
            except Exception as e:
                self.logger.error(f"保存对话失败 [{user_qq}]: {e}")
                # 继续返回回复，不中断流程
            
            # 重置用户心跳
            self._reset_user_heartbeat(user_qq)
            
            # 调试打印：私信已回复
            print(f"私信已回复: [{user_qq}] {bot_reply[:50]}")
            
            self.logger.info(f"回复成功 [{user_qq}]: {bot_reply[:50]}")
            return bot_reply
        
        except Exception as e:
            self.logger.error(f"处理消息出错 [{user_qq}]: {e}")
            return None
    
    def _reset_user_heartbeat(self, user_qq: int) -> None:
        """
        重置用户心跳
        
        Args:
            user_qq: 用户QQ号
        """
        if self.on_heartbeat_reset:
            try:
                self.on_heartbeat_reset()
                self.logger.debug(f"已重置心跳 [{user_qq}]")
            except Exception as e:
                self.logger.error(f"重置心跳失败: {e}")
    
    async def start_refine_scheduler(self) -> None:
        """
        启动定时提纯任务
        
        每日凌晨REFINE_HOUR:REFINE_MINUTE执行一次
        使用asyncio.sleep实现，不依赖外部库
        """
        if self._refine_scheduler_task is not None:
            self.logger.warning("定时提纯任务已经运行")
            return
        
        self.logger.info(
            f"启动定时提纯任务 (每日 {self.env_config.REFINE_HOUR:02d}:"
            f"{self.env_config.REFINE_MINUTE:02d})"
        )
        
        self._refine_scheduler_task = asyncio.create_task(
            self._refine_scheduler_loop()
        )
    
    async def stop_refine_scheduler(self) -> None:
        """停止定时提纯任务"""
        if self._refine_scheduler_task:
            self._refine_scheduler_task.cancel()
            try:
                await self._refine_scheduler_task
            except asyncio.CancelledError:
                pass
            self._refine_scheduler_task = None
            self.logger.info("已停止定时提纯任务")
    
    async def _refine_scheduler_loop(self) -> None:
        """定时提纯任务的主循环"""
        try:
            while True:
                # 计算下次执行时间
                now = datetime.now()
                next_refine = now.replace(
                    hour=self.env_config.REFINE_HOUR,
                    minute=self.env_config.REFINE_MINUTE,
                    second=0,
                    microsecond=0
                )
                
                # 如果已过今天的执行时间，则等待明天
                if now >= next_refine:
                    next_refine = next_refine.replace(day=next_refine.day + 1)
                
                wait_seconds = (next_refine - now).total_seconds()
                
                self.logger.info(
                    f"下次提纯将在 {wait_seconds/3600:.1f} 小时后执行 "
                    f"({next_refine.strftime('%Y-%m-%d %H:%M:%S')})"
                )
                
                # 等待到执行时间
                await asyncio.sleep(wait_seconds)
                
                # 执行提纯
                await self._execute_refine()
        
        except asyncio.CancelledError:
            self.logger.info("定时提纯任务已取消")
        except Exception as e:
            self.logger.error(f"定时提纯任务异常: {e}")
    
    async def _execute_refine(self) -> None:
        """执行提纯操作"""
        try:
            self.logger.info("开始执行定时提纯...")
            
            # 初始化LLM客户端（用于提纯）
            await self._init_llm_client_for_refine()
            
            # 执行所有用户的提纯
            await self.memory_manager.refine_all_users()
            
            self.logger.info("定时提纯完成")
        
        except Exception as e:
            self.logger.error(f"执行提纯失败: {e}")
    
    async def _init_llm_client_for_refine(self) -> None:
        """为提纯初始化LLM客户端"""
        # 这里可以创建一个轻量级的LLM客户端用于提纯
        # 目前设置为memory_manager的llm_client
        if self.memory_manager.llm_client is None:
            try:
                self.memory_manager.llm_client = LLMClient(
                    api_key=self.env_config.AGNES_API_KEY,
                    base_url=self.env_config.AGNES_BASE_URL,
                    model=self.env_config.AGNES_MODEL,
                )
            except Exception as e:
                self.logger.error(f"初始化LLM客户端失败: {e}")
    
    def get_stats(self) -> dict:
        """
        获取系统统计信息
        
        Returns:
            dict: 统计信息
        """
        stats = {
            "active_agents": self.agent_pool.get_active_agents_count(),
            "refine_scheduler_running": self._refine_scheduler_task is not None
                                        and not self._refine_scheduler_task.done(),
            "use_session_mode": self.use_session_mode,
        }
        
        # 如果使用会话模式，添加会话详情
        if self.use_session_mode:
            stats["sessions"] = self.agent_pool.get_active_agents_info()
        
        return stats
    
    def shutdown(self) -> None:
        """
        关闭ChatManager，清理所有资源
        
        在程序退出时调用
        """
        self.logger.info("正在关闭ChatManager...")
        
        # 关闭Agent池
        self.agent_pool.shutdown()
        
        # 停止定时任务
        if self._refine_scheduler_task:
            self._refine_scheduler_task.cancel()
        
        self.logger.info("ChatManager已关闭")


class LLMClient:
    """简单的LLM客户端"""
    
    def __init__(self, api_key: str, base_url: str, model: str):
        """初始化LLM客户端"""
        self.api_key = api_key
        self.base_url = base_url
        self.model = model
    
    async def call_async(self, system_message: str, user_message: str,
                        temperature: float = 0.5, max_tokens: int = 1000) -> str:
        """
        异步调用LLM
        
        Args:
            system_message: 系统消息
            user_message: 用户消息
            temperature: 温度参数
            max_tokens: 最大token数
        
        Returns:
            str: LLM响应
        """
        try:
            import aiohttp
            import json
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            }
            
            payload = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": user_message},
                ],
                "temperature": temperature,
                "max_tokens": max_tokens,
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as resp:
                    if resp.status != 200:
                        raise Exception(f"API返回错误: {resp.status}")
                    
                    data = await resp.json()
                    return data["choices"][0]["message"]["content"].strip()
        
        except Exception as e:
            raise Exception(f"LLM调用失败: {e}")
