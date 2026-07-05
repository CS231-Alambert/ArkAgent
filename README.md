# ArkAgent

> HarmonyOS NEXT ArkTS MCP Server — TF-IDF 知识检索、25 项语法自检、规则引擎、门禁管道。为 Claude Code 提供 11 个 MCP 工具。

[![Python](https://img.shields.io/badge/Python-3.12+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)
[![MCP](https://img.shields.io/badge/MCP-FastMCP%203.0-7b68ee.svg)](https://github.com/jlowin/fastmcp)
[![HarmonyOS](https://img.shields.io/badge/HarmonyOS-NEXT%20API%2012+-orange.svg)](https://developer.huawei.com/consumer/cn/)

---

## 架构

```
ArkAgent (本仓库)                ArkTS-programming (知识库)
├── arkagent/                    ├── docs/        ← 151 文档, 11 Kit
│   ├── server.py   MCP 入口     ├── SKILL.md     ← Skill 入口
│   ├── config.py   环境变量      ├── REFERENCE.md ← API 速查
│   ├── indexer/    TF-IDF 搜索   ├── PITFALLS.md  ← 错误索引
│   ├── tools/      11 工具       └── EXAMPLES.md  ← 44 示例
│   └── rules/      规则引擎
├── scripts/        文档爬取
├── tests/          测试
└── pyproject.toml
```

ArkAgent 通过 `ARKAGENT_KB_PATH` 环境变量指向 ArkTS-programming 的 `docs/` 目录。

---

## 快速开始

```bash
# 1. 安装
git clone git@github.com:CS231-Alambert/ArkAgent.git
cd ArkAgent
pip install -e . --break-system-packages

# 2. 配置知识库路径
export ARKAGENT_KB_PATH=/path/to/ArkTS-programming/docs

# 3. 启动 MCP Server
python3 -m arkagent

# 4. 或配置为 Claude Code MCP（mcp.json）
```

### 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `ARKAGENT_KB_PATH` | `~/.cc-switch/skills/harmonyos-arkts/docs` | 知识库根目录 |
| `ARKAGENT_INDEX_PATH` | `indexer/index.json` | TF-IDF 索引文件 |
| `ARKAGENT_RULES_PATH` | `~/.claude/rules/ecc/arkts` | 自定义规则目录 |

---

## MCP 工具清单

### 知识检索 (4 tools)

| 工具 | 用途 |
|------|------|
| `arkagent_search_docs` | 151 文档全文搜索 (TF-IDF, <1ms) |
| `arkagent_api_lookup` | API 签名 + 参数 + 返回值 + 示例 |
| `arkagent_find_example` | 44 完整可编译示例检索 |
| `arkagent_list_topics` | 知识库主题目录 + 覆盖率 |

### 代码验证 (4 tools)

| 工具 | 用途 |
|------|------|
| `arkagent_check_syntax` | 25 类 ArkTS 语法错误扫描 |
| `arkagent_check_state_mgmt` | V1/V2 装饰器混用 + `@Prop` 对象检测 |
| `arkagent_validate_imports` | 导入路径合规检查（嵌套花括号 + `as` 别名） |
| `arkagent_scan_project` | 全项目一键检查 |

### 门禁管道 (3 tools)

| 工具 | 用途 |
|------|------|
| `arkagent_gate_scan` | Step 0 — 项目结构扫描 |
| `arkagent_gate_check` | Step 2 — 完整验证 + 检查点写入 |
| `arkagent_gate_status` | 读取当前门禁状态 |

---

## 搜索性能

| 指标 | 数值 | 技术 |
|------|------|------|
| 搜索延迟 | **<1ms** | 倒排索引 + 预计算 TF-IDF |
| 索引加载 | 47ms | JSON → SearchIndex 反序列化 |
| 索引重建 | 2.5s | 151 文档 → 739 section → 11,452 词条 |
| 缓存加速 | 3-5x | hash-based tokenize 缓存 |
| 分词引擎 | jieba (中文) + regex (ASCII) | 混合 tokenizer |

---

## 规则引擎

10 条内置 ArkTS 规则 + 自定义 JSON/YAML 加载：

| 规则 | 类别 | 严重度 |
|------|------|:------:|
| `var` 声明 | syntax | ERROR |
| `any`/`unknown` 类型 | syntax | ERROR |
| `delete` 操作符 | syntax | ERROR |
| `eval()` 调用 | syntax | ERROR |
| `for...in` 循环 | syntax | ERROR |
| `obj["key"]` 方括号 | style | WARN |
| 硬编码密钥 | security | ERROR |
| 布局组件设字体 | component | WARN |
| Shape 无描边 | component | INFO |
| `@ohos.*` 旧导入 | imports | ERROR |

自定义规则放在 `ARKAGENT_RULES_PATH` 目录，JSON/YAML 格式，启动时自动加载。

---

## 相关仓库

| 仓库 | 说明 |
|------|------|
| [ArkTS-programming](https://github.com/CS231-Alambert/ArkTS-programming) | 知识库 + Claude Code Skill |
| [ArkAgent](https://github.com/CS231-Alambert/ArkAgent) | 本仓库 — MCP Server |

---

## License

MIT © 2025
