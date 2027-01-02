#!/usr/bin/env python3
"""Read-only field-by-field answer comparator for R-BLACKBOX-RECONCILE v0.2.2.

Scope (honest boundary):
  - This tool compares two already-computed answer sets, field by field.
  - It does NOT recompute any case, does NOT execute a judge, does NOT certify
    independence, and does NOT count as an external recomputation receipt.
  - It is read-only: no ledger writes, no network I/O, standard library only.

Canonicalization rules (established by the v0.2.2 42-case blind round):
  - Core fields: verdict, score, reason_code, output_digest,
    diagnostics_digest, gaps (seven required members per gap object).
  - reason_code: null and "" are equivalent (empty string normalizes to null).
  - score: integer canonical form.
  - digests: lowercase bare 64-hex; a "sha256:" prefix is stripped and
    reported as a format note, not silently ignored and not a false mismatch.
  - gaps: each object is reduced to the seven required members
    (type, subtype, strength, scope_ref, digest, ledger, event_index),
    then canonically sorted. Non-core members (e.g. "evidence") are reported
    separately as extension fields and never cause a core divergence.
  - All other top-level fields (recomputed_by, coi, evidence_trail, ...)
    are non-core and are reported separately.

Exit codes: 0 = full core agreement, 1 = core divergence, 2 = input error.
"""

import argparse
import hashlib
import json
import re
import sys

CORE_FIELDS = (
    "verdict",
    "score",
    "reason_code",
    "output_digest",
    "diagnostics_digest",
    "gaps",
)
GAP_MEMBERS = (
    "type",
    "subtype",
    "strength",
    "scope_ref",
    "digest",
    "ledger",
    "event_index",
)
HEX64 = re.compile(r"^[0-9a-f]{64}$")
PREFIX = "sha256:"


def canon(obj):
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    )


def digest_hex(value, field, notes):
    if not isinstance(value, str):
        return value
    v = value.strip().lower()
    if v.startswith(PREFIX):
        notes.append("%s: stripped 'sha256:' prefix" % field)
        v = v[len(PREFIX):]
    if not HEX64.match(v):
        notes.append("%s: non-standard digest format" % field)
    return v


def normalize_gaps(raw, notes):
    if not isinstance(raw, list):
        notes.append("gaps: non-list value")
        return raw
    out = []
    for idx, g in enumerate(raw):
        if not isinstance(g, dict):
            notes.append("gaps[%d]: non-object" % idx)
            out.append(g)
            continue
        extra = sorted(k for k in g if k not in GAP_MEMBERS)
        if extra:
            notes.append("gaps[%d]: ignored extension members %s" % (idx, ",".join(extra)))
        item = {}
        for k in GAP_MEMBERS:
            v = g.get(k)
            if k == "digest" and isinstance(v, str):
                # gap.digest is a short canonical hex label (e.g. "3e3e" or ""),
                # not a 64-byte output hash; normalize case only.
                v = v.strip().lower()
            item[k] = v
        out.append(item)
    return sorted(out, key=canon)


def normalize(entry, notes):
    if not isinstance(entry, dict):
        raise ValueError("answer entry is not an object")
    core = {}
    for f in CORE_FIELDS:
        v = entry.get(f)
        if f == "reason_code":
            if v == "":
                v = None
                notes.append("reason_code: normalized empty string to null")
        elif f == "score":
            if isinstance(v, str) and re.fullmatch(r"-?\d+", v.strip()):
                v = int(v.strip())
                notes.append("score: normalized numeric string to int")
        elif f in ("output_digest", "diagnostics_digest"):
            v = digest_hex(v, f, notes)
        elif f == "gaps":
            v = normalize_gaps(v, notes)
        core[f] = v
    extra = sorted(k for k in entry if k not in CORE_FIELDS and k != "name")
    return core, extra


def load_answers(path):
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    if isinstance(data, dict) and isinstance(data.get("answers"), list):
        data = data["answers"]
    if not isinstance(data, list):
        raise ValueError("%s: expected a list of answer objects" % path)
    by_name = {}
    order = []
    for i, e in enumerate(data):
        if not isinstance(e, dict) or not isinstance(e.get("name"), str):
            raise ValueError("%s: entry %d missing string 'name'" % (path, i))
        name = e["name"]
        if name in by_name:
            raise ValueError("%s: duplicate case name %r" % (path, name))
        by_name[name] = e
        order.append(name)
    return by_name, order


def compare(a_by, a_order, b_by, b_order):
    a_set, b_set = set(a_order), set(b_order)
    missing_in_b = sorted(a_set - b_set)
    extra_in_b = sorted(b_set - a_set)
    divergences = []
    agreements = 0
    extension_notes = []
    for name in a_order:
        if name not in b_by:
            continue
        notes_a, notes_b = [], []
        ca, extra_a = normalize(a_by[name], notes_a)
        cb, extra_b = normalize(b_by[name], notes_b)
        for n in notes_a:
            extension_notes.append("%s [A]: %s" % (name, n))
        for n in notes_b:
            extension_notes.append("%s [B]: %s" % (name, n))
        if extra_a or extra_b:
            extension_notes.append(
                "%s: non-core keys A=[%s] B=[%s]"
                % (name, ",".join(extra_a), ",".join(extra_b))
            )
        diffs = {}
        for f in CORE_FIELDS:
            if f == "gaps":
                if canon(ca[f]) != canon(cb[f]):
                    diffs[f] = {"A": ca[f], "B": cb[f]}
            elif ca[f] != cb[f]:
                diffs[f] = {"A": ca[f], "B": cb[f]}
        if diffs:
            divergences.append({"name": name, "fields": diffs})
        else:
            agreements += 1
    return {
        "tool": "compare_answers.py",
        "scope": "read-only field-by-field comparison; NOT a recomputation receipt",
        "rule_version": "R-BLACKBOX-RECONCILE_v0.2.2",
        "core_fields": list(CORE_FIELDS),
        "gap_members": list(GAP_MEMBERS),
        "a_cases": len(a_order),
        "b_cases": len(b_order),
        "aligned_cases": len(a_set & b_set),
        "agreements": agreements,
        "divergences": len(divergences),
        "missing_in_b": missing_in_b,
        "extra_in_b": extra_in_b,
        "verdict": "MATCH"
        if (not divergences and not missing_in_b and not extra_in_b)
        else "DIVERGENCE",
        "divergence_details": divergences,
        "format_and_extension_notes": extension_notes,
    }


def self_test():
    base = {
        "name": "T01",
        "verdict": "MATCH",
        "score": 1,
        "reason_code": None,
        "output_digest": "a" * 64,
        "diagnostics_digest": "b" * 64,
        "gaps": [],
    }
    cases = []

    def add(label, b, expect):
        cases.append((label, [dict(base)], [b], expect))

    add("identical", dict(base), "MATCH")
    e = dict(base, reason_code="", evidence={"x": 1})
    add("empty-reason + extension", e, "MATCH")
    e = dict(base, output_digest="sha256:" + "A" * 64, score="1")
    add("digest-prefix + score-string", e, "MATCH")
    gap = {"type": "SET", "subtype": "SAID_NOT_DONE", "strength": "STRONG",
           "scope_ref": "s", "digest": "sha256:" + "C" * 64,
           "ledger": "claim", "event_index": 0}
    cases.append((
        "gap-extension + gap-digest-case",
        [dict(base, gaps=[dict(gap, digest="c" * 64)])],
        [dict(base, gaps=[dict(gap, digest="C" * 64, evidence="ignore")])],
        "MATCH",
    ))
    e = dict(base, verdict="FAIL")
    add("verdict-diff", e, "DIVERGENCE")
    e = dict(base, output_digest="0" * 64)
    add("digest-diff", e, "DIVERGENCE")
    e = dict(base, gaps=[{"type": "SET", "subtype": "SAID_NOT_DONE", "strength": "STRONG",
                         "scope_ref": "s", "digest": "c" * 64, "ledger": "claim", "event_index": 1}])
    add("gap-event-index-diff", e, "DIVERGENCE")
    e = dict(base, name="T02")
    add("name-mismatch", e, "DIVERGENCE")

    ok = 0
    for label, a, b, expect in cases:
        a_by, a_order = {x["name"]: x for x in a}, [x["name"] for x in a]
        b_by, b_order = {x["name"]: x for x in b}, [x["name"] for x in b]
        got = compare(a_by, a_order, b_by, b_order)["verdict"]
        status = "PASS" if got == expect else "FAIL"
        if status == "PASS":
            ok += 1
        print("[%s] %s (expect %s, got %s)" % (status, label, expect, got))
    print("SELF-TEST %d/%d" % (ok, len(cases)))
    return 0 if ok == len(cases) else 1


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--a", help="reference answers JSON (list of answer objects)")
    p.add_argument("--b", help="other answers JSON (list of answer objects)")
    p.add_argument("--json", action="store_true", help="print full JSON report")
    p.add_argument("--self-test", action="store_true", help="run built-in canonicalization tests")
    args = p.parse_args(argv)
    if args.self_test:
        return self_test()
    if not args.a or not args.b:
        p.error("--a and --b are required unless --self-test is used")
    try:
        a_by, a_order = load_answers(args.a)
        b_by, b_order = load_answers(args.b)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("INPUT ERROR: %s" % exc, file=sys.stderr)
        return 2
    rep = compare(a_by, a_order, b_by, b_order)
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        print("scope: %s" % rep["scope"])
        print("verdict: %s | aligned=%d | agreements=%d | divergences=%d"
              % (rep["verdict"], rep["aligned_cases"], rep["agreements"], rep["divergences"]))
        if rep["missing_in_b"]:
            print("missing_in_b: %s" % ", ".join(rep["missing_in_b"]))
        if rep["extra_in_b"]:
            print("extra_in_b: %s" % ", ".join(rep["extra_in_b"]))
        for d in rep["divergence_details"]:
            print("  DIVERGENCE %s: %s" % (d["name"], ", ".join(sorted(d["fields"]))))
        if rep["format_and_extension_notes"]:
            print("format/extension notes: %d (use --json for details)"
                  % len(rep["format_and_extension_notes"]))
    return 0 if rep["verdict"] == "MATCH" else 1


if __name__ == "__main__":
    sys.exit(main())
