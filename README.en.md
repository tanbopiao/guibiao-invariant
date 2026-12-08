# Gnomon & Invariants (圭表 · guibiao-invariant)

[中文](README.md) | English

> The gnomon stands unmoved; let the shadow change a thousand ways. Measure the moving by the unmoving.

A deterministic acceptance toolkit for the "fake completion" problem in LLM agents. The core stance:

**Never ask what the model said; only verify what it left behind outside the field.**

A large model is an ultra-high-dimensional probability field — apply a constraint in one band and the probability mass drifts into unconstrained bands (block hard pressure and soft pressure leaks; block batch and individual leaks; seal the fake execution and it returns in a new mask). Constraints are band-pass; drift is natural. The only all-band judge is the out-of-field invariant: did the artifact land on disk, does the hash match, can the result be recomputed. Files do not play along with the model.

## The five-piece set

| Piece | Module | Role |
|----|------|------|
| Machine verification of artifacts | `guibiao.products` | Before settling on DONE, item-by-item verifies files landed on disk with expected content; missing or mismatched items are intercepted |
| Fake-completion fallback | `guibiao.fake_done` | Zero tool calls + answer containing a code fence → not judged complete; downgraded and fed back for correction |
| Think-idle detection | `guibiao.think_idle` | Many consecutive steps of thinking without acting → inject correction; budget exhausted with zero tool calls → classified and recorded |
| Hash-chain ledger | `guibiao.ledger` | Append-only SHA-256 bookkeeping; tampering breaks the chain; fully auditable |
| Tolerant action parsing | `guibiao.parse_action` | Fence/balanced-object/fake-action recognition (function-call style + tag style); prefer missing to wrong, downgrade otherwise |

Pure standard library, zero third-party dependencies, Python 3.8+.

## Quick start

```python
from guibiao import verify_products, is_fake_done, HashLedger

# 1) Machine verification of artifacts: the criteria defined artifacts, so verify them on disk
problems = verify_products(
    [{"path": "out.txt", "contains": "1024"}], workspace="./")
if problems:
    print("intercepted:", problems)   # the model claimed completion, but the artifacts fail

# 2) Fake-completion fallback: zero tool calls + answer with a code fence → fake-completion suspect
if is_fake_done(tool_seen=False, answer="```python\nprint(2**10)\n```"):
    print("downgraded: code never really ran; not judged complete")

# 3) Hash-chain ledger: full-trace bookkeeping; tampering breaks the chain
led = HashLedger()
led.append("done", {"task": "t-001", "steps": 4})
assert led.verify()
```

Regression watch (13 field-collected patterns, all-green baseline):

```bash
python -m regression.watch
```

Self-test:

```bash
python -m tests.test_guibiao
```

## Design principles

1. **Prefer missing to wrong**: if the parser cannot recognize, downgrade to final — never produce a wrong mapping;
   unknown signature keys are rejected outright, guarding against parameter injection. Fake actions
   (function-call style / tag style) are only honored in command position (start of text or of a line);
   call-style writing in mid-narration is never mapped (v0.1.1 M-1 fix).
2. **No collateral damage**: zero impact when the criteria define no artifacts; a legitimate verbal summary is not judged a fake completion.
3. **Recomputable**: all judgments are offline, deterministic, zero model calls — the acceptance itself does not depend on the goodwill of the thing being accepted.
4. **Auditable**: full-trace hash-chain bookkeeping; silent rewriting breaks the chain.

## Seed provenance

"Gnomon" (圭表) — the oldest astronomical instrument: a table raised on the ground; let the sun's shadow change a thousand ways, the table does not move by a hair. Measure the moving by the unmoved, the changing by the invariant. This toolkit is that Dao-tradition landing in model governance: model behavior is a fluid field; the acceptance criteria must be staked outside the field.

## License

Dual-licensed: AGPL-3.0 (default) or a commercial license for closed-source use — see [DUAL-LICENSE.md](DUAL-LICENSE.md).

<!-- PORTAL:START (auto portal links, do not remove) -->

---

<p align="center">
  🌐 <a href="https://www.huodouai.com">Huodou Cloud AIOS · Website</a> ｜
  🧩 <a href="https://www.modelscope.cn/profile/zongyuanroot">ModelScope</a> ｜
  🧭 <a href="https://github.com/tanbopiao#从这里开始--start-here">More works · Portal navigation</a>
</p>

<p align="center"><sub>Portal links auto-appended · append-only · Powered by YUANSHU</sub></p>
<!-- PORTAL:END -->
