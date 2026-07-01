"""
Skill加载器模块
读取skill文件，提供给LangChain使用
"""

from pathlib import Path
from typing import Dict, Optional
import re
from .logger import get_logger
from .prompt_limiter import PromptLimiter, PromptResponseMode, SystemPromptBuilder


class SkillLoader:
    """Skill加载器类"""
    
    def __init__(self, skill_dir: Path):
        """
        初始化Skill加载器
        
        Args:
            skill_dir: skill目录路径 (如: skills/exes)
        """
        self.skill_dir = Path(skill_dir)
        self.logger = get_logger()
        self._skill_cache: Dict[str, dict] = {}
        
        # 初始化提示词限制器（默认NORMAL模式）
        self.prompt_limiter = PromptLimiter(mode=PromptResponseMode.NORMAL)
        self.system_prompt_builder = SystemPromptBuilder(self.prompt_limiter)
    
    def load_skill(self, skill_name: str) -> Dict:
        """
        加载指定的skill
        
        Args:
            skill_name: skill名称 (如: "songong")
        
        Returns:
            dict: skill信息，包含以下键：
                - name: skill名称
                - description: skill描述
                - persona: persona内容
                - memory: memory内容
                - full_prompt: 组合后的System Prompt
        """
        # 检查缓存
        if skill_name in self._skill_cache:
            return self._skill_cache[skill_name]
        
        skill_path = self.skill_dir / skill_name
        
        if not skill_path.exists():
            raise FileNotFoundError(f"Skill目录不存在: {skill_path}")
        
        # 读取各文件
        skill_md = self._read_file(skill_path / "SKILL.md")
        persona_md = self._read_file(skill_path / "persona.md")
        memory_md = self._read_file(skill_path / "memory.md")
        
        # 解析SKILL.md获取元信息
        meta = self._parse_skill_meta(skill_md)
        
        skill_info = {
            "name": meta.get("name", skill_name),
            "description": meta.get("description", ""),
            "persona": persona_md,
            "memory": memory_md,
            "full_prompt": self.build_system_prompt(
                persona_md, 
                memory_md, 
                ""  # 初始时没有用户记忆
            )
        }
        
        # 缓存
        self._skill_cache[skill_name] = skill_info
        
        self.logger.info(f"已加载Skill: {skill_name}")
        return skill_info
    
    def _read_file(self, file_path: Path) -> str:
        """
        读取文件内容
        
        Args:
            file_path: 文件路径
        
        Returns:
            str: 文件内容
        """
        if not file_path.exists():
            self.logger.warning(f"文件不存在: {file_path}")
            return ""
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            self.logger.error(f"读取文件失败 {file_path}: {e}")
            return ""
    
    def _parse_skill_meta(self, skill_md: str) -> Dict:
        """
        解析SKILL.md的元信息 (Front Matter)
        
        Args:
            skill_md: SKILL.md内容
        
        Returns:
            dict: 元信息 (name, description等)
        """
        # 提取Front Matter (在 --- 之间)
        match = re.match(r'^---\n(.*?)\n---', skill_md, re.DOTALL)
        if not match:
            return {}
        
        front_matter = match.group(1)
        meta = {}
        
        # 简单的YAML解析
        for line in front_matter.split('\n'):
            if ':' in line:
                key, value = line.split(':', 1)
                meta[key.strip()] = value.strip()
        
        return meta
    
    def build_system_prompt(self, persona: str, memory: str, 
                           user_memory_context: str) -> str:
        """
        构建最终的System Prompt
        
        组合顺序:
        1. Skill基础Persona
        2. 与该用户的历史记忆 (提纯记忆)
        3. 当天已有的对话上下文
        4. 添加回复长度约束（在提示词层面限制）
        
        Args:
            persona: persona.md内容
            memory: memory.md内容
            user_memory_context: 用户相关的记忆上下文 (提纯记忆 + 当天对话)
        
        Returns:
            str: 完整的System Prompt（已包含回复限制约束）
        """
        prompt_parts = []
        
        # Part 1: 基础Persona
        if persona:
            prompt_parts.append("# 角色设定\n")
            prompt_parts.append(persona)
        
        # Part 2: 基础记忆 (来自skill)
        if memory:
            prompt_parts.append("\n# 基础记忆\n")
            prompt_parts.append(memory)
        
        # Part 3: 用户相关记忆 (提纯记忆 + 当天对话)
        if user_memory_context:
            prompt_parts.append("\n# 与该用户的对话记忆\n")
            prompt_parts.append(user_memory_context)
        
        # 添加行为指导
        prompt_parts.append(self._get_behavior_guide())
        
        # Part 4: 添加回复长度约束（在提示词层面限制）
        base_prompt = "".join(prompt_parts)
        final_prompt = self.system_prompt_builder.build_system_prompt(base_prompt)
        
        return final_prompt
    
    def _get_behavior_guide(self) -> str:
        """获取行为指导内容"""
        return """

## 重要指导

1. 根据角色设定和记忆内容生成回复
2. 保持角色的个性和说话风格
3. 在回复中融合与该用户的历史互动背景
4. 保持对话的自然流畅性
5. 每条回复应该相对简短 (通常5-100字)

"""
    
    def get_langchain_system_message(self, skill_name: str,
                                     user_memory_context: str = "") -> str:
        """
        为LangChain Agent获取System Message
        
        Args:
            skill_name: skill名称
            user_memory_context: 用户记忆上下文
        
        Returns:
            str: 用于LangChain Agent的System Message（已包含回复长度约束）
        """
        skill_info = self.load_skill(skill_name)
        
        return self.build_system_prompt(
            skill_info["persona"],
            skill_info["memory"],
            user_memory_context
        )
    
    def set_response_mode(self, mode: PromptResponseMode) -> None:
        """
        设置回复模式（从提示词层面限制）
        
        Args:
            mode: PromptResponseMode枚举值或模式名称字符串
        
        示例:
            skill_loader.set_response_mode(PromptResponseMode.NORMAL)
            skill_loader.set_response_mode("strict")
        """
        if isinstance(mode, str):
            try:
                mode = PromptResponseMode(mode.lower())
            except ValueError:
                self.logger.error(
                    f"无效的回复模式: {mode}. "
                    f"有效的模式: {', '.join([m.value for m in PromptResponseMode])}"
                )
                return
        
        self.prompt_limiter.set_mode(mode)
        self.system_prompt_builder.set_mode(mode)
        self.logger.info(f"回复模式已设置为: {mode.value}")
    
    def get_response_mode_info(self) -> Dict:
        """
        获取当前回复模式的详细信息
        
        Returns:
            Dict: 包含当前模式、句数范围、字数限制等信息
        
        示例输出:
            {
                "mode": "normal",
                "sentence_range": "1-3 句",
                "char_limit": "150 字",
                "description": "正常模式，推荐大多数时候回复 1 句"
            }
        """
        return self.system_prompt_builder.get_config_info()
    
    def clear_skill_cache(self, skill_name: Optional[str] = None) -> None:
        """
        清除skill缓存（用于开发调试或更新skill文件后重新加载）
        
        Args:
            skill_name: 要清除的skill名称。如果为None，则清除所有缓存
        
        示例:
            skill_loader.clear_skill_cache("songong")  # 清除特定skill缓存
            skill_loader.clear_skill_cache()  # 清除所有缓存
        """
        if skill_name is None:
            self._skill_cache.clear()
            self.logger.info("已清除所有skill缓存")
        else:
            if skill_name in self._skill_cache:
                del self._skill_cache[skill_name]
                self.logger.info(f"已清除skill缓存: {skill_name}")
            else:
                self.logger.warning(f"缓存中不存在: {skill_name}")
