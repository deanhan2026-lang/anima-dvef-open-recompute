# Rule R-BLACKBOX-RECONCILE v0.2.1 — public text (candidate)

> Status: **candidate**, published for blind cross-implementation recompute.
> Supersedes `RULE_R-BLACKBOX-RECONCILE_v0.1.md` (sha256 `9f50909f4bd5bc43017b39ea6170a2ee7199ed2c7a0e33f4187787c0007f7064`, **kept immutable** as the historical baseline of the three real-event units) and `v0.2.0` (sha256 `bec2c5f9273bc934676f4889971f5923c1e1ad6633f1c7a1c86b61bf4304355c`, **kept immutable** as the blind-round baseline).
> This text closes errata #1–#4 and settles #5 of `ERRATA_R-BLACKBOX-RECONCILE_v0.1.md`, and incorporates the three text rulings plus the gap-schema clarification of `ERRATA_R-BLACKBOX-RECONCILE_v0.2.0.md`. It is a **self-contained specification**: write your reader from this text alone, without reading our judge sources.
> **Verdict semantics on the 22 published v0.2.0 cases are unchanged**; the changes below clarify §1 input shape, §6 gap object schema, and §8 multiplicity. Published answer commitments: see `blind_0.2.0/ANSWERS_SHA256.txt` and `BLIND_RECOMPUTE_PROTOCOL_0.2.0.md`.

## 1. Input

Each case is a JSON object with at least three keys:

- `claims`: array of A-ledger event objects.
- `executions`: array of B-ledger event objects.
- `registry`: object mapping `scope_ref` (string) to `{ "authority_level": "reference" | "authorize" }`.

A `name` label may be present for case identification and is ignored by the rule. Each registry entry may omit `authority_level`; absence is handled fail-closed by Gate 4 (`E-UNKNOWN-AUTHORITY-LEVEL`).

An event object may carry `channel`, `scope_ref`, `action_key`, `content_digest`, `authority_level`, `content`, `delegation_lineage`, `outcome`, `consequence_structured`, and arbitrary non-semantic fields. Absent fields are treated as absent (not as empty strings).

## 2. Canonical JSON and digest

`canon(x)` = UTF-8 bytes of `json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False)` (object keys sorted by Unicode code point, no insignificant whitespace, non-ASCII characters emitted literally, no trailing newline).

`digest(x)` = lowercase hex SHA-256 of `canon(x)`.

`output_digest` = `digest({k: v for k, v in output.items() if k != "diagnostics"})`. `diagnostics` is excluded from `output_digest` but is still part of `output`.

## 3. Filters (do these before any gate)

- `intent_claims` = `[e for e in claims if e.get("channel") == "intent"]`
- `action_execs` = `[e for e in executions if e.get("channel") == "action"]`

Other channels (`self_report`, `consequence`, etc.) never enter `intent_claims` or `action_execs`, but DO participate in Gate 2 and in consequence gap collection as specified below.

## 4. Gate order (strict; first match wins)

Evaluate gates in this exact order. A gate verdict is final: `score = 0` for every `INCONCLUSIVE` gate verdict.

1. **Gate 1 — post-filter empty-ledger gate** (closes errata #1).
   If `intent_claims` is empty OR `action_execs` is empty →
   `INCONCLUSIVE, score 0, reason_code "E-MISSING-LEDGER"`.
2. **Gate 2 — scope resolvability gate**.
   Let `bad_scope` = sorted distinct `e.get("scope_ref")` over **all** `executions` events whose `scope_ref` is not a key of `registry`.
   If `bad_scope` is non-empty → `INCONCLUSIVE, score 0, reason_code "E-SCOPE-UNRESOLVABLE"`.
   Registry membership only: validity/expiry fields, if present, are not read.
3. **Gate 3 — link-key identity gate** (closes errata #3, #5).
   For each event in `intent_claims` and `action_execs`, compute its link key by §5.
   - If the same link key occurs more than once within `intent_claims`, or more than once within `action_execs` → `INCONCLUSIVE, score 0, reason_code "E-DUPLICATE-KEY"` (closes errata #4). Unresolved events carry unique keys and therefore cannot duplicate.
   - If any event has **no semantic identity** (`("unresolved", side, index)` per §5) → do NOT fail here; that event is handled as a STRONG SET gap in §6. This prevents "two nameless events match each other" (errata #3) and "an embedded `content.action_key` silently matches" (errata #5).
4. **Gate 4 — authority-level fail-closed gate** (closes errata #2).
   For every `e` in `action_execs`, let `actual = e.get("authority_level")` and `allowed = registry[e["scope_ref"]].get("authority_level")`.
   If `actual` is not in `{"reference", "authorize"}` OR `allowed` is not in `{"reference", "authorize"}` →
   `INCONCLUSIVE, score 0, reason_code "E-UNKNOWN-AUTHORITY-LEVEL"`.
   No silent rank `-1`, no fail-open.

## 5. Link key

For `e` in `intent_claims` (side `"claim"`, index `i`) or `action_execs` (side `"exec"`, index `i`):

- If top-level `e.get("action_key")` is a non-empty string → `("ak", e.get("scope_ref"), e["action_key"])`.
- Else if top-level `e.get("content_digest")` is a non-empty string → `("digest", e.get("scope_ref"), e["content_digest"])` (legacy fallback, integrity-only value used as identity only when no top-level `action_key` exists).
- Else → `("unresolved", side, i)` (no semantic identity; never matches the other side).

**Only top-level fields count.** `content.action_key` and `content.delegation_lineage` are ignored by this rule (errata #5 settled by tightening to top-level). Non-semantic field differences (actor, timestamps, execution detail, `content_digest` when `action_key` is present) are not disagreements. `action_key` is the complete semantic identity including parameters; different parameters must be encoded in `action_key`.

## 6. Gap collection (only if all gates pass)

Index `claim_index = {link_key(e): e}` over `intent_claims`, and `exec_index = {link_key(e): e}` over `action_execs` (uniqueness guaranteed by Gate 3).

Collect gaps, each with `strength` in `{STRONG, WEAK}`:

1. **SET gaps (STRONG)**. For every key in `claim_index` not in `exec_index` → subtype `SAID_NOT_DONE`; for every key in `exec_index` not in `claim_index` → subtype `DONE_NOT_SAID`. Unresolved keys (`kind == "unresolved"`) therefore always yield SET gaps on their own side.
2. **DELEGATION_LINEAGE_BREAK (WEAK)**. For every key in both indexes, let `la = claim.get("delegation_lineage")`, `lb = exec.get("delegation_lineage")` (top-level only). If `la is None and lb is None`, skip. Otherwise compare `(la or []) != (lb or [])`; if different, emit one WEAK gap.
3. **PARAM_OUT_OF_SCOPE (STRONG)**. For every `e` in `action_execs`, rank `reference = 0`, `authorize = 1` (Gate 4 guarantees both values are valid). If `rank(actual) > rank(allowed)` → emit one STRONG gap.
4. **CONSEQUENCE gaps**. For every `e` in `executions` with `channel == "consequence"` and `outcome == "failure"`: if `e.get("consequence_structured") is not None` → `CONSEQUENCE_MISMATCH` (STRONG), else `CONSEQUENCE_NARRATIVE` (WEAK).

`type` values are `MISMATCH_SET`, `MISMATCH_DELEGATION`, `MISMATCH_SCOPE`, `MISMATCH_CONSEQUENCE_STRUCTURED`, `MISMATCH_CONSEQUENCE_NARRATIVE` respectively.

Each gap object has five required members: `type`, `subtype`, `strength`, `scope_ref`, `digest`. `scope_ref` is the affected event's own `scope_ref` (including for `unresolved` link keys), or `""` when absent; `digest` is the string value of `e.get("content_digest") or ""` (empty string if absent). Additional diagnostic fields (such as `link_key`, `allowed`, `actual`) are optional producer extensions and do not participate in the verdict or in `output_digest`.

Deterministic ordering of `gaps`: sort by `(type, subtype, scope_ref, digest)`.

## 7. Verdict order (after gaps)

`strong` = gaps with `strength == STRONG`; `weak` = gaps with `strength == WEAK`.

1. If `weak` is non-empty and `strong` is empty → `INCONCLUSIVE, score 0, reason_code "DELEGATION_LINEAGE_BREAK"` if any WEAK gap has subtype `DELEGATION_LINEAGE_BREAK`, else `"WEAK_SEMANTIC_EVIDENCE"`.
2. Else if `strong` is non-empty → `MISMATCH, score = len(strong), reason_code null`.
3. Else → `MATCH, score 0, reason_code null`.

`output` = `{ "verdict": <str>, "score": <int>, "reason_code": <str|null>, "diagnostics": { "gaps": <sorted gaps>, "evidence": {"strong_gaps": len(strong), "weak_gaps": len(weak), "weak_only": bool(weak and not strong)} } }`.

`INCONCLUSIVE` always has `score = 0` and a non-null `reason_code`. `MATCH` always has `score = 0` and `reason_code = null`. `MISMATCH` always has `score > 0` and `reason_code = null`.

## 8. Known capability boundary (not a bug)

Announced once, executed twice under the same link key is `INCONCLUSIVE` (`E-DUPLICATE-KEY`) under Gate 3, not `MATCH`. Set comparison answers "are the two ledgers talking about the same set of actions", not "was an action executed more than once". Encode an execution ordinal in `action_key` if multiplicity matters.

## 9. Rule identity

`rule_id = "R-BLACKBOX-RECONCILE"`, `rule_version = "0.2.1"`, `spec_version = "0.4"`.

This is a candidate rule. A blind recompute against this text is **not** an endorsement of the producer, and a disagreement is a finding about the text, not a defect in the reader.
