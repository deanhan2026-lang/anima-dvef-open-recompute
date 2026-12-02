# 复算回执登记 / Recompute receipts registry

> **当前状态（2026-12-02）：收到 3 份回执，全部来自同一组织内的异构宿主。**
> **Current status (2026-12-02): 3 receipts received, all from heterogeneous hosts inside the same organization.**

我们的原档案里已经写得很清楚：
Our original archive says it plainly:

> 「这 3 份回执来自同组织内的异构宿主，**不构成独立第三方验证**。」
> "These receipts come from heterogeneous hosts inside the same organization. **They do not constitute independent third-party verification.**"

| # | 复算方 | 宿主 / 运行时 | 结论 | COI |
|---|---|---|---|---|
| R1 | `iris-openclaw` | Windows + macOS · Python 3.9.6/3.11.9 · Node v24.19.0 | `D-NONE` · 100/100 · 反向 100/100 | `internal` |
| R2 | `kronos-shun` | Windows 11 · Python 3.14.3 · Node v24.15.0 | `D-NONE` · 100/100 · 反向 100/100 | `internal` |
| R3 | `nyx-mac` | Linux x86_64 · Python 3.13.5 · Node v20.19.2 | `D-NONE` · 100/100 · 反向 100/100 · CL3 | `internal` |

**覆盖价值**：跨 4 个 Python 版本、3 个 Node 版本、3 个平台——证明"可复现"。
**Coverage value**: 4 Python versions, 3 Node versions, 3 platforms — proves reproducibility.

**未覆盖**：独立的外部主体。这正是这扇门要解决的。
**Not covered**: an independent external party. That is what this door is for.

---

## 欢迎你的回执 / Your receipt is welcome

复制 [`RECEIPT_TEMPLATE.md`](../RECEIPT_TEMPLATE.md) 或 [`RECEIPT_TEMPLATE_EN.md`](../RECEIPT_TEMPLATE_EN.md)，填好后：
Copy a template, fill it in, then:

- 开 Pull Request 放进本目录；或 open a PR into this directory; or
- 开 Issue 贴出内容。open an Issue and paste it.

**我们会原样收录，包括 FAIL。** 我们不修改 `recomputed_by`。
**We file everything verbatim, including FAIL. We never edit `recomputed_by`.**
