"""
额外提示词规则管理模块
从 prompt_rules.json 加载配置，并在agent层面应用这些规则
这个模块优先级高于 prompt_limiter.py
"""

import json
import random
from pathlib import Path
from typing import Dict, Optional, List, Tuple
from enum import Enum


class SpecialPeriodType(Enum):
    """特殊时期类型"""
    FIGHTING = "fighting"        # 吵架
    APOLOGIZING = "apologizing"  # 道歉
    EMOTIONAL_BURST = "emotional_burst"  # 情绪爆发
    DEEP_CHAT = "deep_chat"      # 深度聊天
    NORMAL = "normal"            # 正常


class PromptRulesManager:
    """
    额外提示词规则管理器
    负责从 prompt_rules.json 加载配置并应用规则
    优先级：
    1. 特殊时期规则（最高）
    2. 词频规则
    3. 响应分布规则
    4. prompt_limiter规则（最低）
    """
    
    def __init__(self, skill_dir: Path = None):
        """
        初始化规则管理器
        
        Args:
            skill_dir: skill 目录路径，默认为 songong 目录
        """
        if skill_dir is None:
            # 默认路径：相对于此文件所在的 function 目录，找到 skills/exes/songong
            current_dir = Path(__file__).parent  # function 目录
            project_root = current_dir.parent    # 项目根目录
            skill_dir = project_root / "skills" / "exes" / "songong"
        
        self.skill_dir = Path(skill_dir).resolve()
        self.rules_file = self.skill_dir / "prompt_rules.json"
        self.rules_config: Dict = {}
        
        # 加载规则
        self._load_rules()
    
    def _load_rules(self) -> None:
        """加载 prompt_rules.json 配置"""
        if not self.rules_file.exists():
            print(f"警告: 找不到规则文件 {self.rules_file}")
            return
        
        try:
            with open(self.rules_file, 'r', encoding='utf-8') as f:
                self.rules_config = json.load(f)
        except json.JSONDecodeError as e:
            print(f"错误: 无法解析规则文件 {self.rules_file}: {e}")
    
    def detect_special_period(self, user_message: str, ai_context: str = "") -> SpecialPeriodType:
        """
        检测是否处于特殊时期
        
        Args:
            user_message: 用户的最新消息
            ai_context: AI的对话上下文（可选，用于更准确的检测）
        
        Returns:
            SpecialPeriodType: 检测到的特殊时期类型
        """
        combined_text = (user_message + ai_context).lower()
        
        # 获取特殊时期配置
        special_periods = self.rules_config.get(
            'response_distribution', {}
        ).get('special_periods', {}).get('periods', [])
        
        # 检查每个特殊时期的触发词
        for period_info in special_periods:
            period_name = period_info.get('name', '')
            triggers = period_info.get('triggers', [])
            
            for trigger in triggers:
                if trigger.lower() in combined_text:
                    # 根据名称映射到枚举
                    if '吵架' in period_name:
                        return SpecialPeriodType.FIGHTING
                    elif '道歉' in period_name:
                        return SpecialPeriodType.APOLOGIZING
                    elif '情绪爆发' in period_name:
                        return SpecialPeriodType.EMOTIONAL_BURST
                    elif '深度聊天' in period_name:
                        return SpecialPeriodType.DEEP_CHAT
        
        return SpecialPeriodType.NORMAL
    
    def get_sentence_count_constraint(self, special_period: SpecialPeriodType = None) -> Optional[Tuple[int, int]]:
        """
        根据时期获取句数限制
        
        Args:
            special_period: 特殊时期类型
        
        Returns:
            (min_sentences, max_sentences) 或 None（无限制）
        """
        if special_period is None:
            special_period = SpecialPeriodType.NORMAL
        
        # 如果处于特殊时期，返回 None（无限制）
        if special_period != SpecialPeriodType.NORMAL:
            return None
        
        # 正常情况下，根据配置的分布随机选择
        distribution = self.rules_config.get(
            'response_distribution', {}
        ).get('normal_mode', {}).get('distribution', {})
        
        rand = random.random()
        if rand < distribution.get('1_sentence', 0.4):
            return (1, 1)
        elif rand < distribution.get('1_sentence', 0.4) + distribution.get('2_sentences', 0.4):
            return (2, 2)
        else:
            return (3, 3)
    
    def should_use_word(self, word: str, context: str = "") -> bool:
        """
        判断是否应该使用某个词
        
        Args:
            word: 要检查的词汇（如 "烦死"）
            context: 对话上下文
        
        Returns:
            bool: 是否应该使用这个词
        """
        word_rules = self.rules_config.get('word_frequency_rules', {}).get(word, {})
        if not word_rules:
            return True  # 没有特殊规则，允许使用
        
        base_frequency = word_rules.get('base_frequency', 0.5)
        
        # 检查上下文是否匹配任何使用情景
        usage_contexts = word_rules.get('usage_context', [])
        for ctx_info in usage_contexts:
            ctx_name = ctx_info.get('context', '').lower()
            frequency = ctx_info.get('frequency', 'medium')
            
            # 简单的上下文匹配
            if ctx_name in context.lower():
                if frequency == 'high':
                    return True
                elif frequency == 'low':
                    return random.random() < 0.3  # 30% 概率使用
                elif frequency == 'minimal':
                    return random.random() < 0.1  # 10% 概率使用
        
        # 如果没有匹配的上下文，根据 base_frequency 判断
        return random.random() < base_frequency
    
    def get_alternative_expressions(self, word: str) -> List[str]:
        """
        获取某个词的替代表达
        
        Args:
            word: 要查找的词汇
        
        Returns:
            List[str]: 替代表达列表
        """
        word_rules = self.rules_config.get('word_frequency_rules', {}).get(word, {})
        return word_rules.get('alternative_expressions', [])
    
    def build_constraint_prompt(self, special_period: SpecialPeriodType = None) -> str:
        """
        构建应用到 System Prompt 的约束文本
        
        Args:
            special_period: 特殊时期类型
        
        Returns:
            str: 约束提示文本
        """
        if special_period is None:
            special_period = SpecialPeriodType.NORMAL
        
        if special_period == SpecialPeriodType.NORMAL:
            # 正常情况下使用分布规则
            distribution = self.rules_config.get(
                'response_distribution', {}
            ).get('normal_mode', {}).get('distribution', {})
            
            return f"""
## 平常回复规则

你的回复应该按照以下概率分布：
- 1 句话: {distribution.get('1_sentence', 0.4) * 100:.0f}% 的概率
- 2 句话: {distribution.get('2_sentences', 0.4) * 100:.0f}% 的概率  
- 3 句话: {distribution.get('3_sentences', 0.2) * 100:.0f}% 的概率

在大多数时候，倾向于 1-2 句话的简短回复。
"""
        else:
            # 特殊时期，无限制
            period_name = {
                SpecialPeriodType.FIGHTING: "吵架",
                SpecialPeriodType.APOLOGIZING: "道歉",
                SpecialPeriodType.EMOTIONAL_BURST: "情绪爆发",
                SpecialPeriodType.DEEP_CHAT: "深度聊天",
            }.get(special_period, "特殊时期")
            
            return f"""
## {period_name}时期规则

现在处于{period_name}时期，不受回复长度限制。
你可以根据真实情感和表达需求，自由调整回复长度。
保持你的人物特征和说话风格。
"""
    
    def get_config_info(self) -> Dict:
        """
        获取当前配置信息
        
        Returns:
            Dict: 配置信息
        """
        return {
            "file": str(self.rules_file),
            "exists": self.rules_file.exists(),
            "config": self.rules_config.get("description", "未加载"),
            "priority": self.rules_config.get("priority", "unknown"),
            "last_updated": self.rules_config.get("last_updated", "unknown")
        }


# 全局实例（单例）
_manager_instance: Optional[PromptRulesManager] = None


def get_prompt_rules_manager(skill_dir: Path = None) -> PromptRulesManager:
    """
    获取全局规则管理器实例（单例模式）
    
    Args:
        skill_dir: skill 目录路径（仅第一次初始化时使用）
    
    Returns:
        PromptRulesManager: 全局管理器实例
    """
    global _manager_instance
    if _manager_instance is None:
        _manager_instance = PromptRulesManager(skill_dir)
    return _manager_instance


def apply_prompt_rules(base_prompt: str, 
                      user_message: str = "",
                      ai_context: str = "") -> str:
    """
    快速应用提示词规则到基础 Prompt
    
    Args:
        base_prompt: 基础 System Prompt
        user_message: 用户的最新消息（用于检测特殊时期）
        ai_context: AI 的对话上下文
    
    Returns:
        str: 应用规则后的完整 Prompt
    """
    manager = get_prompt_rules_manager()
    
    # 检测特殊时期
    special_period = manager.detect_special_period(user_message, ai_context)
    
    # 构建约束文本
    constraint = manager.build_constraint_prompt(special_period)
    
    # 组合
    return base_prompt + constraint
