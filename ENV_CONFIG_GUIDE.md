# 环境配置和参数管理指南

## 📋 概述

所有可调节的参数都集中在 `environment.env` 文件中管理，通过 `config.py` 作为中转层读取和传递这些参数。这样做的优点：

✅ **集中管理** - 所有参数一目了然  
✅ **易于修改** - 编辑 env 文件即可，无需改代码  
✅ **版本控制** - 不同环境使用不同 env 文件  
✅ **安全** - 敏感信息可通过 .gitignore 保护  

## 🎯 回复限制配置

### 参数说明

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `RESPONSE_MODE` | string | `normal` | 回复模式: normal/relaxed/strict |
| `ENABLE_DYNAMIC_MODE` | bool | `false` | 是否启用动态模式调整 |
| `WORK_HOURS_MODE` | string | `strict` | 工作时间模式 (9-17点) |
| `CASUAL_HOURS_MODE` | string | `normal` | 休闲时间模式 (18-23点) |
| `NIGHT_HOURS_MODE` | string | `relaxed` | 晚夜时间模式 (0-8点) |

### 配置示例

#### 1. 使用默认配置（无动态调整）
```env
# 固定使用 NORMAL 模式
RESPONSE_MODE=normal
ENABLE_DYNAMIC_MODE=false
```

#### 2. 启用动态调整
```env
# 根据时间自动切换模式
RESPONSE_MODE=normal          # 初始模式（不使用，因为 ENABLE_DYNAMIC_MODE=true）
ENABLE_DYNAMIC_MODE=true

# 工作时间（9-17点）使用 STRICT 模式（简洁）
WORK_HOURS_MODE=strict

# 休闲时间（18-23点）使用 NORMAL 模式（正常）
CASUAL_HOURS_MODE=normal

# 晚夜时间（0-8点）使用 RELAXED 模式（友善）
NIGHT_HOURS_MODE=relaxed
```

#### 3. 全天使用 RELAXED 模式
```env
RESPONSE_MODE=relaxed
ENABLE_DYNAMIC_MODE=false
```

## 📁 配置流程

```
environment.env
     ↓ (dotenv 加载)
config.py (中转层)
     ↓ (导入使用)
env_config.py (EnvConfig 类)
     ↓ (传递参数)
agent_pool.py (应用参数)
     ↓
skill_loader.py (设置回复模式)
```

## 💻 代码中如何使用

### 1. 读取配置
```python
from function.env_config import EnvConfig

env_config = EnvConfig.load()

# 获取回复模式
mode = env_config.RESPONSE_MODE
print(f"当前模式: {mode}")  # 输出: 当前模式: normal

# 获取动态模式启用状态
is_dynamic = env_config.ENABLE_DYNAMIC_MODE
print(f"动态模式: {is_dynamic}")  # 输出: 动态模式: False
```

### 2. 初始化时自动应用配置
```python
from function.agent_pool import AgentPool

# AgentPool 在初始化时会自动从 env_config 读取 RESPONSE_MODE
pool = AgentPool(skill_loader, memory_manager, env_config)
# 此时已根据配置文件设置了回复模式

# 查看当前模式
info = pool.get_response_mode_info()
print(info)
# {"mode": "normal", "sentence_range": "1-3 句", ...}
```

### 3. 使用动态模式调整
```python
# 根据时间获取应该使用的模式（不会切换）
mode = pool.get_dynamic_mode_by_time()
print(f"根据时间应该使用的模式: {mode}")

# 自动根据时间切换模式（如果启用了动态模式）
new_mode = pool.adjust_mode_by_time()
if new_mode:
    print(f"已自动切换为: {new_mode}")
```

### 4. 手动切换模式
```python
# 即使在运行时也可以手动切换
pool.set_response_mode("strict")
pool.set_response_mode("normal")
pool.set_response_mode("relaxed")
```

## 🔄 配置更新流程

### 修改配置的完整步骤

```
1. 编辑 environment.env 文件
   ↓
2. 保存文件（dotenv 会在程序重启时自动加载）
   ↓
3. 重启机器人
   python main.py
   ↓
4. 检查日志确认配置已应用
   grep "回复模式已从配置文件读取" data/logs/*.log
```

### 示例：从 NORMAL 切换到 STRICT

**步骤1：编辑 environment.env**
```diff
- RESPONSE_MODE=normal
+ RESPONSE_MODE=strict
```

**步骤2：保存并重启**
```bash
python main.py
```

**步骤3：检查日志**
```bash
grep "回复模式已从配置文件读取" data/logs/$(date +%Y-%m-%d).log
# 输出: 回复模式已从配置文件读取: strict
```

## 🎨 常见配置场景

### 场景1：简洁高效的客服场景
```env
RESPONSE_MODE=strict
ENABLE_DYNAMIC_MODE=false
```
**效果**: 所有回复都是 1 句话，快速响应

### 场景2：友好的社交场景
```env
RESPONSE_MODE=normal
ENABLE_DYNAMIC_MODE=false
```
**效果**: 回复 1-3 句，平衡简洁和信息量

### 场景3：详细的客户支持场景
```env
RESPONSE_MODE=relaxed
ENABLE_DYNAMIC_MODE=false
```
**效果**: 回复 1-5 句，允许更详细的说明

### 场景4：工作日和非工作日差异化
```env
RESPONSE_MODE=normal         # 初始值，不使用
ENABLE_DYNAMIC_MODE=true

WORK_HOURS_MODE=strict       # 工作时间：快速高效
CASUAL_HOURS_MODE=normal     # 下班时间：正常友好
NIGHT_HOURS_MODE=relaxed     # 晚夜时间：更加友善
```
**效果**: 根据时间自动切换模式

### 场景5：节假日特殊模式
```env
RESPONSE_MODE=relaxed        # 节假日期间使用宽松模式
ENABLE_DYNAMIC_MODE=false    # 禁用时间自动切换

# ... 节假日结束后改回：
RESPONSE_MODE=normal
ENABLE_DYNAMIC_MODE=true
```

## 📊 参数扩展指南（Kiro 配置规范）

未来添加任何新的可调节参数时，遵循以下步骤：

### 步骤1：添加到 environment.env
```env
# === 新功能配置 ===
# 新功能说明
NEW_FEATURE_PARAM=default_value
```

### 步骤2：在 env_config.py 中声明和读取
```python
class EnvConfig:
    NEW_FEATURE_PARAM: str  # 类型声明
    
    def __init__(self):
        # 从 environment.env 读取
        self.NEW_FEATURE_PARAM = os.environ.get("NEW_FEATURE_PARAM", "default_value")
```

### 步骤3：在需要的地方使用
```python
# 通过 env_config 访问
feature_value = env_config.NEW_FEATURE_PARAM

# 或者通过 config.py（顶层 config.py 也应该有）
from config import NEW_FEATURE_PARAM
```

### 步骤4：添加文档
```markdown
| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| NEW_FEATURE_PARAM | string | default_value | 新功能的说明 |
```

## ✅ 最佳实践

1. **分组管理** - 相关配置放在一起，添加注释说明
2. **有意义的默认值** - 确保默认值是最常用的
3. **文档注释** - 每个参数都有说明
4. **向后兼容** - 新参数要有默认值，不能破坏现有配置
5. **验证** - 在 EnvConfig 中验证参数有效性
6. **日志记录** - 初始化时记录重要配置参数

## 🔒 安全建议

1. **敏感信息** - API 密钥等不要提交到 Git
   ```bash
   echo "environment.env" >> .gitignore
   ```

2. **环境特定配置** - 不同环境使用不同 env 文件
   ```
   environment.env        (默认配置，提交到 Git)
   environment.env.local  (本地覆盖，不提交)
   ```

3. **示例配置** - 提供示例让用户参考
   ```
   environment.env.example  (提交到 Git)
   ```

## 📞 快速参考

### 查看当前配置
```python
from function.env_config import EnvConfig
config = EnvConfig.load()
print(f"回复模式: {config.RESPONSE_MODE}")
print(f"动态模式: {config.ENABLE_DYNAMIC_MODE}")
```

### 修改配置
```bash
# 1. 编辑 environment.env
# 2. 重启程序
python main.py
```

### 检查是否生效
```bash
tail -f data/logs/$(date +%Y-%m-%d).log | grep "回复模式"
```

---

**配置系统完整就绪！** ✅

所有可调节参数现在都可以通过 `environment.env` 统一管理，无需修改代码。
