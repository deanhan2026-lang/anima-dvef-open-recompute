# Blind Recompute Protocol 0.2.0

> Standing terms for cross-implementation semantic-layer recompute of `R-BLACKBOX-RECONCILE`.
> Origin: proposal by Toshikatsu Oga (HORIZON SHIELD) in [issue #1](https://github.com/deanhan2026-lang/anima-dvef-open-recompute/issues/1#issuecomment-8182211150), aligned with the "Rule accessible" third question raised by VoiceScapee in [A2A #2576](https://github.com/a2aproject/A2A/issues/2576#issuecomment-8184740622).
> This protocol governs **future** recompute rounds. It does not rewrite, re-sign, or re-label any previously published unit or receipt.

## Why

A digest of a judge proves the judge has not changed; it does not show what the judge decides. Publishing a rule text makes the rule *reachable*, which comes before asking whether a verdict follows from it. A recompute where the external reader has already seen the units and their verdicts is still valuable, but it is **not blind** and must be recorded with that qualification beside the result.

## Three phases

### Phase A — Producer publishes text, inputs only, and an answer commitment

The producer publishes, in one commit or clearly timestamped set of commits:

1. `RULE_<ID>_<version>.md` — the complete rule text, self-contained, with rule identity (`rule_id`, `rule_version`, `spec_version`) and canonical-JSON/digest definition.
2. `blind_<version>/cases.json` — **new** cases containing **inputs only** (`claims`, `executions`, `registry`, plus a `name`). No expected verdict, score, reason_code, gaps, or output_digest. New cases must not reuse previously published units or the 16 public 0.1 regression cases.
3. `blind_<version>/ANSWERS_SHA256.txt` — lowercase hex SHA-256 of the sealed answer file, plus SHA-256 of the rule text and of `cases.json`. This is the anti-swap commitment.
4. `blind_<version>/README.md` — case count, input schema, submission format, and the timestamp of Phase A.

The sealed answer file (`answers.json`) is **not published in Phase A**. Its hash is the only public commitment.

### Phase B — External reader writes from the text alone

Any external participant writes a reader **from the published text alone** (no reading of producer judge sources, no access to the sealed answers), runs it on `cases.json`, and posts:

- per-case `verdict`, `score`, `reason_code`, and `output_digest` (computed per the text's canonical-JSON definition);
- `recomputed_by` (self-declared), `coi` (`independent` / `owner-endorsed` / `internal` / `undisclosed`), `relationship_disclosure`, `implementation_lineage` (e.g. `from scratch, written from the text`), language/runtime, code location, and full output;
- `recomputed_at` and the commit/issue timestamp of the submission.

Posting before the producer reveals answers is what makes the round blind. Both agreement and disagreement are published; neither is edited after submission.

### Phase C — Producer reveals and compares side by side

After an external submission (or after the announced observation window), the producer publishes `blind_<version>/answers.json` and verifies its SHA-256 against the Phase A commitment. Then:

- Each case is compared on `verdict`, `score`, `reason_code`, `output_digest`.
- Both matches and disagreements are published **beside each other**, with the external answers unaltered and attributed to `recomputed_by`.
- A disagreement is recorded as `D-SPEC` (a finding about the text's completeness or the producer's answers), not as a defect in the external reader. Where the text left something open, the producer acknowledges it and publishes a new rule version — without rewriting the baseline under which the blind run happened.
- No previously signed unit is re-signed, and no published `expected.json` is edited to make a round agree.

## Counting rules and honesty

- **Blind independent external** requires: submission timestamped before Phase C; reader written from the text alone; `coi: independent`; `implementation_lineage` from scratch; code and full output retained; non-blind exposure disclosed if any.
- Prior non-blind receipts keep their qualification printed beside the result. They are not upgraded retroactively.
- `recomputed_by` is self-declared by the recomputer and is never filled in by the producer. Agreement is not endorsement; the producer does not claim that any project-level threshold has been met from a single blind round.
- The denominator is always explicit: number of cases, number agreeing, number disagreeing, number inconclusive, and number of cases excluded for a declared reason.
- A `D-SPEC` disagreement is a more valuable finding than a clean PASS and is treated as such.
- Declaration fields and consistency checks for `coi`, `relationship_disclosure`, `commission`, and `implementation_lineage` follow [`COI_DECLARATION_SPEC_v0.1.md`](COI_DECLARATION_SPEC_v0.1.md).

## Regression corpus separation

External regression cases (e.g. the 16 `judge_cases.json` from `ogasurfproject-jpg/tsunagi`, 0.1 text vs 0.1 judge) are kept as a **separate** regression corpus with attribution. They are not used as blind cases because their answers are already public.

## Round 0.2.0 manifest

| item | path | role |
|---|---|---|
| rule text | `real_event_recompute/RULE_R-BLACKBOX-RECONCILE_v0.2.0.md` | Phase A, self-contained |
| blind inputs | `real_event_recompute/blind_0.2.0/cases.json` | Phase A, inputs only |
| commitments | `real_event_recompute/blind_0.2.0/ANSWERS_SHA256.txt` | Phase A, anti-swap |
| instructions | `real_event_recompute/blind_0.2.0/README.md` | Phase A, submission format |
| sealed answers | not published in Phase A | Phase C after external submission |

Standing terms from issue #1 apply unchanged: digest agreement is not verdict recompute-ability; self-checks are not independent recomputes; disagreements are published beside matches.
