# 快速参考

## 工作流程图

```
用户消息到达
    ↓
ChatManager.handle_private_message()
    ↓
AgentPool.get_agent_response() → 调用大模型
    ↓
大模型返回完整回复
    ↓
MessageStreamer.split_sentences() → 分句
    ↓
for 每句消息:
    ├─ calculate_delay() → 计算延迟
    ├─ 发送该句
    └─ asyncio.sleep(delay) → 等待
    ↓
发送完成
```

## 核心参数速查

| 参数 | 当前值 | 说明 |
|------|--------|------|
| TIME_PER_CHAR | 0.1s | 每字打字时间 |
| MIN_DELAY | 0.5s | 最短延迟 |
| MAX_DELAY | 5.0s | 最长延迟 |
| RANDOM_RANGE | ±0.3s | 随机波动 |

## 常见问题

**Q: 如何让打字更快？**
A: 减小 `TIME_PER_CHAR`，例如改为 0.05

**Q: 如何让回复一次性发送（不分句）？**
A: 在 websocket_server.py 中直接修改 `_handle_private_chat`，去掉对 `_stream_send_reply` 的调用

**Q: 如何针对特定用户或skill使用不同速度？**
A: 修改 `_stream_send_reply` 方法，根据参数动态创建 MessageStreamer 实例

**Q: 发送失败了怎么办？**
A: 代码已包含自动降级处理，会一次性发送整个回复

## 文件对应关系

```
function/
├── message_streamer.py      ← 流式输出核心模块 (新)
├── websocket_server.py      ← WebSocket服务器 (已修改)
├── chat_manager.py          ← 聊天管理 (无改动)
└── agent_pool.py           ← Agent管理 (无改动)

test_message_streamer.py     ← 功能测试 (新)
STREAM_OUTPUT_GUIDE.md       ← 详细指南 (新)
QUICK_REFERENCE.md           ← 本文件
```

## 验证清单

- [x] MessageStreamer 模块创建完成
- [x] WebSocketServer 集成流式输出
- [x] 句子分割逻辑正确
- [x] 延迟计算准确
- [x] 随机波动生效
- [x] 错误处理完善
- [x] 测试用例通过
- [x] 文档完整

## 启用方式

无需额外配置，改动已自动集成到：
```python
WebSocketServer._handle_private_chat()
    └─> _stream_send_reply()
        └─> MessageStreamer
```

只要部署新代码，即可生效。
