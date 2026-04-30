# logic_4_5.py

import random
import time
from typing import List, Tuple, Dict, Optional, Set, Any

Literal = Tuple[str, bool]   # (variable, True for positive, False for negation)
Clause = List[Literal]

# -------------------------
# 基础规范化与格式化函数
# -------------------------

def _normalize_clause(clause: List[List[Any]]) -> Clause:
    """
    规范化子句 [[var, sign], ...] -> [(var, bool), ...]，去重（保留首次出现顺序）。
    """
    out: Clause = []
    seen = set()
    for item in clause:
        if not isinstance(item, (list, tuple)) or len(item) != 2:
            raise ValueError('Each literal must be [var, bool]')
        var = str(item[0])
        sign = bool(item[1])
        key = (var, sign)
        if key not in seen:
            seen.add(key)
            out.append(key)
    return out

def _is_tautology(clause: Clause) -> bool:
    """
    子句包含某变量的两种极性时为永真式。
    """
    pol_map: Dict[str, Set[bool]] = {}
    for v, s in clause:
        pol_map.setdefault(v, set()).add(s)
    for pols in pol_map.values():
        if True in pols and False in pols:
            return True
    return False

def _literal_to_str(lit: Literal) -> str:
    return lit[0] if lit[1] else f'¬{lit[0]}'

def format_clause(clause: List[List[Any]]) -> str:
    """
    将子句 [[v, sign], ...] 或规范化形式格式化为可读字符串，如 'p ∨ ¬q ∨ r'。
    空子句显示为 '[]'。
    """
    literals = _normalize_clause(clause)
    parts = [_literal_to_str(l) for l in literals]
    return ' ∨ '.join(parts) if parts else '[]'

def format_clause_set(clauses: List[List[List[Any]]]) -> List[str]:
    """
    对子句集合进行格式化，返回每个子句的字符串列表。
    """
    return [format_clause(c) for c in clauses]

def format_set_summary(C1: List[List[Any]], C2: List[List[Any]], extras: List[List[List[Any]]]) -> str:
    """
    子句集合摘要字符串：'C1 为 ..., C2 为 ..., 其余子句为 ...'。
    若无其余子句则显示 '无'。
    """
    c1 = format_clause(C1)
    c2 = format_clause(C2)
    if extras:
        rest = '; '.join(format_clause(e) for e in extras)
    else:
        rest = '无'
    return f'C1 为 {c1}，C2 为 {c2}，其余子句为 {rest}'

def format_clause_list(clauses: List[List[List[Any]]]) -> str:
    """
    将完整子句列表按编号格式化为 'C1 为 ...；C2 为 ...；C3 为 ...'。
    """
    parts: List[str] = []
    for i, c in enumerate(clauses):
        parts.append(f'C{i+1} 为 {format_clause(c)}')
    return '；'.join(parts)

# 新规则：问2输出的归结子句去重并按子句字符串字典序排序
def format_resolvents(resolvents: List[List[Any]]) -> str:
    """
    归结子句集合格式：外层 [[...]]，每个子句用 [] 包裹，子句之间用分号分隔。
    - 永真或空子句显示为 []
    - 对等价子句去重（按文字集合去重）
    - 多个子句按其字符串表示的字典序排序
    - 若不存在任何归结子句则输出 [[[]]]
    子句内部文字顺序保持为：左父子句除主元后的出现顺序在前，右父子句除主元后的出现顺序在后，遇重复保留首见。
    """
    norm_res: List[Clause] = [_normalize_clause(clause) for clause in resolvents]

    # 去重：按文字集合去重（与内部顺序无关），保留首个遇到的展示顺序
    unique_map: Dict[Tuple[Tuple[str, bool], ...], Clause] = {}
    has_empty_or_tauto = False
    for clause in norm_res:
        if _is_tautology(clause) or len(clause) == 0:
            has_empty_or_tauto = True
            continue
        # 用规范化键（按变量名和符号排序后）去重
        key = tuple(sorted(clause, key=lambda x: (x[0], x[1])))
        if key not in unique_map:
            unique_map[key] = clause  # 记录首见顺序以保留展示中的内部顺序

    # 生成展示字符串
    parts: List[str] = []
    if has_empty_or_tauto:
        parts.append('[]')
    for clause in unique_map.values():
        # 子句内部文字以首见顺序展示
        clause_str = ', '.join(_literal_to_str(l) for l in clause)
        parts.append(f'[{clause_str}]')

    # 按字典序排序，保证文本答案唯一
    parts.sort()

    if not parts:
        # 无任何归结（既无空/永真也无非空归结）
        return '[[[]]]'
    inner = ';'.join(parts)
    return f'[[{inner}]]'

def format_yes_no(flag: bool) -> str:
    """
    映射布尔结果到 '[[A]]' 或 '[[B]]'。
    True -> '[[A]]'，False -> '[[B]]'。
    """
    return '[[A]]' if flag else '[[B]]'

def format_names(names: List[str]) -> str:
    """
    将名称列表格式化为中文顿号分隔的串，如 'p、q、r'。
    """
    return '、'.join(str(x) for x in names)

def pick_one(options: List[Any]) -> Any:
    """
    从列表中随机选一个元素。
    """
    if not options:
        return None
    return random.choice(options)

# -------------------------
# 原子与子句生成函数
# -------------------------

def gen_atoms(n: int) -> List[str]:
    """
    生成原子命名列表，形如 ['p','q','r','s','t','u','v','w','x','y'][:n]
    """
    pool = ['p','q','r','s','t','u','v','w','x','y']
    k = max(1, min(int(n), len(pool)))
    return pool[:k]

def gen_clause(atoms: List[str], size: int) -> List[List[Any]]:
    """
    随机生成析取子句：
    - 从 atoms 中选取 size 个不同原子（若 size 超界则截断）
    - 对每个原子随机赋予正/负极性
    返回 [[var, bool], ...]
    """
    if not atoms:
        raise ValueError('atoms must be a non-empty list of variable names')
    k = min(max(1, int(size)), len(atoms))
    chosen = random.sample(atoms, k)
    clause: List[List[Any]] = []
    for v in chosen:
        sign = random.choice([True, False])
        clause.append([v, sign])
    return clause

# -------------------------
# 二子句归结与所有主元归结
# -------------------------

def resolvable(c1: List[List[Any]], c2: List[List[Any]]) -> bool:
    """
    判断 c1 与 c2 是否存在互补文字。
    """
    l1 = _normalize_clause(c1)
    l2 = _normalize_clause(c2)
    m1: Dict[str, Set[bool]] = {}
    m2: Dict[str, Set[bool]] = {}
    for v, s in l1:
        m1.setdefault(v, set()).add(s)
    for v, s in l2:
        m2.setdefault(v, set()).add(s)
    for v in set(m1.keys()).intersection(m2.keys()):
        if True in m1[v] and False in m2[v]:
            return True
        if False in m1[v] and True in m2[v]:
            return True
    return False

def compute_resolvents(c1: List[List[Any]], c2: List[List[Any]]) -> List[List[Literal]]:
    """
    计算 c1 与 c2 在所有可选主元上的归结子句列表。
    返回每个归结子句的规范化形式（[(var,bool), ...]）。
    子句内部文字顺序构造为：先从 c1 去除主元后的文字（按出现顺序），再从 c2 去除主元后的文字（按出现顺序），遇重复保留首见。
    """
    l1 = _normalize_clause(c1)
    l2 = _normalize_clause(c2)
    m1: Dict[str, Set[bool]] = {}
    m2: Dict[str, Set[bool]] = {}
    for v, s in l1:
        m1.setdefault(v, set()).add(s)
    for v, s in l2:
        m2.setdefault(v, set()).add(s)
    pivots: List[Tuple[str, bool]] = []
    for v in sorted(set(m1.keys()).intersection(m2.keys())):
        if True in m1[v] and False in m2[v]:
            pivots.append((v, True))
        if False in m1[v] and True in m2[v]:
            pivots.append((v, False))
    resolvents: List[List[Literal]] = []
    for v, _ in pivots:
        rest: List[Literal] = []
        seen = set()
        for lit in l1:
            if lit[0] != v:
                if lit not in seen:
                    seen.add(lit)
                    rest.append(lit)
        for lit in l2:
            if lit[0] != v:
                if lit not in seen:
                    seen.add(lit)
                    rest.append(lit)
        # 不在此处剔除永真与空，交由格式化统一表示；但计算阶段需保留以便下游统计
        resolvents.append(rest)
    return resolvents

# -------------------------
# 闭包搜索与最短归结序列（严格分层 + 完整依赖链）
# -------------------------

def _clause_key(clause: Clause) -> Tuple[Tuple[str, bool], ...]:
    """
    子句规范化键：按 (var, sign) 字典序排序后的不可变元组，便于去重。
    """
    return tuple(sorted(clause, key=lambda x: (x[0], x[1])))

def _pair_resolvents(a: Clause, b: Clause) -> List[Clause]:
    """
    生成两个规范化子句的所有归结子句（规范化形式），忽略永真子句。
    子句内部文字顺序：先 a 去主元后的出现顺序，再 b 去主元后的出现顺序，遇重复保留首见。
    """
    m1: Dict[str, Set[bool]] = {}
    m2: Dict[str, Set[bool]] = {}
    for v, s in a:
        m1.setdefault(v, set()).add(s)
    for v, s in b:
        m2.setdefault(v, set()).add(s)
    pivots: List[str] = []
    for v in sorted(set(m1.keys()).intersection(m2.keys())):
        if True in m1[v] and False in m2[v]:
            pivots.append(v)
        if False in m1[v] and True in m2[v]:
            pivots.append(v)
    res_list: List[Clause] = []
    for v in pivots:
        seen = set()
        rest: List[Literal] = []
        for lit in a:
            if lit[0] != v:
                if lit not in seen:
                    seen.add(lit)
                    rest.append(lit)
        for lit in b:
            if lit[0] != v:
                if lit not in seen:
                    seen.add(lit)
                    rest.append(lit)
        if not _is_tautology(rest):
            res_list.append(rest)
    return res_list

def can_refute_within(clauses: List[List[List[Any]]], max_steps: int) -> bool:
    """
    在至多 max_steps 步闭包归结中是否能导出空子句。
    使用 BFS 层次扩展，每层为一次归结引入的新子句。
    """
    base: List[Clause] = [_normalize_clause(c) for c in clauses]
    known_keys: Set[Tuple[Tuple[str, bool], ...]] = set(_clause_key(c) for c in base)
    if () in known_keys:
        return True
    current_pool: List[Clause] = list(base)
    for _ in range(1, int(max_steps) + 1):
        new_items: List[Clause] = []
        start_len = len(current_pool)
        for i in range(start_len):
            for j in range(i + 1, start_len):
                a = current_pool[i]
                b = current_pool[j]
                for r in _pair_resolvents(a, b):
                    key = _clause_key(r)
                    if key not in known_keys:
                        if len(r) == 0:
                            return True
                        known_keys.add(key)
                        new_items.append(r)
        if not new_items:
            return False
        current_pool.extend(new_items)
    return False

def derive_canonical(clauses: List[List[List[Any]]], max_steps: int) -> Optional[List[Dict[str, Any]]]:
    """
    返回一条按字典序选择父对与主元的最短归结序列（步列表），每步包含：
    {'left': 'C#', 'right': 'C#', 'res': Clause}
    规则：
    - 严格分层 BFS：每层仅使用上一层及更早的子句生成新子句
    - 父子句对按当前集合中子句编号升序（先选编号较小的父对）
    - 主元变量按变量名字母序选择
    - 每步必须新增此前未出现的新子句
    - 输出完整依赖链：每一步父子句要么是初始子句，要么已在此前步骤中出现
    若在 max_steps 内无法导出空子句，返回 None。若初始集合已含空子句，返回 []。
    """
    base: List[Clause] = [_normalize_clause(c) for c in clauses]
    names: List[str] = [f'C{i+1}' for i in range(len(base))]
    key_to_idx: Dict[Tuple[Tuple[str, bool], ...], int] = {_clause_key(base[i]): i for i in range(len(base))}
    parents: Dict[int, Tuple[int, int]] = {}  # 子句索引 -> (父i, 父j)
    pool: List[Clause] = list(base)

    if () in key_to_idx:
        return []

    # 分层BFS，记录父指针
    for _ in range(1, int(max_steps) + 1):
        start_len = len(pool)
        new_items: List[Tuple[Clause, int, int]] = []  # (新子句, 父i, 父j)
        # 父对按编号升序
        for i in range(start_len):
            for j in range(i + 1, start_len):
                a = pool[i]
                b = pool[j]
                # 主元变量按字母序选择
                m1: Dict[str, Set[bool]] = {}
                m2: Dict[str, Set[bool]] = {}
                for v, s in a:
                    m1.setdefault(v, set()).add(s)
                for v, s in b:
                    m2.setdefault(v, set()).add(s)
                pivots: List[str] = []
                for v in sorted(set(m1.keys()).intersection(m2.keys())):
                    if True in m1[v] and False in m2[v]:
                        pivots.append(v)
                    if False in m1[v] and True in m2[v]:
                        pivots.append(v)
                for v in pivots:
                    seen = set()
                    rest: List[Literal] = []
                    for lit in a:
                        if lit[0] != v:
                            if lit not in seen:
                                seen.add(lit)
                                rest.append(lit)
                    for lit in b:
                        if lit[0] != v:
                            if lit not in seen:
                                seen.add(lit)
                                rest.append(lit)
                    if _is_tautology(rest):
                        continue
                    key = _clause_key(rest)
                    if key not in key_to_idx:
                        new_items.append((rest, i, j))
        if not new_items:
            return None
        # 将新子句加入池，并建立父映射
        for rest, i, j in new_items:
            key = _clause_key(rest)
            if key in key_to_idx:
                continue
            idx = len(pool)
            key_to_idx[key] = idx
            pool.append(rest)
            names.append(f'C{idx+1}')
            parents[idx] = (i, j)
            if len(rest) == 0:
                # 构造完整依赖链（拓扑顺序）
                seq: List[Dict[str, Any]] = []
                emitted: Set[int] = set()
                def emit(k: int):
                    if k not in parents:
                        return
                    pi, pj = parents[k]
                    if pi in parents and pi not in emitted:
                        emit(pi)
                    if pj in parents and pj not in emitted:
                        emit(pj)
                    # 现在父已就绪，输出当前步
                    seq.append({'left': names[pi], 'right': names[pj], 'res': pool[k]})
                    emitted.add(k)
                emit(idx)
                return seq
    return None

def format_derivation(steps: Optional[List[Dict[str, Any]]]) -> str:
    """
    将归结序列格式化为 '[[C1+C2=>[...];C3+C6=>[]]]'。
    若 steps 为 None 或空，返回 '[[None]]'。
    """
    if not steps:
        return '[[None]]'
    parts: List[str] = []
    for st in steps:
        left = st.get('left')
        right = st.get('right')
        res: Clause = st.get('res', [])
        if len(res) == 0:
            res_str = '[]'
        else:
            res_str = '[' + ', '.join(_literal_to_str(l) for l in res) + ']'
        parts.append(f'{left}+{right}=>{res_str}')
    return f'[[{";".join(parts)}]]'

# -------------------------
# 唯一性验证：最短序列枚举（受限DFS）
# -------------------------

def _bfs_min_steps_to_empty(base: List[Clause], max_steps: int) -> Optional[int]:
    """
    BFS 查找导出空子句的最小步数（每步必须新增新子句）。
    若无法在 max_steps 步内导出，返回 None。
    若初始集合已有空子句，返回 0。
    """
    known: Set[Tuple[Tuple[str, bool], ...]] = set(_clause_key(c) for c in base)
    if () in known:
        return 0
    pool: List[Clause] = list(base)
    for step in range(1, int(max_steps) + 1):
        new_items: List[Clause] = []
        start_len = len(pool)
        for i in range(start_len):
            for j in range(i + 1, start_len):
                for r in _pair_resolvents(pool[i], pool[j]):
                    key = _clause_key(r)
                    if key not in known:
                        if len(r) == 0:
                            return step
                        known.add(key)
                        new_items.append(r)
        if not new_items:
            return None
        pool.extend(new_items)
    return None

def _dfs_enum_shortest_sequences(base: List[Clause],
                                 target_len: int,
                                 time_limit_sec: int,
                                 max_paths_cap: int = 2000) -> List[List[Dict[str, Any]]]:
    """
    受限 DFS：枚举所有长度恰为 target_len 的归结序列（每步新增新子句），直到时间或数量上限。
    返回步列表序列，每步结构为 {'left','right','res'}。
    """
    start = time.time()
    results: List[List[Dict[str, Any]]] = []

    pool: List[Clause] = list(base)
    names: List[str] = [f'C{i+1}' for i in range(len(pool))]
    known: Set[Tuple[Tuple[str, bool], ...]] = set(_clause_key(c) for c in pool)

    def backtrack(seq: List[Dict[str, Any]], local_pool: List[Clause], local_names: List[str], local_known: Set[Tuple[Tuple[str, bool], ...]]):
        nonlocal results, start
        if time.time() - start > time_limit_sec:
            return
        if len(results) >= max_paths_cap:
            return
        if len(seq) == target_len:
            if len(seq) > 0 and len(seq[-1]['res']) == 0:
                results.append(seq.copy())
            return
        for i in range(len(local_pool)):
            for j in range(i + 1, len(local_pool)):
                a = local_pool[i]
                b = local_pool[j]
                for r in _pair_resolvents(a, b):
                    key = _clause_key(r)
                    if key in local_known:
                        continue
                    new_idx = len(local_pool)
                    new_name = f'C{new_idx+1}'
                    step = {'left': local_names[i], 'right': local_names[j], 'res': r}
                    seq.append(step)
                    local_pool.append(r)
                    local_names.append(new_name)
                    local_known.add(key)
                    backtrack(seq, local_pool, local_names, local_known)
                    seq.pop()
                    local_pool.pop()
                    local_names.pop()
                    local_known.remove(key)
                    if len(results) >= max_paths_cap or time.time() - start > time_limit_sec:
                        return

    backtrack([], pool, names, known)
    return results

def is_unique_shortest_derivation(clauses: List[List[List[Any]]],
                                  max_steps: int,
                                  time_limit_sec: int) -> Tuple[bool, Optional[int], int]:
    """
    判断最短归结序列是否唯一。
    返回 (唯一标志, 最短步数, 枚举到的最短序列条数)。
    若无法在 max_steps 内导出空子句，返回 (False, None, 0)。
    若初始集合含空子句，视作最短步数 0 且唯一。
    """
    base: List[Clause] = [_normalize_clause(c) for c in clauses]
    min_len = _bfs_min_steps_to_empty(base, max_steps)
    if min_len is None:
        return (False, None, 0)
    if min_len == 0:
        return (True, 0, 1)
    seqs = _dfs_enum_shortest_sequences(base, min_len, time_limit_sec, max_paths_cap=2000)
    cnt = len(seqs)
    return (cnt == 1, min_len, cnt)

# -------------------------
# 场景生成器（正向生成，强化版）
# -------------------------

def _rand_clause_non_tauto(atoms: List[str], smin: int, smax: int, max_tries: int = 50) -> List[List[Any]]:
    """
    随机生成非永真子句，重试上限 max_tries。
    """
    c = None
    for _ in range(max_tries):
        c = gen_clause(atoms, random.randint(smin, smax))
        if not _is_tautology(_normalize_clause(c)):
            return c
    return c

def generate_instance(atoms: List[str],
                      clause_num: int,
                      size_min: int,
                      size_max: int,
                      max_steps: int,
                      force_unique_derivation: bool,
                      target_unsat: bool,
                      search_time_limit: int) -> Dict[str, Any]:
    """
    随机生成实例：
    - 随机 C1、C2 与若干附加子句（子句大小范围 [size_min, size_max] 截断合法）
    - 避免永真 C1/C2；extras 去重且尽量非永真
    - 若 target_unsat 为 True，偏向生成可在 <= max_steps 步导出空子句的实例
      若为 False，偏向生成在 <= max_steps 步内不可导出的实例
    - 当 force_unique_derivation 且 target_unsat 时：必须满足最短归结序列唯一（在 search_time_limit 秒内验证）
    - 返回字典：{'atoms','C1','C2','extras'}
    """
    k = max(3, int(clause_num))
    smin = int(size_min)
    smax = max(smin, int(size_max))
    tries = 300
    deadline = time.time() + int(search_time_limit)

    for _ in range(tries):
        if time.time() > deadline:
            break

        c1 = _rand_clause_non_tauto(atoms, smin, smax)
        for __ in range(50):
            c2 = _rand_clause_non_tauto(atoms, smin, smax)
            if _clause_key(_normalize_clause(c2)) != _clause_key(_normalize_clause(c1)):
                break
        extras: List[List[List[Any]]] = []
        seen_keys: Set[Tuple[Tuple[str, bool], ...]] = {
            _clause_key(_normalize_clause(c1)),
            _clause_key(_normalize_clause(c2))
        }
        while len(extras) < k - 2:
            cand = _rand_clause_non_tauto(atoms, smin, smax)
            key = _clause_key(_normalize_clause(cand))
            if key not in seen_keys:
                seen_keys.add(key)
                extras.append(cand)

        S = [c1, c2] + extras
        refutable = can_refute_within(S, max_steps)

        if target_unsat:
            if not refutable:
                continue
            if force_unique_derivation:
                unique, min_len, cnt = is_unique_shortest_derivation(S, max_steps, max(10, int(search_time_limit) - 10))
                if not unique:
                    continue
            return {'atoms': atoms, 'C1': c1, 'C2': c2, 'extras': extras}
        else:
            if refutable:
                continue
            return {'atoms': atoms, 'C1': c1, 'C2': c2, 'extras': extras}

    # 兜底：无法满足偏好时也返回一个合法集合（可能不满足 target 偏好）
    c1 = _rand_clause_non_tauto(atoms, smin, smax)
    c2 = _rand_clause_non_tauto(atoms, smin, smax)
    extras = []
    while len(extras) < k - 2:
        extras.append(_rand_clause_non_tauto(atoms, smin, smax))
    return {'atoms': atoms, 'C1': c1, 'C2': c2, 'extras': extras}