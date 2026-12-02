# Recompute Receipt Template

> Fill this in honestly, in your own words. **Any blank field caps this receipt at CL1.**

> **Ownership**: `recomputed_by` is filled in by the recomputing party. Maintainers commit to **never editing this field afterward**.

---

## Basic information

| Field | Your entry |
|---|---|
| `spec_version` (spec being recomputed) | |
| `rule_id` + `rule_version` (rules covered; multiple lines OK) | |
| Vector set version + file SHA-256 | |
| **`recomputed_by`** (person/org + implementation name and version) | |
| `recomputed_at` (UTC, ISO-8601) | |
| `environment` (language, runtime, OS, float declaration) | |
| Did you use the bundled verifier? | yes / no (if no, describe your implementation) |

### ⚠️ `implementation_lineage` (**decides whether this receipt counts toward H1**)

> **Running our verifier against our vectors is like letting the athlete be judged by rules the coach wrote.**
> Protocol G6 states: an external node running the implementer's code = independent actor + **homomorphic implementation** — H1 is nominally testable but practically contaminated.
> **Only cross-implementation (non-homomorphic) recomputation counts toward H1 and the zero-break.**

| Field | Your entry |
|---|---|
| Is your implementation written from scratch? | yes / no |
| Did you import / require / copy any verifier or `ed25519_pure.py` from `kit/`? | yes / no (if yes → homomorphic, **not counted in H1**) |
| Implementation language + version (must differ from our Python/Node family to count as cross-language) | |
| Where is your verifier code (public URL / Gist, for diff-size accounting)? | |
| Diff size vs `kit/verify_stdlib.py`, or a from-scratch declaration | |

**Counting rule**: any "used our code" answer → `implementation_lineage = homomorphic`,
recorded as CL1 only, **excluded from H1, not counted as zero-break**. This is protocol G6, not our discretion.

## Relationship disclosure (COI)

> This determines the evidentiary strength. **Blank = recorded as internal.**

| Option | Meaning |
|---|---|
| `independent` | No affiliation, no commission, no stake; not involved in drafting |
| `owner-endorsed` | Commissioned/endorsed by Lingyuan but not internal |
| `internal` | Inside Lingyuan |
| `undisclosed` | Prefer not to say — treated as internal |

**Your choice**: ______

> We do not independently verify identity claims. Credibility comes from the social cost of your public signature, not from our review.

## Recompute result

| Field | Your entry |
|---|---|
| Do all `verdict` + `score` match claimed values? | yes / no (attach details) |
| `diff_class` | `D-NONE` / `D-ENV` / `D-SPEC` / `D-IMPL` / `D-TAMPER` |
| Matching / total | ___ / ___ |

### Actual output

```
(Paste full output, not just a conclusion.)
```

### Reverse (discrimination) test

```
(Paste the reverse line, e.g. "reverse N/N detected")
```

## If inconsistent: minimal repro

```
(input, expected, actual, your diagnosis)
```

## Optional: public signature

```
(GPG fingerprint / any publicly verifiable identity)
```

---

## What happens after submission

1. We file it verbatim in `receipts/` — **including FAIL and discrepancy reports**.
2. We do not edit your `recomputed_by`, COI choice, or raw output.
3. If you find `D-SPEC` or `D-TAMPER`, we open a public Issue — no private absorption.
4. This receipt alone will **not** be used to claim external validity. See the README's honest boundaries.

---

**Thank you for running it. Even a FAIL is worth more than silence.**
