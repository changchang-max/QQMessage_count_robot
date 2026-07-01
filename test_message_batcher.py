#!/usr/bin/env python3
"""
消息批处理器测试脚本
测试MessageBatcher的消息合并功能
"""

import asyncio
import sys
import os

# 设置Windows控制台编码为UTF-8
if sys.platform == "win32":
    import codecs
    sys.stdout = codecs.getwriter("utf-8")(sys.stdout.buffer, "strict")
    sys.stderr = codecs.getwriter("utf-8")(sys.stderr.buffer, "strict")

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from function.message_batcher import MessageBatcher


async def test_single_message():
    """测试单条消息的情况"""
    print("\n=== 测试1: 单条消息 ===")
    
    batch_processed = False
    batch_data = {}
    
    async def on_batch_ready(user_qq, combined_message, first_timestamp, message_count):
        nonlocal batch_processed, batch_data
        batch_processed = True
        batch_data = {
            "user_qq": user_qq,
            "combined_message": combined_message,
            "first_timestamp": first_timestamp,
            "message_count": message_count
        }
        print(f"✓ 批次已处理: 用户={user_qq}, 消息数={message_count}, 内容='{combined_message}'")
    
    batcher = MessageBatcher(batch_wait_time=1.0)
    batcher.on_batch_ready = on_batch_ready
    
    # 发送一条消息
    await batcher.add_message(12345, "你好", "10:00:00")
    
    # 等待批处理完成
    await asyncio.sleep(1.2)
    
    assert batch_processed, "批次未被处理"
    assert batch_data["user_qq"] == 12345
    assert batch_data["message_count"] == 1
    assert batch_data["combined_message"] == "你好"
    
    print("✓ 测试1通过")


async def test_multiple_messages():
    """测试连续多条消息的情况"""
    print("\n=== 测试2: 连续多条消息 ===")
    
    batch_processed = False
    batch_data = {}
    
    async def on_batch_ready(user_qq, combined_message, first_timestamp, message_count):
        nonlocal batch_processed, batch_data
        batch_processed = True
        batch_data = {
            "user_qq": user_qq,
            "combined_message": combined_message,
            "first_timestamp": first_timestamp,
            "message_count": message_count
        }
        print(f"✓ 批次已处理: 用户={user_qq}, 消息数={message_count}")
        print(f"  合并消息: '{combined_message}'")
    
    batcher = MessageBatcher(batch_wait_time=1.0)
    batcher.on_batch_ready = on_batch_ready
    
    # 快速发送多条消息
    await batcher.add_message(12345, "第一条消息", "10:00:00")
    await asyncio.sleep(0.3)
    
    await batcher.add_message(12345, "第二条消息", "10:00:01")
    await asyncio.sleep(0.3)
    
    await batcher.add_message(12345, "第三条消息", "10:00:02")
    
    # 等待批处理完成（从最后一条消息开始计时）
    await asyncio.sleep(1.2)
    
    assert batch_processed, "批次未被处理"
    assert batch_data["user_qq"] == 12345
    assert batch_data["message_count"] == 3
    assert "第一条消息" in batch_data["combined_message"]
    assert "第二条消息" in batch_data["combined_message"]
    assert "第三条消息" in batch_data["combined_message"]
    
    print("✓ 测试2通过")


async def test_multiple_users():
    """测试多个用户同时发送消息"""
    print("\n=== 测试3: 多用户消息 ===")
    
    processed_batches = []
    
    async def on_batch_ready(user_qq, combined_message, first_timestamp, message_count):
        processed_batches.append({
            "user_qq": user_qq,
            "combined_message": combined_message,
            "message_count": message_count
        })
        print(f"✓ 批次已处理: 用户={user_qq}, 消息数={message_count}")
    
    batcher = MessageBatcher(batch_wait_time=1.0)
    batcher.on_batch_ready = on_batch_ready
    
    # 两个用户同时发送消息
    await batcher.add_message(12345, "用户1消息1", "10:00:00")
    await batcher.add_message(67890, "用户2消息1", "10:00:00")
    
    await asyncio.sleep(0.3)
    
    await batcher.add_message(12345, "用户1消息2", "10:00:01")
    await batcher.add_message(67890, "用户2消息2", "10:00:01")
    
    # 等待所有批处理完成
    await asyncio.sleep(1.5)
    
    assert len(processed_batches) == 2, f"应该处理2个批次，实际处理了{len(processed_batches)}个"
    
    # 验证每个用户的消息都被正确合并
    user1_batch = next((b for b in processed_batches if b["user_qq"] == 12345), None)
    user2_batch = next((b for b in processed_batches if b["user_qq"] == 67890), None)
    
    assert user1_batch is not None, "用户1的批次未找到"
    assert user2_batch is not None, "用户2的批次未找到"
    assert user1_batch["message_count"] == 2
    assert user2_batch["message_count"] == 2
    
    print("✓ 测试3通过")


async def test_timer_reset():
    """测试定时器重置功能"""
    print("\n=== 测试4: 定时器重置 ===")
    
    batch_processed = False
    start_time = asyncio.get_event_loop().time()
    
    async def on_batch_ready(user_qq, combined_message, first_timestamp, message_count):
        nonlocal batch_processed
        batch_processed = True
        elapsed = asyncio.get_event_loop().time() - start_time
        print(f"✓ 批次已处理: 用户={user_qq}, 消息数={message_count}, 耗时={elapsed:.2f}秒")
    
    batcher = MessageBatcher(batch_wait_time=1.0)
    batcher.on_batch_ready = on_batch_ready
    
    # 每隔0.6秒发送一条消息（小于1.0秒的等待时间）
    await batcher.add_message(12345, "消息1", "10:00:00")
    await asyncio.sleep(0.6)
    
    await batcher.add_message(12345, "消息2", "10:00:01")
    await asyncio.sleep(0.6)
    
    await batcher.add_message(12345, "消息3", "10:00:02")
    
    # 等待批处理完成
    await asyncio.sleep(1.5)
    
    elapsed = asyncio.get_event_loop().time() - start_time
    
    assert batch_processed, "批次未被处理"
    # 应该在约2.8秒后处理（0 + 0.6 + 0.6 + 1.0 + 0.5缓冲）
    assert elapsed >= 2.0, f"定时器重置失败，过早处理: {elapsed:.2f}秒"
    
    print("✓ 测试4通过")


async def test_get_batch_info():
    """测试获取批次信息"""
    print("\n=== 测试5: 获取批次信息 ===")
    
    batcher = MessageBatcher(batch_wait_time=2.0)
    
    # 添加消息但不等待处理
    await batcher.add_message(12345, "消息1", "10:00:00")
    await asyncio.sleep(0.1)
    await batcher.add_message(12345, "消息2", "10:00:01")
    
    # 获取待处理批次
    pending = batcher.get_pending_batches()
    print(f"待处理批次: {pending}")
    assert 12345 in pending, "用户12345的批次应该在待处理列表中"
    
    # 获取批次详细信息
    info = batcher.get_batch_info(12345)
    print(f"批次信息: {info}")
    assert info is not None, "应该能获取到批次信息"
    assert info["message_count"] == 2
    assert info["user_qq"] == 12345
    
    print("✓ 测试5通过")


async def main():
    """运行所有测试"""
    print("开始测试消息批处理器...")
    print("=" * 50)
    
    try:
        await test_single_message()
        await test_multiple_messages()
        await test_multiple_users()
        await test_timer_reset()
        await test_get_batch_info()
        
        print("\n" + "=" * 50)
        print("✓ 所有测试通过！")
        print("=" * 50)
    
    except AssertionError as e:
        print(f"\n✗ 测试失败: {e}")
        return 1
    except Exception as e:
        print(f"\n✗ 测试异常: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
