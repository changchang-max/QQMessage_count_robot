"""
记忆管理模块
管理用户对话记忆的存储、加载、提纯
"""

from pathlib import Path
from typing import List, Optional
from datetime import datetime
import asyncio
import json
from .logger import get_logger


class MemoryManager:
    """记忆管理器类"""
    
    def __init__(self, base_dir: Path, llm_client=None):
        """
        初始化记忆管理器
        
        Args:
            base_dir: 基础目录路径 (data/messages)
            llm_client: LLM客户端，用于提纯功能
        """
        self.base_dir = Path(base_dir)
        self.llm_client = llm_client
        self.logger = get_logger()
        
        # 确保基础目录存在
        self.base_dir.mkdir(parents=True, exist_ok=True)
    
    def get_user_dir(self, user_qq: int) -> Path:
        """
        获取用户目录路径，不存在则创建
        
        Args:
            user_qq: 用户QQ号
        
        Returns:
            Path: 用户目录路径
        """
        user_dir = self.base_dir / str(user_qq)
        user_dir.mkdir(parents=True, exist_ok=True)
        return user_dir
    
    def get_today_file(self, user_qq: int) -> Path:
        """
        获取当天对话记录文件路径
        
        Args:
            user_qq: 用户QQ号
        
        Returns:
            Path: 当天MD文件路径
        """
        today = datetime.now().strftime("%Y-%m-%d")
        user_dir = self.get_user_dir(user_qq)
        return user_dir / f"{today}.md"
    
    def save_conversation(self, user_qq: int, timestamp: str,
                         user_msg: str, bot_msg: str) -> None:
        """
        保存对话到当天MD文件
        
        文件位置: data/messages/{user_qq}/{YYYY-MM-DD}.md
        格式:
        [HH:MM:SS] 用户: {user_msg}
        [HH:MM:SS] 机器人: {bot_msg}
        
        Args:
            user_qq: 用户QQ号
            timestamp: 时间戳 (格式: HH:MM:SS或YYYY-MM-DD HH:MM:SS)
            user_msg: 用户消息
            bot_msg: 机器人回复
        """
        today_file = self.get_today_file(user_qq)
        
        try:
            # 提取HH:MM:SS
            if len(timestamp) > 8:  # 如果是完整的YYYY-MM-DD HH:MM:SS
                time_part = timestamp.split()[-1]
            else:
                time_part = timestamp
            
            # 构建对话内容
            conversation = f"[{time_part}] 用户: {user_msg}\n[{time_part}] 机器人: {bot_msg}\n\n"
            
            # 追写到文件
            with open(today_file, 'a', encoding='utf-8') as f:
                f.write(conversation)
            
            self.logger.debug(f"已保存对话 [{user_qq}]")
        
        except Exception as e:
            self.logger.error(f"保存对话失败 [{user_qq}]: {e}")
    
    def load_today_context(self, user_qq: int) -> str:
        """
        加载当天已有的对话记录，用于上下文
        
        Args:
            user_qq: 用户QQ号
        
        Returns:
            str: 当天的完整对话历史字符串
        """
        today_file = self.get_today_file(user_qq)
        
        if not today_file.exists():
            return ""
        
        try:
            with open(today_file, 'r', encoding='utf-8') as f:
                content = f.read()
            return content
        
        except Exception as e:
            self.logger.error(f"加载当天对话失败 [{user_qq}]: {e}")
            return ""
    
    def load_refined_memories(self, user_qq: int) -> str:
        """
        加载该用户所有提纯后的记忆
        
        Args:
            user_qq: 用户QQ号
        
        Returns:
            str: 所有 *_refine.md 文件的拼接内容
        """
        user_dir = self.get_user_dir(user_qq)
        refined_memories = []
        
        try:
            # 查找所有*_refine.md文件
            refine_files = sorted(user_dir.glob("*_refine.md"), reverse=True)
            
            for refine_file in refine_files:
                try:
                    with open(refine_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                        refined_memories.append(content)
                except Exception as e:
                    self.logger.error(f"读取提纯记忆失败 {refine_file}: {e}")
            
            return "\n---\n".join(refined_memories)
        
        except Exception as e:
            self.logger.error(f"加载提纯记忆失败 [{user_qq}]: {e}")
            return ""
    
    def get_user_memory_context(self, user_qq: int) -> str:
        """
        获取用户的完整记忆上下文
        
        组合: 提纯记忆 + 当天对话
        
        Args:
            user_qq: 用户QQ号
        
        Returns:
            str: 用户记忆上下文
        """
        refined = self.load_refined_memories(user_qq)
        today = self.load_today_context(user_qq)
        
        context_parts = []
        if refined:
            context_parts.append("## 历史关键记忆\n\n" + refined)
        if today:
            context_parts.append("## 今天的对话\n\n" + today)
        
        return "\n\n".join(context_parts)
    
    def get_unrefined_memories(self, user_qq: int) -> List[Path]:
        """
        查找该用户所有未提纯的记忆文件
        (不包含 "_refine" 后缀的md文件)
        
        Args:
            user_qq: 用户QQ号
        
        Returns:
            List[Path]: 未提纯记忆文件路径列表
        """
        user_dir = self.get_user_dir(user_qq)
        
        try:
            # 查找所有.md文件
            all_md_files = list(user_dir.glob("*.md"))
            
            # 过滤出未提纯的文件 (不包含_refine)
            unrefined = [f for f in all_md_files if "_refine" not in f.name]
            
            return sorted(unrefined)
        
        except Exception as e:
            self.logger.error(f"查找未提纯记忆失败 [{user_qq}]: {e}")
            return []
    
    async def refine_memories(self, user_qq: int) -> bool:
        """
        提纯流程:
        1. 获取未提纯记忆列表
        2. 如果列表为空，跳过
        3. 读取所有未提纯记忆内容
        4. 调用LLM进行提纯
        5. 生成 {date}_refine.md 文件
        6. 删除原始记忆文件
        
        Args:
            user_qq: 用户QQ号
        
        Returns:
            bool: 提纯是否成功
        """
        if not self.llm_client:
            self.logger.warning("LLM客户端未初始化，无法进行提纯")
            return False
        
        unrefined_files = self.get_unrefined_memories(user_qq)
        
        if not unrefined_files:
            self.logger.debug(f"用户 [{user_qq}] 无未提纯记忆")
            return True
        
        try:
            self.logger.info(f"开始提纯用户 [{user_qq}] 的记忆 ({len(unrefined_files)} 个文件)")
            
            # 读取所有未提纯记忆
            all_content = []
            oldest_date = None
            
            for file_path in unrefined_files:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    all_content.append(content)
                    
                    # 记录最早的日期 (用于生成提纯文件名)
                    if oldest_date is None or file_path.stem < oldest_date:
                        oldest_date = file_path.stem
            
            conversation_history = "\n---\n".join(all_content)
            
            # 调用LLM进行提纯
            refined_content = await self._call_llm_refine(conversation_history)
            
            if not refined_content:
                self.logger.error(f"LLM提纯失败 [{user_qq}]")
                return False
            
            # 生成提纯文件名 (YYYY_M_D_refine.md)
            if oldest_date:
                # 转换格式: 2026-06-28 -> 2026_6_28
                date_parts = oldest_date.split('-')
                refine_filename = f"{date_parts[0]}_{int(date_parts[1])}_{int(date_parts[2])}_refine.md"
            else:
                today = datetime.now().strftime("%Y_%m_%d")
                refine_filename = f"{today}_refine.md"
            
            # 保存提纯结果
            user_dir = self.get_user_dir(user_qq)
            refine_file = user_dir / refine_filename
            
            with open(refine_file, 'w', encoding='utf-8') as f:
                f.write(refined_content)
            
            self.logger.info(f"已生成提纯记忆: {refine_filename}")
            
            # 删除原始记忆文件
            for file_path in unrefined_files:
                try:
                    file_path.unlink()
                    self.logger.debug(f"已删除原始记忆: {file_path.name}")
                except Exception as e:
                    self.logger.error(f"删除原始记忆失败 {file_path.name}: {e}")
            
            self.logger.info(f"提纯完成 [{user_qq}]")
            return True
        
        except Exception as e:
            self.logger.error(f"提纯过程出错 [{user_qq}]: {e}")
            return False
    
    async def _call_llm_refine(self, conversation_history: str) -> Optional[str]:
        """
        调用LLM进行提纯
        
        Args:
            conversation_history: 对话历史内容
        
        Returns:
            Optional[str]: 提纯后的内容，失败返回None
        """
        if not self.llm_client:
            return None
        
        refine_prompt = self._get_refine_prompt()
        
        try:
            response = await self.llm_client.call_async(
                system_message=refine_prompt,
                user_message=conversation_history,
                temperature=0.5,
                max_tokens=1000
            )
            
            return response
        
        except Exception as e:
            self.logger.error(f"LLM调用失败: {e}")
            return None
    
    def _get_refine_prompt(self) -> str:
        """获取提纯Prompt"""
        return """你是一个专业的对话记忆提纯助手。

以下是与一个特定用户的完整对话记录，来自多个日期:

---

{conversation_history}

---

任务:
1. 从这些对话中提取最多5个关键的"记忆点"
2. 每个记忆点应该是：
   - 用户的重要信息（兴趣、偏好、背景等）
   - 双方之间的重要事件或里程碑
   - 用户的情感状态变化
   - 需要在未来对话中记住的内容

3. 记忆点应该简洁、清晰、可在未来对话中直接使用
4. 不要包含冗长的对话片段，仅保留关键信息

请以Markdown格式输出，每个记忆点一行，使用1-5的序号。

例子:
1. 用户最近在做高三复习，压力比较大
2. 用户对王者荣耀和原神感兴趣，经常约我打游戏
3. ...
"""
    
    async def refine_all_users(self) -> None:
        """
        遍历所有用户，执行提纯
        """
        try:
            if not self.base_dir.exists():
                return
            
            user_dirs = [d for d in self.base_dir.iterdir() if d.is_dir()]
            
            self.logger.info(f"开始提纯所有用户的记忆 ({len(user_dirs)} 个用户)")
            
            for user_dir in user_dirs:
                try:
                    user_qq = int(user_dir.name)
                    await self.refine_memories(user_qq)
                except ValueError:
                    # 目录名不是数字，跳过
                    pass
                except Exception as e:
                    self.logger.error(f"提纯用户 {user_dir.name} 失败: {e}")
            
            self.logger.info("所有用户提纯完成")
        
        except Exception as e:
            self.logger.error(f"提纯所有用户失败: {e}")
