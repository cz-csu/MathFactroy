# operation_13_8.py
import random
from typing import Optional, List, Dict, Any

def build_mask(w: int, m: int) -> int:
    """
    在 w 位内构造恰有 m 个置位的随机掩码，确保非零。
    """
    if w <= 0:
        return 1
    m_eff = max(1, min(m, w))
    positions = random.sample(range(w), m_eff)
    mask = 0
    for p in positions:
        mask |= (1 << p)
    if mask == 0:
        mask = 1
    return mask

def popcount(v: int) -> int:
    """
    计算整数 v 的二进制位 1 的个数。
    """
    try:
        return v.bit_count()
    except AttributeError:
        cnt = 0
        x = v
        while x:
            x &= (x - 1)
            cnt += 1
        return cnt

# ========================
# 兼容保留的无掩码与掩码版本（基础）
# ========================
def solve_x_for_xor_sum(a: int, b: int, c: int, d: int, limit: int = 2048) -> Optional[int]:
    rhs = c ^ d
    for x in range(limit):
        if (a ^ x) + (x ^ b) == rhs:
            return x
    return None

def has_unique_solution(a: int, b: int, c: int, d: int, limit: int = 2048) -> bool:
    rhs = c ^ d
    count = 0
    for x in range(limit):
        if (a ^ x) + (x ^ b) == rhs:
            count += 1
            if count > 1:
                return False
    return count == 1

def solve_x_string(a: int, b: int, c: int, d: int, limit: int = 2048) -> str:
    x = solve_x_for_xor_sum(a, b, c, d, limit)
    if x is None:
        return '[[No solution]]'
    return f'[[{x}]]'

def solve_x_for_xor_sum_with_mask(a: int, b: int, c: int, d: int,
                                  limit: int, mask: int, t: int) -> Optional[int]:
    rhs = c ^ d
    for x in range(limit):
        if ((a ^ x) + (x ^ b) == rhs) and ((x & mask) == t):
            return x
    return None

def has_unique_solution_with_mask(a: int, b: int, c: int, d: int,
                                  limit: int, mask: int, t: int) -> bool:
    rhs = c ^ d
    count = 0
    for x in range(limit):
        if ((a ^ x) + (x ^ b) == rhs) and ((x & mask) == t):
            count += 1
            if count > 1:
                return False
    return count == 1

def solve_x_string_with_mask(a: int, b: int, c: int, d: int,
                             limit: int, mask: int, t: int) -> str:
    x = solve_x_for_xor_sum_with_mask(a, b, c, d, limit, mask, t)
    if x is None:
        return '[[No solution]]'
    return f'[[{x}]]'

# ========================
# 泛化后的多约束支持（强化版）
# ========================

def build_constraints(w: int, limit: int, x_true: int, mask: int, t_mask: int,
                      extra_cond_num: int, a: int, b: int) -> List[Dict[str, Any]]:
    """
    随机生成约束列表。始终包含 mask_eq 约束，其余在下列类型中随机选取若干：
    - mod_eq: {'type': 'mod_eq', 'base': B, 't': x_true % B}
    - bit_eq: {'type': 'bit_eq', 'pos': P, 'val': ((x_true >> P) & 1)}
    - parity_on_mask: {'type': 'parity_on_mask', 'mask': M2, 'parity': popcount(x_true & M2) % 2}
    - pop_mod_eq: {'type': 'pop_mod_eq', 'base': Bp, 't': popcount(x_true) % Bp}
    - shift_mask_eq: {'type': 'shift_mask_eq', 'shift': s, 'mask': M3, 't': ((x_true >> s) & M3)}
    - xor_mod_eq: {'type': 'xor_mod_eq', 'anchor': A, 'base': Bx, 't': ((x_true ^ A) % Bx)}
    - range_hint: {'type': 'range_hint', 'lo': L, 'hi': H}  # L <= x_true <= H
    - bit_xor_pair: {'type': 'bit_xor_pair', 'p': P, 'q': Q, 't': (((x_true >> P) & 1) ^ ((x_true >> Q) & 1))}
    """
    constraints: List[Dict[str, Any]] = []
    # 基础掩码等式约束（必选）
    constraints.append({'type': 'mask_eq', 'mask': mask, 't': t_mask})

    # 候选类型池（随机打乱）
    candidate_types = [
        'mod_eq', 'bit_eq', 'parity_on_mask',
        'pop_mod_eq', 'shift_mask_eq', 'xor_mod_eq',
        'range_hint', 'bit_xor_pair'
    ]
    random.shuffle(candidate_types)

    # 实际选择的约束数量
    num_to_pick = max(0, min(extra_cond_num, len(candidate_types)))
    pick_types = candidate_types[:num_to_pick]

    # 辅助参数
    anchor = a ^ b

    for t in pick_types:
        if t == 'mod_eq':
            base_candidates = list(range(3, max(4, min(2 ** min(w, 6), max(4, limit // 2)))))
            if not base_candidates:
                base_candidates = [3, 4, 5]
            base = random.choice(base_candidates)
            constraints.append({'type': 'mod_eq', 'base': base, 't': x_true % base})

        elif t == 'bit_eq':
            pos = random.randint(0, max(0, w - 1))
            val = (x_true >> pos) & 1
            constraints.append({'type': 'bit_eq', 'pos': pos, 'val': val})

        elif t == 'parity_on_mask':
            m2_bits = random.randint(1, max(1, min(4, w)))
            m2 = build_mask(w, m2_bits)
            parity = popcount(x_true & m2) % 2
            constraints.append({'type': 'parity_on_mask', 'mask': m2, 'parity': parity})

        elif t == 'pop_mod_eq':
            # 二进制 1 的个数对 3 或 4 取模
            base = random.choice([3, 4])
            constraints.append({'type': 'pop_mod_eq', 'base': base, 't': popcount(x_true) % base})

        elif t == 'shift_mask_eq':
            # 右移 s 位后与掩码 M3 的按位与等于 t
            s = random.randint(1, max(1, w // 2))
            m3_bits = random.randint(1, max(1, min(4, w)))
            m3 = build_mask(w, m3_bits)
            t_val = (x_true >> s) & m3
            constraints.append({'type': 'shift_mask_eq', 'shift': s, 'mask': m3, 't': t_val})

        elif t == 'xor_mod_eq':
            # (X ^ anchor) % base == t
            base_candidates = [3, 4, 5, 7, 8]
            base = random.choice(base_candidates)
            t_val = (x_true ^ anchor) % base
            constraints.append({'type': 'xor_mod_eq', 'anchor': anchor, 'base': base, 't': t_val})

        elif t == 'range_hint':
            # 在 limit 内给一个不太紧的范围，确保包含 x_true
            width = max(2, min(limit // random.choice([8, 16, 32]), 2 ** (w - 3)))
            lo = max(0, x_true - random.randint(0, width))
            hi = min(limit - 1, lo + width + random.randint(0, width))
            lo = min(lo, x_true)
            hi = max(hi, x_true)
            constraints.append({'type': 'range_hint', 'lo': lo, 'hi': hi})

        elif t == 'bit_xor_pair':
            # 两个比特位的异或关系
            p = random.randint(0, max(0, w - 1))
            q = random.randint(0, max(0, w - 1))
            while q == p and w > 1:
                q = random.randint(0, max(0, w - 1))
            t_val = ((x_true >> p) & 1) ^ ((x_true >> q) & 1)
            constraints.append({'type': 'bit_xor_pair', 'p': p, 'q': q, 't': t_val})

    return constraints

def format_constraints(constraints: List[Dict[str, Any]]) -> List[str]:
    """
    将约束结构转为中文可读文本列表：
    - 掩码等式：X 与 M 的按位与等于 T
    - 模余：X 除以 B 的余数等于 R
    - 指定位：按二进制从低位起计第 P 位比特的值等于 V
    - 掩码奇偶：X 在掩码 M2 指示位上的 1 的个数与 2 取模的结果等于 E
    - 二进制 1 的个数取模：X 的二进制 1 的个数与 B 取模的结果等于 T
    - 右移掩码：X 右移 S 位后与掩码 M 的按位与等于 T
    - 异或取模：X 与锚值 A 的异或后再与 B 取模的结果等于 T，锚值 A 由 a 与 b 的异或得到
    - 范围提示：X 属于闭区间 [L, H]
    - 比特异或：按二进制从低位起计第 P 位与第 Q 位的异或结果等于 T
    """
    texts: List[str] = []
    for c in constraints:
        t = c.get('type')
        if t == 'mask_eq':
            texts.append(f'X 与 {c["mask"]} 的按位与等于 {c["t"]}')
        elif t == 'mod_eq':
            texts.append(f'X 除以 {c["base"]} 的余数等于 {c["t"]}')
        elif t == 'bit_eq':
            texts.append(f'按二进制从低位起计第 {c["pos"]} 位比特的值等于 {c["val"]}')
        elif t == 'parity_on_mask':
            texts.append(f'X 在掩码 {c["mask"]} 指示位上的 1 的个数与 2 取模的结果等于 {c["parity"]}')
        elif t == 'pop_mod_eq':
            texts.append(f'X 的二进制 1 的个数与 {c["base"]} 取模的结果等于 {c["t"]}')
        elif t == 'shift_mask_eq':
            texts.append(f'X 右移 {c["shift"]} 位后与掩码 {c["mask"]} 的按位与等于 {c["t"]}')
        elif t == 'xor_mod_eq':
            texts.append(f'X 与锚值 {c["anchor"]} 的异或后再与 {c["base"]} 取模的结果等于 {c["t"]}')
        elif t == 'range_hint':
            texts.append(f'X 属于闭区间 [{c["lo"]}, {c["hi"]}]')
        elif t == 'bit_xor_pair':
            texts.append(f'按二进制从低位起计第 {c["p"]} 位与第 {c["q"]} 位的异或结果等于 {c["t"]}')
        else:
            texts.append('未定义约束')
    return texts

def evaluate_constraints(x: int, constraints: List[Dict[str, Any]]) -> bool:
    """
    判断 x 是否满足给定的约束列表。
    """
    for c in constraints:
        t = c.get('type')
        if t == 'mask_eq':
            if (x & int(c['mask'])) != int(c['t']):
                return False
        elif t == 'mod_eq':
            if (x % int(c['base'])) != int(c['t']):
                return False
        elif t == 'bit_eq':
            pos = int(c['pos'])
            val = int(c['val'])
            if ((x >> pos) & 1) != val:
                return False
        elif t == 'parity_on_mask':
            m2 = int(c['mask'])
            parity = int(c['parity'])
            if (popcount(x & m2) % 2) != parity:
                return False
        elif t == 'pop_mod_eq':
            base = int(c['base'])
            tval = int(c['t'])
            if (popcount(x) % base) != tval:
                return False
        elif t == 'shift_mask_eq':
            s = int(c['shift'])
            m3 = int(c['mask'])
            tval = int(c['t'])
            if ((x >> s) & m3) != tval:
                return False
        elif t == 'xor_mod_eq':
            anchor = int(c['anchor'])
            base = int(c['base'])
            tval = int(c['t'])
            if ((x ^ anchor) % base) != tval:
                return False
        elif t == 'range_hint':
            lo = int(c['lo'])
            hi = int(c['hi'])
            if not (lo <= x <= hi):
                return False
        elif t == 'bit_xor_pair':
            p = int(c['p'])
            q = int(c['q'])
            tval = int(c['t'])
            if ((((x >> p) & 1) ^ ((x >> q) & 1)) != tval):
                return False
        else:
            return False
    return True

def solve_x_for_xor_sum_with_constraints(a: int, b: int, c: int, d: int,
                                         limit: int, k: int,
                                         constraints: List[Dict[str, Any]]) -> Optional[int]:
    """
    在 [0, limit) 中暴力求解 (a ^ X) + k * (X ^ b) = (c ^ d) 且满足约束列表的 X。
    返回首个解，否则返回 None。
    """
    rhs = c ^ d
    for x in range(limit):
        if ((a ^ x) + k * (x ^ b) == rhs) and evaluate_constraints(x, constraints):
            return x
    return None

def has_unique_solution_with_constraints(a: int, b: int, c: int, d: int,
                                         limit: int, k: int,
                                         constraints: List[Dict[str, Any]]) -> bool:
    """
    检查是否恰有一个 X 满足：
      (a ^ X) + k * (X ^ b) = (c ^ d)
      以及全部约束列表。
    若发现第二个解即刻返回 False，加速验证。
    """
    rhs = c ^ d
    count = 0
    for x in range(limit):
        if ((a ^ x) + k * (x ^ b) == rhs) and evaluate_constraints(x, constraints):
            count += 1
            if count > 1:
                return False
    return count == 1

def solve_x_string_with_constraints(a: int, b: int, c: int, d: int,
                                    limit: int, k: int,
                                    constraints: List[Dict[str, Any]]) -> str:
    """
    返回标准答案字符串 [[X]]，若无解返回 [[No solution]]。
    """
    x = solve_x_for_xor_sum_with_constraints(a, b, c, d, limit, k, constraints)
    if x is None:
        return '[[No solution]]'
    return f'[[{x}]]'