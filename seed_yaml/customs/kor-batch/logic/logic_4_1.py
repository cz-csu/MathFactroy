# logic_4_19.py
import random
from typing import List, Set, Tuple, Dict

# -------------------------
# Core literal helpers
# -------------------------
def _split_literal(lit: str) -> Tuple[str, bool]:
    """
    Split a literal into (variable, is_neg).
    Example: '¬x' -> ('x', True), 'x' -> ('x', False)
    """
    if lit.startswith('¬'):
        return lit[1:], True
    return lit, False

def _collect_polarities(cnf: List[List[str]]) -> Tuple[Set[str], Set[str], Set[str]]:
    """
    Collect positive variables, negative variables (as variable names), and all variables.
    """
    pos_vars: Set[str] = set()
    neg_vars: Set[str] = set()
    all_vars: Set[str] = set()
    for clause in cnf:
        for lit in clause:
            v, is_neg = _split_literal(lit)
            all_vars.add(v)
            if is_neg:
                neg_vars.add(v)
            else:
                pos_vars.add(v)
    return pos_vars, neg_vars, all_vars

def _format_set_str(items: List[str]) -> str:
    """
    Format a set for output. Empty -> '∅', else '{a,b,c}' without spaces.
    """
    if len(items) == 0:
        return '∅'
    return '{' + ','.join(items) + '}'

def _struct_len(cnf: List[List[str]]) -> int:
    """
    Structural length = sum of clause sizes + clause count (captures both number of clauses and literal counts).
    """
    return sum(len(cl) for cl in cnf) + len(cnf)

# -------------------------
# Pretty printer
# -------------------------
def pretty_cnf(cnf: List[List[str]]) -> str:
    """
    将CNF格式化为 (L1 ∨ L2) ∧ (..) ∧ ...
    """
    def clause_to_str(cl: List[str]) -> str:
        return '(' + ' ∨ '.join(cl) + ')'
    return ' ∧ '.join([clause_to_str(cl) for cl in cnf])

# -------------------------
# Step application primitives
# -------------------------
def _apply_pure_literal_elimination_once(cnf: List[List[str]]) -> Tuple[List[List[str]], List[str]]:
    """
    Apply pure literal elimination once:
    - Find pure literals
    - Remove all clauses containing any pure literal
    Return: (new_cnf, pure_literals_formatted_as_str_list)
    """
    pos_vars, neg_vars, all_vars = _collect_polarities(cnf)
    pure_strs: List[str] = []
    for v in all_vars:
        if v in pos_vars and v not in neg_vars:
            pure_strs.append(v)
        elif v not in pos_vars and v in neg_vars:
            pure_strs.append(f'¬{v}')
    # Remove clauses that contain any pure literal
    new_cnf: List[List[str]] = []
    pure_literals = set(pure_strs)
    for clause in cnf:
        if any(lit in pure_literals for lit in clause):
            # satisfied clause removed
            continue
        new_cnf.append(clause)
    return new_cnf, sorted(pure_strs)

def _unit_propagate_once(cnf: List[List[str]]) -> Tuple[List[List[str]], List[str]]:
    """
    Apply unit propagation once if any unit clause exists:
    - If a unit clause [L] exists, set L = True:
      * Remove clauses containing L
      * Remove ¬L from other clauses
    Return: (new_cnf, applied_units_str_list)
    """
    unit_literals: List[str] = []
    for clause in cnf:
        if len(clause) == 1:
            unit_literals.append(clause[0])
    if not unit_literals:
        return cnf, []

    # Apply first unit literal (single-step)
    L = unit_literals[0]
    v, is_neg = _split_literal(L)
    opposite = f'¬{v}' if not is_neg else v

    new_cnf: List[List[str]] = []
    for clause in cnf:
        # remove satisfied clauses
        if L in clause:
            continue
        # remove opposite literal
        new_clause = [lit for lit in clause if lit != opposite]
        new_cnf.append(new_clause)
    return new_cnf, [L]

def _apply_pure(cnf: List[List[str]], pure_mode: str) -> Tuple[List[List[str]], List[str], bool]:
    """
    Apply pure literal elimination per configured mode.
    Returns (new_cnf, used_pure_literals, changed_flag).
    """
    used: List[str] = []
    changed_any = False
    current = [list(cl) for cl in cnf]
    if pure_mode == 'single':
        new_cnf, pure_used = _apply_pure_literal_elimination_once(current)
        used.extend(pure_used)
        changed_any = (_struct_len(new_cnf) != _struct_len(current))
        return new_cnf, sorted(list(set(used))), changed_any
    elif pure_mode == 'exhaust':
        while True:
            before = _struct_len(current)
            current, pure_used = _apply_pure_literal_elimination_once(current)
            if pure_used:
                used.extend(pure_used)
            after = _struct_len(current)
            if after == before:
                break
        changed_any = (_struct_len(cnf) != _struct_len(current))
        return current, sorted(list(set(used))), changed_any
    else:
        # Fallback: treat as 'single'
        new_cnf, pure_used = _apply_pure_literal_elimination_once(current)
        used.extend(pure_used)
        changed_any = (_struct_len(new_cnf) != _struct_len(current))
        return new_cnf, sorted(list(set(used))), changed_any

def _apply_unit(cnf: List[List[str]], unit_mode: str) -> Tuple[List[List[str]], List[str], bool]:
    """
    Apply unit propagation per configured mode.
    Returns (new_cnf, used_unit_literals, changed_flag).
    """
    used: List[str] = []
    changed_any = False
    current = [list(cl) for cl in cnf]
    if unit_mode == 'single':
        new_cnf, units_used = _unit_propagate_once(current)
        used.extend(units_used)
        changed_any = (_struct_len(new_cnf) != _struct_len(current))
        return new_cnf, sorted(list(set(used))), changed_any
    elif unit_mode == 'exhaust':
        while True:
            before = _struct_len(current)
            current, units_used = _unit_propagate_once(current)
            if units_used:
                used.extend(units_used)
            after = _struct_len(current)
            if after == before:
                break
        changed_any = (_struct_len(cnf) != _struct_len(current))
        return current, sorted(list(set(used))), changed_any
    else:
        # Fallback: treat as 'single'
        new_cnf, units_used = _unit_propagate_once(current)
        used.extend(units_used)
        changed_any = (_struct_len(new_cnf) != _struct_len(current))
        return new_cnf, sorted(list(set(used))), changed_any

def _one_loop(cnf: List[List[str]], step_order: str, pure_mode: str, unit_mode: str) -> Tuple[List[List[str]], List[str], List[str], bool]:
    """
    Execute one full loop according to step_order and modes.
    Returns (new_cnf, pure_used, unit_used, changed_flag_across_full_loop).
    """
    before_len = _struct_len(cnf)
    pure_used: List[str] = []
    unit_used: List[str] = []
    current = [list(cl) for cl in cnf]

    if step_order == 'PU':
        current, p_used, _ = _apply_pure(current, pure_mode)
        pure_used.extend(p_used)
        current, u_used, _ = _apply_unit(current, unit_mode)
        unit_used.extend(u_used)
    else:  # 'UP'
        current, u_used, _ = _apply_unit(current, unit_mode)
        unit_used.extend(u_used)
        current, p_used, _ = _apply_pure(current, pure_mode)
        pure_used.extend(p_used)

    after_len = _struct_len(current)
    changed = (after_len != before_len)
    return current, sorted(list(set(pure_used))), sorted(list(set(unit_used))), changed

# -------------------------
# Public Q1/Q2/Q3/Q4/Q5 helpers
# -------------------------
def init_sets(cnf: List[List[str]]) -> str:
    """
    问1：算法开始前，计算 S0、S1、S2 并按要求格式输出：
    输出格式：[[{S0}];[{S1}];[{S2}]]
    - S0：出现为正的变量集合（变量名）
    - S1：出现为负的变量集合（负文字形式，如 ¬x）
    - S2：纯文字集合（若仅正出现输出变量名，若仅负出现输出负文字）
    """
    pos_vars, neg_vars, all_vars = _collect_polarities(cnf)

    # S0
    s0_list = sorted(list(pos_vars))
    s0_str = _format_set_str(s0_list)

    # S1 (negative literals formatted with '¬')
    s1_list = sorted([f'¬{v}' for v in neg_vars])
    s1_str = _format_set_str(s1_list)

    # S2 (pure literals)
    pure_literals: List[str] = []
    for v in sorted(all_vars):
        if v in pos_vars and v not in neg_vars:
            pure_literals.append(v)
        elif v not in pos_vars and v in neg_vars:
            pure_literals.append(f'¬{v}')
    s2_str = _format_set_str(pure_literals)

    return f'[[{s0_str}];[{s1_str}];[{s2_str}]]'

def loop_update_S2(cnf: List[List[str]], step_order: str, pure_mode: str, unit_mode: str) -> str:
    """
    问2：第一次循环按设定的步骤顺序与模式执行后得到的 S2，格式：[[]]
    """
    current, _, _, _ = _one_loop(cnf, step_order, pure_mode, unit_mode)
    pos_vars, neg_vars, all_vars = _collect_polarities(current)
    pure_literals: List[str] = []
    for v in sorted(all_vars):
        if v in pos_vars and v not in neg_vars:
            pure_literals.append(v)
        elif v not in pos_vars and v in neg_vars:
            pure_literals.append(f'¬{v}')
    s2_str = _format_set_str(pure_literals)
    return f'[[{s2_str}]]'

def _is_cnf_satisfiable(cnf: List[List[str]]) -> bool:
    """
    Brute-force satisfiability check for small CNF.
    Variables inferred from cnf.
    """
    _, _, all_vars = _collect_polarities(cnf)
    vars_list = sorted(list(all_vars))
    n = len(vars_list)
    # Try all assignments
    for mask in range(1 << n):
        assign: Dict[str, bool] = {}
        for i, v in enumerate(vars_list):
            assign[v] = bool((mask >> i) & 1)
        ok = True
        for clause in cnf:
            sat = False
            for lit in clause:
                v, is_neg = _split_literal(lit)
                val = (not assign[v]) if is_neg else assign[v]
                if val:
                    sat = True
                    break
            if not sat:
                ok = False
                break
        if ok:
            return True
    return False

def final_output_iterations(cnf: List[List[str]], step_order: str, pure_mode: str, unit_mode: str) -> str:
    """
    问3：输出最终判断与迭代轮数，格式：[[output];[number]]
    迭代轮数：重复执行配置的循环直到无变化为止的循环次数
    output：Plausible（可满足）或 Implausible（不可满足）
    """
    current = [list(cl) for cl in cnf]
    iterations = 0
    while True:
        current, _, _, changed = _one_loop(current, step_order, pure_mode, unit_mode)
        if not changed:
            # no structural change -> stop
            break
        iterations += 1
        # Early conflict: empty clause exists -> UNSAT
        if any(len(cl) == 0 for cl in current):
            return f'[[Implausible];[{iterations}]]'

    # Decide satisfiability by brute force on remaining CNF
    sat = _is_cnf_satisfiable(current)
    output = 'Plausible' if sat else 'Implausible'
    return f'[[{output}];[{iterations}]]'

def first_loop_details(cnf: List[List[str]], step_order: str, pure_mode: str, unit_mode: str) -> str:
    """
    问4：第一次循环中消除的纯文字与应用的单位子句，格式：[[{pure_literals}];[{units_used}]]
    若某类为空集输出∅。
    """
    # Execute one loop and also collect details consistently
    pure_used: List[str] = []
    unit_used: List[str] = []

    current = [list(cl) for cl in cnf]
    if step_order == 'PU':
        current, p_used, _ = _apply_pure(current, pure_mode)
        pure_used.extend(p_used)
        current, u_used, _ = _apply_unit(current, unit_mode)
        unit_used.extend(u_used)
    else:
        current, u_used, _ = _apply_unit(current, unit_mode)
        unit_used.extend(u_used)
        current, p_used, _ = _apply_pure(current, pure_mode)
        pure_used.extend(p_used)

    pure_str = _format_set_str(sorted(list(set(pure_used))))
    units_str = _format_set_str(sorted(list(set(unit_used))))
    return f'[[{pure_str}];[{units_str}]]'

def final_cnf_stats(cnf: List[List[str]], step_order: str, pure_mode: str, unit_mode: str) -> str:
    """
    问5：算法终止后剩余子句数与总文字数，格式：[[clauses];[literals]]
    """
    current = [list(cl) for cl in cnf]
    iterations = 0
    while True:
        current, _, _, changed = _one_loop(current, step_order, pure_mode, unit_mode)
        if not changed:
            break
        iterations += 1
        if iterations > 200:
            break
    clauses = len(current)
    literals = sum(len(cl) for cl in current)
    return f'[[{clauses}];[{literals}]]'

# -------------------------
# Theme and algorithm description
# -------------------------
def pick_theme() -> str:
    """
    题面主题多样化
    """
    themes = ['电商补货决策', '制造业排产规则', '网络安全访问控制', '物流路径选择', '项目任务依赖']
    return random.choice(themes)

def pick_step_order() -> str:
    """
    随机选择每轮步骤顺序：'PU' 表示纯后单位，'UP' 表示单位后纯
    """
    return random.choice(['PU', 'UP'])

def pick_mode(kind: str) -> str:
    """
    随机选择步骤模式：'single' 或 'exhaust'
    kind ∈ {'pure', 'unit'}，目前同分布
    """
    return random.choice(['single', 'exhaust'])

def format_algorithm_desc(step_order: str, pure_mode: str, unit_mode: str) -> str:
    """
    生成算法自然语言描述，包含术语定义、配置说明与结果判定语义。
    术语约定：
    - S0：在当前CNF中以正文字出现的变量集合（元素以变量名表示）。
    - S1：在当前CNF中以负文字出现的变量集合（元素以负文字形式表示，如 ¬x）。
    - S2：纯文字集合；若某变量仅以正文字出现则记为其变量名，若仅以负文字出现则记为该变量的负文字。
    步骤定义：
    - 纯文字消除：删除所有包含纯文字的子句（视为满足）。
    - 单位子句传播：若存在单位子句[L]，删除所有包含L的子句，并在其余子句中删除与L相反的文字（即 ¬L）。
    执行与判定：
    - 每轮按顺序执行并采用对应模式，重复整轮直到结构不再变化为止。
    - 终止判断：若剩余CNF存在可满足赋值则记为Plausible，否则记为Implausible。
    """
    order_text = 'PU表示先纯后单位，UP表示先单位后纯'
    pure_text = f'纯文字消除模式={pure_mode}'
    unit_text = f'单位子句传播模式={unit_mode}'
    seq_text = '当前顺序=PU' if step_order == 'PU' else '当前顺序=UP'
    return (
        '术语约定：S0为当前CNF中以正文字出现的变量集合，S1为以负文字出现的变量集合，S2为纯文字集合；'
        '纯文字消除表示删除所有包含纯文字的子句；单位子句传播表示当存在单位子句时，删除包含该文字的子句并在其余子句中删除其相反文字。'
        f'{order_text}；{seq_text}；{pure_text}；{unit_text}；重复整轮直到结构不再变化为止；'
        '终止判断规则：若剩余CNF可满足则输出Plausible，否则输出Implausible'
    )

# -------------------------
# Property profiling and checks
# -------------------------
def _iteration_profile(cnf: List[List[str]], step_order: str, pure_mode: str, unit_mode: str) -> Dict[str, int]:
    """
    执行迭代直到不再变化，统计纯文字消除和单位传播在各轮是否产生结构性变化的次数与总迭代轮数。
    返回：{'pure_steps': k1, 'unit_steps': k2, 'iterations': iters}
    """
    current = [list(cl) for cl in cnf]
    pure_steps = 0
    unit_steps = 0
    iterations = 0
    guard = 0
    while True:
        before_len = _struct_len(current)
        # Apply configured order and modes; detect whether each step caused change
        if step_order == 'PU':
            after_pure, _, pure_changed = _apply_pure(current, pure_mode)
            if pure_changed:
                pure_steps += 1
            after_unit, _, unit_changed = _apply_unit(after_pure, unit_mode)
            if unit_changed:
                unit_steps += 1
            changed = (_struct_len(after_unit) != before_len)
            current = after_unit
        else:
            after_unit, _, unit_changed = _apply_unit(current, unit_mode)
            if unit_changed:
                unit_steps += 1
            after_pure, _, pure_changed = _apply_pure(after_unit, pure_mode)
            if pure_changed:
                pure_steps += 1
            changed = (_struct_len(after_pure) != before_len)
            current = after_pure

        if not changed:
            break
        iterations += 1
        guard += 1
        if guard > 200:
            break

    return {'pure_steps': pure_steps, 'unit_steps': unit_steps, 'iterations': iterations}

def check_properties(cnf: List[List[str]], min_iterations: int, step_order: str, pure_mode: str, unit_mode: str) -> bool:
    """
    断言生成的CNF与算法配置满足：
    - 純文字消除在至少一轮中产生结构变化
    - 单位子句传播在至少一轮中产生结构变化
    - 总迭代轮数 >= min_iterations
    """
    prof = _iteration_profile(cnf, step_order, pure_mode, unit_mode)
    try:
        miter = int(min_iterations)
    except Exception:
        miter = 1
    return (prof['pure_steps'] >= 1 and prof['unit_steps'] >= 1 and prof['iterations'] >= miter)

# -------------------------
# CNF generator with property checks
# -------------------------
def _name_pool(n: int) -> List[str]:
    """
    生成变量名池：从字母序列中取前n个不同标识符
    """
    base = list('abcdefghijklmnopqrstuvwxyz')
    ext = list('pqrsuvwxyz') + list('abcdefghi')
    pool = base + ext
    uniq = []
    for c in pool:
        if c not in uniq:
            uniq.append(c)
    if n > len(uniq):
        # fall back to x1,x2,...
        return [f'x{i+1}' for i in range(n)]
    return uniq[:n]

def _rand_literal(var: str) -> str:
    return var if random.random() < 0.5 else f'¬{var}'

def _shuffle_cnf(cnf: List[List[str]]) -> None:
    for cl in cnf:
        random.shuffle(cl)
    random.shuffle(cnf)

def gen_cnf_general(var_num: int,
                    clause_num: int,
                    require_pure: bool,
                    require_unit: bool,
                    min_iterations: int,
                    step_order: str = 'PU',
                    pure_mode: str = 'single',
                    unit_mode: str = 'single') -> List[List[str]]:
    """
    通用CNF生成（带性质校验）：
    - 变量池：根据var_num生成
    - 核心三元结构：保证非显见且需推演
      [A ∨ B], [¬B ∨ C], [¬A ∨ ¬C]
    - 纯文字子块：如 [P ∨ Q] 且 P,Q仅正出现（require_pure=True时强制加入）
    - 单位子句与传播：加入单位子句U及包含其对立项的复合子句（require_unit=True时强制加入）
    - 填充子句：随机2/3元子句若干，避免引入额外单位子句与破坏P,Q纯性
    - 校验：确保在给定 step_order、pure_mode、unit_mode 下，纯与单位步骤均至少一次产生结构变化，且迭代轮数≥min_iterations；失败则重试。
    """
    var_num = max(5, int(var_num))
    clause_num = max(4, int(clause_num))
    min_iterations = max(1, int(min_iterations))

    max_tries = 400
    tries = 0
    while tries < max_tries:
        tries += 1
        names = _name_pool(var_num)
        chosen = random.sample(names, 3)
        A, B, C = chosen[0], chosen[1], chosen[2]
        remaining = [t for t in names if t not in {A, B, C}]

        cnf: List[List[str]] = []
        # core triple structure
        cnf.append([A, B])
        cnf.append([f'¬{B}', C])
        cnf.append([f'¬{A}', f'¬{C}'])

        # pure block
        pure_reserved = set()
        if require_pure and len(remaining) >= 2:
            P, Q = random.sample(remaining, 2)
            cnf.append([P, Q])  # P,Q appear only positively
            pure_reserved = {P, Q}

        # unit clause + propagation scaffolding
        if require_unit and len(remaining) >= 1:
            # pick U not in pure_reserved if possible
            cand = [x for x in remaining if x not in pure_reserved] or remaining
            U = random.choice(cand)
            unit_lit = U if random.random() < 0.5 else f'¬{U}'
            cnf.append([unit_lit])
            v, is_neg = _split_literal(unit_lit)
            opp = f'¬{v}' if not is_neg else v
            pool_T = [x for x in remaining if x != v and x not in pure_reserved]
            T = random.choice(pool_T) if pool_T else v
            another = _rand_literal(T)
            # If fallback made T==v, avoid making clause [opp, opp]
            if T == v and another == opp:
                another = v if is_neg else f'¬{v}'
            # Avoid tautology on the same variable if accidentally constructed
            if _split_literal(opp)[0] == _split_literal(another)[0] and _split_literal(opp)[1] != _split_literal(another)[1]:
                # pick a different literal on another variable if possible
                alt_pool = [x for x in names if x not in {v} and x not in pure_reserved]
                if alt_pool:
                    alt_var = random.choice(alt_pool)
                    another = _rand_literal(alt_var)
            cnf.append([opp, another])

        # fill random clauses
        target = clause_num
        guard_fill = 0
        while len(cnf) < target and guard_fill < 100:
            guard_fill += 1
            size = 2 if random.random() < 0.6 else 3
            vars_pool = [x for x in names if x not in pure_reserved]
            if len(vars_pool) < size:
                break
            if size == 2:
                a1, a2 = random.sample(vars_pool, 2)
                lit1 = _rand_literal(a1)
                lit2 = _rand_literal(a2)
                # avoid tautology A ∨ ¬A
                if _split_literal(lit1)[0] == _split_literal(lit2)[0] and _split_literal(lit1)[1] != _split_literal(lit2)[1]:
                    continue
                cnf.append([lit1, lit2])
            else:
                a1, a2, a3 = random.sample(vars_pool, 3)
                lit1 = _rand_literal(a1)
                lit2 = _rand_literal(a2)
                lit3 = _rand_literal(a3)
                vars_set = {_split_literal(lit1)[0], _split_literal(lit2)[0], _split_literal(lit3)[0]}
                if len(vars_set) < 3:
                    continue
                # avoid embedding obvious tautologies within the triple
                if (_split_literal(lit1)[0] == _split_literal(lit2)[0] and _split_literal(lit1)[1] != _split_literal(lit2)[1]) \
                   or (_split_literal(lit1)[0] == _split_literal(lit3)[0] and _split_literal(lit1)[1] != _split_literal(lit3)[1]) \
                   or (_split_literal(lit2)[0] == _split_literal(lit3)[0] and _split_literal(lit2)[1] != _split_literal(lit3)[1]):
                    continue
                cnf.append([lit1, lit2, lit3])

        _shuffle_cnf(cnf)

        # 校验与当前算法配置的一致性与可推演性
        if check_properties(cnf, min_iterations, step_order, pure_mode, unit_mode):
            return cnf

    # Fallback：如果极端情况下未通过（几乎不会发生），保证返回一个可用CNF（放宽迭代要求为1并强制存在纯与单位变化）
    names = _name_pool(max(5, int(var_num)))
    A, B, C = names[0], names[1], names[2]
    cnf_fb: List[List[str]] = [[A, B], [f'¬{B}', C], [f'¬{A}', f'¬{C}']]
    if len(names) >= 5:
        cnf_fb.append([names[3], names[4]])
    cnf_fb.append([names[1]])
    cnf_fb.append([f'¬{names[1]}', names[0]])
    _shuffle_cnf(cnf_fb)
    return cnf_fb