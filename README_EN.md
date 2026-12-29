# Open Invitation to Independent Recomputation

> **We do not ask you to believe our conclusions. We ask you to run it once and tell us where it differs.**

---

## Why this door exists

DVEF-001 is a format for how an agent's verdict **can be independently recomputed**. Over the past year, we — and heterogeneous hosts inside our own organization — have run the sample sets many times. The same result reproduces. **That proves reproducibility, not credibility.**

Every one of our three existing receipts came from a different machine and language *inside the same organization*. Our own archive says so plainly:

> "These receipts come from heterogeneous hosts inside the same organization. **They do not constitute independent third-party verification.**"

So we are opening the door: **not asking you to measure our cloth with our ruler — but to build your own ruler from the spec, or better, point out where the markings are wrong.**

> **Receipts produced with our bundled verifier do not count toward the zero-break.** See the three paths below.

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

## Three paths — read this first

> **Running our verifier against our vectors is like letting the athlete be judged by rules the coach wrote.**
> Protocol G6 (a consensus finding from external review) states: an external node running the implementer's code = independent actor + **homomorphic implementation** — H1 is nominally testable but practically contaminated. **Only cross-implementation recomputation counts toward H1 and the zero-break.**

| Path | What you do | Counts toward H1 / zero-break |
|---|---|---|
| **A (main door)** | **Write your own verifier from the spec** — [guide](INDEPENDENT_IMPLEMENTATION_EN.md) / [中文](INDEPENDENT_IMPLEMENTATION.md) | ✅ yes |
| **B (threshold)** | Run the bundled `kit/` verifier as a sanity check | ❌ no, CL1 only |
| **C (highest value)** | **Challenge the criteria**: `D-SPEC` / `D-TAMPER` | ✅ yes, prioritized |

**Write first, look later**: do not read `kit/verify_stdlib.py` before writing your own — reading it makes your implementation converge toward ours, exactly what G6 guards against.

### Path A: write your own

```bash
git clone https://github.com/deanhan2026-lang/anima-dvef-open-recompute.git
# read only these: spec + vectors + historical vectors
cat dvef-open-recompute/kit/DVEF-001_v0.3_判定依据格式.md
cat dvef-open-recompute/kit/vectors_v0.2.json
cat dvef-open-recompute/kit/vectors_v0.1.json
# then write your own verifier in any language — do NOT import anything from kit/
```

### Path B: onboarding (does NOT count) / 入门自检

```bash
cd anima-dvef-open-recompute/kit
sha256sum -c MANIFEST.sha256        # verify what you received
python3 verify_stdlib.py --vectors vectors_v0.2.json
python3 verify_stdlib.py --vectors vectors_v0.2.json --reverse    # tampered expected values MUST fail
node verify_vectors_node.mjs --vectors vectors_v0.2.json
```

Windows users: run `run_kit.cmd`.

**Verify the manifest first.** Any FAILED → **stop** and tell us; that is already a valuable finding.

### Real-event bundle (added 2026-12-25, does NOT count toward the zero-break) / 真实事件工作包

`real_event_recompute/` = three formal DVEF-001 CL2 verdict units from **real production incidents**, plus a single-file zero-dependency offline self-checker. ~30 minutes, fully offline, standard library only:

```bash
git clone https://github.com/deanhan2026-lang/anima-dvef-open-recompute.git
cd anima-dvef-open-recompute/real_event_recompute
python3 verify_bundle_stdlib.py               # recompute all three units against expected.json
python3 verify_bundle_stdlib.py --reverse     # discriminating-power self-test: 8/8 seeded corruptions must be detected
```

Honest scoping: this self-checker is our implementation (homomorphic / internal, `counts_for_h1=false`) — **running it does NOT count as an independent recompute**. What it gives you:
① a fast, tangible verification that the bundle is self-consistent and has discriminating power; ② real verdict units, `content_digest`, `judge_manifest`, and chain hashes to study. When you go through Path A and write your own implementation, this is the **real data** you would independently recompute (three incidents: 1 INCONCLUSIVE / 2 FAIL — a differing verdict on these is exactly the D-SPEC / D-IMPL / D-TAMPER finding we prioritize most).

---

## How to give feedback

Three submission channels, pick any — none requires asking us first (these are submission channels, distinct from the three participation paths above):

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

## Known defect (found by us, not by an external party)

**Only 31/100 expected values have independently derivable provenance.** Vector B01's own description says its expected "must match the existing implementation" — i.e. it was generated from the implementation. For the digest/verdict/signature/negative classes, a recompute mismatch therefore **does not constitute a valid challenge** (the baseline's provenance is unclear).

We did not silently fix it (spec §10 forbids editing published expected values). We published it as the first challenge target: [`challenges/KNOWN_DEFECT_expected_provenance.md`](challenges/KNOWN_DEFECT_expected_provenance.md).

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
| Bundled-verifier receipts | **not counted** (G6 homomorphic) |

**That zero is what you can break.**

---

MIT License · No attribution required, but please fill in `recomputed_by` honestly.
