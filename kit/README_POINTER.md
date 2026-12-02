# kit/ 来源说明 / Provenance

本目录是 `github.com/deanhan2026-lang/dvef-001` 的**未修改 clone**。
This directory is an **unmodified clone** of `github.com/deanhan2026-lang/dvef-001`.

- `MANIFEST.sha256` 保持原样，21/21 校验通过（2026-12-02 实测）。
- 复算器 `verify_stdlib.py` / `verify_vectors_node.mjs` 为从零独立实现，不调用被测实现。
- 期望值取自规范，不取自实现输出。
- 我们不改这个目录的任何文件——若你发现需要改，请开 Issue 而不是提 PR 改这里。

**Why unmodified**: the point is to let you verify exactly the same bytes that
already exist in the public format repository — not a copy we curated for this invitation.
