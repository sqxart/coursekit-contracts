# Changelog

## [Unreleased]
- 新增 GitHub Actions CI 工作流（`.github/workflows/ci.yml`），在 Python 3.12 / 3.13 下自动运行 `pytest tests -v` 校验全部 Schema 与正反 Fixtures。
- 新增开源社区治理文件：[CONTRIBUTING.md](CONTRIBUTING.md)、[SECURITY.md](SECURITY.md) 与 Bug 反馈模板（`.github/ISSUE_TEMPLATE/bug_report.md`）。
- 完善 [README.md](README.md)，补充状态徽章、CourseKit 公开下游仓库协作说明、核心契约总览与 `scripts/sync_contracts.py` 同步/校验用法。

## [1.0.2] - 2026-12-04
- 脱敏 `fixtures/` 中的示例课程、作业与通知标识。
- 新增仓库根目录 MIT [LICENSE](LICENSE)，并在 [README.md](README.md) 补充开源许可说明与同步示例整理。

## [1.0.1] - 2026-12-04
- 向下兼容扩展 `schemas/assignment-packet.schema.json`：顶层新增可选 `range_filter`；`questionItem` 新增可选 `final_answer`、`standard_solution`、`detailed_explanation`、`figures[]`、`chapter`；`stage="solved"` 支持 `solution_markdown` / `answer_markdown` / `standard_solution` 任一非空通过。
- 新增 `fixtures/valid/assignment_solved_structured.json` 与 `fixtures/invalid/assignment_bad_figure_path.json` 及 `tests/test_contracts.py` 回归用例（28 passed）。
- 通过 `scripts/sync_contracts.py` 同步并锁定各下游仓库（`exam-sprint-workbench`、`inkdraft-studio` 等）的 `contracts/`（`--verify --check-upstream` 零漂移）。

## [1.0.0] - 2026-12-03
- 初始化 `coursekit-contracts` 独立跨项目契约真源仓。
- 新增 4 份 JSON Schema 2020-12：`course-inbox-manifest`、`assignment-packet`、`prompt-envelope`、`cli-envelope`。
- 新增 7 个合法 fixtures、8 个违例负例与 1 份 `PromptEnvelope` 确定性渲染黄金样例。
- 制定统一 CLI `--json` 退出码规范（`0~9`）与 `scripts/sync_contracts.py` SHA-256 锁定同步工具。
