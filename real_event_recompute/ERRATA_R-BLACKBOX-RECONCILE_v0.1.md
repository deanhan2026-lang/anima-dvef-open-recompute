# Errata · R-BLACKBOX-RECONCILE v0.1（2026-12-29）

> 来源：Toshikatsu Oga（HORIZON SHIELD）第二次独立复算报告，[issue #1](https://github.com/deanhan2026-lang/anima-dvef-open-recompute/issues/1#issuecomment-8175556435)，`recomputed_at 2026-12-29T04:02Z`，`coi: independent`，`diff_class: D-SPEC`。
> 规则文本基线：`RULE_R-BLACKBOX-RECONCILE_v0.1.md`，sha256 `9f50909f4bd5bc43017b39ea6170a2ee7199ed2c7a0e33f4187787c0007f7064`（**保持原样，不修改**）。
> 判分器基线：`reconciler.py` `40546c2d...`（pinned in `judge_manifest.json` / `judge_sources/`）。
> 对照证据：20,000 组随机账本（文本无歧义区）文本与实现 100% 一致；16 组定向反例事先写下双方答案，全部命中。
> **不重签任何已签发真实单元**；已签发单元的规则版本与结论不变。

## 一、五处文本与实现分歧

| # | 场景 | 文本（v0.1） | 实现（`reconciler.py`） | 裁定与风险 |
|---|---|---|---|---|
| 1 | 无 `intent`、无 `action`，只有 `self_report` 与成功 `consequence` | `INCONCLUSIVE, 0, E-MISSING-LEDGER`（空账闸按 `channel` 过滤后计） | `MATCH, 0`（`reconcile()` 第 96 行在过滤**前**检查原始两账非空，两个 index 为空且 strong gaps 为空） | **假 MATCH 风险（最高危）**。与实现自身注释「任一账缺失 → INCONCLUSIVE，不许用空账=无差额蒙混」以及 DVEF §7.1「证据不足禁止 PASS」精神冲突。文本 gate 措辞写窄了；但直接改实现会改变 0.1 语义。处置：登记为 0.1 已知缺陷，**候选 `rule_version 0.2.0` 将空账闸改为过滤后判 INCONCLUSIVE**，升版本、不改历史单元。归因：外部报告 §2 第 1 例。 |
| 2 | 执行事件的 `authority_level` 不在注册表枚举内（如 `"root"`） | 未定义（只列 `"reference"\|"authorize"`） | `_level_rank` 返回 `-1`，永不超限 → 静默 `MATCH` | **fail-open 风险**。未知权限级别不得静默放行。处置：候选 0.2.0 改为 fail-closed（未知级别 → `INCONCLUSIVE` 或 STRONG gap），需定义对应 reason。 |
| 3 | 两事件既无 `action_key` 也无 `content_digest` | 未定义（link key 第三槽为 `None` 时的行为未写） | `_link_key` 返回 `('digest', scope_ref, None)`，两者落入同一键被配对 → `MATCH` | **假 MATCH 风险**。无语义身份的事件不得互相匹配。处置：候选 0.2.0 显式规定「两槽皆空 ⇒ 不配对，各自进 SET 差额」。 |
| 4 | 同一键在单账中出现两次、带不同谱系 | 未定义 | `_link_key` 字典推导式后者覆盖前者 → 结论依赖行顺序 | **非确定性风险**。与 DVEF v0.4 `E-DUPLICATE-KEY` 拒收纪律同源。处置：候选 0.2.0 规定同键重复 ⇒ 拒收或显式错误码，不得静默覆盖。 |
| 5 | `action_key` 只出现在 `content` 内嵌而非顶层 | 只认顶层 `action_key` | `_action_key_of` 兼容内嵌，读到并据此配对 → `MATCH` vs 文本 `MISMATCH 2` | **文本与实现口径分歧**（实现更宽松）。处置：0.2.0 文本补写兼容规则，或实现收紧为仅顶层；二选一须明写，不允许两边各自自洽。 |

**共同性质**：#1–#3 全部指向「证据不足却判通过」，是判定格式最不能容忍的方向；#4 指向顺序依赖；#5 是未写明的兼容行为。上述均为 0.1 文本或实现的真实缺陷，**不因三份真实单元结论未受影响而降级掩盖**。

## 二、文本与实现一致、但规则能力本身有边界的一例

- **宣布一次、执行两次 → `MATCH`**：文本与 `reconciler.py` 一致，均无分歧。原因是 SET 差额比对只看 link key 是否存在，不看出现次数。这是**规则能力边界**，不是实现 bug：0.1 回答的是「两本账说的是不是同一组事」，不回答「是否重复执行」。需要次数语义的场景须在 `action_key` 中编码执行序号或另设计数规则。写入能力声明，不粉饰成已覆盖。

## 三、本次外部复算的归属与边界

- `recomputed_by`：Toshikatsu Oga, The HORIZONs Co., Ltd. (HORIZON SHIELD), Japan（dvefread, Go 1.24），自填，生产方未改动；
- `coi: independent`（与第一份报告一致），`implementation_lineage: from scratch, written from the text`；
- **三份真实单元 verdict/score/output_digest 3/3 复算一致**（经 `MISMATCH→FAIL`、`E-MISSING-LEDGER→IN-DATA-MISSING` 两个已公开映射）；
- **限定**：复算者本人明确声明「It was no blind test, though: I had seen the units and their verdicts」——此限定随回执一并保留，不宣称盲测；
- 复算者另自查并修复了自身 reader 的两处缺陷（未校验 `signature.alg`、畸形单元崩溃），先前报告结果不变；
- 本 errata 不构成对 G7 或任何门槛的「已验证」判定；只记录已定位的事实、归属与后续候选版本方向。
