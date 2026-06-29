#!/usr/bin/env python3
"""
测试初始化脚本 - 验证所有组件是否正常加载
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("\n" + "="*60)
print("QQ Robot Component Initialization Test")
print("="*60 + "\n")

# Test 1: EnvConfig
print("[1] Testing EnvConfig...")
try:
    from function.env_config import EnvConfig
    config = EnvConfig.load()
    print(f"    [OK] EnvConfig loaded successfully")
    print(f"    - Project Root: {config.PROJECT_ROOT}")
    print(f"    - Skills Dir: {config.SKILLS_DIR}")
    print(f"    - User Messages Dir: {config.USER_MESSAGES_DIR}")
    print(f"    - Agnes API Key: {config.AGNES_API_KEY[:10]}...")
except Exception as e:
    print(f"    [ERROR] EnvConfig failed: {e}")
    import traceback
    traceback.print_exc()

# Test 2: Logger
print("\n[2] Testing Logger...")
try:
    from function.logger import get_logger
    logger = get_logger()
    logger.info("Logger test message")
    print(f"    [OK] Logger initialized")
except Exception as e:
    print(f"    [ERROR] Logger failed: {e}")

# Test 3: SkillLoader
print("\n[3] Testing SkillLoader...")
try:
    from function.skill_loader import SkillLoader
    from pathlib import Path
    skill_loader = SkillLoader(config.SKILLS_DIR)
    skill_info = skill_loader.load_skill("songong")
    print(f"    [OK] SkillLoader loaded 'songong' skill")
    print(f"    - Skill Name: {skill_info['name']}")
    print(f"    - Persona length: {len(skill_info['persona'])} chars")
    print(f"    - Memory length: {len(skill_info['memory'])} chars")
except Exception as e:
    print(f"    [ERROR] SkillLoader failed: {e}")
    import traceback
    traceback.print_exc()

# Test 4: MemoryManager
print("\n[4] Testing MemoryManager...")
try:
    from function.memory_manager import MemoryManager
    memory_manager = MemoryManager(config.USER_MESSAGES_DIR)
    print(f"    [OK] MemoryManager initialized")
    print(f"    - Base Dir: {memory_manager.base_dir}")
except Exception as e:
    print(f"    [ERROR] MemoryManager failed: {e}")
    import traceback
    traceback.print_exc()

# Test 5: AgentPool
print("\n[5] Testing AgentPool...")
try:
    from function.agent_pool import AgentPool
    agent_pool = AgentPool(skill_loader, memory_manager, config)
    print(f"    [OK] AgentPool initialized")
    print(f"    - ChatOpenAI available: {agent_pool.ChatOpenAI is not None}")
except Exception as e:
    print(f"    [ERROR] AgentPool failed: {e}")
    import traceback
    traceback.print_exc()

# Test 6: ChatManager
print("\n[6] Testing ChatManager...")
try:
    from function.chat_manager import ChatManager
    chat_manager = ChatManager(config)
    print(f"    [OK] ChatManager initialized")
    print(f"    - Skill Loader: {chat_manager.skill_loader is not None}")
    print(f"    - Memory Manager: {chat_manager.memory_manager is not None}")
    print(f"    - Agent Pool: {chat_manager.agent_pool is not None}")
except Exception as e:
    print(f"    [ERROR] ChatManager failed: {e}")
    import traceback
    traceback.print_exc()

# Test 7: WebSocketServer
print("\n[7] Testing WebSocketServer...")
try:
    from function.websocket_server import WebSocketServer
    server = WebSocketServer()
    print(f"    [OK] WebSocketServer initialized")
    print(f"    - Host: {server.host}")
    print(f"    - Port: {server.port}")
    print(f"    - ChatManager: {server.chat_manager is not None}")
except Exception as e:
    print(f"    [ERROR] WebSocketServer failed: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
print("All tests completed!")
print("="*60 + "\n")
