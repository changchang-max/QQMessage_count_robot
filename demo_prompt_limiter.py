#!/usr/bin/env python3
"""
提示词层面回复限制演示脚本
展示如何通过修改 System Prompt 来限制大模型的回复长度
"""

from function.prompt_limiter import (
    PromptLimiter, 
    PromptResponseMode,
    SystemPromptBuilder,
    apply_response_constraint
)


def demo_constraint_text():
    """演示：查看不同模式的约束文本"""
    print("=" * 80)
    print("【演示1】查看不同模式的约束文本")
    print("=" * 80)
    
    for mode in PromptResponseMode:
        print(f"\n【{mode.value.upper()}模式】")
        print("-" * 80)
        limiter = PromptLimiter(mode)
        constraint = limiter.get_response_constraint()
        print(constraint)


def demo_system_prompt():
    """演示：完整的 System Prompt 示例"""
    print("\n" + "=" * 80)
    print("【演示2】System Prompt 示例")
    print("=" * 80)
    
    # 模拟基础 Prompt
    base_prompt = """# 角色设定
你是一个友好的 AI 助手，名叫 小助。

## 个性特征
- 热情开朗
- 喜欢帮助别人
- 有幽默感

# 用户相关记忆
- 用户喜欢聊天
- 最近在学习编程
"""
    
    print("\n【基础 Prompt】")
    print("-" * 80)
    print(base_prompt)
    
    # 应用不同模式的约束
    for mode in PromptResponseMode:
        print(f"\n【加入 {mode.value.upper()} 模式约束后的完整 Prompt】")
        print("-" * 80)
        full_prompt = apply_response_constraint(base_prompt, mode)
        print(full_prompt[:500])  # 只显示前 500 字
        print(f"... (共 {len(full_prompt)} 字)")


def demo_config_info():
    """演示：查看配置信息"""
    print("\n" + "=" * 80)
    print("【演示3】模式配置信息对比")
    print("=" * 80)
    
    builder = SystemPromptBuilder()
    
    for mode in PromptResponseMode:
        builder.set_mode(mode)
        info = builder.get_config_info()
        
        print(f"\n【{mode.value.upper()} 模式】")
        print("-" * 80)
        for key, value in info.items():
            print(f"{key:15}: {value}")


def demo_usage_example():
    """演示：实际使用示例"""
    print("\n" + "=" * 80)
    print("【演示4】实际使用示例（代码）")
    print("=" * 80)
    
    example_code = '''
# 示例 1: 快速应用约束
from function.prompt_limiter import apply_response_constraint, PromptResponseMode

base_prompt = "你是一个 AI 助手..."
full_prompt = apply_response_constraint(base_prompt, PromptResponseMode.NORMAL)
# 现在 full_prompt 包含了回复长度约束


# 示例 2: 使用 PromptLimiter
from function.prompt_limiter import PromptLimiter, PromptResponseMode

limiter = PromptLimiter(PromptResponseMode.NORMAL)

# 查看当前约束
constraint = limiter.get_response_constraint()

# 切换模式
limiter.set_mode(PromptResponseMode.STRICT)

# 获取配置信息
info = limiter.get_config_info()
print(info)
# {
#     "mode": "strict",
#     "sentence_range": "1 句",
#     "char_limit": "50 字",
#     "description": "严格模式，极简回复风格"
# }


# 示例 3: 在 AgentPool 中使用
from function.agent_pool import AgentPool
from function.prompt_limiter import PromptResponseMode

# 创建 AgentPool 实例
pool = AgentPool(...)

# 查看当前模式
info = pool.get_response_mode_info()
print(info)

# 切换模式（自动重建Agent）
pool.set_response_mode(PromptResponseMode.STRICT)

# 生成回复（使用新的 System Prompt）
response = await pool.get_agent_response(user_qq, message)
# 大模型会根据新的 System Prompt 生成简洁回复


# 示例 4: 根据时间动态调整
from datetime import datetime
from function.prompt_limiter import PromptResponseMode

def adjust_by_time(pool):
    hour = datetime.now().hour
    if 9 <= hour <= 17:
        pool.set_response_mode(PromptResponseMode.STRICT)     # 工作时间
    elif 18 <= hour <= 23:
        pool.set_response_mode(PromptResponseMode.NORMAL)     # 休闲时间
    else:
        pool.set_response_mode(PromptResponseMode.RELAXED)    # 晚夜时间

adjust_by_time(pool)
'''
    
    print(example_code)


def demo_comparison():
    """演示：不同方案对比"""
    print("\n" + "=" * 80)
    print("【演示5】实现方案对比")
    print("=" * 80)
    
    comparison = """
┌─────────────┬────────────────────┬──────────────────────────────────┐
│   方案      │      特点          │           优劣势                 │
├─────────────┼────────────────────┼──────────────────────────────────┤
│ 后处理截断  │ 在回复后截断句子   │ ❌ 低效：生成冗长回复后再截断   │
│ (v1.0)      │                    │ ❌ 浪费Token：调用API获得长回复  │
│             │                    │ ❌ 用户体验差：看起来被强行截断  │
├─────────────┼────────────────────┼──────────────────────────────────┤
│ 提示词限制  │ 在System Prompt中   │ ✅ 高效：大模型直接生成简洁回复  │
│ (v2.0)      │ 添加约束            │ ✅ 省钱：少调用Token，降低成本   │
│  ⭐ 推荐   │ 告诉大模型如何回复  │ ✅ 体验好：自然简洁的回复风格   │
│             │                    │ ✅ 灵活：支持动态切换模式      │
└─────────────┴────────────────────┴──────────────────────────────────┘

核心优势：
1. Token 效率：不需要生成后再截断，直接生成目标长度
2. 成本优化：减少不必要的 Token 消耗，降低 API 费用
3. 用户体验：回复自然简洁，不会显得被强行截断
4. 灵活控制：通过 System Prompt 灵活调整回复长度
5. 大模型友好：充分利用大模型的"遵循指令"能力
"""
    print(comparison)


def main():
    """主函数"""
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 20 + "提示词层面回复限制 - 完整演示" + " " * 24 + "║")
    print("╚" + "=" * 78 + "╝")
    
    # 运行演示
    demo_constraint_text()
    demo_system_prompt()
    demo_config_info()
    demo_usage_example()
    demo_comparison()
    
    print("\n" + "=" * 80)
    print("演示完成！")
    print("=" * 80)
    print("""
关键点总结：
1. PromptLimiter 负责生成约束文本
2. SystemPromptBuilder 负责组合 Base Prompt + 约束
3. SkillLoader 自动应用约束到每个 System Prompt
4. AgentPool 提供接口来动态切换模式

开始使用：
- 启动机器人后自动使用 NORMAL 模式（1-3句）
- 调用 pool.set_response_mode("strict") 切换模式
- 大模型会在生成回复时直接遵循约束
""")


if __name__ == "__main__":
    main()
