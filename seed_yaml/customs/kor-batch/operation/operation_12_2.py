# operation_12_6.py

from typing import List, Tuple, Dict, Any
import math
import random


def _rel_ok(val: int, rel: int, rhs: int) -> bool:
    """
    Evaluate val rel rhs where rel is coded as:
      0 -> <=
      1 -> ==
      2 -> >=
    """
    if rel == 0:
        return val <= rhs
    if rel == 1:
        return val == rhs
    if rel == 2:
        return val >= rhs
    return False


def _valid_pair_general(
    a: int,
    b: int,
    # remainder rules
    rem_count: int,
    rem_modes: List[int],
    rem_rels: List[int],
    rem_rhs: List[int],
    rem_t: List[int],
    # linear rules
    lin_count: int,
    lin_p1: List[int],
    lin_p2: List[int],
    lin_rels: List[int],
    lin_cap: List[int],
    # modular rules
    mod_count: int,
    mod_alpha: List[int],
    mod_beta: List[int],
    mod_m: List[int],
    mod_rels: List[int],
    mod_rhs: List[int],
    # boolean/other rules
    gcd_eq1: bool,
    parity_a: int,
    parity_b: int,
    dv_count: int,
    dv_var: List[int],
    dv_div: List[int],
    # new: weighted bands
    band_count: int,
    band_w1: List[int],
    band_w2: List[int],
    band_L: List[int],
    band_U: List[int],
    # new: ratio bound b // a <= ratio_cap if enabled
    ratio_on: bool,
    ratio_cap: int,
    # new: parity mixing: 0 none, 1 same parity, 2 different parity
    mix_parity: int,
    # new: shifted gcd constraint
    gcd_shift_on: bool,
    gcd_shift_k: int,
    # new: conditional rules
    cond_count: int,
    cond_type: List[int],       # 0,1,2
    cond_r: List[int],
    cond_s: List[int],
    cond_rel: List[int],
    cond_rhs: List[int],
    cond_lin_p1: List[int],
    cond_lin_p2: List[int],
    cond_lin_cap: List[int],
) -> bool:
    """
    Check if (a,b) satisfies all randomized rules and new composite constraints.
    """
    if a < 1 or b < 1:
        return False

    # Parity constraints for individual a,b
    if parity_a == 1 and (a % 2 != 0):
        return False
    if parity_a == 2 and (a % 2 != 1):
        return False
    if parity_b == 1 and (b % 2 != 0):
        return False
    if parity_b == 2 and (b % 2 != 1):
        return False

    # Parity mixing constraint
    if mix_parity == 1 and ((a ^ b) & 1) != 0:
        return False
    if mix_parity == 2 and ((a ^ b) & 1) == 0:
        return False

    # Ratio bound when enabled
    if ratio_on:
        # a >= 1 ensured
        if b // a > ratio_cap:
            return False

    # Divisibility constraints
    for i in range(dv_count):
        d = dv_div[i]
        if d <= 0:
            return False
        if dv_var[i] == 0:
            if a % d != 0:
                return False
        else:
            if b % d != 0:
                return False

    # Remainder rules
    for i in range(rem_count):
        mode = rem_modes[i]
        if mode == 0:
            # a % b, require b >= 1 (already ensured by variable domain)
            if b <= 0:
                return False
            r = a % b
        elif mode == 1:
            if a <= 0:
                return False
            r = b % a
        else:
            t = rem_t[i]
            if t <= 0:
                return False
            r = a % t
        if not _rel_ok(r, rem_rels[i], rem_rhs[i]):
            return False

    # Linear rules
    for i in range(lin_count):
        val = lin_p1[i] * a + lin_p2[i] * b
        if not _rel_ok(val, lin_rels[i], lin_cap[i]):
            return False

    # Modular rules
    for i in range(mod_count):
        m = mod_m[i]
        if m <= 0:
            return False
        val = (mod_alpha[i] * a + mod_beta[i] * b) % m
        if not _rel_ok(val, mod_rels[i], mod_rhs[i]):
            return False

    # Weighted band constraints
    for i in range(band_count):
        L = band_L[i]
        U = band_U[i]
        if L > U:
            return False
        val = band_w1[i] * a + band_w2[i] * b
        if not (L <= val <= U):
            return False

    # Shifted gcd constraint
    if gcd_shift_on and math.gcd(a + gcd_shift_k, b) != 1:
        return False

    # Conditional rules
    for i in range(cond_count):
        typ = cond_type[i]
        r = cond_r[i] if i < len(cond_r) else 1
        # type 0: if a%r==0 then b%s rel rhs
        if typ == 0:
            if r <= 0:
                return False
            if a % r == 0:
                s = cond_s[i]
                if s <= 0:
                    return False
                vv = b % s
                if not _rel_ok(vv, cond_rel[i], cond_rhs[i]):
                    return False
        # type 1: if b%r==0 then a%s rel rhs
        elif typ == 1:
            if r <= 0:
                return False
            if b % r == 0:
                s = cond_s[i]
                if s <= 0:
                    return False
                vv = a % s
                if not _rel_ok(vv, cond_rel[i], cond_rhs[i]):
                    return False
        # type 2: if (a+b)%r==0 then p1*a+p2*b rel cap
        else:
            if r <= 0:
                return False
            if (a + b) % r == 0:
                p1 = cond_lin_p1[i]
                p2 = cond_lin_p2[i]
                cap = cond_lin_cap[i]
                vv = p1 * a + p2 * b
                if not _rel_ok(vv, cond_rel[i], cap):
                    return False

    # gcd constraint
    if gcd_eq1 and math.gcd(a, b) != 1:
        return False

    return True


def list_valid_pairs_ext(
    a_upper: int,
    b_upper: int,
    # remainder rules
    rem_count: int,
    rem_modes: List[int],
    rem_rels: List[int],
    rem_rhs: List[int],
    rem_t: List[int],
    # linear rules
    lin_count: int,
    lin_p1: List[int],
    lin_p2: List[int],
    lin_rels: List[int],
    lin_cap: List[int],
    # modular rules
    mod_count: int,
    mod_alpha: List[int],
    mod_beta: List[int],
    mod_m: List[int],
    mod_rels: List[int],
    mod_rhs: List[int],
    # boolean/other rules
    gcd_eq1: bool,
    parity_a: int,
    parity_b: int,
    dv_count: int,
    dv_var: List[int],
    dv_div: List[int],
    # new bands
    band_count: int,
    band_w1: List[int],
    band_w2: List[int],
    band_L: List[int],
    band_U: List[int],
    # ratio
    ratio_on: bool,
    ratio_cap: int,
    # parity mixing
    mix_parity: int,
    # shifted gcd
    gcd_shift_on: bool,
    gcd_shift_k: int,
    # conditional rules
    cond_count: int,
    cond_type: List[int],
    cond_r: List[int],
    cond_s: List[int],
    cond_rel: List[int],
    cond_rhs: List[int],
    cond_lin_p1: List[int],
    cond_lin_p2: List[int],
    cond_lin_cap: List[int],
) -> List[Tuple[int, int]]:
    """
    Enumerate all valid (a,b) under randomized rules; return sorted lex order.
    """
    if a_upper < 1 or b_upper < 1:
        return []
    res: List[Tuple[int, int]] = []
    for a in range(1, a_upper + 1):
        for b in range(1, b_upper + 1):
            if _valid_pair_general(
                a, b,
                rem_count, rem_modes, rem_rels, rem_rhs, rem_t,
                lin_count, lin_p1, lin_p2, lin_rels, lin_cap,
                mod_count, mod_alpha, mod_beta, mod_m, mod_rels, mod_rhs,
                gcd_eq1, parity_a, parity_b, dv_count, dv_var, dv_div,
                band_count, band_w1, band_w2, band_L, band_U,
                ratio_on, ratio_cap,
                mix_parity,
                gcd_shift_on, gcd_shift_k,
                cond_count, cond_type, cond_r, cond_s, cond_rel, cond_rhs,
                cond_lin_p1, cond_lin_p2, cond_lin_cap
            ):
                res.append((a, b))
    res.sort(key=lambda t: (t[0], t[1]))
    return res


def compute_min_max_sum_ext(
    a_upper: int,
    b_upper: int,
    rem_count: int,
    rem_modes: List[int],
    rem_rels: List[int],
    rem_rhs: List[int],
    rem_t: List[int],
    lin_count: int,
    lin_p1: List[int],
    lin_p2: List[int],
    lin_rels: List[int],
    lin_cap: List[int],
    mod_count: int,
    mod_alpha: List[int],
    mod_beta: List[int],
    mod_m: List[int],
    mod_rels: List[int],
    mod_rhs: List[int],
    gcd_eq1: bool,
    parity_a: int,
    parity_b: int,
    dv_count: int,
    dv_var: List[int],
    dv_div: List[int],
    band_count: int,
    band_w1: List[int],
    band_w2: List[int],
    band_L: List[int],
    band_U: List[int],
    ratio_on: bool,
    ratio_cap: int,
    mix_parity: int,
    gcd_shift_on: bool,
    gcd_shift_k: int,
    cond_count: int,
    cond_type: List[int],
    cond_r: List[int],
    cond_s: List[int],
    cond_rel: List[int],
    cond_rhs: List[int],
    cond_lin_p1: List[int],
    cond_lin_p2: List[int],
    cond_lin_cap: List[int],
) -> List[int]:
    """
    Return [min(a+b), max(a+b)] among valid pairs.
    """
    pairs = list_valid_pairs_ext(
        a_upper, b_upper,
        rem_count, rem_modes, rem_rels, rem_rhs, rem_t,
        lin_count, lin_p1, lin_p2, lin_rels, lin_cap,
        mod_count, mod_alpha, mod_beta, mod_m, mod_rels, mod_rhs,
        gcd_eq1, parity_a, parity_b, dv_count, dv_var, dv_div,
        band_count, band_w1, band_w2, band_L, band_U,
        ratio_on, ratio_cap,
        mix_parity,
        gcd_shift_on, gcd_shift_k,
        cond_count, cond_type, cond_r, cond_s, cond_rel, cond_rhs,
        cond_lin_p1, cond_lin_p2, cond_lin_cap
    )
    if not pairs:
        return []
    sums = [a + b for a, b in pairs]
    return [min(sums), max(sums)]


def count_pairs_ext(
    a_upper: int,
    b_upper: int,
    rem_count: int,
    rem_modes: List[int],
    rem_rels: List[int],
    rem_rhs: List[int],
    rem_t: List[int],
    lin_count: int,
    lin_p1: List[int],
    lin_p2: List[int],
    lin_rels: List[int],
    lin_cap: List[int],
    mod_count: int,
    mod_alpha: List[int],
    mod_beta: List[int],
    mod_m: List[int],
    mod_rels: List[int],
    mod_rhs: List[int],
    gcd_eq1: bool,
    parity_a: int,
    parity_b: int,
    dv_count: int,
    dv_var: List[int],
    dv_div: List[int],
    band_count: int,
    band_w1: List[int],
    band_w2: List[int],
    band_L: List[int],
    band_U: List[int],
    ratio_on: bool,
    ratio_cap: int,
    mix_parity: int,
    gcd_shift_on: bool,
    gcd_shift_k: int,
    cond_count: int,
    cond_type: List[int],
    cond_r: List[int],
    cond_s: List[int],
    cond_rel: List[int],
    cond_rhs: List[int],
    cond_lin_p1: List[int],
    cond_lin_p2: List[int],
    cond_lin_cap: List[int],
) -> int:
    """
    Count valid (a,b).
    """
    return len(list_valid_pairs_ext(
        a_upper, b_upper,
        rem_count, rem_modes, rem_rels, rem_rhs, rem_t,
        lin_count, lin_p1, lin_p2, lin_rels, lin_cap,
        mod_count, mod_alpha, mod_beta, mod_m, mod_rels, mod_rhs,
        gcd_eq1, parity_a, parity_b, dv_count, dv_var, dv_div,
        band_count, band_w1, band_w2, band_L, band_U,
        ratio_on, ratio_cap,
        mix_parity,
        gcd_shift_on, gcd_shift_k,
        cond_count, cond_type, cond_r, cond_s, cond_rel, cond_rhs,
        cond_lin_p1, cond_lin_p2, cond_lin_cap
    ))


def lex_bounds_ext(
    a_upper: int,
    b_upper: int,
    rem_count: int,
    rem_modes: List[int],
    rem_rels: List[int],
    rem_rhs: List[int],
    rem_t: List[int],
    lin_count: int,
    lin_p1: List[int],
    lin_p2: List[int],
    lin_rels: List[int],
    lin_cap: List[int],
    mod_count: int,
    mod_alpha: List[int],
    mod_beta: List[int],
    mod_m: List[int],
    mod_rels: List[int],
    mod_rhs: List[int],
    gcd_eq1: bool,
    parity_a: int,
    parity_b: int,
    dv_count: int,
    dv_var: List[int],
    dv_div: List[int],
    band_count: int,
    band_w1: List[int],
    band_w2: List[int],
    band_L: List[int],
    band_U: List[int],
    ratio_on: bool,
    ratio_cap: int,
    mix_parity: int,
    gcd_shift_on: bool,
    gcd_shift_k: int,
    cond_count: int,
    cond_type: List[int],
    cond_r: List[int],
    cond_s: List[int],
    cond_rel: List[int],
    cond_rhs: List[int],
    cond_lin_p1: List[int],
    cond_lin_p2: List[int],
    cond_lin_cap: List[int],
) -> List[Tuple[int, int]]:
    """
    Lexicographic min and max valid pairs.
    """
    pairs = list_valid_pairs_ext(
        a_upper, b_upper,
        rem_count, rem_modes, rem_rels, rem_rhs, rem_t,
        lin_count, lin_p1, lin_p2, lin_rels, lin_cap,
        mod_count, mod_alpha, mod_beta, mod_m, mod_rels, mod_rhs,
        gcd_eq1, parity_a, parity_b, dv_count, dv_var, dv_div,
        band_count, band_w1, band_w2, band_L, band_U,
        ratio_on, ratio_cap,
        mix_parity,
        gcd_shift_on, gcd_shift_k,
        cond_count, cond_type, cond_r, cond_s, cond_rel, cond_rhs,
        cond_lin_p1, cond_lin_p2, cond_lin_cap
    )
    if not pairs:
        return []
    return [pairs[0], pairs[-1]]


def min_product_info_ext(
    a_upper: int,
    b_upper: int,
    rem_count: int,
    rem_modes: List[int],
    rem_rels: List[int],
    rem_rhs: List[int],
    rem_t: List[int],
    lin_count: int,
    lin_p1: List[int],
    lin_p2: List[int],
    lin_rels: List[int],
    lin_cap: List[int],
    mod_count: int,
    mod_alpha: List[int],
    mod_beta: List[int],
    mod_m: List[int],
    mod_rels: List[int],
    mod_rhs: List[int],
    gcd_eq1: bool,
    parity_a: int,
    parity_b: int,
    dv_count: int,
    dv_var: List[int],
    dv_div: List[int],
    band_count: int,
    band_w1: List[int],
    band_w2: List[int],
    band_L: List[int],
    band_U: List[int],
    ratio_on: bool,
    ratio_cap: int,
    mix_parity: int,
    gcd_shift_on: bool,
    gcd_shift_k: int,
    cond_count: int,
    cond_type: List[int],
    cond_r: List[int],
    cond_s: List[int],
    cond_rel: List[int],
    cond_rhs: List[int],
    cond_lin_p1: List[int],
    cond_lin_p2: List[int],
    cond_lin_cap: List[int],
) -> Dict[str, Any]:
    """
    Minimum product among valid pairs and all achievers, sorted lex.
    """
    pairs = list_valid_pairs_ext(
        a_upper, b_upper,
        rem_count, rem_modes, rem_rels, rem_rhs, rem_t,
        lin_count, lin_p1, lin_p2, lin_rels, lin_cap,
        mod_count, mod_alpha, mod_beta, mod_m, mod_rels, mod_rhs,
        gcd_eq1, parity_a, parity_b, dv_count, dv_var, dv_div,
        band_count, band_w1, band_w2, band_L, band_U,
        ratio_on, ratio_cap,
        mix_parity,
        gcd_shift_on, gcd_shift_k,
        cond_count, cond_type, cond_r, cond_s, cond_rel, cond_rhs,
        cond_lin_p1, cond_lin_p2, cond_lin_cap
    )
    if not pairs:
        return {'min_prod': None, 'pairs': []}
    min_prod = min(a * b for a, b in pairs)
    min_pairs = [(a, b) for (a, b) in pairs if a * b == min_prod]
    min_pairs.sort(key=lambda t: (t[0], t[1]))
    return {'min_prod': min_prod, 'pairs': min_pairs}


def build_rules_text_ext(
    # range
    a_upper: int,
    b_upper: int,
    # remainder rules
    rem_count: int,
    rem_modes: List[int],
    rem_rels: List[int],
    rem_rhs: List[int],
    rem_t: List[int],
    # linear rules
    lin_count: int,
    lin_p1: List[int],
    lin_p2: List[int],
    lin_rels: List[int],
    lin_cap: List[int],
    # modular rules
    mod_count: int,
    mod_alpha: List[int],
    mod_beta: List[int],
    mod_m: List[int],
    mod_rels: List[int],
    mod_rhs: List[int],
    # boolean/other rules
    gcd_eq1: bool,
    parity_a: int,
    parity_b: int,
    dv_count: int,
    dv_var: List[int],
    dv_div: List[int],
    # new: bands
    band_count: int,
    band_w1: List[int],
    band_w2: List[int],
    band_L: List[int],
    band_U: List[int],
    # new: ratio
    ratio_on: bool,
    ratio_cap: int,
    # new: parity mixing
    mix_parity: int,
    # new: shifted gcd
    gcd_shift_on: bool,
    gcd_shift_k: int,
    # new: conditional rules
    cond_count: int,
    cond_type: List[int],
    cond_r: List[int],
    cond_s: List[int],
    cond_rel: List[int],
    cond_rhs: List[int],
    cond_lin_p1: List[int],
    cond_lin_p2: List[int],
    cond_lin_cap: List[int],
    # style
    style_seed: int
) -> str:
    """
    Build human readable rule list without quotes. No quotes are used in the output.
    """
    def rel_sym(r: int) -> str:
        return '≤' if r == 0 else ('=' if r == 1 else '≥')

    lines: List[str] = []

    # Headings
    if style_seed % 2 == 0:
        header = '规则列表'
    else:
        header = '约束清单'
    lines.append(header + ' 下列各项需同时满足')

    # Remainder rules
    for i in range(rem_count):
        mode = rem_modes[i]
        rs = rel_sym(rem_rels[i])
        if mode == 0:
            lines.append(f'余数规则 {i+1} 令 R 等于 a 对 b 取模 要求 R {rs} {rem_rhs[i]}')
        elif mode == 1:
            lines.append(f'余数规则 {i+1} 令 R 等于 b 对 a 取模 要求 R {rs} {rem_rhs[i]}')
        else:
            lines.append(f'余数规则 {i+1} 令 R 等于 a 对 {rem_t[i]} 取模 要求 R {rs} {rem_rhs[i]}')

    # Linear rules
    for i in range(lin_count):
        rs = rel_sym(lin_rels[i])
        p1 = lin_p1[i]
        p2 = lin_p2[i]
        cap = lin_cap[i]
        lines.append(f'线性规则 {i+1} 令 L 等于 {p1}×a 加 {p2}×b 要求 L {rs} {cap}')

    # Modular rules
    for i in range(mod_count):
        rs = rel_sym(mod_rels[i])
        al = mod_alpha[i]
        be = mod_beta[i]
        mm = mod_m[i]
        rr = mod_rhs[i]
        if al == 0:
            expr = f'{be}×b'
        else:
            expr = f'{al}×a 加 {be}×b'
        lines.append(f'模规则 {i+1} 令 M 等于 {expr} 再对 {mm} 取模 要求 M {rs} {rr}')

    # Parity rules
    if parity_a == 1:
        lines.append('奇偶规则 要求 a 为偶数')
    elif parity_a == 2:
        lines.append('奇偶规则 要求 a 为奇数')
    if parity_b == 1:
        lines.append('奇偶规则 要求 b 为偶数')
    elif parity_b == 2:
        lines.append('奇偶规则 要求 b 为奇数')

    # Parity mixing
    if mix_parity == 1:
        lines.append('混合奇偶规则 要求 a 与 b 奇偶性相同')
    elif mix_parity == 2:
        lines.append('混合奇偶规则 要求 a 与 b 奇偶性不同')

    # Divisibility rules
    for i in range(dv_count):
        varname = 'a' if dv_var[i] == 0 else 'b'
        lines.append(f'整除规则 {i+1} 要求 {varname} 可以被 {dv_div[i]} 整除')

    # Weighted bands (use 下界 上界 to avoid confusion with线性规则中的 L)
    for i in range(band_count):
        w1 = band_w1[i]
        w2 = band_w2[i]
        L = band_L[i]
        U = band_U[i]
        lines.append(f'加权区间规则 {i+1} 令 W 等于 {w1}×a 加 {w2}×b 要求 下界 ≤ W ≤ 上界 且下界={L} 上界={U}')

    # Ratio
    if ratio_on:
        lines.append(f'比值上界规则 使用整数除法 要求 b // a ≤ {ratio_cap}')

    # Shifted gcd
    if gcd_shift_on:
        lines.append(f'互质偏移规则 要求 a 与固定正整数 {gcd_shift_k} 相加后与 b 互质 即 gcd(a+{gcd_shift_k}, b)=1')

    # Conditional rules
    for i in range(cond_count):
        rs = rel_sym(cond_rel[i])
        typ = cond_type[i]
        r = cond_r[i]
        if typ == 0:
            s = cond_s[i]
            lines.append(f'条件规则 {i+1} 若 a 可以被 {r} 整除 则 b 对 {s} 取模的结果 {rs} {cond_rhs[i]}')
        elif typ == 1:
            s = cond_s[i]
            lines.append(f'条件规则 {i+1} 若 b 可以被 {r} 整除 则 a 对 {s} 取模的结果 {rs} {cond_rhs[i]}')
        else:
            p1 = cond_lin_p1[i]
            p2 = cond_lin_p2[i]
            cap = cond_lin_cap[i]
            lines.append(f'条件规则 {i+1} 若 a 加 b 可以被 {r} 整除 则 {p1}×a 加 {p2}×b {rs} {cap}')

    # GCD rule
    if gcd_eq1:
        lines.append('互质规则 要求 a 与 b 互质')

    return '\n'.join(lines)


def ensure_quality_ext(
    a_upper: int,
    b_upper: int,
    rem_count: int,
    rem_modes: List[int],
    rem_rels: List[int],
    rem_rhs: List[int],
    rem_t: List[int],
    lin_count: int,
    lin_p1: List[int],
    lin_p2: List[int],
    lin_rels: List[int],
    lin_cap: List[int],
    mod_count: int,
    mod_alpha: List[int],
    mod_beta: List[int],
    mod_m: List[int],
    mod_rels: List[int],
    mod_rhs: List[int],
    gcd_eq1: bool,
    parity_a: int,
    parity_b: int,
    dv_count: int,
    dv_var: List[int],
    dv_div: List[int],
    band_count: int,
    band_w1: List[int],
    band_w2: List[int],
    band_L: List[int],
    band_U: List[int],
    ratio_on: bool,
    ratio_cap: int,
    mix_parity: int,
    gcd_shift_on: bool,
    gcd_shift_k: int,
    cond_count: int,
    cond_type: List[int],
    cond_r: List[int],
    cond_s: List[int],
    cond_rel: List[int],
    cond_rhs: List[int],
    cond_lin_p1: List[int],
    cond_lin_p2: List[int],
    cond_lin_cap: List[int],
) -> bool:
    """
    Internal gate: ensure nontrivial but not huge search space,
    and uniqueness for at least one of min-sum or min-product achievers.
    Additionally require at least two active rule families to improve depth.
    """
    pairs = list_valid_pairs_ext(
        a_upper, b_upper,
        rem_count, rem_modes, rem_rels, rem_rhs, rem_t,
        lin_count, lin_p1, lin_p2, lin_rels, lin_cap,
        mod_count, mod_alpha, mod_beta, mod_m, mod_rels, mod_rhs,
        gcd_eq1, parity_a, parity_b, dv_count, dv_var, dv_div,
        band_count, band_w1, band_w2, band_L, band_U,
        ratio_on, ratio_cap,
        mix_parity,
        gcd_shift_on, gcd_shift_k,
        cond_count, cond_type, cond_r, cond_s, cond_rel, cond_rhs,
        cond_lin_p1, cond_lin_p2, cond_lin_cap
    )
    n = len(pairs)
    if n < 3 or n > 80:
        return False

    # At least two nontrivial rule families enabled
    families = 0
    families += 1 if rem_count > 0 else 0
    families += 1 if lin_count > 0 else 0
    families += 1 if mod_count > 0 else 0
    families += 1 if dv_count > 0 else 0
    families += 1 if band_count > 0 else 0
    families += 1 if ratio_on else 0
    families += 1 if gcd_eq1 else 0
    families += 1 if (parity_a in (1, 2) or parity_b in (1, 2) or mix_parity in (1, 2)) else 0
    families += 1 if gcd_shift_on else 0
    families += 1 if cond_count > 0 else 0
    if families < 2:
        return False

    # Min-sum uniqueness OR min-product uniqueness
    sums = [a + b for a, b in pairs]
    prods = [a * b for a, b in pairs]
    msum = min(sums)
    mp = min(prods)
    cond_sum_unique = (sums.count(msum) == 1)
    cond_prod_unique = (prods.count(mp) == 1)
    if not (cond_sum_unique or cond_prod_unique):
        return False
    return True


def _gen_random_params(a_upper: int, b_upper: int) -> Dict[str, Any]:
    """Generate a random parameter set (may be infeasible)."""
    # counts
    lin_count = random.choice([1, 2])
    rem_count = random.choice([0, 1])
    mod_count = random.choice([0, 1])
    dv_count = random.choice([0, 1])
    band_count = random.choice([0, 1])
    cond_count = random.choice([0, 1])

    # linear
    lin_p1 = [random.randint(1, 5) for _ in range(lin_count)]
    lin_p2 = [random.randint(1, 5) for _ in range(lin_count)]
    lin_rels = [random.choice([0, 2]) for _ in range(lin_count)]
    lin_cap = []
    for i in range(lin_count):
        max_cap = lin_p1[i] * a_upper + lin_p2[i] * b_upper
        base = lin_p1[i] + lin_p2[i] + 3
        if lin_rels[i] == 0:
            low = min(max(base, max_cap // 4), max_cap)
            high = max(base + 1, max_cap)
            lin_cap.append(random.randint(low, high))
        else:
            high = max(base, max_cap // 3)
            lin_cap.append(random.randint(1, high))

    # remainders
    rem_modes, rem_rels, rem_rhs, rem_t = [], [], [], []
    for _ in range(rem_count):
        mode = random.choice([0, 1, 2])
        rel = random.choice([0, 2])
        if mode == 2:
            t = random.randint(3, 8)
            if rel == 2:
                rhs = random.randint(1, t - 1)
            else:
                rhs = random.randint(0, max(0, t - 2))
            rem_t.append(t)
        else:
            rem_t.append(0)
            rhs = random.randint(0, 5)
        rem_modes.append(mode)
        rem_rels.append(rel)
        rem_rhs.append(rhs)

    # modular
    mod_alpha, mod_beta, mod_m, mod_rels, mod_rhs = [], [], [], [], []
    for _ in range(mod_count):
        alpha = random.randint(0, 2)
        beta = random.randint(1, 3)
        m = random.randint(3, 12)
        rel = random.choice([0, 2])
        rhs = random.randint(1, m - 1) if rel == 2 else random.randint(0, max(0, m - 2))
        mod_alpha.append(alpha)
        mod_beta.append(beta)
        mod_m.append(m)
        mod_rels.append(rel)
        mod_rhs.append(rhs)

    # parity and mixing
    parity_a = random.choices([0, 1, 2], weights=[6, 2, 2])[0]
    parity_b = random.choices([0, 1, 2], weights=[6, 2, 2])[0]
    if parity_a in (1, 2) and parity_b in (1, 2):
        mix_parity = 1 if parity_a == parity_b else 2
    else:
        mix_parity = random.choices([0, 1, 2], weights=[8, 1, 1])[0]
        if mix_parity != 0:
            mix_parity = 0

    # gcd and shifted gcd
    gcd_eq1 = random.random() < 0.5
    gcd_shift_on = random.random() < 0.25
    gcd_shift_k = random.randint(1, 3)

    # divisibility
    dv_var, dv_div = [], []
    for _ in range(dv_count):
        dv_var.append(random.randint(0, 1))
        dv_div.append(random.randint(2, 6))

    # bands
    band_w1, band_w2, band_L, band_U = [], [], [], []
    for _ in range(band_count):
        w1 = random.randint(1, 4)
        w2 = random.randint(1, 4)
        maxW = w1 * a_upper + w2 * b_upper
        if maxW <= 5:
            L = 1
            U = maxW
        else:
            width = random.randint(max(1, maxW // 10), max(2, maxW // 3))
            L = random.randint(1, maxW - width)
            U = L + width
        band_w1.append(w1)
        band_w2.append(w2)
        band_L.append(L)
        band_U.append(U)

    # ratio
    ratio_on = random.random() < 0.25
    ratio_cap = random.randint(2, 5)

    # conditional
    cond_type_list, cond_r, cond_s, cond_rel, cond_rhs, cond_lp1, cond_lp2, cond_lcap = [], [], [], [], [], [], [], []
    for _ in range(cond_count):
        typ = random.randint(0, 2)
        r = random.randint(2, 7)
        rel = random.choice([0, 2])
        if typ in (0, 1):
            s = random.randint(2, 7)
            rhs = random.randint(1, s - 1) if rel == 2 else random.randint(0, max(0, s - 2))
            p1 = p2 = cap = 0
            cond_s.append(s)
        else:
            s = 0
            rhs = 0
            p1 = random.randint(1, 4)
            p2 = random.randint(1, 4)
            maxcap = p1 * a_upper + p2 * b_upper
            if rel == 0:
                cap = random.randint(max(p1 + p2 + 3, maxcap // 4), maxcap)
            else:
                cap = random.randint(1, maxcap // 3)
            cond_s.append(0)
        cond_type_list.append(typ)
        cond_r.append(r)
        cond_rel.append(rel)
        cond_rhs.append(rhs)
        cond_lp1.append(p1)
        cond_lp2.append(p2)
        cond_lcap.append(cap)

    return {
        'rem_count': rem_count, 'rem_modes': rem_modes, 'rem_rels': rem_rels, 'rem_rhs': rem_rhs, 'rem_t': rem_t,
        'lin_count': lin_count, 'lin_p1': lin_p1, 'lin_p2': lin_p2, 'lin_rels': lin_rels, 'lin_cap': lin_cap,
        'mod_count': mod_count, 'mod_alpha': mod_alpha, 'mod_beta': mod_beta, 'mod_m': mod_m,
        'mod_rels': mod_rels, 'mod_rhs': mod_rhs,
        'gcd_eq1': gcd_eq1, 'parity_a': parity_a, 'parity_b': parity_b,
        'dv_count': dv_count, 'dv_var': dv_var, 'dv_div': dv_div,
        'band_count': band_count, 'band_w1': band_w1, 'band_w2': band_w2, 'band_L': band_L, 'band_U': band_U,
        'ratio_on': ratio_on, 'ratio_cap': ratio_cap,
        'mix_parity': mix_parity,
        'gcd_shift_on': gcd_shift_on, 'gcd_shift_k': gcd_shift_k,
        'cond_count': cond_count, 'cond_type': cond_type_list, 'cond_r': cond_r, 'cond_s': cond_s,
        'cond_rel': cond_rel, 'cond_rhs': cond_rhs,
        'cond_lin_p1': cond_lp1, 'cond_lin_p2': cond_lp2, 'cond_lin_cap': cond_lcap
    }


def _try_pack_quality(a_upper: int, b_upper: int, pack: Dict[str, Any]) -> bool:
    """Wrapper to check ensure_quality_ext for given pack."""
    return ensure_quality_ext(
        a_upper, b_upper,
        pack['rem_count'], pack['rem_modes'], pack['rem_rels'], pack['rem_rhs'], pack['rem_t'],
        pack['lin_count'], pack['lin_p1'], pack['lin_p2'], pack['lin_rels'], pack['lin_cap'],
        pack['mod_count'], pack['mod_alpha'], pack['mod_beta'], pack['mod_m'], pack['mod_rels'], pack['mod_rhs'],
        pack['gcd_eq1'], pack['parity_a'], pack['parity_b'], pack['dv_count'], pack['dv_var'], pack['dv_div'],
        pack['band_count'], pack['band_w1'], pack['band_w2'], pack['band_L'], pack['band_U'],
        pack['ratio_on'], pack['ratio_cap'],
        pack['mix_parity'],
        pack['gcd_shift_on'], pack['gcd_shift_k'],
        pack['cond_count'], pack['cond_type'], pack['cond_r'], pack['cond_s'], pack['cond_rel'], pack['cond_rhs'],
        pack['cond_lin_p1'], pack['cond_lin_p2'], pack['cond_lin_cap']
    )


def _build_pack_from_simple_linear(a_upper: int, b_upper: int) -> Dict[str, Any]:
    """
    Fallback builder: only one linear (1*a + 1*b <= cap) plus gcd(a,b)=1.
    Scan cap to meet 3..80 and uniqueness (min sum or min product).
    """
    pack = {
        'rem_count': 0, 'rem_modes': [], 'rem_rels': [], 'rem_rhs': [], 'rem_t': [],
        'lin_count': 1, 'lin_p1': [1], 'lin_p2': [1], 'lin_rels': [0], 'lin_cap': [0],
        'mod_count': 0, 'mod_alpha': [], 'mod_beta': [], 'mod_m': [], 'mod_rels': [], 'mod_rhs': [],
        'gcd_eq1': True, 'parity_a': 0, 'parity_b': 0,
        'dv_count': 0, 'dv_var': [], 'dv_div': [],
        'band_count': 0, 'band_w1': [], 'band_w2': [], 'band_L': [], 'band_U': [],
        'ratio_on': False, 'ratio_cap': 3,
        'mix_parity': 0,
        'gcd_shift_on': False, 'gcd_shift_k': 1,
        'cond_count': 0, 'cond_type': [], 'cond_r': [], 'cond_s': [],
        'cond_rel': [], 'cond_rhs': [],
        'cond_lin_p1': [], 'cond_lin_p2': [], 'cond_lin_cap': []
    }
    min_cap = 4
    max_cap = max(4, a_upper + b_upper)
    candidates = list(range(min_cap, max_cap + 1))
    random.shuffle(candidates)
    for cap in candidates[:min(120, len(candidates))]:
        pack['lin_cap'] = [cap]
        if _try_pack_quality(a_upper, b_upper, pack):
            return pack
    for cap in range(min_cap, min(min_cap + 200, max_cap + 1)):
        pack['lin_cap'] = [cap]
        if _try_pack_quality(a_upper, b_upper, pack):
            return pack
    pack['lin_cap'] = [max(6, (a_upper + b_upper) // 2)]
    return pack


def synth_params_ext(a_upper: int, b_upper: int) -> Dict[str, Any]:
    """
    Synthesize a full parameter pack that passes ensure_quality_ext.
    Strategy:
      1) Try randomized multi-family packs with validation.
      2) Fallback to a simple linear + gcd template by scanning caps.
    """
    for _ in range(120):
        pack = _gen_random_params(a_upper, b_upper)
        if _try_pack_quality(a_upper, b_upper, pack):
            return pack

    pack = _build_pack_from_simple_linear(a_upper, b_upper)
    if _try_pack_quality(a_upper, b_upper, pack):
        return pack

    base_cap = pack['lin_cap'][0] if 'lin_cap' in pack and pack['lin_cap'] else max(6, (a_upper + b_upper) // 2)
    for delta in range(-10, 11):
        cap = base_cap + delta
        if cap < 4:
            continue
        pack['lin_cap'] = [cap]
        if _try_pack_quality(a_upper, b_upper, pack):
            return pack

    return pack