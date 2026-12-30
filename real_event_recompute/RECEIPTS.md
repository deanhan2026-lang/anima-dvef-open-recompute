# Public recompute receipts ledger — R-BLACKBOX-RECONCILE

> Maintained by the rule producer as an index of externally produced receipts and the producer's published rulings on text/implementation disagreements. This ledger is **not a certification, not an endorsement, and not a claim that any acceptance threshold has been met**. `recomputed_by` is filled by the recomputer only; the producer does not fill, edit, or re-sign third-party conclusions. Agreements and disagreements are published beside each other.

## Immutable baselines (do not rewrite)

| Artifact | SHA-256 |
|---|---|
| `RULE_R-BLACKBOX-RECONCILE_v0.1.md` | `9f50909f4bd5bc43017b39ea6170a2ee7199ed2c7a0e33f4187787c0007f7064` |
| `RULE_R-BLACKBOX-RECONCILE_v0.2.0.md` | `bec2c5f9273bc934676f4889971f5923c1e1ad6633f1c7a1c86b61bf4304355c` |
| `blind_0.2.0/cases.json` (22 inputs-only) | `bd6689631743894d72e3dad2d0569d53ab9fbcb922f4312b9cae70a57363e8d6` |
| `blind_0.2.0/answers.json` (sealed in Phase A, revealed in Phase C) | `0b01643189890b00f5c35cf6272878d6dd6be38a9a75962559b982a111952013` |

## Indexed interactions

| Date | Recomputer / attribution | Rule / scope | Result | Finding class | Producer response |
|---|---|---|---|---|---|
| 2026-12-29 | Toshikatsu Oga, The HORIZONs Co., Ltd. (HORIZON SHIELD), Japan; `coi: independent`; Go 1.24 from scratch | v0.1 vectors (v0.2 100/100, v0.1 59/59, 341/341 tamper detections) | Vectors PASS; real-unit verdict not recomputable from public text | D-SPEC (5 items) | Published `RULE_R-BLACKBOX-RECONCILE_v0.1.md`; acknowledged missing rule text as producer gap; [issue #1 comment 8173060527](https://github.com/deanhan2026-lang/anima-dvef-open-recompute/issues/1#issuecomment-8173060527) |
| 2026-12-29 | Same recomputer; self-declared `no blind test` | v0.1 rule text applied to three real-event units | verdict / score / output_digest **3/3 agreement** | D-SPEC (2 text inaccuracies in our v0.4 notes) | Corrected v0.4 text (`d99ae2f`), published `ERRATA_R-BLACKBOX-RECONCILE_v0.1.md` with 5 text-vs-implementation divergences; [issue #1 comment 8181818029](https://github.com/deanhan2026-lang/anima-dvef-open-recompute/issues/1#issuecomment-8181818029) |
| 2026-12-29 | Same recomputer | 16 v0.1 regression cases supplied to producer | Producer's published v0.1 `reconciler.py` reproduced recomputer's judge column **16/16** | — | Archived under `regression/judge_cases_0.1.json` with attribution preserved |
| 2026-12-30 | Same recomputer; from scratch Go reader written from v0.2.0 text only, judge files not opened | 22 inputs-only blind cases | **22/22 agreement** on verdict, score, reason_code, output_digest; core gap fields **22/22** after producer fixed its own `scope_ref` bug | D-SPEC (3 items) + producer implementation bug | Phase C unsealed `answers.json`; published `ERRATA_R-BLACKBOX-RECONCILE_v0.2.0.md`, `RULE_R-BLACKBOX-RECONCILE_v0.2.1.md`, and producer's 16 answers; [issue #1 comment 8206752065](https://github.com/deanhan2026-lang/anima-dvef-open-recompute/issues/1#issuecomment-8206752065) |
| 2026-12-30 | Brennan Zambo (`zambodotdev`); `coi: independent`; Python 3 standard library from scratch, from 0.2.0 text + published errata, neither producer nor first reader code opened | 22 blind cases + 16 counter-cases | **22/22** and **16/16** agreement on verdict, score, reason_code, output_digest; core gap fields **22/22** and **16/16** | D-SPEC (2 items) | Published code, 38 answers and two probes at https://gist.github.com/zambodotdev/0095cf68ef89d6cd605942575c59ce0c; producer published `ERRATA_R-BLACKBOX-RECONCILE_v0.2.1.md`; [A2A #2586 comment 8207059248](https://github.com/a2aproject/A2A/issues/2586#issuecomment-8207059248) |
| 2026-12-30 | Toshikatsu Oga, The HORIZONs Co., Ltd. (HORIZON SHIELD), Japan; `coi: independent`; Go from scratch | 16 counter-cases (answer commitment `78585db2...`) | **16/16** agreement on verdict fields and core gap fields; 22/22 verdict fields and 22/22 core gap fields as reported | D-SPEC (uniform gap address rule) | Published `more_answers.json` (sha256 `78585db2904b4b97470292489bd82d124767c664eb881b7b893628a2fc8c714c`), `compare.py`, `wrong.py` (20 wrong readers, 16 pass 22 cases, 0 pass all 38); producer published `RULE_R-BLACKBOX-RECONCILE_v0.2.2.md`; [issue #1 comment 8208833325](https://github.com/deanhan2026-lang/anima-dvef-open-recompute/issues/1#issuecomment-8208833325) |

## Open items

- **Closed**: the 16 counter-case commitment `78585db2...` was fulfilled by the first recomputer's `more_answers.json`; both independent readers compared all 16 field-by-field (**16/16** each on verdict fields and core gap fields).
- **Open**: `RULE_R-BLACKBOX-RECONCILE_v0.2.2` (`ee100bee...`) adds a uniform gap identity and `diagnostics_digest`. Both existing readers participated in the drafting discussion, so any recompute by them of v0.2.2 is **non-blind**. A new blind round is open in Phase A at `real_event_recompute/blind_0.2.2/`: **42 revised inputs-only cases** (D01–D30 corrected after the first reader's three case-construction findings, plus E01–E12 supplied verbatim by `ogasurfproject-jpg`; `cases.json` sha256 `1917133f913de7432b1ff91b6656547c337740ce10e6922d849d056617111dd3`, sealed answer commitment `7696dcac01a362520051faf35b6a3edb222fafcbfda9231736ee74225b327f3d`). Earlier 30-case commitments (`a1f46fa8...` / `d6385679...`) were superseded before any invitation. The first reader's sealed non-blind commitments are recorded: `bb5b0be1...` (original 30) and `15d6375a...` (12 further). Awaiting an external submission from a participant not involved in drafting; no invitation sent yet. [issue #1 comment 8218365779](https://github.com/deanhan2026-lang/anima-dvef-open-recompute/issues/1#issuecomment-8218365779).
- Targeted technical invitations issued on existing public threads for independent readers under their own attribution: [A2A #2586 comment 8206777438](https://github.com/a2aproject/A2A/issues/2586#issuecomment-8206777438), [A2A #2122 comment 8206778598](https://github.com/a2aproject/A2A/issues/2122#issuecomment-8206778598). No receipt has been returned from these invitations yet; invitations are not counted as external verification.

## Attribution rules

1. `recomputed_by` is self-filled by the recomputer; the producer never fills or modifies it.
2. `coi` and `relationship_disclosure` are declared by the recomputer; the producer records them verbatim and does not certify undisclosed relationships.
3. Disagreements are published with the same visibility as agreements; errata do not re-sign previously issued units.
4. Declaration fields, counting conditions and the challenge entry are defined in [`COI_DECLARATION_SPEC_v0.1.md`](COI_DECLARATION_SPEC_v0.1.md) and checked by [`coi_check.py`](coi_check.py).
