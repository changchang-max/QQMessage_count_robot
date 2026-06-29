# QQ Robot 心跳监控版本 - 重构总结

## 重构完成

本项目已从功能完整的QQ机器人重构为**纯心跳监控系统**。

## 移除的功能

- ❌ 群聊消息统计
- ❌ 私聊自动回复系统
- ❌ 私聊指令处理 (/register, /select, /help)
- ❌ 好友申请处理
- ❌ 群聊邀请处理
- ❌ 数据持久化存储
- ❌ 自定义技能系统

## 保留的功能

- ✅ WebSocket 连接管理
- ✅ 心跳监控机制
- ✅ 告警消息发送
- ✅ 邮件通知
- ✅ 日志记录系统

## 文件变更

### 修改的文件
- `main.py` - 简化为只启动WebSocket服务器和心跳监控
- `config.py` - 移除消息处理、好友管理等配置，保留心跳和邮件配置
- `function/websocket_server.py` - 简化消息处理逻辑，只触发心跳通知

### 删除的文件
- `function/apply_add_friend.py` - 好友申请处理
- `function/apply_join_group.py` - 群聊邀请处理
- `function/message_handler.py` - 消息处理器
- `function/reverse.py` - 逆序处理

### 删除的文件夹
- `simple/` - API示例文件
- `skills/` - 技能系统

### 删除的文件
- `MESSAGING_GUIDE.md` - 消息发送文档
- 所有历史日志文件 (data/logs/*.log)
- 所有消息数据文件 (data/messages/*.json)
- `follows.txt` - 关注用户列表

## 保留的模块

```
function/
├── heartbeat.py         # 心跳监控（核心）
├── websocket_server.py  # WebSocket服务器
├── email_sender.py      # 邮件发送
├── logger.py            # 日志系统
├── utils.py             # 工具函数
└── __init__.py
```

## 项目结构

```
.
├── main.py                      # 启动脚本
├── config.py                    # 配置文件
├── requirements.txt             # 依赖（仅需websockets和python-dotenv）
├── environment.env              # 环境变量配置
├── environment.env.example      # 环境变量示例
├── README.md                    # 更新后的文档
├── start.sh                     # Linux/Mac启动脚本
├── start.bat                    # Windows启动脚本
├── data/
│   ├── configs/                 # 配置文件目录（空）
│   ├── logs/                    # 日志文件目录
│   └── messages/                # 消息数据目录（空）
└── function/
    ├── heartbeat.py             # 心跳监控
    ├── websocket_server.py      # WebSocket服务器
    ├── email_sender.py          # 邮件发送
    ├── logger.py                # 日志系统
    ├── utils.py                 # 工具函数
    └── __init__.py
```

## 使用说明

详见 `README.md` 文件。

## 环境变量配置

```env
# WebSocket
NAPCAT_TOKEN=your_token

# 心跳监控
HEARTBEAT_INTERVAL=300              # 心跳间隔（秒）
HEARTBEAT_REPLY_TIMEOUT=120         # 回复超时（秒）
HEARTBEAT_GROUP_ID=123456789        # 告警群号
HEARTBEAT_TARGET_QQ=987654321       # 告警QQ
HEARTBEAT_SEND_MESSAGE=自定义消息   # 告警消息

# 邮件配置
QQ_EMAIL_SENDER=your_email@qq.com
QQ_EMAIL_RECEIVER=receiver@qq.com
QQ_EMAIL_AUTH_CODE=your_auth_code
```

## 下一步建议

1. 测试WebSocket连接
2. 配置心跳告警参数
3. 配置邮件通知
4. 运行应用进行验证

---

*重构完成于 2026-06-29*
