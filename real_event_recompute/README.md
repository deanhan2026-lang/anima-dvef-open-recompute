# DVEF 真实事件单元 · 离线复算工作包（2026-12-25）

> 状态：**本地工作包，尚未推送公开仓**。目标是把三起真实事故的判定单元压成「30 分钟零依赖离线可跑 + 机器可读回执」，让 `anima-dvef-open-recompute` 的常驻 issue #1 拿得出真东西。
> 规范口径：`DVEF-001 v0.4`（判分器完整性 + `pass^k` 的 v0.5 变更提议见本仓 `V0.5_CHANGE_PROPOSAL.md`）。

## 一、这是什么，不是什么

**是**：三起真实事故（自家监控四条腿）的正式 DVEF-001 v0.4 判定单元 + 判分器字节快照 + 判据 pin + 纯标准库离线自检器 + 回执模板映射。下载后完全离线可跑，不需要 pip、不需要我方代码库、不需要申请 key。

**不是**：`verify_bundle_stdlib.py` 由判定产出方编写，`implementation_lineage=homomorphic`、`coi=internal`，**只验证本包的格式/摘要/签名/清单自洽与反向判别力，不计入 H1 或独立外部复算**。真正的外部复算必须按 `INDEPENDENT_IMPLEMENTATION.md` 从规范自己实现（路径 A）或挑判据的错（路径 C，价值最高）。

## 二、包内文件

| 文件 | 作用 |
|---|---|
| `cases/INC-20261216.dvef.json` | `INCONCLUSIVE` / `IN-DATA-MISSING`：rc=124 独立机制证据账缺失 |
| `cases/INC-20261220.dvef.json` | `FAIL` / 4：蓝屏后 SYSTEM 身份接管 loop |
| `cases/INC-20261222.dvef.json` | `FAIL` / 8：一条根因打断四条腿、两条报成功、看门狗 P1 永久静默 |
| `cases/expected.json` | 三起期望 verdict/score/reason_code + 可回源事实锚（diagnostics） |
| `judge_manifest.json` | 判分器四文件 sha256 清单（`anima-judge-manifest/v1`） |
| `judge_files_sha256.json` | 判分器四文件字节快照，供**离线**对拍，不依赖我方目录 |
| `monitor_criteria_pin.json` | 8 个监控判据/判分器文件 pin（`monitor-criteria-pin/v1`） |
| `verify_bundle_stdlib.py` | 纯标准库单文件自检器（内联 RFC 8032 Ed25519 验签，含 `--reverse`） |
| `receipt_selfcheck.json` | 同构自检回执样例（`counts_for_h1: false`） |
| `bundle_manifest.json` | 整包 sha256 清单 + `files_digest`（覆盖 9 个静态文件，排除自身与可变的 `receipt_selfcheck.json`） |

三起单元的 `diagnostics` 不进 `output_digest`（DVEF §7.1），只承载可回源的事实锚；判定依据是 `inputs` 中的 A/B 两账差额，不是自然语言叙述。

## 三、30 分钟离线路径

```bash
# 0) 先核包完整性（任何一项不匹配就停）
python3 verify_bundle_stdlib.py --reverse
# 期望：三起 format=OK、judge_snapshot=True、judge_manifest_consistent=True、
#       bundle_manifest=True、reverse 8/8 detected、SELF-CHECK: ALL PASS

# 1) 路径 A：按 DVEF-001 规范自己写复算器（不要先读我们的 verify_stdlib.py）
#    - §5 规范化（UTF-16 码元键序、禁浮点）、§6 三摘要、§7 判定语义、
#      §8 Ed25519 验签 + message_sha256、§11.2 差异分类五值
#    - 对三起 cases/*.dvef.json 从 inputs 重跑语义对照，与 expected.json 比对
#    - 把 expected 改坏，你的复算器必须失败（反向测试是硬要求）

# 2) 路径 C（价值最高）：挑判据的错
#    - 例如 A/B 账 action_key 编码是否足以表达「应然 vs 实然」、缺账判 INCONCLUSIVE
#      是否合理、diagnostics 放在摘要外是否削弱可复算性
#    - 找到 D-SPEC / D-TAMPER 差异，公开报，先讨论后改
```

## 四、投递独立复算回执

到 `https://github.com/deanhan2026-lang/anima-dvef-open-recompute/issues/1` 发帖，按 `RECEIPT_TEMPLATE.md` 填写：

- `recomputed_by` **由你填写**，维护方承诺不事后修改；
- `implementation_lineage`：是否 import/复制我方任何代码（答「是」→ 同构，只记 CL1、不计 H1）；
- `coi`：`independent` / `owner-endorsed` / `internal` / `undisclosed`（不填按 internal）；
- `diff_class`：`D-NONE` / `D-ENV` / `D-SPEC` / `D-IMPL` / `D-TAMPER`；
- 贴完整输出与 `--reverse` 反向测试结果，不要只写结论。

## 五、诚实边界

- 这是**自家事故自己判**的真实链路证据，属「归因 0→1」，**不计 external**，本包为同构自检，不计入独立外部复算；外部复算口径见公开仓 INDEPENDENT_IMPLEMENTATION.md 与 RECEIPT_TEMPLATE.md。
- 判分器清单未签名，防误改不防合谋改；它只覆盖判分器四文件，工作包适配层的输入构造不在清单内，复算者须从 `inputs` 与事实锚独立核对输入真实性。
- `pass^k` 对确定性判分器是恒等检查（本包自检 `k=1`；内部 `test_monitor_units.py` 已做 `pass^5=1.0` k=5 逐字节一致）。
