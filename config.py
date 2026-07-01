"""
QQ机器人配置文件（心跳监控 + LangChain聊天版本）
敏感配置（如 WS_TOKEN）建议通过环境变量传入，或复制本文件为 config_local.py 填写后使用。
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# 加载 environment.env（如果存在）
load_dotenv(r"D:\Code\Projects\qqrobot\QQMessage_count_robot\environment.env")

# ===== 路径配置 =====
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
SKILLS_DIR = PROJECT_ROOT / "skills" / "exes"
USER_MESSAGES_DIR = DATA_DIR / "messages"

# ===== WebSocket服务器配置 =====
WS_HOST = os.environ.get("WS_HOST", "0.0.0.0")
WS_PORT = int(os.environ.get("WS_PORT", "9001"))
WS_TOKEN = os.environ.get("NAPCAT_TOKEN", "napcat_token_070421")

# ===== 调试模式 =====
DEBUG = True

# ===== 心跳监控配置 =====
# 心跳间隔（秒）- 多久未收到消息时触发告警
HEARTBEAT_INTERVAL = int(os.environ.get("HEARTBEAT_INTERVAL", "300"))

# 回复超时（秒）- 发送告警后，多久未收到回复时发送邮件通知
HEARTBEAT_REPLY_TIMEOUT = int(os.environ.get("HEARTBEAT_REPLY_TIMEOUT", "120"))

# 告警群(群号)
HEARTBEAT_GROUP_ID = int(os.environ.get("HEARTBEAT_GROUP_ID", "0"))

# 告警目标QQ
HEARTBEAT_TARGET_QQ = int(os.environ.get("HEARTBEAT_TARGET_QQ", "0"))

# 告警消息
HEARTBEAT_SEND_MESSAGE = os.environ.get(
    "HEARTBEAT_SEND_MESSAGE",
    "心跳告警: 机器人超过5分钟未收到消息，请回复以确认正常运行。"
)

# ===== QQ邮箱配置 =====
# 发送方邮箱
EMAIL_SENDER = os.environ.get("QQ_EMAIL_SENDER", "")

# 接收方邮箱
EMAIL_RECEIVER = os.environ.get("QQ_EMAIL_RECEIVER", "")

# 发送方邮箱授权码
EMAIL_AUTH_CODE = os.environ.get("QQ_EMAIL_AUTH_CODE", "")

# ===== LLM配置 (Agnes) =====
AGNES_API_KEY = os.environ.get("AGNES_API_KEY", "")
AGNES_BASE_URL = os.environ.get("AGNES_BASE_URL", "")
AGNES_MODEL = os.environ.get("AGNES_MODEL", "agnes-2.0-flash")

# ===== Agent配置 =====
AGENT_TEMPERATURE = float(os.environ.get("AGENT_TEMPERATURE", "0.7"))
AGENT_MAX_TOKENS = int(os.environ.get("AGENT_MAX_TOKENS", "500"))

# ===== 定时任务配置 =====
# 定时提纯时间
REFINE_HOUR = int(os.environ.get("REFINE_HOUR", "4"))
REFINE_MINUTE = int(os.environ.get("REFINE_MINUTE", "0"))

# ===== 聊天系统配置 =====
# 默认Skill名称
DEFAULT_SKILL_NAME = os.environ.get("DEFAULT_SKILL_NAME", "songong")

# ===== 消息批处理配置 =====
# 消息批处理等待时间（秒）- 用户停止发送消息后等待多久才调用大模型
MESSAGE_BATCH_WAIT_TIME = float(os.environ.get("MESSAGE_BATCH_WAIT_TIME", "3.0"))

# ===== 消息流式输出配置 =====
# 每个字符的平均打字时间（秒）
MESSAGE_TIME_PER_CHAR = float(os.environ.get("MESSAGE_TIME_PER_CHAR", "0.1"))

# 每条消息的最小延迟时间（秒）
MESSAGE_MIN_DELAY = float(os.environ.get("MESSAGE_MIN_DELAY", "0.5"))

# 每条消息的最大延迟时间（秒）
MESSAGE_MAX_DELAY = float(os.environ.get("MESSAGE_MAX_DELAY", "5.0"))

# 随机波动范围（秒）
MESSAGE_RANDOM_RANGE = float(os.environ.get("MESSAGE_RANDOM_RANGE", "0.3"))

# ===== 大模型回复限制配置（提示词层面）=====
# 回复模式: normal（1-3句）/ relaxed（1-5句）/ strict（1句）
RESPONSE_MODE = os.environ.get("RESPONSE_MODE", "normal").lower()

# 是否启用动态模式调整（根据时间自动切换）
ENABLE_DYNAMIC_MODE = os.environ.get("ENABLE_DYNAMIC_MODE", "false").lower() == "true"

# 动态模式配置 - 工作时间模式（9-17点）
WORK_HOURS_MODE = os.environ.get("WORK_HOURS_MODE", "strict").lower()

# 动态模式配置 - 休闲时间模式（18-23点）
CASUAL_HOURS_MODE = os.environ.get("CASUAL_HOURS_MODE", "normal").lower()

# 动态模式配置 - 晚夜时间模式（0-8点）
NIGHT_HOURS_MODE = os.environ.get("NIGHT_HOURS_MODE", "relaxed").lower()

# ===== 好友申请自动处理配置 =====
# 是否自动通过好友申请
AUTO_ACCEPT_FRIEND = os.environ.get("AUTO_ACCEPT_FRIEND", "true").lower() == "true"

# 好友申请黑名单（QQ号，逗号分隔）
FRIEND_BLACKLIST = [int(qq.strip()) for qq in os.environ.get("FRIEND_BLACKLIST", "").split(",") if qq.strip()]

# 好友申请白名单（QQ号，逗号分隔，为空表示不限制）
FRIEND_WHITELIST = [int(qq.strip()) for qq in os.environ.get("FRIEND_WHITELIST", "").split(",") if qq.strip()]

# 拒绝好友申请时的回复消息（为空则不回复）
FRIEND_REJECT_MESSAGE = os.environ.get("FRIEND_REJECT_MESSAGE", "")
