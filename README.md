# coursekit-contracts

[![CI](https://github.com/sqxart/coursekit-contracts/actions/workflows/ci.yml/badge.svg)](https://github.com/sqxart/coursekit-contracts/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![JSON Schema](https://img.shields.io/badge/JSON%20Schema-2020--12-brightgreen.svg)](https://json-schema.org/draft/2020-12/schema)

CourseKit 跨项目契约唯一真源，提供 JSON Schema（Draft 2020-12）定义、正反验证黄金 Fixtures、`PromptEnvelope` 确定性渲染规范、统一 CLI `--json` 退出码规范（`0~9`），以及面向下游仓库的 SHA-256 锁定同步脚本。

## 关联仓库

本仓库为以下 CourseKit 开源组件提供统一的数据交换与 CLI 协议约束：

| 仓库 | 角色定位 | 使用的契约 |
| :--- | :--- | :--- |
| [sqxart/exam-sprint-workbench](https://github.com/sqxart/exam-sprint-workbench) | **CourseHub** — 本地课程知识库检索、考纲梳理、错题复盘与备考工作台 | 消费 `CourseInboxManifest`，产出 `PromptEnvelope`、`AssignmentPacket` 与标准 `CLIEnvelope` |
| [sqxart/inkdraft-studio](https://github.com/sqxart/inkdraft-studio) | **InkDraft Studio** — 手写作业与实验报告矢量 PDF 排版渲染引擎 | 消费人工确认后的 `AssignmentPacket` 与 `PromptEnvelope`，输出标准 `CLIEnvelope` |

任何符合本仓库 Schema 的外部课程资料同步适配器或作业处理工具，均可直接产出 `CourseInboxManifest` 或 `AssignmentPacket` 接入上述流程。

## 核心契约一览

| 契约文件 | Schema 标识 | 用途说明 | 配套文档 |
| :--- | :--- | :--- | :--- |
| [`schemas/course-inbox-manifest.schema.json`](schemas/course-inbox-manifest.schema.json) | `coursekit/course-inbox-manifest` | 单门课程资料、通知与作业元数据的增量交换清单（配合同目录 `blobs/`） | — |
| [`schemas/assignment-packet.schema.json`](schemas/assignment-packet.schema.json) | `coursekit/assignment-packet` | 作业采题、结构化解答、人工确认门禁与手写渲染交接包（`packet.json` + `assets/`） | — |
| [`schemas/prompt-envelope.schema.json`](schemas/prompt-envelope.schema.json) | `coursekit/prompt-envelope` | 防跑偏 AI 上下文信封（支持剪贴板与 BYOK 双轨，强制剥离密钥与个人数据） | [`docs/prompt-rendering.md`](docs/prompt-rendering.md) |
| [`schemas/cli-envelope.schema.json`](schemas/cli-envelope.schema.json) | `coursekit/cli-envelope` | 跨组件 CLI `--json` 标准输出信封与 `0~9` 退出码约束 | [`docs/exit-codes.md`](docs/exit-codes.md) |

## 目录结构

```text
coursekit-contracts/
├── schemas/                     # 4 份 JSON Schema 2020-12 契约定义
├── fixtures/
│   ├── valid/                   # 合法正例（每类契约均覆盖关键场景）
│   ├── invalid/                 # 违例负例（路径穿越、隐私字段、非法密钥、未确认门禁等）
│   └── prompt-envelope/         # PromptEnvelope 确定性 Markdown 渲染黄金样例
├── docs/
│   ├── exit-codes.md            # CLI 0~9 退出码与 stdout/stderr 输出规范
│   └── prompt-rendering.md      # PromptEnvelope 确定性渲染模板规则
├── scripts/
│   └── sync_contracts.py        # 同步 schemas/ 与 fixtures/ 并维护 SHA-256 锁清单
└── tests/
    └── test_contracts.py        # Schema、正反样例、黄金渲染与防篡改回归测试
```

## 本地验证

需要 Python 3.12+，安装 `jsonschema` 与 `pytest` 后直接运行测试：

```bash
python -m pip install -e ".[dev]"
# 或直接安装校验依赖：python -m pip install "jsonschema[format-nongpl]>=4.20,<5" "pytest>=8.0"
python -X utf8 -m pytest tests -v
```

## 下游仓库同步与锁校验

`scripts/sync_contracts.py` 会将本仓库的 `schemas/` 与 `fixtures/` 镜像复制到目标仓库的 `contracts/` 目录，并生成逐文件 SHA-256 清单 `contracts/contracts.lock.json`。

以下示例假设下游仓库与 `coursekit-contracts` 位于同一父目录：

```bash
# 1. 同步契约至下游仓库并更新 contracts/contracts.lock.json
python -X utf8 scripts/sync_contracts.py --target ../exam-sprint-workbench
python -X utf8 scripts/sync_contracts.py --target ../inkdraft-studio

# 2. 校验下游仓库 contracts/ 与其本地 contracts.lock.json 逐字节一致
python -X utf8 scripts/sync_contracts.py --target ../exam-sprint-workbench --verify
python -X utf8 scripts/sync_contracts.py --target ../inkdraft-studio --verify

# 3. 同时比对上游 coursekit-contracts 真源，检查是否存在版本漂移
python -X utf8 scripts/sync_contracts.py --target ../exam-sprint-workbench --verify --check-upstream
python -X utf8 scripts/sync_contracts.py --target ../inkdraft-studio --verify --check-upstream
```

## 变更记录、贡献与安全

- 版本变更记录见 [CHANGELOG.md](CHANGELOG.md)
- 参与修改与发版规范见 [CONTRIBUTING.md](CONTRIBUTING.md)
- 契约安全边界与漏洞报告见 [SECURITY.md](SECURITY.md)

## 开源许可

本仓库基于 MIT License 开源分发，完整条款见 [LICENSE](LICENSE)。
