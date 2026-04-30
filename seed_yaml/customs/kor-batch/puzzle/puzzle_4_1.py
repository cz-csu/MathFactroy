# puzzle_4_5.py
import random
import itertools
import time
from typing import Dict, List, Tuple, Callable, Any, Optional

# ----------------------------
# 线索类别集合常量（与 sample_types 保持一致）
# ----------------------------
REL_TYPES = {
    'left_of', 'right_of', 'adjacent', 'not_adjacent', 'immediate_right',
    'immediate_left', 'distance', 'between', 'between_count', 'relative_offset_right', 'chain'
}
POS_TYPES = {'end', 'not_end', 'not_at_pos', 'half', 'parity'}
ARITH_TYPES = {'symmetric', 'sum_eq'}

# ----------------------------
# 枚举与唯一性检查（带上限与时间限制）
# ----------------------------
def _perm_solutions(
    names: List[str],
    n: int,
    constraints: List[Dict[str, Any]],
    max_solutions: Optional[int] = None,
    time_limit_sec: Optional[float] = None
) -> List[Dict[str, int]]:
    """
    枚举满足约束的解集：
      - max_solutions: 若设定则最多收集到该数量即停止（用于唯一性检验时加速）
      - time_limit_sec: 总枚举时间限制，超出则提前返回当前结果
    """
    start = time.time()
    pos_list = list(range(1, n + 1))
    solutions = []
    for perm in itertools.permutations(pos_list, len(names)):
        if time_limit_sec is not None and (time.time() - start) > time_limit_sec:
            break
        assign = {name: perm[i] for i, name in enumerate(names)}
        if _satisfy_all(assign, n, constraints):
            solutions.append(assign)
            if max_solutions is not None and len(solutions) >= max_solutions:
                break
    return solutions


def _satisfy_all(assign: Dict[str, int], n: int, constraints: List[Dict[str, Any]]) -> bool:
    for c in constraints:
        if not _check_constraint(assign, n, c):
            return False
    return True


# ----------------------------
# 约束类型判定器（扩展）
# ----------------------------
def _check_constraint(assign: Dict[str, int], n: int, c: Dict[str, Any]) -> bool:
    t = c['type']
    args = c['args']
    if t == 'left_of':
        x, y = args
        return assign[x] < assign[y]
    if t == 'right_of':
        x, y = args
        return assign[x] > assign[y]
    if t == 'adjacent':
        x, y = args
        return abs(assign[x] - assign[y]) == 1
    if t == 'not_adjacent':
        x, y = args
        return abs(assign[x] - assign[y]) != 1
    if t == 'immediate_right':
        x, y = args
        return assign[x] == assign[y] + 1
    if t == 'immediate_left':
        x, y = args
        return assign[x] + 1 == assign[y]
    if t == 'end':
        x, = args
        return assign[x] in (1, n)
    if t == 'not_end':
        x, = args
        return assign[x] not in (1, n)
    if t == 'not_at_pos':
        x, p = args
        return assign[x] != p
    if t == 'distance':
        x, y, d = args
        return abs(assign[x] - assign[y]) == d
    if t == 'between':
        x, y, z = args
        return min(assign[y], assign[z]) < assign[x] < max(assign[y], assign[z])
    if t == 'between_count':
        x, y, d = args
        return abs(assign[x] - assign[y]) - 1 == d
    if t == 'relative_offset_right':
        x, y, k = args
        return assign[y] == assign[x] + k
    if t == 'chain':
        seq = list(args)  # ['A','B','C',...]
        for i in range(len(seq) - 1):
            if not (assign[seq[i]] < assign[seq[i + 1]]):
                return False
        return True
    if t == 'half':
        x, side = args  # side in {'left','right'}
        mid = (n + 1) / 2.0
        if side == 'left':
            return assign[x] < mid
        else:
            return assign[x] > mid
    if t == 'parity':
        x, kind = args  # kind in {'even','odd'}
        return (assign[x] % 2 == 0) if kind == 'even' else (assign[x] % 2 == 1)
    if t == 'symmetric':
        x, y = args
        return assign[x] + assign[y] == (n + 1)
    if t == 'sum_eq':
        group, val = args  # group: List[str], val: int
        total = sum(assign[g] for g in group)
        return total == val
    return False


# ----------------------------
# 文案渲染与风格
# ----------------------------
def _render_constraint_text(c: Dict[str, Any], style: str = 'concise') -> str:
    """
    将约束渲染为中文线索文本，支持 concise 与 verbose 两种风格。
    为避免歧义，end/not_end 在两种风格下均采用明确表述。
    """
    t = c['type']
    args = c['args']
    verbose = (style == 'verbose')

    if t == 'left_of':
        x, y = args
        return f'{x} 在 {y} 的左边' if not verbose else f'{x} 的位置编号小于 {y} 的位置编号'
    if t == 'right_of':
        x, y = args
        return f'{x} 在 {y} 的右边' if not verbose else f'{x} 的位置编号大于 {y} 的位置编号'
    if t == 'adjacent':
        x, y = args
        return f'{x} 与 {y} 相邻' if not verbose else f'{x} 和 {y} 的位置相差 1'
    if t == 'not_adjacent':
        x, y = args
        return f'{x} 与 {y} 不相邻' if not verbose else f'{x} 和 {y} 的位置不是相差 1'
    if t == 'immediate_right':
        x, y = args
        return f'{x} 紧挨在 {y} 的右侧' if not verbose else f'{x} 的位置等于 {y} 的位置加 1'
    if t == 'immediate_left':
        x, y = args
        return f'{x} 紧挨在 {y} 的左侧' if not verbose else f'{x} 的位置等于 {y} 的位置减 1'
    if t == 'end':
        x, = args
        return f'{x} 位于最左或最右的座位'
    if t == 'not_end':
        x, = args
        return f'{x} 不在最左或最右的座位'
    if t == 'not_at_pos':
        x, p = args
        return f'{x} 不在第 {p} 位' if not verbose else f'{x} 的位置不是第 {p} 位'
    if t == 'distance':
        x, y, d = args
        return f'{x} 与 {y} 相隔 {d} 个座位' if not verbose else f'{x} 和 {y} 的位置编号相差 {d}'
    if t == 'between':
        x, y, z = args
        return f'{x} 在 {y} 和 {z} 之间' if not verbose else f'{x} 的位置位于 {y} 与 {z} 的位置编号之间'
    if t == 'between_count':
        x, y, d = args
        return f'{x} 与 {y} 之间有 {d} 个座位' if not verbose else f'{x} 和 {y} 之间的空位数为 {d}'
    if t == 'relative_offset_right':
        x, y, k = args
        return f'{y} 在 {x} 的右侧第 {k} 位' if not verbose else f'{y} 的位置等于 {x} 的位置加 {k}'
    if t == 'chain':
        seq = list(args)
        mid = '、'.join(seq)
        return f'{mid} 从左到右依次递增' if not verbose else f'{mid} 的位置按从左到右严格递增'
    if t == 'half':
        x, side = args
        cn = '左半区' if side == 'left' else '右半区'
        return f'{x} 在{cn}' if not verbose else f'{x} 位于{cn}的座位范围'
    if t == 'parity':
        x, kind = args
        cn = '偶数位' if kind == 'even' else '奇数位'
        return f'{x} 在{cn}' if not verbose else f'{x} 的位置是{cn}'
    if t == 'symmetric':
        x, y = args
        return f'{x} 与 {y} 关于中点对称' if not verbose else f'{x} 与 {y} 的位置关于中点呈镜像对称'
    if t == 'sum_eq':
        group, val = args
        mid = '、'.join(group)
        return f'{mid} 的位置编号之和等于 {val}' if not verbose else f'{mid} 的位置编号总和为 {val}'

    return '未知线索'


def _constraints_text_list(constraints: List[Dict[str, Any]], style: str) -> List[str]:
    return [_render_constraint_text(c, style) for c in constraints]


def _format_answer(solution: Dict[str, int]) -> str:
    """按姓名字母顺序输出 A-1,B-2,..."""
    items = sorted(solution.items(), key=lambda kv: kv[0])
    return ','.join([f'{k}-{v}' for k, v in items])


# ----------------------------
# 约束生成与抽样器（扩展）
# ----------------------------
def sample_types(pool: List[str], min_k: int, max_k: int) -> List[str]:
    """
    从约束类型池中抽样，确保包含：
      - 关系类（rel）
      - 位置类（pos）
      - 算术结构类（arith）
    """
    rel = set(REL_TYPES)
    pos = set(POS_TYPES)
    arith = set(ARITH_TYPES)
    k = random.randint(min_k, max_k)
    k = max(3, min(k, len(pool)))
    cand = random.sample(pool, k)
    # 确保类别覆盖
    if not any(t in rel for t in cand):
        cand.append(random.choice([t for t in pool if t in rel]))
    if not any(t in pos for t in cand):
        cand.append(random.choice([t for t in pool if t in pos]))
    if not any(t in arith for t in cand):
        cand.append(random.choice([t for t in pool if t in arith]))
    # 去重并截断
    cand = list(dict.fromkeys(cand))
    if len(cand) > max_k:
        cand = random.sample(cand, max_k)
    return cand


def choose_style() -> str:
    """随机选择文案风格。"""
    return random.choice(['concise', 'verbose'])


def _random_constraint(names: List[str], n: int, allowed_types: List[str]) -> Dict[str, Any]:
    """基于允许类型集合生成一个候选约束。"""
    t = random.choice(allowed_types)
    if t in ('left_of', 'right_of', 'adjacent', 'not_adjacent', 'immediate_right', 'immediate_left'):
        x, y = random.sample(names, 2)
        return {'type': t, 'args': (x, y)}
    if t in ('end', 'not_end'):
        x = random.choice(names)
        return {'type': t, 'args': (x,)}
    if t == 'not_at_pos':
        x = random.choice(names)
        p = random.randint(1, n)
        return {'type': t, 'args': (x, p)}
    if t == 'distance':
        x, y = random.sample(names, 2)
        d = random.randint(1, n - 1)
        return {'type': t, 'args': (x, y, d)}
    if t == 'between':
        x, y, z = random.sample(names, 3)
        return {'type': t, 'args': (x, y, z)}
    if t == 'between_count':
        x, y = random.sample(names, 2)
        d = random.randint(0, n - 2)
        return {'type': t, 'args': (x, y, d)}
    if t == 'relative_offset_right':
        x, y = random.sample(names, 2)
        k = random.randint(1, max(1, n - 1))
        return {'type': t, 'args': (x, y, k)}
    if t == 'chain':
        m = random.randint(3, min(5, len(names)))
        seq = random.sample(names, m)
        return {'type': 'chain', 'args': tuple(seq)}
    if t == 'half':
        x = random.choice(names)
        side = random.choice(['left', 'right'])
        return {'type': 'half', 'args': (x, side)}
    if t == 'parity':
        x = random.choice(names)
        kind = random.choice(['even', 'odd'])
        return {'type': 'parity', 'args': (x, kind)}
    if t == 'symmetric':
        x, y = random.sample(names, 2)
        return {'type': 'symmetric', 'args': (x, y)}
    if t == 'sum_eq':
        m = random.randint(2, min(4, len(names)))
        group = random.sample(names, m)
        val = random.randint(m, m * n)
        return {'type': 'sum_eq', 'args': (group, val)}
    x, y = random.sample(names, 2)
    return {'type': 'left_of', 'args': (x, y)}


def _random_true_constraint(ref: Dict[str, int], names: List[str], n: int, allowed_types: List[str]) -> Dict[str, Any]:
    """基于参考解构造一个为真的约束。"""
    options: List[Dict[str, Any]] = []

    # 二元关系
    x, y = random.sample(names, 2)
    dx = abs(ref[x] - ref[y])
    if 'adjacent' in allowed_types and dx == 1:
        options.append({'type': 'adjacent', 'args': (x, y)})
    if 'not_adjacent' in allowed_types and dx != 1:
        options.append({'type': 'not_adjacent', 'args': (x, y)})
    if 'distance' in allowed_types:
        options.append({'type': 'distance', 'args': (x, y, dx)})
    if 'between_count' in allowed_types:
        options.append({'type': 'between_count', 'args': (x, y, max(0, dx - 1))})
    if 'left_of' in allowed_types and ref[x] < ref[y]:
        options.append({'type': 'left_of', 'args': (x, y)})
    if 'right_of' in allowed_types and ref[x] > ref[y]:
        options.append({'type': 'right_of', 'args': (x, y)})

    # 紧挨位移
    if 'relative_offset_right' in allowed_types:
        k = ref[y] - ref[x]
        if k > 0:
            options.append({'type': 'relative_offset_right', 'args': (x, y, k)})
    if 'immediate_right' in allowed_types and ref[x] == ref[y] + 1:
        options.append({'type': 'immediate_right', 'args': (x, y)})
    if 'immediate_left' in allowed_types and ref[x] + 1 == ref[y]:
        options.append({'type': 'immediate_left', 'args': (x, y)})

    # 单点性质
    z = random.choice(names)
    if 'end' in allowed_types and ref[z] in (1, n):
        options.append({'type': 'end', 'args': (z,)})
    if 'not_end' in allowed_types and ref[z] not in (1, n):
        options.append({'type': 'not_end', 'args': (z,)})
    if 'not_at_pos' in allowed_types:
        p_choices = [p for p in range(1, n + 1) if p != ref[z]]
        if p_choices:
            p = random.choice(p_choices)
            options.append({'type': 'not_at_pos', 'args': (z, p)})
    if 'half' in allowed_types:
        mid = (n + 1) / 2.0
        side = 'left' if ref[z] < mid else 'right'
        options.append({'type': 'half', 'args': (z, side)})
    if 'parity' in allowed_types:
        kind = 'even' if ref[z] % 2 == 0 else 'odd'
        options.append({'type': 'parity', 'args': (z, kind)})

    # 对称与链
    a, b = random.sample(names, 2)
    if 'symmetric' in allowed_types and ref[a] + ref[b] == (n + 1):
        options.append({'type': 'symmetric', 'args': (a, b)})

    if 'chain' in allowed_types:
        sorted_by_pos = sorted(names, key=lambda nm: ref[nm])
        m = random.randint(3, min(5, len(names)))
        start = random.randint(0, len(names) - m)
        seq = tuple(sorted_by_pos[start:start + m])
        if len(seq) >= 3:
            options.append({'type': 'chain', 'args': seq})

    if 'sum_eq' in allowed_types:
        m = random.randint(2, min(4, len(names)))
        group = random.sample(names, m)
        val = sum(ref[g] for g in group)
        options.append({'type': 'sum_eq', 'args': (group, val)})

    if not options:
        return _random_constraint(names, n, allowed_types)
    return random.choice(options)


def _random_true_constraint_for_types(ref: Dict[str, int], names: List[str], n: int, types: List[str]) -> Dict[str, Any]:
    """基于参考解并限定类型集合生成一个为真的约束，保证落在给定类型集合中。"""
    options: List[Dict[str, Any]] = []

    x, y = random.sample(names, 2)
    dx = abs(ref[x] - ref[y])

    # 关系类限定
    if 'adjacent' in types and dx == 1:
        options.append({'type': 'adjacent', 'args': (x, y)})
    if 'not_adjacent' in types and dx != 1:
        options.append({'type': 'not_adjacent', 'args': (x, y)})
    if 'distance' in types:
        options.append({'type': 'distance', 'args': (x, y, dx)})
    if 'between_count' in types:
        options.append({'type': 'between_count', 'args': (x, y, max(0, dx - 1))})
    if 'left_of' in types and ref[x] < ref[y]:
        options.append({'type': 'left_of', 'args': (x, y)})
    if 'right_of' in types and ref[x] > ref[y]:
        options.append({'type': 'right_of', 'args': (x, y)})
    if 'relative_offset_right' in types:
        k = ref[y] - ref[x]
        if k > 0:
            options.append({'type': 'relative_offset_right', 'args': (x, y, k)})
    if 'immediate_right' in types and ref[x] == ref[y] + 1:
        options.append({'type': 'immediate_right', 'args': (x, y)})
    if 'immediate_left' in types and ref[x] + 1 == ref[y]:
        options.append({'type': 'immediate_left', 'args': (x, y)})

    # 位置类限定
    z = random.choice(names)
    if 'end' in types and ref[z] in (1, n):
        options.append({'type': 'end', 'args': (z,)})
    if 'not_end' in types and ref[z] not in (1, n):
        options.append({'type': 'not_end', 'args': (z,)})
    if 'not_at_pos' in types:
        p_choices = [p for p in range(1, n + 1) if p != ref[z]]
        if p_choices:
            p = random.choice(p_choices)
            options.append({'type': 'not_at_pos', 'args': (z, p)})
    if 'half' in types:
        mid = (n + 1) / 2.0
        side = 'left' if ref[z] < mid else 'right'
        options.append({'type': 'half', 'args': (z, side)})
    if 'parity' in types:
        kind = 'even' if ref[z] % 2 == 0 else 'odd'
        options.append({'type': 'parity', 'args': (z, kind)})

    # 算术结构类限定
    a, b = random.sample(names, 2)
    if 'symmetric' in types and ref[a] + ref[b] == (n + 1):
        options.append({'type': 'symmetric', 'args': (a, b)})
    if 'sum_eq' in types:
        m = random.randint(2, min(4, len(names)))
        group = random.sample(names, m)
        val = sum(ref[g] for g in group)
        options.append({'type': 'sum_eq', 'args': (group, val)})

    # 链式顺序（关系类的一种，单独补充）
    if 'chain' in types:
        sorted_by_pos = sorted(names, key=lambda nm: ref[nm])
        m = random.randint(3, min(5, len(names)))
        start = random.randint(0, len(names) - m)
        seq = tuple(sorted_by_pos[start:start + m])
        if len(seq) >= 3:
            options.append({'type': 'chain', 'args': seq})

    if not options:
        # 若严格类型集合无法构造真约束，则退化为在集合中随机挑一个基础约束再微调
        t = random.choice(types)
        return _random_constraint(names, n, [t])
    return random.choice(options)


# ----------------------------
# 必要性检验与线索精简
# ----------------------------
def _is_unique(n: int, names: List[str], constraints: List[Dict[str, Any]], time_limit_sec: float = 10.0) -> bool:
    sols = _perm_solutions(names, n, constraints, max_solutions=2, time_limit_sec=time_limit_sec)
    return len(sols) == 1


def _drop_unique_check(n: int, names: List[str], constraints: List[Dict[str, Any]], time_limit_sec: float = 10.0) -> List[bool]:
    """返回每个约束被移除后是否仍唯一的布尔列表。"""
    res = []
    for i in range(len(constraints)):
        sub = constraints[:i] + constraints[i+1:]
        res.append(_is_unique(n, names, sub, time_limit_sec=time_limit_sec))
    return res


def _minimal_unique_subset(n: int, names: List[str], constraints: List[Dict[str, Any]], time_limit_sec: float = 20.0) -> List[Dict[str, Any]]:
    """
    贪心移除冗余约束，得到仍保持唯一解的最小集合。
    对每个约束，如果移除后仍唯一，则移除该约束。
    """
    cur = list(constraints)
    changed = True
    guard_start = time.time()
    while changed:
        changed = False
        if (time.time() - guard_start) > time_limit_sec:
            break
        for i in range(len(cur)):
            sub = cur[:i] + cur[i+1:]
            if _is_unique(n, names, sub, time_limit_sec=5.0):
                cur = sub
                changed = True
                break
    return cur


def _constraint_categories_present(constraints: List[Dict[str, Any]]) -> Dict[str, bool]:
    """统计当前线索集中三类是否出现。"""
    present = {'rel': False, 'pos': False, 'arith': False}
    for c in constraints:
        t = c.get('type')
        if t in REL_TYPES:
            present['rel'] = True
        if t in POS_TYPES:
            present['pos'] = True
        if t in ARITH_TYPES:
            present['arith'] = True
    return present


def _ensure_category_coverage(
    n: int,
    names: List[str],
    constraints: List[Dict[str, Any]],
    allowed_types: List[str],
    solution: Dict[str, int],
    style: str,
    max_clues: int
) -> List[Dict[str, Any]]:
    """
    保证线索集中至少包含关系类、位置类、算术结构类各一条。
    每次补充后校验唯一性，不破坏唯一性的前提下追加。
    """
    present = _constraint_categories_present(constraints)
    missing = []
    if not present['rel']:
        missing.append('rel')
    if not present['pos']:
        missing.append('pos')
    if not present['arith']:
        missing.append('arith')

    # 允许类型按类别过滤
    cat_map = {
        'rel': [t for t in allowed_types if t in REL_TYPES],
        'pos': [t for t in allowed_types if t in POS_TYPES],
        'arith': [t for t in allowed_types if t in ARITH_TYPES]
    }

    for cat in missing:
        if len(constraints) >= max_clues:
            break
        types = cat_map.get(cat, [])
        if not types:
            continue
        tries = 0
        existing_texts = {_render_constraint_text(c, style) for c in constraints}
        while tries < 20 and len(constraints) < max_clues:
            tries += 1
            cand = _random_true_constraint_for_types(solution, names, n, types)
            text_cand = _render_constraint_text(cand, style)
            if text_cand in existing_texts:
                continue
            new_constraints = constraints + [cand]
            if _is_unique(n, names, new_constraints, time_limit_sec=10.0):
                constraints = new_constraints
                existing_texts.add(text_cand)
                break
    return constraints


# ----------------------------
# 实例生成主流程（带性能守卫与多类约束）
# ----------------------------
def generate_seating_instance(
    n_min: int,
    n_max: int,
    allowed_types: List[str] = None,
    min_clues: int = None,
    max_clues: int = None,
    style: str = 'concise',
    ensure_multi_step: bool = True
) -> Dict[str, Any]:
    """
    生成线性座位推理实例，返回字典包含：
      n, names, constraints, clues_text, clues_lines, solution, answer_str, meta
    """
    global_guard_start = time.time()
    global_time_limit = 170.0

    if n_min < 3:
        n_min = 3
    if n_max < n_min:
        n_max = n_min
    n = random.randint(n_min, n_max)

    pool = list('ABCDEFGHIJKLMNOPQRSTUVWXYZ')
    names = random.sample(pool, n)

    full_types = [
        'left_of', 'right_of', 'adjacent', 'not_adjacent', 'immediate_right',
        'immediate_left', 'end', 'not_end', 'not_at_pos', 'distance', 'between',
        'between_count', 'relative_offset_right', 'chain', 'half', 'parity', 'symmetric', 'sum_eq'
    ]
    if allowed_types is None or len(allowed_types) == 0:
        allowed_types = full_types[:]

    if min_clues is None:
        min_clues = 5
    if max_clues is None:
        max_clues = max(min_clues + 1, min_clues + 3)
    if max_clues < min_clues:
        max_clues = min_clues

    constraints: List[Dict[str, Any]] = []
    # 初始线索种子：兼顾位置类与关系类，降低显见线索比例
    init_candidates = []
    if 'not_at_pos' in allowed_types:
        init_candidates.append({'type': 'not_at_pos', 'args': (random.choice(names), random.randint(1, n))})
    if 'not_end' in allowed_types:
        init_candidates.append({'type': 'not_end', 'args': (random.choice(names),)})
    if 'parity' in allowed_types:
        init_candidates.append({'type': 'parity', 'args': (random.choice(names), random.choice(['even', 'odd']))})
    if 'left_of' in allowed_types:
        x, y = random.sample(names, 2)
        init_candidates.append({'type': 'left_of', 'args': (x, y)})
    if 'adjacent' in allowed_types:
        x, y = random.sample(names, 2)
        init_candidates.append({'type': 'adjacent', 'args': (x, y)})
    if init_candidates:
        constraints.append(random.choice(init_candidates))
    else:
        constraints.append(_random_constraint(names, n, allowed_types))

    tries = 0
    max_tries = 4000
    sols = _perm_solutions(names, n, constraints, max_solutions=50, time_limit_sec=10.0)
    target_clues = random.randint(min_clues, max_clues)

    while tries < max_tries:
        tries += 1
        if (time.time() - global_guard_start) > global_time_limit:
            break
        if len(sols) == 1 and len(constraints) >= target_clues:
            break
        cand = _random_constraint(names, n, allowed_types)
        text_cand = _render_constraint_text(cand, style)
        if text_cand in [_render_constraint_text(c, style) for c in constraints]:
            continue
        new_constraints = constraints + [cand]
        new_sols = _perm_solutions(names, n, new_constraints, max_solutions=50, time_limit_sec=10.0)
        if len(new_sols) == 0:
            continue
        if len(new_sols) <= len(sols) or len(constraints) < min_clues:
            constraints = new_constraints
            sols = new_sols

    # 若仍有多解，利用为真线索收紧
    if len(sols) > 1 and (time.time() - global_guard_start) <= global_time_limit:
        ref = sols[0]
        extra_tries = 0
        while len(sols) > 1 and extra_tries < 600:
            extra_tries += 1
            if (time.time() - global_guard_start) > global_time_limit:
                break
            cand = _random_true_constraint(ref, names, n, allowed_types)
            text_cand = _render_constraint_text(cand, style)
            if text_cand in [_render_constraint_text(cc, style) for cc in constraints]:
                continue
            new_constraints = constraints + [cand]
            new_sols = _perm_solutions(names, n, new_constraints, max_solutions=50, time_limit_sec=10.0)
            if len(new_sols) > 0:
                constraints = new_constraints
                sols = new_sols

    # 回退稳态样例，确保唯一解
    if len(sols) != 1:
        n = 4
        names = ['A', 'B', 'C', 'D']
        constraints = [
            {'type': 'left_of', 'args': ('A', 'B')},
            {'type': 'adjacent', 'args': ('B', 'C')},
            {'type': 'not_end', 'args': ('C',)},
            {'type': 'immediate_right', 'args': ('D', 'A')},
            {'type': 'parity', 'args': ('B', 'odd')},
            {'type': 'symmetric', 'args': ('A', 'D')},
        ]
        sols = _perm_solutions(names, n, constraints, max_solutions=5, time_limit_sec=5.0)
        if len(sols) != 1:
            raise RuntimeError('Failed to generate a unique seating instance')

    solution = sols[0]

    # 多步推理与最小唯一子集保障
    if ensure_multi_step and (time.time() - global_guard_start) <= global_time_limit:
        minimal_set = _minimal_unique_subset(n, names, constraints, time_limit_sec=25.0)
        retry_limit = 6
        while len(minimal_set) < 2 and retry_limit > 0:
            retry_limit -= 1
            if (time.time() - global_guard_start) > global_time_limit:
                break
            n = random.randint(n_min, n_max)
            names = random.sample(list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'), n)
            constraints = []
            init_candidates = []
            if 'not_at_pos' in allowed_types:
                init_candidates.append({'type': 'not_at_pos', 'args': (random.choice(names), random.randint(1, n))})
            if 'not_end' in allowed_types:
                init_candidates.append({'type': 'not_end', 'args': (random.choice(names),)})
            if 'parity' in allowed_types:
                init_candidates.append({'type': 'parity', 'args': (random.choice(names), random.choice(['even', 'odd']))})
            if 'left_of' in allowed_types:
                x, y = random.sample(names, 2)
                init_candidates.append({'type': 'left_of', 'args': (x, y)})
            if init_candidates:
                constraints.append(random.choice(init_candidates))
            else:
                constraints.append(_random_constraint(names, n, allowed_types))
            sols = _perm_solutions(names, n, constraints, max_solutions=50, time_limit_sec=10.0)
            tries = 0
            while tries < max_tries:
                tries += 1
                if (time.time() - global_guard_start) > global_time_limit:
                    break
                if len(sols) == 1 and len(constraints) >= min_clues:
                    break
                cand = _random_constraint(names, n, allowed_types)
                text_cand = _render_constraint_text(cand, style)
                if text_cand in [_render_constraint_text(c, style) for c in constraints]:
                    continue
                new_constraints = constraints + [cand]
                new_sols = _perm_solutions(names, n, new_constraints, max_solutions=50, time_limit_sec=10.0)
                if len(new_sols) == 0:
                    continue
                if len(new_sols) <= len(sols) or len(constraints) < min_clues:
                    constraints = new_constraints
                    sols = new_sols
            if len(sols) != 1:
                continue
            solution = sols[0]
            minimal_set = _minimal_unique_subset(n, names, constraints, time_limit_sec=25.0)

        # 补充至最少线索
        while len(constraints) < min_clues and (time.time() - global_guard_start) <= global_time_limit:
            cand = _random_true_constraint(solution, names, n, allowed_types)
            text_cand = _render_constraint_text(cand, style)
            if text_cand in [_render_constraint_text(cc, style) for cc in constraints]:
                continue
            new_constraints = constraints + [cand]
            new_sols = _perm_solutions(names, n, new_constraints, max_solutions=2, time_limit_sec=10.0)
            if len(new_sols) == 1:
                constraints = new_constraints

    # 类别覆盖保障：关系类、位置类、算术结构类
    constraints = _ensure_category_coverage(n, names, constraints, allowed_types, solution, style, max_clues)

    clues_text = _constraints_text_list(constraints, style)
    clues_lines = [f'{i+1}）{txt}' for i, txt in enumerate(clues_text)]
    return {
        'n': n,
        'names': names,
        'constraints': constraints,
        'clues_text': clues_text,
        'clues_lines': clues_lines,
        'solution': solution,
        'answer_str': _format_answer(solution),
        'meta': {
            'allowed_types': allowed_types,
            'min_clues': min_clues,
            'max_clues': max_clues,
            'style': style,
            'ensure_multi_step': ensure_multi_step
        }
    }


# ----------------------------
# 校验与答案接口（放宽必要性为“最小唯一子集不少于2”）
# ----------------------------
def validate_seating_instance(instance: Dict[str, Any]) -> bool:
    """
    校验实例：
      - 唯一解
      - 存储解一致
      - 多步推理：若 meta.ensure_multi_step 为真，要求最小唯一线索子集大小 >= 2
      - 总验证时长不超过约 3 分钟
    """
    try:
        start = time.time()
        time_limit = 170.0
        n = int(instance['n'])
        names = list(instance['names'])
        constraints = list(instance['constraints'])
        sols = _perm_solutions(names, n, constraints, max_solutions=2, time_limit_sec=60.0)
        if len(sols) != 1:
            return False
        sol = sols[0]
        stored = instance.get('solution', {})
        for k in names:
            if stored.get(k) != sol.get(k):
                return False
        meta = instance.get('meta', {})
        ensure_multi_step = bool(meta.get('ensure_multi_step', False))
        if ensure_multi_step:
            minimal_set = _minimal_unique_subset(n, names, constraints, time_limit_sec=25.0)
            if len(minimal_set) < 2:
                return False
        return (time.time() - start) < time_limit
    except Exception:
        return False


def get_answer_str(instance: Dict[str, Any]) -> str:
    """返回标准答案字符串 A-1,B-2,..."""
    ans = instance.get('answer_str')
    if ans:
        return ans
    sol = instance.get('solution', {})
    if not sol:
        return ''
    return _format_answer(sol)


def get_bracketed_answer_str(instance: Dict[str, Any]) -> str:
    """
    返回带双中括号的答案字符串 [[A-1,B-2,...]]
    """
    inner = get_answer_str(instance)
    return f'[[{inner}]]'