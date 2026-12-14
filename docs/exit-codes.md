# CLI 统一退出码与 `--json` 输出规范

所有遵循 CourseKit 契约的跨项目 CLI（如 `coursehub`、`inkdraft` 及兼容的数据同步工具）在启用 `--json` 时，必须严格遵守 `schemas/cli-envelope.schema.json`：

## 1. 输出流纪律
- `stdout`：**只允许**输出唯一一个 UTF-8（无 BOM）单行或多行 JSON 对象（`ensure_ascii=False`），末尾带一个换行 `\n`；Python CLI 入口须显式执行 `sys.stdout.reconfigure(encoding="utf-8")`。
- `stderr`：所有人类可读日志、进度提示、调试堆栈一律走 `stderr`。
- 参数校验错误（如 `argparse` 失败）在检测到 `--json` 时也必须包装为 `USAGE`（退出码 `2`）的 JSON 信封输出到 `stdout`。

## 2. 统一退出码表（0 ~ 9）

| 退出码 | `status` | `error.type` | 触发场景与处置 |
| :---: | :--- | :--- | :--- |
| `0` | `ok` | — | 成功，`error` 必须为 `null`，`data` 为非空对象 |
| `1` | `error` | `INTERNAL` | 未预期异常（仍须按 JSON 信封输出） |
| `2` | `error` | `USAGE` | CLI 参数错误或非法选项 |
| `3` | `error` | `AUTH_CHALLENGE` | 需要登录、触发图形验证码/滑块或短信验证 |
| `4` | `error` | `ANTI_SPIDER` | 命中反爬熔断页面，须人工冷却或验证 |
| `5` | `error` | `BUSY` | 文件锁被占用（并发同步冲突） |
| `6` | `error` | `CONTRACT_INVALID` | 输入或输出未通过 `coursekit-contracts` Schema 校验 |
| `7` | `error` | `PACKET_NOT_READY` | `AssignmentPacket` 处于 `questions_only` 或 `review.human_confirmed=false` |
| `8` | `error` | `DEPENDENCY_MISSING` | 缺失 `7-Zip`、`LibreOffice`、`WebView2` 等外部运行时 |
| `9` | `partial` | `PARTIAL` | 部分课程/条目失败，已完成项已落盘检查点，`data` 列出失败明细 |
