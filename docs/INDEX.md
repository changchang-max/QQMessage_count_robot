# 📚 提示词规则系统 - 完整文档索引

## 🎯 快速导航

### 我是新手，应该从哪里开始？

1. **5 分钟快速入门** → [`PROMPT_RULES_SUMMARY.md`](./PROMPT_RULES_SUMMARY.md)
2. **30 分钟深入学习** → [`docs/PROMPT_RULES_GUIDE.md`](./docs/PROMPT_RULES_GUIDE.md)
3. **随时查询参考** → [`docs/PROMPT_RULES_QUICK_REFERENCE.md`](./docs/PROMPT_RULES_QUICK_REFERENCE.md)

### 我想快速做某件事

| 我想做... | 查看... |
|---------|--------|
| 验证系统是否正常 | `python verify_prompt_rules.py` |
| 修改回复分布规则 | `PROMPT_RULES_SUMMARY.md` → 修改配置 |
| 在代码中使用规则 | `docs/PROMPT_RULES_QUICK_REFERENCE.md` → 常用快捷代码 |
| 理解整个系统 | `docs/PROMPT_RULES_GUIDE.md` |
| 查询特定功能 | `docs/PROMPT_RULES_QUICK_REFERENCE.md` → 文件位置表 |

---

## 📁 文档结构

```
QQMessage_count_robot/
├── PROMPT_RULES_README.md              ⭐ 完整系统说明（最全面）
├── PROMPT_RULES_SUMMARY.md             ⭐ 快速总结（最简洁）
├── verify_prompt_rules.py              🧪 验证脚本
├── docs/
│   ├── PROMPT_RULES_GUIDE.md           📖 详细指南
│   ├── PROMPT_RULES_QUICK_REFERENCE.md 📋 快速参考
│   └── INDEX.md                        📚 本文件
├── skills/exes/songong/
│   ├── prompt_rules.json               ⚙️  配置文件
│   ├── SKILL.md                        👤 松松的基础 Prompt
│   ├── persona.md                      💭 性格定义
│   └── memory.md                       💾 关系记忆
└── function/
    ├── prompt_rules_manager.py         🔧 核心管理器
    ├── prompt_rules_integration_example.py  📝 使用示例
    └── prompt_limiter.py               📏 原有限制模块
```

---

## 📄 文档详解

### 1. `PROMPT_RULES_SUMMARY.md` ⭐ **推荐首先阅读**

**用途**：快速了解系统，5-10 分钟

**内容**：
- 三件最重要的事
- 核心规则速览（30 秒）
- 使用代码（5 分钟学会）
- 修改配置（3 步）
- 常见问题速答

**适合**：初学者、快速上手

---

### 2. `PROMPT_RULES_README.md` ⭐ **最全面的说明**

**用途**：完整系统描述，了解全貌

**内容**：
- 系统已成功部署说明
- 已创建的所有文件列表
- 快速开始指南
- 核心功能详解
- 优先级顺序
- 配置修改指南
- 测试验证
- 与现有系统的关系

**适合**：项目管理员、系统维护者

---

### 3. `docs/PROMPT_RULES_GUIDE.md` 📖 **最详细的教程**

**用途**：深入学习，30-60 分钟

**内容**：
- 完整的配置规则详解
- JSON 配置文件说明
- 特殊时期详细说明
- 词频规则工作流程
- 集成方式和优先级
- 实际应用场景（3 个完整例子）
- 常见问题及解答
- 维护建议

**适合**：开发者、深入研究

---

### 4. `docs/PROMPT_RULES_QUICK_REFERENCE.md` 📋 **日常查询**

**用途**：快速查询，即用参考

**内容**：
- 文件位置速查表
- 核心概念总结
- 使用流程（4 步）
- 配置修改速查
- 常用快捷代码
- 优先级顺序图
- 故障排查表

**适合**：日常开发、快速查询

---

## 🔧 核心文件说明

### 配置文件：`prompt_rules.json`

```json
{
  "response_distribution": {      // 回复分布规则
    "normal_mode": {
      "distribution": {
        "1_sentence": 0.4,        // 40% 一句
        "2_sentences": 0.4,       // 40% 两句
        "3_sentences": 0.2        // 20% 三句
      }
    },
    "special_periods": {
      "periods": [                // 特殊时期列表
        { "name": "吵架", ... },
        { "name": "道歉", ... },
        // ...
      ]
    }
  },
  "word_frequency_rules": {       // 词频规则
    "烦死": {
      "base_frequency": 0.15,     // 基础 15% 使用率
      "usage_context": [...]      // 根据 context 调整
    }
  }
}
```

**修改建议**：
- 每月审查一次
- 根据数据驱动调整参数
- 更新 `last_updated` 时间戳

---

### Python 模块：`prompt_rules_manager.py`

**主要类**：
- `PromptRulesManager` - 核心管理器
- `SpecialPeriodType` - 特殊时期枚举

**主要方法**：
- `detect_special_period()` - 检测特殊时期
- `get_sentence_count_constraint()` - 获取句数限制
- `should_use_word()` - 检查词频
- `build_constraint_prompt()` - 构建约束文本

**全局函数**：
- `get_prompt_rules_manager()` - 获取单例实例
- `apply_prompt_rules()` - 快速应用规则

---

### 集成示例：`prompt_rules_integration_example.py`

**主要函数**：
- `build_full_system_prompt()` - 构建完整 prompt（推荐使用）
- `check_word_usage()` - 检查词频

---

## 🧪 验证脚本：`verify_prompt_rules.py`

**用途**：检查系统是否正确安装

**验证项**（9 项）：
- 文件完整性检查（5 项）
- JSON 格式验证（1 项）
- Python 模块导入测试（2 项）
- 功能测试（1 项）

**运行方式**：
```bash
python verify_prompt_rules.py
```

**预期输出**：
```
✅ 所有验证通过！系统已准备就绪
验证结果: 9/9 项通过
```

---

## 🚀 使用流程

### 场景 1：日常开发

```
1. 写代码时需要生成松松的回复
   ↓
2. 调用 build_full_system_prompt()
   ↓
3. 将完整 prompt 传给大模型
   ↓
4. 获得符合规则的回复
```

### 场景 2：修改规则

```
1. 打开 prompt_rules.json
   ↓
2. 修改相应配置
   ↓
3. 更新时间戳
   ↓
4. 运行 verify_prompt_rules.py 验证
   ↓
5. 完成
```

### 场景 3：添加新规则

```
1. 阅读 PROMPT_RULES_GUIDE.md
   ↓
2. 在 special_periods 中添加新时期
   ↓
3. 或在 word_frequency_rules 中添加新词汇
   ↓
4. 测试验证
   ↓
5. 完成
```

---

## 📊 优先级对照表

| 优先级 | 规则类型 | 作用 | 何时适用 |
|--------|---------|------|---------|
| 1️⃣ (高) | 特殊时期 | 禁用所有限制 | 吵架、道歉、情绪爆发、深度聊天 |
| 2️⃣ | 词频规则 | 动态调整词汇 | 所有时期 |
| 3️⃣ | 响应分布 | 1-3 句概率 | 正常时期 |
| 4️⃣ (低) | prompt_limiter | 通用限制 | 正常时期 |

---

## 💡 快速小贴士

### 最常用的命令

```python
# 一行代码搞定
from function.prompt_rules_integration_example import build_full_system_prompt
full_prompt = build_full_system_prompt(base_prompt, user_message)
```

### 如何修改规则？

```
编辑：skills/exes/songong/prompt_rules.json
验证：python verify_prompt_rules.py
```

### 如何检查特殊时期？

```python
manager = get_prompt_rules_manager()
period = manager.detect_special_period(user_message)
```

### 如何调整词频？

```json
"烦死": {
  "base_frequency": 0.15,  // 改这个数字
  ...
}
```

---

## 🎓 学习路径建议

### 路径 A：快速上手（1 小时）

1. 读 `PROMPT_RULES_SUMMARY.md`（5 分钟）
2. 看 `docs/PROMPT_RULES_QUICK_REFERENCE.md`（10 分钟）
3. 运行 `python verify_prompt_rules.py`（2 分钟）
4. 在代码中尝试使用（30 分钟）
5. 修改一个配置参数测试（15 分钟）

### 路径 B：深入学习（3 小时）

1. 读 `PROMPT_RULES_README.md`（20 分钟）
2. 读 `docs/PROMPT_RULES_GUIDE.md`（60 分钟）
3. 研究 `prompt_rules_manager.py` 源码（40 分钟）
4. 看 `prompt_rules_integration_example.py` 示例（20 分钟）
5. 在自己的代码中集成（40 分钟）

### 路径 C：持续维护（每月 30 分钟）

1. 查看使用统计
2. 根据实际对话调整参数
3. 添加新的触发词或特殊时期
4. 运行验证确保没有问题

---

## 🔗 相关文档

### 原有系统文档

- `skills/exes/songong/SKILL.md` - 松松的基础 Prompt
- `skills/exes/songong/persona.md` - 性格和说话风格
- `skills/exes/songong/memory.md` - 关系记忆
- `function/prompt_limiter.py` - 原有的回复长度限制

### 项目文档

- `README.md` - 项目总览
- `environment.env.example` - 环境配置示例

---

## 📞 常见问题速答

**Q: 我应该先读哪个文档？**

A: `PROMPT_RULES_SUMMARY.md`，然后根据需要选择其他

**Q: 系统是否已验证？**

A: 是的，所有 9 项验证都通过了 ✅

**Q: 如何在生产环境中使用？**

A: 在调用大模型前调用 `build_full_system_prompt()`

**Q: 可以同时应用多个规则吗？**

A: 可以，系统按优先级自动应用

**Q: 如何禁用某个规则？**

A: 在配置中设置 `enabled: false`

---

## 🎉 总结

✅ **系统已完全部署并验证**

📚 **文档完整且易于理解**

🚀 **可以立即投入使用**

💡 **提供多个学习和参考路径**

---

## 版本信息

- **系统版本**：v1.0
- **文档版本**：v1.0
- **创建日期**：2026-07-01
- **最后更新**：2026-07-01
- **状态**：✅ 已验证并准备就绪

---

**开始使用**：从 [`PROMPT_RULES_SUMMARY.md`](./PROMPT_RULES_SUMMARY.md) 开始！
