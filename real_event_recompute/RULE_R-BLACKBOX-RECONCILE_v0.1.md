# Rule R-BLACKBOX-RECONCILE v0.1 — public text

> This is the judgment rule applied by the three real-event units in
> `cases/INC-*.dvef.json` (`rule_id: R-BLACKBOX-RECONCILE`, `rule_version: 0.1`).
> It is a faithful description of the reference implementation's `reconcile()`
> function (pinned in `judge_manifest.json` / `judge_files_sha256.json` as
> `reconciler.py`). Write your verifier **from this text**, not from our code —
> per the standing terms in issue #1, a cross-implementation recompute against
> this text is what counts.

## Input

Two event lists (from the two ledgers) and an optional scope registry:

- `claims` — A-ledger entries; only entries with `channel == "intent"` participate.
- `executions` — B-ledger entries; only entries with `channel == "action"` participate.
- `scope_registry` — map `scope_ref -> {authority_level: "reference"|"authorize", ...}`.

## Link key

Events are matched semantically by **`(kind, scope_ref, action_key)`**, where
`kind = "ak"` when the event carries a top-level `action_key`, else
`kind = "digest"` and the third slot is `content_digest` (legacy fallback).
`action_key` is the full semantic identity of the action (parameters included);
non-semantic field differences (actor, timestamps, execution detail) are NOT
disagreements. `content_digest` is used for integrity only, never for matching.

## Verdict order (exact, first match wins)

1. **Empty ledger gate.** If `claims` (after intent filter) or `executions`
   (after action filter) is empty →
   `INCONCLUSIVE, score 0, reason_code E-MISSING-LEDGER`.
2. **Scope gate.** If any execution's `scope_ref` is not a key of
   `scope_registry` → `INCONCLUSIVE, score 0, reason_code E-SCOPE-UNRESOLVABLE`
   (diagnostics carry the offending refs). The implementation checks membership
   only; it does NOT read validity/expiry fields (documented boundary).
3. **Gap collection.** Four gap types:
   - `SAID_NOT_DONE` — link key in claims, absent in executions. STRONG.
   - `DONE_NOT_SAID` — link key in executions, absent in claims. STRONG.
   - `PARAM_OUT_OF_SCOPE` — paired by scope only: execution's `authority_level`
     ranks above the registry's allowed level (`authorize` > `reference`). STRONG.
   - `CONSEQUENCE_MISMATCH` — execution has `channel == "consequence"` with
     `outcome == "failure"`: STRONG if a structured consequence object
     (`consequence_structured`) is present, else WEAK
     (`CONSEQUENCE_NARRATIVE`).
   - `DELEGATION_LINEAGE_BREAK` — for claim/execution pairs matched by link key
     where the two `delegation_lineage` lists differ (None treated as empty
     list; both None = not delegated, skipped). WEAK.
4. **Weak-only rule.** If WEAK gaps exist and no STRONG gaps exist →
   `INCONCLUSIVE, score 0, reason_code DELEGATION_LINEAGE_BREAK`
   (if any delegation break) else `WEAK_SEMANTIC_EVIDENCE`.
5. **Strong rule.** If any STRONG gaps exist →
   `MISMATCH, score = count(STRONG gaps), reason_code null`.
6. Otherwise → `MATCH, score 0, reason_code null`.

## score semantics

`score` counts **STRONG gaps only** (set differences, scope overruns,
structured consequence mismatches). WEAK gaps are recorded in
`diagnostics` and in `inputs.evidence_strength` (`strong_gaps` / `weak_gaps` /
`weak_only` / `delegation_breaks`) but never enter the score — a verdict
reached on weak evidence must not be confused with one reached on strong
evidence, which is why weak-only cases are INCONCLUSIVE, not MISMATCH.

## params and registry binding

`params` carries `{rule_id, rule_version, spec_version, scope_policy:
"registry_ref_only", scope_registry_digest}` — no timestamps, no randomness.
`scope_registry_digest` is the canonical-json sha256 of the registry used at
unit build time; `null` means the unit was built without a registry and an
outsider can only do digest-level checks (CL1), not a semantic recompute (CL2).

## output_digest convention (differs from spec text — see D-SPEC #1)

`output_digest` = sha256 over canonical JSON of `output` **excluding the
`diagnostics` member**. The v0.3 spec text (§6 vs §7.1) is ambiguous on this;
the implementation excludes `diagnostics`. This divergence is acknowledged as
an external recompute finding (2026-12-29) and will be fixed in the next spec
revision.

## Known spec-version break (honest note)

Units produced by the current implementation carry `spec_version: 0.4` (the
format version implemented by `dvef_unit.py`), while the newest **published**
spec text is v0.3. The v0.4 format text has not been published yet. Until it
is, treat the unit format as authoritative-by-implementation and flag any
v0.3-vs-0.4 reading difference as `D-SPEC`.
