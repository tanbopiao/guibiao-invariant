# -*- coding: utf-8 -*-
"""圭表 · 场外不变量验收工具集（guibiao-invariant）

立表不移，任影千变。针对 LLM 智能体「假完成」问题的确定性验收件：
不问模型说了什么，只验它在场外留下了什么。

四件套：
  products   产物机验——收束 DONE 前逐项核验文件落盘与内容特征
  fake_done  假完成兜底——零工具调用且答复含代码围栏，不判完成
  think_idle 思考空转检测——连续多步只思考不动手，纠偏回喂
  ledger     哈希链台账——append-only SHA-256 记账，篡改即断链
  parse_action 宽容动作解析——围栏/平衡对象/伪动作识别/宁漏勿错降级

纯标准库，零第三方依赖。Apache-2.0。
"""

__version__ = "0.1.1"

from .products import verify_products
from .fake_done import is_fake_done, FAKE_DONE_MSG
from .think_idle import ThinkIdleGuard
from .ledger import HashLedger
from .parse_action import parse_action, TOOL_SIGNATURES

__all__ = [
    "verify_products", "is_fake_done", "FAKE_DONE_MSG",
    "ThinkIdleGuard", "HashLedger", "parse_action", "TOOL_SIGNATURES",
]
