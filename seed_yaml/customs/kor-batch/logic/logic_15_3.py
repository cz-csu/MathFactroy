# logic_15_20.py
# -*- coding: utf-8 -*-
"""
扩展版自定义操作符：
- 名称与列表生成：
  gen_name(prefix), make_names(prefix, count)
- 标志与结构生成：
  gen_require_flags(count), gen_require_flags_cond(count, force_all_true),
  gen_mutex_pairs(path_names), pick_dom_path(path_names, enabled)
- 文本片段生成：
  policy_phrase_ex(...), guard_phrase(...), prereq_phrase_ex(...),
  gate_phrase(...), fallback_phrase(...), mutex_phrase(...), dom_phrase(...)
- 规范表达构造与唯一性验证：
  build_logic_expression(...), is_canonical_unique(...)

规范化输出约定（与题面保持一致）：
- 顶层模板：[[[] D ∧ BODY]]
  说明：顶层的 D ∧ BODY 不再额外加括号；但 BODY 内部所有合取或析取都必须整体以括号包裹
- 合取、析取层均必须用括号整体包裹（即使仅单项也需加括号）
- 否定项的规范：未选项必须写作 ¬(T_i)，其中 T_i 已经是用括号包裹的合取式
- 排序与去重：在任何括号内的项（无论是合取项还是析取项），均按“完整渲染字符串”的字符字典序进行升序排序，并去重后连接；
  析取层的多个子式同样按其完整渲染字符串进行字典序排序并去重
- 路径项 Ti = P_i ∧ 可用附加要求（E1_i、E2_i）按字母序合取，外层包裹括号：(P_i ∧ E1_i ∧ E2_i) 或 (P_i)
"""

import random
from itertools import combinations

# ------------------------------
# 全局唯一命名池
# ------------------------------
_USED_NAMES = set()

def gen_name(prefix):
    """生成 prefix + 数字 的唯一命题名称"""
    for _ in range(1000):
        num = random.randint(1, 999)
        candidate = f'{prefix}{num}'
        if candidate not in _USED_NAMES:
            _USED_NAMES.add(candidate)
            return candidate
    i = 1000
    while True:
        candidate = f'{prefix}{i}'
        if candidate not in _USED_NAMES:
            _USED_NAMES.add(candidate)
            return candidate
        i += 1

def make_names(prefix, count):
    """批量生成唯一命题名列表"""
    return [gen_name(prefix) for _ in range(count)]

def gen_require_flags(count):
    """生成长度为 count 的布尔列表"""
    return [bool(random.getrandbits(1)) for _ in range(count)]

def gen_require_flags_cond(count, force_all_true):
    """
    根据 force_all_true 决定是否生成全 True 的布尔列表：
    - force_all_true 为 True 时，返回 [True] * count
    - 否则，退化为随机生成
    """
    if force_all_true:
        return [True] * count
    return gen_require_flags(count)

def gen_mutex_pairs(path_names):
    """
    生成若干对不能同时选择的主路径对。
    对数量随机，且不重复，按字母序规范化。
    """
    names_sorted = sorted(path_names)
    cand = list(combinations(names_sorted, 2))
    if not cand:
        return []
    k = random.randint(0, min(2, len(cand)))  # 最多2对，避免文本过长
    random.shuffle(cand)
    pairs = sorted(cand[:k])
    return pairs

def pick_dom_path(path_names, enabled):
    """选择支配路径名称，若未启用或列表为空则退化选择但不在文本中使用。"""
    if not path_names:
        return gen_name('P')
    return random.choice(path_names)

# ------------------------------
# 文本片段
# ------------------------------
def policy_phrase_ex(exclusive_choice, path_num, parity_even, dominant_enabled, dom_path):
    """
    选择策略文本：包含互斥选择或非互斥选择，偶数选择规则与支配路径提醒（仅在非互斥时提示支配路径）。
    """
    if exclusive_choice:
        return f'必须且仅能选择一条主路径 共 {path_num} 条'
    base = f'可选择一条或多条主路径 共 {path_num} 条'
    if parity_even:
        base += ' 且所选主路径数量必须为偶数且不少于二'
    if dominant_enabled:
        base += f' 若选择 {dom_path} 则不得同时选择其他主路径'
    return base

def guard_phrase(ready_required, ready_name):
    """前置条件文本"""
    if ready_required:
        return f'在进入任何路径前必须满足命题 {ready_name}'
    return '无强制性前置条件'

def gate_phrase(multigate_enabled, gate_name):
    """多选门槛文本"""
    if multigate_enabled:
        return f'若同时选择两条及以上主路径 还需满足命题 {gate_name}'
    return '无多选额外门槛'

def prereq_phrase_ex(path_names, extra_names, need_extra_flags, extra2_names, need_extra_flags2):
    """
    路径附加要求文本：每条主路径最多两层附加要求，按需罗列。
    """
    parts = []
    for p, e1, f1, e2, f2 in zip(path_names, extra_names, need_extra_flags, extra2_names, need_extra_flags2):
        reqs = []
        if f1:
            reqs.append(e1)
        if f2:
            reqs.append(e2)
        if reqs:
            parts.append(f'若选择 {p} 则必须同时满足 ' + ' 且 '.join(reqs))
        else:
            parts.append(f'选择 {p} 无额外要求')
    return '；'.join(parts)

def fallback_phrase(fallback_enabled, fallback_name, need_extra_flags, extra_names):
    """
    备用策略文本：与第一层附加要求相关的全体否定触发。
    为避免触发条件不明确，要求 fallback_enabled 为 True 时 need_extra_flags 全为 True。
    """
    if not fallback_enabled:
        return '不启用备用路径'
    if not all(need_extra_flags):
        return '备用路径启用条件不满足 因存在主路径未设一层附加要求'
    return f'仅当所有主路径的一层附加要求同时不满足时才允许选择备用路径 {fallback_name}'

def mutex_phrase(mutex_pairs):
    """互斥对文本"""
    if not mutex_pairs:
        return '无路径互斥约束'
    return '以下路径不能同时选择 ' + '；'.join([f'{a} 与 {b}' for a, b in mutex_pairs])

def dom_phrase(dominant_enabled, exclusive_choice, dom_path):
    """支配路径条款文本"""
    if not dominant_enabled:
        return '不启用支配路径约束'
    if exclusive_choice:
        return f'支配路径为 {dom_path} 但由于必须且仅能选择一条主路径 该限制与选择策略等价 无需额外加入公式'
    return f'支配路径为 {dom_path} 若选择该路径则不能与其他路径同时被选 该限制以合取层的否定对加入'

# ------------------------------
# 规范化工具（强制加括号与排序）
# ------------------------------
def _and_join(terms):
    uniq = sorted(set(terms), key=lambda x: x)
    # 始终加外层括号
    return '(' + ' ∧ '.join(uniq) + ')'

def _or_join(terms):
    uniq = sorted(set(terms), key=lambda x: x)
    # 始终加外层括号
    return '(' + ' ∨ '.join(uniq) + ')'

def _exactly_one(terms):
    """
    必须且仅能选择一条：(∨terms) ∧ ∧_{i<j} ¬(terms_i ∧ terms_j)
    """
    base_or = _or_join(terms)
    pairwise_neg = []
    for i in range(len(terms)):
        for j in range(i + 1, len(terms)):
            pairwise_neg.append('¬' + _and_join([terms[i], terms[j]]))
    return _and_join([base_or] + pairwise_neg) if pairwise_neg else base_or

def _subset_or_expr(terms, allowed_sizes, add_gate_if_multi, gate_name):
    """
    将允许的选择子集枚举为析取范式：
    对每个允许大小k的子集S，构造：
      (∧_{i∈S} Ti) ∧ (∧_{j∉S} ¬Tj) 以及当 |S|≥2 且 add_gate_if_multi 时加入 gate_name
    最终各子式以 ∨ 连接。
    若无允许组合，返回关于已有项的永假式：¬(t ∧ ¬t)
    """
    idxs = list(range(len(terms)))
    conj_list = []
    for k in allowed_sizes:
        if k < 0 or k > len(terms):
            continue
        for comb in combinations(idxs, k):
            chosen = [terms[i] for i in comb]
            not_chosen = ['¬' + t for i, t in enumerate(terms) if i not in comb]
            atoms = chosen + not_chosen
            if add_gate_if_multi and k >= 2:
                atoms = atoms + [gate_name]
            conj_list.append(_and_join(atoms))
    if not conj_list:
        if terms:
            t = terms[0]
            return '¬' + _and_join([t, '¬' + t])
        return '¬' + _and_join(['X', '¬X'])
    return _or_join(conj_list)

# ------------------------------
# 示例与主表达构造
# ------------------------------
def make_example(done_name):
    """
    固定格式示例，避免泄露实例信息：
    [[[] D ∧ (P_x ∨ P_y)]]
    """
    return f'[[[] {done_name} ∧ (P_x ∨ P_y)]]'

def build_logic_expression(
    path_names,
    done_name,
    exclusive_choice,
    ready_required,
    ready_name,
    need_extra_flags,
    extra_names,
    need_extra_flags2,
    extra2_names,
    fallback_enabled,
    fallback_name,
    parity_even,
    dominant_enabled,
    dom_path,
    mutex_pairs,
    multigate_enabled,
    gate_name
):
    """
    构造唯一规范表达：
    - 每条主路径项 T_i = P_i ∧ (E1_i?) ∧ (E2_i?)
    - 选择策略：
      * exclusive: exactly one
      * 非exclusive:
          - 若 parity_even: 使用子集枚举，偶数且≥2；多选时若启用门槛则合取 gate_name
          - 否则：使用子集枚举，允许规模为 1..N；多选时若启用门槛则合取 gate_name
    - 全局约束：
      * 支配路径：选择 dom_path 时不得与其他路径并选（仅非互斥时加入），以 ¬(T_dom ∧ T_other) 的形式合取
      * 互斥对：对任意互斥对加入 ¬(T_i ∧ T_j)
    - 备用策略：仅当所有主路径均设一层附加要求且这些要求同时不满足时，与 fallback_name 的合取后与主体析取
    - 前置条件：若要求 ready 则整体与 ready_name 合取
    - 最终加模态：[[[] done_name ∧ <主体>]]
    """
    # 生成每条路径的项
    term_map = {}
    for p, f1, e1, f2, e2 in zip(path_names, need_extra_flags, extra_names, need_extra_flags2, extra2_names):
        atoms = [p]
        if f1:
            atoms.append(e1)
        if f2:
            atoms.append(e2)
        term_map[p] = _and_join(atoms)

    # 路径项列表，按名字排序，确保规范
    path_sorted = sorted(path_names)
    terms = [term_map[p] for p in path_sorted]

    # 基础选择表达
    if exclusive_choice:
        choice_expr = _exactly_one(terms)
    else:
        if parity_even:
            # 偶数且≥2
            if len(terms) == 3:
                allowed_sizes = [2]
            else:
                allowed_sizes = [2, 4] if len(terms) >= 4 else [2]
            choice_expr = _subset_or_expr(
                terms,
                allowed_sizes=allowed_sizes,
                add_gate_if_multi=multigate_enabled,
                gate_name=gate_name
            )
        else:
            # 至少一条：1..N 子集枚举；多选时若启用门槛则合取 gate
            allowed_sizes = list(range(1, len(terms) + 1))
            choice_expr = _subset_or_expr(
                terms,
                allowed_sizes=allowed_sizes,
                add_gate_if_multi=multigate_enabled,
                gate_name=gate_name
            )

    # 互斥对与支配路径约束
    extra_constraints = []

    # 互斥对：¬(Ti ∧ Tj)
    for a, b in mutex_pairs:
        if a in term_map and b in term_map:
            extra_constraints.append('¬' + _and_join([term_map[a], term_map[b]]))

    # 支配路径：仅在非互斥时加入
    if not exclusive_choice and dominant_enabled and dom_path in term_map:
        dom_term = term_map[dom_path]
        for p in path_sorted:
            if p == dom_path:
                continue
            extra_constraints.append('¬' + _and_join([dom_term, term_map[p]]))

    main_expr = _and_join([choice_expr] + extra_constraints) if extra_constraints else choice_expr

    # 备用策略：仅在所有主路径均设一层附加要求且这些要求同时不满足时触发
    if fallback_enabled and all(need_extra_flags):
        neg_reqs = ['¬' + e1 for e1 in extra_names]
        fb_term = _and_join(neg_reqs + [fallback_name])
        main_expr = _or_join([main_expr, fb_term])

    # 前置条件
    if ready_required:
        top_inner = _and_join([ready_name, main_expr])
    else:
        top_inner = main_expr

    final_expr = f'[[[] {done_name} ∧ {top_inner}]]'
    return final_expr

def is_canonical_unique(
    ans,
    path_names,
    done_name,
    exclusive_choice,
    ready_required,
    ready_name,
    need_extra_flags,
    extra_names,
    need_extra_flags2,
    extra2_names,
    fallback_enabled,
    fallback_name,
    parity_even,
    dominant_enabled,
    dom_path,
    mutex_pairs,
    multigate_enabled,
    gate_name
):
    """
    唯一性验证：
    - 启用备用路径时，要求存在明确的一层附加要求集合（即所有路径的一层附加要求标志都为 True）
    - 重建标准答案并逐字比较，确保与题面排序与书写规范一致
    """
    if fallback_enabled and not all(need_extra_flags):
        return False
    canonical = build_logic_expression(
        path_names,
        done_name,
        exclusive_choice,
        ready_required,
        ready_name,
        need_extra_flags,
        extra_names,
        need_extra_flags2,
        extra2_names,
        fallback_enabled,
        fallback_name,
        parity_even,
        dominant_enabled,
        dom_path,
        mutex_pairs,
        multigate_enabled,
        gate_name
    )
    return ans == canonical