"""coursekit-contracts 核心 Schema、Fixtures 与锁定同步校验测试。"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import jsonschema
import pytest
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent.parent
SCHEMAS_DIR = ROOT / "schemas"
VALID_DIR = ROOT / "fixtures" / "valid"
INVALID_DIR = ROOT / "fixtures" / "invalid"
PROMPT_GOLDEN = ROOT / "fixtures" / "prompt-envelope" / "prompt_explain.expected.md"

sys.path.insert(0, str(ROOT / "scripts"))
import sync_contracts  # noqa: E402

SCHEMA_BY_PREFIX = {
    "manifest_": "course-inbox-manifest.schema.json",
    "assignment_": "assignment-packet.schema.json",
    "prompt_": "prompt-envelope.schema.json",
    "cli_": "cli-envelope.schema.json",
}


def _load_json(path: Path) -> dict:
    """以 UTF-8 读取 JSON 文件。"""
    return json.loads(path.read_text(encoding="utf-8"))


def _resolve_schema_name(filename: str) -> str:
    """根据样例文件名前缀匹配对应 Schema 文件。"""
    for prefix, schema_name in SCHEMA_BY_PREFIX.items():
        if filename.startswith(prefix):
            return schema_name
    raise AssertionError(f"无法识别样例所属 Schema：{filename}")


def render_prompt_envelope_md(envelope: dict) -> str:
    """按 docs/prompt-rendering.md 规范渲染 PromptEnvelope v1.0。"""
    task = envelope["task"]
    constraints = envelope["constraints"]
    fmt = task["output_contract"]

    fmt_line = f"- 输出格式：{fmt['format']}"
    if fmt.get("max_chars") is not None:
        fmt_line += f"（字数上限：{fmt['max_chars']}）"
    if fmt.get("json_schema_ref"):
        fmt_line += f"（Schema：{fmt['json_schema_ref']}）"

    lines = [
        f"# 任务指令（{task['kind']}）",
        "",
        task["instruction_markdown"],
        "",
        "## 硬性约束",
        f"- 输出语言：{constraints['language']}",
        f"- 必须引用来源定位：{'是' if constraints['cite_sources'] else '否'}",
        "- 严禁编造未给出依据的仿真模拟题：是",
        fmt_line,
        "",
        f"## 权威上下文参考（{len(envelope['context'])} 条）",
    ]
    for idx, item in enumerate(envelope["context"], start=1):
        meta = [f"来源可信度：{item['trust']}"]
        loc = item["locator"]
        if loc.get("page") is not None:
            meta.append(f"页码：p.{loc['page']}")
        if loc.get("timestamp_ms") is not None:
            meta.append(f"时间戳：{loc['timestamp_ms']}ms")
        if loc.get("anchor"):
            meta.append(f"定位：{loc['anchor']}")
        if item.get("truncated"):
            meta.append("已截断：是")
        lines.append(f"### [{idx}] {item['title']}（{'｜'.join(meta)}）")
        lines.append(item["content_markdown"])

    if envelope["assets"]:
        lines.append("")
        lines.append("## 附带图片与素材清单（请一并上传）")
        for asset in envelope["assets"]:
            lines.append(f"- {asset['rel_path']}（{asset['media_type']}）")

    return "\n".join(lines) + "\n"


@pytest.mark.parametrize("schema_path", sorted(SCHEMAS_DIR.glob("*.schema.json")))
def test_schema_is_valid_draft_2020_12(schema_path: Path) -> None:
    """所有契约文件必须合法通过 JSON Schema Draft 2020-12 检查。"""
    schema = _load_json(schema_path)
    Draft202012Validator.check_schema(schema)


@pytest.mark.parametrize("fixture_path", sorted(VALID_DIR.glob("*.json")))
def test_valid_fixtures_pass(fixture_path: Path) -> None:
    """所有合法样例必须完全通过对应 Schema 校验。"""
    schema = _load_json(SCHEMAS_DIR / _resolve_schema_name(fixture_path.name))
    instance = _load_json(fixture_path)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    validator.validate(instance)


@pytest.mark.parametrize("fixture_path", sorted(INVALID_DIR.glob("*.json")))
def test_invalid_fixtures_rejected(fixture_path: Path) -> None:
    """所有违例负例必须被对应 Schema 明确拦截。"""
    schema = _load_json(SCHEMAS_DIR / _resolve_schema_name(fixture_path.name))
    instance = _load_json(fixture_path)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    with pytest.raises(jsonschema.ValidationError):
        validator.validate(instance)


@pytest.mark.parametrize("standard_solution", [None, ""])
def test_assignment_structured_solution(standard_solution: str | None) -> None:
    """规范作答可单独满足已解答要求，终值和详解不能替代规范作答。"""
    schema = _load_json(SCHEMAS_DIR / "assignment-packet.schema.json")
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    packet = _load_json(VALID_DIR / "assignment_solved_structured.json")
    assert packet["solution_markdown"] is None
    assert all(question["answer_markdown"] is None for question in packet["questions"])
    validator.validate(packet)

    packet["questions"][0]["standard_solution"] = standard_solution
    with pytest.raises(jsonschema.ValidationError) as error:
        validator.validate(packet)
    assert error.value.validator == "anyOf"


@pytest.mark.parametrize("empty_field", ["solution_markdown", "answer_markdown"])
def test_assignment_legacy_solution(empty_field: str) -> None:
    """旧版作业包只提供整卷解答或单题答案时仍可通过。"""
    schema = _load_json(SCHEMAS_DIR / "assignment-packet.schema.json")
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    packet = _load_json(VALID_DIR / "assignment_solved.json")
    if empty_field == "solution_markdown":
        packet[empty_field] = None
    else:
        packet["questions"][0][empty_field] = None
    validator.validate(packet)


def test_assignment_figure_path_rejected() -> None:
    """越界路径应在配图路径字段被拒绝。"""
    schema = _load_json(SCHEMAS_DIR / "assignment-packet.schema.json")
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    packet = _load_json(INVALID_DIR / "assignment_bad_figure_path.json")
    with pytest.raises(jsonschema.ValidationError) as error:
        validator.validate(packet)
    assert list(error.value.absolute_path) == ["questions", 0, "figures", 0, "path"]
    assert error.value.validator == "pattern"


@pytest.mark.parametrize("bad_dt", ["not-a-datetime", "2026-12-14", "2026-12-14T12:00:00"])
def test_datetime_format_checker_rejects_invalid_rfc3339(bad_dt: str) -> None:
    """FormatChecker 必须实际启用 date-time 校验并拒绝非 RFC 3339 字符串。"""
    checker = FormatChecker()
    assert "date-time" in checker.checkers, "缺少 date-time FormatChecker（需安装 jsonschema[format-nongpl]）"
    schema = _load_json(SCHEMAS_DIR / "assignment-packet.schema.json")
    validator = Draft202012Validator(schema, format_checker=checker)
    packet = _load_json(VALID_DIR / "assignment_solved.json")
    packet["review"]["confirmed_at"] = bad_dt
    with pytest.raises(jsonschema.ValidationError) as error:
        validator.validate(packet)
    assert error.value.validator == "format"


def test_prompt_envelope_deterministic_golden_render() -> None:
    """PromptEnvelope 确定性渲染结果必须与黄金样例逐字节一致。"""
    envelope = _load_json(VALID_DIR / "prompt_explain.json")
    rendered = render_prompt_envelope_md(envelope).encode("utf-8")
    expected = PROMPT_GOLDEN.read_bytes()
    assert rendered == expected


def test_sync_contracts_and_tamper_detection(tmp_path: Path) -> None:
    """契约同步锁校验应通过，篡改任意文件一字节须立即失败。"""
    hashes = sync_contracts.sync_to_target(tmp_path)
    assert len(hashes) >= 19
    assert sync_contracts.verify_target(tmp_path, ROOT) == []

    target_schema = tmp_path / "contracts" / "schemas" / "cli-envelope.schema.json"
    target_schema.write_bytes(target_schema.read_bytes() + b" ")
    errs = sync_contracts.verify_target(tmp_path, ROOT)
    assert any("SHA-256" in err for err in errs)
