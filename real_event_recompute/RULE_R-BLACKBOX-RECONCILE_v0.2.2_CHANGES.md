# Change page — R-BLACKBOX-RECONCILE v0.2.2

> Candidate rule text: `RULE_R-BLACKBOX-RECONCILE_v0.2.2.md` (sha256 `ee100bee45291e07fc2f7819e6abee8e95a1ce381fa3679ffa00ecb2dbfe3b85`).
> Supersedes v0.2.1 (`89a1ff47...`) as candidate. All earlier baselines, published answers, and signed units stay **immutable**; nothing is re-signed.

## What changed from v0.2.1

1. **Uniform gap identity (§6).** Every gap now carries `ledger` (`"claims"` or `"executions"`) and `event_index` (0-based index in the filtered array), written as `event_ref = "<ledger>[<event_index>]"`. One rule covers all five gap types, including events with no semantic identity (C15, C16). This adopts and generalizes the finding shared by both external readers: per-type special cases (`link_key` for PARAM, execution index for CONSEQUENCE) are replaced by one address rule.
2. **One originating event per gap (§6).** `scope_ref`, `digest`, `ledger`, and `event_index` all come from the same originating event, with no per-type mixing of sides. `event_index` is always measured in the full `claims` or `executions` array named by `ledger`, not in the channel-filtered arrays, so every event keeps its original position. SET `SAID_NOT_DONE` originates at the claim event; SET `DONE_NOT_SAID`, DELEGATION, and `MISMATCH_SCOPE` at the action execution event; CONSEQUENCE gaps at the consequence event.
3. **Sorted-list digest (§6/§7).** Gap order is `(type, subtype, scope_ref, digest, ledger, event_index)` over the **sorted list**, never a set — list multiplicity is semantically significant (C16's two identical structured-consequence gaps). `diagnostics_digest = digest({"gaps": gaps})` over the seven required members only, excluding optional producer diagnostic extensions.
4. **`output_digest` unchanged (§2).** Still over `verdict`, `score`, and `reason_code` only; `diagnostics_digest` lives in `diagnostics` and does not alter any previously published digest.
5. **Gate 4 scope and Gate 2 dependence explicit (§4).** Gate 4 applies to `action_execs` only and assumes Gate 2 has already resolved every execution scope; claims and consequence events with unknown authority levels are outside Gate 4.

## Verdict-layer compatibility

The 22 published blind cases and 16 counter-cases keep the same `verdict`, `score`, `reason_code`, and `output_digest` under v0.2.2. Gap objects gain two required members (`ledger`, `event_index`) and a `diagnostics_digest` is added; these are candidate changes for the next round, not retroactive edits to published answers.

## Producer self-check

The producer's reference implementation for v0.2.2 reproduces all 38 published cases with **0 differences** on `verdict`, `score`, `reason_code`, `output_digest`, and the five core gap fields; every gap has the seven required members; C16's two identical structured-consequence gaps are distinguished by `event_index` 1 and 2; `diagnostics_digest` is deterministic. The 38-case answer commitment (including `diagnostics_digest`) is published at `real_event_recompute/v022_reference_38_answers.json` (sha256 `e5830054b8fd4a8e3203eb5ac71e3ee3bae53e53ab10620df796ee5bdb146823`). The reference implementation source is withheld so a future blind round keeps its discriminating power.

## Next round — blind vs. non-blind qualification

Both external readers who produced the 38-case results participated in the text discussion that led to v0.2.2. A reader written by either of them from the v0.2.2 text is a valuable **cross-implementation recompute**, but must be labelled **non-blind** (they have seen the design discussion). A genuine blind round requires a new inputs-only case set with a sealed answer commitment and a reader written by a participant who has not taken part in drafting the text.
