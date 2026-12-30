#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""COI / independent-recompute declaration consistency checker (v0.1).

Companion to COI_DECLARATION_SPEC_v0.1.md. Reuses the existing four-value
`coi` enum from RECEIPT_TEMPLATE.md; introduces no parallel enum.
Pure standard library, read-only, offline. Failures are reported explicitly
with reason codes, never silently ignored.

Usage:
  python -X utf8 coi_check.py receipt.json
  python -X utf8 coi_check.py --self-test
"""
import json
import sys

COI_VALUES = ('independent', 'owner-endorsed', 'internal', 'undisclosed', 'disputed')
COMMISSION_VALUES = ('none', 'paid', 'in-kind', 'undisclosed')
LINEAGE_INDEPENDENT = ('from_scratch', 'independent_review')


def check(doc):
    """Return {ok, counts_for_external_independent, eligible, reasons}."""
    r = []
    coi = doc.get('coi') or 'undisclosed'
    commission = doc.get('commission')
    lineage = doc.get('implementation_lineage')
    by = doc.get('recomputed_by')
    trail = doc.get('evidence_trail')

    if coi not in COI_VALUES:
        r.append('E-COI-ENUM: %r' % (coi,))
    if commission is not None and commission not in COMMISSION_VALUES:
        r.append('E-COMMISSION-ENUM: %r' % (commission,))
    if not by or not str(by).strip():
        r.append('E-RECOMPUTED-BY-MISSING')
    if doc.get('producer_filled_by'):
        r.append('E-ATTRIBUTION-POLLUTED: producer filled recomputed_by')

    if coi == 'independent':
        if commission is not None and commission != 'none':
            r.append('E-COI-COMMISSION-CONFLICT: independent + commission=%s' % commission)
        if lineage == 'homomorphic':
            r.append('E-HOMOMORPHIC: homomorphic implementation does not count as cross-implementation')
        if lineage not in LINEAGE_INDEPENDENT and lineage != 'from scratch':
            if lineage is None:
                r.append('E-LINEAGE-MISSING')
        if not trail:
            r.append('E-EVIDENCE-TRAIL-MISSING')
        if doc.get('blind_test') is False or doc.get('non_blind_disclosed') is True:
            # Non-blind exposure is not a qualification failure, but must be
            # disclosed and must never be claimed as a blind round.
            if doc.get('claims_blind_test'):
                r.append('E-BLIND-CLAIM-FALSE')
    elif coi in ('owner-endorsed', 'internal', 'undisclosed', 'disputed'):
        if coi == 'disputed' and doc.get('coi_claim') == 'independent':
            r.append('E-COI-DISPUTED: held as non-independent until resolved')

    eligible = (coi == 'independent' and not r)
    return {
        'ok': not any(x.startswith('E-COI-ENUM') or x.startswith('E-COMMISSION-ENUM')
                      or x.startswith('E-ATTRIBUTION') for x in r),
        'counts_for_external_independent': eligible,
        'eligible': eligible,
        'reasons': r,
    }


def self_test():
    base = {
        'coi': 'independent', 'commission': 'none',
        'implementation_lineage': 'from_scratch',
        'recomputed_by': 'Example Recomputer, reference reader 1.0',
        'evidence_trail': 'https://example.org/recompute/output.txt',
    }
    cases = [
        ('baseline independent', base, True),
        ('negative: paid yet independent', dict(base, commission='paid'), False),
        ('negative: homomorphic implementation', dict(base, implementation_lineage='homomorphic'), False),
        ('negative: producer filled attribution', dict(base, producer_filled_by=True), False),
        ('negative: missing attribution', dict(base, recomputed_by=''), False),
        ('negative: missing evidence trail', {k: v for k, v in base.items() if k != 'evidence_trail'}, False),
        ('negative: disputed claim held', dict(base, coi='disputed', coi_claim='independent'), False),
        ('negative: non-blind claimed blind', dict(base, blind_test=False, claims_blind_test=True), False),
        ('owner-endorsed not counted', dict(base, coi='owner-endorsed'), False),
        ('non-blind disclosed still counts', dict(base, blind_test=False), True),
    ]
    passed = 0
    for name, doc, want in cases:
        got = bool(check(doc)['counts_for_external_independent'])
        ok = (got == want)
        passed += ok
        print(('PASS ' if ok else 'FAIL ') + name + ' -> ' + str(got))
    print('%d/%d PASS' % (passed, len(cases)))
    return 0 if passed == len(cases) else 2


def main(argv):
    if '--self-test' in argv:
        return self_test()
    if len(argv) < 2:
        print(json.dumps({'ok': False, 'err': 'usage: coi_check.py <receipt.json> | --self-test'}))
        return 2
    with open(argv[1], 'r', encoding='utf-8') as f:
        doc = json.load(f)
    out = check(doc)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0 if out['ok'] else 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
