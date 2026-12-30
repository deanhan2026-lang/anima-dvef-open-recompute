# COI & Independent-Recompute Declaration Spec v0.1

> Standing declaration format for recompute receipts of `R-BLACKBOX-RECONCILE` and related DVEF-001 artifacts.
> This spec defines **declaration fields, consistency checks, counting conditions, and a challenge entry point**. It does not certify any specific participant, does not transfer responsibility, and does not change any previously published receipt or verdict.
> Companion checker: `real_event_recompute/coi_check.py` (pure standard library, read-only, offline).

## 1. Why conflict of interest and domain relationship are separate fields

A recomputer may state: "no tie to the producer, no commission; I maintain another record format and a public test board for such formats, so I am a neighbour of the subject."

That sentence mixes two distinct things:

1. **Conflict of interest (`coi`)**: affiliation, commission, payment, employment, equity, joint work, or mutual endorsement. This determines whether the conclusion conflicts with the declarant's interest.
2. **Domain relationship (`relationship_disclosure`)**: whether the declarant is a peer practitioner, a competing format maintainer, an implementer, or unrelated. This indicates proximity to the subject and is left on the record as challengeable context; it does not by itself disqualify independence.

Collapsing both into one boolean produces two opposite errors: treating every domain peer as non-independent (which would require the recomputer to be ignorant of the field), or admitting a commissioned collaborator because their specialty is unrelated. **COI decides eligibility; domain relationship is recorded for scrutiny.**

## 2. Receipt declaration fields

Existing `coi` enum values in `RECEIPT_TEMPLATE.md` are **reused, not replaced**. No parallel enum is introduced.

| Field | Type / values | Rule |
|---|---|---|
| `recomputed_by` | string | **Self-filled by the recomputing party.** The producer never fills, edits, or completes this field afterward. |
| `coi` | enum | `independent` (no affiliation, commission, or stake; not involved in drafting) / `owner-endorsed` / `internal` / `undisclosed` (treated as internal). `disputed` is a **status, not a self-filled value**: the producer marks it while a filed challenge is unresolved. |
| `relationship_disclosure` | string | Free text: peer/neighbour, implementer, unrelated; prior collaboration; code lineage. |
| `commission` | enum | `none` / `paid` / `in-kind` / `undisclosed`. Mutually exclusive with `coi=independent` unless `none`. |
| `implementation_lineage` | enum/string | `from_scratch` / `independent_review` / `derived_from:<url>` / `imported:<lib>` / `homomorphic`. A homomorphic receipt (running the producer's own verifier) does not count as an independent cross-implementation recompute. |
| `evidence_trail` | string or list | Public code and full output location, recompute timestamp, rule-text version and case-set version. |
| `blind_test` | bool | Optional; if the recomputer saw units or verdicts beforehand, record `false` and do not claim a blind round. Non-blind exposure is **recorded honestly, not used as a disqualification**. |
| `attribution_integrity` | bool | Signed by the producer: the producer did not alter attribution or conclusions. **This is not an endorsement.** |

**Minimum machine-checkable consistency**: `coi=independent` together with `commission != none` is invalid; `coi=independent` together with `implementation_lineage=homomorphic` does not count as cross-implementation; `recomputed_by` filled by the producer invalidates external attribution; a missing `evidence_trail` cannot be counted as an independent receipt. All failures are reported explicitly with reason codes, not silently ignored.

## 3. Conditions for counting an `external independent` receipt

All five must hold:

1. `coi=independent` and `commission=none`, self-declared by the recomputer;
2. Recompute performed against **public text** (own implementation, or an independent review locating specific differences), with a checkable process record (code, output, timestamp, text version);
3. The producer did not fill `recomputed_by` or modify the receipt content, whether the conclusion is PASS or FAIL;
4. A `D-IMPL` / `D-TAMPER` claim gives a locatable difference (field, byte, or path); a `D-SPEC` claim points to a specific clause;
5. The receipt has not been falsified by later evidence (shared code, hidden commission, proxy running).

**Not counted**: homomorphic self-checks by the producer, internal heterogeneous recomputes, help from friends with no process record, bare verbal agreement, or `owner-endorsed` nodes.

## 4. Delegable judgement, non-transferable responsibility

- **Judgement authority may be delegated**: a third party may write their own reader, set their own `recomputed_by`, and publish conclusions contrary to the producer's.
- **Responsibility cannot be transferred**: the producer remains responsible for text/implementation consistency, criteria provenance, and disclosed defects of its own units; the recomputer is responsible for the truthfulness of their declaration and process record. Neither party may use "the other side independently recomputed it" to shed their own responsibility.

## 5. Challenge entry point

Anyone with evidence contesting a `coi` declaration (shared repository, joint paper/project, commission, code-lineage match) may file a challenge in the original public thread. Until the challenge is resolved, the producer marks that receipt `coi: disputed` and **does not count it as independent by default**. Challenges must be retained on the record; unsubstantiated generic allegations are not processed.

## 6. Honest boundaries

- This is a **self-declaration framework, not a certification**: fields are self-filled, and the producer can check internal consistency and public counter-evidence but cannot prove the absence of hidden relationships.
- Publishing the spec does not mean it has been adopted. It begins to carry definition power only when other recomputers, evaluators, or frameworks choose to issue receipts under these fields.
- This spec certifies no participant and claims no project-level threshold has been met.
