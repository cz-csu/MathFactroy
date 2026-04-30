# operation_9_5.py
from typing import List, Optional, Tuple
import random
import math
from functools import lru_cache
import itertools

# -----------------------------
# 基础数论与工具
# -----------------------------
def _digits(n: int) -> int:
    return len(str(abs(n)))

def _sum_digits(n: int) -> int:
    return sum(int(c) for c in str(abs(n)))

def _gcd(a: int, b: int) -> int:
    return math.gcd(a, b)

def _phi(n: int) -> int:
    if n <= 0:
        raise ValueError("phi expects positive integer")
    result = n
    x = n
    p = 2
    while p * p <= x:
        if x % p == 0:
            while x % p == 0:
                x //= p
            result -= result // p
        p += 1
    if x > 1:
        result -= result // x
    return result

def _tau(n: int) -> int:
    if n <= 0:
        raise ValueError("tau expects positive integer")
    cnt = 0
    r = int(n ** 0.5)
    for d in range(1, r + 1):
        if n % d == 0:
            cnt += 2 if d * d != n else 1
    return cnt

@lru_cache(maxsize=2048)
def _phi_cached(n: int) -> int:
    return _phi(n)

@lru_cache(maxsize=2048)
def _tau_cached(n: int) -> int:
    return _tau(n)

def _is_strict_inc(seq: List[int]) -> bool:
    return all(seq[i] < seq[i + 1] for i in range(len(seq) - 1))

# -----------------------------
# 规则选择与显示（tau 或 phi）
# -----------------------------
def choose_rule(max_digits: int, enforce_strict_order: bool, enforce_right_feasible: bool) -> Tuple[str, str, str, str]:
    """
    返回 (op_char, rule_text_short, rule_explain, op_kind)
    - tau: a 的 d(b) 次方，其中 d(b) 为 b 的正因子个数
    - phi: a 的 φ(b) 次方，其中 φ(b) 为不大于 b 且与 b 互质的正整数个数
    """
    op_chars = ["◇", "⊙"]
    # 为提升稳定性，轻微倾向 tau（指数更小、更稳定）
    kinds = ["tau", "phi", "tau", "tau"]
    op_kind = random.choice(kinds)
    ch = random.choice(op_chars)

    if op_kind == "tau":
        rt = "a 的 d(b) 次方"
        rexp = "d(b) 表示 b 的正因子个数"
    else:
        rt = "a 的 φ(b) 次方"
        rexp = "φ(b) 表示不大于 b 且与 b 互质的正整数个数"
    return ch, rt, rexp, op_kind

# -----------------------------
# 幂计算安全剪枝（位数上限预判）
# -----------------------------
def _log10_safe(a: int) -> float:
    if a <= 0:
        return 0.0
    return math.log10(a)

def pow_with_cap_fast(a: int, e: int, cap_digits: int) -> Optional[int]:
    if e < 0:
        return None
    if a == 1:
        return 1
    if e == 0:
        return 1
    t = e * _log10_safe(a)
    EPS = 1e-12
    if t + EPS >= cap_digits:
        return None
    try:
        return a ** e
    except OverflowError:
        return None

# -----------------------------
# 自定义二元运算与链式计算
# -----------------------------
def exponent_of(b: int, op_kind: str) -> int:
    if not isinstance(b, int) or b <= 0:
        raise ValueError("exponent_of expects positive integer b")
    if op_kind == "tau":
        return _tau_cached(b)
    elif op_kind == "phi":
        return _phi_cached(b)
    else:
        raise ValueError("unknown op_kind")

def apply_op(a: int, b: int, op_kind: str) -> int:
    exp = exponent_of(b, op_kind)
    return a ** exp

def compute_chain(seq: List[int], op_kind: str) -> int:
    """
    左结合：(((x1 ⋄ x2) ⋄ x3) ⋄ ...)，其中 ⋄ 由 op_kind 决定。
    """
    if not isinstance(seq, list) or len(seq) == 0:
        raise ValueError("compute_chain expects a non-empty list of positive integers")
    for v in seq:
        if not (isinstance(v, int) and v > 0):
            raise ValueError("All elements must be positive integers")
    res = seq[0]
    for i in range(1, len(seq)):
        res = apply_op(res, seq[i], op_kind)
    return res

def compute_chain_capped(seq: List[int], max_digits: int, op_kind: str) -> Optional[int]:
    if not isinstance(seq, list) or len(seq) == 0:
        return None
    for v in seq:
        if not (isinstance(v, int) and v > 0):
            return None
    res = seq[0]
    if _digits(res) > max_digits:
        return None
    for i in range(1, len(seq)):
        e = exponent_of(seq[i], op_kind)
        nxt = pow_with_cap_fast(res, e, max_digits)
        if nxt is None:
            return None
        res = nxt
    return res

def compute_right_associative_bounded(seq: List[int], max_digits: int, op_kind: str) -> Optional[int]:
    if not isinstance(seq, list) or len(seq) == 0:
        return None
    for v in seq:
        if not (isinstance(v, int) and v > 0):
            return None

    acc = seq[-1]
    if _digits(acc) > max_digits:
        return None
    for i in range(len(seq) - 2, -1, -1):
        e = exponent_of(acc, op_kind)
        acc = pow_with_cap_fast(seq[i], e, max_digits)
        if acc is None:
            return None
    return acc

def compute_right_chain(seq: List[int], max_digits: int, op_kind: str) -> int:
    v = compute_right_associative_bounded(seq, max_digits, op_kind)
    if v is None:
        raise ValueError("Right-associative value exceeds digit cap")
    return v

def chain_length(seq: List[int]) -> int:
    if not isinstance(seq, list):
        raise TypeError("chain_length expects a list")
    return len(seq)

def format_chain(seq: List[int], op_char: str = "◇") -> str:
    if not isinstance(seq, list) or len(seq) == 0:
        return ""
    if not isinstance(op_char, str) or len(op_char) == 0:
        op_char = "◇"
    return op_char.join(str(x) for x in seq)

# -----------------------------
# 邻居与唯一性判定（带严格递增约束）
# -----------------------------
def _neighbors_deterministic(seq: List[int], base_min: int, base_max: int, strict_inc: bool) -> List[List[int]]:
    L = len(seq)
    neigh: List[List[int]] = []
    # 相邻交换（仅在非严格递增下允许）
    if not strict_inc:
        for i in range(L - 1):
            cand = list(seq)
            cand[i], cand[i + 1] = cand[i + 1], cand[i]
            neigh.append(cand)
    # 单点微调
    for i in range(L):
        val = seq[i]
        candidates = [base_min, base_max]
        if val - 1 >= base_min:
            candidates.append(val - 1)
        if val + 1 <= base_max:
            candidates.append(val + 1)
        for nv in candidates:
            if nv == val:
                continue
            cand = list(seq)
            cand[i] = nv
            if strict_inc:
                if len(set(cand)) != len(cand):
                    continue
                if not _is_strict_inc(cand):
                    continue
            neigh.append(cand)
    # 去重
    uniq = []
    seen = set()
    for c in neigh:
        t = tuple(c)
        if t not in seen:
            seen.add(t)
            uniq.append(c)
    return uniq

def uniqueness_guard(seq: List[int], op_kind: str, base_min: int, base_max: int,
                     max_digits: int, strict_inc: bool) -> bool:
    target = compute_chain_capped(seq, max_digits, op_kind)
    if target is None:
        return True
    td = _digits(target)
    for cand in _neighbors_deterministic(seq, base_min, base_max, strict_inc):
        val = compute_chain_capped(cand, max_digits, op_kind)
        if val is None:
            continue
        dv = _digits(val)
        if 2 <= dv <= max_digits and dv == td and val == target:
            return False
    return True

# -----------------------------
# 生成与本地改进（多策略）
# -----------------------------
def _pick_length(min_len: int, max_len: int) -> int:
    a, b = (min_len, max_len) if min_len <= max_len else (max_len, min_len)
    return random.randint(a, b)

def _pick_value(a: int, b: int) -> int:
    lo, hi = (a, b) if a <= b else (b, a)
    return random.randint(lo, hi)

def _range_vals(a: int, b: int) -> List[int]:
    lo, hi = (a, b) if a <= b else (b, a)
    return list(range(lo, hi + 1))

def _preferred_values(op_kind: str, base_min: int, base_max: int) -> List[int]:
    vals = _range_vals(base_min, base_max)
    if op_kind == "phi":
        vals.sort(key=lambda b: (_phi_cached(b), b))
    else:
        vals.sort(key=lambda b: (_tau_cached(b), b))
    return vals

def _valid_basic(seq: List[int], base_min: int, base_max: int,
                 max_digits: int, enforce_left_diff: bool, op_kind: str,
                 strict_inc: bool, enforce_right_feasible: bool) -> bool:
    if not isinstance(seq, list) or len(seq) == 0:
        return False
    if any((not isinstance(v, int)) or v <= 0 or v < base_min or v > base_max for v in seq):
        return False
    # 规避 phi 下 e=1 的无变化步骤：禁止 b=2
    if op_kind == "phi" and any(v == 2 for v in seq):
        return False
    if strict_inc:
        if len(set(seq)) != len(seq):
            return False
        if not _is_strict_inc(seq):
            return False
    left_val = compute_chain_capped(seq, max_digits, op_kind)
    if left_val is None:
        return False
    d = _digits(left_val)
    if d > max_digits or d < 2:
        return False
    if enforce_right_feasible:
        rv = compute_right_associative_bounded(seq, max_digits, op_kind)
        if rv is None:
            return False
        dv = _digits(rv)
        if dv > max_digits or dv < 2:
            return False
    if enforce_left_diff:
        rv = compute_right_associative_bounded(seq, max_digits, op_kind)
        if rv is not None and rv == left_val:
            return False
    return True

def _refine_to_unique(seq: List[int], base_min: int, base_max: int,
                      max_digits: int, enforce_left_diff: bool, op_kind: str,
                      strict_inc: bool, enforce_right_feasible: bool) -> Optional[List[int]]:
    for cand in _neighbors_deterministic(seq, base_min, base_max, strict_inc):
        if not _valid_basic(cand, base_min, base_max, max_digits, enforce_left_diff, op_kind, strict_inc, enforce_right_feasible):
            continue
        if uniqueness_guard(cand, op_kind, base_min, base_max, max_digits, strict_inc):
            return cand
    return None

def _pattern_candidates(base_min: int, base_max: int, max_digits: int, enforce_left_diff: bool,
                        op_kind: str, strict_inc: bool, enforce_right_feasible: bool) -> List[List[int]]:
    patterns: List[List[int]] = []
    if not strict_inc:
        base_patterns = [
            [2, 2, 3], [2, 3, 2], [2, 2, 4], [3, 2, 2], [3, 3, 2], [2, 3, 3],
            [2, 2, 5], [2, 4, 2], [3, 2, 3], [2, 2, 6],
            [2, 2, 3, 3], [2, 3, 2, 3], [3, 2, 2, 3],
            [2, 2, 3, 4], [2, 3, 3, 2], [3, 2, 3, 2],
            [2, 3, 4], [2, 4, 5], [3, 3, 4]
        ]
    else:
        base_patterns = [
            [2, 3, 4], [2, 3, 5], [3, 4, 5],
            [2, 3, 6], [2, 4, 6], [3, 5, 6],
            [2, 3, 4, 5], [2, 3, 5, 6], [3, 4, 5, 6],
            [2, 3, 4, 6], [2, 4, 5, 6],
            [2, 3, 7], [2, 5, 7], [3, 5, 7]
        ]
    for p in base_patterns:
        q = []
        ok = True
        for x in p:
            if x < base_min or x > base_max:
                ok = False
                break
            q.append(x)
        if ok:
            patterns.append(q)
    return patterns

def _build_right_first(lengths: List[int], base_min: int, base_max: int, max_digits: int,
                       enforce_left_diff: bool, op_kind: str, strict_inc: bool,
                       enforce_right_feasible: bool) -> Optional[List[int]]:
    values_all = _preferred_values(op_kind, base_min, base_max)
    for L in lengths:
        attempts = 0
        max_attempts = 8000
        while attempts < max_attempts:
            attempts += 1
            seq = [0] * L
            ok_last = False
            for vL in values_all:
                if op_kind == "phi" and vL == 2:
                    continue
                if _digits(vL) > max_digits:
                    continue
                seq[-1] = vL
                ok_last = True
                break
            if not ok_last:
                continue
            acc = seq[-1]
            feasible = True
            for i in range(L - 2, -1, -1):
                if strict_inc:
                    upper = seq[i + 1] - 1
                    cands = [v for v in values_all if v <= upper and v not in seq]
                else:
                    cands = list(values_all)
                picked = None
                for v in cands:
                    if op_kind == "phi" and v == 2:
                        continue
                    e = exponent_of(acc, op_kind)
                    nxt = pow_with_cap_fast(v, e, max_digits)
                    if nxt is None:
                        continue
                    picked = v
                    acc = nxt
                    break
                if picked is None:
                    feasible = False
                    break
                seq[i] = picked
            if not feasible:
                continue
            if enforce_right_feasible:
                rv = compute_right_associative_bounded(seq, max_digits, op_kind)
                if rv is None:
                    continue
            if not _valid_basic(seq, base_min, base_max, max_digits, enforce_left_diff, op_kind, strict_inc, enforce_right_feasible):
                continue
            if uniqueness_guard(seq, op_kind, base_min, base_max, max_digits, strict_inc):
                return seq
    return None

def _exhaustive_strict_inc_search(lengths: List[int], base_min: int, base_max: int,
                                  max_digits: int, enforce_left_diff: bool, op_kind: str,
                                  enforce_right_feasible: bool) -> Optional[List[int]]:
    values_all = _range_vals(base_min, base_max)
    for L in sorted(lengths):
        for comb in itertools.combinations(values_all, L):
            seq = list(comb)
            if not _valid_basic(seq, base_min, base_max, max_digits, enforce_left_diff, op_kind, True, enforce_right_feasible):
                continue
            if uniqueness_guard(seq, op_kind, base_min, base_max, max_digits, True):
                return seq
    return None

def _exhaustive_nonstrict_small_search(lengths: List[int], base_min: int, base_max: int,
                                       max_digits: int, enforce_left_diff: bool, op_kind: str,
                                       enforce_right_feasible: bool) -> Optional[List[int]]:
    values_all = _range_vals(base_min, base_max)
    for L in sorted(lengths):
        if L > 4:
            continue
        for prod in itertools.product(values_all, repeat=L):
            seq = list(prod)
            if not _valid_basic(seq, base_min, base_max, max_digits, enforce_left_diff, op_kind, False, enforce_right_feasible):
                continue
            if uniqueness_guard(seq, op_kind, base_min, base_max, max_digits, False):
                return seq
    return None

def _construct_feasible_chain_preferred(lengths: List[int], base_min: int, base_max: int,
                                        max_digits: int, enforce_left_diff: bool, op_kind: str,
                                        strict_inc: bool, enforce_right_feasible: bool) -> Optional[List[int]]:
    vals = _preferred_values(op_kind, base_min, base_max)
    for L in lengths:
        for first in vals:
            if op_kind == "phi" and first == 2:
                continue
            if _digits(first) > max_digits:
                continue
            seq = [first]
            cur = first
            ok = True
            while len(seq) < L:
                chosen = None
                for v in vals:
                    if op_kind == "phi" and v == 2:
                        continue
                    if strict_inc:
                        if v <= seq[-1] or v in seq:
                            continue
                    e = exponent_of(v, op_kind)
                    nxt = pow_with_cap_fast(cur, e, max_digits)
                    if nxt is None:
                        continue
                    if enforce_right_feasible:
                        rv = compute_right_associative_bounded(seq + [v], max_digits, op_kind)
                        if rv is None:
                            continue
                    chosen = v
                    cur = nxt
                    break
                if chosen is None:
                    ok = False
                    break
                seq.append(chosen)
            if ok and _valid_basic(seq, base_min, base_max, max_digits, enforce_left_diff, op_kind, strict_inc, enforce_right_feasible) \
               and uniqueness_guard(seq, op_kind, base_min, base_max, max_digits, strict_inc):
                return seq
    return None

def _curated_fallback(lengths: List[int], base_min: int, base_max: int,
                      max_digits: int, enforce_left_diff: bool, op_kind: str,
                      strict_inc: bool, enforce_right_feasible: bool) -> Optional[List[int]]:
    """
    保底小规模枚举：优先使用指数较小的 b 值集合进行尝试，保证高概率可行。
    """
    vals = _preferred_values(op_kind, base_min, base_max)
    core_vals = vals[:5] if len(vals) >= 5 else vals
    for L in sorted(lengths):
        if strict_inc:
            for comb in itertools.combinations(core_vals, L):
                if op_kind == "phi" and 2 in comb:
                    continue
                seq = list(comb)
                if not _valid_basic(seq, base_min, base_max, max_digits, enforce_left_diff, op_kind, True, enforce_right_feasible):
                    continue
                if uniqueness_guard(seq, op_kind, base_min, base_max, max_digits, True):
                    return seq
        else:
            small_pool = core_vals[:4] if len(core_vals) > 4 else core_vals
            for prod in itertools.product(small_pool, repeat=L):
                if op_kind == "phi" and any(v == 2 for v in prod):
                    continue
                seq = list(prod)
                if not _valid_basic(seq, base_min, base_max, max_digits, enforce_left_diff, op_kind, False, enforce_right_feasible):
                    continue
                if uniqueness_guard(seq, op_kind, base_min, base_max, max_digits, False):
                    return seq
    return None

def _exhaustive_full_search(lengths: List[int], base_min: int, base_max: int,
                            max_digits: int, enforce_left_diff: bool, op_kind: str,
                            strict_inc: bool, enforce_right_feasible: bool) -> Optional[List[int]]:
    """
    全空间穷举兜底：先找唯一性通过的候选，若没有，则返回第一个满足基本可行性的候选，绝不抛异常。
    """
    values_all = _range_vals(base_min, base_max)
    unique_candidate: Optional[List[int]] = None
    feasible_candidate: Optional[List[int]] = None
    for L in sorted(lengths):
        if strict_inc:
            iter_space = itertools.combinations(values_all, L)
        else:
            iter_space = itertools.product(values_all, repeat=L)
        for tpl in iter_space:
            seq = list(tpl)
            if not _valid_basic(seq, base_min, base_max, max_digits, enforce_left_diff, op_kind, strict_inc, enforce_right_feasible):
                continue
            # 优先返回唯一性通过的解
            if uniqueness_guard(seq, op_kind, base_min, base_max, max_digits, strict_inc):
                unique_candidate = seq
                return unique_candidate
            # 记录一个可行解，若最终没有唯一，则返回它
            if feasible_candidate is None:
                feasible_candidate = seq
    return feasible_candidate

def generate_chain(min_len: int, max_len: int, base_min: int, base_max: int,
                   max_digits: int, enforce_left_diff: bool, op_kind: str,
                   enforce_strict_order: bool, enforce_right_feasible: bool) -> List[int]:
    strict_inc = bool(enforce_strict_order)

    values_all = _range_vals(base_min, base_max)
    range_size = len(values_all)
    lengths = list(range(min_len, max_len + 1)) if min_len <= max_len else list(range(max_len, min_len + 1))
    if strict_inc:
        lengths = [L for L in lengths if L <= range_size]
        if not lengths:
            if range_size >= 3:
                lengths = [min(range_size, max(min_len, 3))]
            else:
                lengths = [min_len]
    lengths.sort()

    right_first_seq = _build_right_first(lengths, base_min, base_max, max_digits, enforce_left_diff, op_kind, strict_inc, enforce_right_feasible)
    if right_first_seq is not None:
        return right_first_seq

    for cand in _pattern_candidates(base_min, base_max, max_digits, enforce_left_diff, op_kind, strict_inc, enforce_right_feasible):
        if len(cand) < min(lengths) or len(cand) > max(lengths):
            continue
        if not _valid_basic(cand, base_min, base_max, max_digits, enforce_left_diff, op_kind, strict_inc, enforce_right_feasible):
            continue
        if uniqueness_guard(cand, op_kind, base_min, base_max, max_digits, strict_inc):
            return cand

    pref_seq = _construct_feasible_chain_preferred(lengths, base_min, base_max, max_digits, enforce_left_diff, op_kind, strict_inc, enforce_right_feasible)
    if pref_seq is not None:
        return pref_seq

    values = _preferred_values(op_kind, base_min, base_max)

    NODE_LIMIT = 600000
    node_cnt = 0

    def dfs_build(L: int) -> Optional[List[int]]:
        nonlocal node_cnt
        start_vals = list(values)
        for first in start_vals:
            if op_kind == "phi" and first == 2:
                continue
            if _digits(first) > max_digits:
                continue
            seq = [first]
            res = first
            node_cnt += 1
            if node_cnt > NODE_LIMIT:
                return None
            st = [(seq, res)]
            while st:
                cur_seq, cur_res = st.pop()
                if len(cur_seq) == L:
                    if _valid_basic(cur_seq, base_min, base_max, max_digits, enforce_left_diff, op_kind, strict_inc, enforce_right_feasible) and \
                       uniqueness_guard(cur_seq, op_kind, base_min, base_max, max_digits, strict_inc):
                        return cur_seq
                    continue
                cand_vals = list(values)
                last_v = cur_seq[-1]
                for v in cand_vals:
                    node_cnt += 1
                    if node_cnt > NODE_LIMIT:
                        return None
                    if op_kind == "phi" and v == 2:
                        continue
                    if strict_inc:
                        if v <= last_v or v in cur_seq:
                            continue
                    e = exponent_of(v, op_kind)
                    nxt = pow_with_cap_fast(cur_res, e, max_digits)
                    if nxt is None:
                        continue
                    st.append((cur_seq + [v], nxt))
        return None

    def greedy_build(L: int) -> Optional[List[int]]:
        starts = list(values)
        for first in starts:
            if op_kind == "phi" and first == 2:
                continue
            if _digits(first) > max_digits:
                continue
            seq = [first]
            cur = first
            ok = True
            while len(seq) < L:
                candidates = list(values)
                chosen = None
                for v in candidates:
                    if op_kind == "phi" and v == 2:
                        continue
                    if strict_inc:
                        if v <= seq[-1] or v in seq:
                            continue
                    e = exponent_of(v, op_kind)
                    nxt = pow_with_cap_fast(cur, e, max_digits)
                    if nxt is None:
                        continue
                    chosen = v
                    cur = nxt
                    break
                if chosen is None:
                    ok = False
                    break
                seq.append(chosen)
            if ok and _valid_basic(seq, base_min, base_max, max_digits, enforce_left_diff, op_kind, strict_inc, enforce_right_feasible) \
               and uniqueness_guard(seq, op_kind, base_min, base_max, max_digits, strict_inc):
                return seq
        return None

    for L in lengths:
        res = dfs_build(L)
        if res is not None:
            return res
        res_g = greedy_build(L)
        if res_g is not None:
            return res_g

    attempts = 0
    hard_cap = 100000
    candidate_pool: List[List[int]] = []

    while attempts < hard_cap:
        attempts += 1
        L_raw = _pick_length(min_len, max_len)
        L = min(L_raw, range_size) if strict_inc else L_raw
        if strict_inc and L < 3:
            continue
        if strict_inc:
            pool = [v for v in values if not (op_kind == "phi" and v == 2)]
            if len(pool) < L:
                continue
            seq = sorted(pool[:L])
        else:
            seq = []
            for _ in range(L):
                v = random.choice(values)
                while op_kind == "phi" and v == 2:
                    v = random.choice(values)
                seq.append(v)
        if not _valid_basic(seq, base_min, base_max, max_digits, enforce_left_diff, op_kind, strict_inc, enforce_right_feasible):
            continue
        if uniqueness_guard(seq, op_kind, base_min, base_max, max_digits, strict_inc):
            return seq
        candidate_pool.append(seq)

        if attempts % 256 == 0:
            for cand in reversed(candidate_pool[-128:]):
                refined = _refine_to_unique(cand, base_min, base_max, max_digits, enforce_left_diff, op_kind, strict_inc, enforce_right_feasible)
                if refined is not None:
                    return refined

    for cand in candidate_pool:
        refined = _refine_to_unique(cand, base_min, base_max, max_digits, enforce_left_diff, op_kind, strict_inc, enforce_right_feasible)
        if refined is not None:
            return refined

    # -------- 全空间穷举兜底：优先唯一，否则首个可行 --------
    fb2 = _exhaustive_full_search(lengths, base_min, base_max, max_digits, enforce_left_diff, op_kind, strict_inc, enforce_right_feasible)
    if fb2 is not None:
        return fb2

    raise RuntimeError("Failed to generate a unique valid chain within time/attempt limits.")

# -----------------------------
# 答案生成与验证
# -----------------------------
def is_valid_answer_ex(seq: List[int], ans: int, max_digits: int, enforce_left_diff: bool,
                       op_kind: str, base_min: int, base_max: int) -> bool:
    if not isinstance(ans, int):
        return False
    # 基本域检查与 phi=2 排除（生成时的约束亦用于校验）
    if any((not isinstance(v, int)) or v < base_min or v > base_max for v in seq):
        return False
    if op_kind == "phi" and any(v == 2 for v in seq):
        return False
    left_val = compute_chain_capped(seq, max_digits, op_kind)
    if left_val is None:
        return False
    if ans != left_val:
        return False
    if _digits(ans) > max_digits or _digits(ans) < 2:
        return False
    if enforce_left_diff:
        rv = compute_right_associative_bounded(seq, max_digits, op_kind)
        if rv is not None and rv == ans:
            return False
    # 不再强制邻域唯一性；题目答案由给定表达式唯一决定
    return True

def is_valid_right_value(seq: List[int], ans: int, max_digits: int, op_kind: str) -> bool:
    if not isinstance(ans, int):
        return False
    rv = compute_right_associative_bounded(seq, max_digits, op_kind)
    if rv is None:
        return False
    if ans != rv:
        return False
    d = _digits(ans)
    return 2 <= d <= max_digits

def abs_diff_lr(seq: List[int], max_digits: int, op_kind: str) -> int:
    left = compute_chain_capped(seq, max_digits, op_kind)
    right = compute_right_associative_bounded(seq, max_digits, op_kind)
    if left is None or right is None:
        raise ValueError("Either left or right value exceeds digit cap")
    return abs(left - right)

def is_valid_abs_diff(seq: List[int], ans: int, max_digits: int, op_kind: str, enforce_left_diff: bool) -> bool:
    if not isinstance(ans, int):
        return False
    try:
        diff = abs_diff_lr(seq, max_digits, op_kind)
    except Exception:
        return False
    if ans != diff:
        return False
    if enforce_left_diff and diff == 0:
        return False
    return True

def combined_answer(seq: List[int], max_digits: int, op_kind: str) -> str:
    left = compute_chain_capped(seq, max_digits, op_kind)
    right = compute_right_associative_bounded(seq, max_digits, op_kind)
    if left is None or right is None:
        raise ValueError("Either left or right value exceeds digit cap")
    diff = abs(left - right)
    return f"{left}===={right}===={diff}"

def is_valid_combined_answer(seq: List[int], max_digits: int, enforce_left_diff: bool,
                             op_kind: str, base_min: int, base_max: int, ans: str) -> bool:
    if not isinstance(ans, str):
        return False
    parts = ans.split("====")
    if len(parts) != 3:
        return False
    try:
        L = int(parts[0].strip())
        R = int(parts[1].strip())
        D = int(parts[2].strip())
    except Exception:
        return False
    if not is_valid_answer_ex(seq, L, max_digits, enforce_left_diff, op_kind, base_min, base_max):
        return False
    if not is_valid_right_value(seq, R, max_digits, op_kind):
        return False
    if not is_valid_abs_diff(seq, D, max_digits, op_kind, enforce_left_diff):
        return False
    return D == abs(L - R)

def power_op(a: int, b: int) -> int:
    if not (isinstance(a, int) and isinstance(b, int)):
        raise TypeError("power_op expects integer arguments")
    if a <= 0 or b <= 0:
        raise ValueError("power_op expects positive integers")
    return a ** b