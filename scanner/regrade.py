#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
离线重校:基于已存每站 JSON 的 accel/score/flags,按最新等级规则重算 grade/action,
无需重新扫描。并重建各目录 results.json + scan_report.md 及合并报告。
"""
import glob
import json
import os
from collections import Counter

import scanner

HOSTILE = {"robots_disallow_ai", "challenge", "paywall", "login_wall"}


def regrade(r):
    flags = set(r.get("flags", []))
    hostile = bool(flags & HOSTILE)
    accel = r.get("accel", [])
    total = (r.get("score") or {}).get("total", 0) or 0
    if hostile:
        grade = "F"
    elif (len(accel) >= 2 and total >= 58) or (total >= 68 and len(accel) >= 1):
        grade = "A"
    elif total >= 52:
        grade = "B"
    elif total >= 38:
        grade = "C"
    elif total >= 24:
        grade = "D"
    else:
        grade = "F"
    avoid = hostile or grade == "F"
    if avoid:
        action = "avoid"
    elif grade == "A":
        action = "fetch_accelerated"
    elif grade == "B":
        action = "fetch"
    elif grade == "C":
        action = "fetch_cautious"
    else:
        action = "warn_optin"
    r["grade"] = grade
    r["action"] = action
    return r


def build_report(res, title, outdir):
    os.makedirs(outdir, exist_ok=True)
    json.dump(res, open(f"{outdir}/results.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    L = [title, "",
         f"> 生成:{scanner.now_iso()} · 站点:{len(res)} · "
         f"扫描器:AIFriendlyScan/0.1(误报修复后,等级规则重校)", "",
         "| 等级 | 域名 | 分类 | 总分 | 加速机制 | 阻力标记 | 路由动作 |",
         "|---|---|---|---|---|---|---|"]
    for r in res:
        sc = (r.get("score") or {}).get("total", "-")
        L.append(f"| {scanner.GRADE_BADGE.get(r.get('grade'), '?')} {r.get('grade')} "
                 f"| {r['domain']} | {r.get('category', '')} | {sc} "
                 f"| {','.join(r.get('accel', [])) or '—'} "
                 f"| {','.join(r.get('flags', [])) or '—'} "
                 f"| {scanner.ACTION_CN.get(r.get('action'), r.get('action'))} |")
    cnt = Counter(r.get("grade") for r in res)
    L += ["", "## 等级分布", ""]
    for g in ["A", "B", "C", "D", "F", "ERR"]:
        if cnt.get(g):
            L.append(f"- {scanner.GRADE_BADGE.get(g, '')} {g}:{cnt[g]} 个")
    green = [r["domain"] for r in res if r.get("grade") in ("A", "B")]
    red = [r["domain"] for r in res if r.get("action") == "avoid"]
    err = [r["domain"] for r in res if r.get("grade") == "ERR"]
    L += ["", f"**绿名单(A/B,{len(green)})**:" + ", ".join(green), "",
          f"**红名单(避坑,{len(red)})**:" + ", ".join(red), "",
          f"**待复扫(ERR,{len(err)})**:" + ", ".join(err)]
    open(f"{outdir}/scan_report.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
    return cnt


def sortkey(r):
    return (r.get("grade") == "ERR", -((r.get("score") or {}).get("total", 0) or 0))


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    allres = []
    for d in ["output", "output_expanded"]:
        base = os.path.join(here, d)
        if not os.path.isdir(base):
            continue
        res = []
        for p in glob.glob(os.path.join(base, "*.json")):
            if os.path.basename(p) == "results.json":
                continue
            try:
                r = json.load(open(p, encoding="utf-8"))
            except Exception:
                continue
            if r.get("grade") != "ERR":
                r = regrade(r)
                json.dump(r, open(p, "w", encoding="utf-8"),
                          ensure_ascii=False, indent=2)
            res.append(r)
            allres.append(r)
        res.sort(key=sortkey)
        cnt = build_report(res, f"# AI 友好度扫描报告 · {d}(机器实证·重校后)", base)
        print(f"[{d}] {dict(cnt)}")

    allres.sort(key=sortkey)
    cnt = build_report(allres, "# AI 友好度指数 · 合并报告(核心+扩展·重校后)",
                       os.path.join(here, "output_all"))
    print(f"[合并] 站点 {len(allres)} {dict(cnt)}")
    print("A 级:", [r["domain"] for r in allres if r.get("grade") == "A"])
    print("绿名单(A/B):", [r["domain"] for r in allres if r.get("grade") in ("A", "B")])


if __name__ == "__main__":
    main()