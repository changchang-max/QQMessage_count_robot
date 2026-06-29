# 🔍 调试日志快速参考

## 📋 打印的6个关键步骤

```
1️⃣ [WebSocket] 接收到私聊消息: [QQ号] 消息内容
                    ↓
2️⃣ 接收消息: [QQ号] 消息内容
                    ↓
3️⃣ [QQ号] 调用大模型中...
                    ↓
   (LLM API 调用...)
                    ↓
4️⃣ [QQ号] 大模型输出结果: 回复内容
                    ↓
5️⃣ 私信已回复: [QQ号] 回复内容
                    ↓
6️⃣ [WebSocket] 私聊回复已发送: [QQ号]
```

---

## 📍 代码位置一览

### websocket_server.py

**Line 106**: WebSocket接收消息
```python
print(f"[WebSocket] 接收到私聊消息: [{user_qq}] {text_content}")
```

**Line 115**: WebSocket发送回复
```python
print(f"[WebSocket] 私聊回复已发送: [{user_qq}]")
```

### chat_manager.py

**Line 91**: 接收消息
```python
print(f"接收消息: [{user_qq}] {message}")
```

**Line 94**: 调用大模型前
```python
print(f"[{user_qq}] 调用大模型中...")
```

**Line 109**: 大模型输出
```python
print(f"[{user_qq}] 大模型输出结果: {bot_reply}")
```

**Line 133**: 私信已回复
```python
print(f"私信已回复: [{user_qq}] {bot_reply[:50]}")
```

---

## 🔧 修改文件列表

- ✅ `function/websocket_server.py` - 添加2个print
- ✅ `function/chat_manager.py` - 添加4个print
- ✅ `DEBUG_LOG_GUIDE.md` - 新建调试指南

---

## ✨ 调试输出示例

```
[WebSocket] 接收到私聊消息: [3889676766] 在吗
接收消息: [3889676766] 在吗
[3889676766] 调用大模型中...
[3889676766] 大模型输出结果: 在呢嘿嘿，怎么了
私信已回复: [3889676766] 在呢嘿嘿，怎么了
[WebSocket] 私聊回复已发送: [3889676766]
```

---

**✅ 调试功能已完成！**

更多详情见 `DEBUG_LOG_GUIDE.md`
