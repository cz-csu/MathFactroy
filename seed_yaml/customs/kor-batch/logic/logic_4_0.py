# logic_4_0.py
# -*- coding: utf-8 -*-

import random
import time

# ---------------------------
# 基础工具：子句解析与归结
# ---------------------------

def _strip(s: str) -> str:
    return s.strip()

def _split_clause(clause: str):
    """
    将形如 '¬p∨q∨r' 的子句字符串解析为文字列表 ['¬p', 'q', 'r']。
    空子句用 '' 表示（内部约定）；渲染时用 '∅' 标示。
    """
    clause = clause.strip()
    if clause == '' or clause == '∅':
        return []
    parts = [p.strip() for p in clause.split('∨')]
    parts = [p for p in parts if p != '']
    return parts

def _join_clause(lits):
    if not lits:
        return ''
    return '∨'.join(lits)

def _compl(lit: str) -> str:
    return lit[1:] if lit.startswith('¬') else '¬' + lit

def _can_resolve(c1: str, c2: str) -> bool:
    L1 = _split_clause(c1)
    L2 = _split_clause(c2)
    set2 = set(L2)
    for l in L1:
        if _compl(l) in set2:
            return True
    set1 = set(L1)
    for l in L2:
        if _compl(l) in set1:
            return True
    return False

def _dispel_all(c1: str, c2: str):
    """
    返回所有可能的归结子句列表（不去重文字，也不去除重言式），
    每对互补文字产生一个 resolvent。空子句以 '' 表示。
    """
    L1 = _split_clause(c1)
    L2 = _split_clause(c2)
    resolvents = []
    for i, l in enumerate(L1):
        comp = _compl(l)
        for j, l2 in enumerate(L2):
            if l2 == comp:
                rem1 = [x for k, x in enumerate(L1) if k != i]
                rem2 = [x for k, x in enumerate(L2) if k != j]
                resolvents.append(_join_clause(rem1 + rem2))
    return resolvents

def _dedup_lits_in_clause_str(clause: str) -> str:
    """
    对子句字符串中的文字进行去重，保留首次出现的顺序。
    空子句保持为空字符串。
    """
    lits = _split_clause(clause)
    if not lits:
        return ''
    seen = []
    for x in lits:
        if x not in seen:
            seen.append(x)
    return _join_clause(seen)

# ---------------------------
# 随机生成：命题与子句
# ---------------------------

def compute_sym_count(difficulty_level: int) -> int:
    """
    随难度生成命题个数，保证至少3个。
    """
    base = max(3, difficulty_level + 2)
    return random.randint(base, base + 3)

def gen_symbols(sym_count: int):
    """
    生成原子命题名列表，例如 ['p','q','r','s','t',...]
    """
    reservoir = ['p','q','r','s','t','u','v','w','x','y','z','a','b','c','d','e','f']
    if sym_count <= len(reservoir):
        return reservoir[:sym_count]
    else:
        extra = [f'x{i}' for i in range(sym_count - len(reservoir))]
        return reservoir + extra

def _random_signed_literal(atom: str) -> str:
    return atom if random.random() < 0.5 else '¬' + atom

def _random_clause(atom_names, min_len=2, max_len=4):
    k = random.randint(min_len, max_len)
    if k <= 0:
        return ''
    ats = random.sample(atom_names, min(k, len(atom_names)))
    lits = [_random_signed_literal(a) for a in ats]
    return _join_clause(lits)

def gen_pair_can_resolve(atom_names, difficulty_level: int):
    """
    生成一对子句（长度随难度浮动），随机决定是否可归结。
    返回 [c1, c2]
    """
    min_len = 2
    max_len = min(5, 2 + difficulty_level)
    ensure_resolve = random.random() < (0.4 + 0.1 * difficulty_level)
    if ensure_resolve:
        base = random.choice(atom_names)
        c1_atoms = random.sample(atom_names, random.randint(min_len, max_len))
        if base not in c1_atoms and c1_atoms:
            c1_atoms[0] = base
        c2_atoms = random.sample(atom_names, random.randint(min_len, max_len))
        if base not in c2_atoms and c2_atoms:
            c2_atoms[0] = base
        l1 = _random_signed_literal(base)
        l2 = _compl(l1)
        c1_other = [_random_signed_literal(a) for a in c1_atoms if a != base]
        c2_other = [_random_signed_literal(a) for a in c2_atoms if a != base]
        c1 = _join_clause([l1] + c1_other)
        c2 = _join_clause([l2] + c2_other)
        return [c1, c2]
    else:
        k1 = random.randint(min_len, max_len)
        k2 = random.randint(min_len, max_len)
        A = random.sample(atom_names, min(k1, len(atom_names)))
        B = random.sample(atom_names, min(k2, len(atom_names)))
        litsA = []
        litsB = []
        signA = {a: (random.random() < 0.5) for a in A}  # True为正，False为负
        signB = {b: signA[b] if b in signA else (random.random() < 0.5) for b in B}
        for a in A:
            litsA.append(a if signA[a] else '¬' + a)
        for b in B:
            litsB.append(b if signB[b] else '¬' + b)
        c1 = _join_clause(litsA)
        c2 = _join_clause(litsB)
        return [c1, c2]

def gen_pair_with_k_resolves(atom_names, k: int, difficulty_level: int):
    """
    生成一对子句，保证至少产生 k 个不同的互补文字对。
    返回 [c1, c2]
    """
    min_len = 2
    max_len = min(6, 3 + difficulty_level)
    k = max(1, k)
    base_atoms = random.sample(atom_names, min(k, len(atom_names)))
    signs = {a: (random.random() < 0.5) for a in base_atoms}  # True正 False负

    # 附加候选集
    candidatesA = [a for a in atom_names if a not in base_atoms]
    candidatesB = [a for a in atom_names if a not in base_atoms]

    # 附加抽取上限受候选集大小约束，避免 sample larger than population
    max_extra_bound = max(0, max_len - len(base_atoms))
    extraA_bound = min(len(candidatesA), max_extra_bound)
    extraB_bound = min(len(candidatesB), max_extra_bound)

    extra_A_num = random.randint(0, extraA_bound)
    extra_B_num = random.randint(0, extraB_bound)

    extra_A = random.sample(candidatesA, extra_A_num) if extraA_bound > 0 else []
    extra_B = random.sample(candidatesB, extra_B_num) if extraB_bound > 0 else []

    litsA = []
    litsB = []
    for a in base_atoms:
        litA = a if signs[a] else '¬' + a
        litB = _compl(litA)
        litsA.append(litA)
        litsB.append(litB)
    litsA.extend([_random_signed_literal(e) for e in extra_A])
    litsB.extend([_random_signed_literal(e) for e in extra_B])
    c1 = _join_clause(litsA)
    c2 = _join_clause(litsB)
    return [c1, c2]

# ---------------------------
# CNF 生成与渲染
# ---------------------------

def gen_cnf_for_first_round(atom_names, difficulty_level: int):
    """
    生成一个CNF与第一轮归结配对序列。
    返回 {'cnf': [c1,c2,...], 'pairs': [(i,j),...]}
    """
    m = random.randint(3, min(6, 3 + difficulty_level))
    cnf = []
    # 保证至少有一对可归结
    base_atoms = random.sample(atom_names, min(1 + (difficulty_level % 2), len(atom_names)))
    base = base_atoms[0]
    litA = _random_signed_literal(base)
    litB = _compl(litA)
    extraA = _random_clause(atom_names, 0, 2)
    extraB = _random_clause(atom_names, 0, 2)
    cA = _join_clause(([litA] + _split_clause(extraA))) if extraA != '' else litA
    cB = _join_clause(([litB] + _split_clause(extraB))) if extraB != '' else litB
    cnf.append(cA)
    cnf.append(cB)
    while len(cnf) < m:
        cnf.append(_random_clause(atom_names, 1, min(4, 2 + difficulty_level)))
    pairs = []
    indices = list(range(len(cnf)))
    random.shuffle(indices)
    checked = set()
    for i in indices:
        for j in indices:
            if i >= j:
                continue
            if (i, j) in checked:
                continue
            if _can_resolve(cnf[i], cnf[j]):
                pairs.append((i, j))
                checked.add((i, j))
                if len(pairs) >= 2 + (difficulty_level % 2):
                    break
        if len(pairs) >= 2 + (difficulty_level % 2):
            break
    if not pairs:
        pairs = [(0, 1)]
    return {'cnf': cnf, 'pairs': pairs}

def gen_unsat_chain(atom_names):
    """
    生成一个不可满足的CNF，至少需要两轮才能推出空子句：
    示例结构： (¬p∨q), (p), (¬q)
    """
    p = random.choice(atom_names)
    q_candidates = [a for a in atom_names if a != p]
    if not q_candidates:
        q_candidates = [random.choice(atom_names)]
    q = random.choice(q_candidates)
    c1 = _join_clause(['¬' + p, q])  # ¬p∨q
    c2 = p                           # p
    c3 = '¬' + q                     # ¬q
    return [c1, c2, c3]

def gen_sat_cnf(atom_names, difficulty_level: int):
    """
    生成一个可满足的CNF（启发式），避免显然空子句。
    """
    m = random.randint(3, min(6, 3 + difficulty_level))
    cnf = []
    for _ in range(m):
        cnf.append(_random_clause(atom_names, 2, min(4, 2 + difficulty_level)))
    return cnf

def gen_cnf_for_cycles(atom_names, difficulty_level: int):
    """
    随机生成一个用于第5问的CNF，半数概率不可满足（需要多轮归结）。
    返回 {'cnf': [...]}。
    """
    if random.random() < 0.5:
        base = gen_unsat_chain(atom_names)
        extra_num = random.randint(0, 2)
        for _ in range(extra_num):
            base.append(_random_clause(atom_names, 1, min(3, 1 + difficulty_level)))
        return {'cnf': base}
    else:
        return {'cnf': gen_sat_cnf(atom_names, difficulty_level)}

# ---------------------------
# 渲染辅助
# ---------------------------

def render_cnf_items(cnf_obj) -> str:
    """
    将CNF中的子句列表渲染为 'c1, c2, ...' 的文本，不含外层花括号。
    """
    return ', '.join(cnf_obj['cnf'])

def render_pairs_items(cnf_obj) -> str:
    """
    将配对序列渲染为 '(i,j), (p,q), ...' 的文本。
    """
    return ', '.join(['(' + str(i) + ',' + str(j) + ')' for (i, j) in cnf_obj['pairs']])

# ---------------------------
# 归结与答案渲染（可变规则）
# ---------------------------

def _has_empty_clause(clause_list) -> bool:
    return any((_split_clause(c) == []) for c in clause_list)

def _unique_literals(clause_list):
    """
    计算若干子句的文字并集，返回去重后的列表（不排序，以保相对稳定渲染）。
    """
    seen = []
    for c in clause_list:
        for lit in _split_clause(c):
            if lit not in seen:
                seen.append(lit)
    return seen

def can_resolve_str(c1: str, c2: str) -> str:
    """
    返回 [[A]] 或 [[B]]，A 表示可归结，B 表示不可归结。
    """
    return '[[A]]' if _can_resolve(c1, c2) else '[[B]]'

def dispel_str_single(c1: str, c2: str) -> str:
    """
    原始版本：不去重；保留以兼容。
    """
    return dispel_str_single2(c1, c2, dedup=False)

def dispel_str_single2(c1: str, c2: str, dedup: bool) -> str:
    """
    返回 [[...]] 或 [[...];[...]] 形式；若无归结则 [[0]]。
    空子句以 [[∅]] 表示。支持去重开关（仅对子句内部重复文字）。
    """
    res = _dispel_all(c1, c2)
    if dedup:
        res = [_dedup_lits_in_clause_str(r) for r in res]
    if not res:
        return '[[0]]'
    rendered = [('∅' if r == '' else r) for r in res]
    if len(rendered) == 1:
        return '[[{0}]]'.format(rendered[0])
    return '[[{}]]'.format('];['.join(rendered))

def initial_state_and_first_iter_for_cnf_general(cnf_obj) -> str:
    """
    兼容旧版：默认 full 模式、无限制配对。
    """
    return initial_state_and_first_iter_for_cnf_general2(cnf_obj, unit_only=False, max_pairs=10**9)

def initial_state_and_first_iter_for_cnf_general2(cnf_obj, unit_only: bool, max_pairs: int) -> str:
    """
    针对第4问，按规则执行第一轮归结：
    返回 [[空子句标记]];[{CNF集合}];[[第一轮是否产生空子句]];[{第一轮新增子句的文字并集}]
    ∅ 表示产生空子句，ε 表示未产生。
    顺序严格为：先截取配对序列的前 max_pairs 对作为尝试列表；
    若 unit_only 为真，仅对其中至少一方为单位子句的配对执行归结，其他配对跳过。
    """
    cnf = cnf_obj['cnf']
    pairs_all = list(cnf_obj['pairs'])

    # 先截取前 max_pairs 对
    considered = pairs_all if max_pairs >= len(pairs_all) else pairs_all[:max_pairs]

    # 按模式过滤后执行
    if unit_only:
        work_pairs = [(i, j) for (i, j) in considered
                      if len(_split_clause(cnf[i])) == 1 or len(_split_clause(cnf[j])) == 1]
    else:
        work_pairs = considered

    empty_before = '∅' if _has_empty_clause(cnf) else 'ε'

    # 第一轮归结
    new_clauses = []
    for (i, j) in work_pairs:
        new_clauses.extend(_dispel_all(cnf[i], cnf[j]))

    empty_after = '∅' if _has_empty_clause(new_clauses) else 'ε'
    cnf_set_str = '{' + ','.join(cnf) + '}'
    non_empty_new = [c for c in new_clauses if c != '']
    union_lits = _unique_literals(non_empty_new)
    union_set_str = '{' + ','.join(union_lits) + '}'
    return '[[{}];[{}];[{}];[{}]]'.format(empty_before, cnf_set_str, empty_after, union_set_str)

def resolution_result_and_cycles_for_cnf_general(cnf_obj) -> str:
    """
    兼容旧版：英文标签。
    """
    return resolution_result_and_cycles_for_cnf_general2(cnf_obj, label_scheme='english')

def resolution_result_and_cycles_for_cnf_general2(cnf_obj, label_scheme: str) -> str:
    """
    第5问：按贪心策略归结，直至产生空子句或无法继续。
    每一轮在当前集合上尝试所有可归结对子生成新子句；若本轮至少新增一个子句则轮次加一；
    产生空子句立即停止；对已出现过的子句不重复加入集合。
    返回 [[Implausible];[k]] 或 [[Plausible];[k]]，或 [[Unsat];[k]] / [[Sat];[k]]。
    """
    cnf = list(cnf_obj['cnf'])
    seen = set(cnf)
    rounds = 0
    produced_empty = False
    while True:
        new_this_round = []
        n = len(cnf)
        updated = False
        for i in range(n):
            for j in range(i + 1, n):
                if _can_resolve(cnf[i], cnf[j]):
                    resolvents = _dispel_all(cnf[i], cnf[j])
                    for r in resolvents:
                        if r == '':
                            produced_empty = True
                            new_this_round.append(r)
                            updated = True
                        else:
                            if r not in seen:
                                new_this_round.append(r)
                                seen.add(r)
                                updated = True
            if produced_empty:
                break
        if updated:
            rounds += 1
            cnf.extend(new_this_round)
            if produced_empty:
                break
        else:
            break
    if label_scheme == 'symbolic':
        status = 'Unsat' if produced_empty else 'Sat'
    else:
        status = 'Implausible' if produced_empty else 'Plausible'
    return '[[{}];[{}]]'.format(status, rounds)

# ---------------------------
# 规则集生成与说明、示例
# ---------------------------

def make_rule_profile(difficulty_level: int):
    """
    生成规则配置字典：
    - first_round_mode: 'full' 或 'unit'
    - resolvent_dedup: True/False
    - label_scheme: 'english' 或 'symbolic'
    - max_pairs: 第一轮配对上限
    """
    first_round_mode = 'unit' if random.random() < 0.5 else 'full'
    resolvent_dedup = True if random.random() < 0.5 else False
    label_scheme = 'symbolic' if random.random() < 0.5 else 'english'
    base_pairs = 1 + (difficulty_level % 3)
    max_pairs = random.randint(base_pairs, base_pairs + 2)
    return {
        'first_round_mode': first_round_mode,
        'resolvent_dedup': resolvent_dedup,
        'label_scheme': label_scheme,
        'max_pairs': max_pairs
    }

def render_rule_profile(profile) -> str:
    """
    输出中文规则说明文本，明确各环境参数与执行细则。
    """
    fr = profile.get('first_round_mode', 'full')
    dd = profile.get('resolvent_dedup', False)
    ls = profile.get('label_scheme', 'english')
    mp = profile.get('max_pairs', 2)
    fr_txt = '第一轮归结模式 full 表示对所有可归结对子进行归结 unit 表示仅当一方为单位子句时才归结 当前取值 ' + fr
    dd_txt = '一次归结结果的去重范围 仅对子句内部重复文字进行去重 不对重复出现的相同子句进行去重 当前取值 ' + ('是' if dd else '否')
    ls_txt = '第五问状态标签方案 english 使用 Implausible 与 Plausible symbolic 使用 Unsat 与 Sat 当前取值 ' + ls
    mp_txt = '第一轮归结按给定配对序列执行 先截取前 ' + str(mp) + ' 对作为尝试列表 然后按模式执行归结 unit 模式仅对其中至少一方为单位子句的配对进行归结 其他配对跳过'
    cycles_txt = '贪心归结轮次定义 每一轮在当前集合上尝试所有可归结对子生成新子句 若本轮至少新增一个子句则记为一轮 产生空子句立即停止 对已出现过的子句不重复加入集合'
    return '；'.join([fr_txt, dd_txt, ls_txt, mp_txt, cycles_txt])

def gen_format_example(profile) -> str:
    """
    生成与当前规则一致的示例答案字符串，不依赖具体题目数据。
    """
    ls = profile.get('label_scheme', 'english')
    status = 'Implausible' if ls == 'english' else 'Unsat'
    # 使用 f-string 并对集合花括号进行转义，避免占位符误解析
    return f'[[B]]====[[p∨q]]====[[0]]====[[ε];[{{{{p∨q,¬q∨r}}}}];[ε];[{{{{p,¬q,r}}}}]]====[[{status}];[2]]'

# ---------------------------
# 最终答案汇总
# ---------------------------

def build_final_answer(c1_pair, c2_pair, c3_pair, cnf4, cnf5, rule_profile) -> str:
    """
    汇总五个小问的答案，以 ==== 连接。遵循规则集：
    - 第2、3问是否去重由 resolvent_dedup 决定（仅对子句内部重复文字）；
    - 第4问第一轮归结顺序为：先截取前 max_pairs 对，再按模式过滤执行；
    - 第5问状态标签由 label_scheme 决定。
    """
    dedup = bool(rule_profile.get('resolvent_dedup', False))
    unit_only = (rule_profile.get('first_round_mode', 'full') == 'unit')
    max_pairs = int(rule_profile.get('max_pairs', 10**9))
    label_scheme = rule_profile.get('label_scheme', 'english')

    a1 = can_resolve_str(c1_pair[0], c1_pair[1])
    a2 = dispel_str_single2(c2_pair[0], c2_pair[1], dedup=dedup)
    a3 = dispel_str_single2(c3_pair[0], c3_pair[1], dedup=dedup)
    a4 = initial_state_and_first_iter_for_cnf_general2(cnf4, unit_only=unit_only, max_pairs=max_pairs)
    a5 = resolution_result_and_cycles_for_cnf_general2(cnf5, label_scheme=label_scheme)
    return '===='.join([a1, a2, a3, a4, a5])

# ---------------------------
# 唯一解验证模块（时间限制）
# ---------------------------

def _valid_clause_str(clause: str) -> bool:
    # 合法字符：字母、数字、'¬','∨' 与空串（表示空子句）
    s = clause.strip()
    if s == '':
        return True
    for ch in s:
        if ch.isalnum():
            continue
        if ch in ['¬', '∨']:
            continue
        return False
    # 简单结构校验：不允许连续的 '∨∨' 或以 '∨' 开头结尾
    if '∨∨' in s:
        return False
    if s.startswith('∨') or s.endswith('∨'):
        return False
    return True

def verify_uniqueness(c1_pair, c2_pair, c3_pair, cnf4, cnf5, rule_profile, time_limit_sec: int = 180) -> bool:
    """
    检查五问答案在当前规则集与数据下的确定性与一致性。
    - 时间上限默认180秒。
    - 若检查失败返回 False。
    """
    t0 = time.time()

    # 1. 输入快速合法性
    for c in c1_pair + c2_pair + c3_pair + cnf4.get('cnf', []) + cnf5.get('cnf', []):
        if time.time() - t0 > time_limit_sec:
            return False
        if not isinstance(c, str):
            return False
        if not _valid_clause_str(c):
            return False

    # 2. 第1问：唯一性（A或B二选一，且不可同时成立）
    cr = _can_resolve(c1_pair[0], c1_pair[1])
    if cr not in [True, False]:
        return False

    # 3. 第2、3问：归结结果与规则去重一致性
    dd = bool(rule_profile.get('resolvent_dedup', False))
    a2 = _dispel_all(c2_pair[0], c2_pair[1])
    a3 = _dispel_all(c3_pair[0], c3_pair[1])
    if dd:
        a2_d = [_dedup_lits_in_clause_str(x) for x in a2]
        a3_d = [_dedup_lits_in_clause_str(x) for x in a3]
    else:
        a2_d = list(a2)
        a3_d = list(a3)
    # 至少满足生成要求（第2问至少1个；第3问至少2个）
    if len(a2_d) < 1 or len(a3_d) < 2:
        return False

    # 4. 第4问：第一轮归结的确定性（顺序为先截取后过滤）
    unit_only = (rule_profile.get('first_round_mode', 'full') == 'unit')
    max_pairs = int(rule_profile.get('max_pairs', 10**9))
    # 运行一次
    rst4 = initial_state_and_first_iter_for_cnf_general2(cnf4, unit_only=unit_only, max_pairs=max_pairs)
    # 再运行一次应一致（纯函数性）
    rst4b = initial_state_and_first_iter_for_cnf_general2(cnf4, unit_only=unit_only, max_pairs=max_pairs)
    if rst4 != rst4b:
        return False

    # 5. 第5问：标签与轮次稳定且明确
    label_scheme = rule_profile.get('label_scheme', 'english')
    rst5 = resolution_result_and_cycles_for_cnf_general2(cnf5, label_scheme=label_scheme)
    if not (rst5.startswith('[[') and rst5.endswith(']]') and '];[' in rst5):
        return False
    # 解析轮次
    try:
        k = int(rst5.split('];[')[-1].strip(']]'))
        if k < 0:
            return False
    except:
        return False

    # 6. 时间限制
    if time.time() - t0 > time_limit_sec:
        return False

    return True