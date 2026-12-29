# Pinned judge sources

Verbatim copies of the four Python files whose SHA-256 digests are pinned in
[`../judge_files_sha256.json`](../judge_files_sha256.json) and in each real-event
verdict unit's `judge_manifest`. Byte-for-byte identical to the references used at
verdict production time; no redaction, no reformatting.

| File | sha256 |
|---|---|
| `chain.py` | `ee63755680545a5cf0ed510932a54f94530b0cde5421f97a90834b97c1e0e2ca` |
| `dvef_unit.py` | `9f680b17e211991eee9271a5ccd841456336b5d6c54d85b82577a21c91ad2ae3` |
| `judge_integrity.py` | `34e448e9cc7ae0576fed62c497c47713addd5eb713411f50f4ec155f6ca00ec3` |
| `reconciler.py` | `40546c2db87148b6f4c64abd5075a2ba3744430bded789c75ce8f53a166e3f83` |

Verify locally:

```bash
sha256sum chain.py dvef_unit.py judge_integrity.py reconciler.py
```

Publication does **not** make the three real-event verdicts independently
recomputed. To count as an independent recompute, write your own verifier from
the published texts (`kit/DVEF-001_v0.3_判定依据格式.md`,
`DVEF-001_v0.4_变更页.md`, `RULE_R-BLACKBOX-RECONCILE_v0.1.md`) and post the
result with your own `recomputed_by`. Reviewing these sources is an alternative
path to a located finding, not a substitute for independent re-derivation.
