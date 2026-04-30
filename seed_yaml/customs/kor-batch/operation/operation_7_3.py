# operation_7_7.py
from typing import List, Tuple, Dict, Any
import random

def gen_score_pair(level_num: int, g_min: int, g_max: int, d_min: int, d_max: int) -> Tuple[List[int], List[int]]:
    """
    Generate per-level scores G_list and D_list for 'level_num' levels.
    If bounds are inverted, they are auto-corrected by swapping.
    Ensures each list has the requested length with values in inclusive ranges.
    """
    if level_num < 1:
        raise ValueError("level_num must be >= 1")
    gm, gM = (g_min, g_max) if g_min <= g_max else (g_max, g_min)
    dm, dM = (d_min, d_max) if d_min <= d_max else (d_max, d_min)

    G_list = [random.randint(gm, gM) for _ in range(level_num)]
    D_list = [random.randint(dm, dM) for _ in range(level_num)]

    # Nudge if all equal by introducing slight variation
    if all(x == G_list[0] for x in G_list) and gM - gm >= 1:
        idx = random.randrange(level_num)
        G_list[idx] = max(gm, min(gM, G_list[idx] + 1))
    if all(x == D_list[0] for x in D_list) and dM - dm >= 1:
        idx = random.randrange(level_num)
        D_list[idx] = max(dm, min(dM, D_list[idx] + 1))

    return G_list, D_list

def _cap_di_list(D_list: List[int], capD: int = None) -> List[int]:
    """Apply uniform cap to Di if capD is provided."""
    if capD is None:
        return [int(d) for d in D_list]
    return [min(int(d), int(capD)) for d in D_list]

def _streak_increase_steps(G_list: List[int]) -> int:
    """
    Count strictly increasing steps in G_list:
    e.g., G=[3,5,4,7] has steps at 3->5 and 4->7 => 2 steps.
    """
    steps = 0
    for i in range(1, len(G_list)):
        if int(G_list[i]) > int(G_list[i - 1]):
            steps += 1
    return steps

def _triplet_increasing_windows(G_list: List[int]) -> int:
    """
    Count strictly increasing consecutive triplets:
    e.g., G=[2,3,4,1,5,6,7] has windows (2,3,4) and (5,6,7) => 2.
    """
    cnt = 0
    for i in range(0, len(G_list) - 2):
        a, b, c = int(G_list[i]), int(G_list[i+1]), int(G_list[i+2])
        if a < b < c:
            cnt += 1
    return cnt

def gen_rules_pack(level_num: int,
                   G_list: List[int],
                   D_list: List[int],
                   alpha: int,
                   beta: int,
                   d_min: int,
                   d_max: int) -> Dict[str, Any]:
    """
    Randomly generate a pack of scoring rules with parameters.
    Rules affect final scoring but keep last-level Δ problem linear and analyzable.
    Structure:
      {
        'last_multiplier': {'gamma': int} or None,
        'di_cap': {'capD': int} or None,
        'sumG_bonus': {'pivot': int, 'bonus': int} or None,
        'highG_bonus': {'tG': int, 'kG': int, 'bonus': int} or None,
        'streak_bonus': {'per_step': int} or None,
        'triplet_bonus': {'per_triplet': int} or None,
        'odd_sum_G_penalty': {'penalty': int} or None
      }
    """
    rules: Dict[str, Any] = {}

    # With ~60% chance, apply last-level extra multiplier on Di
    if random.random() < 0.6:
        gamma = random.randint(0, 3)  # extra weight for last Di
        rules['last_multiplier'] = {'gamma': gamma}
    else:
        rules['last_multiplier'] = None

    # With ~50% chance, cap all Di
    if random.random() < 0.5:
        lower = max(d_min, min(d_max, (d_min + d_max) // 2))
        capD = random.randint(lower, d_max)
        rules['di_cap'] = {'capD': capD}
    else:
        rules['di_cap'] = None

    # Always include a sumG bonus rule with parameters based on data
    sumG = sum(int(g) for g in G_list)
    pivot_base = sumG // 2
    pivot_span = max(1, sumG // 4)
    pivot = random.randint(max(1, pivot_base - pivot_span), pivot_base + pivot_span)
    bonus_sg = random.randint(5, 25)
    rules['sumG_bonus'] = {'pivot': int(pivot), 'bonus': int(bonus_sg)}

    # With ~70% chance, include high-G-count bonus
    if random.random() < 0.7:
        tG = random.randint(min(G_list), max(G_list))
        kG = random.randint(1, max(1, level_num // 2))
        bonus_hg = random.randint(4, 20)
        rules['highG_bonus'] = {'tG': int(tG), 'kG': int(kG), 'bonus': int(bonus_hg)}
    else:
        rules['highG_bonus'] = None

    # With ~65% chance, include streak bonus on strictly increasing G
    if random.random() < 0.65:
        per_step = random.randint(1, 6)
        rules['streak_bonus'] = {'per_step': int(per_step)}
    else:
        rules['streak_bonus'] = None

    # With ~60% chance, include triplet increasing window bonus
    if random.random() < 0.6:
        per_triplet = random.randint(2, 8)
        rules['triplet_bonus'] = {'per_triplet': int(per_triplet)}
    else:
        rules['triplet_bonus'] = None

    # With ~50% chance, include odd sum(G) penalty
    if random.random() < 0.5:
        penalty = random.randint(2, 10)
        rules['odd_sum_G_penalty'] = {'penalty': int(penalty)}
    else:
        rules['odd_sum_G_penalty'] = None

    return rules

def compute_total_score(S0: int, G_list: List[int], D_list: List[int], alpha: int, beta: int) -> int:
    """
    Baseline total score without extra rules.
    Uses Ci = alpha * Gi + beta * Di and S accumulates additively.
    """
    if len(G_list) != len(D_list):
        raise ValueError("G_list and D_list must have the same length")
    S = int(S0)
    for G, D in zip(G_list, D_list):
        C = alpha * int(G) + beta * int(D)
        S += C
    return S

def compute_total_score_with_rules(S0: int,
                                   G_list: List[int],
                                   D_list: List[int],
                                   alpha: int,
                                   beta: int,
                                   rules_pack: Dict[str, Any]) -> int:
    """
    Compute total score applying rule pack:
      - Di cap (if any) applied before weighting, forming Di_eff = min(Di, capD) or Di if no cap
      - For each level: Ci = alpha * Gi + beta * Di_eff, accumulate to S
      - last_multiplier adds extra gamma * D_last_eff (after cap) once
      - sumG_bonus if sum(G) > pivot
      - highG_bonus if count(Gi >= tG) >= kG
      - streak_bonus equals per_step * strictly increasing steps on G
      - triplet_bonus equals per_triplet * strictly increasing length-3 windows on G
      - odd_sum_G_penalty subtracts penalty if sum(G) is odd
    All rule effects depend only on G_list or capped original D_list, except last_multiplier which adds via last Di_eff.
    """
    if len(G_list) != len(D_list):
        raise ValueError("G_list and D_list must have the same length")

    capD = rules_pack.get('di_cap', None)
    cap_val = capD['capD'] if (isinstance(capD, dict)) else None
    D_eff = _cap_di_list(D_list, cap_val)

    S = int(S0)
    for G, D in zip(G_list, D_eff):
        C = alpha * int(G) + beta * int(D)
        S += C

    # last multiplier
    lm = rules_pack.get('last_multiplier', None)
    if isinstance(lm, dict):
        gamma = int(lm.get('gamma', 0))
        if gamma != 0:
            D_last_eff = int(D_eff[-1]) if len(D_eff) > 0 else 0
            S += gamma * D_last_eff

    # sumG bonus
    sgb = rules_pack.get('sumG_bonus', None)
    if isinstance(sgb, dict):
        pivot = int(sgb.get('pivot', 0))
        bonus = int(sgb.get('bonus', 0))
        if sum(int(g) for g in G_list) > pivot:
            S += bonus

    # high G bonus
    hgb = rules_pack.get('highG_bonus', None)
    if isinstance(hgb, dict):
        tG = int(hgb.get('tG', 0))
        kG = int(hgb.get('kG', 0))
        bonus_hg = int(hgb.get('bonus', 0))
        count_high = sum(1 for g in G_list if int(g) >= tG)
        if count_high >= kG:
            S += bonus_hg

    # streak bonus
    stb = rules_pack.get('streak_bonus', None)
    if isinstance(stb, dict):
        per_step = int(stb.get('per_step', 0))
        steps = _streak_increase_steps(G_list)
        S += per_step * steps

    # triplet bonus
    tpb = rules_pack.get('triplet_bonus', None)
    if isinstance(tpb, dict):
        per_triplet = int(tpb.get('per_triplet', 0))
        cnt_trip = _triplet_increasing_windows(G_list)
        S += per_triplet * cnt_trip

    # odd sum(G) penalty
    ogp = rules_pack.get('odd_sum_G_penalty', None)
    if isinstance(ogp, dict):
        penalty = int(ogp.get('penalty', 0))
        if (sum(int(g) for g in G_list)) % 2 == 1:
            S -= penalty

    return S

def min_delta_for_threshold(S0: int, G_list: List[int], D_list: List[int], alpha: int, beta: int, threshold: int) -> int:
    """
    Minimal non-negative integer Δ added to the last level's D such that final total >= threshold,
    for baseline rules only (no caps, no last multiplier).
    """
    if len(G_list) == 0 or len(D_list) == 0:
        raise ValueError("Lists must be non-empty")
    base_S = compute_total_score(S0, G_list, D_list, alpha, beta)
    if base_S >= threshold:
        return 0
    deficit = threshold - base_S
    delta = (deficit + beta - 1) // beta if beta > 0 else 0
    if delta < 0:
        delta = 0
    return delta

def min_delta_for_threshold_with_rules(S0: int,
                                       G_list: List[int],
                                       D_list: List[int],
                                       alpha: int,
                                       beta: int,
                                       rules_pack: Dict[str, Any],
                                       threshold: int) -> int:
    """
    Minimal non-negative integer Δ added to the last level's original D_last such that
    the final total score with rules >= threshold.
    Effects:
      - If Di capped, the effective increment is limited by capD - D_last (not by capped value).
      - Effective per unit gain on last level equals beta + gamma (if last_multiplier exists), else beta.
    Assumes choose_threshold_with_rules ensured feasibility; returns the minimal feasible Δ.
    All other rules depend only on G_list, keeping linearity in Δ.
    """
    if len(G_list) == 0 or len(D_list) == 0:
        raise ValueError("Lists must be non-empty")

    base_S = compute_total_score_with_rules(S0, G_list, D_list, alpha, beta, rules_pack)
    if base_S >= threshold:
        return 0

    # Effective beta on last level
    lm = rules_pack.get('last_multiplier', None)
    gamma = int(lm.get('gamma', 0)) if isinstance(lm, dict) else 0
    eff_beta_last = int(beta) + int(gamma)

    # Cap constraint on Δ
    capD = rules_pack.get('di_cap', None)
    cap_val = int(capD['capD']) if (isinstance(capD, dict)) else None
    D_last_orig = int(D_list[-1])

    if cap_val is not None:
        if D_last_orig >= cap_val:
            # No effect from increasing Δ; feasibility should have been handled by threshold chooser
            return 0
        delta_max = cap_val - D_last_orig
    else:
        delta_max = 10**9  # effectively unlimited

    deficit = int(threshold) - int(base_S)
    if eff_beta_last <= 0:
        return 0

    delta_needed = (deficit + eff_beta_last - 1) // eff_beta_last
    if delta_needed > delta_max:
        delta_needed = delta_max
    if delta_needed < 0:
        delta_needed = 0
    return int(delta_needed)

def choose_threshold(base_S: int, beta: int) -> int:
    """
    Original threshold chooser without rules (kept for backward compatibility).
    """
    if random.random() < 0.35:
        off = random.randint(1, 6) * max(1, beta)
        t = base_S + off
    else:
        off = random.randint(0, 5) * max(1, beta)
        t = base_S - off
    return max(1, int(t))

def choose_threshold_with_rules(base_S: int,
                                beta: int,
                                rules_pack: Dict[str, Any],
                                D_list: List[int]) -> int:
    """
    Threshold chooser that ensures q2 is solvable under rules:
      - Prefer requiring positive Δ while keeping solvable.
      - If last-level D is already at cap, force threshold <= base_S (Δ has no effect).
    """
    lm = rules_pack.get('last_multiplier', None)
    gamma = int(lm.get('gamma', 0)) if isinstance(lm, dict) else 0
    eff_beta_last = int(beta) + int(gamma)

    capD = rules_pack.get('di_cap', None)
    cap_val = int(capD['capD']) if (isinstance(capD, dict)) else None
    D_last_orig = int(D_list[-1])
    if cap_val is not None and D_last_orig >= cap_val:
        # Δ提升无效，强制选择不超过基础总分的阈值
        back_units = random.randint(0, 5)
        t = base_S - eff_beta_last * back_units
        return max(1, int(t))

    if cap_val is not None:
        delta_max = max(0, cap_val - D_last_orig)
    else:
        # capless: allow reasonable upper range for threshold increments
        delta_max = random.randint(3, 10)

    max_extra = eff_beta_last * delta_max

    # 提高正Δ概率到约70%，但仍保持可解约束
    if random.random() < 0.7 and max_extra > 0:
        off_units = random.randint(1, max(1, delta_max))
        t = base_S + eff_beta_last * off_units
    else:
        back_units = random.randint(0, 5)
        t = base_S - eff_beta_last * back_units
    return max(1, int(t))

def build_levels_text(G_list: List[int], D_list: List[int]) -> str:
    """
    Build a human-readable summary of per-level Gi and Di without using braces or quotes.
    Example: 第1关 Gi 等于 12 Di 等于 3  第2关 Gi 等于 7 Di 等于 5 ...
    """
    if len(G_list) != len(D_list):
        raise ValueError("G_list and D_list must have the same length")
    parts = []
    for i, (g, d) in enumerate(zip(G_list, D_list), start=1):
        parts.append(f"第{i}关 Gi 等于 {int(g)} Di 等于 {int(d)}")
    return "  ".join(parts)

def build_rules_text(rules_pack: Dict[str, Any], beta: int, D_list: List[int]) -> str:
    """
    Render rule pack into clear Chinese sentences without quotes or braces.
    Explicitly state Di cap、last-level extra rule、effective last-level gain eff_beta_last。
    If D_last is at cap, explicitly state Δ提升无效。
    """
    pieces: List[str] = []

    # Di cap explicit statement
    di_cap = rules_pack.get('di_cap', None)
    if isinstance(di_cap, dict):
        pieces.append(f"已设置道具分封顶 统一封顶值为 {int(di_cap['capD'])} 超过上限部分不计入")
    else:
        pieces.append("未设置道具分封顶")

    # Last-level extra multiplier explicit statement
    lm = rules_pack.get('last_multiplier', None)
    gamma_val = int(lm.get('gamma', 0)) if isinstance(lm, dict) else 0
    if isinstance(lm, dict):
        if gamma_val == 0:
            pieces.append("已设置最后一关额外计入规则 gamma 等于 0 因此不产生额外加成")
        else:
            pieces.append(f"已设置最后一关额外计入规则 gamma 等于 {gamma_val} 最后一关的道具分有效值将额外按 gamma 倍计入一次")
    else:
        pieces.append("未设置最后一关额外计入规则")

    # Effective gain on last level
    eff_beta_last = int(beta) + int(gamma_val)
    pieces.append(f"最后一关每提升 1 单位 Δ 的有效增益等于 beta 加上 gamma 即 {int(beta)} 加上 {int(gamma_val)} 等于 {eff_beta_last}")

    # If cap exists and D_last is at cap, explicitly state Δ无效
    di_cap_val = int(di_cap['capD']) if isinstance(di_cap, dict) else None
    D_last_orig = int(D_list[-1])
    if di_cap_val is not None and D_last_orig >= di_cap_val:
        pieces.append("当前最后一关的 D 已达到封顶值 在封顶条件下提升 Δ 无效")

    # Other optional rules
    sgb = rules_pack.get('sumG_bonus', None)
    if isinstance(sgb, dict):
        pieces.append(f"若所有关卡的 Gi 总和大于 {int(sgb['pivot'])} 则额外加奖励 {int(sgb['bonus'])}")

    hgb = rules_pack.get('highG_bonus', None)
    if isinstance(hgb, dict):
        pieces.append(f"若至少有 {int(hgb['kG'])} 个关卡的 Gi 不小于 {int(hgb['tG'])} 则额外加奖励 {int(hgb['bonus'])}")

    stb = rules_pack.get('streak_bonus', None)
    if isinstance(stb, dict):
        pieces.append(f"每出现一次 Gi 严格递增步加 {int(stb['per_step'])} 奖励 例如 Gi 从 3 到 5 是一次递增步")

    tpb = rules_pack.get('triplet_bonus', None)
    if isinstance(tpb, dict):
        pieces.append(f"每出现一次长度为 3 的 Gi 严格递增窗口加 {int(tpb['per_triplet'])} 奖励 例如 Gi 为 2 3 4 是一段严格递增窗口")

    ogp = rules_pack.get('odd_sum_G_penalty', None)
    if isinstance(ogp, dict):
        pieces.append(f"若所有关卡的 Gi 总和为奇数则扣除 {int(ogp['penalty'])} 分")

    # Final declaration to avoid hidden-rule misunderstanding
    pieces.append("除上述明确列出的条目外不存在其他隐藏规则")

    return "  ".join(pieces)

def verify_unique_instance(S0: int,
                           G_list: List[int],
                           D_list: List[int],
                           alpha: int,
                           beta: int,
                           rules_pack: Dict[str, Any],
                           threshold: int) -> bool:
    """
    Verify the instance yields a unique minimal Δ for q2 under the given rules.
    Conditions:
      - Effective last-level gain eff_beta_last = beta + gamma > 0.
      - If di_cap exists and D_last >= capD, Δ has no effect; require threshold <= base_S.
      - Otherwise threshold must lie within [base_S, base_S + eff_beta_last * delta_max].
    All added rules are independent of Δ, preserving linearity.
    """
    try:
        base_S = compute_total_score_with_rules(S0, G_list, D_list, alpha, beta, rules_pack)
    except Exception:
        return False

    lm = rules_pack.get('last_multiplier', None)
    gamma = int(lm.get('gamma', 0)) if isinstance(lm, dict) else 0
    eff_beta_last = int(beta) + int(gamma)
    if eff_beta_last <= 0:
        return False

    capD = rules_pack.get('di_cap', None)
    cap_val = int(capD['capD']) if (isinstance(capD, dict)) else None
    D_last_orig = int(D_list[-1])

    if cap_val is not None and D_last_orig >= cap_val:
        # Δ has no effect; uniqueness requires threshold <= base
        return threshold <= base_S

    if cap_val is not None:
        delta_max = max(0, cap_val - D_last_orig)
    else:
        # use a reasonable safety bound for verification
        delta_max = 1000

    max_reach = base_S + eff_beta_last * delta_max
    return threshold <= max_reach

# Extra public functions for queries to increase puzzle depth
def count_increasing_steps(G_list: List[int]) -> int:
    """Public wrapper: count strictly increasing steps in G_list."""
    return _streak_increase_steps(G_list)

def count_triplet_windows(G_list: List[int]) -> int:
    """Public wrapper: count strictly increasing consecutive triplets in G_list."""
    return _triplet_increasing_windows(G_list)