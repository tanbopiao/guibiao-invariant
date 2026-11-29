# -*- coding: utf-8 -*-
"""思考空转检测（圭表第三件）：连续多步只思考不动手，纠偏回喂。

模型连续多步 think（出声不动手）是空转前兆。策略：
  - 连续 THINK_IDLE_NUDGE 步不动手 → 注入纠偏话术（每任务一次，零成本）；
  - 步数耗尽且全程零工具 → 定性「思考空转」，入台账供事后归因。
"""

THINK_IDLE_NUDGE = 2

THINK_IDLE_MSG = (
    "纠偏：你已连续多步仅思考、未调用任何工具。"
    "执行任务必须通过工具动作（JSON）真实完成；"
    "如确实无法完成，请在 final 中如实说明，"
    "不得用代码块或伪代码代替执行。"
)


class ThinkIdleGuard(object):
    """连续 think 计数与纠偏注入。与主循环配合使用：

        guard = ThinkIdleGuard()
        # tool 分支： guard.on_tool()
        # think 分支：if guard.on_think(): messages.append(纠偏话术)
        # 循环结束：if guard.is_idle(): 定性思考空转入台账
    """

    def __init__(self, nudge_after=THINK_IDLE_NUDGE):
        self.nudge_after = nudge_after
        self.tool_seen = False
        self.consecutive_thinks = 0
        self.nudged = False

    def on_tool(self):
        """工具真实调用：清零计数。"""
        self.tool_seen = True
        self.consecutive_thinks = 0

    def on_think(self):
        """think 步：计数并判断是否注入纠偏（只注入一次）。"""
        self.consecutive_thinks += 1
        if (self.consecutive_thinks >= self.nudge_after
                and not self.nudged and not self.tool_seen):
            self.nudged = True
            return True
        return False

    def is_idle(self):
        """步数耗尽后判定：全程零工具＝思考空转。"""
        return not self.tool_seen
