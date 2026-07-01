"""
提示词级别的回复限制模块
通过修改 System Prompt 来限制大模型的回复长度和句数
相比后处理截断，在 Prompt 层面更有效、更经济
"""

from enum import Enum
from typing import Dict, Optional


class PromptResponseMode(Enum):
    """提示词级别的回复模式"""
    NORMAL = "normal"      # 正常模式：1-3句话
    RELAXED = "relaxed"    # 宽松模式：1-5句话
    STRICT = "strict"      # 严格模式：1句话


class PromptLimiter:
    """
    在大模型 Prompt 层面限制回复长度
    
    通过修改 System Prompt 来告诉大模型如何回复，
    相比后处理截断更有效。
    """
    
    def __init__(self, mode: PromptResponseMode = PromptResponseMode.NORMAL):
        """
        初始化提示词限制器
        
        Args:
            mode: 回复模式，默认为 NORMAL
        """
        self.mode = mode
    
    def set_mode(self, mode: PromptResponseMode) -> None:
        """切换回复模式"""
        self.mode = mode
    
    def get_response_constraint(self) -> str:
        """
        获取当前模式的回复约束提示
        
        Returns:
            str: 插入到 System Prompt 中的约束文本
        """
        constraints = {
            PromptResponseMode.NORMAL: self._get_normal_constraint(),
            PromptResponseMode.RELAXED: self._get_relaxed_constraint(),
            PromptResponseMode.STRICT: self._get_strict_constraint(),
        }
        return constraints[self.mode]
    
    def _get_normal_constraint(self) -> str:
        """正常模式约束（1-3句话）"""
        return """
## 回复长度要求

**重要**: 你的每条回复必须遵循以下规则：
- 回复长度: 1-3 句话
- 推荐分布: 大多数时候回复 1 句话，偶尔回复 2-3 句
- 风格: 简洁、自然，避免冗长
- 不要超过 150 个汉字

示例（符合要求）:
- "在呢！" (1句)
- "很好啊，你呢？" (2句)
- "最近有点累。不过还是会找你聊天的。" (3句)

示例（不符合要求）:
- "在的。今天天气真好，我们可以一起聊天..." (过长，超过3句)
"""
    
    def _get_relaxed_constraint(self) -> str:
        """宽松模式约束（1-5句话）"""
        return """
## 回复长度要求

**重要**: 你的每条回复可以更详细：
- 回复长度: 1-5 句话
- 风格: 可以提供更多信息和细节
- 限制: 不要超过 300 个汉字

这个模式适合需要详细回答的问题，
但仍然要保持相对简洁。

示例（符合要求）:
- "在呢！" (1句)
- "我觉得这个想法不错。你有什么具体计划吗？" (3句)
- "最近忙得很。不过话说回来，这个想法很有意思。我想了想觉得可行。有什么需要我帮忙的吗？" (5句)
"""
    
    def _get_strict_constraint(self) -> str:
        """严格模式约束（1句话）"""
        return """
## 回复长度要求

**重要**: 保持极简回复风格：
- 回复长度: 1 句话
- 风格: 非常简洁、快速
- 限制: 不要超过 50 个汉字

这是最简洁的回复模式，适合快速交互。

示例（符合要求）:
- "在呢！"
- "好的。"
- "你说得没错。"

示例（不符合要求）:
- "在的。" (两句词，不够简洁)
- "在呢，最近怎么样？" (包含新问题，超出要求)
"""
    
    def get_config_info(self) -> Dict:
        """
        获取当前配置信息
        
        Returns:
            Dict: 配置信息
        """
        configs = {
            PromptResponseMode.NORMAL: {
                "mode": "normal",
                "sentence_range": "1-3 句",
                "char_limit": "150 字",
                "description": "正常模式，推荐大多数时候回复 1 句"
            },
            PromptResponseMode.RELAXED: {
                "mode": "relaxed",
                "sentence_range": "1-5 句",
                "char_limit": "300 字",
                "description": "宽松模式，允许更详细的回复"
            },
            PromptResponseMode.STRICT: {
                "mode": "strict",
                "sentence_range": "1 句",
                "char_limit": "50 字",
                "description": "严格模式，极简回复风格"
            }
        }
        return configs[self.mode]


class SystemPromptBuilder:
    """
    系统提示词构建器
    在原有 Prompt 基础上加入回复限制约束
    """
    
    def __init__(self, prompt_limiter: Optional[PromptLimiter] = None):
        """
        初始化构建器
        
        Args:
            prompt_limiter: 提示词限制器实例
        """
        self.prompt_limiter = prompt_limiter or PromptLimiter()
    
    def build_system_prompt(self, base_prompt: str) -> str:
        """
        在基础 Prompt 上添加回复限制约束
        
        Args:
            base_prompt: 基础 System Prompt（来自 Skill）
        
        Returns:
            str: 完整的 System Prompt（包含回复限制约束）
        """
        # 获取当前模式的约束
        constraint = self.prompt_limiter.get_response_constraint()
        
        # 组合 Base Prompt 和约束
        full_prompt = base_prompt + constraint
        
        return full_prompt
    
    def set_mode(self, mode: PromptResponseMode) -> None:
        """切换模式"""
        self.prompt_limiter.set_mode(mode)
    
    def get_config_info(self) -> Dict:
        """获取配置信息"""
        return self.prompt_limiter.get_config_info()


# 便捷函数：直接应用约束到现有 Prompt
def apply_response_constraint(base_prompt: str, 
                             mode: PromptResponseMode = PromptResponseMode.NORMAL) -> str:
    """
    快速应用回复约束到现有 Prompt
    
    Args:
        base_prompt: 基础 Prompt
        mode: 回复模式
    
    Returns:
        str: 添加约束后的完整 Prompt
    
    示例:
        new_prompt = apply_response_constraint(old_prompt, PromptResponseMode.NORMAL)
    """
    limiter = PromptLimiter(mode)
    constraint = limiter.get_response_constraint()
    return base_prompt + constraint


def get_constraint_text(mode: PromptResponseMode = PromptResponseMode.NORMAL) -> str:
    """
    快速获取约束文本
    
    Args:
        mode: 回复模式
    
    Returns:
        str: 约束文本
    """
    limiter = PromptLimiter(mode)
    return limiter.get_response_constraint()
