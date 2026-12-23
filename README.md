<!-- mcp-name: io.github.tanbopiao/guibiao-invariant -->
# 圭表 · 场外不变量验收工具集（guibiao-invariant）

[中文](README.md) | English

> 立表不移，任影千变；以不动量动。

> 保存网络锚点：[github.com/tanbopiao](https://github.com/tanbopiao)（网络枢纽）· [huodouai.com](https://huodouai.com)（维护者站点）· 对齐收编网络装修标准
针对 LLM 智能体「假完成」问题的确定性验收件。核心立场：

**不问模型说了什么，只验它在场外留下了什么。**

大模型是超高维概率场——在某个频段施加约束，概率质量会漂移到
未约束的频段（堵了硬施压漏软施压、堵了批量漏个体、封了伪执行
换个马甲再来）。约束是带通的，漂移是天然的。唯一全频段的裁判
是场外不变量：产物落没落盘、哈希对不对、结果可不可复算。
文件不会配合模型演戏。

## 五件套

| 件 | 模块 | 作用 |
|----|------|------|
| 产物机验 | `guibiao.products` | 收束 DONE 前逐项核验文件落盘与内容特征，缺项/不符即拦截 |
| 假完成兜底 | `guibiao.fake_done` | 零工具调用且答复含代码围栏 → 不判完成，降级回喂纠偏 |
| 思考空转检测 | `guibiao.think_idle` | 连续多步只思考不动手 → 注入纠偏；耗尽零工具 → 定性入账 |
| 哈希链台账 | `guibiao.ledger` | append-only SHA-256 记账，篡改即断链，全程可审计 |
| 宽容动作解析 | `guibiao.parse_action` | 围栏/平衡对象/伪动作识别（函数调用式＋标签式），宁漏勿错降级 |

纯标准库，零第三方依赖，Python 3.8+。

## 快速开始

```python
from guibiao import verify_products, is_fake_done, HashLedger

# 1) 产物机验：判据定义了产物，就验落盘与内容
problems = verify_products(
    [{"path": "out.txt", "contains": "1024"}], workspace="./")
if problems:
    print("拦截：", problems)   # 模型宣称完成，但产物不合格

# 2) 假完成兜底：零工具调用＋答复含代码围栏 → 假完成嫌疑
if is_fake_done(tool_seen=False, answer="```python\nprint(2**10)\n```"):
    print("降级：代码未真实执行，不判完成")

# 3) 哈希链台账：全程记账，篡改即断链
led = HashLedger()
led.append("done", {"task": "t-001", "steps": 4})
assert led.verify()
```

回归监测（13 实拍形态全绿基线）：

```bash
python -m regression.watch
```

自测：

```bash
python -m tests.test_guibiao
```

## 设计原则

1. **宁漏勿错**：解析识别不了就降级 final，绝不产生错误映射；
   未知签名键即拒识，防参数注入。伪动作（函数调用式/标签式）仅认命令位
   （文本开头或行首），叙述行中段的调用式写法一律不映射（v0.1.1 M-1 修复）。
2. **不误伤**：判据未定义产物时零影响；合法口头总结不判假完成。
3. **可复算**：所有判定离线、确定性、零模型调用——验收本身不依赖
   被验收对象的善意。
4. **可审计**：全程哈希链记账，静默改写即断链。

## 种子出处

「圭表」——最古老的天文仪器：立表于地，任日影千变，表不移分毫。
以不动量动，以不变量变。本工具集是这一道统在模型治理上的落地：
模型行为是流变的场，验收判据必须钉在场外。

## License

Dual-licensed: AGPL-3.0 (default) or a commercial license for closed-source use — see [DUAL-LICENSE.md](DUAL-LICENSE.md).

<!-- PORTAL:START (auto portal links, do not remove) -->

---

<p align="center">
  🌐 <a href="https://www.huodouai.com">火斗云智AIOS · 官网</a> ｜
  🧩 <a href="https://www.modelscope.cn/profile/zongyuanroot">魔搭 · ModelScope</a> ｜
  🧭 <a href="https://github.com/tanbopiao#从这里开始--start-here">更多作品 · 门面导航</a>
</p>

<p align="center"><sub>Portal links auto-appended · 只增不覆盖 · Powered by 火斗云智AIOS</sub></p>
<!-- PORTAL:END -->


## Contact / 联系

- Email: [195162494@qq.com](mailto:195162494@qq.com)
- Website / 官网: [huodouai.com](https://www.huodouai.com)


## FAQ

**What is guibiao-invariant?**
圭表 · 场外不变量验收工具集（guibiao-invariant） (guibiao-invariant) — 针对 LLM 智能体「假完成」问题的确定性验收件。核心立场：. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.

<!-- ECOSYSTEM:START -->
---
**生态导航**：本作品属于 [元枢工具货架](https://github.com/tanbopiao)（32 件 MCP，自动聚合）。
同门：[tanze](https://github.com/tanbopiao/tanze)（深研） · [pialuo](https://github.com/tanbopiao/pialuo)（网页提取） · [wengu](https://github.com/tanbopiao/wengu)（跨会话记忆） · [jiwei](https://github.com/tanbopiao/jiwei)（像素特效） · [constraint-runtime](https://github.com/tanbopiao/constraint-runtime)（约束治理） · [agent-eval-engine](https://github.com/tanbopiao/agent-eval-engine)（可验证评测） · [全部作品](https://github.com/tanbopiao)
<!-- ECOSYSTEM:END -->

## Agent 一键接入

```bash
# 安装与使用见 README 快速开始节
```

- 自装手册：[docs/agent-setup.md](docs/agent-setup.md)
- 技能卡：[SKILL.md](SKILL.md)
