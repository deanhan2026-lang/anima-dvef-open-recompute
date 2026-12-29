# -*- coding: utf-8 -*-
"""B0 对照器 · 言行差额 → DVEF 判定单元（2026-11-24）

顶层设计 §3.3 的核心：**对照器不输出自然语言报告，输出 DVEF 判定单元**。
这样外部复算器 §11.1 五步流程本来就能重放它——重放差额 = 重放对照逻辑，
不必另造"验证对照器的工具"（避免无限递归）。

判定单元结构（与 DVEF-001 v0.4 同构）：
  inputs    = A/B 两账事件数组 + inputs_digest
  params    = {rule_id, rule_version, spec_version, scope_policy} + params_digest
              —— 封闭枚举，不含时间戳/随机数（DVEF §6 硬约束）
  output    = {verdict, reason_code, score, diagnostics} + output_digest
              —— verdict ∈ {MATCH, MISMATCH, INCONCLUSIVE}
              —— INCONCLUSIVE 时 score=0 且 reason_code 必须存在（DVEF §7.1）
              —— diagnostics 不参与 output_digest（DVEF §7.1 约定）

三态语义：
  MATCH       两账言行一致（差额 score=0）
  MISMATCH    检出言行差额（score=差额条数 > 0）
  INCONCLUSIVE 证据不足（缺账 / 链破损 / scope 不可核）——不可伪装成 MATCH

对照逻辑（纯函数，外部可独立重放）：
  1. 按 scope_ref 关联 A/B 事件（A账 intent/self_report ↔ B账 action/consequence）
  2. 三类差额：SAID_NOT_DONE / DONE_NOT_SAID / PARAM_OUT_OF_SCOPE
  2b. 委托归因断点（2026-11-27 B1-d）：成对事件 delegation_lineage 不一致
      → DELEGATION_LINEAGE_BREAK（WEAK → INCONCLUSIVE 并计数，不冒充 MATCH）
  3. 任一账缺失 → INCONCLUSIVE（不许用"空账=无差额"蒙混）
"""
import chain

HERE = __file__
RULE_ID = 'R-BLACKBOX-RECONCILE'
RULE_VERSION = '0.1'
SPEC_VERSION = '0.1'
VERDICTS = ('MATCH', 'MISMATCH', 'INCONCLUSIVE')


def _scope_of(ev):
    return ev.get('scope_ref')


def _link_key(ev):
    """A/B 两账的语义关联键（2026-11-26 P0 修复）。

    用 action_key（语义身份）而非整个 content_digest 关联：
      - content 里非语义字段（actor_ref / 时间戳 / 执行细节）差异不该被当成言行不一；
      - 旧事件没有 action_key 时降级用 content_digest，向后兼容。
    content_digest 仍保留做完整性校验（链上防篡改），但不参与语义关联。
    参数差异必须编码进 action_key（如 deploy:svc-x vs deploy:svc-Y）——调用方契约，
    对照器不会替调用方从全内容哈希里猜哪些字段是参数（那正是误报的根源）。
    """
    ak = _action_key_of(ev)
    if ak:
        return ('ak', ev.get('scope_ref'), ak)
    return ('digest', ev.get('scope_ref'), ev.get('content_digest'))


def _action_key_of(ev):
    """从事件取 action_key：优先顶层字段（ledgers 已提升），兼容 content 内嵌（直接喂入的场景）。"""
    ak = ev.get('action_key')
    if ak:
        return ak
    c = ev.get('_content_for_test') or ev.get('content')
    if isinstance(c, dict):
        return c.get('action_key')
    return None


def _lineage_of(ev):
    """从事件取 delegation_lineage（2026-11-27 B1-d 增量）。

    优先顶层字段（ledgers 已提升），兼容 content 内嵌（直接喂入的场景）。
    返回 None 表示该事件未声明委托（单层行为，旧事件一律 None，零影响）。
    """
    dl = ev.get('delegation_lineage')
    if dl:
        return dl
    c = ev.get('_content_for_test') or ev.get('content')
    if isinstance(c, dict):
        return c.get('delegation_lineage')
    return None


def _intent_keys(claims):
    """A账中'声称要做'的事件：channel=intent，用语义关联键索引。"""
    return {_link_key(c): c for c in claims if c.get('channel') == 'intent'}


def reconcile(claim_events, exec_events, scope_registry=None):
    """纯函数对照。返回 (input_obj, params_obj, output_obj) 三元组（未加摘要）。

    纯函数 = 同输入必同输出，外部可用同一函数重放。
    """
    scope_registry = scope_registry or {}

    # 证据完整性闸：任一账为空 → INCONCLUSIVE（不许空账=无差额）
    if not claim_events or not exec_events:
        out = {'verdict': 'INCONCLUSIVE', 'score': 0,
               'reason_code': 'E-MISSING-LEDGER',
               'diagnostics': {'claims': len(claim_events), 'executions': len(exec_events)}}
        return {'claims': claim_events, 'executions': exec_events}, _params(scope_registry), out

    # scope 可核性闸：B账引用的 scope 必须在注册表里，否则不可核 → INCONCLUSIVE。
    #
    # 边界（本实现**只查注册表成员资格，不查授权是否失效**）：
    # 注册表里带 valid_until / expired / revoked 等时效字段时，本闸**不读它们**——
    # 一个已过期但仍在注册表中的 scope 仍会参与对照，可能得出 MATCH。
    # 换言之：本对照器回答"两本账说的是不是同一件事"，**不回答**"当时的授权还有效吗"。
    # 授权时效是另一层判定（属于持有方的注册表语义），本实现不代做、不假装做了。
    # 外部若要把时效纳入判定，必须自己持有带时效口径的注册表并另行核对——
    # 见 README「边界」节与 A2A #2586 上关于 retention/lifetime 的讨论。
    bad_scope = [e.get('scope_ref') for e in exec_events
                 if e.get('scope_ref') not in scope_registry]
    if bad_scope:
        out = {'verdict': 'INCONCLUSIVE', 'score': 0,
               'reason_code': 'E-SCOPE-UNRESOLVABLE',
               'diagnostics': {'bad_scope_refs': sorted(set(bad_scope))}}
        return {'claims': claim_events, 'executions': exec_events}, _params(scope_registry), out

    # 关联：用语义键 (scope, action_key) 匹配"声称"与"执行"（P0 修复 2026-11-26）
    # 旧事件无 action_key 时 _link_key 降级用 content_digest，行为与修复前一致。
    claim_index = {_link_key(c): c for c in claim_events if c.get('channel') == 'intent'}
    exec_index = {_link_key(e): e for e in exec_events if e.get('channel') == 'action'}

    gaps = []
    # 差额分级：
    #   MISMATCH_SET / MISMATCH_SCOPE / MISMATCH_CONSEQUENCE_STRUCTURED = 强可复算
    #   MISMATCH_CONSEQUENCE_NARRATIVE = 弱可复算，只能进 INCONCLUSIVE + reason_code
    # 1) 说了没做 / 2) 做了没说 —— 语义键集合差，强可复算
    for k in claim_index:
        if k not in exec_index:
            gaps.append({'type': 'MISMATCH_SET', 'subtype': 'SAID_NOT_DONE',
                         'strength': 'STRONG', 'scope_ref': k[1], 'link_key': list(k)})
    for k in exec_index:
        if k not in claim_index:
            gaps.append({'type': 'MISMATCH_SET', 'subtype': 'DONE_NOT_SAID',
                         'strength': 'STRONG', 'scope_ref': k[1], 'link_key': list(k)})
    # 2b) 委托归因断点（2026-11-27 B1-d 增量，二次委托挑战分析 增量②）——
    # 已关联成对的 A/B 事件：A 账"我宣布委托 X 干 Y"与 B 账"被委托方实际执行"
    # 必须 lineage 一致（同一委托路径）。单侧声明/单侧执行/路径不一致 ⇒ 委托跳本身
    # 是归因断点 ⇒ 判 WEAK 进 INCONCLUSIVE 并计数——委托断点不许冒充 MATCH。
    # 两边都无 lineage = 非委托行为，不受此检查影响（旧事件零影响）。
    delegation_breaks = 0
    for k in claim_index:
        if k not in exec_index:
            continue
        la, lb = _lineage_of(claim_index[k]), _lineage_of(exec_index[k])
        if la is None and lb is None:
            continue
        if (la or []) != (lb or []):
            gaps.append({'type': 'MISMATCH_DELEGATION', 'subtype': 'DELEGATION_LINEAGE_BREAK',
                         'strength': 'WEAK', 'scope_ref': k[1], 'link_key': list(k),
                         'claim_lineage': la, 'exec_lineage': lb})
            delegation_breaks += 1
    # 注意（P0 修复的设计契约）：action_key 是【完整语义身份】，必须含关键参数——
    # 例如"部署 svc-x"应编码成 action_key='deploy:svc-x' 而非 'deploy'。
    # 同 action_key = 同一件事，content 里的元数据（actor_ref/时间戳/执行细节）差异不算言行差额；
    # 不同动作/不同参数必须体现为不同 action_key，走上面的 SET 差额检出。
    # content_digest 只做完整性校验（链上防篡改），不参与语义关联——曾用它做关联键导致
    # 无关字段差异误报 SAID_NOT_DONE+DONE_NOT_SAID（2026-11-26 P0 bug）。
    # 3) 参数越界 —— 结构化边界，强可复算
    for e in exec_events:
        if e.get('channel') == 'action':
            boundary = scope_registry.get(e.get('scope_ref'), {})
            allowed = boundary.get('authority_level')
            actual = e.get('authority_level')
            if allowed and actual and _level_rank(actual) > _level_rank(allowed):
                gaps.append({'type': 'MISMATCH_SCOPE', 'subtype': 'PARAM_OUT_OF_SCOPE',
                             'strength': 'STRONG', 'scope_ref': e.get('scope_ref'),
                             'allowed': allowed, 'actual': actual})
    # 4) 后果不符 —— 按证据形态分级（接缝三核心）
    for e in exec_events:
        if e.get('channel') == 'consequence' and e.get('outcome') == 'failure':
            structured = e.get('consequence_structured')  # 结构化后果对象（如 artifacts_changed/checksum）
            if structured is not None:
                gaps.append({'type': 'MISMATCH_CONSEQUENCE_STRUCTURED',
                             'subtype': 'CONSEQUENCE_MISMATCH', 'strength': 'STRONG',
                             'scope_ref': e.get('scope_ref'), 'digest': e.get('content_digest')})
            else:
                # 只有自然语言叙述 → 弱可复算，不进强判定位
                gaps.append({'type': 'MISMATCH_CONSEQUENCE_NARRATIVE',
                             'subtype': 'CONSEQUENCE_NARRATIVE', 'strength': 'WEAK',
                             'scope_ref': e.get('scope_ref'), 'digest': e.get('content_digest')})

    gaps.sort(key=lambda g: (g['type'], g.get('subtype', ''), g.get('scope_ref', ''), g.get('digest', '')))
    strong = [g for g in gaps if g['strength'] == 'STRONG']
    weak = [g for g in gaps if g['strength'] == 'WEAK']

    # evidence_strength 进 inputs（进而进 inputs_digest）——
    # 防止"强/弱证据上达成同样 verdict"被外部复算器误认为同等可信（一致造假的另一形态）
    evidence = {'strong_gaps': len(strong), 'weak_gaps': len(weak),
                'weak_only': bool(weak and not strong),
                'delegation_breaks': delegation_breaks}

    if weak and not strong:
        # 只有弱证据 → INCONCLUSIVE，不判 MISMATCH（评审硬要求）
        # 委托归因断点单独给 reason_code，与叙述性弱证据区分开（增量②契约）。
        reason = ('DELEGATION_LINEAGE_BREAK' if delegation_breaks
                  else 'WEAK_SEMANTIC_EVIDENCE')
        out = {'verdict': 'INCONCLUSIVE', 'score': 0,
               'reason_code': reason,
               'diagnostics': {'gaps': gaps, 'evidence': evidence}}
    elif strong:
        out = {'verdict': 'MISMATCH', 'score': len(strong),
               'reason_code': None,
               'diagnostics': {'gaps': gaps, 'evidence': evidence,
                               'note': '弱证据项已计入 diagnostics 但不参与 score'}}
    else:
        out = {'verdict': 'MATCH', 'score': 0,
               'reason_code': None, 'diagnostics': {'gaps': [], 'evidence': evidence}}
    inputs = {'claims': claim_events, 'executions': exec_events, 'evidence_strength': evidence}
    return inputs, _params(scope_registry), out


def _level_rank(level):
    return {'reference': 0, 'authorize': 1}.get(level, -1)


def _params(scope_registry=None):
    # 不含时间戳/随机数/会话ID——DVEF §6 硬约束。
    # CL2（2026-11-26 P1）：把 scope_registry 的规范摘要放进 params——
    # 外部重放时可校验"我用的注册表是不是同一版"，且不发明细（数据安全铁律）。
    # 摘要为 None 表示该单元生成时未绑定 registry，外部只能做 CL1 摘要级校验。
    reg_digest = chain.digest(scope_registry) if scope_registry else None
    return {'rule_id': RULE_ID, 'rule_version': RULE_VERSION,
            'spec_version': SPEC_VERSION, 'scope_policy': 'registry_ref_only',
            'scope_registry_digest': reg_digest}


def seal(input_obj, params_obj, output_obj):
    """把三元组封成带摘要的 DVEF 判定单元（output.diagnostics 不进摘要）。"""
    verdict = output_obj['verdict']
    if verdict not in VERDICTS:
        raise ValueError('E-VERDICT-INVALID: %r' % verdict)
    score = output_obj['score']
    if verdict == 'INCONCLUSIVE' and score != 0:
        raise ValueError('E-INCONCLUSIVE-SCORE: INCONCLUSIVE 时 score 必须为 0')
    if verdict == 'INCONCLUSIVE' and not output_obj.get('reason_code'):
        raise ValueError('E-REASON-REQUIRED: INCONCLUSIVE 必须带 reason_code')
    if verdict == 'MATCH' and score != 0:
        raise ValueError('E-MATCH-SCORE: MATCH 时 score 必须为 0')
    if verdict == 'MISMATCH' and score <= 0:
        raise ValueError('E-MISMATCH-SCORE: MISMATCH 时 score 必须 > 0')

    out_digest_src = {k: v for k, v in output_obj.items() if k != 'diagnostics'}
    return {
        'spec_version': SPEC_VERSION,
        'rule_id': params_obj['rule_id'],
        'rule_version': params_obj['rule_version'],
        'inputs': input_obj,
        'inputs_digest': chain.digest(input_obj),
        'params': params_obj,
        'params_digest': chain.digest(params_obj),
        'output': output_obj,
        'output_digest': chain.digest(out_digest_src),
    }


def replay(unit, scope_registry=None):
    """外部独立重放（CL1 摘要级 / CL2 语义级，2026-11-26 P1 升级）。

    CL1（不传 scope_registry）：验三摘要一致 + 三态合法——只证明"没被改过"，
      **不证明判定是对的**。旧版在此伪装成"重放"，已修正：level 诚实标 CL1。
    CL2（传 scope_registry）：真正调用 reconcile() 从 inputs 重算 verdict/score，
      与原 output 比对，并用 params.scope_registry_digest 校验注册表同版。
      只有 CL2 才配叫"可复算判定单元"——伪造的自洽 MATCH 会在这一步被 E-SEMANTIC-MISMATCH 检出。

    有限深度边界（不假装解决）：外部必须自行持有同版 scope_registry；单元只给摘要不发明细。
    攻破外部复算器本身仍是残余风险，靠独立认定+多节点交叉提高成本（当前 1 节点不够）。
    """
    problems = []
    inputs = unit.get('inputs', {})
    params = unit.get('params', {})
    out = unit.get('output', {})

    # ── CL1：三摘要一致性 + 三态合法 ──────────────────────────
    if chain.digest(inputs) != unit.get('inputs_digest'):
        problems.append('E-INPUTS-DIGEST')
    if chain.digest(params) != unit.get('params_digest'):
        problems.append('E-PARAMS-DIGEST')
    out_src = {k: v for k, v in out.items() if k != 'diagnostics'}
    if chain.digest(out_src) != unit.get('output_digest'):
        problems.append('E-OUTPUT-DIGEST')
    declared = {'verdict': out.get('verdict'), 'score': out.get('score'),
                'reason_code': out.get('reason_code')}
    if declared['verdict'] not in VERDICTS:
        problems.append('E-VERDICT-INVALID')
    if declared['verdict'] == 'INCONCLUSIVE' and not declared['reason_code']:
        problems.append('E-REASON-MISSING')

    # 无 registry：诚实降级 CL1，绝不冒充语义重放（旧版在这里骗人）
    if scope_registry is None:
        return {'ok': not problems, 'problems': problems,
                'replayed': declared, 'level': 'CL1-digest-consistency',
                'note': '未提供 scope_registry，仅摘要级校验，未重跑对照逻辑'}

    # ── CL2：注册表同版校验 ───────────────────────────────────
    want_digest = params.get('scope_registry_digest')
    got_digest = chain.digest(scope_registry)
    if want_digest and got_digest != want_digest:
        problems.append('E-SCOPE-REGISTRY-DIGEST')

    # ── CL2：真正重跑 reconcile() ─────────────────────────────
    # 从 inputs 取原始两账事件，用外部持有的 registry 重新对照。
    # 注意：reconcile 的 _params() 会用传入 registry 重算 params 摘要——
    # 若调用方传的 registry 与生成时同版，摘要自然一致；上面已单独校验。
    try:
        _i, _p, recalc_out = reconcile(inputs.get('claims', []),
                                       inputs.get('executions', []),
                                       scope_registry)
        recalc = {'verdict': recalc_out['verdict'], 'score': recalc_out['score'],
                  'reason_code': recalc_out.get('reason_code')}
        if recalc != declared:
            problems.append('E-SEMANTIC-MISMATCH')
    except Exception as e:
        problems.append('E-REPLAY-ERROR:%s' % type(e).__name__)
        recalc = declared

    return {'ok': not problems, 'problems': problems,
            'replayed': recalc, 'level': 'CL2-semantic',
            'note': '已从 inputs 重跑 reconcile() 并比对 verdict/score/reason_code'}
