tasks:
  - id: "1.1"
    name: "Create env_config.py"
    description: "读取environment.env中的LLM配置，提供统一的配置接口"
    status: "not_started"
    dependencies: []
    
  - id: "1.2"
    name: "Create skill_loader.py"
    description: "读取skill目录结构，解析SKILL.md、persona.md、memory.md，构建System Prompt"
    status: "not_started"
    dependencies: ["1.1"]
    
  - id: "1.3"
    name: "Create directory structure"
    description: "确保data/messages/目录存在，为新用户自动创建{user_qq}/目录"
    status: "not_started"
    dependencies: []
    
  - id: "2.1"
    name: "Create memory_manager.py (storage)"
    description: "实现save_conversation()、load_today_context()、load_refined_memories()等存储功能"
    status: "not_started"
    dependencies: ["1.1", "1.3"]
    
  - id: "2.2"
    name: "Create memory_manager.py (refine)"
    description: "实现提纯功能：get_unrefined_memories()、refine_memories()、生成*_refine.md"
    status: "not_started"
    dependencies: ["2.1"]
    
  - id: "3.1"
    name: "Create agent_pool.py"
    description: "使用LangChain创建Agent对象池，实现get_or_create_agent()和create_langchain_agent()"
    status: "not_started"
    dependencies: ["1.1", "1.2"]
    
  - id: "3.2"
    name: "Create chat_manager.py"
    description: "协调各模块完成聊天流程，实现handle_private_message()"
    status: "not_started"
    dependencies: ["2.1", "3.1"]
    
  - id: "3.3"
    name: "Modify websocket_server.py"
    description: "集成ChatManager，在处理私聊时调用ChatManager"
    status: "not_started"
    dependencies: ["3.2"]
    
  - id: "4.1"
    name: "Create refine scheduler"
    description: "实现每日凌晨4:00执行的定时提纯任务"
    status: "not_started"
    dependencies: ["2.2", "3.2"]
    
  - id: "5.1"
    name: "Update environment.env"
    description: "添加LLM配置项和定时任务配置项"
    status: "not_started"
    dependencies: []
    
  - id: "5.2"
    name: "Update config.py"
    description: "添加新的配置变量、路径配置、LLM参数配置"
    status: "not_started"
    dependencies: ["5.1"]
    
  - id: "6.1"
    name: "Integration testing"
    description: "测试端到端聊天流程、记忆存储、提纯逻辑"
    status: "not_started"
    dependencies: ["4.1", "5.2"]
