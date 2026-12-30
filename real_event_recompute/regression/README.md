# 0.1 regression corpus (external contribution)

`judge_cases_0.1.json` — 16 directed cases contributed by Toshikatsu Oga (The HORIZONs Co., Ltd. / HORIZON SHIELD), originally published at `https://github.com/ogasurfproject-jpg/tsunagi/tree/main/tools/dvef_reader` (`judge_cases.json`), in [issue #1](https://github.com/deanhan2026-lang/anima-dvef-open-recompute/issues/1#issuecomment-8175556435) (2026-12-29).

Each case carries both the `text` answer (from `RULE_R-BLACKBOX-RECONCILE_v0.1.md`) and the `judge` answer (from our pinned 0.1 `reconciler.py`), preserved **unaltered** with attribution to the contributor.

Verification on intake: running the published 0.1 `reconciler.py` against these 16 cases reproduces the `judge` column **16/16**. No published `expected.json` or historical unit was modified.

This corpus is **not** part of the 0.2.0 blind round because its answers are already public; see `../BLIND_RECOMPUTE_PROTOCOL_0.2.0.md` (Regression corpus separation).
