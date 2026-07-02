# 心跳机制独立线程修复说明

## 问题描述

原有的心跳监控机制存在以下问题：

1. **心跳与大模型调用共享同一事件循环**：心跳监控运行在主asyncio事件循环中，与WebSocket消息处理、大模型API调用共享同一个事件循环
2. **大模型阻塞导致心跳失效**：当大模型API调用阻塞或耗时较长时，整个事件循环被阻塞，心跳的`_cycle`方法无法及时执行
3. **邮件告警无法发送**：即使心跳超时，由于事件循环阻塞，邮件发送代码也无法执行

## 解决方案

### 核心改进：独立线程运行

将心跳监控从asyncio事件循环迁移到独立的Python线程中：

1. **独立线程**：使用`threading.Thread`创建守护线程运行心跳监控
2. **线程安全**：使用`threading.Lock`保护共享状态变量
3. **跨线程通信**：使用`asyncio.run_coroutine_threadsafe`实现从心跳线程向主事件循环发送WebSocket消息

### 修改的文件

#### 1. `function/heartbeat.py`

**主要改动：**

```python
# 原有实现（asyncio）
async def _cycle(self):
    while self._running:
        await asyncio.sleep(1)
        # 心跳逻辑...

# 新实现（独立线程）
def _run_thread(self):
    """独立线程运行的心跳监控循环"""
    while self._running:
        time.sleep(1)  # 使用time.sleep而非asyncio.sleep
        # 心跳逻辑...
```

**关键特性：**

- 使用`threading.Lock`保护所有共享状态访问
- `notify()`和`notify_reply()`方法使用锁确保线程安全
- 邮件发送在独立线程中执行，不受主线程阻塞影响
- 添加日志去重机制，避免频繁日志干扰

#### 2. `function/websocket_server.py`

**主要改动：**

```python
# 在start方法中保存主事件循环引用
async def start(self):
    self._main_loop = asyncio.get_event_loop()
    # ...

# 心跳告警发送改为线程安全方式
def _heartbeat_send_alert(self):
    # 使用run_coroutine_threadsafe从独立线程向主事件循环提交任务
    asyncio.run_coroutine_threadsafe(
        ws.send(json.dumps(action, ensure_ascii=False)),
        self._main_loop
    )
```

**关键特性：**

- 保存主事件循环引用供心跳线程使用
- 使用`asyncio.run_coroutine_threadsafe`确保跨线程通信安全
- 邮件发送`_heartbeat_send_email()`保持同步调用，在心跳线程中执行

## 技术细节

### 1. 线程安全机制

所有共享状态变量的访问都使用锁保护：

```python
with self._lock:
    self._elapsed += 1
    current_state = self._state
    current_elapsed = self._elapsed
```

### 2. 跨线程消息发送

心跳告警需要通过WebSocket发送消息，但WebSocket在主事件循环中：

```python
# 错误方式（会失败）
asyncio.create_task(ws.send(...))  # 在子线程中无法创建task

# 正确方式
asyncio.run_coroutine_threadsafe(
    ws.send(...),
    main_loop  # 指定目标事件循环
)
```

### 3. 邮件发送的独立性

邮件发送使用同步方法，直接在心跳线程中执行：

```python
def _heartbeat_send_email(self):
    """在心跳独立线程中执行"""
    send_email(
        subject="QQ机器人心跳告警",
        content="心跳告警已发送但未收到目标用户回复，请检查机器人状态。"
    )
```

这确保即使主线程完全阻塞，邮件仍能发送。

## 测试验证

### 测试脚本

提供了两个测试脚本：

1. **`test_heartbeat_quick.py`** - 快速测试（7秒完成）
2. **`test_heartbeat_threading.py`** - 完整测试（包含阻塞测试）

### 运行测试

```bash
# 快速测试
python test_heartbeat_quick.py

# 完整测试
python test_heartbeat_threading.py
```

### 预期结果

测试应显示：
- ✓ 告警已发送
- ✓ 邮件已发送
- ✓ 心跳状态正常切换
- ✓ 主线程阻塞时心跳仍正常工作

## 配置说明

心跳相关配置项（`config.py` / `environment.env`）：

```python
# 心跳间隔（秒）- 多久未收到消息时触发告警
HEARTBEAT_INTERVAL = 300  # 默认5分钟

# 回复超时（秒）- 发送告警后多久未收到回复时发送邮件
HEARTBEAT_REPLY_TIMEOUT = 120  # 默认2分钟

# 告警群号
HEARTBEAT_GROUP_ID = 123456789

# 告警目标QQ
HEARTBEAT_TARGET_QQ = 987654321

# 告警消息
HEARTBEAT_SEND_MESSAGE = "心跳告警: 机器人超过5分钟未收到消息，请回复以确认正常运行。"

# 邮箱配置
EMAIL_SENDER = "your_email@qq.com"
EMAIL_RECEIVER = "receiver@qq.com"
EMAIL_AUTH_CODE = "your_qq_email_auth_code"
```

## 优势对比

| 特性 | 原实现（asyncio） | 新实现（独立线程） |
|------|------------------|-------------------|
| 运行环境 | 主事件循环 | 独立线程 |
| 大模型阻塞影响 | 会被阻塞 | 不受影响 |
| 邮件发送可靠性 | 低（依赖事件循环） | 高（独立执行） |
| 资源开销 | 低 | 稍高（额外线程） |
| 线程安全 | 不需要 | 需要锁保护 |
| 实时性 | 受阻塞影响 | 始终保证1秒精度 |

## 注意事项

1. **线程安全**：所有访问共享状态的代码必须使用锁
2. **事件循环引用**：WebSocket服务器需要在启动时保存事件循环引用
3. **守护线程**：心跳线程设为守护线程，程序退出时自动清理
4. **日志去重**：添加了日志去重机制，避免频繁的心跳日志

## 兼容性

- 保持了原有的API接口，`start()`和`stop()`仍支持async调用
- 添加了`start_sync()`和`stop_sync()`用于同步调用
- 回调接口保持不变，向后兼容

## 故障排查

### 问题：心跳未触发告警

检查项：
1. 配置是否正确（HEARTBEAT_INTERVAL、HEARTBEAT_GROUP_ID等）
2. 日志中是否有"心跳监控已启动 (独立线程)"
3. 是否有收到消息（会重置计时器）

### 问题：邮件未发送

检查项：
1. 邮箱配置是否正确（EMAIL_SENDER、EMAIL_AUTH_CODE等）
2. QQ邮箱授权码是否有效
3. 日志中是否有"心跳: 开始发送邮件..."

### 问题：WebSocket消息未发送

检查项：
1. WebSocket连接是否正常
2. 日志中是否有"WebSocket未连接或事件循环未初始化"
3. 主事件循环是否已保存引用

## 总结

通过将心跳监控迁移到独立线程，彻底解决了大模型调用阻塞导致心跳失效的问题。新实现确保：

- ✓ 心跳始终准时运行（1秒精度）
- ✓ 大模型阻塞不影响心跳检测
- ✓ 邮件告警可靠发送
- ✓ 线程安全保证数据一致性
- ✓ 向后兼容原有接口

---

**修复日期：** 2026-07-02  
**修复人员：** AI Assistant  
**影响范围：** `function/heartbeat.py`, `function/websocket_server.py`
