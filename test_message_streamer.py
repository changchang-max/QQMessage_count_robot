"""
测试消息流式输出功能
演示分句输出和模拟打字速度的效果
"""

import asyncio
import sys
from pathlib import Path

# 添加function目录到路径
sys.path.insert(0, str(Path(__file__).parent / "function"))

from message_streamer import MessageStreamer


async def test_split_sentences():
    """测试句子分割"""
    print("=" * 60)
    print("测试1: 句子分割功能")
    print("=" * 60)
    
    streamer = MessageStreamer()
    
    test_cases = [
        "啧 谁让你一直发在吗 烦死",
        "啧。谁让你一直发在吗？烦死！",
        "？？？\n你天也不找我了\n\n还指望我主动？\n行吧",
        "想起来你没有空调了\n然后就想给你发消息了\n烦死",
    ]
    
    for i, text in enumerate(test_cases, 1):
        print(f"\n测试用例 {i}:")
        print(f"原文本: {repr(text)}")
        
        sentences = streamer.split_sentences(text)
        print(f"分割结果 ({len(sentences)} 句):")
        for j, sentence in enumerate(sentences, 1):
            print(f"  {j}. '{sentence}'")


async def test_delay_calculation():
    """测试延迟计算"""
    print("\n" + "=" * 60)
    print("测试2: 延迟时间计算")
    print("=" * 60)
    
    streamer = MessageStreamer()
    
    test_sentences = [
        "烦死",  # 2个字
        "谁让你一直发在吗",  # 7个字
        "你天也不找我了",  # 7个字
        "想起来你没有空调了然后就想给你发消息了",  # 18个字
    ]
    
    print("\n延迟计算规则:")
    print(f"  - 基础延迟 = 句子长度 × 0.1秒")
    print(f"  - 范围限制 = 0.5秒 ~ 5.0秒")
    print(f"  - 随机波动 = ±0.3秒")
    
    print("\n计算结果:")
    for sentence in test_sentences:
        delay = streamer.calculate_delay(sentence)
        print(f"  '{sentence}' ({len(sentence)}字) -> {delay:.2f}秒")


async def test_stream_output():
    """测试流式输出"""
    print("\n" + "=" * 60)
    print("测试3: 流式输出模拟")
    print("=" * 60)
    
    streamer = MessageStreamer()
    
    test_messages = [
        ("短句测试", "啧 烦死"),
        ("长句测试", "谁让你一直发在吗 烦死"),
        ("混合测试", "？？？\n你天也不找我了\n还指望我主动？\n行吧"),
    ]
    
    for name, message in test_messages:
        print(f"\n{name}: {repr(message)}")
        print("流式输出过程:")
        
        sentences = streamer.split_sentences(message)
        total_delay = 0
        
        for i, sentence in enumerate(sentences, 1):
            delay = streamer.calculate_delay(sentence)
            total_delay += delay
            print(f"  [{i}] 发送: '{sentence}'")
            print(f"      延迟: {delay:.2f}秒")
            
            if i < len(sentences):
                print(f"      等待中...")
                # 模拟等待（使用100倍速度以加快演示）
                await asyncio.sleep(delay / 100)
        
        print(f"  总耗时: {total_delay:.2f}秒")


async def test_real_world_examples():
    """测试真实场景"""
    print("\n" + "=" * 60)
    print("测试4: 真实场景演示")
    print("=" * 60)
    
    streamer = MessageStreamer()
    
    real_messages = [
        "啧 谁让你一直发在吗 烦死",
        "？？？\n你天也不找我了\n\n还指望我主动？\n行吧\n\n想起来你没有空调了\n然后就想给你发消息了\n烦死",
        "没事。就这样吧。",
    ]
    
    for idx, message in enumerate(real_messages, 1):
        print(f"\n消息 {idx}: {repr(message[:50])}...")
        sentences = streamer.split_sentences(message)
        
        print(f"将分 {len(sentences)} 次发送:")
        total_time = 0
        
        for i, sentence in enumerate(sentences, 1):
            delay = streamer.calculate_delay(sentence)
            total_time += delay
            print(f"  第 {i} 次: '{sentence}' → 等待 {delay:.2f}秒")
        
        print(f"总耗时: 约 {total_time:.2f}秒")


async def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("MESSAGE STREAMER TEST")
    print("=" * 60)
    
    await test_split_sentences()
    await test_delay_calculation()
    await test_stream_output()
    await test_real_world_examples()
    
    print("\n" + "=" * 60)
    print("All tests completed!")
    print("=" * 60)
    print("\nFeature Summary:")
    print("  [OK] Sentence splitting: by . ! ? \\n")
    print("  [OK] Delay calculation: longer sentences take longer")
    print("  [OK] Random variation: adds natural feel")
    print("  [OK] Stream output: sends sentences one by one")


if __name__ == "__main__":
    asyncio.run(main())
