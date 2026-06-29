# 🔍 调试日志功能说明

## ✅ 已添加的调试打印

为了便于调试私聊消息处理流程，已在关键步骤添加了以下 `print()` 语句：

---

## 📍 打印位置与内容

### 1. **WebSocket接收消息阶段** (websocket_server.py)

```python
print(f"[WebSocket] 接收到私聊消息: [{user_qq}] {text_content}")
```

**时机**: 当WebSocket服务器接收到私聊消息时
**输出示例**:
```
[WebSocket] 接收到私聊消息: [3889676766] 你好
```

---

### 2. **接收消息** (chat_manager.py)

```python
print(f"接收消息: [{user_qq}] {message}")
```

**时机**: ChatManager开始处理消息时
**输出示例**:
```
接收消息: [3889676766] 你好
```

---

### 3. **调用大模型中** (chat_manager.py)

```python
print(f"[{user_qq}] 调用大模型中...")
```

**时机**: 在调用LLM之前
**输出示例**:
```
[3889676766] 调用大模型中...
```

---

### 4. **大模型输出结果** (chat_manager.py)

```python
print(f"[{user_qq}] 大模型输出结果: {bot_reply}")
```

**时机**: LLM返回回复后
**输出示例**:
```
[3889676766] 大模型输出结果: 你好呀，在呢嘿嘿
```

---

### 5. **私信已回复** (chat_manager.py)

```python
print(f"私信已回复: [{user_qq}] {bot_reply[:50]}")
```

**时机**: 对话保存、心跳重置完成后，在返回回复前
**输出示例**:
```
私信已回复: [3889676766] 你好呀，在呢嘿嘿
```

---

### 6. **私聊回复已发送** (websocket_server.py)

```python
print(f"[WebSocket] 私聊回复已发送: [{user_qq}]")
```

**时机**: 回复通过WebSocket发送给用户后
**输出示例**:
```
[WebSocket] 私聊回复已发送: [3889676766]
```

---

## 🔄 完整流程输出示例

当用户发送私聊消息"你好"时，控制台会输出：

```
[WebSocket] 接收到私聊消息: [3889676766] 你好
接收消息: [3889676766] 你好
[3889676766] 调用大模型中...
[3889676766] 大模型输出结果: 你好呀，在呢嘿嘿
私信已回复: [3889676766] 你好呀，在呢嘿嘿
[WebSocket] 私聊回复已发送: [3889676766]
```

---

## 📊 调试信息对应的代码位置

| 打印内容 | 文件 | 方法 | 行号 (近似) |
|---------|------|------|-----------|
| `[WebSocket] 接收到私聊消息` | websocket_server.py | `_handle_private_chat()` | 106 |
| `接收消息` | chat_manager.py | `handle_private_message()` | 91 |
| `调用大模型中` | chat_manager.py | `handle_private_message()` | 94 |
| `大模型输出结果` | chat_manager.py | `handle_private_message()` | 109 |
| `私信已回复` | chat_manager.py | `handle_private_message()` | 133 |
| `[WebSocket] 私聊回复已发送` | websocket_server.py | `_handle_private_chat()` | 115 |

---

## 🔧 修改说明

### websocket_server.py 修改

**`_handle_private_chat()` 方法**:
- 添加了 `print(f"[WebSocket] 接收到私聊消息: [{user_qq}] {text_content}")`
- 添加了 `print(f"[WebSocket] 私聊回复已发送: [{user_qq}]")`

### chat_manager.py 修改

**`handle_private_message()` 方法**:
- 添加了 `print(f"接收消息: [{user_qq}] {message}")`
- 添加了 `print(f"[{user_qq}] 调用大模型中...")`
- 添加了 `print(f"[{user_qq}] 大模型输出结果: {bot_reply}")`
- 添加了 `print(f"私信已回复: [{user_qq}] {bot_reply[:50]}")`

---

## 📝 使用建议

### 开发阶段
- 这些print语句对于快速调试和验证功能很有帮助
- 可以实时看到消息处理的每个步骤

### 生产环境
- 如果不需要这些调试输出，可以注释掉这些print语句
- 或使用日志级别控制，将其改为 `logger.debug()` 或 `logger.info()`

### 扩展调试
- 可以在这些print语句的基础上，添加更多的调试信息
- 例如: 记录处理时间、内存使用等

---

## ✅ 验证调试日志

要验证调试日志是否正常工作：

1. 启动应用: `python main.py`
2. 通过NapCat向机器人发送私聊消息
3. 查看控制台输出，应该看到上述6个print语句的输出

---

**调试功能已添加完成！** ✅
