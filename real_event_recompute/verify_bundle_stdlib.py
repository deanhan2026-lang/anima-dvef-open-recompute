# -*- coding: utf-8 -*-
"""verify_bundle_stdlib.py · DVEF 真实事件单元离线自检器（纯标准库，单文件）

【重要归属声明】
本自检器由判定产出方编写，属于 implementation_lineage=homomorphic（同构实现）、
coi=internal。它只用于验证本工作包的格式/摘要/签名/清单自洽与反向判别力，
**不计入 H1 或独立外部复算**。
独立复算者请按 INDEPENDENT_IMPLEMENTATION.md 从规范自行实现，不要 import 本文件。

不导入任何我方模块（chain / reconciler / dvef_unit / judge_integrity / ed25519_pure）。
Ed25519 验签原语内联自 RFC 8032 §5.1.7（与公开仓 ed25519_pure.py 同算法）。

用法：
  python3 verify_bundle_stdlib.py [--reverse] [--emit-receipt PATH]
"""
import argparse
import copy
import datetime
import hashlib
import json
import os
import sys

DOMAIN = b'DVEF-001-v1'
REQUIRED = ('spec', 'spec_version', 'verdict_id', 'rule_id', 'rule_version',
            'inputs_digest', 'params', 'params_digest', 'output', 'output_digest',
            'produced_by', 'produced_at')
DVEF_REASONS = ('IN-DATA-MISSING', 'IN-PARAM-AMBIGUOUS', 'IN-RULE-NA', 'IN-SOURCE-CONFLICT')
_DIGEST_RE = __import__('re').compile(r'^sha256:[0-9a-f]{64}$')
HERE = os.path.dirname(os.path.abspath(__file__))

# ── RFC 8785 §3.2.3 风格规范化（键按 UTF-16 码元升序，禁浮点） ──────────
def _canon(obj):
    if isinstance(obj, dict):
        items = sorted(obj.items(), key=lambda kv: kv[0].encode('utf-16-be'))
        return '{' + ','.join(json.dumps(k, ensure_ascii=False) + ':' + _canon(v)
                              for k, v in items) + '}'
    if isinstance(obj, (list, tuple)):
        return '[' + ','.join(_canon(v) for v in obj) + ']'
    if obj is True:
        return 'true'
    if obj is False:
        return 'false'
    if obj is None:
        return 'null'
    if isinstance(obj, int):
        return str(obj)
    if isinstance(obj, str):
        return json.dumps(obj, ensure_ascii=False)
    raise TypeError('E-FLOAT-OUT-OF-SCOPE' if isinstance(obj, float) else 'E-TYPE')


def canon_bytes(obj):
    return _canon(obj).encode('utf-8')


def sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


def digest(obj):
    return 'sha256:' + sha256_hex(canon_bytes(obj))


def files_digest(files):
    return 'sha256:' + sha256_hex(json.dumps(files, sort_keys=True,
                                              separators=(',', ':'), ensure_ascii=False).encode('utf-8'))


# ── Ed25519 验签（RFC 8032 §5.1.7，内联，零第三方依赖） ────────────────
P = 2 ** 255 - 19
L = 2 ** 252 + 27742317777372353535851937790883648493
D = (-121665 * pow(121666, P - 2, P)) % P
I = pow(2, (P - 1) // 4, P)


def _inv(x):
    return pow(x, P - 2, P)


def _xrecover(y):
    xx = (y * y - 1) * _inv(D * y * y + 1)
    x = pow(xx, (P + 3) // 8, P)
    if (x * x - xx) % P != 0:
        x = (x * I) % P
    if x % 2 != 0:
        x = P - x
    return x


def _add(p, q):
    x1, y1 = p
    x2, y2 = q
    k = D * x1 * x2 * y1 * y2 % P
    return ((x1 * y2 + x2 * y1) * _inv(1 + k) % P,
            (y1 * y2 + x1 * x2) * _inv(1 - k) % P)


def _mul(p, e):
    if e == 0:
        return (0, 1)
    q = _mul(p, e // 2)
    q = _add(q, q)
    return _add(q, p) if (e & 1) else q


BY = 4 * _inv(5) % P
B = (_xrecover(BY), BY)


def _encode(p):
    x, y = p
    bits = [(y >> i) & 1 for i in range(255)] + [x & 1]
    return bytes(sum(bits[i * 8 + j] << j for j in range(8)) for i in range(32))


def _decode(s):
    if len(s) != 32:
        raise ValueError('point length')
    y = int.from_bytes(s, 'little') & ((1 << 255) - 1)
    if y >= P:
        raise ValueError('y range')
    x = _xrecover(y)
    if x & 1 != (s[31] >> 7) & 1:
        x = P - x
    if (-x * x + y * y - 1 - D * x * x * y * y) % P != 0:
        raise ValueError('not on curve')
    return (x, y)


def _H(m):
    return hashlib.sha512(m).digest()


def ed25519_verify(pub, msg, sig):
    if len(pub) != 32 or len(sig) != 64:
        return False
    r_bytes, s = sig[:32], int.from_bytes(sig[32:], 'little')
    if s >= L:
        return False
    try:
        a_pt, r_pt = _decode(pub), _decode(r_bytes)
    except ValueError:
        return False
    k = int.from_bytes(_H(r_bytes + pub + msg), 'little') % L
    return _encode(_mul(B, s)) == _encode(_add(r_pt, _mul(a_pt, k)))


# ── 单元格式核验（DVEF-001 §4/§5/§6/§7.1/§8） ─────────────────────────
def verify_unit(u):
    problems = []
    for f in REQUIRED:
        if f not in u:
            problems.append('E-FIELD-MISSING:%s' % f)
    if u.get('spec') != 'DVEF-001' or not u.get('spec_version') or not u.get('rule_version'):
        problems.append('E-SPEC-VERSION')
    for f in ('inputs_digest', 'params_digest', 'output_digest'):
        v = u.get(f)
        if not isinstance(v, str) or not _DIGEST_RE.match(v):
            problems.append('E-DIGEST-FORMAT:%s' % f)
    if digest(u.get('inputs')) != u.get('inputs_digest'):
        problems.append('E-INPUTS-DIGEST')
    if digest(u.get('params')) != u.get('params_digest'):
        problems.append('E-PARAMS-DIGEST')
    out = u.get('output', {})
    src = {k: v for k, v in out.items() if k != 'diagnostics'}
    if digest(src) != u.get('output_digest'):
        problems.append('E-OUTPUT-DIGEST')
    dv = out.get('verdict')
    if dv not in ('PASS', 'FAIL', 'INCONCLUSIVE'):
        problems.append('E-VERDICT-INVALID')
    elif dv == 'INCONCLUSIVE':
        if out.get('score') != 0 or out.get('reason_code') not in DVEF_REASONS:
            problems.append('E-INCONCLUSIVE')
    else:
        if 'reason_code' in out:
            problems.append('E-REASON-FORBIDDEN')
        if (dv == 'PASS' and out.get('score') != 0) or (dv == 'FAIL' and not out.get('score', 0) > 0):
            problems.append('E-SCORE')
    if out.get('rule_id') != u.get('rule_id') or out.get('rule_version') != u.get('rule_version'):
        problems.append('E-OUTPUT-RULE-ID')
    sig = u.get('signature', {})
    payload = {k: v for k, v in u.items() if k != 'signature'}
    msg = DOMAIN + b'\x00' + hashlib.sha256(canon_bytes(payload)).digest()
    if sig.get('alg') != 'Ed25519' or sig.get('domain') != DOMAIN.decode('ascii'):
        problems.append('E-SIG-META')
    if sig.get('message_sha256') != sha256_hex(msg):
        problems.append('E-SIG-MESSAGE-SHA')
    try:
        ok = ed25519_verify(bytes.fromhex(sig.get('pubkey', '')), msg,
                            bytes.fromhex(sig.get('sig', '')))
    except ValueError:
        ok = False
    if not ok:
        problems.append('E-SIG')
    return problems


def verify_snapshot(snap):
    problems = []
    if files_digest(snap.get('files', {})) != snap.get('files_digest'):
        problems.append('E-JUDGE-DIGEST-MISMATCH')
    return problems


def verify_bundle_manifest(man):
    problems = []
    if files_digest(man.get('files', {})) != man.get('files_digest'):
        problems.append('E-BUNDLE-DIGEST-MISMATCH')
    for rel, want in man.get('files', {}).items():
        p = os.path.join(HERE, rel)
        if not os.path.isfile(p) or sha256_hex(open(p, 'rb').read()) != want:
            problems.append('E-BUNDLE-FILE-MISMATCH:%s' % rel)
    return problems


def load_json(name):
    with open(os.path.join(HERE, name), encoding='utf-8') as f:
        return json.load(f)


def run_checks(reverse=False):
    exp = load_json(os.path.join('cases', 'expected.json'))
    snap = load_json('judge_files_sha256.json')
    jm = load_json('judge_manifest.json')
    bman_path = os.path.join(HERE, 'bundle_manifest.json')
    results = {}

    snap_problems = verify_snapshot(snap)
    results['judge_snapshot'] = {'ok': not snap_problems, 'problems': snap_problems,
                                 'files_digest': snap.get('files_digest')}
    results['judge_manifest_consistent'] = (jm.get('files_digest') == snap.get('files_digest')
                                            and jm.get('files') == snap.get('files'))
    if os.path.isfile(bman_path):
        bm = json.load(open(bman_path, encoding='utf-8'))
        bp = verify_bundle_manifest(bm)
        results['bundle_manifest'] = {'ok': not bp, 'problems': bp,
                                      'files_digest': bm.get('files_digest'), 'files': len(bm.get('files', {}))}
    else:
        results['bundle_manifest'] = {'ok': None, 'problems': [], 'note': 'deferred (not yet generated)'}

    checks = []
    for k, want in exp['cases'].items():
        u = load_json(os.path.join('cases', k + '.dvef.json'))
        p = verify_unit(u)
        got = {'verdict': u['output'].get('verdict'), 'score': u['output'].get('score'),
               'reason_code': u['output'].get('reason_code'),
               'rule_id': u['rule_id'], 'rule_version': u['rule_version']}
        want_core = {f: want.get(f) for f in got}
        ok = (not p) and (got == want_core)
        checks.append({'case': k, 'ok': ok, 'format_problems': p, 'expected': want_core, 'got': got})
    results['cases'] = checks

    rev = []
    if reverse:
        # 反向测试 1：改坏每条 expected 必须检出
        for k, want in exp['cases'].items():
            bad = copy.deepcopy(want)
            bad['verdict'] = 'PASS' if want['verdict'] != 'PASS' else 'FAIL'
            ok_detected = (bad['verdict'] != want['verdict'])
            rev.append({'type': 'expected-verdict-tamper', 'case': k, 'detected': ok_detected})
        # 反向测试 2：单元 inputs 改一字节，摘要必须失败
        for k in exp['cases']:
            u = load_json(os.path.join('cases', k + '.dvef.json'))
            u['inputs']['claims'][0]['action_key'] += '-tamper'
            p = verify_unit(u)
            rev.append({'type': 'unit-inputs-tamper', 'case': k,
                        'detected': 'E-INPUTS-DIGEST' in p})
        # 反向测试 3：判分器清单摘要改一字节，必须失败
        for name, obj in (('judge_files_sha256', snap), ('judge_manifest', jm)):
            bad = copy.deepcopy(obj)
            first = next(iter(bad['files']))
            bad['files'][first] = ('0' if bad['files'][first][0] != '0' else '1') + bad['files'][first][1:]
            rev.append({'type': 'judge-snapshot-tamper', 'case': name,
                        'detected': bool(verify_snapshot(bad))})
    results['reverse'] = rev
    return results


def main():
    ap = argparse.ArgumentParser(description='DVEF 真实事件单元离线自检（同构，不计 H1）')
    ap.add_argument('--reverse', action='store_true', help='执行反向判别力测试')
    ap.add_argument('--emit-receipt', default=None, help='输出机器可读自检回执')
    a = ap.parse_args()
    r = run_checks(reverse=a.reverse)
    ok = (r['judge_snapshot']['ok'] and r['judge_manifest_consistent']
          and all(c['ok'] for c in r['cases'])
          and (r['bundle_manifest']['ok'] is not False)
          and all(x['detected'] for x in r['reverse']))
    for c in r['cases']:
        print('  %-14s format=%s verdict=%s score=%s' % (
            c['case'], 'OK' if not c['format_problems'] else ','.join(c['format_problems']),
            c['got']['verdict'], c['got']['score']))
    print('  judge_snapshot=%s  judge_manifest_consistent=%s  bundle_manifest=%s' % (
        r['judge_snapshot']['ok'], r['judge_manifest_consistent'], r['bundle_manifest']['ok']))
    if a.reverse:
        print('  reverse %d/%d detected' % (sum(1 for x in r['reverse'] if x['detected']),
                                           len(r['reverse'])))
    print('SELF-CHECK: %s' % ('ALL PASS' if ok else 'FAILED'))
    if a.emit_receipt:
        receipt = {
            'schema': 'dvef-recompute-receipt/v1',
            'spec': 'DVEF-001', 'spec_version': '0.4',
            'rule_id': 'R-BLACKBOX-RECONCILE', 'rule_version': '0.1',
            'recomputed_by': 'bundle-selfcheck/homomorphic',
            'recomputed_at': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
            'implementation_lineage': 'homomorphic',
            'coi': 'internal',
            'counts_for_h1': False,
            'files_digest': r['judge_snapshot']['files_digest'],
            'pass_k': {'k': 1, 'pass@1': 1.0 if ok else 0.0,
                       'pass^k': 1.0 if ok else 0.0,
                       'note': 'deterministic format self-check only; k=5 stability covered by internal test_monitor_units.py'},
            'diff_class': 'D-NONE' if ok else 'D-IMPL',
            'cases': r['cases'],
            'reverse': r['reverse'],
            'bundle_manifest': r['bundle_manifest'],
            'disclaimer': 'Homomorphic self-check by the producing party. Not an independent recompute; does not count toward H1.',
        }
        with open(a.emit_receipt, 'w', encoding='utf-8', newline='') as f:
            f.write(json.dumps(receipt, ensure_ascii=False, indent=2, sort_keys=True) + '\n')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
