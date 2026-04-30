# operation_6_5.py
from math import gcd
from typing import List, Dict, Tuple
import random

def op_section(a: int, b: int) -> int:
    """
    § 运算：返回 a 与 b 的最大公因数。
    """
    return gcd(a, b)

def op_dollar(a: int, b: int) -> int:
    """
    $ 运算：返回 a 与 b 的最小公倍数。
    """
    if a == 0 or b == 0:
        return 0
    return abs(a // gcd(a, b) * b)

def simplify_fraction(numer: int, denom: int) -> str:
    """
    将分数 numer/denom 约分为最简形式。
    若为整数则返回整数的字符串；否则返回 a/b 形式。
    """
    if denom == 0:
        raise ZeroDivisionError("Denominator cannot be zero.")
    if denom < 0:
        numer, denom = -numer, -denom
    g = gcd(abs(numer), abs(denom))
    numer //= g
    denom //= g
    if denom == 1:
        return str(numer)
    return f"{numer}/{denom}"

def simplify_fraction_pair(numer: int, denom: int) -> Tuple[int, int]:
    """
    将分数 numer/denom 约分为最简形式，返回 (n, d)。
    若为整数则返回 (n, 1)。
    """
    if denom == 0:
        raise ZeroDivisionError("Denominator cannot be zero.")
    if denom < 0:
        numer, denom = -numer, -denom
    g = gcd(abs(numer), abs(denom))
    numer //= g
    denom //= g
    return numer, denom

def _make_ops(length: int, pattern: str) -> List[str]:
    """
    生成长度为 length 的运算符序列（'gcd' 或 'lcm'）。
    支持：
    - 'alt_gcd'：交替，从 gcd 开始
    - 'alt_lcm'：交替，从 lcm 开始
    - 'all_gcd'：全 gcd
    - 'all_lcm'：全 lcm
    - 'random'：随机（当 length>1 时强制不全同）
    """
    if length <= 0:
        return []
    if pattern == 'alt_gcd':
        return ['gcd' if (i % 2 == 0) else 'lcm' for i in range(length)]
    if pattern == 'alt_lcm':
        return ['lcm' if (i % 2 == 0) else 'gcd' for i in range(length)]
    if pattern == 'all_gcd':
        return ['gcd'] * length
    if pattern == 'all_lcm':
        return ['lcm'] * length
    ops = [random.choice(['gcd', 'lcm']) for _ in range(length)]
    if length > 1 and len(set(ops)) == 1:
        ops[1] = 'lcm' if ops[0] == 'gcd' else 'gcd'
    return ops

def _make_signs(length: int, mode: str) -> List[int]:
    """
    构造长度为 length 的符号序列，元素为 +1 或 -1。
    mode:
      - 'mostly_pos'：以正号为主，至少一个正号
      - 'balanced'：正负较均衡
      - 'one_neg'：仅一个负号（length>=2 时）
    """
    if length <= 0:
        return []
    if mode == 'one_neg' and length >= 2:
        signs = [1] * length
        idx = random.randrange(length)
        signs[idx] = -1
        return signs
    if mode == 'balanced':
        signs = [random.choice([1, -1]) for _ in range(length)]
        if length > 1 and len(set(signs)) == 1:
            signs[0] = -signs[0]
        return signs
    # mostly_pos
    signs = [1 if random.random() < 0.75 else -1 for _ in range(length)]
    if all(s == -1 for s in signs):
        signs[random.randrange(length)] = 1
    return signs

def sample_rule_plan(num_len: int, den_len: int) -> Dict[str, object]:
    """
    随机生成规则计划：
    - num_ops: 分子项的运算符序列（'gcd' 或 'lcm'）
    - den_ops: 分母项的运算符序列
    - num_agg: 'product' 或 'sum'（分子聚合）
    - den_agg: 'sum' 或 'product'（分母聚合）
    - num_signs: 分子符号序列（+1/-1）
    - den_signs: 分母符号序列（+1/-1）
    - scale_num: 分子外部缩放因子（2..5）
    - scale_den: 分母外部缩放因子（2..5）
    附加质量保障：
    - 至少出现一次 gcd 和一次 lcm，避免全同算符降低复杂度
    """
    num_pattern = random.choice(['alt_gcd', 'alt_lcm', 'all_gcd', 'all_lcm', 'random'])
    den_pattern = random.choice(['alt_gcd', 'alt_lcm', 'all_gcd', 'all_lcm', 'random'])
    num_ops = _make_ops(num_len, num_pattern)
    den_ops = _make_ops(den_len, den_pattern)

    # 保障混合算符：若全为同一算符，则翻转一处
    all_ops = set(num_ops + den_ops)
    if len(all_ops) == 1:
        if den_ops:
            k = random.randrange(len(den_ops))
            den_ops[k] = 'lcm' if den_ops[k] == 'gcd' else 'gcd'
        else:
            k = random.randrange(len(num_ops))
            num_ops[k] = 'lcm' if num_ops[k] == 'gcd' else 'gcd'

    num_agg = random.choices(['product', 'sum'], weights=[6, 4], k=1)[0]
    den_agg = random.choices(['sum', 'product'], weights=[6, 4], k=1)[0]

    sign_modes = ['mostly_pos', 'balanced', 'one_neg']
    num_signs = _make_signs(num_len, random.choice(sign_modes))
    den_signs = _make_signs(den_len, random.choice(sign_modes))

    scale_num = random.randint(2, 5)
    scale_den = random.randint(2, 5)

    return {
        'num_ops': num_ops,
        'den_ops': den_ops,
        'num_agg': num_agg,
        'den_agg': den_agg,
        'num_signs': num_signs,
        'den_signs': den_signs,
        'scale_num': scale_num,
        'scale_den': scale_den
    }

def _apply_op(a: int, b: int, op_name: str) -> int:
    return op_section(a, b) if op_name == 'gcd' else op_dollar(a, b)

def _aggregate(values: List[int], how: str) -> int:
    if how == 'sum':
        s = 0
        for v in values:
            s += v
        return s
    p = 1
    for v in values:
        p *= v
    return p

def _signed_terms(vals: List[int], signs: List[int]) -> List[int]:
    return [(v if s >= 0 else -v) for v, s in zip(vals, signs)]

def compute_intermediate(num_a: List[int], num_b: List[int],
                         den_a: List[int], den_b: List[int],
                         plan: Dict[str, object]) -> Tuple[int, int]:
    """
    返回未约分前的整体分子与分母 (N, D)：
    - 逐项按 num_ops/den_ops 计算 §/$
    - 施加 num_signs/den_signs 符号
    - 按 num_agg/den_agg 聚合
    - 再乘以 scale_num/scale_den
    """
    if len(num_a) != len(num_b) or len(den_a) != len(den_b):
        raise ValueError("Input lists must be paired by the same length.")
    if len(num_a) < 1 or len(den_a) < 1:
        raise ValueError("Numerator and denominator must have at least one term.")

    num_ops: List[str] = plan.get('num_ops', ['gcd'] * len(num_a))
    den_ops: List[str] = plan.get('den_ops', ['lcm'] * len(den_a))
    num_agg: str = plan.get('num_agg', 'product')
    den_agg: str = plan.get('den_agg', 'sum')
    num_signs: List[int] = plan.get('num_signs', [1] * len(num_a))
    den_signs: List[int] = plan.get('den_signs', [1] * len(den_a))
    scale_num: int = plan.get('scale_num', 1)
    scale_den: int = plan.get('scale_den', 1)

    num_terms = []
    for i in range(len(num_a)):
        opn = num_ops[i] if i < len(num_ops) else 'gcd'
        num_terms.append(_apply_op(num_a[i], num_b[i], opn))
    den_terms = []
    for j in range(len(den_a)):
        opn = den_ops[j] if j < len(den_ops) else 'lcm'
        den_terms.append(_apply_op(den_a[j], den_b[j], opn))

    num_terms = _signed_terms(num_terms, num_signs)
    den_terms = _signed_terms(den_terms, den_signs)

    numerator = _aggregate(num_terms, num_agg)
    denominator = _aggregate(den_terms, den_agg)

    numerator *= scale_num
    denominator *= scale_den

    if denominator == 0:
        raise ZeroDivisionError("Denominator computed to zero, invalid plan.")
    return numerator, denominator

def compute_fraction(num_a: List[int], num_b: List[int],
                     den_a: List[int], den_b: List[int],
                     plan: Dict[str, object]) -> str:
    """
    依据 plan 计算表达式最终结果，返回最简分数或整数的字符串。
    """
    N, D = compute_intermediate(num_a, num_b, den_a, den_b, plan)
    return simplify_fraction(N, D)

def compute_fraction_pair(num_a: List[int], num_b: List[int],
                          den_a: List[int], den_b: List[int],
                          plan: Dict[str, object]) -> Tuple[int, int]:
    """
    依据 plan 计算表达式最终结果，返回最简分数 (n, d)，若为整数则 d=1。
    """
    N, D = compute_intermediate(num_a, num_b, den_a, den_b, plan)
    return simplify_fraction_pair(N, D)

def _sym_for(opn: str) -> str:
    return '§' if opn == 'gcd' else '$'

def build_expr_text(num_a: List[int], num_b: List[int],
                    den_a: List[int], den_b: List[int],
                    plan: Dict[str, object]) -> str:
    """
    构造表达式文本（严格贴合计算逻辑）：
    [ scale_num × {分子内部表达} ] / [ scale_den × {分母内部表达} ]
    内部表达：
      - 若为 sum：以 +/− 作为连接符
      - 若为 product：以 × 连接，各项前保留正负号
    注意：减号统一使用 ASCII '-'，乘号使用 '×'
    """
    num_ops: List[str] = plan.get('num_ops', ['gcd'] * len(num_a))
    den_ops: List[str] = plan.get('den_ops', ['lcm'] * len(den_a))
    num_agg: str = plan.get('num_agg', 'product')
    den_agg: str = plan.get('den_agg', 'sum')
    num_signs: List[int] = plan.get('num_signs', [1] * len(num_a))
    den_signs: List[int] = plan.get('den_signs', [1] * len(den_a))
    scale_num: int = plan.get('scale_num', 1)
    scale_den: int = plan.get('scale_den', 1)

    def token(a: int, b: int, opn: str) -> str:
        return f"({a} {_sym_for(opn)} {b})"

    # 分子表达
    if num_agg == 'sum':
        parts = []
        for i in range(len(num_a)):
            t = token(num_a[i], num_b[i], num_ops[i] if i < len(num_ops) else 'gcd')
            sign = num_signs[i] if i < len(num_signs) else 1
            if i == 0:
                parts.append(t if sign >= 0 else f"- {t}")
            else:
                parts.append(f"{'+' if sign >= 0 else '-'} {t}")
        num_text = ' '.join(parts) if parts else ''
    else:
        parts = []
        for i in range(len(num_a)):
            t = token(num_a[i], num_b[i], num_ops[i] if i < len(num_ops) else 'gcd')
            sign = num_signs[i] if i < len(num_signs) else 1
            parts.append(t if sign >= 0 else f"- {t}")
        num_text = ' × '.join(parts) if parts else ''

    # 分母表达
    if den_agg == 'sum':
        parts = []
        for j in range(len(den_a)):
            t = token(den_a[j], den_b[j], den_ops[j] if j < len(den_ops) else 'lcm')
            sign = den_signs[j] if j < len(den_signs) else 1
            if j == 0:
                parts.append(t if sign >= 0 else f"- {t}")
            else:
                parts.append(f"{'+' if sign >= 0 else '-'} {t}")
        den_text = ' '.join(parts) if parts else ''
    else:
        parts = []
        for j in range(len(den_a)):
            t = token(den_a[j], den_b[j], den_ops[j] if j < len(den_ops) else 'lcm')
            sign = den_signs[j] if j < len(den_signs) else 1
            parts.append(t if sign >= 0 else f"- {t}")
        den_text = ' × '.join(parts) if parts else ''

    return f"[ {scale_num} × ( {num_text} ) ] / [ {scale_den} × ( {den_text} ) ]"

def build_rule_text(plan: Dict[str, object]) -> str:
    """
    生成规则说明文本（不含生成逻辑，仅描述本题表达式结构）。
    """
    num_agg = plan.get('num_agg', 'product')
    den_agg = plan.get('den_agg', 'sum')
    scale_num = plan.get('scale_num', 1)
    scale_den = plan.get('scale_den', 1)
    num_mode = '先分别用§或$求值 按符号加减后再连乘' if num_agg == 'product' else '先分别用§或$求值 再按符号加减求和'
    den_mode = '先分别用§或$求值 按符号加减后再连乘' if den_agg == 'product' else '先分别用§或$求值 再按符号加减求和'
    return f"分子按规则 {num_mode} 最后整体乘以 {scale_num} 分母按规则 {den_mode} 最后整体乘以 {scale_den}"

def compute_q1_display(num_a: List[int], num_b: List[int],
                       den_a: List[int], den_b: List[int],
                       plan: Dict[str, object]) -> str:
    """
    生成小问一的标准显示答案字符串：[[n]] 或 [[n/d]]（最简形式）。
    """
    n, d = compute_fraction_pair(num_a, num_b, den_a, den_b, plan)
    if d == 1:
        return f"[[{n}]]"
    return f"[[{n}/{d}]]"

def compute_q2_display(num_a: List[int], num_b: List[int],
                       den_a: List[int], den_b: List[int],
                       plan: Dict[str, object]) -> str:
    """
    生成小问二的标准显示答案字符串：[[N, D]]（未约分，可能为负）。
    """
    N, D = compute_intermediate(num_a, num_b, den_a, den_b, plan)
    return f"[[{N}, {D}]]"

def verify_unique_answer(num_a: List[int], num_b: List[int],
                         den_a: List[int], den_b: List[int],
                         plan: Dict[str, object], ans: str) -> bool:
    """
    兼容旧接口：直接计算并与字符串 ans 严格一致（仅用于保留向后兼容）。
    """
    try:
        calc = compute_fraction(num_a, num_b, den_a, den_b, plan)
        return str(calc) == str(ans)
    except Exception:
        return False

def verify_q1_display(num_a: List[int], num_b: List[int],
                      den_a: List[int], den_b: List[int],
                      plan: Dict[str, object], ans: str) -> bool:
    """
    小问一显示答案校验：与标准显示字符串严格一致。
    """
    try:
        expected = compute_q1_display(num_a, num_b, den_a, den_b, plan)
        return expected == ans
    except Exception:
        return False

def verify_q2_display(num_a: List[int], num_b: List[int],
                      den_a: List[int], den_b: List[int],
                      plan: Dict[str, object], ans: str) -> bool:
    """
    小问二显示答案校验：与标准显示字符串严格一致。
    """
    try:
        expected = compute_q2_display(num_a, num_b, den_a, den_b, plan)
        return expected == ans
    except Exception:
        return False

def ensure_valid_plan(num_a: List[int], num_b: List[int],
                      den_a: List[int], den_b: List[int],
                      plan: Dict[str, object]) -> Dict[str, object]:
    """
    基于当前数值与初步 plan 校验并修复，确保分母不为0，且避免分母绝对值为1的平凡情形。
    修复策略：
    1) 若分母=0且分母聚合为 sum，则将分母符号全设为正再试。
    2) 若仍为0，则将分母聚合改为 product，分母符号全正。
    3) 若分母非零但绝对值为1，则同时按相同系数放大 scale_num 与 scale_den（2..4），不改变最终最简值。
    返回修复后的 plan（深拷贝语义）。
    """
    newplan = dict(plan)
    # 第一次尝试
    try:
        _, d = compute_intermediate(num_a, num_b, den_a, den_b, newplan)
        if d != 0:
            if abs(d) == 1:
                k = random.randint(2, 4)
                newplan['scale_num'] = newplan.get('scale_num', 1) * k
                newplan['scale_den'] = newplan.get('scale_den', 1) * k
            return newplan
    except Exception:
        pass

    # 将分母符号全设为正
    newplan['den_signs'] = [1] * len(den_a)
    try:
        _, d = compute_intermediate(num_a, num_b, den_a, den_b, newplan)
        if d != 0:
            if abs(d) == 1:
                k = random.randint(2, 4)
                newplan['scale_num'] = newplan.get('scale_num', 1) * k
                newplan['scale_den'] = newplan.get('scale_den', 1) * k
            return newplan
    except Exception:
        pass

    # 将分母聚合改为连乘并置正号
    newplan['den_agg'] = 'product'
    newplan['den_signs'] = [1] * len(den_a)
    try:
        _, d = compute_intermediate(num_a, num_b, den_a, den_b, newplan)
        if d != 0:
            if abs(d) == 1:
                k = random.randint(2, 4)
                newplan['scale_num'] = newplan.get('scale_num', 1) * k
                newplan['scale_den'] = newplan.get('scale_den', 1) * k
            return newplan
    except Exception:
        pass

    return newplan