# Errata to R-BLACKBOX-RECONCILE v0.2.0 (Phase C)

> Published 2026-12-30 following the first blind recompute of the 22-case inputs-only set.
> Rule text `bec2c5f9...`, cases `bd668963...`, and sealed answers `0b016431...` stay **immutable** as the blind-round baseline. All findings below go to the next candidate version; no already-published verdict or receipt is re-signed.

## Result of the blind round

A reader written from the 0.2.0 text alone (Go 1.24, standard library only, no producer code opened) submitted 22 answers. Comparing those answers against the unsealed `answers.json` gives **22/22 agreement** on `verdict`, `score`, `reason_code`, and `output_digest`. Comparing the submitted `gaps` arrays as well surfaced two producer-side issues (§2 below) and three text defects reported by the recomputer (§1, §3, plus the digest-boundary note).

## 1. D-SPEC #1 — §8 contradicts Gate 3 (CONFIRMED)

Section 8 says "announced once, executed twice under the same link key is `MATCH`". Gate 3 says duplicate link keys within `action_execs` yield `INCONCLUSIVE, score 0, E-DUPLICATE-KEY`. Cases B13 and B14 follow Gate 3.

**Ruling:** §8's sentence is a leftover from 0.1. Gate 3 governs. Next version will state: *announced once, executed twice under the same link key is `INCONCLUSIVE` (`E-DUPLICATE-KEY`) under Gate 3; set comparison cannot observe multiplicity. Encode an execution ordinal in `action_key` if multiplicity matters.*

## 2. D-SPEC #2 — what `output_digest` covers (CONFIRMED capability boundary)

`output_digest` is over `verdict`, `score`, and `reason_code` only (§2); `diagnostics` including `gaps` is excluded. A reader that swaps the two ledger sides produces the same 22 `output_digest` values, and agreement on the 22 digests alone does not certify agreement on gap details.

**Producer self-check, two findings:**

- **Implementation bug (fixed).** In our reference implementation, SET gaps for `unresolved` link keys filled `scope_ref` from the link-key tuple's second element (the side tag `"claim"` / `"exec"`) instead of the event's own `scope_ref`. On B11 and B12 this produced `"claim"` / `"exec"` where the text requires the event's scope (`"s"`). Fixed locally; after the fix the five core gap fields (`type`, `subtype`, `strength`, `scope_ref`, `digest`) agree **22/22** with the submitted gaps, and all four verdict fields remain unchanged from the sealed answers.
- **Schema under-specified.** Our reference gaps carry extra diagnostic members (`link_key`, `allowed`, `actual`) that §6 does not define; these account for the remaining 11 array-level differences and do not affect the verdict. External implementations may omit them. Next version will state the required gap schema explicitly.

**Ruling:** digest-boundary noted honestly as a capability limit, not a bug in the external reader. Next version will consider a separate `diagnostics_digest` so gap-level agreement is machine-checkable.

## 3. D-SPEC #3 — §1 input shape vs. the case files (CONFIRMED text defect)

§1 says each case has "exactly three keys", but every published case carries a fourth `name` label. §1 presents each registry entry as `{ "authority_level": ... }`, but case B10 includes an entry without `authority_level` to exercise Gate 4.

**Ruling:** `name` is a case label ignored by the rule; registry `authority_level` is optional and absence is handled fail-closed by Gate 4 (`E-UNKNOWN-AUTHORITY-LEVEL`). Next version will say so explicitly: "at least three keys; `name` is an optional label ignored by the rule" and "`authority_level` may be absent".

## 4. Counter-case set (16 inputs-only cases)

The recomputer supplied 16 further inputs-only cases with an answer commitment of `78585db2904b4b97470292489bd82d124767c664eb881b7b893628a2fc8c714c`, to be published after our judge answers. Our judge answers are published alongside at `blind_0.2.0/our_answers_more_cases.json` (sha256 `5a76f3e2dfc81d722574d8d290cd6a89bc7bdf1a1a41b9a61f62dd8431b562b7`). They will be compared field-by-field once the recomputer reveals their answers; no agreement is claimed in advance.

## Attribution

`recomputed_by` is filled by the recomputer only and is not modified by the producer. This errata is a finding about our text and our implementation, not an endorsement of either party.
