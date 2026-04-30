# file: puzzle_10_0.py
import random
from fractions import Fraction
from typing import List, Tuple, Set, Optional, Dict

# 表达式节点类型：('num', '3') 或 ('+', left, right) / ('*', left, right) / ('-', left, right) / ('/', left, right)
Node = Tuple

def is_int(fr: Fraction) -> bool:
    return fr.denominator == 1

def _flatten(op: str, node: Node) -> List[Node]:
    # 将同类二元操作 (+ 或 *) 的树拉平成列表，便于做交换、结合的规范化
    if not isinstance(node, tuple):
        return [node]
    tag = node[0]
    if tag != op:
        return [node]
    return _flatten(op, node[1]) + _flatten(op, node[2])

def _canon_str(node: Node) -> str:
    # 表达式规范化：
    # - 对 + 与 *：拉平后对子串排序，整个片段括号包裹，并以连加或连乘形式展示
    # - 对 - 与 /：保留方向，递归规范化，括号包裹
    # - 对数字：直接数字串
    tag = node[0]
    if tag == 'num':
        return node[1]
    if tag in ('+', '*'):
        items = _flatten(tag, node)
        parts = [_canon_str(it) for it in items]
        parts.sort()
        return '(' + (tag.join(parts)) + ')'
    if tag == '-':
        left = _canon_str(node[1])
        right = _canon_str(node[2])
        return f'({left}-{right})'
    if tag == '/':
        left = _canon_str(node[1])
        right = _canon_str(node[2])
        return f'({left}/{right})'
    return '<?>'

def _merge_counts(c1: Dict[str, int], c2: Dict[str, int]) -> Dict[str, int]:
    r = {'+': 0, '-': 0, '*': 0, '/': 0}
    for k in r.keys():
        r[k] = c1.get(k, 0) + c2.get(k, 0)
    return r

def _inc_count(c: Dict[str, int], op: str) -> Dict[str, int]:
    r = dict(c)
    r[op] = r.get(op, 0) + 1
    return r

def _agg_counts(values: List[Tuple[Fraction, Node, Dict[str, int]]]) -> Dict[str, int]:
    # 聚合当前状态已使用运算符总计数
    agg = {'+': 0, '-': 0, '*': 0, '/': 0}
    for _, _, c in values:
        for k in agg.keys():
            agg[k] += c.get(k, 0)
    return agg

def _state_key(values: List[Tuple[Fraction, Node, Dict[str, int]]]) -> Tuple:
    # 记忆化键：按数值与该子树的运算符计数构造多重集键
    # 每个元素键：(num, den, plus, minus, mul, div)
    parts = []
    for v, _, c in values:
        parts.append((v.numerator, v.denominator, c.get('+', 0), c.get('-', 0), c.get('*', 0), c.get('/', 0)))
    parts.sort()
    return tuple(parts)

def _try_ops_rules(a: Tuple[Fraction, Node, Dict[str, int]],
                   b: Tuple[Fraction, Node, Dict[str, int]],
                   ops_allowed: List[str],
                   allow_fraction_intermediate: bool,
                   forbid_negative_intermediate: bool,
                   forbid_target_intermediate: bool,
                   target: int,
                   n_after: int,
                   abs_bound: Optional[int]) -> List[Tuple[Fraction, Node, Dict[str, int]]]:
    # 基于两个结点尝试所有被允许的二元操作，返回新值与新结点及运算符计数
    res: List[Tuple[Fraction, Node, Dict[str, int]]] = []
    av, an, ac = a
    bv, bn, bc = b

    def accept(val: Fraction) -> bool:
        if forbid_negative_intermediate and val < 0:
            return False
        if not allow_fraction_intermediate and not is_int(val):
            return False
        if abs_bound is not None and abs(val) > abs_bound:
            return False
        if forbid_target_intermediate and n_after > 1 and val == Fraction(target, 1):
            return False
        return True

    base_counts = _merge_counts(ac, bc)

    # 加法（交换律：只做一次，去重靠规范化）
    if '+' in ops_allowed:
        nv = av + bv
        if accept(nv):
            res.append((nv, ('+', an, bn), _inc_count(base_counts, '+')))
    # 乘法（交换律：只做一次）
    if '*' in ops_allowed:
        nv = av * bv
        if accept(nv):
            res.append((nv, ('*', an, bn), _inc_count(base_counts, '*')))
    # 减法（有向）
    if '-' in ops_allowed:
        nv = av - bv
        if accept(nv):
            res.append((nv, ('-', an, bn), _inc_count(base_counts, '-')))
        nv = bv - av
        if accept(nv):
            res.append((nv, ('-', bn, an), _inc_count(base_counts, '-')))
    # 除法（有向，分母不可为 0；若不允许分数，则要求整除）
    if '/' in ops_allowed:
        if bv != 0:
            nv = av / bv
            ok = True
            if not allow_fraction_intermediate and not is_int(nv):
                ok = False
            if ok and accept(nv):
                res.append((nv, ('/', an, bn), _inc_count(base_counts, '/')))
        if av != 0:
            nv = bv / av
            ok = True
            if not allow_fraction_intermediate and not is_int(nv):
                ok = False
            if ok and accept(nv):
                res.append((nv, ('/', bn, an), _inc_count(base_counts, '/')))
    return res

def _search_all_rules(values: List[Tuple[Fraction, Node, Dict[str, int]]],
                      target: int,
                      ops_allowed: List[str],
                      must_use_ops: List[str],
                      allow_fraction_intermediate: bool,
                      forbid_negative_intermediate: bool,
                      forbid_target_intermediate: bool,
                      abs_bound: Optional[int],
                      min_distinct_ops_used: int,
                      memo: Dict[Tuple, Set[str]],
                      cap: int) -> Set[str]:
    # 递归枚举所有可能表达式的规范化字符串，筛选等于 target 的那些，做集合去重（带记忆化、前向剪枝与唯一性早停）
    n = len(values)

    # 前向剪枝：剩余步数与必用运算符覆盖能力
    agg = _agg_counts(values)
    remaining_steps = n - 1
    not_used_must = [op for op in must_use_ops if agg.get(op, 0) == 0]
    if len(not_used_must) > remaining_steps:
        return set()

    # 前向剪枝：不同运算符种类可达上界
    used_distinct = sum(1 for opk in ('+', '-', '*', '/') if agg.get(opk, 0) > 0)
    allowed_set = set(ops_allowed)
    not_used_allowed = [op for op in ('+', '-', '*', '/') if (op in allowed_set and agg.get(op, 0) == 0)]
    max_add_distinct = min(remaining_steps, len(not_used_allowed))
    if used_distinct + max_add_distinct < min_distinct_ops_used:
        return set()

    # 记忆化查缓存
    key = _state_key(values)
    if key in memo:
        return memo[key]

    sols: Set[str] = set()
    if n == 1:
        v, node, counts = values[0]
        if v == Fraction(target, 1):
            # 检查必用运算符是否覆盖
            ok = True
            if must_use_ops:
                for op in must_use_ops:
                    if counts.get(op, 0) < 1:
                        ok = False
                        break
            # 检查不同运算符种类数要求
            distinct_ops = sum(1 for opk in ('+', '-', '*', '/') if counts.get(opk, 0) > 0)
            if distinct_ops < min_distinct_ops_used:
                ok = False
            if ok:
                s = _canon_str(node)
                if s.startswith('(') and s.endswith(')'):
                    s = s[1:-1]
                sols.add(s)
                # 唯一性早停：达到上限立即返回
                if len(sols) >= cap:
                    memo[key] = sols
                    return memo[key]
        memo[key] = sols
        return memo[key]

    # 枚举合并
    stop_outer = False
    for i in range(n):
        if stop_outer:
            break
        for j in range(i + 1, n):
            a = values[i]
            b = values[j]
            rest = [values[k] for k in range(n) if k != i and k != j]
            n_after = len(rest) + 1
            next_nodes = _try_ops_rules(
                a, b, ops_allowed,
                allow_fraction_intermediate,
                forbid_negative_intermediate,
                forbid_target_intermediate,
                target, n_after, abs_bound
            )
            for nv, nn, nc in next_nodes:
                sub = _search_all_rules(
                    rest + [(nv, nn, nc)],
                    target, ops_allowed, must_use_ops,
                    allow_fraction_intermediate,
                    forbid_negative_intermediate,
                    forbid_target_intermediate,
                    abs_bound,
                    min_distinct_ops_used,
                    memo,
                    cap
                )
                if sub:
                    sols |= sub
                    # 唯一性早停：达到上限立即剪枝
                    if len(sols) >= cap:
                        stop_outer = True
                        break
            if stop_outer:
                break
    memo[key] = sols
    return sols

def count_solutions_rules(nums: List[int],
                          target: int,
                          ops_allowed: List[str],
                          allow_fraction_intermediate: bool,
                          forbid_negative_intermediate: bool,
                          must_use_ops: Optional[List[str]] = None,
                          forbid_target_intermediate: bool = False,
                          intermediate_abs_bound: Optional[int] = None,
                          min_distinct_ops_used: int = 1,
                          cap: int = 2) -> int:
    """
    仅统计到 cap 个解即早停（默认 cap=2 用于判定唯一解），显著降低耗时。
    """
    must_use_ops = must_use_ops or []
    states = [(Fraction(x, 1), ('num', str(x)), {'+': 0, '-': 0, '*': 0, '/': 0}) for x in nums]
    memo: Dict[Tuple, Set[str]] = {}
    sols = _search_all_rules(
        states, target, ops_allowed, must_use_ops,
        allow_fraction_intermediate, forbid_negative_intermediate,
        forbid_target_intermediate, intermediate_abs_bound,
        min_distinct_ops_used, memo, cap
    )
    return len(sols)

def find_unique_expression_rules(nums: List[int],
                                 target: int,
                                 ops_allowed: List[str],
                                 allow_fraction_intermediate: bool,
                                 forbid_negative_intermediate: bool,
                                 must_use_ops: Optional[List[str]] = None,
                                 forbid_target_intermediate: bool = False,
                                 intermediate_abs_bound: Optional[int] = None,
                                 min_distinct_ops_used: int = 1) -> Optional[str]:
    must_use_ops = must_use_ops or []
    states = [(Fraction(x, 1), ('num', str(x)), {'+': 0, '-': 0, '*': 0, '/': 0}) for x in nums]
    memo: Dict[Tuple, Set[str]] = {}
    sols = _search_all_rules(
        states, target, ops_allowed, must_use_ops,
        allow_fraction_intermediate, forbid_negative_intermediate,
        forbid_target_intermediate, intermediate_abs_bound,
        min_distinct_ops_used, memo, cap=2
    )
    if len(sols) == 1:
        return next(iter(sols))
    return None

def format_expression_rules(nums: List[int],
                            target: int,
                            ops_allowed: List[str],
                            allow_fraction_intermediate: bool,
                            forbid_negative_intermediate: bool,
                            must_use_ops: Optional[List[str]] = None,
                            forbid_target_intermediate: bool = False,
                            intermediate_abs_bound: Optional[int] = None,
                            min_distinct_ops_used: int = 1) -> Optional[str]:
    """
    返回展示格式的唯一表达式：将 * 替换为 ×，/ 替换为 ÷，去除最外层冗余括号，去空格，并包裹 [[...]]。
    若不存在唯一解，返回 None。
    """
    expr = find_unique_expression_rules(
        nums, target, ops_allowed,
        allow_fraction_intermediate, forbid_negative_intermediate,
        must_use_ops, forbid_target_intermediate, intermediate_abs_bound,
        min_distinct_ops_used
    )
    if expr is None:
        return None
    pretty = expr.replace('*', '×').replace('/', '÷')
    # 去可能的全包裹外括号（仅美化）
    if pretty.startswith('(') and pretty.endswith(')'):
        depth = 0
        ok = True
        for i, ch in enumerate(pretty):
            if ch == '(':
                depth += 1
            elif ch == ')':
                depth -= 1
                if depth == 0 and i != len(pretty) - 1:
                    ok = False
                    break
        if ok:
            pretty = pretty[1:-1]
    # 保证无空格（规范化生成本就无空格，此处再保险）
    pretty = ''.join(pretty.split())
    return f'[[{pretty}]]'

def gen_numbers_unique_rules(n_count: int,
                             deck_min: int,
                             deck_max: int,
                             target: int,
                             allow_repeat: bool,
                             ops_allowed: List[str],
                             allow_fraction_intermediate: bool,
                             forbid_negative_intermediate: bool,
                             must_use_ops: Optional[List[str]] = None,
                             forbid_target_intermediate: bool = False,
                             intermediate_abs_bound: Optional[int] = None,
                             min_distinct_ops_used: int = 1,
                             max_trials: int = 8000) -> List[int]:
    """
    在参数范围内随机抽取数字，直至在规则约束下唯一规范化表达式个数为 1。
    规则约束包含：必用运算符、至少 min_distinct_ops_used 种不同运算符、
    是否允许分数、是否允许负数、中间值绝对值上界、是否禁止中间等于目标值。
    当不允许重复时，必须保证范围内可选数不少于 n_count，否则抛出异常。
    使用早停唯一性统计，极大降低整体耗时。
    """
    if n_count <= 0:
        raise ValueError('n_count must be positive')
    if deck_min > deck_max:
        deck_min, deck_max = deck_max, deck_min
    if deck_min < 1:
        deck_min = 1
    rng_vals = list(range(deck_min, deck_max + 1))
    must_use_ops = must_use_ops or []
    # 若允许的不同运算符数量本身小于要求，直接抛错以避免无谓搜索
    if len(set(ops_allowed)) < min_distinct_ops_used:
        raise RuntimeError('ops_allowed has fewer distinct operators than required')
    # 不允许重复但范围不足，直接报错，避免题面与数据不一致
    if not allow_repeat and len(rng_vals) < n_count:
        raise RuntimeError('Non-repetition requested but range size is smaller than n_count')
    for _ in range(max_trials):
        if allow_repeat:
            nums = [random.randint(deck_min, deck_max) for _ in range(n_count)]
        else:
            nums = random.sample(rng_vals, n_count)
        # 简单剪枝：避免全相等等退化
        if len(set(nums)) < 2:
            continue
        # 唯一性检查（在规则约束下，cap=2 早停）
        cnt = count_solutions_rules(
            nums, target, ops_allowed,
            allow_fraction_intermediate, forbid_negative_intermediate,
            must_use_ops, forbid_target_intermediate, intermediate_abs_bound,
            min_distinct_ops_used, cap=2
        )
        if cnt == 1:
            return nums
    raise RuntimeError('Failed to find a unique-solution instance within max_trials')

def choose_ops_subset(ops_universe: List[str], ops_min: int, ops_max: int) -> List[str]:
    # 从给定运算集合中随机选取大小位于 [ops_min, ops_max] 的子集
    if ops_min < 1:
        ops_min = 1
    if ops_max > len(ops_universe):
        ops_max = len(ops_universe)
    if ops_min > ops_max:
        ops_min, ops_max = ops_max, ops_min
    k = random.randint(ops_min, ops_max)
    return sorted(random.sample(ops_universe, k))

def choose_must_ops_subset(ops_allowed: List[str], max_must_ops: int) -> List[str]:
    # 从已允许的运算符中随机选择 1..max_must_ops 个作为必用运算符（当 max_must_ops>0 且可选数量>0）
    if max_must_ops < 0:
        max_must_ops = 0
    upper = min(max_must_ops, len(ops_allowed))
    if upper <= 0:
        return []
    # 至少选择 1 个，提升规则复杂度
    k = random.randint(1, upper)
    return sorted(random.sample(ops_allowed, k))

def rules_summary(ops_allowed: List[str],
                  must_use_ops: List[str],
                  allow_fraction_intermediate: bool,
                  forbid_negative_intermediate: bool,
                  forbid_target_intermediate: bool,
                  enable_intermediate_abs_bound: bool,
                  intermediate_abs_bound: Optional[int],
                  allow_repeat: bool,
                  min_distinct_ops_used: int) -> str:
    # 生成中文规则说明文本（无英文引号），用于题面渲染
    # 运算符符号映射（题面与答案统一使用符号）
    op_symbol = {'+': '+', '-': '-', '*': '×', '/': '÷'}
    ops_sym = '、'.join(op_symbol.get(op, op) for op in ops_allowed)

    frac_part = '运算过程中允许出现分数' if allow_fraction_intermediate else '运算过程中不允许出现分数'
    neg_part = '运算过程中允许出现负数' if not forbid_negative_intermediate else '运算过程中不允许出现负数'
    tip = '仅能使用上述符号与半角括号 示例 [[(1+2)+3]] 或 [[(1×2)+3]]'
    must_part = ''
    if must_use_ops:
        must_text = '、'.join(op_symbol.get(op, op) for op in must_use_ops)
        must_part = f' 且必须分别至少使用一次如下运算符 {must_text}'
    early_part = ' 且在用完全部数字之前不得得到目标值' if forbid_target_intermediate else ''
    bound_part = ''
    if enable_intermediate_abs_bound and intermediate_abs_bound is not None:
        bound_part = f' 且任一步的中间结果绝对值不超过 {intermediate_abs_bound}'
    repeat_part = ' 数字可能重复 若出现相同数字则视为不同卡片 每个数字实例必须且只能使用一次' if allow_repeat else ' 数字不重复 每个数字实例必须且只能使用一次'
    distinct_part = f' 且最终表达式必须至少使用不同的 {min_distinct_ops_used} 种运算符'
    binary_part = ' 所有运算均为二元运算 不可使用一元负号 不可使用未列出的其他运算符'
    div_part = ' 除法分母不可为零' + ('' if allow_fraction_intermediate else ' 且在不允许分数时每次除法必须整除')
    norm_part = ' 书写规范 对加法或乘法的同类项进行合并并按字典序从小到大排列 展示为括号内的连加或连乘 例如 (1+2+3) 或 (1×2×3) 减法与除法保持左右顺序 表达式中不包含空格 最外层不再整体加一层括号 最终将整个表达式用双方括号包裹'

    return f'可用运算符为 {ops_sym}{must_part} {tip} {frac_part} {neg_part}{early_part}{bound_part}{repeat_part}{distinct_part}{binary_part}{div_part}{norm_part}'

def find_24_expression(nums: List[int],
                       target: int,
                       ops_allowed: List[str],
                       allow_fraction_intermediate: bool,
                       forbid_negative_intermediate: bool,
                       must_use_ops: Optional[List[str]] = None,
                       forbid_target_intermediate: bool = False,
                       intermediate_abs_bound: Optional[int] = None,
                       min_distinct_ops_used: int = 1) -> Optional[str]:
    """
    返回展示格式的唯一表达式 [[...]]；若不存在唯一解则返回 None。
    """
    return format_expression_rules(
        nums, target, ops_allowed,
        allow_fraction_intermediate, forbid_negative_intermediate,
        must_use_ops, forbid_target_intermediate, intermediate_abs_bound,
        min_distinct_ops_used
    )

def validate_answer_rules(ans_str: str,
                          nums: List[int],
                          target: int,
                          ops_allowed: List[str],
                          allow_fraction_intermediate: bool,
                          forbid_negative_intermediate: bool,
                          must_use_ops: Optional[List[str]] = None,
                          forbid_target_intermediate: bool = False,
                          intermediate_abs_bound: Optional[int] = None,
                          min_distinct_ops_used: int = 1) -> bool:
    """
    统一进行答案校验，避免在 YAML 中出现复杂引号。
    校验内容：
      1) ans_str 必须是字符串，且以 [[ 开始、以 ]] 结束；
      2) 在题面约束下唯一解个数为 1（早停统计）；
      3) ans_str 必须与 format_expression_rules 计算得到的唯一表达式完全一致。
    """
    if not isinstance(ans_str, str):
        return False
    if len(ans_str) < 4:
        return False
    if not (ans_str.startswith('[[') and ans_str.endswith(']]')):
        return False
    # 唯一性检验（cap=2 早停）
    cnt = count_solutions_rules(
        nums, target, ops_allowed,
        allow_fraction_intermediate, forbid_negative_intermediate,
        must_use_ops, forbid_target_intermediate, intermediate_abs_bound,
        min_distinct_ops_used, cap=2
    )
    if cnt != 1:
        return False
    expected = format_expression_rules(
        nums, target, ops_allowed,
        allow_fraction_intermediate, forbid_negative_intermediate,
        must_use_ops, forbid_target_intermediate, intermediate_abs_bound,
        min_distinct_ops_used
    )
    if expected is None:
        return False
    return ans_str == expected

def format_numbers(numbers: List[int]) -> str:
    # 将数字列表格式化为用逗号加空格分隔的字符串
    return ', '.join(str(x) for x in numbers)