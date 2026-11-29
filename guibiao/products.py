# -*- coding: utf-8 -*-
"""产物机验（圭表第一件）：收束 DONE 前逐项核验文件落盘与内容特征。

模型宣称完成不算完成——判据定义了产物（products），就逐项核验：
文件存在于工作区，且（可选）内容含指定特征。缺项/不符即拦截。
判据未定义 products 时零影响（不误伤口头总结类任务）。

specs 每项 = {"path": 相对路径, "contains": 可选内容特征}
返回缺失/不符清单（空清单＝全部通过）。
"""
import os


def verify_products(specs, workspace, safe_path=None):
    """核验产物判据。safe_path 可注入路径安全策略（默认拒绝越界路径）。

    返回 problems 列表；空列表＝全部通过。
    """
    problems = []
    for k, spec in enumerate(specs or []):
        rel = str(spec.get("path", ""))
        try:
            p = resolve_path(workspace, rel, safe_path)
        except ValueError as exc:
            problems.append("判据#%d：%s" % (k + 1, exc))
            continue
        if not os.path.isfile(p):
            problems.append("产物未落盘：%s" % rel)
            continue
        needle = spec.get("contains")
        if needle is not None:
            with open(p, "r", encoding="utf-8", errors="replace") as f:
                body = f.read()
            if str(needle) not in body:
                problems.append("产物内容不符：%s（缺少指定特征）" % rel)
    return problems


def resolve_path(workspace, rel, safe_path=None):
    """默认路径安全策略：拒绝绝对路径与越界（..）路径。"""
    if safe_path is not None:
        return safe_path(workspace, rel)
    rel = str(rel).strip()
    if not rel or os.path.isabs(rel) or ".." in rel.split(os.sep):
        raise ValueError("非法产物路径：%s" % rel)
    return os.path.join(workspace, rel)
