# 已知缺陷：样本 expected 的出处 / Known defect: provenance of expected values

> **由我们自己发现并公开，不是外部挑战的结果。**
> Found and disclosed by us — not the result of an external challenge.
> 发现时间 2026-12-02，方法：交付前三问纪律的 Q3（反方攻击）。

---

## 缺陷陈述 / The defect

我们此前在多处声明：

> 「样本期望值取自规范，不取自实现输出。」
> "Expected values are derived from the spec, not from implementation output."

**这句话只对 canonical 类（31 条）有可验证依据。**

我们实查了 `kit/vectors_v0.2.json` 的五类样本：

| 类别 | 条数 | expected 能否从规范 §5 独立推导 |
|---|---|---|
| canonical | 31 | ✅ 可（键序排序、紧凑无空白，input → expected 可手算） |
| digest | 16 | ⚠️ 无独立推导证据 |
| verdict | 21 | ⚠️ 无独立推导证据 |
| signature | 12 | ⚠️ 无独立推导证据 |
| negative | 20 | ⚠️ 无独立推导证据 |

**决定性证据**：`B01` 的 `description` 原文——

> 「证据件 inputs 摘要（历史样本，**须与既有实现一致**）」

这句话自己承认了：**该 expected 是照着既有实现生成的。**

## 后果 / Consequence

外部节点若自己写复算器（G6 要求的跨实现），算出与 B01 不同的 digest：

- 无法判定是实现方错了，还是**这份 expected 本来就抄自己实现**；
- 于是"复算不一致"这件事**不构成对判据的有效挑战**——因为基准的出处不清；
- 这正是「按自己的规则裁判自己的运动员」的更深一层：**连考题答案都是出题人照自己的答卷写的。**

## 我们的处置 / What we do about it

1. **不修改已发布样本的 expected** —— 规范 §10 第 5 条：一经发布不得修改，否则历史结论不可复算。
2. **降级对外口径** —— 从「期望值取自规范」改为：
   > canonical 类可从规范独立推导；其余类别的 expected 是**历史值**。外部独立实现若与之不一致，**按 `D-SPEC` 公开挑战——我们不预设谁对**。
3. **把它作为第一号挑战靶子** —— 如果你能给出从规范 §6/§7/§8 独立推导出 digest/verdict/signature 期望值的方法，或证明某条 expected 确实抄自实现，那是最高价值的 `D-SPEC`。

## 诚实边界 / Honest boundary

- 这不是"我们已经修好的问题"，是**公开的、未修复的已知缺陷**。
- 我们不声称这个缺陷不影响既有回执——**它影响**：既有的 3 份回执都是同组织内、用同一套 expected 跑出来的。
- 公布它的目的不是自贬，是让外部挑战有一个**明确、真实、非表层**的入口。

---

**先自己找到自己的死穴，再请别人来挑。**
**Find our own fatal flaw first, then invite others to find more.**
