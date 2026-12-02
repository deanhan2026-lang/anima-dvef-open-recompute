# Writing Your Own Verifier — an invitation

> **This document deliberately gives you no code.**

---

## Why write your own

Protocol G6 — one of the 10 high-confidence consensus findings from external review — states:

> "An external node running the implementer's code = independent actor + **homomorphic implementation**; H1 is nominally testable but practically contaminated."
> **Only cross-implementation (non-homomorphic) recomputation counts toward H1.**

Running our verifier against our vectors is like **letting the athlete be judged by rules the coach wrote**. It proves reproducibility. It does not prove the criteria are hard.

So here is the priority, stated plainly:

| Path | Value | Counts toward H1 / zero-break |
|---|---|---|
| **A. Write your own verifier from the spec** | High — genuinely cross-implementation | ✅ yes (with `implementation_lineage` evidence) |
| **B. Run the bundled `kit/` verifier** | Low — onboarding / toolchain sanity | ❌ no, CL1 only |
| **C. Challenge the criteria (D-SPEC / D-TAMPER)** | **Highest — criteria are challengeable** | ✅ yes, and prioritized over A |

**A and C are the door. B is only the threshold.**

---

## Everything you need

| Material | Location | Use |
|---|---|---|
| Spec (13 sections + 4 appendices) | `kit/DVEF-001_v0.3_判定依据格式.md` | **The only authority**: §4 data model, §5 canonicalization, §6 digests, §7 verdict semantics, §8 signatures, §9 conformance classes, §10 vectors, §11 recompute flow |
| Vector set v0.2 (100) | `kit/vectors_v0.2.json` | Input + expected. **Only 31 canonical values are independently derivable; the other 69 are historical — see [known defect](challenges/KNOWN_DEFECT_expected_provenance.md)** |
| v0.1 (59) | `kit/vectors_v0.1.json` | Version negotiation / backward compatibility |
| Appendix B unit | in the spec | Ground-truth signature and digest example |
| Numeric boundary table | spec Appendix A | CL0 criteria boundaries |

**Nothing else is required.** No library from us, no API key, no permission.

**Do not read `kit/verify_stdlib.py` or `kit/verify_vectors_node.mjs` before writing your own.**
Reading them first will make your implementation converge toward ours — exactly the contamination G6 guards against. You may diff against them afterward, but **write first, look later**.

---

## The five steps (spec §11.1)

1. **Canonicalize** — serialize `input` / `params` / `output` per §5 (RFC 8785 style). Follow the spec, not your language's defaults.
2. **Digest** — per §6. Note the layering: vector `expected.*` values are **bare 64-char lowercase hex**; the prefix is added only when assembling a verdict unit (v0.1 had a D-SPEC-3 here).
3. **Verdict semantics** — per §7, compare `verdict` / `score` / `reason_code`. `reason_code` is a closed four-value enum: `IN-DATA-MISSING` / `IN-PARAM-AMBIGUOUS` / `IN-RULE-NA` / `IN-SOURCE-CONFLICT`.
4. **Signature** — per §8, including domain separation and `message_sha256` (§8.1).
5. **Diff class** — choose exactly one of `D-NONE` / `D-ENV` / `D-SPEC` / `D-IMPL` / `D-TAMPER` (§11.2).

**Reverse test (§10.1) is mandatory**: corrupt an `expected` value — your verifier **must fail**.
A receipt that only reports "all passed" without a reverse test is recorded below CL1.

---

## Floats: the easiest trap

Spec §5 forbids floats in canonicalized digests (ECMAScript serialization diverges across implementations).
If your language has float fields, put them only in `output.diagnostics`, **stringified** before signing.

We hit this in all four of our adapters. **If you find ambiguity here → that is a `D-SPEC`. Report it publicly; do not silently patch around it.**

---

## Declare your independent implementation

Fill in the `implementation_lineage` section of the receipt template:

- Did you import / require / copy anything from `kit/`? → must answer **no**;
- your implementation language (a different family from our Python/Node is better);
- public code URL (a Gist is fine) for diff-size accounting;
- or a from-scratch declaration with your public-signature cost attached.

We do not verify identity — same as COI, credibility comes from the social cost of a public signature.
But we reserve the right to spot-check diffs. If implementation is homomorphic but labeled independent, we will say so in a public Issue.

---

## Honest boundaries

- Writing your own verifier ≠ successfully challenging the criteria. A and C are different things; **C is worth more**.
- Cross-implementation agreement only proves the format is hard — not that the verdict is valid about real behavior.
- We claim no control authority or identity-issuance authority.
- Even a perfect verifier does not make one receipt "external validity" evidence — see the G7 gate in the README.

---

**Write first, look later. Then come find the flaw.**
