# 文件名：puzzle_10_1.py

from itertools import permutations, product
from typing import List, Optional, Tuple, Dict
import random


def _apply_op(x: float, y: float, op: str) -> Optional[float]:
    """
    对两个数应用一个运算符；遇到非法除零时返回 None。
    只实现加減乘除四则运算，不做取整或截断。
    """
    if op == '+':
        return x + y
    if op == '-':
        return x - y
    if op == '*':
        return x * y
    if op == '/':
        if y == 0:
            return None
        return x / y
    raise ValueError('Unsupported operator')


def _eval_structure(
    struct_id: int,
    a: float,
    b: float,
    c: float,
    d: float,
    op1: str,
    op2: str,
    op3: str
) -> Tuple[Optional[float], str]:
    """
    在给定的括号结构下，对四个数和三个运算符进行运算。
    返回 (值, 表达式字符串)。若中间出现非法除零，则值为 None。

    注意: 本题在造题和判题时只使用结构 5:
    (a op1 b) op2 (c op3 d)
    其他结构实现仅作为工具函数示例。
    """
    # 只使用结构 5: (a op1 b) op2 (c op3 d)
    if struct_id == 5:
        v1 = _apply_op(a, b, op1)
        if v1 is None:
            return None, ''
        v2 = _apply_op(c, d, op3)
        if v2 is None:
            return None, ''
        v3 = _apply_op(v1, v2, op2)
        if v3 is None:
            return None, ''
        expr = f'({a}{op1}{b}){op2}({c}{op3}{d})'
        return v3, expr

    return None, ''


def _expr_uses_mul_or_div(expr: str) -> bool:
    """
    判断表达式中是否出现 * 或 / 运算符。
    用于实现题面约束: 若乘法或除法被允许, 最终表达式中至少使用一次 * 或 /。
    """
    return '*' in expr or '/' in expr


def _expr_uses_add_or_sub(expr: str) -> bool:
    """
    判断表达式中是否出现 + 或 - 运算符。
    与题面约束保持一致: 若加法或減法被允许, 最终表达式中至少使用一次 + 或 -。
    """
    return '+' in expr or '-' in expr


def find_all_target_expressions(
    nums: List[int],
    target: float,
    ops_allowed: List[str],
    max_collect: int = 2000
) -> List[str]:
    """
    给定 4 个整数、一个目标值 target 以及允许使用的运算符集合 ops_allowed，
    返回所有使用每个数恰好一次、仅用 ops_allowed 中的运算符和括号、
    计算结果为 target 的表达式字符串列表（不加双方括号）。

    只考虑括号结构 (a op1 b) op2 (c op3 d)，与题面中对结构的限定保持一致。
    同时满足:
    1) 每个整数恰好使用一次；
    2) 若允许运算符中包含乘法或除法, 则表达式中至少出现一次 * 或 /；
    3) 若允许运算符中包含加法或減法, 则表达式中至少出现一次 + 或 -。
    """
    if len(nums) != 4:
        raise ValueError('Exactly 4 numbers are required')

    if not ops_allowed:
        return []

    valid_ops = [op for op in ops_allowed if op in ['+', '-', '*', '/']]
    if not valid_ops:
        return []

    has_add_or_sub = any(op in ['+', '-'] for op in valid_ops)
    has_mul_or_div = any(op in ['*', '/'] for op in valid_ops)

    solutions: List[str] = []

    for a, b, c, d in permutations(nums, 4):
        for op1, op2, op3 in product(valid_ops, repeat=3):
            struct_id = 5
            val, expr = _eval_structure(struct_id, a, b, c, d, op1, op2, op3)
            if val is None:
                continue

            if has_mul_or_div and not _expr_uses_mul_or_div(expr):
                continue
            if has_add_or_sub and not _expr_uses_add_or_sub(expr):
                continue

            if abs(val - target) < 1e-9:
                solutions.append(expr)
                if len(solutions) >= max_collect:
                    return solutions
    return solutions


def build_ops_allowed(
    use_add: int,
    use_sub: int,
    use_mul: int,
    use_div: int
) -> List[str]:
    """
    将 0/1 标记转换为最终允许的运算符列表。
    约定: 1 表示允许, 0 表示禁止。
    题面约束: 至少有两种不同的基本运算符被允许使用。
    若 ops 种类数为 0 或 1, 抛出 ValueError('REGENERATE')。
    """
    ops: List[str] = []
    if use_add == 1:
        ops.append('+')
    if use_sub == 1:
        ops.append('-')
    if use_mul == 1:
        ops.append('*')
    if use_div == 1:
        ops.append('/')

    if not ops:
        raise ValueError('REGENERATE')

    if len(ops) == 1:
        raise ValueError('REGENERATE')

    return ops


def ops_desc_from_flags(
    use_add: int,
    use_sub: int,
    use_mul: int,
    use_div: int
) -> str:
    """
    根据 0/1 标记生成中文描述, 用于题面文本说明本题实际允许的运算符集合。
    """
    names = []
    if use_add == 1:
        names.append('加法')
    if use_sub == 1:
        names.append('減法')
    if use_mul == 1:
        names.append('乘法')
    if use_div == 1:
        names.append('除法')

    if not names:
        return '在本轮中没有任何基本运算符被允许因此本题设定无效'

    if len(names) == 1:
        return f'在本轮中只允许使用{names[0]}'
    if len(names) == 2:
        return f'在本轮中只允许使用{names[0]}和{names[1]}'
    if len(names) == 3:
        return f'在本轮中只允许使用{names[0]}、{names[1]}和{names[2]}'
    return '在本轮中四种基本运算加減乘除都可以使用'


def _enumerate_all_expressions_with_values(
    nums: List[int],
    ops_allowed: List[str],
) -> List[Tuple[str, float]]:
    """
    在给定四个整数和允许运算符集合的前提下, 枚举所有合法表达式及其对应的数值。
    返回列表 [(expr_str, value_float), ...]。

    仅供内部使用。只考虑结构 (a op1 b) op2 (c op3 d)。
    """
    if len(nums) != 4:
        raise ValueError('Exactly 4 numbers are required')

    valid_ops = [op for op in ops_allowed if op in ['+', '-', '*', '/']]
    if not valid_ops:
        return []

    results: List[Tuple[str, float]] = []

    for a, b, c, d in permutations(nums, 4):
        for op1, op2, op3 in product(valid_ops, repeat=3):
            struct_id = 5
            val, expr = _eval_structure(struct_id, a, b, c, d, op1, op2, op3)
            if val is None:
                continue
            results.append((expr, val))
    return results


def generate_unique_target_and_expr(
    nums: List[int],
    ops_allowed: List[str]
) -> Tuple[int, str]:
    """
    根据给定的四个整数和允许运算符集合, 先枚举全部合法表达式,
    然后在所有结果中挑选一个“只由唯一表达式产生”的整数值作为目标值,
    并返回 (target_value, expr_string)。

    约定:
    - 只考虑结构 (a op1 b) op2 (c op3 d);
    - target_value 为 int, 等于某个表达式结果四舍五入后的整数, 且与原值误差 < 1e-9;
    - 仅保留结果为整数的表达式;
    - 若允许运算符中包含乘法或除法, 只考虑至少使用一次 * 或 / 的表达式;
    - 若允许运算符中包含加法或減法, 只考虑至少使用一次 + 或 - 的表达式;
    - 对每个整数值, 若其对应的表达式数量为 1, 则视为可用目标值。
    若不存在任何这样的候选, 则抛出 ValueError('REGENERATE')。
    """
    valid_ops = [op for op in ops_allowed if op in ['+', '-', '*', '/']]
    if not valid_ops:
        raise ValueError('REGENERATE')

    all_expr_vals = _enumerate_all_expressions_with_values(nums, valid_ops)
    if not all_expr_vals:
        raise ValueError('REGENERATE')

    has_mul_or_div = any(op in ['*', '/'] for op in valid_ops)
    has_add_or_sub = any(op in ['+', '-'] for op in valid_ops)

    filtered: List[Tuple[str, float]] = []
    for expr, val in all_expr_vals:
        if has_mul_or_div and not _expr_uses_mul_or_div(expr):
            continue
        if has_add_or_sub and not _expr_uses_add_or_sub(expr):
            continue
        filtered.append((expr, val))

    if not filtered:
        raise ValueError('REGENERATE')

    buckets: Dict[int, List[str]] = {}
    for expr, val in filtered:
        nearest_int = int(round(val))
        if abs(val - nearest_int) < 1e-9:
            if nearest_int not in buckets:
                buckets[nearest_int] = []
            if expr not in buckets[nearest_int]:
                buckets[nearest_int].append(expr)

    candidates: List[Tuple[int, str]] = []
    for k, expr_list in buckets.items():
        if len(expr_list) == 1:
            candidates.append((k, expr_list[0]))

    if not candidates:
        raise ValueError('REGENERATE')

    target_value, expr = random.choice(candidates)
    return target_value, expr


def safe_generate_unique_target_and_expr(
    nums: List[int],
    ops_allowed: List[str],
    max_retry: int = 50
) -> Tuple[int, str]:
    """
    保留原有接口以兼容旧调用方式。若无法产生唯一目标值,
    抛出 ValueError('NO_UNIQUE_TARGET')。
    """
    if not ops_allowed or len(ops_allowed) == 1:
        raise ValueError('NO_UNIQUE_TARGET')

    try:
        return generate_unique_target_and_expr(nums, ops_allowed)
    except ValueError as e:
        if str(e) == 'REGENERATE':
            raise ValueError('NO_UNIQUE_TARGET') from e
        raise


def wrap_expr_with_brackets(expr: str) -> str:
    """
    将不带双方括号的表达式字符串包装成[[表达式]]形式, 作为最终答案。
    """
    return f'[[{expr}]]'


def get_target_expr_for_given_numbers(
    nums: List[int],
    target: float,
    ops_allowed: List[str],
    max_collect: int = 2000
) -> List[str]:
    """
    辅助函数: 在给定四个整数 nums、目标值 target 和允许运算符集合 ops_allowed 的前提下,
    返回所有使用这四个数各一次且只用一次、只使用 ops_allowed 中运算符和括号、
    计算结果恰好等于 target 的表达式列表（不加双方括号）。
    只考虑括号结构 (a op1 b) op2 (c op3 d)。
    """
    return find_all_target_expressions(nums, target, ops_allowed, max_collect=max_collect)


def build_unique_nums_ops_and_expr(
    max_retry: int = 200
) -> Tuple[List[int], List[str], int, str]:
    """
    逆向构造模块:
    - 随机选择一组允许运算符 ops_allowed, 至少包含一种加/減, 且至少包含一种乘/除;
    - 随机选择四个整数 nums;
    - 枚举结构 (a op1 b) op2 (c op3 d) 下的所有表达式, 随机选一个表达式,
      以该表达式的整数结果作为目标值 target;
    - 再次用 find_all_target_expressions 校验: 在该 nums 与 ops_allowed 下,
      只有这一种表达式能得到 target;
    若在 max_retry 次尝试内找不到满足条件的组合, 抛出 ValueError('NO_UNIQUE_CONSTRUCTION')。
    """
    # 所有可能的运算符
    all_ops = ['+', '-', '*', '/']

    for _ in range(max_retry):
        # 1. 随机构造 ops_allowed, 要求至少一种加/減, 至少一种乘/除
        # 先随机决定是否启用每个运算符
        chosen = []
        for op in all_ops:
            if random.random() < 0.7:
                chosen.append(op)
        # 防止为空
        if not chosen:
            chosen.append(random.choice(all_ops))

        # 至少两种运算符
        if len(chosen) < 2:
            # 尝试补一个不同的
            remain = [op for op in all_ops if op not in chosen]
            if remain:
                chosen.append(random.choice(remain))

        ops_allowed = sorted(set(chosen))

        has_add_or_sub = any(op in ['+', '-'] for op in ops_allowed)
        has_mul_or_div = any(op in ['*', '/'] for op in ops_allowed)
        if not (has_add_or_sub and has_mul_or_div):
            continue

        # 2. 随机生成四个整数 nums
        # 为保证多样性且计算量稳定, 在一个相对紧凑的区间随机取值
        nums = [random.randint(-9, 20) for _ in range(4)]

        # 3. 枚举所有表达式及其值, 并过滤掉不满足题面附加要求的
        all_expr_vals = _enumerate_all_expressions_with_values(nums, ops_allowed)
        if not all_expr_vals:
            continue

        filtered: List[Tuple[str, float]] = []
        for expr, val in all_expr_vals:
            if has_mul_or_div and not _expr_uses_mul_or_div(expr):
                continue
            if has_add_or_sub and not _expr_uses_add_or_sub(expr):
                continue
            # 只接受结果为整数的表达式
            nearest_int = int(round(val))
            if abs(val - nearest_int) < 1e-9:
                filtered.append((expr, float(nearest_int)))

        if not filtered:
            continue

        # 4. 随机挑选一个表达式, 然后检验唯一性
        expr, val_int = random.choice(filtered)
        target_value = int(val_int)

        all_for_target = find_all_target_expressions(
            nums=nums,
            target=float(target_value),
            ops_allowed=ops_allowed,
            max_collect=3  # 超过2个就没必要继续收集
        )
        if len(all_for_target) == 1 and all_for_target[0] == expr:
            # 找到满足唯一性的构造
            return nums, ops_allowed, target_value, expr

    raise ValueError('NO_UNIQUE_CONSTRUCTION')