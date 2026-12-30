# Errata to R-BLACKBOX-RECONCILE v0.2.1

> Published 2026-12-30 following the second independent reader's report on the 22 blind cases and 16 counter-cases.
> The 0.2.1 text (`89a1ff47...`), the 0.2.0 blind baseline (`bec2c5f9...`), the 22-case inputs (`bd668963...`), the sealed answers (`0b016431...`), and all published answer sets stay **immutable**. These findings go to the next candidate version; no previously issued verdict or receipt is re-signed.

## Result

A second independent reader (Python 3 standard library only, written from the 0.2.0 text plus the published errata, with none of the producer's or the first reader's code opened) independently checked the three Phase A commitments and submitted answers for all 38 cases with code, full output, and two probes published at https://gist.github.com/zambodotdev/0095cf68ef89d6cd605942575c59ce0c.

Producer readback against the sealed 22 answers, the published 16 answers, and the published gap arrays: **22/22 and 16/16 agreement** on `verdict`, `score`, `reason_code`, `output_digest`, and on the five core gap fields (`type`, `subtype`, `strength`, `scope_ref`, `digest`). Two further text findings were reported, both accepted below.

## D-SPEC #1 — Gate 4 scope and its dependence on Gate 2 (CONFIRMED)

Gate 4 covers `action_execs` only, and reads `registry[e["scope_ref"]]` with no absent-scope guard of its own; it is safe only because Gate 2 ran first. A `claim` carrying a bogus authority level returns `MATCH` (counter-case C08), as does a `consequence` event with a bogus level in a registered scope; Gate 2, conversely, checks every `executions` event including consequences (C01) but never claims (C02, where an unregistered claim scope becomes a SET gap).

**Producer imprecision acknowledged.** In the technical invitation, the producer wrote that Gate 4 "fails closed when an authority level is absent or unknown" without attaching the `action_execs` qualifier. That sentence would misstate the rule if copied into the next version unchanged. The next version will state explicitly: *Gate 4 applies to `action_execs` only and assumes Gate 2 has already resolved every execution scope.*

## D-SPEC #2 — diagnostics_digest and gap identity (ACCEPTED for next version)

The 0.2.0 errata suggested considering a separate `diagnostics_digest` over the sorted gap list. The reader supplied the concrete preconditions needed for that digest to be meaningful:

1. **Gap identity for PARAM and CONSEQUENCE gaps.** Published PARAM and CONSEQUENCE gaps carry `link_key: []`, losing which execution or consequence event caused the gap. Counter-case C16 has two structured-consequence gap objects that are identical; only list multiplicity separates them. Therefore the digest must be over the **sorted list**, never a set; a PARAM gap should carry the execution's link key, and a CONSEQUENCE gap needs its index in `executions` (consequence events have no link key).
2. **Source of the `digest` field per gap type.** The text does not name which paired event's `content_digest` a DELEGATION gap reports. The reader chose the claim side; in these 38 cases the paired events carry no `content_digest`, so the choice never mattered, but the text should not leave it to chance.

With those two items pinned, a reader can match the verdict layer, the gap layer, both, or neither, and a disagreement is locatable to one layer. These requirements are accepted for the next candidate version.

## Attribution

`recomputed_by`, `coi`, and `relationship_disclosure` remain with the recomputing party. This errata is a finding about our text and our wording, not an endorsement of either party.
