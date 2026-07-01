# Kiro 参数配置规范

## 📋 规范说明

这是为 Kiro IDE 建立的参数配置规范。所有项目中**可调节的参数**都应该通过以下方式管理，而不是硬编码在代码中。

## 🎯 核心原则

### 原则1：参数集中管理
✅ **正确方式** - 参数在 environment.env 中定义
```env
FEATURE_PARAM=value
```

❌ **错误方式** - 参数硬编码在代码中
```python
FEATURE_PARAM = "value"  # 不好！
```

### 原则2：通过配置中转层访问
✅ **正确方式** - 通过 config.py 或 env_config.py 访问
```python
from config import FEATURE_PARAM
value = FEATURE_PARAM
```

❌ **错误方式** - 直接在代码中读取环境变量
```python
import os
value = os.environ.get("FEATURE_PARAM")  # 不好！
```

### 原则3：参数文档完整
✅ **正确方式** - 参数有说明和默认值
```env
# 功能说明
# 可选值: option1 / option2 / option3
# 默认值: option1
FEATURE_PARAM=option1
```

❌ **错误方式** - 参数没有说明
```env
FEATURE_PARAM=value
```

## 📐 完整的参数添加流程

### 步骤1：在 environment.env 中定义参数

```env
# ===== 新功能配置 =====
# 功能的详细说明
# 可选值: value1 / value2 / value3
# 默认值: value1
NEW_FEATURE_PARAM=value1

# 另一个参数（布尔类型）
# 是否启用新功能
# 可选值: true / false
# 默认值: false
ENABLE_NEW_FEATURE=false
```

### 步骤2：在 env_config.py 中声明

```python
class EnvConfig:
    """环境配置管理类"""
    
    # 新功能相关配置
    NEW_FEATURE_PARAM: str
    ENABLE_NEW_FEATURE: bool
    
    def __init__(self):
        # ... 其他配置 ...
        
        # ===== 新功能配置 =====
        self.NEW_FEATURE_PARAM = os.environ.get("NEW_FEATURE_PARAM", "value1")
        self.ENABLE_NEW_FEATURE = os.environ.get("ENABLE_NEW_FEATURE", "false").lower() == "true"
```

### 步骤3：在 config.py 中暴露（可选，用于顶层访问）

```python
# ===== 新功能配置 =====
NEW_FEATURE_PARAM = os.environ.get("NEW_FEATURE_PARAM", "value1")
ENABLE_NEW_FEATURE = os.environ.get("ENABLE_NEW_FEATURE", "false").lower() == "true"
```

### 步骤4：在需要的地方使用

```python
from function.env_config import EnvConfig

env_config = EnvConfig.load()
if env_config.ENABLE_NEW_FEATURE:
    param = env_config.NEW_FEATURE_PARAM
    # 使用参数
```

### 步骤5：添加文档说明

在相关的 README 或 ENV_CONFIG_GUIDE.md 中添加：

```markdown
| 参数 | 类型 | 可选值 | 默认值 | 说明 |
|------|------|--------|--------|------|
| NEW_FEATURE_PARAM | string | value1/value2 | value1 | 新功能的参数说明 |
| ENABLE_NEW_FEATURE | bool | true/false | false | 是否启用新功能 |
```

## 📋 参数分类

### 1. LLM 和 AI 相关
```env
AGNES_API_KEY=...
AGNES_BASE_URL=...
AGENT_TEMPERATURE=0.7
AGENT_MAX_TOKENS=500
RESPONSE_MODE=normal
```

### 2. WebSocket 和网络相关
```env
WS_HOST=0.0.0.0
WS_PORT=9001
NAPCAT_TOKEN=...
```

### 3. 定时任务相关
```env
REFINE_HOUR=4
REFINE_MINUTE=0
HEARTBEAT_INTERVAL=300
```

### 4. 回复模式相关
```env
RESPONSE_MODE=normal
ENABLE_DYNAMIC_MODE=false
WORK_HOURS_MODE=strict
CASUAL_HOURS_MODE=normal
NIGHT_HOURS_MODE=relaxed
```

### 5. UI/UX 相关
```env
MESSAGE_TIME_PER_CHAR=0.1
MESSAGE_MIN_DELAY=0.5
MESSAGE_MAX_DELAY=5.0
```

## 🔄 参数类型转换规范

在 env_config.py 中，不同类型的参数需要适当转换：

### 字符串（String）
```python
self.STRING_PARAM = os.environ.get("STRING_PARAM", "default")
```

### 整数（Integer）
```python
self.INT_PARAM = int(os.environ.get("INT_PARAM", "100"))
```

### 浮点数（Float）
```python
self.FLOAT_PARAM = float(os.environ.get("FLOAT_PARAM", "0.5"))
```

### 布尔值（Boolean）
```python
self.BOOL_PARAM = os.environ.get("BOOL_PARAM", "false").lower() == "true"
```

### 列表（List，用逗号分隔）
```env
PARAM_LIST=item1,item2,item3
```

```python
self.PARAM_LIST = os.environ.get("PARAM_LIST", "").split(",")
```

## 📝 参数命名规范

### 命名方式
- 全大写
- 单词用下划线分隔
- 有意义的前缀或分类

### 示例
```env
# ✅ 好的命名
RESPONSE_MODE                # 清晰的功能分类
ENABLE_DYNAMIC_MODE          # 动作 + 功能名
WORK_HOURS_MODE              # 时间段 + 功能

# ❌ 不好的命名
MODE                         # 太模糊
PARAM                        # 没有意义
X                            # 不明确
```

## 🔍 参数验证

在 env_config.py 的 validate() 方法中添加参数验证：

```python
def validate(self) -> bool:
    """验证配置项"""
    errors = []
    
    # 检查回复模式是否有效
    valid_modes = ["normal", "relaxed", "strict"]
    if self.RESPONSE_MODE not in valid_modes:
        errors.append(f"无效的 RESPONSE_MODE: {self.RESPONSE_MODE}")
    
    # 检查数值范围
    if not (0 <= self.AGENT_TEMPERATURE <= 1):
        errors.append(f"AGENT_TEMPERATURE 应在 0-1 之间")
    
    if errors:
        for error in errors:
            print(f"配置错误: {error}")
        return False
    
    return True
```

## 📊 环境配置示例

### 开发环境（environment.env）
```env
# 宽松的开发配置
RESPONSE_MODE=relaxed
ENABLE_DYNAMIC_MODE=false
AGENT_TEMPERATURE=0.9
DEBUG=true
```

### 生产环境（environment.env.prod）
```env
# 严格的生产配置
RESPONSE_MODE=normal
ENABLE_DYNAMIC_MODE=true
WORK_HOURS_MODE=strict
CASUAL_HOURS_MODE=normal
AGENT_TEMPERATURE=0.7
DEBUG=false
```

### 测试环境（environment.env.test）
```env
# 测试配置
RESPONSE_MODE=strict
ENABLE_DYNAMIC_MODE=false
AGENT_TEMPERATURE=0.5
```

## 🚀 使用不同环境配置

```bash
# 使用默认配置
python main.py

# 使用生产环境配置
cp environment.env.prod environment.env
python main.py

# 使用本地覆盖配置
cp environment.env.example environment.env.local
# 编辑 environment.env.local，然后加载它
```

## ✅ 检查清单

添加新参数时，使用此清单确保完整：

- [ ] 在 environment.env 中添加参数定义和注释
- [ ] 在 env_config.py 中声明类型
- [ ] 在 env_config.py 中实现读取逻辑
- [ ] 添加类型转换（如果需要）
- [ ] 在 validate() 中添加验证逻辑
- [ ] 编写文档说明（ENV_CONFIG_GUIDE.md）
- [ ] 测试参数的读取和使用
- [ ] 检查默认值是否合理
- [ ] 检查参数名称是否清晰

## 📞 参考示例

### 完整的参数添加示例

**environment.env**
```env
# ===== 回复限制配置 =====
# 回复模式: normal（1-3句）/ relaxed（1-5句）/ strict（1句）
RESPONSE_MODE=normal

# 是否启用动态模式调整（根据时间自动切换）
ENABLE_DYNAMIC_MODE=false

# 工作时间模式（9-17点）
WORK_HOURS_MODE=strict

# 休闲时间模式（18-23点）
CASUAL_HOURS_MODE=normal

# 晚夜时间模式（0-8点）
NIGHT_HOURS_MODE=relaxed
```

**env_config.py**
```python
class EnvConfig:
    # 回复限制配置
    RESPONSE_MODE: str
    ENABLE_DYNAMIC_MODE: bool
    WORK_HOURS_MODE: str
    CASUAL_HOURS_MODE: str
    NIGHT_HOURS_MODE: str
    
    def __init__(self):
        # 回复限制配置
        self.RESPONSE_MODE = os.environ.get("RESPONSE_MODE", "normal").lower()
        self.ENABLE_DYNAMIC_MODE = os.environ.get("ENABLE_DYNAMIC_MODE", "false").lower() == "true"
        self.WORK_HOURS_MODE = os.environ.get("WORK_HOURS_MODE", "strict").lower()
        self.CASUAL_HOURS_MODE = os.environ.get("CASUAL_HOURS_MODE", "normal").lower()
        self.NIGHT_HOURS_MODE = os.environ.get("NIGHT_HOURS_MODE", "relaxed").lower()
    
    def validate(self) -> bool:
        valid_modes = ["normal", "relaxed", "strict"]
        if self.RESPONSE_MODE not in valid_modes:
            print(f"错误: RESPONSE_MODE 必须是 {valid_modes} 之一")
            return False
        return True
```

**使用**
```python
from function.env_config import EnvConfig

config = EnvConfig.load()
pool.set_response_mode(config.RESPONSE_MODE)
if config.ENABLE_DYNAMIC_MODE:
    pool.adjust_mode_by_time()
```

## 🎯 总结

遵循此规范的好处：

✅ 所有参数一目了然  
✅ 修改参数无需改代码  
✅ 容易管理不同环境配置  
✅ 新人容易理解项目配置  
✅ 便于参数验证和错误检查  

---

**此规范适用于所有 Kiro 项目！** 📝
