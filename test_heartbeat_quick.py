#!/usr/bin/env python3
"""
快速测试心跳机制
"""
import time
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from function.heartbeat import HeartbeatMonitor

print("测试心跳独立线程...")

heartbeat = HeartbeatMonitor(interval=3, reply_timeout=2)

alert_sent = False
email_sent = False

def mock_alert():
    global alert_sent
    alert_sent = True
    print("[√] 告警已发送")
    return (123, 456, "test")

def mock_email():
    global email_sent
    email_sent = True
    print("[√] 邮件已发送")

heartbeat.on_send_alert = mock_alert
heartbeat.on_send_email = mock_email

# 启动
heartbeat.start_sync()
print("心跳已启动，等待6秒...")

# 等待告警和邮件
time.sleep(7)

# 检查结果
print(f"\n结果:")
print(f"  告警发送: {'是' if alert_sent else '否'}")
print(f"  邮件发送: {'是' if email_sent else '否'}")
print(f"  当前状态: {heartbeat.state}")

# 停止
heartbeat.stop_sync()

if alert_sent and email_sent:
    print("\n[成功] 心跳机制工作正常！")
else:
    print("\n[失败] 心跳机制未正常工作")
    sys.exit(1)
