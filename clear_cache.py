#!/usr/bin/env python3
"""
缓存清除工具
用于修改skill文件后，清除缓存以使用最新的配置
"""

import sys
from pathlib import Path
from function.skill_loader import SkillLoader
from function.agent_pool import AgentPool
from function.logger import get_logger
from function.memory_manager import MemoryManager
from function.env_config import EnvConfig

logger = get_logger()


def clear_all_cache():
    """清除所有缓存"""
    try:
        # 初始化配置
        env_config = EnvConfig()
        
        # 初始化memory manager
        memory_manager = MemoryManager()
        
        # 初始化skill loader
        skill_dir = Path(__file__).parent / "skills" / "exes"
        skill_loader = SkillLoader(skill_dir)
        
        # 初始化agent pool
        agent_pool = AgentPool(skill_loader, memory_manager, env_config)
        
        # 清除缓存
        skill_loader.clear_skill_cache()
        agent_pool.clear_agent_cache()
        
        logger.info("✅ 所有缓存已清除")
        return True
    except Exception as e:
        logger.error(f"❌ 清除缓存失败: {e}")
        return False


def clear_skill_cache(skill_name: str):
    """清除特定skill的缓存"""
    try:
        env_config = EnvConfig()
        skill_dir = Path(__file__).parent / "skills" / "exes"
        skill_loader = SkillLoader(skill_dir)
        memory_manager = MemoryManager()
        agent_pool = AgentPool(skill_loader, memory_manager, env_config)
        
        # 清除skill缓存
        skill_loader.clear_skill_cache(skill_name)
        
        # 清除该skill的所有用户Agent缓存
        # （实际上这里应该清除所有Agent，因为我们不知道谁用的是这个skill）
        agent_pool.clear_agent_cache()
        
        logger.info(f"✅ Skill '{skill_name}' 的缓存已清除")
        return True
    except Exception as e:
        logger.error(f"❌ 清除skill缓存失败: {e}")
        return False


def clear_user_agent_cache(user_qq: int):
    """清除特定用户的Agent缓存"""
    try:
        env_config = EnvConfig()
        skill_dir = Path(__file__).parent / "skills" / "exes"
        skill_loader = SkillLoader(skill_dir)
        memory_manager = MemoryManager()
        agent_pool = AgentPool(skill_loader, memory_manager, env_config)
        
        agent_pool.clear_agent_cache(user_qq)
        logger.info(f"✅ 用户 {user_qq} 的Agent缓存已清除")
        return True
    except Exception as e:
        logger.error(f"❌ 清除Agent缓存失败: {e}")
        return False


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("使用方法:")
        print("  python clear_cache.py all              # 清除所有缓存")
        print("  python clear_cache.py skill <name>     # 清除特定skill的缓存（如: python clear_cache.py skill songong）")
        print("  python clear_cache.py user <qq>        # 清除特定用户的Agent缓存（如: python clear_cache.py user 2774118934）")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "all":
        success = clear_all_cache()
    elif command == "skill" and len(sys.argv) > 2:
        skill_name = sys.argv[2]
        success = clear_skill_cache(skill_name)
    elif command == "user" and len(sys.argv) > 2:
        try:
            user_qq = int(sys.argv[2])
            success = clear_user_agent_cache(user_qq)
        except ValueError:
            logger.error(f"无效的QQ号: {sys.argv[2]}")
            success = False
    else:
        print("❌ 无效的命令或缺少参数")
        sys.exit(1)
    
    sys.exit(0 if success else 1)
