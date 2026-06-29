# ✅ 调试日志添加完成

**日期**: 2026-06-29  
**修改类型**: 添加调试print语句  
**影响范围**: 私聊消息处理流程  

---

## 📝 修改摘要

已在关键步骤添加了6个调试print语句，用于追踪私聊消息的完整处理流程。

### 修改文件

#### 1. **websocket_server.py**

**修改方法**: `_handle_private_chat()`

**添加的print**:
- Line 106: `print(f"[WebSocket] 接收到私聊消息: [{user_qq}] {text_content}")`
- Line 115: `print(f"[WebSocket] 私聊回复已发送: [{user_qq}]")`

#### 2. **chat_manager.py**

**修改方法**: `handle_private_message()`

**添加的print**:
- Line 91: `print(f"接收消息: [{user_qq}] {message}")`
- Line 94: `print(f"[{user_qq}] 调用大模型中...")`
- Line 109: `print(f"[{user_qq}] 大模型输出结果: {bot_reply}")`
- Line 133: `print(f"私信已回复: [{user_qq}] {bot_reply[:50]}")`

---

## 🔄 调试流程

当用户发送私聊消息时，控制台会按以下顺序输出：

```
第1步: [WebSocket] 接收到私聊消息: [QQ号] 消息内容
      (WebSocket服务器接收)

第2步: 接收消息: [QQ号] 消息内容
      (ChatManager开始处理)

第3步: [QQ号] 调用大模型中...
      (准备调用LLM)

      ... (LLM API调用中) ...

第4步: [QQ号] 大模型输出结果: 回复内容
      (LLM返回结果)

第5步: 私信已回复: [QQ号] 回复内容
      (对话保存、心跳重置完成)

第6步: [WebSocket] 私聊回复已发送: [QQ号]
      (回复通过WebSocket发送)
```

---

## 💡 调试用途

### 问题排查
- 快速定位消息处理的哪个环节出现问题
- 查看LLM是否正确调用
- 验证回复是否正确生成和发送

### 性能分析
- 观察各步骤之间的时间间隔
- 识别处理瓶颈

### 功能验证
- 验证私聊消息处理的完整流程
- 确保所有步骤都正确执行

---

## 📊 完整的消息处理流程

```
用户 (QQ: 3889676766) 发送消息: "在吗"
          ↓
WebSocket接收
          ↓
print: [WebSocket] 接收到私聊消息: [3889676766] 在吗
          ↓
ChatManager.handle_private_message()
          ↓
print: 接收消息: [3889676766] 在吗
          ↓
print: [3889676766] 调用大模型中...
          ↓
Agent.get_agent_response()
          ↓
LangChain + LLM API 调用
          ↓
LLM返回: "在呢嘿嘿"
          ↓
print: [3889676766] 大模型输出结果: 在呢嘿嘿
          ↓
save_conversation()
          ↓
heartbeat.notify()
          ↓
print: 私信已回复: [3889676766] 在呢嘿嘿
          ↓
返回回复给WebSocket
          ↓
print: [WebSocket] 私聊回复已发送: [3889676766]
          ↓
用户收到回复: "在呢嘿嘿"
```

---

## ✨ 新增文档

已创建2个调试相关文档：

1. **DEBUG_LOG_GUIDE.md** (168行)
   - 详细的调试日志说明
   - 每个print的完整说明
   - 代码位置对应表
   - 使用建议

2. **DEBUG_QUICK_REFERENCE.md** (85行)
   - 快速参考卡片
   - 6个步骤的流程图
   - 代码片段
   - 输出示例

---

## 🚀 使用方式

### 启动调试

```bash
python main.py
```

然后向机器人发送私聊消息，观察控制台输出。

### 查看日志

控制台会实时显示所有调试信息：
```
接收消息: [QQ号] 消息内容
[QQ号] 调用大模型中...
[QQ号] 大模型输出结果: 回复内容
私信已回复: [QQ号] 回复内容
```

### 关闭调试 (可选)

如果需要移除这些print语句，可以：
1. 注释掉print语句
2. 将print改为logger调用
3. 根据日志级别条件输出

---

## ✅ 验证检查清单

启动应用后，发送一条私聊消息验证：

- [ ] 控制台输出"[WebSocket] 接收到私聊消息"
- [ ] 控制台输出"接收消息"
- [ ] 控制台输出"调用大模型中"
- [ ] 控制台输出"大模型输出结果"
- [ ] 控制台输出"私信已回复"
- [ ] 控制台输出"[WebSocket] 私聊回复已发送"
- [ ] 用户收到机器人的回复

---

## 📌 备注

- 所有print语句都使用简洁的格式
- 包含用户QQ号便于追踪
- 显示消息内容便于验证
- 输出顺序清晰反映处理流程

---

**修改已完成！** ✅

可以立即启动应用进行测试。所有调试信息会实时输出到控制台。

详见:
- `DEBUG_LOG_GUIDE.md` - 完整指南
- `DEBUG_QUICK_REFERENCE.md` - 快速参考
