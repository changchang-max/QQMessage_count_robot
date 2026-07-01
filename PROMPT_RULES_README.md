# 额外提示词规则系统 - 安装完成

## ✅ 系统已成功部署

所有组件已创建并验证通过。本系统用于对松松的聊天行为进行精细化控制，优先级高于现有的 `prompt_limiter.py`。

---

## 📦 已创建的文件

### 1. 配置文件
- **`skills/exes/songong/prompt_rules.json`** 
  - JSON 格式配置文件，定义了所有规则
  - 包含：响应分布、特殊时期、词频控制等

### 2. Python 模块
- **`function/prompt_rules_manager.py`** (286 行)
  - 核心管理器类 `PromptRulesManager`
  - 负责加载、解析和应用规则
  - 提供单例模式的全局实例

- **`function/prompt_rules_integration_example.py`** (115 行)
  - 集成示例和使用文档
  - 包含 `build_full_system_prompt()` 函数
  - 展示如何与 `prompt_limiter` 协作

### 3. 文档
- **`docs/PROMPT_RULES_GUIDE.md`** (247 行)
  - 完整详细文档
  - 包含配置说明、场景示例、常见问题

- **`docs/PROMPT_RULES_QUICK_REFERENCE.md`** (232 行)
  - 快速参考卡
  - 常用命令、文件位置、故障排查

### 4. 验证工具
- **`verify_prompt_rules.py`** (154 行)
  - 系统验证脚本
  - 检查文件、模块、功能是否正常

---

## 🚀 快速开始

### 1. 验证安装

```bash
python verify_prompt_rules.py
```

预期输出：`✅ 所有验证通过！系统已准备好使用`

### 2. 基本使用

```python
from function.prompt_rules_manager import get_prompt_rules_manager

# 获取管理器
manager = get_prompt_rules_manager()

# 检测特殊时期
period = manager.detect_special_period("我烦死了")
# 返回：SpecialPeriodType.FIGHTING

# 获取句数限制
constraint = manager.get_sentence_count_constraint(period)
# 返回：None（无限制）

# 构建 Prompt 约束
constraint_text = manager.build_constraint_prompt(period)
# 返回：约束文本，追加到 System Prompt
```

### 3. 完整 Prompt 构建

```python
from function.prompt_rules_integration_example import build_full_system_prompt

# 同时考虑所有规则
full_prompt = build_full_system_prompt(
    base_prompt=skill_prompt,  # 来自 SKILL.md
    user_message=user_input,   # 用户消息
    dynamic_mode=True          # 启用动态模式
)

# 使用 full_prompt 调用大模型
response = llm.chat(
    messages=[{"role": "system", "content": full_prompt}, ...],
    ...
)
```

---

## 🎯 核心功能

### 1. 响应分布规则 (1-3 句话)

平常情况下的回复概率分布：
- 40% 回复 1 句话
- 40% 回复 2 句话
- 20% 回复 3 句话

### 2. 特殊时期规则 (无限制)

以下时期会禁用长度限制：

| 时期 | 触发词 | 说明 |
|------|-------|------|
| 🔴 吵架 | 生气、吵架、烦死等 | 可长篇表达委屈 |
| 💬 道歉 | 对不起、我错了等 | 可充分表达歉意 |
| 😢 情绪爆发 | 啊啊啊、无语等 | 不受常规限制 |
| ✨ 深度聊天 | 龙族、火影等 | 可话多分享细节 |

### 3. 词频规则 (降低"烦死"频率)

根据上下文动态调整词汇使用频率：

| 场景 | 频率 | 概率 |
|------|------|------|
| 真的烦躁时 | high | ✅ 推荐使用 |
| 轻微不满时 | low | 30% 使用 |
| 日常闲聊时 | minimal | 10% 使用 |

替代表达：啊啊啊、无语、算了、一言难尽等

---

## 📋 优先级顺序

```
1️⃣  特殊时期规则     (最高) → 禁用所有后续规则
    ↓
2️⃣  词频规则        → 动态调整词汇
    ↓
3️⃣  响应分布规则     → 1-3 句话概率
    ↓
4️⃣  prompt_limiter    (最低) → 通用限制
```

---

## 🔧 配置修改

### 修改回复分布

编辑 `prompt_rules.json`：

```json
"response_distribution": {
  "normal_mode": {
    "distribution": {
      "1_sentence": 0.5,
      "2_sentences": 0.3,
      "3_sentences": 0.2
    }
  }
}
```

### 添加新的特殊时期

在 `special_periods.periods` 中添加新对象

### 调整词频

编辑 `word_frequency_rules` 中的相应配置

### 更新时间戳

修改配置后，记得更新 `last_updated` 字段

---

## 📚 文档导航

| 文档 | 内容 | 用途 |
|------|------|------|
| `PROMPT_RULES_GUIDE.md` | 完整详细文档 | 深入理解系统 |
| `PROMPT_RULES_QUICK_REFERENCE.md` | 快速参考卡 | 日常查询 |
| `prompt_rules_integration_example.py` | 代码示例 | 学习使用方式 |

---

## 🧪 测试验证

运行验证脚本检查：

```bash
# 完整验证（9 项检查）
python verify_prompt_rules.py

# 预期输出：✅ 所有验证通过！系统已准备好使用
```

验证项包括：
- ✅ 文件完整性检查（5 项）
- ✅ JSON 格式验证（1 项）
- ✅ Python 模块导入测试（2 项）
- ✅ 功能测试（1 项）

---

## 💡 使用建议

1. **先看快速参考** → `PROMPT_RULES_QUICK_REFERENCE.md`
2. **再看完整文档** → `PROMPT_RULES_GUIDE.md`
3. **查看代码示例** → `prompt_rules_integration_example.py`
4. **修改配置** → `prompt_rules.json`
5. **运行验证** → `verify_prompt_rules.py`

---

## 🔗 与现有系统的关系

### prompt_limiter.py

- **作用**：通用的回复长度限制（NORMAL/RELAXED/STRICT）
- **优先级**：低于 prompt_rules
- **协作**：特殊时期时禁用，正常时配合使用

### SKILL.md (松松的基础 Prompt)

- **作用**：定义松松的性格、记忆、规则
- **优先级**：最低（所有规则都是对其补充）
- **协作**：作为 `build_full_system_prompt()` 的 base_prompt

### 完整系统流程

```
用户消息
    ↓
检测特殊时期（prompt_rules）
    ↓
若特殊时期 → 禁用长度限制，添加特殊约束
若正常 → 检查词频，应用响应分布
    ↓
最后应用 prompt_limiter（如需要）
    ↓
构建完整 System Prompt
    ↓
调用大模型
```

---

## 🎓 示例场景

### 场景 1：日常闲聊

```
用户: "最近怎么样？"
→ 期间: NORMAL
→ 句数: 1-3 句（按概率分布）
→ 示例回复: "还行吧，有点累"
```

### 场景 2：吵架时期

```
用户: "你烦死我了"
→ 期间: FIGHTING
→ 句数: 无限制
→ 示例回复: "你以为我愿意啊？我最近工作太忙...
           真的没想冷落你。但你都没想过我的压力..."
```

### 场景 3：分享兴趣

```
用户: "龙族那段怎么样？"
→ 期间: DEEP_CHAT
→ 句数: 无限制
→ 示例回复: "那段真的绝了。路明非的成长线特别有意思。
           而且龙王的设定... 咱们讨论讨论。"
```

---

## 📞 故障排查

### Q: 规则文件找不到？

**A:** 检查文件路径
```python
from pathlib import Path
file = Path("skills/exes/songong/prompt_rules.json")
print(f"文件存在: {file.exists()}")
```

### Q: 规则没有生效？

**A:** 
1. 确认调用了 `get_prompt_rules_manager()`
2. 检查 `build_constraint_prompt()` 返回值
3. 验证返回值是否添加到了 System Prompt

### Q: 检测不到特殊时期？

**A:** 在配置中添加相关触发词

详见 `PROMPT_RULES_GUIDE.md` 常见问题部分

---

## ✨ 下一步

1. **集成到 Agent**
   - 在调用大模型前调用 `build_full_system_prompt()`
   - 或使用 `apply_prompt_rules()` 快速应用

2. **监控和优化**
   - 收集真实对话数据
   - 根据实际行为调整概率参数

3. **持续迭代**
   - 定期审查规则是否贴切
   - 添加新的特殊时期或词汇

4. **团队共享**
   - 分享文档给相关开发者
   - 在 code review 时讨论规则调整

---

## 📝 版本信息

- **系统版本**：v1.0
- **创建日期**：2026-07-01
- **最后更新**：2026-07-01
- **状态**：✅ 已验证并准备就绪

---

有任何问题或建议，欢迎参考文档或提出 issue！
