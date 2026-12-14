# PromptEnvelope 确定性渲染规范

`CourseHub` 与 `InkDraft` 在生成"复制给外部免费 AI"的提示词文本时，必须从同一个 `PromptEnvelope v1.0` JSON 按以下确定性规则渲染（已提供黄金对照样例 `fixtures/prompt-envelope/prompt_explain.expected.md`）：

1. 标题行：`# 任务指令（<task.kind>）` + 空行 + `<task.instruction_markdown>`。
2. `## 硬性约束` 列表（固定顺序，LF 换行）：
   - `- 输出语言：<constraints.language>`
   - `- 必须引用来源定位：<是|否>`
   - `- 严禁编造未给出依据的仿真模拟题：是`
   - `- 输出格式：<output_contract.format>`（若 `max_chars` 非空，追加 `（字数上限：<max_chars>）`；若 `json_schema_ref` 非空，追加 `（Schema：<json_schema_ref>）`）
3. `## 权威上下文参考（<len(context)> 条）`：
   - 逐条输出 `### [<idx>] <title>（来源可信度：<trust>[｜页码：p.<page>][｜时间戳：<timestamp_ms>ms][｜定位：<anchor>][｜已截断：是]）`
   - 紧接 `content_markdown`。
4. 若存在 `assets` 非空，附加 `## 附带图片与素材清单（请一并上传）`，逐行输出 `- <rel_path>（<media_type>）`。
5. 全文末尾保留唯一 `\n`。
