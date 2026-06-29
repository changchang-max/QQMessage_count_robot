# 使用指南和故障排除

## 启用步骤

1. **确保文件已更新**
   - ✓ `function/message_streamer.py` (新增)
   - ✓ `function/websocket_server.py` (已修改)
   
2. **重启机器人服务**
   ```bash
   # 停止旧进程
   # 启动新进程
   python main.py
   ```

3. **验证功能**
   - 在测试群组中发送消息
   - 观察机器人回复是否分句发送
   - 检查日志中是否显示流式发送信息

## 参数配置

### 文件位置
```
function/message_streamer.py (第 28-36 行)
```

### 修改示例

**改为快速打字（客服）：**
```python
# 原值
TIME_PER_CHAR = 0.1
MIN_DELAY = 0.5
MAX_DELAY = 5.0
RANDOM_RANGE = 0.3

# 修改为
TIME_PER_CHAR = 0.05    # 打字速度翻倍
MIN_DELAY = 0.3          # 最小延迟减少
MAX_DELAY = 3.0          # 最长延迟减少
RANDOM_RANGE = 0.2       # 随机波动减少
```

**改为慢速打字（深思）：**
```python
TIME_PER_CHAR = 0.15    # 打字速度减半
MIN_DELAY = 0.8          # 最小延迟增加
MAX_DELAY = 6.0          # 最长延迟增加
RANDOM_RANGE = 0.4       # 随机波动增加
```

## 常见问题

### Q1: 回复不分句发送，还是一整块？

**可能原因：**
- 代码还未生效，需重启服务
- 回复文本中没有标点符号（。！？）或换行符

**排查步骤：**
1. 检查日志中是否出现 "开始流式发送" 信息
2. 查看是否有异常错误信息
3. 强制重启服务：
   ```bash
   pkill -f "python main.py"
   sleep 2
   python main.py
   ```

### Q2: 有时快有时慢，怎么固定延迟？

**原因：** 这是正常的随机波动，模拟真实打字

**如果要完全固定：**
```python
# 在 MessageStreamer.calculate_delay() 中修改
def calculate_delay(sentence: str) -> float:
    base_delay = len(sentence) * MessageStreamer.TIME_PER_CHAR
    delay = max(MIN_DELAY, min(base_delay, MAX_DELAY))
    # 注释掉随机波动
    # random_offset = random.uniform(...)
    # return delay + random_offset
    return delay  # 直接返回，不加随机
```

### Q3: 某些句子很短，却等待很久？

**原因：** 这是 MIN_DELAY 的作用，保证最短延迟不会太快

**如果觉得慢：**
```python
MIN_DELAY = 0.3  # 从 0.5 改为 0.3
```

### Q4: 消息很多时，总耗时太长，用户等不了？

**解决方案 A：** 提高打字速度
```python
TIME_PER_CHAR = 0.05  # 减小
MIN_DELAY = 0.2
```

**解决方案 B：** 减少最大延迟
```python
MAX_DELAY = 2.0  # 从 5.0 改为 2.0
```

**解决方案 C：** 手动控制（只对某些情况流式，其他一次性发送）
```python
# 在 websocket_server.py 的 _stream_send_reply() 中
if len(sentences) > 5:  # 超过5句直接发送
    # 一次性发送整个回复
    reply = {"action": "send_private_msg", ...}
    await websocket.send(json.dumps(reply, ensure_ascii=False))
else:
    # 使用流式输出
    # ... 现有代码
```

### Q5: 大模型输出有多个空格的地方，如何处理？

**现象：**
```
？？？
你天也不找我了

还指望我主动？
```

其中间有空行，会被分成单独的 `？？？` `？？？` 而不是 `？？？`

**原因：** split_sentences() 会跳过空行

**解决方案：** 这实际上是正确的行为，避免了空白消息发送

### Q6: WebSocket 连接断开，消息会丢失吗？

**现象：** 流式发送中途连接断开

**处理机制：**
1. 代码会捕获异常
2. 自动降级为一次性发送
3. 日志记录异常信息

```python
# 看 websocket_server.py 的 _stream_send_reply()
except Exception as e:
    # 降级处理
    reply = {"action": "send_private_msg", ...}
    await websocket.send(json.dumps(reply, ensure_ascii=False))
```

## 日志解读

### 正常日志
```
[WebSocket] [3338366373] 开始流式发送回复，共 3 句
[WebSocket] [3338366373] 发送第 1/3 句: '？？？' (延迟: 0.62s)
[WebSocket] [3338366373] 发送第 2/3 句: '你天也不找我了' (延迟: 0.95s)
[WebSocket] [3338366373] 发送第 3/3 句: '烦死' (延迟: 0.65s)
[WebSocket] [3338366373] 流式发送完成
```
✅ 说明：流式发送成功

### 异常日志
```
[ERROR] 流式发送回复失败 [3338366373]: ...
[WARNING] 已降级为一次性发送 [3338366373]
```
⚠️ 说明：流式发送失败，已自动一次性发送整个回复

### 警告日志
```
[WARNING] 消息分割为空 [3338366373]
```
⚠️ 说明：回复文本为空，未发送任何消息

## 性能考虑

### 内存占用
- 每个 MessageStreamer 实例很小（仅保存配置）
- 不会对性能造成明显影响

### CPU 占用
- split_sentences() 使用正则表达式，性能良好
- calculate_delay() 只做简单数学运算
- asyncio.sleep() 不占用 CPU

### 网络
- 流式发送的总数据量不变
- 只是改变了时间分布（分散而非集中）
- 实际带宽使用更低

## 性能测试

如需测试流式输出的性能，运行：
```bash
python test_message_streamer.py
```

输出示例：
```
Test 1: 句子分割
Test 2: 延迟计算
Test 3: 流式输出模拟
Test 4: 真实场景演示

All tests completed!
Feature Summary:
  [OK] Sentence splitting
  [OK] Delay calculation
  [OK] Random variation
  [OK] Stream output
```

## 回滚方案

如果需要关闭流式输出功能，恢复原来的一次性发送：

**方案 A：注释掉流式发送调用**
```python
# 在 websocket_server.py 的 _handle_private_chat() 中
if bot_reply:
    # await self._stream_send_reply(websocket, user_qq, bot_reply)
    
    # 改回原来的方式
    reply = {
        "action": "send_private_msg",
        "params": {
            "user_id": user_qq,
            "message": bot_reply
        }
    }
    await websocket.send(json.dumps(reply, ensure_ascii=False))
```

**方案 B：删除整个 _stream_send_reply() 方法**
直接删除该方法，并使用方案 A 的代码替代

**方案 C：删除新增模块**
删除 `function/message_streamer.py` 并移除相关导入

## 监控和调试

### 实时监控
```bash
# 实时查看日志
tail -f data/logs/2026-06-29.log | grep "流式发送"
```

### 调试模式
在 message_streamer.py 中添加详细日志：
```python
def split_sentences(text: str) -> List[str]:
    print(f"[DEBUG] 待分割文本: {repr(text[:100])}")
    sentences = ...
    print(f"[DEBUG] 分割结果: {sentences}")
    return sentences
```

### 单元测试
```bash
python -m pytest test_message_streamer.py -v
```

## 联系和反馈

如遇到问题或有改进建议，请检查：
1. 日志文件是否有错误信息
2. 参数配置是否合理
3. 是否已重启服务生效

问题排查清单：
- [ ] 服务已重启
- [ ] 日志已检查
- [ ] 参数已验证
- [ ] 测试已运行
- [ ] 网络连接正常
