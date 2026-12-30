# 复算回执模板 / Recompute Receipt Template

> 请用你自己的话如实填写。**任何一项留空，本回执只能按 CL1 以下记录。**
> Fill this in honestly, in your own words. **Any blank field caps this receipt at CL1.**

> **归属声明**：`recomputed_by` 由复算方填写。仓库维护方承诺**不事后修改此字段**。
> **Ownership**: `recomputed_by` is filled in by the recomputing party. Maintainers commit to **never editing this field afterward**.

---

## 基本信息 / Basic information

| 字段 / Field | 你的填写 / Your entry |
|---|---|
| `spec_version`（被复算的规范版本） | |
| `rule_id` + `rule_version`（覆盖到的规则，可多行） | |
| 样本库版本 + 文件 SHA-256 | |
| **`recomputed_by`**（个人/机构 + 实现名与版本） | |
| `recomputed_at`（UTC, ISO-8601） | |
| `environment`（语言、运行时、OS、浮点声明） | |
| 是否使用了本仓库提供的复算器 / Did you use the bundled verifier? | 是 / 否（若否，请说明你的实现） |

### ⚠️ 实现谱系 / `implementation_lineage`（**决定这份回执能不能计入 H1**）

> **用我们的复算器跑我们的样本，等于"按自己的规则裁判自己的运动员"。**
> 协议 G6 明确规定：外部节点跑实现方代码＝独立主体 + **同构实现**，H1 名义可检验、实际被污染。
> **只有跨实现（非同构）复算才计入 H1 与破零统计。**

| 字段 | 你的填写 |
|---|---|
| 你的实现是否为**从零独立编写**？ | 是 / 否 |
| 是否 import / require / 复制了 `kit/` 中任何复算器或 `ed25519_pure.py`？ | 是 / 否（若"是"→ 标为同构，**不计入 H1**） |
| 实现语言 + 版本（须与我方 Python/Node 实现不同族才算跨语言） | |
| 你的复算器代码位置（公开 URL / Gist，供 diff 体积核算） | |
| 与 `kit/verify_stdlib.py` 的 diff 体积或独立编写声明 | |

**判定口径**：任一项填"用了我方代码"→ `implementation_lineage = homomorphic`（同构），
本回执**只记 CL1、不进 H1、不算破零**。这是协议 G6 的硬判据，不是我方苛刻。

## 与你方的关系声明 / Relationship disclosure (COI)

> 这一项决定回执的证据强度。**不填＝按 internal 记录。**
> This determines the evidentiary strength. **Blank = recorded as internal.**

| 选项 / Option | 含义 / Meaning |
|---|---|
| `independent` | 与灵元无隶属、无委托、无利益关系；未参与规范制定 No affiliation, no commission, no stake; not involved in drafting |
| `owner-endorsed` | 由灵元委托或背书，但非其内部主体 Commissioned/endorsed by Lingyuan but not internal |
| `internal` | 灵元体系内主体或实现 Inside Lingyuan |
| `undisclosed` | 不愿披露，按 internal 处理 Prefer not to say — treated as internal |

**你的选择 / Your choice**: ______

> 我们不核验身份真伪。we do not independently verify identity claims.
> 因此标 `independent` 的可信度来自**你公开署名承担的社会成本**，不是来自我们的审查。
> Credibility comes from the social cost of your public signature, not from our review.

### Additional declaration fields (COI spec v0.1)

> Full rules: [`COI_DECLARATION_SPEC_v0.1.md`](real_event_recompute/COI_DECLARATION_SPEC_v0.1.md). Offline checker: [`coi_check.py`](real_event_recompute/coi_check.py).

| Field | Fill in |
|---|---|
| `relationship_disclosure` | Domain relationship (peer / neighbour / implementer / unrelated), prior collaboration, code lineage |
| `commission` | `none` / `paid` / `in-kind` / `undisclosed` (`independent` requires `none`) |
| `implementation_lineage` | `from_scratch` / `independent_review` / `derived_from:<url>` / `imported:<lib>` / `homomorphic` |
| `evidence_trail` | Public code and full output URL, timestamp, rule-text and case-set version |
| `blind_test` | `true` / `false` (if you saw the units or verdicts beforehand, record `false`) |

A disputed `coi` claim is marked `coi: disputed` by the producer while a filed challenge is unresolved, and is not counted as independent by default.

## 复算结果 / Recompute result

| 字段 | 你的填写 |
|---|---|
| 每条 `verdict` + `score` 与声明值是否一致 | 一致 / 不一致（附明细） |
| `diff_class` | `D-NONE` / `D-ENV` / `D-SPEC` / `D-IMPL` / `D-TAMPER` |
| 一致条数 / 总条数 | ___ / ___ |

### 实际输出 / Actual output

```
（粘贴你的完整输出。不要只写结论。/ Paste full output, not just a conclusion.）
```

### 反向测试 / Reverse (discrimination) test

```
（粘贴 --reverse 那一行。应形如「反向测试 N/N 检出」 / Paste the reverse line, e.g. "reverse N/N detected"）
```

## 若不一致：最小复现 / If inconsistent: minimal repro

```
（输入、期望、实际、你的判断 / input, expected, actual, your diagnosis）
```

## 可选：公开签名 / Optional: public signature

```
（GPG fingerprint / 你公开可核验的标识 / any publicly verifiable identity）
```

---

## 提交后会发生什么 / What happens after submission

1. 我们把回执原样收录进 [`receipts/`](receipts/)——**包括 FAIL 和差异报告**。
   We file it verbatim in `receipts/` — **including FAIL and discrepancy reports**.
2. 我们不修改你的 `recomputed_by`、COI 选择、输出原文。
   We do not edit your `recomputed_by`, COI choice, or raw output.
3. 若你发现 `D-SPEC` 或 `D-TAMPER`，我们会开 Issue 公开讨论，不私下消化。
   If you find `D-SPEC` or `D-TAMPER`, we open a public Issue — no private absorption.
4. 这份回执**不会**被我们用来单独声称"外部有效性"。协议门槛见 [README 诚实边界](README.md#诚实边界--honest-boundaries)。
   This receipt alone will **not** be used to claim external validity. See the README's honest boundaries.

---

**感谢你花时间跑一遍。哪怕结果是 FAIL，也比沉默更有价值。**
**Thank you for running it. Even a FAIL is worth more than silence.**
