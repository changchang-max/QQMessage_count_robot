"""
提示词规则集成示例
展示如何在实际的 agent 中使用 PromptRulesManager
"""

from function.prompt_rules_manager import (
    get_prompt_rules_manager,
    apply_prompt_rules,
    SpecialPeriodType
)
from function.prompt_limiter import (
    SystemPromptBuilder,
    PromptLimiter,
    PromptResponseMode
)


def build_full_system_prompt(base_prompt: str, 
                            user_message: str = "",
                            dynamic_mode: bool = True) -> str:
    """
    构建完整的 System Prompt（同时考虑 prompt_rules 和 prompt_limiter）
    
    Args:
        base_prompt: 基础 Prompt（通常来自 SKILL.md）
        user_message: 用户的最新消息
        dynamic_mode: 是否启用动态模式
    
    Returns:
        str: 完整的 System Prompt
    
    使用流程：
    1. 先应用 prompt_rules_manager（优先级更高）
    2. 检测特殊时期，决定是否禁用 prompt_limiter 的限制
    3. 最后应用 prompt_limiter 的通用规则
    """
    # 步骤 1: 应用额外的提示词规则
    rules_manager = get_prompt_rules_manager()
    special_period = rules_manager.detect_special_period(user_message)
    
    full_prompt = base_prompt
    
    # 如果处于特殊时期，添加特殊时期的约束
    if special_period != SpecialPeriodType.NORMAL:
        period_constraint = rules_manager.build_constraint_prompt(special_period)
        full_prompt += period_constraint
    else:
        # 正常情况下，添加正常模式的约束
        normal_constraint = rules_manager.build_constraint_prompt(SpecialPeriodType.NORMAL)
        full_prompt += normal_constraint
    
    # 步骤 2: 应用 prompt_limiter 的规则（如果特殊时期则跳过）
    if special_period == SpecialPeriodType.NORMAL and dynamic_mode:
        limiter = PromptLimiter(PromptResponseMode.NORMAL)
        limiter_constraint = limiter.get_response_constraint()
        full_prompt += limiter_constraint
    
    return full_prompt


def check_word_usage(word: str, context: str = "") -> str:
    """
    检查是否应该使用某个词，如不应该则返回替代表达
    
    Args:
        word: 要检查的词汇（如 "烦死"）
        context: 对话上下文
    
    Returns:
        str: 应该使用的词（原词或替代词）
    """
    manager = get_prompt_rules_manager()
    
    # 检查是否应该使用该词
    if manager.should_use_word(word, context):
        return word
    
    # 如果不应该使用，获取替代表达
    alternatives = manager.get_alternative_expressions(word)
    if alternatives:
        import random
        return random.choice(alternatives)
    
    return word


# 使用示例
if __name__ == "__main__":
    # 示例 1: 正常聊天
    base_prompt = "你是松松，一个双子座小男生..."
    user_msg = "最近怎么样？"
    
    full_prompt = build_full_system_prompt(base_prompt, user_msg)
    print("示例 1 - 正常聊天:")
    print(full_prompt)
    print("\n" + "="*50 + "\n")
    
    # 示例 2: 吵架时期
    user_msg = "你烦死了是吧，一天都在发脾气"
    full_prompt = build_full_system_prompt(base_prompt, user_msg)
    print("示例 2 - 吵架时期:")
    print(full_prompt)
    print("\n" + "="*50 + "\n")
    
    # 示例 3: 检查词频
    word = "烦死"
    print(f"示例 3 - 词频检查 '{word}':")
    print(f"应该使用的词: {check_word_usage(word, '日常闲聊')}")
    print(f"在烦躁时应该使用: {check_word_usage(word, '真的烦躁')}")
    
    # 示例 4: 获取配置信息
    manager = get_prompt_rules_manager()
    print("\n示例 4 - 配置信息:")
    print(manager.get_config_info())
