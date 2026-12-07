#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
加权聚合:机器先验(V1 签名扫描)⊕ 社区签名反馈,贝叶斯平均 + Wilson 置信。

核心思想("越多反馈越真实"的数学保证):
  - 贝叶斯平均:把 V1 机器分当先验(prior_weight 为伪计数),社区反馈按信誉加权融入;
  - 置信度 confidence = 社区发言量 / (社区发言量 + 先验权重):
    反馈越少越回落先验,反馈越多社区主导 → 评分越"真实";
  - Wilson 下界:把"好反馈"(rating>=60)视作成功比例,给出小样本稳健的下界,
    防止"3 个全五星"压过"3000 个 4.8 星"。
"""
import math


def wilson_lower(successes, n, z=1.96):
    """Wilson 置信下界(二项比例)。n=0 返回 0。"""
    if n <= 0:
        return 0.0
    ph = successes / n
    denom = 1 + z * z / n
    centre = ph + z * z / (2 * n)
    margin = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n))
    return max(0.0, (centre - margin) / denom)


def grade_of(score, accel_count=0):
    """与 scanner 一致的等级(A 需 ≥2 加速机制且分≥58,或分≥68)。"""
    if score >= 68 and accel_count >= 1:
        return "A"
    if score >= 58 and accel_count >= 2:
        return "A"
    if score >= 52:
        return "B"
    if score >= 38:
        return "C"
    if score >= 24:
        return "D"
    return "F"


def blend(machine_score, feedbacks, prior_weight=8.0, accel_count=0):
    """融合机器先验与社区反馈。
    machine_score: 0–100(V1 签名扫描分);无先验时传 None → 仅社区。
    feedbacks: [{"rating":0–100, "rep":float}, ...](已验证、未被吊销)。
    返回 {score, confidence, n_feedback, wilson_lower, grade}。
    """
    w_sum = r_sum = 0.0
    n = 0
    for fb in feedbacks:
        w = float(fb.get("rep", 1.0))
        r_sum += w * float(fb["rating"])
        w_sum += w
        n += 1

    if machine_score is None:
        score = (r_sum / w_sum) if w_sum > 0 else 50.0
        confidence = 1.0 if w_sum > 0 else 0.0
    else:
        score = (prior_weight * machine_score + r_sum) / (prior_weight + w_sum)
        confidence = w_sum / (w_sum + prior_weight)   # 社区"发言量"占比

    succ = sum(1 for fb in feedbacks if float(fb["rating"]) >= 60)
    wl = wilson_lower(succ, n)
    return {
        "score": round(score, 1),
        "confidence": round(confidence, 3),
        "n_feedback": n,
        "wilson_lower": round(wl, 3),
        "grade": grade_of(score, accel_count),
    }