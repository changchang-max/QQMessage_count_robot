#!/usr/bin/env python3
"""
测试心跳机制的独立线程运行
验证心跳是否不会被主线程阻塞
"""

import time
import sys
import os

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from function.heartbeat import HeartbeatMonitor
from function.logger import get_logger

logger = get_logger()

def test_heartbeat_independent_thread():
    """测试心跳监控在独立线程中运行"""
    
    print("\n" + "=" * 60)
    print("测试：心跳独立线程机制")
    print("=" * 60)
    
    # 创建心跳监控器（设置较短的超时时间用于测试）
    heartbeat = HeartbeatMonitor(interval=10, reply_timeout=5)
    
    alert_sent = False
    email_sent = False
    
    def mock_send_alert():
        nonlocal alert_sent
        alert_sent = True
        print("[MOCK] 告警消息已发送")
        logger.info("[测试] 模拟发送告警消息")
        return (123456, 999999, "测试告警")
    
    def mock_send_email():
        nonlocal email_sent
        email_sent = True
        print("[MOCK] 邮件告警已发送")
        logger.info("[测试] 模拟发送邮件")
    
    heartbeat.on_send_alert = mock_send_alert
    heartbeat.on_send_email = mock_send_email
    
    # 启动心跳监控
    heartbeat.start_sync()
    
    print("\n步骤1: 心跳启动，等待10秒触发告警...")
    print(f"当前状态: {heartbeat.state}")
    
    # 模拟主线程阻塞（例如大模型调用）
    print("\n步骤2: 模拟主线程阻塞5秒（例如大模型调用）...")
    time.sleep(5)
    print("主线程阻塞结束")
    
    # 继续等待，直到触发告警
    print("\n步骤3: 继续等待，直到触发告警...")
    time.sleep(6)  # 总共11秒，应该触发告警
    
    # 检查告警是否发送
    if alert_sent:
        print(f"\n✓ 告警已发送 (状态: {heartbeat.state})")
    else:
        print(f"\n✗ 告警未发送 (状态: {heartbeat.state})")
        return False
    
    # 等待回复超时
    print("\n步骤4: 等待回复超时（5秒）...")
    time.sleep(6)
    
    # 检查邮件是否发送
    if email_sent:
        print(f"\n✓ 邮件已发送 (状态: {heartbeat.state})")
    else:
        print(f"\n✗ 邮件未发送 (状态: {heartbeat.state})")
        return False
    
    # 模拟收到消息，恢复监控
    print("\n步骤5: 模拟收到消息...")
    heartbeat.notify()
    time.sleep(1)
    print(f"当前状态: {heartbeat.state}")
    
    if heartbeat.state == "MONITORING":
        print("✓ 心跳已恢复监控状态")
    else:
        print("✗ 心跳未能恢复监控状态")
        return False
    
    # 停止心跳
    print("\n步骤6: 停止心跳监控...")
    heartbeat.stop_sync()
    time.sleep(1)
    
    print("\n" + "=" * 60)
    print("测试完成！心跳机制运行正常。")
    print("=" * 60)
    return True


def test_heartbeat_with_blocking():
    """测试心跳在主线程严重阻塞时仍能工作"""
    
    print("\n" + "=" * 60)
    print("测试：主线程严重阻塞时心跳仍正常工作")
    print("=" * 60)
    
    heartbeat = HeartbeatMonitor(interval=5, reply_timeout=3)
    
    alert_count = [0]
    email_count = [0]
    
    def mock_send_alert():
        alert_count[0] += 1
        print(f"[MOCK] 告警 #{alert_count[0]} 已发送")
        return (123456, 999999, "测试告警")
    
    def mock_send_email():
        email_count[0] += 1
        print(f"[MOCK] 邮件 #{email_count[0]} 已发送")
    
    heartbeat.on_send_alert = mock_send_alert
    heartbeat.on_send_email = mock_send_email
    
    heartbeat.start_sync()
    
    print("\n步骤1: 启动心跳，主线程立即阻塞15秒...")
    print("（在此期间心跳应该触发告警和邮件）")
    
    # 主线程严重阻塞15秒
    time.sleep(15)
    
    print("\n主线程阻塞结束")
    print(f"告警次数: {alert_count[0]}")
    print(f"邮件次数: {email_count[0]}")
    print(f"当前状态: {heartbeat.state}")
    
    # 验证结果
    success = True
    if alert_count[0] >= 1:
        print("✓ 告警已发送（即使主线程阻塞）")
    else:
        print("✗ 告警未发送")
        success = False
    
    if email_count[0] >= 1:
        print("✓ 邮件已发送（即使主线程阻塞）")
    else:
        print("✗ 邮件未发送")
        success = False
    
    heartbeat.stop_sync()
    
    print("\n" + "=" * 60)
    if success:
        print("测试通过！心跳在主线程阻塞时仍能正常工作。")
    else:
        print("测试失败！心跳可能受到主线程阻塞影响。")
    print("=" * 60)
    
    return success


if __name__ == "__main__":
    print("\n开始测试心跳独立线程机制...\n")
    
    # 运行测试1
    result1 = test_heartbeat_independent_thread()
    time.sleep(2)
    
    # 运行测试2
    result2 = test_heartbeat_with_blocking()
    
    # 总结
    print("\n\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    print(f"测试1 (基本功能): {'通过 ✓' if result1 else '失败 ✗'}")
    print(f"测试2 (抗阻塞能力): {'通过 ✓' if result2 else '失败 ✗'}")
    
    if result1 and result2:
        print("\n所有测试通过！心跳机制已成功实现独立线程运行。")
        sys.exit(0)
    else:
        print("\n部分测试失败，请检查心跳实现。")
        sys.exit(1)
