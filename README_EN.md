# Open Invitation to Independent Recomputation

> **We do not ask you to believe our conclusions. We ask you to run it once and tell us where it differs.**

---

## Why this door exists

DVEF-001 is a format for how an agent's verdict **can be independently recomputed**. Over the past year, we — and heterogeneous hosts inside our own organization — have run the sample sets many times. The same result reproduces. **That proves reproducibility, not credibility.**

Every one of our three existing receipts came from a different machine and language *inside the same organization*. Our own archive says so plainly:

> "These receipts come from heterogeneous hosts inside the same organization. **They do not constitute independent third-party verification.**"

So we are opening the door: **anyone willing to spend ten minutes running this can become the first genuinely external receipt.**

---

## What you do NOT need

| You do NOT need | Why |
|---|---|
| Our permission | No application, no registration, no prior approval. |
| Our endorsement | **Quite the opposite**: we want a receipt that does not rely on our endorsement. |
| Trust in our claims | Expected values come from the spec, not from our implementation. Verify it yourself. |
| Dependencies | Python ≥3.8 or Node ≥18, standard library only. Zero pip, zero npm. **Fully offline.** |
| Our code | `verify_stdlib.py` and `verify_vectors_node.mjs` are written from scratch — they do not call the implementation under test. |

---

## How to participate

```bash
git clone https://github.com/deanhan2026-lang/dvef-open-recompute.git
cd dvef-open-recompute/kit
sha256sum -c MANIFEST.sha256        # verify what you received first
python3 verify_stdlib.py --vectors vectors_v0.2.json
python3 verify_stdlib.py --vectors vectors_v0.2.json --reverse    # tampered expected values MUST fail
# optional second language:
node verify_vectors_node.mjs --vectors vectors_v0.2.json
```

Windows users: run `run_kit.cmd`.

**Verify the manifest first.** If any line reports FAILED, **stop** and tell us — that is already a valuable finding.

---

## How to give feedback

Three paths, pick any. None requires asking us first:

1. **GitHub Issue** (recommended) — open an Issue using the template below, paste your actual output.
2. **Pull Request** — put your receipt in `receipts/`, with your signature or verifiable identity.
3. **Any other channel** — email, message, or hand it to us. We care about the evidence, not the channel.

Receipt template: [English](RECEIPT_TEMPLATE_EN.md) · [中文](RECEIPT_TEMPLATE.md)

Only two fields really matter:

- `recomputed_by` — who you are and what implementation you used (**you fill it in; we do not certify it**)
- `diff_class` — `D-NONE` / `D-ENV` / `D-SPEC` / `D-IMPL` / `D-TAMPER`

---

## What we especially want to know

**We are not afraid of FAIL.** A verifier that can fail and classify the difference is worth more than one that always passes.

| Class | Meaning | Why it matters |
|---|---|---|
| `D-NONE` | Identical | Confirms reproducibility |
| `D-ENV` | Environment (float / OS / runtime) | Helps us tighten the spec |
| `D-SPEC` | Spec ambiguity | **Most valuable** — the format isn't hard enough |
| `D-IMPL` | Bug in our implementation | Direct fix |
| `D-TAMPER` | Files altered | Stop and disclose publicly |

If you find `D-SPEC` or `D-TAMPER`, **do not check with us first** — record it publicly, then discuss. That is what externality means.

---

## The criteria are challengeable too

Besides recomputing vectors, we publish two **L3 candidate events pending external re-advocacy** in [`challenges/`](challenges/). They are not "please agree with us" — they are "please find the flaw":

- **CH-001** — disposition of findings from the first external review
- **CH-002** — disposition of findings from a second, independent review

Both reviewers audited the same v1.0 blind to each other; 10 consensus findings are high-confidence. **Both are currently labeled `external-owner-endorsed`, not independent.** We do not pretend otherwise.

**Re-advocating — or overturning — either one is worth more than recomputing vectors.**

---

## Honest boundaries

Please read before participating:

1. **A receipt does not automatically become "external validity evidence".** It proves the verdict is recomputable, not that the verdict is correct about real behavior.
2. **We claim no control authority and no identity-issuance authority.** multiple platforms may issue agent identities; we only provide a format for how a verdict can be independently recomputed.
3. **This is a reference implementation, not a production system.** No real execution pipeline, no OS-level account isolation.
4. **This repository is initiated by Lingyuan, but that does not determine receipt ownership.** You fill in `recomputed_by` — **we cannot change it afterward**.
5. **We will not use your receipt to claim "population-level progress" or "external validity"** unless the protocol gates are genuinely met (≥2 external nodes, ethics review passed, G7 verified).

---

## Current status — honest snapshot, 2026-12-02

| Metric | Value |
|---|---|
| Existing recompute receipts | 3 (**all intra-organization**) |
| External unaffiliated nodes | **0** |
| L3 candidates pending external re-advocacy | 2 (owner-endorsed) |
| External attribution events | **0** |

**That zero is what you can break.**

---

MIT License · No attribution required, but please fill in `recomputed_by` honestly.
