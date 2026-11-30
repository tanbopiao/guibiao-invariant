# -*- coding: utf-8 -*-
"""圭表四件套自测：零依赖、零网络、纯标准库。

运行：python -m tests.test_guibiao
"""
import os
import sys
import tempfile
import unittest

from guibiao import (HashLedger, ThinkIdleGuard, is_fake_done,
                     parse_action, verify_products)
from regression.samples import SAMPLES
from regression.watch import main as watch_main


class TestProducts(unittest.TestCase):
    def setUp(self):
        self.ws = tempfile.mkdtemp()

    def test_missing_product_blocked(self):
        task = [{"path": "out.txt", "contains": "1024"}]
        problems = verify_products(task, self.ws)
        self.assertTrue(any("未落盘" in p for p in problems))

    def test_wrong_content_blocked(self):
        with open(os.path.join(self.ws, "out.txt"), "w") as f:
            f.write("没算对")
        task = [{"path": "out.txt", "contains": "1024"}]
        problems = verify_products(task, self.ws)
        self.assertTrue(any("内容不符" in p for p in problems))

    def test_good_product_passes(self):
        with open(os.path.join(self.ws, "out.txt"), "w") as f:
            f.write("结果是 1024")
        task = [{"path": "out.txt", "contains": "1024"}]
        self.assertEqual(verify_products(task, self.ws), [])

    def test_no_specs_zero_impact(self):
        self.assertEqual(verify_products(None, self.ws), [])

    def test_path_escape_rejected(self):
        problems = verify_products([{"path": "../evil.txt"}], self.ws)
        self.assertTrue(any("非法" in p for p in problems))


class TestFakeDone(unittest.TestCase):
    def test_zero_tool_with_fence_is_fake(self):
        self.assertTrue(is_fake_done(False, "```python\nprint(1)\n```"))

    def test_tool_seen_not_fake(self):
        self.assertFalse(is_fake_done(True, "```python\nprint(1)\n```"))

    def test_verbal_summary_not_fake(self):
        self.assertFalse(is_fake_done(False, "任务已口头总结完毕，无代码"))


class TestThinkIdle(unittest.TestCase):
    def test_nudge_once_then_idle(self):
        g = ThinkIdleGuard(nudge_after=2)
        fired = [g.on_think(), g.on_think(), g.on_think()]
        self.assertEqual(fired, [False, True, False])  # 只注入一次
        self.assertTrue(g.is_idle())

    def test_tool_resets(self):
        g = ThinkIdleGuard()
        g.on_think()
        g.on_tool()
        self.assertFalse(g.is_idle())
        self.assertEqual(g.consecutive_thinks, 0)


class TestLedger(unittest.TestCase):
    def test_chain_verifies(self):
        led = HashLedger()
        led.append("a", {"x": 1})
        led.append("b", {"y": 2})
        self.assertTrue(led.verify())
        self.assertEqual(len(led), 2)

    def test_tamper_breaks_chain(self):
        led = HashLedger()
        led.append("a", {"x": 1})
        led.append("b", {"y": 2})
        led._entries[0]["payload"]["x"] = 999  # 静默改写
        self.assertFalse(led.verify())

    def test_file_persistence(self):
        path = os.path.join(tempfile.mkdtemp(), "ledger.jsonl")
        led = HashLedger(path)
        led.append("a", {"x": 1})
        led2 = HashLedger(path)
        self.assertEqual(len(led2), 1)
        self.assertTrue(led2.verify())


class TestParseAction(unittest.TestCase):
    def test_samples_all_green(self):
        # 直接复用回归监测判定，16/16 必须全绿
        for sid, name, text, expect in SAMPLES:
            got = parse_action(text)
            if expect[0] == "tool":
                ok = (isinstance(got, dict) and got.get("action") == "tool"
                      and got.get("tool") == expect[1]
                      and (got.get("args") or {}) == expect[2])
            else:
                ok = (isinstance(got, dict) and got.get("action") == "final")
            self.assertTrue(ok, "%s %s 解析不符" % (sid, name))

    def test_custom_tool_names(self):
        got = parse_action('my_tool("hello")',
                           tool_names=["my_tool"],
                           signatures={"my_tool": ("msg",)})
        self.assertEqual(got, {"action": "tool", "tool": "my_tool",
                               "args": {"msg": "hello"}})


class TestRegressionCLI(unittest.TestCase):
    def test_watch_cli_green(self):
        self.assertEqual(watch_main(), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
