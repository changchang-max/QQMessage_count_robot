# 📚 项目文档结构

## 📋 文档导航

### 🏠 根目录文档

#### 主文档
- **`README.md`** - 项目主文档
  - 项目概述和功能介绍
  - 快速启动指南
  - 配置说明
  - 项目结构
  - 核心模块功能说明

### 📦 功能文档

#### 消息批处理功能
- **`MESSAGE_BATCHER_GUIDE.md`** - 完整使用指南
  - 功能概述和工作原理
  - 详细配置说明
  - 使用示例和场景
  - 技术实现细节
  - 常见问题解答

- **`MESSAGE_BATCHER_QUICK_REF.md`** - 快速参考卡
  - 一句话概述
  - 配置速查
  - 常用示例
  - 故障排查

#### 提示词规则系统
- **`PROMPT_RULES_SUMMARY.md`** - 快速总结（5分钟）
  - 配置文件位置
  - Python 模块说明
  - 快速上手示例

### 📁 docs/ 目录

#### 提示词规则详细文档
- **`docs/INDEX.md`** - 文档索引导航
  - 快速导航指南
  - 分场景查询表
  - 完整文件清单

- **`docs/PROMPT_RULES_GUIDE.md`** - 详细指南（30分钟）
  - 系统架构设计
  - 规则配置详解
  - 集成方法
  - 最佳实践

- **`docs/PROMPT_RULES_QUICK_REFERENCE.md`** - 快速参考
  - 常用代码片段
  - API 速查
  - 文件位置表

## 🗺️ 文档关系图

```
📁 项目根目录
│
├── 📄 README.md ················· 从这里开始
│   └─▶ 了解项目概况和快速启动
│
├── 📦 消息批处理功能
│   ├── 📄 MESSAGE_BATCHER_GUIDE.md ······ 详细了解
│   └── 📄 MESSAGE_BATCHER_QUICK_REF.md ·· 快速查询
│
├── 📦 提示词规则系统
│   ├── 📄 PROMPT_RULES_SUMMARY.md ········ 快速入门
│   └── 📁 docs/
│       ├── 📄 INDEX.md ················· 导航中心
│       ├── 📄 PROMPT_RULES_GUIDE.md ···· 深入学习
│       └── 📄 PROMPT_RULES_QUICK_REFERENCE.md ·· 速查手册
```

## 🎯 使用场景指南

### 第一次使用项目？
1. 阅读 `README.md` 了解项目
2. 按照 README 中的快速启动指南操作
3. 如需了解特定功能，查看对应的功能文档

### 想配置消息批处理？
1. 快速配置 → `MESSAGE_BATCHER_QUICK_REF.md`
2. 深入了解 → `MESSAGE_BATCHER_GUIDE.md`

### 想调整 AI 回复规则？
1. 快速入门 → `PROMPT_RULES_SUMMARY.md`（5分钟）
2. 详细学习 → `docs/PROMPT_RULES_GUIDE.md`（30分钟）
3. 代码集成 → `docs/PROMPT_RULES_QUICK_REFERENCE.md`
4. 导航查询 → `docs/INDEX.md`

### 开发和集成？
1. 查看 `README.md` 的项目结构部分
2. 查看 `docs/PROMPT_RULES_QUICK_REFERENCE.md` 的 API 速查
3. 查看各功能模块的 GUIDE 文档

## 📝 文档维护原则

### 文档分类
- **README** - 项目级别，总览性文档
- **GUIDE** - 功能详细指南，深入技术细节
- **QUICK_REF** - 快速参考，速查手册
- **SUMMARY** - 快速总结，简明扼要

### 文档位置
- **根目录** - 项目主文档和功能总结性文档
- **docs/** - 详细的技术文档和参考手册

### 何时查阅
- 需要快速配置 → QUICK_REF / SUMMARY
- 需要深入理解 → GUIDE
- 需要导航查询 → INDEX
- 需要项目概览 → README

## 🔄 文档更新记录

### 2026-07-01
- ✅ 清理过时文档
  - 删除 `INSTALLATION_CHECKLIST.md`（安装完成检查清单）
  - 删除 `START_HERE.md`（部署完成总结）
  - 删除 `FRIEND_REQUEST_RESTORED.md`（功能还原记录）
  - 删除 `MESSAGE_BATCHER_CHANGELOG.md`（变更日志）
  - 删除 `PROMPT_RULES_README.md`（冗余文档）

- ✅ 当前文档结构
  - 保留 4 个根目录文档
  - 保留 3 个 docs/ 文档
  - 清晰的功能分类
  - 明确的查阅路径

## 📞 获取帮助

### 文档没有解答您的问题？
1. 查看 `README.md` 的技术支持部分
2. 查看各 GUIDE 文档的常见问题部分
3. 查看 `docs/INDEX.md` 的完整文档索引

### 发现文档问题？
- 文档过时或错误，请更新对应文档
- 文档不清楚，请在对应 GUIDE 中补充说明
- 需要新功能文档，请按照文档分类原则创建

---

**最后更新**：2026-07-01  
**文档版本**：v2.0（清理整理后）
