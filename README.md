# 公开复算邀请 · Open Invitation to Independent Recomputation

> **我们不需要你相信我们的结论。我们只请你跑一遍，然后告诉我们差异在哪。**
> **We do not ask you to believe our conclusions. We ask you to run it once and tell us where it differs.**

---

**能力图谱**：[anima-blackbox · 判定单元生产者](https://github.com/deanhan2026-lang/anima-blackbox) · [DVEF-001 规范](https://github.com/deanhan2026-lang/dvef-001) · [ASG-RS 参考实现](https://github.com/deanhan2026-lang/asg-rs-refimpl) · [完整索引](https://github.com/deanhan2026-lang/anima-agent)

> 机器可读的能力声明见 [`capabilities.json`](capabilities.json)。


## 为什么要开这扇门 / Why this door exists

DVEF-001 是一套「判定行为如何被独立复算」的格式。过去一年，我们自己、以及同组织的异构宿主，已经把样本库跑了很多遍——**同一份结果被复现了，但这只证明可复现，不证明可信**。

We built DVEF-001 as a format for independently recomputing agent verdicts. For the past year we — and heterogeneous hosts inside our own organization — have run the sample sets many times. **The same result reproduces. That proves reproducibility, not credibility.**

现有回执里，3 份全部来自同一组织内的不同机器与语言。我们在自己的档案里如实写着：

> 「这 3 份回执来自同组织内的异构宿主，**不构成独立第三方验证**。」
> "These receipts come from heterogeneous hosts inside the same organization. **They do not constitute independent third-party verification.**"

所以我们把门打开：**不是请你用我们的尺子量我们的布，而是请你按规范自己造一把尺子，或者干脆指出这把尺子的刻度有问题。**

> **用我们的复算器跑我们的样本，不计入破零。** 见下方三条路径。

So we are opening the door: **anyone who spends ten minutes running this once can become the first genuinely external receipt.**

---

## 你不需要什么 / What you do NOT need

| 不需要 / You do NOT need | 说明 / Why |
|---|---|
| 我们的许可 / Our permission | 无需申请、无需登记、无需联系我们先获得批准。No application, no registration, no prior approval. |
| 我们背书 / Our endorsement | **恰恰相反**：我们要的是不靠我们背书的回执。In fact, we want receipts that do NOT rely on our endorsement. |
| 相信我们的声明 / Trust in our claims | **别信**。尤其别信「期望值取自规范」——这句话只有 31/100 成立，[缺陷已公开](challenges/KNOWN_DEFECT_expected_provenance.md)。自己算、自己判。Do not trust our claims — including that one. Verify yourself. |
| 安装依赖 / Installing dependencies | Python ≥3.8 或 Node ≥18，纯标准库，零 pip / 零 npm。**可完全离线。** Standard library only. Fully offline. |
| 使用我们的代码 / Using our code | `verify_stdlib.py` 与 `verify_vectors_node.mjs` 是**从零独立实现**，不调用被测实现。Written from scratch, not calling the implementation under test. |

---

## 三条参与路径 / Three paths — read this first

> **用我们的复算器跑我们的样本，等于按我们写的规则裁判我们自己的运动员。**
> 协议 G6（外部审阅共识项）明确规定：外部节点跑实现方代码 = 独立主体 + **同构实现**，H1 名义可检验、实际被污染。**只有跨实现复算才计入 H1 与破零。**

| 路径 | 做什么 | 计入 H1 / 破零 |
|---|---|---|
| **A（主门）** | **按规范自己写复算器** —— [独立实现指引](INDEPENDENT_IMPLEMENTATION.md) / [EN](INDEPENDENT_IMPLEMENTATION_EN.md) | ✅ 是 |
| **B（门槛）** | 用 `kit/` 里的复算器自检，确认工具链可用 | ❌ 否，只记 CL1 |
| **C（最高价值）** | **挑判据的错**：`D-SPEC` / `D-TAMPER` | ✅ 是，且优先 |

**先写，后看**：写你自己的实现之前，不要读 `kit/verify_stdlib.py` —— 读了会不自觉同构，那正是 G6 要防的。写完再对照差异。

### 路径 A：自己写 / Write your own

```bash
git clone https://github.com/deanhan2026-lang/anima-dvef-open-recompute.git
# 只读这三样：规范 + 样本 + 历史样本
cat dvef-open-recompute/kit/DVEF-001_v0.3_判定依据格式.md
cat dvef-open-recompute/kit/vectors_v0.2.json
cat dvef-open-recompute/kit/vectors_v0.1.json
# 然后按规范写你自己的复算器（任何语言），不要 import kit/ 里的代码
```

### 路径 B：入门自检（**不计入破零**）/ Onboarding only

```bash
cd anima-dvef-open-recompute/kit
sha256sum -c MANIFEST.sha256        # 先验你拿到的是原件
python3 verify_stdlib.py --vectors vectors_v0.2.json
python3 verify_stdlib.py --vectors vectors_v0.2.json --reverse    # 反向测试
node verify_vectors_node.mjs --vectors vectors_v0.2.json
```

Windows 用户：`run_kit.cmd`。

**先校验清单。** 任何一行 FAILED → **停止**并告诉我们，那本身就是有价值的发现。
**Verify the manifest first.** Any FAILED → **stop** and tell us; that is already a valuable finding.

### 真实事件工作包（12-25 新增，**不计入破零**）/ Real-event bundle (added 2026-12-25)

`real_event_recompute/` = **三起真实生产事故**的正式 DVEF-001 CL2 判定单元 + 单文件零依赖离线自检器。约 30 分钟，完全离线，纯标准库：

```bash
git clone https://github.com/deanhan2026-lang/anima-dvef-open-recompute.git
cd anima-dvef-open-recompute/real_event_recompute
python3 verify_bundle_stdlib.py               # 三起单元逐一复算，对照 expected.json
python3 verify_bundle_stdlib.py --reverse     # 判别力自测：8 处种子篡改应全部被检出
```

诚实口径：这个自检器由我们实现（同构 / 内部，`counts_for_h1=false`）——**跑它不计入破零**。它给你的是：
① 对包自洽性与判别力的快速实物验证；② 真实判定单元、`content_digest`、`judge_manifest`、链哈希的实物样本。走路径 A 自写实现时，这就是你要独立复算的**真实数据**（三起事故：1 起 INCONCLUSIVE / 2 起 FAIL——复算出不同 verdict，正是我们最优先要的 D-SPEC / D-IMPL / D-TAMPER 发现）。

---

### 只读逐字段核验器（2027-01-02 新增，**不计入破零**）/ Read-only field-by-field verifier

已有两份答案需要逐字段对照时，用 [`real_event_recompute/verify/`](real_event_recompute/verify/)：

```bash
python3 real_event_recompute/verify/compare_answers.py --self-test
python3 real_event_recompute/verify/compare_answers.py --a answers.json --b other_answers.json --json
```

也提供可直接打开的[公开网页版](https://deanhan2026-lang.github.io/anima-dvef-open-recompute/real_event_recompute/verify/)（`verify/index.html`，零网络请求、文件不上传）与按需 GitHub Action（`.github/workflows/verify-answers.yml`）。
核心字段与 gap 七成员的统一规范化口径见 [`verify/README.md`](real_event_recompute/verify/README.md)（含交付前三问与诚实边界）。

**边界**：它只比对已有答案，不重跑判定单元、不验证规则实现、不签发回执，**不计入 H1 或破零**。要主张独立复算，仍须按规则文本自写 reader（路径 A）。

---

## 怎么给反馈 / How to give feedback

三个提交通道，任选其一，都不需要向我们申请（与上面的三条参与路径是两回事）：

Three paths, pick any. None requires asking us first:

1. **GitHub Issue**（推荐）— 用下方模板开一个 Issue，贴上你的实际输出。
   Open an Issue with the template below and paste your actual output.
2. **Pull Request** — 把你的回执放进 `receipts/`，附你的签名或可核验标识。
   Put your receipt in `receipts/`, with your signature or verifiable identity.
3. **任何其它方式** — 邮件、信箱、当面转达都行。我们只关心证据，不关心通道。
   Email, message, or hand it to us. We care about the evidence, not the channel.

**回执模板**：[中文](RECEIPT_TEMPLATE.md) · [English](RECEIPT_TEMPLATE_EN.md)

关键字段只有两个真正重要：
Only two fields really matter:

- `recomputed_by` — 你是谁、用的什么实现（**由你填，不由我们认定**）
- `diff_class` — `D-NONE` / `D-ENV` / `D-SPEC` / `D-IMPL` / `D-TAMPER`

---

## 我们特别想知道什么 / What we especially want to know

我们不怕 **FAIL**。一个能失败、能分类差异的复算器，比一个永远 PASS 的有价值得多。
**We are not afraid of FAIL.** A verifier that can fail and classify the difference is worth more than one that always passes.

| 差异类别 / Class | 含义 / Meaning | 对我们的价值 / Why it matters |
|---|---|---|
| `D-NONE` | 完全一致 Identical | 确认可复现 Confirms reproducibility |
| `D-ENV` | 环境差异（浮点/OS/运行时）Environment | 帮我们收紧规范 Help tighten the spec |
| `D-SPEC` | 规范有歧义 Spec ambiguity | **最有价值** —— 说明格式还不够硬 Most valuable: the format isn't hard enough |
| `D-IMPL` | 我们实现有 bug Bug in our implementation | 直接报，我们改 Direct fix |
| `D-TAMPER` | 文件被改动 Tampering | 立刻停止，公开说明 Stop and disclose |

如果你判出 `D-SPEC` 或 `D-TAMPER`，请**不要先联系我们确认**——直接公开记录，再讨论。这才是外部性的意义。
If you find `D-SPEC` or `D-TAMPER`, **do not check with us first** — record it publicly, then discuss. That is what externality means.

---

## 判据也能挑战 / The criteria are challengeable too

除了复算样本，我们还把两个**待外部复认的 L3 候选事件**放进 [`challenges/`](challenges/) 。它们不是"请同意我们"，而是"请挑错"：

Besides recomputing vectors, we also publish two **L3 candidate events pending external re-advocacy** in [`challenges/`](challenges/). They are not "please agree with us" — they are "please find the flaw":

- **CH-001** — 第一名外部审阅的问题处置
- **CH-002** — 第二名独立审阅的问题处置

两人互不知情地审同一份 v1.0，共识 10 项为高置信。**但这两份目前标的是 `external-owner-endorsed`（委托方担保），不是 independent。** 我们自己不假装它们已经独立。

They reviewed the same v1.0 blind to each other; 10 consensus findings are high-confidence. **But both are currently labeled `external-owner-endorsed`, not independent.** We do not pretend otherwise.

**如果你愿意复认或推翻它们，那比复算样本更有价值。**

---

## 已知缺陷（我们自己找到的）/ Known defect (found by us)

**样本期望值的出处只对 31/100 条有独立依据。** `B01` 的描述原文写着「须与既有实现一致」——即那份 expected 是照着实现生成的。这意味着 digest/verdict/signature/negative 四类的"复算不一致"**不构成有效挑战**（基准出处不清）。

我们没有修改已发布样本（规范 §10 禁止），而是**公开这个缺陷并把它作为第一号挑战靶子**：见 [`challenges/KNOWN_DEFECT_expected_provenance.md`](challenges/KNOWN_DEFECT_expected_provenance.md)。

**Known defect (found by us, not by an external party)**: only 31/100 expected values have independently derivable provenance. Vector B01's own description says its expected "must match the existing implementation". We did not quietly fix it — published it as the first challenge target.

## 诚实边界 / Honest boundaries

请在参与前读清楚 / Please read before participating:

1. **这份回执不会自动变成"外部有效性证据"**。它证明的是判定可复算，不证明判定结论对真实行为有效。
   A receipt does not automatically become "external validity evidence". It proves recomputability, not that the verdict is correct about real behavior.
2. **我们不主张管控权，也不主张身份发行权**。多个平台可以各自发行智能体身份；我们只提供"判定行为如何被独立复算"的格式。
   We claim no control authority and no identity-issuance authority. We only provide a format for independent recomputation.
3. **这是参考实现，不是生产级系统**。未接真实执行链路，不含系统账号隔离。
   This is a reference implementation, not a production system. No real execution pipeline, no OS-level account isolation.
4. **仓库由灵元发起，但这不构成回执的归属**。回执的 `recomputed_by` 由你填写——**我们不能在事后替你改**。
   This repository is initiated by Lingyuan, but that does not determine receipt ownership. You fill in `recomputed_by` — **we cannot change it afterward**.
5. **我们不会用你的回执去声称"群体进步"或"外部有效性"**，除非协议门槛（≥2 个外部节点、伦理审查通过、G7 验证）真的达成。
   We will not use your receipt to claim "population-level progress" or "external validity" unless the protocol gates are genuinely met.

---

## 现在状态 / Current status（诚实快照 2026-12-02）

| 指标 / Metric | 值 / Value |
|---|---|
| 已有复算回执 / Recompute receipts | 3 份（**全部同组织内** / all intra-organization） |
| 外部无归属节点 / External unaffiliated nodes | **0** |
| 待外部复认的 L3 候选 / L3 candidates pending external | 2（owner-endorsed） |
| 外部归因事件 / External attribution events | **0** |
| 用我方复算器跑出的回执 / Bundled-verifier receipts | **不计入破零 / not counted** (G6 同构) |

**这个 0 就是你有机会打破的东西。**
**That zero is what you can break.**

---

MIT License · 不索求署名，但请如实填写 `recomputed_by`。
MIT License · No attribution required, but please fill in `recomputed_by` honestly.
