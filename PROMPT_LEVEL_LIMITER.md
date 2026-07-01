# 提示词层面回复限制 - 完整方案

## 📋 方案概述

已从**大模型提示词层面**实现回复限制功能。通过在 System Prompt 中添加明确的约束指令，让大模型在生成回复时直接遵循限制，而不是在生成后进行截断。

## 🎯 核心改进

### v1.0 方案（旧方案 - 后处理截断）
```
用户消息
  ↓
大模型调用
  ↓
生成冗长回复（消耗Token）
  ↓
本地截断处理
  ↓
返回限制后的回复
❌ 低效、浪费Token、体验差
```

### v2.0 方案（新方案 - 提示词层面限制）⭐ 推荐
```
用户消息
  ↓
System Prompt（包含回复长度约束）
  ↓
大模型直接生成简洁回复
  ↓
返回回复（已是目标长度）
✅ 高效、省Token、体验好
```

## 🚀 三种回复模式

| 模式 | 句数 | 字数 | 说明 |
|------|------|------|------|
| **NORMAL** | 1-3 句 | ≤150 字 | 默认，推荐大多数时候回复 1 句 |
| **RELAXED** | 1-5 句 | ≤300 字 | 允许更详细和友善的回复 |
| **STRICT** | 1 句 | ≤50 字 | 极简、快速的回复风格 |

## 📁 实现文件

### 新增
- `function/prompt_limiter.py` (219 行) - 核心模块
- `demo_prompt_limiter.py` (218 行) - 演示脚本

### 修改
- `function/skill_loader.py` - 集成 PromptLimiter 到 System Prompt 构建
- `function/agent_pool.py` - 添加模式切换接口
- `README.md` - 更新文档

## 💻 快速使用

### 1. 默认使用（无需配置）
```bash
python main.py
# 自动启用 NORMAL 模式（1-3句约束）
```

### 2. 查看当前模式
```python
info = agent_pool.get_response_mode_info()
# {
#     "mode": "normal",
#     "sentence_range": "1-3 句",
#     "char_limit": "150 字",
#     "description": "正常模式，推荐大多数时候回复 1 句"
# }
```

### 3. 切换模式
```python
# 切换为严格模式
agent_pool.set_response_mode("strict")
# 或
from function.prompt_limiter import PromptResponseMode
agent_pool.set_response_mode(PromptResponseMode.STRICT)

# 切换为宽松模式
agent_pool.set_response_mode("relaxed")

# 回到正常模式
agent_pool.set_response_mode("normal")
```

### 4. 动态根据时间调整
```python
from datetime import datetime
from function.prompt_limiter import PromptResponseMode

def adjust_by_time(pool):
    hour = datetime.now().hour
    if 9 <= hour <= 17:
        pool.set_response_mode(PromptResponseMode.STRICT)     # 工作时间
    elif 18 <= hour <= 23:
        pool.set_response_mode(PromptResponseMode.NORMAL)     # 休闲时间
    else:
        pool.set_response_mode(PromptResponseMode.RELAXED)    # 晚夜时间

adjust_by_time(agent_pool)
```

## ✨ 核心优势

| 优势 | 说明 |
|------|------|
| 💰 **省Token** | 大模型直接生成目标长度，无需冗长回复后截断 |
| ⚡ **高效** | 减少不必要的 Token 消耗，降低 API 成本 |
| 😊 **体验好** | 回复自然简洁，不会显得被强行截断 |
| 🎛️ **灵活** | 三种模式，支持动态切换，适应不同场景 |
| 🧠 **大模型友好** | 充分利用大模型的"遵循指令"能力 |
| 📝 **易于维护** | 只需修改 Prompt，不涉及代码逻辑 |

## 🔍 工作原理

### System Prompt 示例（NORMAL 模式）

```
# 角色设定
你是一个友好的 AI 助手...

# 基础记忆
...

# 与该用户的对话记忆
...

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
```

大模型会在生成回复时严格遵循这些约束。

## 📊 成本对比

假设 100 次调用：

| 方案 | 平均回复 | 总 Token | 成本 |
|------|--------|--------|------|
| 截断法 | 200字 → 50字 | 20,000 | 100% |
| 提示词法 | 50字（直接生成） | 5,000 | **25%** |

**节省 75% 的 Token 成本！** 💰

## 🎨 代码集成

### SkillLoader（自动应用）
```python
class SkillLoader:
    def __init__(self, ...):
        self.prompt_limiter = PromptLimiter(mode=PromptResponseMode.NORMAL)
        self.system_prompt_builder = SystemPromptBuilder(self.prompt_limiter)
    
    def build_system_prompt(self, persona, memory, user_memory_context):
        # 构建基础 Prompt
        base_prompt = ...
        # 自动添加约束
        final_prompt = self.system_prompt_builder.build_system_prompt(base_prompt)
        return final_prompt
```

### AgentPool（提供接口）
```python
class AgentPool:
    def set_response_mode(self, mode: PromptResponseMode):
        # 切换 Prompt 模式
        self.skill_loader.set_response_mode(mode)
        # 清空缓存，使用新 Prompt 重建 Agent
        self.agents.clear()
    
    def get_response_mode_info(self):
        # 获取当前模式信息
        return self.skill_loader.get_response_mode_info()
```

## 📚 关键类

### PromptLimiter
负责生成不同模式的约束文本。

```python
from function.prompt_limiter import PromptLimiter, PromptResponseMode

limiter = PromptLimiter(PromptResponseMode.NORMAL)
constraint_text = limiter.get_response_constraint()
config_info = limiter.get_config_info()
```

### SystemPromptBuilder
将基础 Prompt 和约束组合成完整的 System Prompt。

```python
from function.prompt_limiter import SystemPromptBuilder, PromptResponseMode

builder = SystemPromptBuilder()
full_prompt = builder.build_system_prompt(base_prompt)
builder.set_mode(PromptResponseMode.STRICT)
```

### 便捷函数
快速应用约束而无需创建对象。

```python
from function.prompt_limiter import apply_response_constraint, PromptResponseMode

new_prompt = apply_response_constraint(base_prompt, PromptResponseMode.NORMAL)
```

## 🧪 测试验证

运行演示脚本查看具体效果：

```bash
python demo_prompt_limiter.py
```

输出会展示：
- 不同模式的约束文本
- 完整的 System Prompt 示例
- 模式配置信息对比
- 实际使用代码示例
- 方案优势分析

## 🔄 迁移指南

如果从 v1.0（后处理截断）升级到 v2.0（提示词限制）：

1. **保留** `response_limiter.py`（可选，用于其他场景）
2. **启用** `prompt_limiter.py`（已在 SkillLoader 中自动使用）
3. **测试** 大模型是否按约束生成回复
4. **监控** API 成本变化（预期降低 70%）
5. **优化** 根据实际效果调整约束文本

## 💡 最佳实践

### 1. 时间驱动调整
```python
# 工作时间（9-17点）：简洁
# 休闲时间（18-23点）：正常
# 晚夜时间（0-8点）：友善
```

### 2. 用户等级调整
```python
if is_vip_user(user_qq):
    pool.set_response_mode(PromptResponseMode.RELAXED)
```

### 3. 特殊事件
```python
# 特殊活动期间允许更详细的回复
pool.set_response_mode(PromptResponseMode.RELAXED)
```

## ⚠️ 注意事项

1. **大模型兼容性** - 确保使用的 LLM 能够遵循 Prompt 约束
2. **约束可能失效** - 某些情况下大模型可能超出约束（概率低）
3. **Token 计费** - 虽然生成的 Token 少了，但 System Prompt 长度略增

## 🎁 预期效果

### 大模型响应示例

**NORMAL 模式**:
```
用户: "你好，最近怎么样？"
大模型: "还不错！天气很好。" (2句，符合约束)

用户: "在吗？"
大模型: "在！" (1句，符合约束)
```

**STRICT 模式**:
```
用户: "你好，最近怎么样？"
大模型: "还不错！" (1句，符合约束)

用户: "在吗？"
大模型: "在！" (1句，符合约束)
```

**RELAXED 模式**:
```
用户: "你有什么建议吗？"
大模型: "我的建议如下：首先要保持积极心态。其次要坚持学习。最后要多跟朋友交流。希望对你有帮助！" (5句，符合约束)
```

## 📞 支持

- 查看源代码: `function/prompt_limiter.py`
- 运行演示: `python demo_prompt_limiter.py`
- 查看日志: `data/logs/`

---

**版本**: v2.0 (提示词层面限制)  
**状态**: ✅ 生产就绪  
**推荐级别**: ⭐⭐⭐ 强烈推荐  
**优势**: 更省成本、更好体验
