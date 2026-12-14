# 安全策略

## 契约安全边界

`coursekit-contracts` 本身不包含网络请求、凭据管理或平台写操作代码，但承担以下跨项目数据边界校验职责：

- **路径安全**：`relPath` 正则明确拦截协议 URL（`://`）、绝对路径、Windows 盘符与 `..` 路径穿越。
- **凭据隔离**：`PromptEnvelope` 通过 `additionalProperties: false` 禁止在交付对象中夹带 `api_key` 等密钥字段。
- **隐私脱敏**：`CourseInboxManifest` 与 `PromptEnvelope` 要求显式声明 `redaction_profile: "v1"`，拒绝未剥离的个人隐私字段。
- **人工确认门禁**：`AssignmentPacket` 要求 `review.human_confirmed=true` 时必须提供合法的 `confirmed_at` 时间戳，下游 CLI 须在未确认时以退出码 `7`（`PACKET_NOT_READY`）拦截。
- **完整性校验**：`scripts/sync_contracts.py` 通过 `contracts/contracts.lock.json` 对全部受管 Schema 与 Fixtures 执行逐字节 SHA-256 校验。

## 支持版本

| 版本 | 安全修复支持 |
| :--- | :---: |
| `1.0.x` | 支持 |
| `< 1.0.0` | 不支持 |

## 报告安全漏洞或隐私问题

如果你在 Schema 校验规则、路径正则、同步脚本或仓库历史/样例中发现安全漏洞、绕过方式或潜在隐私信息，**请勿直接在公开 Issue 中披露细节**。

请通过以下私密渠道提交报告：

- **GitHub Security Advisories**：<https://github.com/sqxart/coursekit-contracts/security/advisories/new>

报告中请尽量提供：

1. 问题涉及的文件路径、Schema 字段或校验逻辑；
2. 最小复现输入（请使用合成数据，勿附真实个人或账号信息）；
3. 影响范围说明与可选修复建议。

维护者会在收到报告后的 7 个工作日内确认响应，并在修复合入及发布安全更新后再协调公开披露。
