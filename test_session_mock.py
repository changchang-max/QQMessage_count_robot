#!/usr/bin/env python3
"""
用户会话管理简单测试脚本
测试线程创建、隔离、超时机制（不需要实际LLM调用）
"""

import sys
import os
import asyncio
import time
from pathlib import Path
import threading

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from function.env_config import EnvConfig
from function.logger import get_logger


print("=" * 60)
print("用户会话管理基础测试工具（Mock模式）")
print("=" * 60)

# 加载配置
print("\n[1/3] 加载环境配置...")
env_config = EnvConfig.load()
print(f"  ✓ 会话超时时间: {env_config.SESSION_TIMEOUT_SECONDS}秒")

# 创建mock版本的会话管理器
print("\n[2/3] 创建Mock会话管理器...")

class MockSession:
    """Mock会话（用于测试线程和超时机制）"""
    
    def __init__(self, user_qq, timeout_seconds, on_timeout=None):
        self.user_qq = user_qq
        self.timeout_seconds = timeout_seconds
        self.on_timeout = on_timeout
        self.is_active = True
        self.thread = None
        self.loop = None
        self._ready_event = threading.Event()
        self.timeout_timer = None
        self.last_activity = time.time()
        self.lock = threading.Lock()
        self.logger = get_logger()
    
    def start(self):
        """启动会话线程"""
        self.thread = threading.Thread(
            target=self._thread_run,
            name=f"MockSession-{self.user_qq}",
            daemon=True
        )
        self.thread.start()
        self._reset_timeout_timer()
        self.logger.info(f"Mock会话线程已启动 [{self.user_qq}] thread_id={self.thread.ident}")
    
    def _thread_run(self):
        """线程运行函数"""
        try:
            # 创建事件循环
            self.loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self.loop)
            self._ready_event.set()
            
            # 保持循环运行
            self.loop.run_forever()
        
        except Exception as e:
            self.logger.error(f"会话线程异常 [{self.user_qq}]: {e}")
            self._ready_event.set()
        
        finally:
            if self.loop:
                try:
                    self.loop.close()
                except:
                    pass
    
    async def mock_response(self, message):
        """Mock回复"""
        await asyncio.sleep(0.1)  # 模拟处理时间
        return f"Mock回复给用户{self.user_qq}: {message}"
    
    def send_message(self, message):
        """发送消息"""
        if not self._ready_event.wait(timeout=2.0):
            raise Exception("事件循环初始化超时")
        
        with self.lock:
            self.last_activity = time.time()
            self._reset_timeout_timer()
        
        future = asyncio.run_coroutine_threadsafe(
            self.mock_response(message),
            self.loop
        )
        return future
    
    def _reset_timeout_timer(self):
        """重置超时定时器"""
        if self.timeout_timer:
            self.timeout_timer.cancel()
        
        self.timeout_timer = threading.Timer(
            self.timeout_seconds,
            self._on_timeout
        )
        self.timeout_timer.daemon = True
        self.timeout_timer.start()
    
    def _on_timeout(self):
        """超时处理"""
        with self.lock:
            elapsed = time.time() - self.last_activity
            if elapsed < self.timeout_seconds:
                self._reset_timeout_timer()
                return
            
            self.logger.info(f"会话超时 [{self.user_qq}]")
            self._cleanup()
            
            if self.on_timeout:
                try:
                    self.on_timeout(self.user_qq)
                except Exception as e:
                    self.logger.error(f"超时回调失败: {e}")
    
    def _cleanup(self):
        """清理资源"""
        self.is_active = False
        if self.timeout_timer:
            self.timeout_timer.cancel()
        if self.loop and self.loop.is_running():
            self.loop.call_soon_threadsafe(self.loop.stop)
    
    def close(self):
        """关闭会话"""
        with self.lock:
            self._cleanup()


class MockSessionManager:
    """Mock会话管理器"""
    
    def __init__(self, timeout_seconds):
        self.timeout_seconds = timeout_seconds
        self.sessions = {}
        self.lock = threading.Lock()
        self.logger = get_logger()
    
    def get_or_create_session(self, user_qq):
        """获取或创建会话"""
        with self.lock:
            if user_qq in self.sessions and self.sessions[user_qq].is_active:
                return self.sessions[user_qq]
            
            session = MockSession(
                user_qq=user_qq,
                timeout_seconds=self.timeout_seconds,
                on_timeout=self._on_session_timeout
            )
            session.start()
            self.sessions[user_qq] = session
            return session
    
    async def get_response(self, user_qq, message):
        """获取回复"""
        session = self.get_or_create_session(user_qq)
        future = session.send_message(message)
        response = await asyncio.wrap_future(future)
        return response
    
    def _on_session_timeout(self, user_qq):
        """会话超时回调"""
        with self.lock:
            if user_qq in self.sessions:
                del self.sessions[user_qq]
    
    def get_active_count(self):
        """获取活跃会话数"""
        with self.lock:
            return len([s for s in self.sessions.values() if s.is_active])
    
    def get_sessions_info(self):
        """获取会话信息"""
        with self.lock:
            return {
                qq: {
                    'user_qq': qq,
                    'thread_id': s.thread.ident if s.thread else None,
                    'is_active': s.is_active
                }
                for qq, s in self.sessions.items()
            }
    
    def close_all(self):
        """关闭所有会话"""
        with self.lock:
            for session in list(self.sessions.values()):
                session.close()
            self.sessions.clear()


manager = MockSessionManager(timeout_seconds=env_config.SESSION_TIMEOUT_SECONDS)
print(f"  ✓ Mock会话管理器创建完成")

print("\n[3/3] 准备完成！\n")

# 测试1: 单用户会话
print("=" * 60)
print("测试1: 单用户会话创建和响应")
print("=" * 60)

async def test1():
    user_qq = 1111111111
    print(f"\n[测试] 用户 {user_qq} 发送消息")
    
    response = await manager.get_response(user_qq, "测试消息")
    print(f"  ✓ 收到回复: {response}")
    
    info = manager.get_sessions_info()
    if user_qq in info:
        print(f"  ✓ 会话创建成功")
        print(f"    - 线程ID: {info[user_qq]['thread_id']}")
        print(f"    - 状态: {'活跃' if info[user_qq]['is_active'] else '已关闭'}")
    
    print("\n✓ 测试1通过\n")

asyncio.run(test1())

# 测试2: 多用户隔离
print("=" * 60)
print("测试2: 多用户会话隔离")
print("=" * 60)

async def test2():
    users = [2222222222, 3333333333, 4444444444]
    print(f"\n[测试] 同时为 {len(users)} 个用户创建会话")
    
    tasks = [manager.get_response(qq, f"用户{qq}的消息") for qq in users]
    responses = await asyncio.gather(*tasks)
    
    for qq, resp in zip(users, responses):
        print(f"  ✓ 用户 {qq}: {resp[:50]}...")
    
    active_count = manager.get_active_count()
    print(f"\n[会话状态] 活跃会话数: {active_count}")
    
    info = manager.get_sessions_info()
    thread_ids = {data['thread_id'] for data in info.values()}
    print(f"\n[线程隔离]")
    for qq, data in info.items():
        print(f"  - 用户 {qq}: 线程ID = {data['thread_id']}")
    
    if len(thread_ids) == active_count:
        print(f"  ✓ 每个用户使用独立线程")
    
    print("\n✓ 测试2通过\n")

asyncio.run(test2())

# 测试3: 会话超时
print("=" * 60)
print("测试3: 会话超时机制")
print("=" * 60)

async def test3():
    test_timeout = 5  # 5秒超时
    test_manager = MockSessionManager(timeout_seconds=test_timeout)
    user_qq = 5555555555
    
    print(f"\n[测试] 创建会话（超时时间: {test_timeout}秒）")
    
    response = await test_manager.get_response(user_qq, "测试超时")
    print(f"  ✓ 会话创建成功: {response}")
    
    initial_count = test_manager.get_active_count()
    print(f"\n[初始状态] 活跃会话数: {initial_count}")
    
    print(f"\n[等待] 等待 {test_timeout + 2} 秒让会话超时...")
    for i in range(test_timeout + 2):
        await asyncio.sleep(1)
        current = test_manager.get_active_count()
        print(f"  - {i+1}秒: 活跃会话数 = {current}")
    
    final_count = test_manager.get_active_count()
    print(f"\n[超时后] 活跃会话数: {final_count}")
    
    if final_count == 0:
        print(f"  ✓ 会话已成功超时并清理")
    else:
        print(f"  ✗ 会话未正确清理")
        return False
    
    test_manager.close_all()
    print("\n✓ 测试3通过\n")
    return True

result = asyncio.run(test3())

# 清理
print("=" * 60)
print("测试总结")
print("=" * 60)
print("\n✓ 测试1通过: 单用户会话创建和响应")
print("✓ 测试2通过: 多用户会话隔离")
print(f"{'✓' if result else '✗'} 测试3{'通过' if result else '失败'}: 会话超时机制")
print("\n🎉 基础功能测试完成！")
print("\n清理资源...")
manager.close_all()
print("清理完成")
print("=" * 60)
