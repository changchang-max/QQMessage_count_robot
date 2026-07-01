# 额外提示词规则配置指南

## 概述

这是一套补充的提示词规则系统，用于在 Agent 层面对松松的聊天行为进行更精细的控制。其优先级**高于**现有的 `prompt_limiter.py`。

### 核心文件
- **`prompt_rules.json`** - 配置文件，定义所有规则（位于 `skills/exes/songong/`）
- **`prompt_rules_manager.py`** - Python 管理器模块（位于 `function/`）
- **`prompt_rules_integration_example.py`** - 集成示例和使用文档

---

## 配置规则详解

### 1. 响应分布规则 (Response Distribution)

**目的**：定义松松平常回复的句数分布

平常情况下，松松的回复遵循以下分布：
- 40% 的概率回复 1 句话
- 40% 的概率回复 2 句话
- 20% 的概率回复 3 句话

**使用场景**：
- ✅ 日常问候："在呢"
- ✅ 正常聊天："行，你呢"
- ✅ 一般话题："好啊，最近还好吗，有点累"

#### 特殊时期（无限制）

当检测到以下情况时，**无视句数限制**：

1. **吵架期间** (`fighting`)
   - 触发词：生气、吵架、不开心、烦死、真的烦死了
   - 行为：可能会长篇表达委屈/生气

2. **道歉期间** (`apologizing`)  
   - 触发词：主动道歉、对不起、我错了
   - 行为：可以更充分地表达歉意

3. **情绪爆发期间** (`emotional_burst`)
   - 触发词：啊啊啊、无语、真的绝了、受委屈
   - 行为：不受常规限制

4. **深度聊天** (`deep_chat`)
   - 触发词：分享龙族剧情、聊动漫、说起喜欢的东西
   - 行为：话多，分享细节

---

### 2. 词频规则 (Word Frequency Rules)

**目的**：对特定词汇的使用频率进行动态控制

#### 示例：降低"烦死"的使用频率

根据使用场景动态调整：
- **真的烦躁时**：高频使用（推荐使用）
- **轻微不满时**：低频使用（30% 概率）
- **日常闲聊时**：最低频率（10% 概率）

替代表达（当不使用原词时）：
- 啊啊啊
- 无语
- 算了
- 一言难尽
- 真的
- 我不管了

---

## 集成方式

### 优先级顺序

```
1. 特殊时期规则 (highest)
   ├─ 吵架/道歉/情绪爆发 → 无限制
   
2. 词频规则  
   ├─ 根据 context 动态调整
   
3. 响应分布规则
   ├─ 1-3 句话的概率分布
   
4. prompt_limiter 规则 (lowest)
   └─ 通用的回复长度限制
```

### 代码集成示例

```python
from function.prompt_rules_manager import get_prompt_rules_manager

# 获取管理器
manager = get_prompt_rules_manager()

# 1. 检测特殊时期
special_period = manager.detect_special_period(user_message)

# 2. 获取句数限制
sentences = manager.get_sentence_count_constraint(special_period)
# 返回：(1, 1) | (2, 2) | (3, 3) | None（无限制）

# 3. 检查词频
should_use = manager.should_use_word("烦死", context="日常闲聊")
# 返回：True/False

# 4. 获取替代表达
alternatives = manager.get_alternative_expressions("烦死")
# 返回：['啊啊啊', '无语', ...]

# 5. 构建 Prompt 约束
constraint = manager.build_constraint_prompt(special_period)
# 返回：约束文本，追加到 System Prompt
```

### 完整系统 Prompt 构建

```python
from function.prompt_rules_integration_example import build_full_system_prompt

# 构建完整 Prompt（同时考虑所有规则）
full_prompt = build_full_system_prompt(
    base_prompt="你是松松...",  # 来自 SKILL.md
    user_message="你烦死了",     # 用户最新消息
    dynamic_mode=True            # 启用动态模式
)

# full_prompt 会自动：
# 1. 检测到"烦死"→ 识别为吵架时期
# 2. 禁用 prompt_limiter 的限制
# 3. 添加特殊时期的约束
# 4. 返回完整的 System Prompt
```

---

## 实际应用场景

### 场景 1：日常闲聊

```
用户: "最近怎么样？"
内部处理:
  - detect_special_period() → NORMAL
  - get_sentence_count_constraint() → 根据概率返回 (1,1) / (2,2) / (3,3)
  - 应用响应分布规则
  
预期回复（示例）:
  "还行吧，有点累"  (2句)
```

### 场景 2：吵架

```
用户: "你天都不找我了，我烦死了"
内部处理:
  - detect_special_period() → FIGHTING (检测到"烦死")
  - get_sentence_count_constraint() → None (无限制)
  - should_use_word("烦死", "吵架") → True (高频)
  
预期回复（示例）:
  "又来这套。我就是最近太忙了。你以为我愿意吗？
   我也想多和你聊天。但你都没想过我的压力。
   真的，有时候我也挺烦的。"  (多句，无限制)
```

### 场景 3：分享兴趣

```
用户: "龙族那个剧情你怎么看？"
内部处理:
  - detect_special_period() → DEEP_CHAT (检测到"龙族")
  - get_sentence_count_constraint() → None (无限制)
  
预期回复（示例）:
  "我觉得那段真的绝了。路明非的成长线特别有意思。
   而且那个龙王的设定... 算了，反正就是很能打。
   你看到哪一段了，咱们讨论讨论。"  (多句分享)
```

---

## 配置修改指南

### 修改回复句数分布

在 `prompt_rules.json` 中修改 `response_distribution.normal_mode.distribution` 字段

### 添加新的特殊时期

在 `response_distribution.special_periods.periods` 数组中添加新对象

### 调整词频规则

在 `word_frequency_rules` 中修改相应词汇的配置

---

## 常见问题

### Q: prompt_rules 和 prompt_limiter 的区别？

**A:** 
- `prompt_limiter` 是**通用的**回复长度限制（NORMAL/RELAXED/STRICT）
- `prompt_rules` 是**特殊化的**规则，针对松松的个性和特定情景
- **优先级**：prompt_rules > prompt_limiter

### Q: 如何在实际项目中使用？

**A:** 在你的 Agent 调用大模型之前：

```python
from function.prompt_rules_manager import apply_prompt_rules

system_prompt = apply_prompt_rules(
    base_prompt=skill_prompt,
    user_message=current_user_message,
    ai_context=conversation_history
)

# 使用 system_prompt 调用大模型
response = llm.chat(
    messages=[{"role": "system", "content": system_prompt}, ...],
    ...
)
```

### Q: 特殊时期的检测准确吗？

**A:** 基于关键词匹配，可能会有误判。如果需要更准确的检测，可以扩展触发词列表

### Q: 可以禁用某些规则吗？

**A:** 可以。在配置中设置 `enabled: false` 或在代码中动态修改

---

## 维护建议

1. **定期审查**：每月检查一次规则是否符合松松的实际行为
2. **数据驱动**：收集真实对话数据，调整概率参数
3. **版本控制**：修改时更新 `last_updated` 字段
4. **测试**：在真实对话前进行小样本测试
