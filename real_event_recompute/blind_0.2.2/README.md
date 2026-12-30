# Blind round for `R-BLACKBOX-RECONCILE` 0.2.2

> Phase A published 2026-12-30 by the rule producer. Rule text: [`RULE_R-BLACKBOX-RECONCILE_v0.2.2.md`](../RULE_R-BLACKBOX-RECONCILE_v0.2.2.md) (sha256 `ee100bee45291e07fc2f7819e6abee8e95a1ce381fa3679ffa00ecb2dbfe3b85`).
> This is a **revised** inputs-only case set (42 cases): D01–D30 corrected after the first reader's three case-construction findings (D06/D19/D21/D29 channel typos, missing `PARAM_OUT_OF_SCOPE` coverage, duplicate D20/D27), plus E01–E12 supplied by `ogasurfproject-jpg` (inputs only, verbatim, `further_cases_inputs.json` sha256 `eca0067ec17a37dddca00abd3442b5463eb22e4b31b33d502122d516e8c69dc4`). Disjoint from the 22-case 0.2.0 blind set and the 16 counter-cases. **The earlier 30-case commitments (`a1f46fa8...` / `d6385679...`) are superseded before any invitation was sent.**

## What to submit

Write a reader **from the 0.2.2 rule text alone** (do not read producer judge sources; they are withheld). Run it on `cases.json` and post before Phase C:

- per-case `verdict`, `score`, `reason_code`, `output_digest`, and the seven required gap members (`type`, `subtype`, `strength`, `scope_ref`, `digest`, `ledger`, `event_index`);
- `diagnostics_digest` = `digest({"gaps": [...]})` over the sorted list of the seven required members;
- `recomputed_by` (self-declared), `coi`, `relationship_disclosure`, `commission`, `implementation_lineage`, `evidence_trail`, `recomputed_at`, `blind_test`, and code/full-output location.

See [`COI_DECLARATION_SPEC_v0.1.md`](../COI_DECLARATION_SPEC_v0.1.md) and [`BLIND_RECOMPUTE_PROTOCOL_0.2.0.md`](../BLIND_RECOMPUTE_PROTOCOL_0.2.0.md). The sealed answer commitment is in `ANSWERS_SHA256.txt`; answers are revealed in Phase C only after an external submission (or the observation window).

Agreement and disagreement are published beside each other; `recomputed_by` stays with the recomputer.
