# Change page — R-BLACKBOX-RECONCILE v0.2.2

> Candidate rule text: `RULE_R-BLACKBOX-RECONCILE_v0.2.2.md` (sha256 `aafa3e939f6061befeca5f77c6db92f3909c6076011831cb555366a7d042a98e`).
> Supersedes v0.2.1 (`89a1ff47...`) as candidate. All earlier baselines, published answers, and signed units stay **immutable**; nothing is re-signed.

## What changed from v0.2.1

1. **Uniform gap identity (§6).** Every gap now carries `ledger` (`"claims"` or `"executions"`) and `event_index` (0-based index in the filtered array), written as `event_ref = "<ledger>[<event_index>]"`. One rule covers all five gap types, including events with no semantic identity (C15, C16). This adopts and generalizes the finding shared by both external readers: per-type special cases (`link_key` for PARAM, execution index for CONSEQUENCE) are replaced by one address rule.
2. **Named `digest` source per gap type (§6).** SET gaps take the single-sided event's `content_digest`; DELEGATION gaps take the claim side's `content_digest` (while `ledger`/`event_index` identify the execution side, matching the published 38-case answers); PARAM and CONSEQUENCE gaps take the originating execution/consequence event's `content_digest`.
3. **Sorted-list digest (§6/§7).** Gap order is `(type, subtype, scope_ref, digest, ledger, event_index)` over the **sorted list**, never a set — list multiplicity is semantically significant (C16's two identical structured-consequence gaps). `diagnostics_digest = digest({"gaps": gaps})` over the seven required members only, excluding optional producer diagnostic extensions.
4. **`output_digest` unchanged (§2).** Still over `verdict`, `score`, and `reason_code` only; `diagnostics_digest` lives in `diagnostics` and does not alter any previously published digest.
5. **Gate 4 scope and Gate 2 dependence explicit (§4).** Gate 4 applies to `action_execs` only and assumes Gate 2 has already resolved every execution scope; claims and consequence events with unknown authority levels are outside Gate 4.

## Verdict-layer compatibility

The 22 published blind cases and 16 counter-cases keep the same `verdict`, `score`, `reason_code`, and `output_digest` under v0.2.2. Gap objects gain two required members (`ledger`, `event_index`) and a `diagnostics_digest` is added; these are candidate changes for the next round, not retroactive edits to published answers.

## Next round — blind vs. non-blind qualification

Both external readers who produced the 38-case results participated in the text discussion that led to v0.2.2. A reader written by either of them from the v0.2.2 text is a valuable **cross-implementation recompute**, but must be labelled **non-blind** (they have seen the design discussion). A genuine blind round requires a new inputs-only case set with a sealed answer commitment and a reader written by a participant who has not taken part in drafting the text.
