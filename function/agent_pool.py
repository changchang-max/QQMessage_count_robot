"""
Agent对象池管理模块
使用LangChain创建和管理Agent对象
支持通过 Prompt 层面的提示词限制回复长度
支持基于线程的用户会话隔离（推荐）或传统的共享池模式
"""

from typing import Dict, Optional
from pathlib import Path
import asyncio
from .logger import get_logger
from .skill_loader import SkillLoader
from .memory_manager import MemoryManager
from .env_config import EnvConfig
from .prompt_limiter import PromptResponseMode
from .user_session_manager import UserSessionManager


class AgentPool:
    """Agent对象池类（支持会话模式和传统模式）"""
    
    def __init__(self, skill_loader: SkillLoader,
                 memory_manager: MemoryManager,
                 env_config: EnvConfig,
                 use_session_mode: bool = True):
        """
        初始化Agent对象池
        
        Args:
            skill_loader: Skill加载器实例
            memory_manager: 记忆管理器实例
            env_config: 环境配置实例
            use_session_mode: 是否使用会话模式（独立线程）
        """
        self.skill_loader = skill_loader
        self.memory_manager = memory_manager
        self.env_config = env_config
        self.logger = get_logger()
        self.use_session_mode = use_session_mode
        
        # 传统模式的Agent缓存
        self.agents = {}  # {user_qq: agent_instance}
        
        # 会话模式的管理器
        self.session_manager: Optional[UserSessionManager] = None
        
        if self.use_session_mode:
            self.session_manager = UserSessionManager(
                skill_loader=skill_loader,
                memory_manager=memory_manager,
                env_config=env_config
            )
            self.logger.info("AgentPool初始化完成 [会话模式: 启用]")
        else:
            self.logger.info("AgentPool初始化完成 [传统模式]")
        
        # 从配置文件初始化回复模式
        try:
            from .prompt_limiter import PromptResponseMode
            initial_mode = PromptResponseMode(self.env_config.RESPONSE_MODE)
        except (ValueError, AttributeError):
            from .prompt_limiter import PromptResponseMode
            initial_mode = PromptResponseMode.NORMAL
            self.logger.warning(f"无效的回复模式配置: {self.env_config.RESPONSE_MODE}, 使用默认 NORMAL 模式")
        
        # 设置初始回复模式
        self.skill_loader.set_response_mode(initial_mode)
        
        # 记录初始配置
        self.logger.info(f"回复模式已从配置文件读取: {initial_mode.value}")
        if self.env_config.ENABLE_DYNAMIC_MODE:
            self.logger.info(f"动态模式已启用 - 工作时间: {self.env_config.WORK_HOURS_MODE}, "
                           f"休闲时间: {self.env_config.CASUAL_HOURS_MODE}, "
                           f"晚夜时间: {self.env_config.NIGHT_HOURS_MODE}")
        
        # 初始化LLM客户端
        self._init_llm_client()
    
    def _init_llm_client(self) -> None:
        """初始化LLM客户端"""
        try:
            print("[AgentPool] 开始导入LangChain...")
            
            try:
                from langchain_openai import ChatOpenAI
                print("[AgentPool] [OK] 成功导入 langchain_openai.ChatOpenAI")
            except ImportError as e:
                print(f"[AgentPool] [ERROR] 无法导入 langchain_openai: {e}")
                print("[AgentPool] 尝试使用备用导入...")
                from langchain.chat_models import ChatOpenAI
                print("[AgentPool] [OK] 成功导入 langchain.chat_models.ChatOpenAI")
            
            # 简化导入，不需要所有这些复杂的东西
            self.ChatOpenAI = ChatOpenAI
            
            print("[AgentPool] LangChain组件初始化成功 [OK]")
            self.logger.info("LangChain组件初始化成功")
        
        except ImportError as e:
            print(f"[AgentPool] [ERROR] LangChain导入失败: {type(e).__name__}: {e}")
            print("[AgentPool] 请检查是否安装了LangChain: pip install langchain langchain-openai")
            self.logger.error(f"LangChain导入失败: {e}")
            raise
    
    def get_or_create_agent(self, user_qq: int,
                            skill_name: str = "songong") -> "LLMChain":
        """
        获取或创建Agent
        
        流程:
        1. 检查 self.agents[user_qq] 是否存在
        2. 如不存在，创建新Agent:
           - 加载skill
           - 构建system_prompt (skill + 用户记忆)
           - 初始化LangChain Agent
        3. 返回Agent
        
        Args:
            user_qq: 用户QQ号
            skill_name: skill名称，默认为"songong"
        
        Returns:
            agent: LangChain Agent实例
        """
        # 检查缓存
        if user_qq in self.agents:
            return self.agents[user_qq]
        
        try:
            self.logger.info(f"创建新Agent [用户: {user_qq}, Skill: {skill_name}]")
            
            # 加载skill
            self.skill_loader.load_skill(skill_name)
            
            # 构建system_prompt
            user_memory_context = self.memory_manager.get_user_memory_context(user_qq)
            system_prompt = self.skill_loader.get_langchain_system_message(
                skill_name,
                user_memory_context
            )
            
            # 创建Agent
            agent = self.create_langchain_agent(user_qq, system_prompt)
            
            # 缓存
            self.agents[user_qq] = agent
            
            self.logger.info(f"Agent创建成功 [{user_qq}]")
            return agent
        
        except Exception as e:
            self.logger.error(f"创建Agent失败 [{user_qq}]: {e}")
            raise
    
    def create_langchain_agent(self, user_qq: int,
                               system_prompt: str) -> "ChatOpenAI":
        """
        使用LangChain创建Agent
        
        配置:
        - Model: agnes-2.0-flash
        - API Key & Base URL: 从env_config获取
        - System Message: system_prompt
        - Temperature: 0.7 (个性化但相对稳定)
        - Max Tokens: 500
        
        Args:
            user_qq: 用户QQ号
            system_prompt: 系统提示词
        
        Returns:
            ChatOpenAI: LangChain ChatOpenAI实例
        """
        try:
            # 创建ChatOpenAI模型实例
            model = self.ChatOpenAI(
                model_name=self.env_config.AGNES_MODEL,
                openai_api_key=self.env_config.AGNES_API_KEY,
                openai_api_base=self.env_config.AGNES_BASE_URL,
                temperature=self.env_config.AGENT_TEMPERATURE,
                max_tokens=self.env_config.AGENT_MAX_TOKENS,
                timeout=30,  # 超时时间30秒
            )
            
            # 简单的包装器，存储system_prompt
            class Agent:
                def __init__(self, model, system_prompt):
                    self.model = model
                    self.system_prompt = system_prompt
                    self.user_qq = user_qq
                
                async def generate_response(self, user_message: str) -> str:
                    """生成回复"""
                    try:
                        from langchain_core.messages import SystemMessage, HumanMessage
                        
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
            
            agent = Agent(model, system_prompt)
            return agent
        
        except Exception as e:
            self.logger.error(f"创建LangChain Agent失败 [{user_qq}]: {e}")
            raise
    
    async def get_agent_response(self, user_qq: int,
                                 user_message: str,
                                 skill_name: str = "songong") -> str:
        """
        获取Agent回复（异步）
        
        根据模式选择使用会话管理器或传统方式
        
        流程:
        1. 如果使用会话模式，通过SessionManager获取回复
        2. 否则使用传统的Agent池方式
        3. 如果生成失败，返回通用回复
        
        Args:
            user_qq: 用户QQ号
            user_message: 用户消息
            skill_name: skill名称
        
        Returns:
            str: Agent生成的回复
        """
        try:
            if self.use_session_mode and self.session_manager:
                # 会话模式：使用独立线程的会话管理器
                response = await self.session_manager.get_response(
                    user_qq=user_qq,
                    user_message=user_message,
                    skill_name=skill_name
                )
                return response
            else:
                # 传统模式：使用共享的Agent池
                agent = self.get_or_create_agent(user_qq, skill_name)
                response = await agent.generate_response(user_message)
                return response
        
        except Exception as e:
            self.logger.error(f"生成回复失败 [{user_qq}]: {e}")
            # 返回通用回复
            return "嗯嗯"
    
    def update_agent_memory(self, user_qq: int, skill_name: str = "songong") -> None:
        """
        更新Agent的记忆上下文
        
        当新的对话被保存后，需要更新Agent的system_prompt
        以包含最新的对话上下文
        
        Args:
            user_qq: 用户QQ号
            skill_name: skill名称
        """
        try:
            if self.use_session_mode and self.session_manager:
                # 会话模式：通知会话管理器更新记忆
                self.session_manager.update_session_memory(user_qq, skill_name)
            else:
                # 传统模式：直接更新Agent的system_prompt
                if user_qq not in self.agents:
                    # Agent不在缓存中，无需更新
                    return
                
                # 重新构建system_prompt
                user_memory_context = self.memory_manager.get_user_memory_context(user_qq)
                system_prompt = self.skill_loader.get_langchain_system_message(
                    skill_name,
                    user_memory_context
                )
                
                # 更新Agent的system_prompt
                agent = self.agents[user_qq]
                agent.system_prompt = system_prompt
                
                self.logger.debug(f"已更新Agent记忆 [{user_qq}]")
        
        except Exception as e:
            self.logger.error(f"更新Agent记忆失败 [{user_qq}]: {e}")
    
    def clear_agent(self, user_qq: int) -> None:
        """
        清除特定用户的Agent（用于内存管理）
        
        Args:
            user_qq: 用户QQ号
        """
        if self.use_session_mode and self.session_manager:
            # 会话模式：关闭用户会话
            self.session_manager.close_session(user_qq)
        else:
            # 传统模式：删除Agent缓存
            if user_qq in self.agents:
                del self.agents[user_qq]
                self.logger.info(f"已清除Agent [{user_qq}]")
    
    def get_active_agents_count(self) -> int:
        """
        获取当前活跃的Agent数量
        
        Returns:
            int: 活跃Agent数量
        """
        if self.use_session_mode and self.session_manager:
            return self.session_manager.get_active_sessions_count()
        else:
            return len(self.agents)
    
    def get_active_agents_info(self) -> Dict:
        """
        获取所有活跃Agent的信息
        
        Returns:
            Dict: {user_qq: {...}}
        """
        if self.use_session_mode and self.session_manager:
            return self.session_manager.get_sessions_info()
        else:
            return {
                user_qq: {
                    "user_qq": user_qq,
                }
                for user_qq in self.agents.keys()
            }
    
    def set_response_mode(self, mode: PromptResponseMode) -> None:
        """
        设置回复模式（通过修改 System Prompt 来限制）
        
        支持的模式：
        - NORMAL (正常模式)：1-3句，推荐大多数时候回复1句
        - RELAXED (宽松模式)：1-5句，允许更详细的回复
        - STRICT (严格模式)：1句，极简快速回复
        
        Args:
            mode: PromptResponseMode枚举值或模式名称字符串
        
        示例:
            pool.set_response_mode(PromptResponseMode.NORMAL)
            pool.set_response_mode("normal")
        """
        if isinstance(mode, str):
            try:
                mode = PromptResponseMode(mode.lower())
            except ValueError:
                self.logger.error(
                    f"无效的回复模式: {mode}. "
                    f"有效的模式: {', '.join([m.value for m in PromptResponseMode])}"
                )
                return
        
        # 设置 Skill Loader 的回复模式
        self.skill_loader.set_response_mode(mode)
        
        # 清空缓存，使用新的 Prompt 重新创建
        if self.use_session_mode and self.session_manager:
            # 会话模式：关闭所有会话（会在下次消息时重新创建）
            self.session_manager.close_all()
            self.logger.info(f"回复模式已设置为: {mode.value}（所有会话已关闭，将使用新Prompt重建）")
        else:
            # 传统模式：清空Agent缓存
            self.agents.clear()
            self.logger.info(f"回复模式已设置为: {mode.value}（所有Agent缓存已清空，将使用新Prompt重建）")
    
    def get_response_mode_info(self) -> Dict:
        """
        获取当前回复模式的详细信息
        
        返回当前模式的句数范围、字数限制等信息
        
        Returns:
            Dict: 包含模式信息
        
        示例输出:
            {
                "mode": "normal",
                "sentence_range": "1-3 句",
                "char_limit": "150 字",
                "description": "正常模式，推荐大多数时候回复 1 句"
            }
        """
        return self.skill_loader.get_response_mode_info()
    
    def get_dynamic_mode_by_time(self) -> Optional[str]:
        """
        根据当前时间获取动态模式
        
        Returns:
            Optional[str]: 如果启用动态模式则返回对应的模式，否则返回 None
        """
        if not self.env_config.ENABLE_DYNAMIC_MODE:
            return None
        
        from datetime import datetime
        hour = datetime.now().hour
        
        if 9 <= hour <= 17:
            return self.env_config.WORK_HOURS_MODE
        elif 18 <= hour <= 23:
            return self.env_config.CASUAL_HOURS_MODE
        else:
            return self.env_config.NIGHT_HOURS_MODE
    
    def adjust_mode_by_time(self) -> Optional[str]:
        """
        根据当前时间自动调整回复模式
        
        如果启用了动态模式，则根据时间段切换相应模式
        
        Returns:
            Optional[str]: 如果进行了切换返回新模式，否则返回 None
        
        日志会记录切换情况
        """
        new_mode = self.get_dynamic_mode_by_time()
        if new_mode is None:
            return None
        
        current_info = self.skill_loader.get_response_mode_info()
        if current_info.get("mode") != new_mode:
            self.set_response_mode(new_mode)
            self.logger.info(f"根据时间自动切换回复模式: {new_mode}")
            return new_mode
        
        return None

    def clear_agent_cache(self, user_qq: Optional[int] = None) -> None:
        """
        清除Agent缓存（用于开发调试或修改skill文件后重新加载）
        
        当修改skill文件（如persona.md、memory.md）后，需要清除缓存以使用最新的配置
        
        Args:
            user_qq: 要清除的用户QQ号。如果为None，则清除所有用户的Agent缓存
        
        示例:
            agent_pool.clear_agent_cache(2774118934)  # 清除特定用户的Agent缓存
            agent_pool.clear_agent_cache()  # 清除所有Agent缓存
        """
        if self.use_session_mode and self.session_manager:
            # 会话模式
            if user_qq is None:
                self.session_manager.close_all()
                self.logger.info("已清除所有会话缓存")
            else:
                self.session_manager.close_session(user_qq)
                self.logger.info(f"已清除会话缓存: {user_qq}")
        else:
            # 传统模式
            if user_qq is None:
                self.agents.clear()
                self.logger.info("已清除所有Agent缓存")
            else:
                if user_qq in self.agents:
                    del self.agents[user_qq]
                    self.logger.info(f"已清除Agent缓存: {user_qq}")
                else:
                    self.logger.warning(f"缓存中不存在用户: {user_qq}")
    
    def shutdown(self) -> None:
        """
        关闭AgentPool，清理所有资源
        
        在程序退出时调用
        """
        if self.use_session_mode and self.session_manager:
            self.session_manager.close_all()
            self.logger.info("AgentPool已关闭（所有会话已清理）")
        else:
            self.agents.clear()
            self.logger.info("AgentPool已关闭（所有Agent已清除）")
