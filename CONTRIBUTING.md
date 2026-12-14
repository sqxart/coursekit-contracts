# 参与贡献

感谢你关注并参与维护 `coursekit-contracts`。本仓库维护 CourseKit 各组件之间的跨项目数据契约，任何改动都会影响下游仓库的校验结果与锁文件哈希，因此请按以下流程提交变更。

## 本地验证环境

要求 Python 3.12 及以上版本：

```bash
python -m venv .venv
# Linux / macOS
source .venv/bin/activate
# Windows PowerShell
.\.venv\Scripts\Activate.ps1

pip install "jsonschema>=4.20,<5" "pytest>=8.0"
python -X utf8 -m pytest tests -v
```

测试套件会验证全部 JSON Schema（Draft 2020-12 合法性）、`fixtures/valid/` 正例、`fixtures/invalid/` 负例、`PromptEnvelope` 黄金渲染结果，以及 `scripts/sync_contracts.py` 的锁文件防篡改机制。

## 契约变更准则

1. **遵循语义化版本（SemVer）**
   - `1.0.x` 仅允许向下兼容的增量扩展（例如新增可选属性、补充测试样例或修订文档）。
   - 删除字段、收紧已有必填约束或修改字段语义等破坏性变更，必须推进主版本号并附迁移说明。
2. **严禁引入敏感数据**
   - `fixtures/`、文档与测试代码一律使用合成占位数据。
   - 禁止出现真实学校名称、真实课程/作业/通知 ID、个人姓名与学号、本机绝对路径、私有仓库地址，以及任何真实 API Key / Token / Cookie。
3. **保持路径与文本规范**
   - 所有文本文件使用 UTF-8（无 BOM）编码与 LF 换行（见 `.gitattributes`）。
   - 契约内的相对路径字段须遵守 `relPath` 约束，拒绝 URL、盘符路径与 `..` 路径穿越。

## 提交 Pull Request 前检查

- [ ] 新增或修改的 Schema 通过 `Draft202012Validator.check_schema` 检查。
- [ ] 为新增约束同步补充 `fixtures/valid/` 与 `fixtures/invalid/` 正反用例，并在 `tests/test_contracts.py` 中覆盖关键边界。
- [ ] 若调整 `PromptEnvelope` 渲染规则，同步更新 `docs/prompt-rendering.md` 与 `fixtures/prompt-envelope/prompt_explain.expected.md`。
- [ ] 在 `CHANGELOG.md` 中记录本次变更。
- [ ] `python -X utf8 -m pytest tests -v` 全部通过。

## 下游锁文件同步

`schemas/` 或 `fixtures/` 发生变更并合入主分支后，下游仓库需运行 `scripts/sync_contracts.py --target <downstream_repo>` 更新本地 `contracts/` 副本与 `contracts/contracts.lock.json`，再通过 `--verify --check-upstream` 确认与上游真源零漂移。

## Commit 信息风格

推荐使用 Conventional Commits 前缀，例如：

- `feat(contracts): add optional field to assignment-packet schema`
- `fix(contracts): tighten relPath pattern for Windows separators`
- `docs(contracts): clarify exit code 7 remediation guidance`
- `ci: run contract validation on Python 3.12 and 3.13`
