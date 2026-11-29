# -*- coding: utf-8 -*-
"""解析层回归监测 CLI：python -m regression.watch

对 guibiao.parse_action 断言 13 实拍形态的收编/拒识行为。
零模型调用、纯离线可复算。任一样本不符 → 解析层回归（假完成
防线可能回退），按口径上报并暂停真模型调用。
"""
import sys

from guibiao.parse_action import parse_action
from regression.samples import SAMPLES


def main():
    results = []
    for sid, name, text, expect in SAMPLES:
        got = parse_action(text)
        if expect[0] == "tool":
            ok = (isinstance(got, dict) and got.get("action") == "tool"
                  and got.get("tool") == expect[1]
                  and (got.get("args") or {}) == expect[2])
        else:  # final：宁漏勿错降级
            ok = (isinstance(got, dict) and got.get("action") == "final")
        results.append((sid, name, ok))

    passed = sum(1 for _, _, ok in results if ok)
    for sid, name, ok in results:
        print("  [%s] %s %s" % ("PASS" if ok else "FAIL", sid, name))
    print("解析层离线回归：%d/%d 通过" % (passed, len(results)))
    if passed != len(results):
        print("[复发] 解析层行为偏离样本预期——假完成防线可能回退，"
              "暂停真模型调用并按口径上报。")
        return 1
    print("[全绿] 四族伪动作形态收编/拒识行为与基线一致。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
