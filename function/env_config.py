"""
环境配置管理模块
从environment.env读取配置，提供统一的配置接口
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from typing import Optional


class EnvConfig:
    """环境配置管理类"""
    
    # WebSocket & 心跳配置
    WS_HOST: str
    WS_PORT: int
    WS_TOKEN: str
    HEARTBEAT_INTERVAL: int
    HEARTBEAT_REPLY_TIMEOUT: int
    HEARTBEAT_GROUP_ID: int
    HEARTBEAT_TARGET_QQ: int
    HEARTBEAT_SEND_MESSAGE: str
    
    # LLM配置
    AGNES_API_KEY: str
    AGNES_BASE_URL: str
    AGNES_MODEL: str
    AGENT_TEMPERATURE: float
    AGENT_MAX_TOKENS: int
    
    # 路径配置
    PROJECT_ROOT: Path
    DATA_DIR: Path
    SKILLS_DIR: Path
    USER_MESSAGES_DIR: Path
    
    # 定时任务配置
    REFINE_HOUR: int
    REFINE_MINUTE: int
    DEFAULT_SKILL_NAME: str
    
    # 大模型回复限制配置（提示词层面）
    RESPONSE_MODE: str
    ENABLE_DYNAMIC_MODE: bool
    WORK_HOURS_MODE: str
    CASUAL_HOURS_MODE: str
    NIGHT_HOURS_MODE: str
    
    # 会话管理配置
    SESSION_TIMEOUT_SECONDS: int  # 用户无活动多少秒后关闭会话（默认180秒=3分钟）
    
    def __init__(self):
        """初始化配置"""
        # 加载 environment.env
        env_file = Path(__file__).parent.parent / "environment.env"
        load_dotenv(str(env_file))
        
        # 路径配置
        self.PROJECT_ROOT = Path(__file__).parent.parent
        self.DATA_DIR = self.PROJECT_ROOT / "data"
        self.SKILLS_DIR = self.PROJECT_ROOT / "skills" / "exes"
        self.USER_MESSAGES_DIR = self.DATA_DIR / "messages"
        
        # WebSocket配置
        self.WS_HOST = os.environ.get("WS_HOST", "0.0.0.0")
        self.WS_PORT = int(os.environ.get("WS_PORT", "9001"))
        self.WS_TOKEN = os.environ.get("NAPCAT_TOKEN", "")
        
        # 心跳配置
        self.HEARTBEAT_INTERVAL = int(os.environ.get("HEARTBEAT_INTERVAL", "300"))
        self.HEARTBEAT_REPLY_TIMEOUT = int(os.environ.get("HEARTBEAT_REPLY_TIMEOUT", "120"))
        self.HEARTBEAT_GROUP_ID = int(os.environ.get("HEARTBEAT_GROUP_ID", "0"))
        self.HEARTBEAT_TARGET_QQ = int(os.environ.get("HEARTBEAT_TARGET_QQ", "0"))
        self.HEARTBEAT_SEND_MESSAGE = os.environ.get(
            "HEARTBEAT_SEND_MESSAGE",
            "心跳告警: 机器人超过5分钟未收到消息，请回复以确认正常运行。"
        )
        
        # LLM配置
        self.AGNES_API_KEY = os.environ.get("AGNES_API_KEY", "")
        self.AGNES_BASE_URL = os.environ.get("AGNES_BASE_URL", "")
        self.AGNES_MODEL = os.environ.get("AGNES_MODEL", "agnes-2.0-flash")
        self.AGENT_TEMPERATURE = float(os.environ.get("AGENT_TEMPERATURE", "0.7"))
        self.AGENT_MAX_TOKENS = int(os.environ.get("AGENT_MAX_TOKENS", "500"))
        
        # 定时任务配置
        self.REFINE_HOUR = int(os.environ.get("REFINE_HOUR", "4"))
        self.REFINE_MINUTE = int(os.environ.get("REFINE_MINUTE", "0"))
        self.DEFAULT_SKILL_NAME = os.environ.get("DEFAULT_SKILL_NAME", "songong")
        
        # 大模型回复限制配置（提示词层面）
        self.RESPONSE_MODE = os.environ.get("RESPONSE_MODE", "normal").lower()
        self.ENABLE_DYNAMIC_MODE = os.environ.get("ENABLE_DYNAMIC_MODE", "false").lower() == "true"
        self.WORK_HOURS_MODE = os.environ.get("WORK_HOURS_MODE", "strict").lower()
        self.CASUAL_HOURS_MODE = os.environ.get("CASUAL_HOURS_MODE", "normal").lower()
        self.NIGHT_HOURS_MODE = os.environ.get("NIGHT_HOURS_MODE", "relaxed").lower()
        
        # 会话管理配置
        self.SESSION_TIMEOUT_SECONDS = int(os.environ.get("SESSION_TIMEOUT_SECONDS", "180"))
    
    def validate(self) -> bool:
        """
        验证必要的配置项是否存在
        
        Returns:
            bool: 所有必要配置是否都已设置
        """
        required_keys = [
            ("AGNES_API_KEY", self.AGNES_API_KEY),
            ("AGNES_BASE_URL", self.AGNES_BASE_URL),
            ("AGNES_MODEL", self.AGNES_MODEL),
        ]
        
        missing = []
        for key, value in required_keys:
            if not value:
                missing.append(key)
        
        if missing:
            print(f"警告: 缺少必要的配置项: {', '.join(missing)}")
            return False
        
        return True
    
    def ensure_directories(self) -> None:
        """确保所有必要的目录存在"""
        self.DATA_DIR.mkdir(parents=True, exist_ok=True)
        self.USER_MESSAGES_DIR.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def load(cls) -> "EnvConfig":
        """
        加载并返回配置实例
        
        Returns:
            EnvConfig: 配置实例
        """
        config = cls()
        config.validate()
        config.ensure_directories()
        return config


# 全局配置实例（单例）
_env_config_instance: Optional[EnvConfig] = None


def get_env_config() -> EnvConfig:
    """
    获取全局配置实例（单例模式）
    
    Returns:
        EnvConfig: 全局配置实例
    """
    global _env_config_instance
    if _env_config_instance is None:
        _env_config_instance = EnvConfig.load()
    return _env_config_instance
