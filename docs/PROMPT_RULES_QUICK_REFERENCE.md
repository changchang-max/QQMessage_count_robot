# 提示词规则快速参考

## 文件位置

| 文件 | 位置 | 说明 |
|------|------|------|
| 配置文件 | `skills/exes/songong/prompt_rules.json` | JSON 配置，定义所有规则 |
| 管理器 | `function/prompt_rules_manager.py` | Python 模块，核心逻辑 |
| 示例代码 | `function/prompt_rules_integration_example.py` | 集成示例 |
| 完整文档 | `docs/PROMPT_RULES_GUIDE.md` | 详细文档 |

---

## 核心概念

### 响应分布 (1-3 句话)

平常情况下的回复概率：
- 40% 回复 1 句
- 40% 回复 2 句  
- 20% 回复 3 句

### 特殊时期 (无限制)

以下情况时无视长度限制：
- 🔴 吵架 (烦死、生气等)
- 💬 道歉 (对不起、我错了等)
- 😢 情绪爆发 (啊啊啊、无语等)
- ✨ 深度聊天 (龙族、火影等)

### 词频控制 (降低"烦死"频率)

- **烦躁时**：高频使用 ✅
- **轻微不满**：30% 使用
- **日常闲聊**：10% 使用

替代表达：啊啊啊、无语、算了等

---

## 使用流程

### 1. 检测特殊时期

```python
manager = get_prompt_rules_manager()
period = manager.detect_special_period(user_message)
# 返回：NORMAL / FIGHTING / APOLOGIZING / EMOTIONAL_BURST / DEEP_CHAT
```

### 2. 获取句数限制

```python
constraint = manager.get_sentence_count_constraint(period)
# 返回：(1, 1) / (2, 2) / (3, 3) / None (无限)
```

### 3. 构建 Prompt 约束

```python
constraint_text = manager.build_constraint_prompt(period)
# 返回：文本，追加到 System Prompt
```

### 4. 完整 Prompt 构建

```python
from function.prompt_rules_integration_example import build_full_system_prompt

full_prompt = build_full_system_prompt(
    base_prompt=skill_prompt,
    user_message=user_input
)
# 返回：完整的 System Prompt
```

---

## 配置修改

### 修改回复分布

编辑 `prompt_rules.json`：

```json
"response_distribution": {
  "normal_mode": {
    "distribution": {
      "1_sentence": 0.5,    // 修改比例
      "2_sentences": 0.3,
      "3_sentences": 0.2
    }
  }
}
```

### 添加特殊时期

在 `special_periods.periods` 中添加：

```json
{
  "name": "你的时期名",
  "triggers": ["触发词1", "触发词2"],
  "constraint": "none",
  "notes": "说明"
}
```

### 调整词频

编辑 `word_frequency_rules` 中的相应词汇配置

---

## 优先级顺序

```
1️⃣  特殊时期规则        (最高)
    ↓
2️⃣  词频规则
    ↓
3️⃣  响应分布规则
    ↓
4️⃣  prompt_limiter 规则   (最低)
```

特殊时期检测到时，会禁用后面所有规则。

---

## 常用快捷代码

### 获取全局管理器

```python
from function.prompt_rules_manager import get_prompt_rules_manager
manager = get_prompt_rules_manager()
```

### 快速应用规则

```python
from function.prompt_rules_manager import apply_prompt_rules
full_prompt = apply_prompt_rules(base_prompt, user_message)
```

### 检查词频

```python
manager.should_use_word("烦死", context="日常闲聊")  # True/False
manager.get_alternative_expressions("烦死")        # ['啊啊啊', ...]
```

### 获取配置信息

```python
info = manager.get_config_info()
# {
#   "file": "文件路径",
#   "exists": True/False,
#   "config": "配置说明",
#   "priority": "high",
#   "last_updated": "2026-07-01"
# }
```

---

## 示例场景

### 正常聊天

```
用户: "最近怎么样？"
→ 期间类型: NORMAL
→ 句数: 1-3 句（按概率）
→ 示例回复: "还行吧" 或 "还行吧，有点累" 或 "还行吧，有点累，工作太多了"
```

### 吵架

```
用户: "你烦死我了"
→ 期间类型: FIGHTING (检测到"烦死")
→ 句数: 无限制
→ 示例回复: "你以为我愿意啊？最近工作太忙了..."  (可多句)
```

### 分享兴趣

```
用户: "龙族怎么样？"
→ 期间类型: DEEP_CHAT (检测到"龙族")
→ 句数: 无限制
→ 示例回复: "那段真的绝了。路明非的成长线...而且设定也很有意思..."  (可多句)
```

---

## 故障排查

### 规则文件找不到？

检查文件路径：`skills/exes/songong/prompt_rules.json`

```python
from pathlib import Path
file = Path("skills/exes/songong/prompt_rules.json")
print(f"文件存在: {file.exists()}")
```

### 规则没有生效？

1. 确认调用了 `get_prompt_rules_manager()`
2. 检查 `build_constraint_prompt()` 返回值
3. 验证返回值是否添加到了 System Prompt

### 检测不到特殊时期？

在 `prompt_rules.json` 中添加触发词，或检查触发词是否与用户消息匹配

---

## 最后更新

- 创建日期：2026-07-01
- 最后修改：2026-07-01
- 版本：v1.0

详见 `docs/PROMPT_RULES_GUIDE.md`
