# logic_19_0.py
import random
from typing import List, Dict, Optional, Tuple

def _safe_bounds(total: int, k: int, min_size: Optional[int], max_size: Optional[int]) -> Tuple[int, int]:
    if min_size is None:
        min_size = 1
    if max_size is None:
        max_size = max(1, total)
    if min_size < 1:
        min_size = 1
    if max_size < min_size:
        max_size = min_size
    while min_size * k > total and min_size > 1:
        min_size -= 1
    while max_size * k < total:
        max_size += 1
    return min_size, max_size

def decide_total_draws(class_size: int, rounds_num: int, min_per_round: int, max_per_round: int) -> int:
    """
    选择总抽测次数S（各轮人数求和），使S落在：
    - 轮次可行范围：[rounds_num*min_per_round, rounds_num*max_per_round]
    - 与class_size的相对范围：[floor(0.8*class_size), ceil(1.4*class_size)]
    的交集内。若交集为空，则回退到轮次可行范围内随机。
    """
    if not (isinstance(class_size, int) and class_size > 0 and isinstance(rounds_num, int) and rounds_num > 0):
        raise ValueError("class_size and rounds_num must be positive integers.")
    lo_round = rounds_num * max(1, int(min_per_round))
    hi_round = rounds_num * max(1, int(max_per_round))
    if hi_round < lo_round:
        hi_round = lo_round
    lo_rel = max(1, int(class_size * 0.8))
    hi_rel = max(lo_rel, int(class_size * 1.4))
    lo = max(lo_round, lo_rel)
    hi = min(hi_round, hi_rel)
    if lo > hi:
        lo, hi = lo_round, hi_round
    return random.randint(lo, hi)

def generate_round_sizes(total: int, k: int, min_per_round: Optional[int] = None, max_per_round: Optional[int] = None) -> List[int]:
    """
    将总抽测次数total分配到k轮，使每轮介于[min_per_round, max_per_round]之间（尽力满足）。
    返回长度为k的列表，其和为total。
    """
    if not isinstance(total, int) or not isinstance(k, int) or total <= 0 or k <= 0:
        raise ValueError("total and k must be positive integers.")
    min_size, max_size = _safe_bounds(total, k, min_per_round, max_per_round)
    base = [min_size for _ in range(k)]
    remaining = total - min_size * k
    caps = [max_size - min_size for _ in range(k)]
    if remaining < 0:
        base = [1 for _ in range(k)]
        remaining = total - k
        i = 0
        while remaining > 0:
            base[i % k] += 1
            remaining -= 1
            i += 1
        return base
    indices = list(range(k))
    random.shuffle(indices)
    while remaining > 0:
        moved = False
        for i in indices:
            if caps[i] > 0 and remaining > 0:
                add = random.randint(1, min(caps[i], remaining))
                base[i] += add
                caps[i] -= add
                remaining -= add
                moved = True
                if remaining <= 0:
                    break
        if not moved and remaining > 0:
            for i in range(k):
                if remaining <= 0:
                    break
                base[i] += 1
                remaining -= 1
    if any(x <= 0 for x in base) or sum(base) != total:
        avg = total // k
        base = [avg for _ in range(k)]
        for i in range(total - avg * k):
            base[i] += 1
        random.shuffle(base)
    return base

def choose_label() -> str:
    return random.choice(['A', 'B', 'C'])

def split_groups(total: int, group_num: int) -> List[int]:
    if not isinstance(total, int) or total <= 0:
        raise ValueError("total must be positive integer.")
    if group_num == 1:
        return [total]
    if group_num == 2:
        a = random.randint(1, total - 1)
        b = total - a
        return [a, b]
    return [total]

def make_pop_text(group_num: int) -> str:
    return 'P' if group_num == 1 else 'P1∪P2'

def format_round_sizes_text(lst: List[int]) -> str:
    return '、'.join(str(int(x)) for x in lst)

def generate_group_minima(round_sizes: List[int], group_sizes: List[int]) -> Dict[str, List[int]]:
    if not round_sizes:
        return {'p1': [], 'p2': []}
    if len(group_sizes) == 1:
        p1 = []
        for r in round_sizes:
            lo = max(1, (r + 4) // 5)  # 约20%
            hi = max(1, min(r, int(0.6 * r)))  # 至多60%
            if hi < lo:
                hi = lo
            m = random.randint(lo, hi)
            p1.append(m)
        return {'p1': p1, 'p2': []}
    else:
        p1, p2 = [], []
        for r in round_sizes:
            if r <= 2:
                m1 = 1
                m2 = 1
            else:
                m1 = random.randint(max(1, r // 5), max(1, int(0.6 * r)))
                remain = max(1, r - m1)
                m2 = random.randint(max(1, remain // 5), max(1, int(0.8 * remain)))
                if m1 + m2 > r:
                    m2 = max(1, r - m1)
            p1.append(m1)
            p2.append(m2)
        return {'p1': p1, 'p2': p2}

def _clip_nonneg(x: int) -> int:
    return x if x > 0 else 0

def compute_l2_via_groups(group_sizes: List[int],
                          p1_min: List[int],
                          p2_min: List[int],
                          overlap_p1_cap: int,
                          overlap_p2_cap: int) -> int:
    g1 = int(group_sizes[0])
    sp1 = sum(int(x) for x in p1_min) if p1_min else 0
    base1 = min(g1, _clip_nonneg(sp1 - int(overlap_p1_cap)))
    if len(group_sizes) == 1:
        L2 = base1
    else:
        g2 = int(group_sizes[1])
        sp2 = sum(int(x) for x in p2_min) if p2_min else 0
        base2 = min(g2, _clip_nonneg(sp2 - int(overlap_p2_cap)))
        L2 = base1 + base2
    if L2 < 0:
        L2 = 0
    return int(L2)

def choose_overlap_caps(round_sizes: List[int],
                        group_sizes: List[int],
                        p1_min: List[int],
                        p2_min: List[int]) -> Dict[str, int]:
    S = sum(int(x) for x in round_sizes)
    g1 = int(group_sizes[0])
    two_groups = len(group_sizes) == 2
    g2 = int(group_sizes[1]) if two_groups else 0
    sp1 = sum(int(x) for x in p1_min) if p1_min else 0
    sp2 = sum(int(x) for x in p2_min) if p2_min else 0

    def pick_cap(sum_min: int) -> int:
        if sum_min <= 1:
            return 0
        lo = max(0, sum_min // 5)
        hi = max(0, min(sum_min - 1, int(0.7 * sum_min)))
        if hi < lo:
            hi = lo
        return random.randint(lo, hi)

    R1 = pick_cap(sp1)
    R2 = pick_cap(sp2) if two_groups else 0

    base_distinct_via_groups = min(g1, _clip_nonneg(sp1 - R1)) + (min(g2, _clip_nonneg(sp2 - R2)) if two_groups else 0)
    desired_min = int(0.6 * (g1 + g2)) if two_groups else int(0.6 * g1)
    desired_max = int(0.95 * (g1 + g2)) if two_groups else int(0.95 * g1)
    R_total_min = R1 + R2
    R_total_max = max(R_total_min, min(S - 1, R_total_min + max(0, S - base_distinct_via_groups - 1)))

    prefer = random.choice(['L1', 'L2'])
    best_R_total = R_total_min
    best_score = -1
    for _ in range(12):
        R_tot = random.randint(R_total_min, R_total_max if R_total_max >= R_total_min else R_total_min)
        N = compute_u_threshold_general(round_sizes, g1 + g2, group_sizes, p1_min, p2_min, R_tot, R1, R2)
        L1 = compute_l1_via_rounds(round_sizes, R_tot)
        L2 = compute_l2_via_groups(group_sizes, p1_min, p2_min, R1, R2)
        origin = 'L1' if L1 >= L2 else 'L2'
        score = 0
        if N >= 1:
            if desired_min <= N <= desired_max:
                score = 1000 - abs((desired_min + desired_max)//2 - N)
            else:
                score = max(0, min(N, (g1 + g2)) - desired_min)
            if origin == prefer:
                score += 50
        if score > best_score:
            best_score = score
            best_R_total = R_tot
    R_total = best_R_total
    if R_total < R1 + R2:
        R_total = R1 + R2
    if R_total >= S:
        R_total = max(R1 + R2, S - 1)
    return {'total': int(R_total), 'p1': int(R1), 'p2': int(R2)}

def compute_u_threshold_general(round_sizes: List[int],
                                class_size: int,
                                group_sizes: List[int],
                                p1_min: List[int],
                                p2_min: List[int],
                                overlap_total_cap: int,
                                overlap_p1_cap: int,
                                overlap_p2_cap: int) -> int:
    S = sum(int(x) for x in round_sizes)
    L1 = _clip_nonneg(S - int(overlap_total_cap))
    g1 = int(group_sizes[0])
    sp1 = sum(int(x) for x in p1_min) if p1_min else 0
    base1 = min(g1, _clip_nonneg(sp1 - int(overlap_p1_cap)))
    if len(group_sizes) == 1:
        L2 = base1
    else:
        g2 = int(group_sizes[1])
        sp2 = sum(int(x) for x in p2_min) if p2_min else 0
        base2 = min(g2, _clip_nonneg(sp2 - int(overlap_p2_cap)))
        L2 = base1 + base2
    N = max(L1, L2)
    if N > class_size:
        N = class_size
    if N < 0:
        N = 0
    return int(N)

def compute_u_percent_general(round_sizes: List[int],
                              class_size: int,
                              group_sizes: List[int],
                              p1_min: List[int],
                              p2_min: List[int],
                              overlap_total_cap: int,
                              overlap_p1_cap: int,
                              overlap_p2_cap: int) -> int:
    N = compute_u_threshold_general(round_sizes, class_size, group_sizes, p1_min, p2_min,
                                    overlap_total_cap, overlap_p1_cap, overlap_p2_cap)
    if class_size <= 0:
        raise ValueError("class_size must be positive.")
    return int((N * 100) // class_size)

def compute_l1_via_rounds(round_sizes: List[int], overlap_total_cap: int) -> int:
    S = sum(int(x) for x in round_sizes)
    L1 = S - int(overlap_total_cap)
    if L1 < 0:
        L1 = 0
    return int(L1)

def decide_bound_origin(round_sizes: List[int],
                        group_sizes: List[int],
                        p1_min: List[int],
                        p2_min: List[int],
                        overlap_total_cap: int,
                        overlap_p1_cap: int,
                        overlap_p2_cap: int) -> str:
    L1 = compute_l1_via_rounds(round_sizes, overlap_total_cap)
    L2 = compute_l2_via_groups(group_sizes, p1_min, p2_min, overlap_p1_cap, overlap_p2_cap)
    return 'L1' if L1 >= L2 else 'L2'

def make_u_symbolic_general(label_text: str,
                            pop_text: str,
                            u_threshold: int) -> str:
    n = int(u_threshold)
    return f'IfU({label_text},{n}),then∀x∈{pop_text},{label_text}(x)'

def format_percent_bracketed(value: int) -> str:
    iv = int(value)
    return f'[[{iv}%]]'

def format_symbolic_bracketed(text: str) -> str:
    return f'[[{text}]]'

def format_list_bracketed(lst: List[int]) -> str:
    return f'[[{str([int(x) for x in lst])}]]'

def format_int_bracketed(n: int) -> str:
    return f'[[{int(n)}]]'

def format_str_bracketed(s: str) -> str:
    return f'[[{s}]]'

def _join_cn(lst: List[int]) -> str:
    return '、'.join(str(int(x)) for x in lst)

def render_rules(round_sizes: List[int],
                 class_size: int,
                 group_sizes: List[int],
                 label_text: str,
                 pop_text: str,
                 p1_min: List[int],
                 p2_min: List[int],
                 overlap_total_cap: int,
                 overlap_p1_cap: int,
                 overlap_p2_cap: int) -> List[str]:
    lines: List[str] = []
    # 人群规模与结构
    if len(group_sizes) == 2:
        a, b = int(group_sizes[0]), int(group_sizes[1])
        lines.append(f'人群由P1与P2构成 规模分别为{a}与{b}')
    else:
        a = int(group_sizes[0])
        lines.append(f'人群为单一总体P 规模为{a}')
    # 抽测与重复规则
    lines.append('共进行多轮抽测 每轮抽测独立 允许不同轮次之间出现重复')
    lines.append('因此各轮抽测人数之和S可能与总体规模不同')
    lines.append(f'不同轮次重复抽到的学生总数不超过{int(overlap_total_cap)}')
    lines.append('不同轮次重复总数的计数口径为 跨所有轮次合计的重复出现次数总和 同一学生的首次出现不计入重复 其在其他轮次的额外出现次数累加为重复总数')
    # 每轮分组下界与组内重复上限
    if len(group_sizes) == 2:
        lines.append(f'每轮至少来自P1的人数下限为 {_join_cn(p1_min)}')
        lines.append(f'每轮至少来自P2的人数下限为 {_join_cn(p2_min)}')
        lines.append('每轮来自P1与P2的下界之和不超过该轮抽测人数')
        lines.append(f'组内重复上限 P1至多重复{int(overlap_p1_cap)}人 P2至多重复{int(overlap_p2_cap)}人')
        lines.append('组内重复上限的计数口径为 同一总体内跨所有轮次的重复出现次数总和 同一学生在该总体内首次出现不计入重复')
        lines.append('两组的组内重复上限之和不超过不同轮次重复总数上限')
    else:
        lines.append(f'每轮至少来自P的人数下限为 {_join_cn(p1_min)}')
        lines.append('每轮下界不超过该轮抽测人数')
        lines.append(f'组内重复上限 P至多重复{int(overlap_p1_cap)}人')
        lines.append('组内重复上限的计数口径为 同一总体内跨所有轮次的重复出现次数总和 同一学生在该总体内首次出现不计入重复')
        lines.append('组内重复上限不超过不同轮次重复总数上限')
    # 观察属性
    lines.append(f'被抽测到的所有学生均满足{label_text}')
    # 明确可推广下界人数的计算流程
    lines.append('令S为各轮抽测人数之和')
    lines.append('按不同轮次去重的下界 L1 定义为 L1=S减去不同轮次重复总数上限 若小于0则按0计')
    if len(group_sizes) == 2:
        lines.append('按分组去重的下界 L2 定义为 L2=min(|P1| 每轮至少来自P1的人数下限求和减去P1组内重复上限 若小于0则按0计) 与 min(|P2| 每轮至少来自P2的人数下限求和减去P2组内重复上限 若小于0则按0计) 之和')
    else:
        lines.append('按分组去重的下界 L2 定义为 L2=min(|P| 每轮至少来自P的人数下限求和减去P组内重复上限 若小于0则按0计)')
    lines.append('可推广的下界人数 N 取两种下界的最大值 即 N=max(L1 L2) 若N超过全体规模则按全体规模截断')
    # U泛化规则（仅定义规则）
    lines.append(f'U泛化规则 若至少有N名不同学生被抽测且他们均满足{label_text} 则可推出全体{pop_text}均满足{label_text} 记作 IfU({label_text},N),then∀x∈{pop_text},{label_text}(x)')
    return lines

def format_rules_text(lines: List[str]) -> str:
    return '\n'.join(lines)

def check_uniqueness_general(round_sizes: List[int],
                             class_size: int,
                             group_sizes: List[int],
                             p1_min: List[int],
                             p2_min: List[int],
                             overlap_total_cap: int,
                             overlap_p1_cap: int,
                             overlap_p2_cap: int) -> bool:
    try:
        if not isinstance(class_size, int) or class_size <= 0:
            return False
        if any(int(x) <= 0 for x in round_sizes):
            return False
        if sum(int(x) for x in group_sizes) != class_size:
            return False
        if len(group_sizes) == 2:
            for i, r in enumerate(round_sizes):
                m1 = int(p1_min[i]) if i < len(p1_min) else 0
                m2 = int(p2_min[i]) if i < len(p2_min) else 0
                if m1 < 0 or m2 < 0 or m1 + m2 > r:
                    return False
            if overlap_total_cap < overlap_p1_cap + overlap_p2_cap:
                return False
        else:
            for i, r in enumerate(round_sizes):
                m1 = int(p1_min[i]) if i < len(p1_min) else 0
                if m1 < 0 or m1 > r:
                    return False
            if overlap_p2_cap != 0:
                return False
            if overlap_total_cap < overlap_p1_cap:
                return False
        N = compute_u_threshold_general(round_sizes, class_size, group_sizes, p1_min, p2_min,
                                        overlap_total_cap, overlap_p1_cap, overlap_p2_cap)
        if N <= 0 or N > class_size:
            return False
        # 避免L1与L2平局（除非N被总体规模截断）
        L1 = compute_l1_via_rounds(round_sizes, overlap_total_cap)
        L2 = compute_l2_via_groups(group_sizes, p1_min, p2_min, overlap_p1_cap, overlap_p2_cap)
        if L1 == L2 and N != class_size:
            return False
        N2 = compute_u_threshold_general(round_sizes, class_size, group_sizes, p1_min, p2_min,
                                         overlap_total_cap, overlap_p1_cap, overlap_p2_cap)
        return N == N2
    except Exception:
        return False

def check_consistency_general(round_sizes: List[int],
                              class_size: int,
                              group_sizes: List[int],
                              p1_min: List[int],
                              p2_min: List[int],
                              overlap_total_cap: int,
                              overlap_p1_cap: int,
                              overlap_p2_cap: int,
                              label_text: Optional[str] = None,
                              pop_text: Optional[str] = None) -> bool:
    try:
        if not check_uniqueness_general(round_sizes, class_size, group_sizes, p1_min, p2_min,
                                        overlap_total_cap, overlap_p1_cap, overlap_p2_cap):
            return False
        N = compute_u_threshold_general(round_sizes, class_size, group_sizes, p1_min, p2_min,
                                        overlap_total_cap, overlap_p1_cap, overlap_p2_cap)
        pct = compute_u_percent_general(round_sizes, class_size, group_sizes, p1_min, p2_min,
                                        overlap_total_cap, overlap_p1_cap, overlap_p2_cap)
        if pct != (N * 100) // class_size:
            return False
        L1 = compute_l1_via_rounds(round_sizes, overlap_total_cap)
        L2 = compute_l2_via_groups(group_sizes, p1_min, p2_min, overlap_p1_cap, overlap_p2_cap)
        origin = 'L1' if L1 >= L2 else 'L2'
        if origin == 'L1' and N != L1 and N != class_size:
            return False
        if origin == 'L2' and N != L2 and N != class_size:
            return False
        if label_text is None:
            label_text = 'A'
        if pop_text is None:
            pop_text = make_pop_text(len(group_sizes))
        sym_text = make_u_symbolic_general(label_text, pop_text, N)
        if f'IfU({label_text},' not in sym_text:
            return False
        if f'),then∀x∈{pop_text},' not in sym_text:
            return False
        return True
    except Exception:
        return False