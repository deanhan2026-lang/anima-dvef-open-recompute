# Blind round 0.2.0 — Phase A (inputs only)

This is a **blind** cross-implementation recompute round under `BLIND_RECOMPUTE_PROTOCOL_0.2.0.md`.

- Rule text: `../RULE_R-BLACKBOX-RECONCILE_v0.2.0.md` (self-contained; write your reader from this text alone)
- Inputs: `cases.json` — 22 cases, **inputs only** (`name`, `claims`, `executions`, `registry`)
- Anti-swap commitments: `ANSWERS_SHA256.txt` — sha256 of the rule text, of `cases.json`, and of the sealed `answers.json`
- `answers.json` is **not published in Phase A**. It will be revealed in Phase C after an external submission (or after the observation window), and its sha256 must match `ANSWERS_SHA256.txt`.

## How to submit (Phase B)

1. Implement the rule from `../RULE_R-BLACKBOX-RECONCILE_v0.2.0.md` alone. Do not read our judge sources (`reconciler.py`, `chain.py`, etc.) and do not look for the sealed answers.
2. Run your reader on `cases.json` and produce one record per case: `name`, `verdict`, `score`, `reason_code`, `output_digest` (canonical JSON per §2 of the rule text).
3. Post the full output, your code location, and the following self-declared fields in [issue #1](https://github.com/deanhan2026-lang/anima-dvef-open-recompute/issues/1) **before** Phase C:
   - `recomputed_by` (self-declared; never filled in by the producer)
   - `coi` (`independent` / `owner-endorsed` / `internal` / `undisclosed`)
   - `relationship_disclosure`
   - `implementation_lineage` (e.g. `from scratch, written from the text`)
   - `recomputed_at`, language/runtime, commit or gist URL
4. Disagreements are **more valuable than clean agreement**. Both matches and disagreements will be published side by side, unaltered, attributed to `recomputed_by`. A disagreement is treated as a finding about the rule text (`D-SPEC`), never as a defect in your reader.

## Scope note

These 22 cases are new and do not reuse the three published real-event units or the 16 public 0.1 regression cases in `../regression/judge_cases_0.1.json`. The 0.1 regression corpus is kept separate with attribution because its answers are already public and therefore cannot be blind.

Ten of the 22 cases exercise the five errata closed by 0.2.0 (post-filter empty-ledger gate, unknown authority level fail-closed, unresolved link keys, duplicate keys, top-level-only `action_key`). Gate order and canonical-digest edge cases are also covered.
