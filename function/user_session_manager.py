"""
用户会话管理模块
为每个用户创建独立的线程和Agent对象
支持3分钟无活动自动清理机制
"""

import threading
import asyncio
from typing import Dict, Optional, Callable, Any
from datetime import datetime, timedelta
from pathlib import Path

from .logger import get_logger
from .skill_loader import SkillLoader
from .memory_manager import MemoryManager
from .env_config import EnvConfig


class UserSession:
    """单个用户会话类"""
    
    def __init__(self, user_qq: int, skill_name: str,
                 skill_loader: SkillLoader,
                 memory_manager: MemoryManager,
                 env_config: EnvConfig,
                 on_timeout: Optional[Callable] = None):
        """
        初始化用户会话
        
        Args:
            user_qq: 用户QQ号
            skill_name: skill名称
            skill_loader: Skill加载器
            memory_manager: 记忆管理器
            env_config: 环境配置
            on_timeout: 超时回调函数
        """
        print(f"创建用户会话 [{user_qq}] skill={skill_name}。线程已启动")
        self.user_qq = user_qq
        self.skill_name = skill_name
        self.skill_loader = skill_loader
        self.memory_manager = memory_manager
        self.env_config = env_config
        self.on_timeout = on_timeout
        self.logger = get_logger()
        
        # 会话状态
        self.agent = None
        self.last_activity = datetime.now()
        self.thread: Optional[threading.Thread] = None
        self.loop: Optional[asyncio.AbstractEventLoop] = None
        self.is_active = True
        self._ready_event = threading.Event()  # 用于通知事件循环已就绪
        
        # 超时定时器
        self.timeout_seconds = env_config.SESSION_TIMEOUT_SECONDS
        self.timeout_timer: Optional[threading.Timer] = None
        
        # 线程锁
        self.lock = threading.Lock()
        
        self.logger.info(f"创建用户会话 [{user_qq}] skill={skill_name}, timeout={self.timeout_seconds}s")
    
    def start(self) -> None:
        """启动会话线程"""
        if self.thread is not None:
            self.logger.warning(f"会话线程已存在 [{self.user_qq}]")
            return
        
        self.thread = threading.Thread(
            target=self._thread_run,
            name=f"UserSession-{self.user_qq}",
            daemon=True
        )
        self.thread.start()
        
        # 启动超时定时器
        self._reset_timeout_timer()
        
        self.logger.info(f"会话线程已启动 [{self.user_qq}] thread_id={self.thread.ident}")
    
    def _thread_run(self) -> None:
        """线程运行函数 - 创建独立的事件循环"""
        try:
            # 为此线程创建新的事件循环
            self.loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self.loop)
            
            # 通知事件循环已就绪
            self._ready_event.set()
            
            # 在此循环中初始化Agent
            self.loop.run_until_complete(self._init_agent())
            
            self.logger.info(f"会话Agent初始化完成 [{self.user_qq}]")
            
            # 保持循环运行，直到会话结束
            self.loop.run_forever()
        
        except Exception as e:
            self.logger.error(f"会话线程异常 [{self.user_qq}]: {e}")
            self._ready_event.set()  # 即使失败也要设置，避免死锁
        
        finally:
            # 清理事件循环
            if self.loop:
                try:
                    self.loop.close()
                except:
                    pass
            
            self.logger.info(f"会话线程已结束 [{self.user_qq}]")
    
    async def _init_agent(self) -> None:
        """初始化Agent对象"""
        try:
            # 加载skill
            self.skill_loader.load_skill(self.skill_name)
            
            # 构建system_prompt
            user_memory_context = self.memory_manager.get_user_memory_context(self.user_qq)
            system_prompt = self.skill_loader.get_langchain_system_message(
                self.skill_name,
                user_memory_context
            )
            
            # 创建Agent
            self.agent = await self._create_agent(system_prompt)
            
            self.logger.info(f"Agent创建成功 [{self.user_qq}]")
        
        except Exception as e:
            self.logger.error(f"初始化Agent失败 [{self.user_qq}]: {e}")
            raise
    
    async def _create_agent(self, system_prompt: str) -> Any:
        """
        创建LangChain Agent
        
        Args:
            system_prompt: 系统提示词
        
        Returns:
            Agent实例
        """
        try:
            from langchain_openai import ChatOpenAI
            from langchain_core.messages import SystemMessage, HumanMessage
        except ImportError:
            from langchain.chat_models import ChatOpenAI
            from langchain.schema import SystemMessage, HumanMessage
        
        # 创建ChatOpenAI模型实例
        model = ChatOpenAI(
            model_name=self.env_config.AGNES_MODEL,
            openai_api_key=self.env_config.AGNES_API_KEY,
            openai_api_base=self.env_config.AGNES_BASE_URL,
            temperature=self.env_config.AGENT_TEMPERATURE,
            max_tokens=self.env_config.AGENT_MAX_TOKENS,
            timeout=30,
        )
        
        # Agent包装器
        class Agent:
            def __init__(self, model, system_prompt, user_qq):
                self.model = model
                self.system_prompt = system_prompt
                self.user_qq = user_qq
            
            async def generate_response(self, user_message: str) -> str:
                """生成回复"""
                try:
                    messages = [
                        SystemMessage(content=self.system_prompt),
                        HumanMessage(content=user_message),
                    ]
                    
                    response = await asyncio.to_thread(
                        self.model.invoke,
                        messages
                    )
                    
                    return response.content.strip()
                
                except Exception as e:
                    raise Exception(f"生成回复失败: {e}")
            
            def update_system_prompt(self, new_prompt: str) -> None:
                """更新系统提示词"""
                self.system_prompt = new_prompt
        
        agent = Agent(model, system_prompt, self.user_qq)
        return agent
    
    async def get_response(self, user_message: str) -> str:
        """
        获取Agent回复（在会话线程的事件循环中执行）
        
        Args:
            user_message: 用户消息
        
        Returns:
            Agent生成的回复
        """
        if not self.agent:
            raise Exception(f"Agent未初始化 [{self.user_qq}]")
        
        try:
            response = await self.agent.generate_response(user_message)
            return response
        
        except Exception as e:
            self.logger.error(f"生成回复失败 [{self.user_qq}]: {e}")
            raise
    
    def send_message(self, user_message: str) -> asyncio.Future:
        """
        从外部线程发送消息到会话线程处理
        
        Args:
            user_message: 用户消息
        
        Returns:
            Future对象，可await获取结果
        """
        if not self.is_active:
            raise Exception(f"会话已关闭 [{self.user_qq}]")
        
        # 等待事件循环就绪（最多等待5秒）
        if not self._ready_event.wait(timeout=5.0):
            raise Exception(f"事件循环初始化超时 [{self.user_qq}]")
        
        if not self.loop:
            raise Exception(f"事件循环未初始化 [{self.user_qq}]")
        
        # 重置活动时间和定时器
        with self.lock:
            self.last_activity = datetime.now()
            self._reset_timeout_timer()
        
        # 在会话线程的事件循环中执行
        future = asyncio.run_coroutine_threadsafe(
            self.get_response(user_message),
            self.loop
        )
        
        return future
    
    def update_memory(self) -> None:
        """更新Agent的记忆上下文"""
        if not self.is_active or not self.loop:
            return
        
        try:
            # 在会话线程中异步更新
            asyncio.run_coroutine_threadsafe(
                self._async_update_memory(),
                self.loop
            )
        
        except Exception as e:
            self.logger.error(f"更新记忆失败 [{self.user_qq}]: {e}")
    
    async def _async_update_memory(self) -> None:
        """异步更新记忆"""
        try:
            # 重新构建system_prompt
            user_memory_context = self.memory_manager.get_user_memory_context(self.user_qq)
            system_prompt = self.skill_loader.get_langchain_system_message(
                self.skill_name,
                user_memory_context
            )
            
            # 更新Agent的system_prompt
            if self.agent:
                self.agent.update_system_prompt(system_prompt)
                self.logger.debug(f"已更新Agent记忆 [{self.user_qq}]")
        
        except Exception as e:
            self.logger.error(f"异步更新记忆失败 [{self.user_qq}]: {e}")
    
    def _reset_timeout_timer(self) -> None:
        """重置超时定时器"""
        # 取消现有定时器
        if self.timeout_timer:
            self.timeout_timer.cancel()
        
        # 创建新定时器
        self.timeout_timer = threading.Timer(
            self.timeout_seconds,
            self._on_timeout
        )
        self.timeout_timer.daemon = True
        self.timeout_timer.start()
    
    def _on_timeout(self) -> None:
        """超时处理"""
        with self.lock:
            # 检查是否真的超时（可能在定时器触发前有新活动）
            elapsed = (datetime.now() - self.last_activity).total_seconds()
            
            if elapsed < self.timeout_seconds:
                # 未真正超时，重新设置定时器
                self._reset_timeout_timer()
                return
            
            self.logger.info(f"会话超时 [{self.user_qq}] 无活动时间: {elapsed:.1f}s")
            
            # 调用清理
            self._cleanup()
            
            # 通知外部
            if self.on_timeout:
                try:
                    self.on_timeout(self.user_qq)
                except Exception as e:
                    self.logger.error(f"超时回调失败 [{self.user_qq}]: {e}")
    
    def _cleanup(self) -> None:
        """清理会话资源"""
        self.is_active = False
        
        # 取消定时器
        if self.timeout_timer:
            self.timeout_timer.cancel()
            self.timeout_timer = None
        
        # 停止事件循环
        if self.loop and self.loop.is_running():
            self.loop.call_soon_threadsafe(self.loop.stop)
        
        # 清除Agent引用
        self.agent = None
        
        self.logger.info(f"会话资源已清理 [{self.user_qq}]")
    
    def close(self) -> None:
        """主动关闭会话"""
        self.logger.info(f"主动关闭会话 [{self.user_qq}]")
        
        with self.lock:
            self._cleanup()


class UserSessionManager:
    """用户会话管理器"""
    
    def __init__(self, skill_loader: SkillLoader,
                 memory_manager: MemoryManager,
                 env_config: EnvConfig):
        """
        初始化会话管理器
        
        Args:
            skill_loader: Skill加载器
            memory_manager: 记忆管理器
            env_config: 环境配置
        """
        self.skill_loader = skill_loader
        self.memory_manager = memory_manager
        self.env_config = env_config
        self.logger = get_logger()
        
        # 会话存储 {user_qq: UserSession}
        self.sessions: Dict[int, UserSession] = {}
        
        # 管理器锁
        self.lock = threading.Lock()
        
        self.logger.info("UserSessionManager初始化完成")
    
    def get_or_create_session(self, user_qq: int,
                              skill_name: str = "songong") -> UserSession:
        """
        获取或创建用户会话
        
        Args:
            user_qq: 用户QQ号
            skill_name: skill名称
        
        Returns:
            UserSession实例
        """
        with self.lock:
            # 检查现有会话
            if user_qq in self.sessions:
                session = self.sessions[user_qq]
                if session.is_active:
                    return session
                else:
                    # 会话已失效，移除
                    del self.sessions[user_qq]
            
            # 创建新会话
            session = UserSession(
                user_qq=user_qq,
                skill_name=skill_name,
                skill_loader=self.skill_loader,
                memory_manager=self.memory_manager,
                env_config=self.env_config,
                on_timeout=self._on_session_timeout
            )
            
            # 启动会话
            session.start()
            
            # 存储会话
            self.sessions[user_qq] = session
            
            self.logger.info(f"新会话已创建并启动 [{user_qq}]")
            
            return session
    
    async def get_response(self, user_qq: int, user_message: str,
                          skill_name: str = "songong") -> str:
        """
        获取用户的回复（跨线程调用）
        
        Args:
            user_qq: 用户QQ号
            user_message: 用户消息
            skill_name: skill名称
        
        Returns:
            Agent生成的回复
        """
        # 获取或创建会话
        session = self.get_or_create_session(user_qq, skill_name)
        
        # 发送消息并等待响应
        future = session.send_message(user_message)
        
        # 等待结果（带超时）
        try:
            response = await asyncio.wait_for(
                asyncio.wrap_future(future),
                timeout=60  # 60秒超时
            )
            return response
        
        except asyncio.TimeoutError:
            self.logger.error(f"获取回复超时 [{user_qq}]")
            raise Exception("获取回复超时")
        
        except Exception as e:
            self.logger.error(f"获取回复失败 [{user_qq}]: {e}")
            raise
    
    def update_session_memory(self, user_qq: int, skill_name: str = "songong") -> None:
        """
        更新会话的记忆上下文
        
        Args:
            user_qq: 用户QQ号
            skill_name: skill名称
        """
        with self.lock:
            if user_qq in self.sessions:
                session = self.sessions[user_qq]
                if session.is_active:
                    session.update_memory()
    
    def _on_session_timeout(self, user_qq: int) -> None:
        """会话超时回调"""
        with self.lock:
            if user_qq in self.sessions:
                del self.sessions[user_qq]
                self.logger.info(f"会话已从管理器移除 [{user_qq}]")
    
    def close_session(self, user_qq: int) -> None:
        """
        主动关闭指定用户的会话
        
        Args:
            user_qq: 用户QQ号
        """
        with self.lock:
            if user_qq in self.sessions:
                session = self.sessions[user_qq]
                session.close()
                del self.sessions[user_qq]
                self.logger.info(f"会话已关闭 [{user_qq}]")
    
    def close_all(self) -> None:
        """关闭所有会话"""
        with self.lock:
            for user_qq, session in list(self.sessions.items()):
                session.close()
            
            self.sessions.clear()
            self.logger.info("所有会话已关闭")
    
    def get_active_sessions_count(self) -> int:
        """获取活跃会话数量"""
        with self.lock:
            return len([s for s in self.sessions.values() if s.is_active])
    
    def get_sessions_info(self) -> Dict:
        """
        获取所有会话的信息
        
        Returns:
            会话信息字典
        """
        with self.lock:
            info = {}
            for user_qq, session in self.sessions.items():
                info[user_qq] = {
                    "user_qq": user_qq,
                    "skill_name": session.skill_name,
                    "is_active": session.is_active,
                    "last_activity": session.last_activity.strftime("%Y-%m-%d %H:%M:%S"),
                    "thread_id": session.thread.ident if session.thread else None,
                    "timeout_seconds": session.timeout_seconds,
                }
            return info
