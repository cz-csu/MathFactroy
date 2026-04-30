# operation_10_5.py
import random
from math import gcd, isqrt

def reduce_fraction(a: int, b: int):
    """
    Return (num, den) for the reduced fraction a/b, with den > 0. Raises ValueError if b == 0.
    """
    if b == 0:
        raise ValueError('Denominator B must be non-zero.')
    sign = -1 if (a < 0) ^ (b < 0) else 1
    a_abs = abs(a)
    b_abs = abs(b)
    g = gcd(a_abs, b_abs)
    num = (a_abs // g) * sign
    den = b_abs // g
    return num, den

def format_fraction(n: int, d: int) -> str:
    """
    Format 'n/d' preserving denominator even if 1 for strict format checking.
    """
    return f'{n}/{d}'

def synergy_index(A: int, B: int) -> str:
    """
    Synergy index S = reduced fraction A/B as 'n/d'.
    Given A = m*d, B = n*d with gcd(m, n) == 1, this equals 'm/n'.
    """
    n, d = reduce_fraction(A, B)
    return format_fraction(n, d)

def generate_coprime_pair(m_min: int, m_max: int, n_min: int, n_max: int):
    """
    Generate an ordered coprime pair [m, n] with 1 <= m < n, gcd(m, n) == 1, and within ranges.
    """
    low_m = max(1, m_min)
    high_m = max(low_m + 1, m_max)
    low_n_base = max(2, n_min)
    high_n = max(low_n_base + 1, n_max)

    # Random phase
    for _ in range(2000):
        m = random.randint(low_m, high_m)
        low_n = max(low_n_base, m + 1)
        if low_n > high_n:
            continue
        n = random.randint(low_n, high_n)
        if gcd(m, n) == 1:
            return [m, n]

    # Deterministic fallback
    for m in range(low_m, high_m + 1):
        for n in range(max(low_n_base, m + 1), high_n + 1):
            if gcd(m, n) == 1:
                return [m, n]

    # Final fallback (guaranteed valid)
    m = low_m
    n = m + 1
    return [m, n]

def gen_parity_hint(m: int, n: int) -> str:
    """
    Return a parity hint in Chinese for reduced pair (m, n).
    """
    if (m % 2 == 1) and (n % 2 == 1):
        return '两个约去后的数均为奇数'
    else:
        return '两个约去后的数一奇一偶'

def choose_style() -> int:
    """
    Choose a narrative style id among several predefined styles.
    """
    return random.choice([1, 2, 3])

def choose_op_symbol() -> str:
    """
    Choose a division operator symbol for textual presentation.
    To avoid ambiguity, we fix it to '/' so that the text matches the answer format.
    """
    return '/'

def choose_extra_clues() -> list:
    """
    Choose at least one anchor from {'P', 'G', 'Q'} and 0–2 secondary clues from {'D', 'parity'}.
    Ensures solvability while varying complexity.
    """
    anchors = ['P', 'G', 'Q']
    secondaries = ['D', 'parity']
    anchor = random.choice(anchors)
    k_sec = random.choice([0, 1, 2])
    sec = random.sample(secondaries, k_sec)
    out = [anchor] + sec
    random.shuffle(out)
    return out

def compose_rule_text(d: int, T: int, C: int, D: int, P: int, Q: int, parity_hint: str, extra_clues: list, style_id: int) -> str:
    """
    Compose numbered rules, one per line, with consistent punctuation and style variations.
    Base facts: A,B are multiples of the same two-digit d; reduced numbers are coprime m < n; we reveal T=A+B, C=m^2+n^2.
    Extra clues include any subset of:
      - 'G': gcd(A,B)=G, reveal d
      - 'P': mn=P
      - 'D': n-m=D
      - 'parity': parity hint
      - 'Q': m^3+n^3=Q
    """
    if style_id == 1:
        base_1 = '1 A与B均为同一个两位数d的整倍数。'
        base_2 = '2 约去后的两个数互质，记作m与n，且m<n。'
        base_3 = f'3 A与B之和记为T，其值为{T}。'
        base_4 = f'4 m的平方与n的平方之和记为C，其值为{C}。'
    elif style_id == 2:
        base_1 = '1 已知A与B都可被同一两位数d整除。'
        base_2 = '2 约分后得到互质的m与n，并满足m<n。'
        base_3 = f'3 A与B之和T的数值为{T}。'
        base_4 = f'4 m^2与n^2的和C等于{C}。'
    else:
        base_1 = '1 A与B是同一个两位数d的倍数。'
        base_2 = '2 去除该d后得到互质的m和n，且m<n。'
        base_3 = f'3 A加B的和T为{T}。'
        base_4 = f'4 m平方加n平方的和C为{C}。'

    extras_raw = []
    if 'G' in extra_clues:
        extras_raw.append(f'A与B的最大公约数G即为d，其值为{d}。')
    if 'P' in extra_clues:
        extras_raw.append(f'm与n的乘积P为{P}。')
    if 'D' in extra_clues:
        extras_raw.append(f'n与m的差D为{D}。')
    if 'parity' in extra_clues:
        extras_raw.append(f'{parity_hint}。')
    if 'Q' in extra_clues:
        extras_raw.append(f'm与n的立方和Q为{Q}。')

    extras = [f'{i+5} {txt}' for i, txt in enumerate(extras_raw)]
    lines = [base_1, base_2, base_3, base_4] + extras
    return '\n'.join(lines)

def _parity_match(m: int, n: int, hint: str) -> bool:
    """
    Check parity consistency with the provided hint string.
    """
    both_odd = (m % 2 == 1) and (n % 2 == 1)
    one_odd_one_even = ((m % 2) != (n % 2))
    if '均为奇数' in hint:
        return both_odd
    if '一奇一偶' in hint:
        return one_odd_one_even
    return True

def verify_unique_enhanced(T: int, C: int, D: int, P: int, Q: int, parity_hint: str, d_val: int, extra_clues: list) -> bool:
    """
    Verify that the disclosed clues yield exactly one coprime solution (m, n) with m < n and d in [10, 99].
    Clues:
      Always: T = A + B, C = m^2 + n^2, A = m*d, B = n*d
      Anchor: one of
        - 'G': d is given (G = d)
        - 'P': P = m*n is given
        - 'Q': m^3 + n^3 is given
      Optionals:
        - 'D': D = n - m
        - 'parity': parity hint string
    Steps:
      - Determine S = m + n from anchor.
      - Determine d from T and S; if 'G' is used, verify matching.
      - Enumerate m, n using S and C and test all optional clues; count valid solutions.
      - Ensure exactly 1 and d within 10..99.
    """
    if T <= 0 or C <= 0:
        return False

    S_candidates = []

    if 'G' in extra_clues:
        if d_val <= 0 or T % d_val != 0:
            return False
        S = T // d_val
        if S <= 1:
            return False
        S_candidates = [S]
    elif 'P' in extra_clues:
        val = C + 2 * P
        if val <= 0:
            return False
        s = isqrt(val)
        if s * s != val or s <= 1:
            return False
        S_candidates = [s]
    elif 'Q' in extra_clues:
        low_S = (T + 98) // 99
        high_S = T // 10
        for S in range(max(2, low_S), max(2, high_S) + 1):
            # Identity: S^3 - 3*C*S + 2*Q == 0  holds for S = m + n
            if S * S * S - 3 * C * S + 2 * Q == 0 and T % S == 0:
                d_tmp = T // S
                if 10 <= d_tmp <= 99:
                    S_candidates.append(S)
        if not S_candidates:
            return False
    else:
        return False

    total_solutions = 0

    for S in S_candidates:
        if T % S != 0:
            continue
        d = T // S
        if not (10 <= d <= 99):
            continue
        if 'G' in extra_clues and d != d_val:
            continue

        for m in range(1, S):
            n = S - m
            if n <= m:
                continue
            if m * m + n * n != C:
                continue
            if gcd(m, n) != 1:
                continue
            if 'D' in extra_clues and (n - m) != D:
                continue
            if 'P' in extra_clues and (m * n) != P:
                continue
            if 'parity' in extra_clues and not _parity_match(m, n, parity_hint):
                continue

            total_solutions += 1
            if total_solutions > 1:
                return False

    return total_solutions == 1