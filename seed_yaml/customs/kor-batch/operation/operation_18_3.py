# operation_18_7.py
from math import gcd
from random import randint, choice, shuffle
from typing import List, Tuple


# -----------------------
# 基础集合生成函数（保留并明确语义）
# -----------------------
def get_units(n: int) -> List[int]:
    """单位元集合：所有 a 满足 gcd(a, n) 等于 1 的余数集合，按升序输出"""
    if n <= 1:
        return []
    return sorted([a for a in range(n) if gcd(a, n) == 1])


def get_quadratic_residues(n: int, include_zero: bool) -> List[int]:
    """二次剩余集合：所有 y^2 mod n 的集合；include_zero=False 时去掉 0"""
    if n <= 0:
        return []
    residues = set((x * x) % n for x in range(n))
    if not include_zero and 0 in residues:
        residues.remove(0)
    return sorted(residues)


def get_cubic_residues(n: int, include_zero: bool) -> List[int]:
    """立方剩余集合：所有 y^3 mod n 的集合；include_zero=False 时去掉 0"""
    if n <= 0:
        return []
    residues = set((x * x * x) % n for x in range(n))
    if not include_zero and 0 in residues:
        residues.remove(0)
    return sorted(residues)


def get_non_units(n: int, include_zero: bool) -> List[int]:
    """非单位元集合：所有 a 满足 gcd(a, n) 不等于 1 的余数；include_zero=False 时去掉 0"""
    if n <= 0:
        return []
    vals = [a for a in range(n) if gcd(a, n) != 1]
    if not include_zero:
        vals = [a for a in vals if a != 0]
    return sorted(vals)


def get_zero_divisors(n: int, include_zero: bool) -> List[int]:
    """
    零因子集合：所有 a（允许或不允许包含 0 取决于 include_zero），存在非零 b 使得 a*b ≡ 0 (mod n)。
    在 Z_n 中，a 为零因子当且仅当 gcd(a, n) != 1（0 亦满足）。本函数与非单位元集合在元素层面一致，
    仅通过 include_zero 控制是否包含 0。
    """
    if n <= 0:
        return []
    vals = [a for a in range(n) if gcd(a, n) != 1]
    if not include_zero:
        vals = [a for a in vals if a != 0]
    return sorted(vals)


def get_quadratic_non_residues(n: int, include_zero: bool) -> List[int]:
    """二次非剩余集合：在 {0, 1, ..., n-1} 中不属于二次剩余的元素；include_zero 控制是否包含 0"""
    if n <= 0:
        return []
    residues = set((x * x) % n for x in range(n))
    universe = set(range(n))
    if not include_zero and 0 in universe:
        universe.remove(0)
    nonres = universe - residues
    return sorted(list(nonres))


# -----------------------
# 集合运算
# -----------------------
def sym_diff(a: List[int], b: List[int]) -> List[int]:
    """对称差：属于其中一个但不同时属于两个"""
    sa, sb = set(a), set(b)
    return sorted(list(sa.symmetric_difference(sb)))


def apply_op(a: List[int], b: List[int], op_name: str) -> List[int]:
    """按运算名对集合进行运算"""
    sa, sb = set(a), set(b)
    if op_name == 'sym_diff':
        return sorted(list(sa.symmetric_difference(sb)))
    elif op_name == 'union':
        return sorted(list(sa.union(sb)))
    elif op_name == 'intersection':
        return sorted(list(sa.intersection(sb)))
    elif op_name == 'A_minus_B':
        return sorted(list(sa.difference(sb)))
    elif op_name == 'B_minus_A':
        return sorted(list(sb.difference(sa)))
    else:
        return sorted(list(sa.symmetric_difference(sb)))


# -----------------------
# 文本与格式化
# -----------------------
def list_to_str(lst: List[int]) -> str:
    """无括号的逗号分隔字符串"""
    return ', '.join(str(x) for x in lst)


def list_to_bracketed_str(lst: List[int]) -> str:
    """标准集合字符串表示，如 [1, 2, 3]"""
    return '[' + ', '.join(str(x) for x in lst) + ']'


def list_len(lst: List[int]) -> int:
    """列表长度（避免在 YAML 中使用内置 len）"""
    count = 0
    for _ in lst:
        count += 1
    return count


def list_min(lst: List[int]) -> int:
    """列表最小值（避免在 YAML 中使用内置 min）。若为空集返回 0（题面避免该情形）。"""
    if not lst:
        return 0
    m = lst[0]
    for v in lst:
        if v < m:
            m = v
    return m


def bool_to_zh(flag: bool) -> str:
    """布尔到中文：含零/不含零"""
    return '含零' if flag else '不含零'


# -----------------------
# 定义分派与说明（增强为严格定义文本）
# -----------------------
def apply_set_def(def_name: str, n: int, include_zero: bool) -> List[int]:
    """根据集合定义名生成集合"""
    if def_name == 'quadratic_residues':
        return get_quadratic_residues(n, include_zero)
    elif def_name == 'cubic_residues':
        return get_cubic_residues(n, include_zero)
    elif def_name == 'units':
        return get_units(n)
    elif def_name == 'non_units':
        return get_non_units(n, include_zero)
    elif def_name == 'zero_divisors':
        return get_zero_divisors(n, include_zero)
    elif def_name == 'quadratic_non_residues':
        return get_quadratic_non_residues(n, include_zero)
    else:
        return get_quadratic_residues(n, include_zero)


def _zero_note(include_zero: bool) -> str:
    return '（含零）' if include_zero else '（不含零）'


def def_human_desc(def_name: str, include_zero: bool) -> str:
    """集合定义的严格中文说明"""
    zn = _zero_note(include_zero) if def_name not in ('units',) else ''
    if def_name == 'quadratic_residues':
        return '二次剩余集合' + zn + '：所有 y 的平方 y^2 对 n 取模的所有可能余数的集合'
    if def_name == 'quadratic_non_residues':
        return '二次非剩余集合' + zn + '：在 {{0, 1, ..., n−1}} 中不属于二次剩余集合的所有元素'
    if def_name == 'cubic_residues':
        return '立方剩余集合' + zn + '：所有 y 的立方 y^3 对 n 取模的所有可能余数的集合'
    if def_name == 'units':
        return '单位元集合：所有 a 满足 gcd(a, n) 等于 1 的集合'
    if def_name == 'non_units':
        return '非单位元集合' + zn + '：所有 a 满足 gcd(a, n) 不等于 1 的集合'
    if def_name == 'zero_divisors':
        return '零因子集合' + zn + '：所有 a 存在非零 b 使得 a×b ≡ 0 (mod n) 的集合'
    return '二次剩余集合' + zn + '：所有 y 的平方 y^2 对 n 取模的所有可能余数的集合'


def pick_def_pair() -> List[str]:
    """随机选择两个不同的集合定义，返回长度为 2 的列表"""
    defs = [
        'quadratic_residues',
        'quadratic_non_residues',
        'cubic_residues',
        'units',
        'non_units',
        'zero_divisors'
    ]
    shuffle(defs)
    return [defs[0], defs[1]]


def pair_first(pair: List[str]) -> str:
    """取列表第一个元素"""
    return pair[0] if pair else 'quadratic_residues'


def pair_second(pair: List[str]) -> str:
    """取列表第二个元素"""
    return pair[1] if pair and len(pair) > 1 else 'units'


# -----------------------
# 安全选择器：避免结构性退化组合
# -----------------------
def _are_defs_disjoint(a_def: str, b_def: str) -> bool:
    """判断两个定义在结构上是否总是不相交"""
    # units 与 non_units/zero_divisors 永不相交
    if (a_def == 'units' and b_def in ('non_units', 'zero_divisors')) or \
       (b_def == 'units' and a_def in ('non_units', 'zero_divisors')):
        return True
    # 二次剩余 与 二次非剩余 永不相交
    if (a_def == 'quadratic_residues' and b_def == 'quadratic_non_residues') or \
       (b_def == 'quadratic_residues' and a_def == 'quadratic_non_residues'):
        return True
    return False


def pick_op_safe(A_def: str, B_def: str) -> str:
    """根据集合定义对安全选择集合运算，避免恒空交集等退化"""
    ops = ['sym_diff', 'union', 'intersection', 'A_minus_B', 'B_minus_A']
    # 避免对显然不相交的集合取交
    if _are_defs_disjoint(A_def, B_def):
        if 'intersection' in ops:
            ops.remove('intersection')
    # 若定义名相同（兜底），避免恒空的差与对称差
    if A_def == B_def:
        for bad in ['sym_diff', 'A_minus_B', 'B_minus_A']:
            if bad in ops:
                ops.remove(bad)
        if not ops:
            ops = ['union', 'intersection']
    return choice(ops)


def pick_op(A_def: str = None, B_def: str = None) -> str:
    """兼容版运算选择器"""
    ops = ['sym_diff', 'union', 'intersection', 'A_minus_B', 'B_minus_A']
    if A_def is not None and B_def is not None:
        return pick_op_safe(A_def, B_def)
    return choice(ops)


def pick_filter() -> str:
    """原始随机筛选（兼容）"""
    return choice(['units', 'non_units', 'zero_divisors'])


def pick_filter_safe(A_def: str, B_def: str, op_name: str) -> str:
    """根据 A_def/B_def/op_name 安全选择筛选器，避免与 R 恒不相交"""
    candidates = ['units', 'non_units', 'zero_divisors']
    if A_def == 'units' and B_def == 'units':
        candidates = ['units']
    elif A_def in ('non_units', 'zero_divisors') and B_def in ('non_units', 'zero_divisors'):
        candidates = ['non_units', 'zero_divisors']
    return choice(candidates)


def pick_map() -> str:
    """原始随机映射（兼容）"""
    return choice(['mul_k', 'mul_k_then_square', 'square_then_mul_k'])


def pick_map_by_filter(filter_name: str) -> str:
    """根据筛选器选择映射：当筛选为 units 时优先带平方"""
    if filter_name == 'units':
        return choice(['mul_k_then_square', 'square_then_mul_k'])
    return choice(['mul_k', 'mul_k_then_square', 'square_then_mul_k'])


def op_symbol(op_name: str) -> str:
    """运算符号（对称差使用常见符号 △）"""
    if op_name == 'sym_diff':
        return '△'
    if op_name == 'union':
        return '∪'
    if op_name == 'intersection':
        return '∩'
    if op_name in ('A_minus_B', 'B_minus_A'):
        return '−'
    return '△'


def op_human_desc(op_name: str) -> str:
    """运算语义说明（中文）"""
    if op_name == 'sym_diff':
        return '包含属于其中一个但不同时属于两个的所有元素'
    if op_name == 'union':
        return '包含属于任一集合的所有元素'
    if op_name == 'intersection':
        return '包含同时属于两个集合的所有元素'
    if op_name == 'A_minus_B':
        return '包含属于 A 且不属于 B 的所有元素'
    if op_name == 'B_minus_A':
        return '包含属于 B 且不属于 A 的所有元素'
    return '包含属于其中一个但不同时属于两个的所有元素'


def get_op_expr(op_name: str) -> str:
    """表达式展示：A ◇ B 或 B − A 等"""
    sym = op_symbol(op_name)
    if op_name == 'B_minus_A':
        return 'B ' + sym + ' A'
    else:
        return 'A ' + sym + ' B'


# -----------------------
# 筛选与映射规则
# -----------------------
def filter_set(r: List[int], n: int, include_zero: bool, filter_name: str) -> List[int]:
    """按筛选规则过滤集合 R"""
    sr = set(r)
    if filter_name == 'units':
        base = set(get_units(n))
    elif filter_name == 'non_units':
        base = set(get_non_units(n, include_zero))
    elif filter_name == 'zero_divisors':
        base = set(get_zero_divisors(n, include_zero))
    else:
        base = set(get_units(n))
    return sorted(list(sr.intersection(base)))


def map_set(s: List[int], n: int, k: int, map_name: str) -> List[int]:
    """按映射规则对集合元素在模 n 下进行映射"""
    out = set()
    for x in s:
        if map_name == 'mul_k':
            y = (x * k) % n
        elif map_name == 'mul_k_then_square':
            y = ((x * k) % n)
            y = (y * y) % n
        elif map_name == 'square_then_mul_k':
            y = ((x * x) % n)
            y = (y * k) % n
        else:
            y = (x * k) % n
        out.add(y)
    return sorted(list(out))


def get_k_smallest_unit_gt1(n: int) -> int:
    """单位元集合中大于 1 的最小元素，若不存在则返回 1"""
    us = get_units(n)
    for u in us:
        if u > 1:
            return u
    return 1


def get_second_smallest_unit_gt1(n: int) -> int:
    """单位元集合中大于 1 的第二小元素，不存在则退化为 1"""
    us = [u for u in get_units(n) if u > 1]
    if len(us) >= 2:
        return us[1]
    return 1


def filter_human_desc(filter_name: str, include_zero: bool) -> str:
    """筛选规则严格中文说明（去除 在 R 中 前缀，避免拼接重复）"""
    zero_note = _zero_note(include_zero)
    if filter_name == 'units':
        return '保留属于单位元集合的元素（所有 a 满足 gcd(a, n) 等于 1）'
    if filter_name == 'non_units':
        return '保留属于非单位元集合的元素' + zero_note + '（所有 a 满足 gcd(a, n) 不等于 1）'
    if filter_name == 'zero_divisors':
        return '保留属于零因子集合的元素' + zero_note + '（所有 a 存在非零 b 使得 a×b ≡ 0 (mod n)）'
    return '保留属于单位元集合的元素（所有 a 满足 gcd(a, n) 等于 1）'


def map_human_desc(map_name: str) -> str:
    """映射规则人类可读说明（中文）"""
    if map_name == 'mul_k':
        return '将每个元素乘以 k 并对 n 取模'
    if map_name == 'mul_k_then_square':
        return '先乘以 k 对 n 取模再平方并对 n 取模'
    if map_name == 'square_then_mul_k':
        return '先平方对 n 取模再乘以 k 并对 n 取模'
    return '将每个元素乘以 k 并对 n 取模'


def fmt_expr_pipeline(op_expr: str, filter_desc: str, map_desc: str, k: int) -> str:
    """组合步骤说明，供题面展示（含记号 R、F、S）"""
    return '记 R 为 ' + op_expr + ' 的结果；然后在 R 中' + filter_desc + '得到 F；令 k 为单位元集合中大于 1 的最小元素（本题 k=' + str(k) + '）；最后在 F 上' + map_desc + '得到最终集合 S'


# -----------------------
# 结果计算（用于 YAML ans_formula）
# -----------------------
def compute_final_set(A: List[int], B: List[int], n: int, include_zero: bool,
                      op_name: str, filter_name: str, map_name: str) -> List[int]:
    """完整管线：R -> F -> S"""
    R = apply_op(A, B, op_name)
    F = filter_set(R, n, include_zero, filter_name)
    k = get_k_smallest_unit_gt1(n)
    S = map_set(F, n, k, map_name)
    return S


def count_final(A: List[int], B: List[int], n: int, include_zero: bool,
                op_name: str, filter_name: str, map_name: str) -> int:
    """最终集合元素个数"""
    return list_len(compute_final_set(A, B, n, include_zero, op_name, filter_name, map_name))


# -----------------------
# 验证与选参（扩展）
# -----------------------
def validate_instance_general(n: int, A_def: str, B_def: str, include_zero: bool, op_name: str) -> bool:
    """通用实例验证：基础非退化"""
    if n is None or n < 5:
        return False
    A = apply_set_def(A_def, n, include_zero)
    B = apply_set_def(B_def, n, include_zero)
    if list_len(A) == 0 or list_len(B) == 0:
        return False
    R = apply_op(A, B, op_name)
    if list_len(R) == 0:
        return False
    for col in (A, B, R):
        for v in col:
            if not (0 <= v < n):
                return False
    return True


def validate_instance_advanced(n: int, include_zero: bool, A_def: str, B_def: str,
                               op_name: str, filter_name: str, map_name: str) -> bool:
    """高级实例验证：确保多步非退化与差异性"""
    if n is None or n < 5:
        return False
    A = apply_set_def(A_def, n, include_zero)
    B = apply_set_def(B_def, n, include_zero)
    if list_len(A) == 0 or list_len(B) == 0:
        return False
    R = apply_op(A, B, op_name)
    if list_len(R) == 0:
        return False
    F = filter_set(R, n, include_zero, filter_name)
    if list_len(F) == 0:
        return False
    # 至少存在两个大于 1 的单位元，避免 k 退化为 1
    units_gt1 = [u for u in get_units(n) if u > 1]
    if list_len(units_gt1) < 2:
        return False
    k1 = get_k_smallest_unit_gt1(n)
    k2 = get_second_smallest_unit_gt1(n)
    S1 = map_set(F, n, k1, map_name)
    S2 = map_set(F, n, k2, map_name)
    if list_len(S1) == 0:
        return False
    # 确保不同备选 k 产生不同结果，防止答案歧义
    if S1 == S2:
        return False
    # 避免最终集合与中间集合完全一致（提高推理复杂度）
    if S1 == F:
        return False
    # 所有元素范围校验
    for col in (A, B, R, F, S1):
        for v in col:
            if not (0 <= v < n):
                return False
    return True


def ensure_unique_solution(n: int, include_zero: bool, A_def: str, B_def: str,
                           op_name: str, filter_name: str, map_name: str) -> bool:
    """唯一解与一致性验证：高效校验，限制在 O(n) 范围内"""
    return validate_instance_advanced(n, include_zero, A_def, B_def, op_name, filter_name, map_name)


def pick_n_general(n_min: int, n_max: int, include_zero: bool, A_def: str, B_def: str, op_name: str) -> int:
    """旧版：在区间中选择满足基础验证的 n"""
    if n_min is None or n_max is None:
        raise ValueError('n_min and n_max must be provided')
    if n_min > n_max:
        n_min, n_max = n_max, n_min
    for _ in range(200):
        n = randint(n_min, n_max)
        if validate_instance_general(n, A_def, B_def, include_zero, op_name):
            return n
    for n in range(n_min, n_max + 1):
        if validate_instance_general(n, A_def, B_def, include_zero, op_name):
            return n
    return (n_min + n_max) // 2


def pick_n_advanced(n_min: int, n_max: int, include_zero: bool, A_def: str, B_def: str,
                    op_name: str, filter_name: str, map_name: str) -> int:
    """在区间中选择满足高级验证的 n，优先随机抽样，再线性回退。无解则回退基础条件以维持出题率"""
    if n_min is None or n_max is None:
        raise ValueError('n_min and n_max must be provided')
    if n_min > n_max:
        n_min, n_max = n_max, n_min
    # 随机抽样
    for _ in range(400):
        n = randint(n_min, n_max)
        if validate_instance_advanced(n, include_zero, A_def, B_def, op_name, filter_name, map_name):
            return n
    # 线性扫描
    for n in range(n_min, n_max + 1):
        if validate_instance_advanced(n, include_zero, A_def, B_def, op_name, filter_name, map_name):
            return n
    # 若仍未找到，仍回退基础条件，避免完全无题（与 ensure_unique_solution 联动保证题目被丢弃重试）
    for _ in range(200):
        n = randint(n_min, n_max)
        if validate_instance_general(n, A_def, B_def, include_zero, op_name):
            return n
    return (n_min + n_max) // 2