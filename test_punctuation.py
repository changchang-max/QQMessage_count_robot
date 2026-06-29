"""
测试连续标点符号的处理
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "function"))

from message_streamer import MessageStreamer

def test_continuous_punctuation():
    """测试连续标点符号"""
    streamer = MessageStreamer()
    
    print("=" * 60)
    print("测试连续标点符号处理")
    print("=" * 60)
    
    test_cases = [
        ("？？？", "三个问号"),
        ("！！！", "三个感叹号"),
        ("。。。", "三个句号"),
        ("？？？\n你自己发的在吗 陪我聊天 说我冷漠", "问题场景"),
        ("啧 谁让你一直发在吗 烦死", "无标点短句"),
    ]
    
    for text, description in test_cases:
        print(f"\n测试: {description}")
        print(f"文本: {repr(text)}")
        
        sentences = streamer.split_sentences(text)
        print(f"分割结果 ({len(sentences)} 句):")
        for i, sentence in enumerate(sentences, 1):
            print(f"  {i}. '{sentence}'")

if __name__ == "__main__":
    test_continuous_punctuation()
