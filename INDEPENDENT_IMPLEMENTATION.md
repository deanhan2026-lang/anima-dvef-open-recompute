# 独立实现指引 / Guide to Writing Your Own Verifier

> **这份文档故意不给你代码。**
> **This document deliberately gives you no code.**

---

## 为什么要自己写 / Why write your own

协议 G6（外部审阅共识 10 项之一）的原话：

> 「外部节点跑实现方代码 = 独立主体 + 同构实现，H1 名义可检验、实际被污染。」
> **只有跨实现（非同构）复算才计入 H1。**

用我们的复算器跑我们的样本，等于**按我们写的规则裁判我们自己的运动员**。那能证明"可复现"，不能证明"判据是硬的"。

所以我们把优先级说清楚：

| 路径 | 价值 | 计入 H1 / 破零 |
|---|---|---|
| **A. 你按规范自己写复算器** | 高——真正跨实现 | ✅ 是（需 `implementation_lineage` 佐证） |
| **B. 用 `kit/` 里的复算器跑** | 低——入门自检、工具链可用性 | ❌ 否，只记 CL1 |
| **C. 挑判据的错（D-SPEC/D-TAMPER）** | **最高**——判据可挑战 | ✅ 是（且优先于 A） |

**A 和 C 才是大门。B 只是门槛。**

---

## 你需要的全部材料 / Everything you need

| 材料 | 位置 | 用途 |
|---|---|---|
| 规范正文（13 节 + 4 附录） | `kit/DVEF-001_v0.3_判定依据格式.md` | **唯一权威**。§4 数据模型、§5 规范化、§6 摘要、§7 判定语义、§8 签名、§9 一致性等级、§10 样本库、§11 复算流程 |
| 样本库 v0.2（100 条） | `kit/vectors_v0.2.json` | 输入 + 期望值。**仅 canonical 31 条可从规范独立推导；其余 69 条是历史值，见 [已知缺陷](challenges/KNOWN_DEFECT_expected_provenance.md)** |
| 历史版本 v0.1（59 条） | `kit/vectors_v0.1.json` | 验证版本协商与向后兼容 |
| 附录 B 完整判定单元 | 规范内 §附录 B | 签名与摘要的真值样例 |
| 数值边界表 | 规范 §附录 A | CL0 判据边界 |

**这些之外你不需要任何东西。** 不需要我们的库、不需要申请-key、不需要联系我们。

**Do not read `kit/verify_stdlib.py` or `kit/verify_vectors_node.mjs` before writing your own.**
先看它们会让你的实现不自觉地同构——那正是 G6 要防的污染。写完之后可以对照差异，但**先写、后看**。

---

## 最小复算流程（规范 §11.1 的五步）

1. **规范化** —— 按 §5 的 RFC 8785 风格规则序列化 `input` / `params` / `output`；
   注意：字符串转义、键序、数值表示都要按规范，不按你语言的默认。
2. **摘要** —— 按 §6 算输入/参数/输出摘要，注意带不带前缀的层级
   （样本库 `expected.*` 是**裸 64 位 hex**，组装判定单元时才加前缀——v0.1 曾在此处出过 D-SPEC-3）。
3. **判定语义** —— 按 §7 比 `verdict` / `score` / `reason_code`；
   `reason_code` 四值封闭：`IN-DATA-MISSING` / `IN-PARAM-AMBIGUOUS` / `IN-RULE-NA` / `IN-SOURCE-CONFLICT`。
4. **签名验签** —— 按 §8，域分隔与 `message_sha256`（§8.1）。
5. **差异分类** —— 按 §11.2 五值择一：`D-NONE` / `D-ENV` / `D-SPEC` / `D-IMPL` / `D-TAMPER`。

**反向测试（§10.1）是硬要求**：把 `expected` 改坏，你的复算器**必须失败**。
只报告"全部通过"而不做反向测试的回执，按 CL1 以下记录。

---

## 浮点：最容易踩的坑

规范 §5 禁浮点进入规范化摘要（ECMAScript 序列化跨实现会分歧）。
若你的语言有浮点字段，只放进 `output.diagnostics`，且**字符串化**后再签名。

这一条我们四个适配器全踩过（Argus `risk_score`、MemGuard `timestamp`、NTTP 五维、Polaris `deviation_score`）。
**如果你发现规范在这点上有歧义 → 那是 `D-SPEC`，公开报，别私下改。**

---

## 声明你写了独立实现

回执模板里 `implementation_lineage` 那一段必须填：

- 是否 import / require / 复制了 `kit/` 中任何代码 → **必须答"否"**；
- 你的实现语言（与我们 Python/Node 不同族更佳）；
- 代码公开 URL（Gist 即可），供 diff 体积核算；
- 或一句"从零独立编写"声明 + 你愿意承担的公开署名成本。

我们不核验真伪——**和你填 COI 一样，可信度来自公开署名承担的社会成本**。
但我们保留抽查 diff 的权利，若发现同构却标独立，会在 Issue 里公开指出。

---

## 诚实边界

- 你自己写复算器 ≠ 你判据挑战成功。A 和 C 是两件事，**C 更值钱**。
- 跨实现通过只证明"格式硬"，不证明"判定对真实行为有效"。
- 我们不主张管控权或身份发行权；这只是一份可被独立复算的格式。
- 即使你写出完美复算器，单份回执也不构成"外部有效性"证据——G7 门槛见 README。

---

**先写，后看。写完来挑错。**
**Write first, look later. Then come find the flaw.**
