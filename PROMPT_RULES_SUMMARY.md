# 提示词规则系统 - 快速总结

## 你需要知道的三件事

### 1️⃣ 配置文件在这里

```
skills/exes/songong/prompt_rules.json
```

这个 JSON 文件定义了松松的所有聊天规则：
- 🔢 平常回复分布：40% 一句、40% 两句、20% 三句
- 🔴 特殊时期规则：吵架/道歉/情绪爆发/深度聊天时无限制
- 📝 词频控制：减少"烦死"的使用频率

### 2️⃣ Python 模块在这里

```
function/prompt_rules_manager.py       # 核心管理器
function/prompt_rules_integration_example.py  # 使用示例
```

### 3️⃣ 文档在这里

```
docs/PROMPT_RULES_GUIDE.md             # 完整文档（最详细）
docs/PROMPT_RULES_QUICK_REFERENCE.md   # 快速参考（最实用）
PROMPT_RULES_README.md                 # 这个目录中的完整说明
```

---

## 核心规则（30 秒速览）

### 平常聊天

松松平常回复遵循概率分布：

```
40% → 1句  "在呢"
40% → 2句  "在呢，玩吗"
20% → 3句  "在呢，玩吗，有点累"
```

### 特殊时期（无限制）

遇到这些情况时，打破常规限制：

| 时期 | 触发词 | 反应 |
|------|--------|------|
| 吵架 | 烦死、生气 | 长篇表达委屈 |
| 道歉 | 对不起、我错了 | 充分表达歉意 |
| 情绪爆发 | 啊啊啊、无语 | 多句倾诉 |
| 兴趣话题 | 龙族、火影 | 话多分享细节 |

### 词频控制

"烦死"这个词根据场景调整：

```
日常闲聊 → 10% 使用
轻微不满 → 30% 使用
真的烦躁 → 推荐使用
```

用替代词：啊啊啊、无语、算了、真的...

---

## 使用代码（5 分钟学会）

### 最简单的方式

```python
from function.prompt_rules_integration_example import build_full_system_prompt

# 一行代码搞定
full_prompt = build_full_system_prompt(
    base_prompt=skill_prompt,
    user_message=user_input
)
```

### 更详细的方式

```python
from function.prompt_rules_manager import get_prompt_rules_manager

manager = get_prompt_rules_manager()

# 检测时期
period = manager.detect_special_period(user_message)
# 返回：NORMAL / FIGHTING / APOLOGIZING / EMOTIONAL_BURST / DEEP_CHAT

# 获取约束
constraint = manager.build_constraint_prompt(period)

# 构建完整 prompt
full_prompt = base_prompt + constraint
```

---

## 修改配置（3 步）

### 步骤 1：打开配置文件

```
skills/exes/songong/prompt_rules.json
```

### 步骤 2：找到要修改的部分

```json
// 修改回复分布
"distribution": {
  "1_sentence": 0.4,
  "2_sentences": 0.4,
  "3_sentences": 0.2
}

// 修改词频
"word_frequency_rules": {
  "烦死": {
    "base_frequency": 0.15,
    ...
  }
}

// 添加特殊时期
"special_periods": {
  "periods": [
    { "name": "...", "triggers": [...] }
  ]
}
```

### 步骤 3：更新时间戳

```json
"last_updated": "2026-07-01"  // 修改为今天
```

---

## 验证安装

```bash
python verify_prompt_rules.py
```

预期输出：
```
✅ 所有验证通过！系统已准备好使用
```

---

## 优先级（重要！）

系统会按这个顺序应用规则：

```
1. 特殊时期规则 ← 如果匹配，禁用后续所有规则
2. 词频规则
3. 响应分布规则
4. prompt_limiter 规则 ← 原有系统
```

所以：**特殊时期时，所有限制都会被禁用**

---

## 文件对应关系

```
prompt_rules.json
    ↑
    |--- 读取/解析
    |
prompt_rules_manager.py
    ↑
    |--- 使用
    |
build_full_system_prompt()
    ↑
    |--- 返回完整 prompt
    |
大模型调用
```

---

## 常用快捷命令

### 获取管理器

```python
from function.prompt_rules_manager import get_prompt_rules_manager
manager = get_prompt_rules_manager()
```

### 检测特殊时期

```python
period = manager.detect_special_period("用户消息")
```

### 检查词频

```python
should_use = manager.should_use_word("烦死", context="日常闲聊")
```

### 获取替代词

```python
alts = manager.get_alternative_expressions("烦死")
```

### 构建约束文本

```python
constraint = manager.build_constraint_prompt(period)
```

---

## 测试场景

### 场景 1：正常聊天

```
输入：最近怎么样
→ 期间：NORMAL
→ 概率：返回 (1,1) 或 (2,2) 或 (3,3)
→ 示例：你呢 / 还好，有点累 / 还好，有点累，工作太多
```

### 场景 2：吵架

```
输入：你烦死我了
→ 期间：FIGHTING
→ 约束：无限制
→ 示例：（可以长篇表达）
```

### 场景 3：兴趣话题

```
输入：龙族怎么样
→ 期间：DEEP_CHAT
→ 约束：无限制
→ 示例：（可以多句分享）
```

---

## 后续步骤

1. ✅ **阅读本文** - 了解基本概念
2. 📖 **阅读完整文档** - `PROMPT_RULES_GUIDE.md`
3. 💻 **集成到代码** - 调用 `build_full_system_prompt()`
4. 🧪 **运行验证** - `python verify_prompt_rules.py`
5. 🔧 **根据需要修改** - 编辑 `prompt_rules.json`

---

## 常见问题速答

**Q: 我应该从哪个文档开始？**

A: 本文 → 快速参考 → 完整文档

**Q: 我如何在我的代码中使用这个系统？**

A: 在调用大模型前，用 `build_full_system_prompt()` 构建 prompt

**Q: 如何修改规则？**

A: 编辑 `prompt_rules.json`，然后运行验证

**Q: 特殊时期如何检测？**

A: 自动扫描用户消息中的触发词

**Q: 可以禁用某些规则吗？**

A: 可以，在配置中设置 `enabled: false`

---

## 更多帮助

- **详细指南**：`docs/PROMPT_RULES_GUIDE.md`
- **快速查询**：`docs/PROMPT_RULES_QUICK_REFERENCE.md`
- **代码示例**：`function/prompt_rules_integration_example.py`
- **验证工具**：`verify_prompt_rules.py`

---

**系统状态**：✅ 已验证并准备就绪

**版本**：v1.0

**日期**：2026-07-01
