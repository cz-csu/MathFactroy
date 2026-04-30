# operation_8_6.py
import random
from typing import Optional, List, Dict, Tuple

def pick_delta(sum_target: int, max_delta: Optional[int] = None, min_delta: int = 1) -> int:
    """
    根据给定的 sum_target（两数之和），随机挑选满足以下条件的 delta：
    1) 1 <= delta < sum_target
    2) delta 与 sum_target 同奇偶（保证 (sum_target ± delta)/2 为整数）
    3) 若提供 max_delta，则 delta 不超过 max_delta
    若没有可选候选（极端情形），回退为从 sum_target-1 开始向下搜索与 sum_target 同奇偶的最近值。
    """
    if sum_target <= 1:
        return 1
    if max_delta is None:
        max_delta = max(min_delta, min(sum_target - 1, 9))
    else:
        max_delta = max(min_delta, min(max_delta, sum_target - 1))

    candidates = [
        d for d in range(min_delta, max_delta + 1)
        if d < sum_target and ((d - sum_target) % 2 == 0)
    ]
    if candidates:
        return random.choice(candidates)

    d = sum_target - 1
    while d >= 1:
        if (d - sum_target) % 2 == 0:
            return d
        d -= 1
    return 1

def _has_independent_pair(clues: List[Dict[str, int]]) -> bool:
    n = len(clues)
    for i in range(n):
        for j in range(i + 1, n):
            A1, B1 = clues[i]['A'], clues[i]['B']
            A2, B2 = clues[j]['A'], clues[j]['B']
            det = A1 * B2 - A2 * B1
            if det != 0:
                return True
    return False

def build_linear_clues(sum_target: int, delta: int,
                       min_cnt: int = 3, max_cnt: int = 6,
                       pos_weight_range: range = range(1, 5),
                       mix_coef_range: range = range(-3, 4)) -> List[Dict[str, int]]:
    """
    基于真实解 (x0, x1) 构造若干条线性约束 A*x0 + B*x1 = T：
    - 强制 A != B，确保与其他线索组合后可唯一确定解
    - A,B 从小范围整数中选取（含正负混合），避免 A=B=0
    - 线索数量 3~6 条，保证题面信息密度与多样性
    - 返回字典列表 [{'A':A, 'B':B, 'T':T}, ...]
    - 结尾保证至少存在两条线性无关的线索（行列式非零）
    """
    assert (sum_target + delta) % 2 == 0 and (sum_target - delta) % 2 == 0, "sum/delta parity mismatch"
    x0 = (sum_target + delta) // 2
    x1 = (sum_target - delta) // 2

    clues: List[Dict[str, int]] = []

    # 一组正权加权型，确保 a != b
    for _ in range(random.randint(1, 2)):
        for _try in range(50):
            a = random.choice(list(pos_weight_range))
            b = random.choice(list(pos_weight_range))
            if a == b:
                continue
            T = a * x0 + b * x1
            candidate = {'A': a, 'B': b, 'T': T}
            if candidate not in clues:
                clues.append(candidate)
                break

    # 一组混合符号线性约束（确保 A != B，且系数规模适中）
    target_cnt = random.randint(min_cnt, max_cnt)
    attempts = 0
    while len(clues) < target_cnt and attempts < 300:
        attempts += 1
        A = random.choice(list(mix_coef_range))
        B = random.choice(list(mix_coef_range))
        if A == 0 and B == 0:
            continue
        if A == B:
            continue
        if abs(A) + abs(B) < 1 or abs(A) + abs(B) > 6:
            continue
        T = A * x0 + B * x1
        candidate = {'A': A, 'B': B, 'T': T}
        if candidate not in clues:
            clues.append(candidate)

    # 若还未产生线性无关的两条线索，则强制补充一条
    if not _has_independent_pair(clues):
        base = clues[0] if clues else {'A': 1, 'B': 0}
        A0, B0 = base['A'], base['B']
        # 构造与 (A0, B0) 行列式非零的系数
        for A in range(-3, 4):
            for B in range(-3, 4):
                if A == B:
                    continue
                if A == 0 and B == 0:
                    continue
                det = A0 * B - A * B0
                if det != 0:
                    T = A * x0 + B * x1
                    cand = {'A': A, 'B': B, 'T': T}
                    if cand not in clues:
                        clues.append(cand)
                        break
            else:
                continue
            break

    random.shuffle(clues)
    return clues

def pick_two_independent(clues: List[Dict[str, int]]) -> Tuple[int, int]:
    """
    从线索列表中挑选两条线性无关的线索，返回其索引对 (i, j)。
    若极端情况下未找到，则回退到 (0, 1)（理论上 build_linear_clues 已确保可行）。
    """
    n = len(clues)
    indices = list(range(n))
    random.shuffle(indices)
    for i in range(n):
        for j in range(i + 1, n):
            A1, B1 = clues[indices[i]]['A'], clues[indices[i]]['B']
            A2, B2 = clues[indices[j]]['A'], clues[indices[j]]['B']
            det = A1 * B2 - A2 * B1
            if det != 0:
                return indices[i], indices[j]
    # 理论上不会走到这里
    return 0, 1