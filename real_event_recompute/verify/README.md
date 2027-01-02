# DVEF 逐字段核验器 / Field-by-Field Answer Verifier

> 只读 · 零依赖 · 可离线 · 不上传 · 不重跑判定 · 不签发回执
> Read-only, stdlib-only, offline-capable, no upload, no recomputation, no receipt issuance.

## 交付前三问 / Three questions before delivery

**Q1 · 本质问题（Why，非 What）**
公开复算已有独立回执，但每份回执的比对都靠各方自写临时脚本。历史上同类实现因口径不同（`sha256:` 前缀、空 `reason_code`、非核心 `evidence` 扩展字段、gap 七成员）报过 3/3 假失败。本质问题不是「少一个比对脚本」，而是**比对层口径没有公共、只读、可独立复用的载体**。本工具固化这层口径；它不调用生产方判定器，因此不构成「用我方尺子量我方」。

**Q2 · 证据性质（"做对了" ≠ "做得对"）**
8/8 自检通过、42/42 真数据一致、负例被检出，证明的是**比对口径自洽且与已发布盲轮一致**；不证明 R-BLACKBOX-RECONCILE v0.2.2 的规则对真实行为有效，也不构成 H1 或 G7 的独立复算回执。

**Q3 · 反方攻击（查真数据）**
- 真数据：Kuang Mi（`kuangmi-bit`）外部 gist 42 条答案 vs 已解封 `blind_0.2.2/answers.json` → `MATCH`，42 对齐、42 一致、0 核心分歧、42 条 `evidence` 扩展说明正确归入非核心。
- 双实现对拍：CLI 与本地网页报告除 `tool` 标识外**逐字段完全一致**。
- 负例：翻转 1 条 `verdict` → `DIVERGENCE 1`，精确指出 case 与字段。

## 规范化口径 / Canonicalization

核心字段（参与比对）：`verdict`, `score`, `reason_code`, `output_digest`, `diagnostics_digest`, `gaps`。
每条 gap 只取七成员：`type`, `subtype`, `strength`, `scope_ref`, `digest`, `ledger`, `event_index`。

| 情形 | 处理 |
|---|---|
| `reason_code` 为 `""` 或 `null` | 等价（归一为 `null`） |
| `score` 为数字字符串 | 归一为整数 |
| `output_digest` / `diagnostics_digest` 带 `sha256:` 前缀 | 剥前缀并记格式说明，不产生假分歧 |
| `gaps[].digest` | 短标签（如 `3e3e` 或 `""`），仅小写归一 |
| gap 或顶层非核心字段（如 `evidence`、`recomputed_by`、`coi`） | 单列为扩展说明，不产生核心分歧 |
| `name` 缺失 / 多余 / 重复 | 视为核心分歧 |
| gaps 数组顺序 | 按 canonical JSON 排序后比对 |

`canon(x)` = UTF-8 bytes of `json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False)`，与 `RULE_R-BLACKBOX-RECONCILE_v0.2.2.md` §2 一致。

## 用法 / Usage

### CLI（Python ≥3.8，纯标准库）

```bash
python3 compare_answers.py --self-test
python3 compare_answers.py --a answers.json --b other_answers.json
python3 compare_answers.py --a answers.json --b other_answers.json --json > report.json
```

退出码：`0` = 核心全一致；`1` = 有核心分歧；`2` = 输入错误。
输入格式：答案对象数组，或 `{"answers": [...]}` 包装。

### 本地网页（零网络请求）

浏览器打开 `index.html`，选择两份 JSON，点「逐字段比对」。文件只在浏览器内存中读取，**绝不上传**；可下载 JSON 报告。

### GitHub Action

`.github/workflows/verify-answers.yml`：`workflow_dispatch` 输入两份 JSON 的 raw URL，运行同一 CLI 并把摘要写入 job summary。Action 只做比对，不构成认证。

## 诚实边界 / Honest boundaries

1. 本工具**不重跑判定单元**。要主张独立复算，必须按规则文本自写 reader；见 [`../INDEPENDENT_IMPLEMENTATION.md`](../INDEPENDENT_IMPLEMENTATION.md)。
2. `MATCH` 只说明两份答案核心字段一致，不说明哪一份对、也不说明规则有效。
3. `recomputed_by` 由复算方自填，生产方不代填、不事后修改。
4. 分歧与一致同等公开；errata 不重签既有单元。

规则文本：[`../RULE_R-BLACKBOX-RECONCILE_v0.2.2.md`](../RULE_R-BLACKBOX-RECONCILE_v0.2.2.md) ·
回执史：[`../RECEIPTS.md`](../RECEIPTS.md) ·
v0.2.2 42 条已解封答案：[`../blind_0.2.2/answers.json`](../blind_0.2.2/answers.json)

MIT License.
