# DVEF-001 v0.4 变更页：版本补档与 D-SPEC #1–#5 裁定（2026-12-29）

> 状态：**v0.4 文本补档，响应外部复算报告 [issue #1](https://github.com/deanhan2026-lang/anima-dvef-open-recompute/issues/1#issuecomment-8172104709)**。
> 本页不修改任何已发布向量或其 `expected`，不修改任何已签发真实判定单元；历史语义按各单元声明的 `spec_version` 执行。
> 外部复算报告：Toshikatsu Oga（HORIZON SHIELD），from-scratch Go 1.24，`coi: independent`，`diff_class: D-SPEC`。

## 0 版本谱系（补上断裂的一格）

| 版本 | 文本 | 生产单元 | 状态 |
|---|---|---|---|
| v0.3 | `kit/DVEF-001_v0.3_判定依据格式.md` | 向量库 v0.2（100 条） | 公开文本 |
| **v0.4** | **本页（差量文本）** | `real_event_recompute/cases/INC-*.dvef.json`（3 条，2026-12-25 起） | **生产口径，本页首次补档** |
| v0.5 | `V0.5_CHANGE_PROPOSAL.md` | — | 提案，未生效 |

v0.4 相对 v0.3 的实际实现差量：①三摘要（含 `output_digest` 排除 `diagnostics`）；②**判分器清单与 `pass^k` 以仓内侧车文件形式提供**（`judge_manifest.json`、`receipt_selfcheck.json`），**三份真实单元本身不携带这两个字段**——因此签名不覆盖 judge 标识，这是诚实边界，不宣称 signed judge binding；③签名 message 构造与 `DOMAIN` 常量不变；④规则 `R-BLACKBOX-RECONCILE` 0.1 见 `RULE_R-BLACKBOX-RECONCILE_v0.1.md`，规则与单元 verdict 的映射见 §8；⑤judge 四文件本体公开于 `judge_sources/`，与 `judge_files_sha256.json` 逐字节对拍。v0.5 提案是把 `judge_manifest` 的完整性要求收紧进 CL2，尚未生效，不影响 v0.4 单元有效性。

> **2026-12-29 18:xx 修订**：本页初版 §0 误称单元携带 `judge_manifest`/`pass^k`，§1 误称 `diagnostics` 不参与签名；两处均由第二次外部复算报告定位，已按实现回源更正（见 §8）。

**承认**：v0.4 单元自 2026-12-25 起即标 `spec_version: 0.4`，但 v0.4 差量文本直到 2026-12-29 才公开。这是发布流程缺口，不是复算者的误读。

## 1 D-SPEC #1 — `output_digest` 排除 `diagnostics`：CONFIRMED（spec-vs-impl）

§6 规定 `digest = SHA-256(canonical_json(output))`，§7.1 又规定 `diagnostics` 不参与摘要计算；三份真实单元把 `diagnostics` 放在 `output` 内，其 `output_digest` 只在排除该字段后成立。照 §6 字面执行的读者会拒绝全部三份单元——**合规读者按文本得到不同结果，是规范缺陷**。

**v0.4 明确（已按第二次报告更正）**：`output_digest` 的计算对象是 `output` 剔除 `diagnostics` 键后的规范化 JSON（`dvef_unit.seal()`）；但 **`signature` 的 payload 是整份单元除 `signature` 字段本身**（`sign_unit()` / `verify_unit_signature()`），**覆盖 `output.diagnostics`**——去掉 diagnostics 验签必失败。所以 `diagnostics` 不参与 `output_digest`，**却参与签名**；初版写「不参与任何摘要与签名」是错的，按该句执行的读者会验签失败。归因：外部报告 #1（摘要口径）、第二次报告 §3（签名覆盖）。

## 2 D-SPEC #2 — `INCONCLUSIVE` 带 `score`：CONFIRMED（规范内部自相矛盾）

- §7.1（v0.2 补充）：`INCONCLUSIVE` 时 `score` **必须为 0**；
- §7.2 `R-REQUIRED-FIELD`：`score` = 缺失字段数；
- 向量 C13 期望：`INCONCLUSIVE` 且 `score = 1`。

三者不能同时成立。**v0.4 裁定**：`score = 0` 是 `INCONCLUSIVE` 的硬约束（理由：score 参与摘要且用于跨实现 CL2 比对，若允许 INCONCLUSIVE 自由取值，则「证据不足」与「判定分值」混淆）；缺失项计数归入 `diagnostics.missing_fields`。`R-REQUIRED-FIELD` 拆分为 `1.0.0`（v0.3 遗留语义，仅用于复算 v0.3 向量）与 `2.0.0`（v0.4 起 score=0、计数入 diagnostics）。C13 的 `expected` 按 §10.5 不修改，按 `spec_version 0.3` 复算。三份真实单元中 `INC-20261216` 为 `INCONCLUSIVE`、`score = 0`，符合本裁定。

## 3 D-SPEC #3 — 大整数碰撞与重复成员名：PARTIALLY CONFIRMED

`{"count":9007199254740993}` 与 `{"count":9007199254740992}` 产生相同 `inputs_digest`：

- **数字部分不是文本空白**：v0.3 §5.3 已规定「数值按 ECMAScript `Number::toString` 序列化」（§2 规范性引用 ECMAScript §7.1.12.1），`> 2^53` 的整数在 IEEE-754 双精度下合并为同一值是该规则的必然结果。v0.4 补一句显式警告：**遵守本规范的 JSON 数值不保证 >2^53 整数精确性；需要精确大整数的场景必须以字符串承载**。
- **重复成员名确为空白**：v0.3 未规定同一对象内同名键出现两次如何处理，不同 JSON 解析器行为不同，会直接破坏 CL0/CL1。v0.4 追加硬约束：**任何对象内出现重复成员名 ⇒ 拒绝该判定单元（`E-DUPLICATE-KEY`），不得按「后者覆盖前者」静默接受**。

## 4 D-SPEC #4 — 多缺陷负样本的 `reason` 顺序：CONFIRMED（spec gap）

§10.1 只规定负样本携带 `mutation_spec`、期望 `valid: false`，并**未枚举 `reason`，也未定义多缺陷同时命中时的优先级**。E01、E20 期望 `digest_mismatch`，E09、E18 期望 `verdict_violation`；逐一核对目标向量（C01/C16/C04/C15）可知四者都同时违反摘要与规则，不存在单一稳定优先级能解释两组不同的期望值。

**v0.4 裁定**：负样本的 `reason` 降级为**诊断字段，不作为合规判据**；合规判据只有 `valid: false`（检出成功）。复算器应报告全部命中缺陷的 `defects[]` 列表，不做人为单选。已发布四个向量的 `expected.reason` 按 §10.5 原样保留，复算器不得因 `reason` 与自身单选值不同而判负样本失败。归因：外部报告 #4。

## 5 D-SPEC #5 — E17 与 A19 向量制作错误：CONFIRMED（errata，不修改已发布样本）

- **E17**：`mutation_spec.path = "/payload/主体"`，但 `target = D06`，其 `payload` 为 `{"artifact_id":"e-001","output":{"verdict":"FAIL","score":2.0}}`，没有 `主体` 成员；含 `主体` 的是 **D07**。既有 `apply_mutation` 用直接赋值实现替换，对不存在的路径实际执行的是**插入新键**，因此 E17 测到的是「向载荷插入任意键会破坏签名」，而非其描述声称的「主体改名」。检测通过属实，但**没有测到声称的东西**。
- **A19**：描述为「孤立代理项不得被静默接受（非键，仅值）」，输入却是 `{"v":"ok","k":1}`，不含任何 UTF-16 孤立代理码元；期望 `canonical = {"k":1,"v":"ok"}` 本身正确。属**描述文本错配**。

按 §10.5「样本库一经发布，不得修改已发布样本的 `expected`」，本页只登记 errata，不改动 `vectors_v0.2.json`。后续以追加方式新增替代向量（E17-R 指向 D07 的 `/payload/主体`；A19-R 描述与输入对齐），旧向量继续按历史语义复算。

## 6 judge 文件本体公开

`judge_files_sha256.json` 中 pin 住的四个文件已按原字节公开于 `judge_sources/`：

| 文件 | sha256（与 pin 一致） |
|---|---|
| `chain.py` | `ee63755680545a5cf0ed510932a54f94530b0cde5421f97a90834b97c1e0e2ca` |
| `dvef_unit.py` | `9f680b17e211991eee9271a5ccd841456336b5d6c54d85b82577a21c91ad2ae3` |
| `judge_integrity.py` | `34e448e9cc7ae0576fed62c497c47713addd5eb713411f50f4ec155f6ca00ec3` |
| `reconciler.py` | `40546c2db87148b6f4c64abd5075a2ba3744430bded789c75ce8f53a166e3f83` |

公开本体解决「digest 证明 judge 没变，不证明 judge 决定什么」的可见性一半；**本体公开不构成独立复算，也不构成背书**——独立复算仍要求第三方按公开文本自写实现、或独立审阅本体后得出自己的判定并自填 `recomputed_by`。清单未签名，防误改不防合谋改（见 `V0.5_CHANGE_PROPOSAL.md`）。

## 7 归因与诚实边界

以上 #1、#2、#4、#5 四条确认缺陷、#3 一部分空白，均由 Toshikatsu Oga 的独立复算报告定位，按原报告保留 `recomputed_by` 与 `coi: independent`。真实单元的形式/digest/签名 PASS 与 159/159 向量结果照原报告记录，本页不改动其归属。**语义层 verdict 在三份真实单元上仍标记为「尚未完成外部独立复算」**，直至按本页文本重新得出判定。


## 8 映射表、registry 绑定与第二次复算裁定（2026-12-29 18:xx 增补）

### 8.1 规则层 → DVEF 单元层映射（此前只在 `dvef_unit.py` 内，现公开）

| 规则 verdict | 单元 verdict |
|---|---|
| `MATCH` | `PASS` |
| `MISMATCH` | `FAIL` |
| `INCONCLUSIVE` | `INCONCLUSIVE` |

| 规则 `reason_code` | 单元 `reason_code` |
|---|---|
| `E-MISSING-LEDGER` | `IN-DATA-MISSING` |
| `WEAK_SEMANTIC_EVIDENCE` | `IN-DATA-MISSING` |
| `E-SCOPE-UNRESOLVABLE` | `IN-PARAM-AMBIGUOUS` |
| `DELEGATION_LINEAGE_BREAK` | `IN-SOURCE-CONFLICT`（刻意不降格为 IN-DATA-MISSING，以保留冲突信号） |

三份真实单元经此映射后，规则文本复算结果与单元声称的 `verdict` / `score` / `output_digest` 3/3 一致。归因：Toshikatsu Oga 第二次复算报告（`recomputed_at 2026-12-29T04:02Z`，非盲测——复算者已见过单元与结论，如实限定）。

### 8.2 scope registry 原文随单元公开

此前复算者只能靠试短文本匹配 `params.scope_registry_digest` 才反推出 registry，现直接公开：

```json
{"watchdog:ai": {"authority_level": "authorize"}}
```

其 `chain.digest` = `b9d187605ae15aff638fe52d09428095219c86ef0cf5e7679808e63eaee3dcfd`，与三份单元 `params.scope_registry_digest` 一致。

### 8.3 规则文本 vs 判分器实现的五处分歧

第二次报告以 20,000 组随机账本（文本无歧义区）验证文本与 `reconciler.py` 完全一致，另以 16 组定向反例提前写下双方答案并全部命中，定位出五处分歧。逐条裁定、风险定级与版本处置见 [`ERRATA_R-BLACKBOX-RECONCILE_v0.1.md`](ERRATA_R-BLACKBOX-RECONCILE_v0.1.md)。规则文本 `9f50909f...` 保持原样不修改——它是本次外部复算所依据的基线；修订以 errata 与后续 `rule_version` 追加，不重签已签发单元。
