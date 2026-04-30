# -*- coding: utf-8 -*-
# logic_6_0.py
# 扩展版：多类型随机线索与句式，多步收敛至唯一解（直接计算模式）
# 修复点：
# 1) 修正唯一解后多样性补充阶段 need_g1/need_g2/need_g3 逻辑
# 2) 回退分支改为贪心收敛至唯一解并补充分组缺口
# 3) 题面文本由 YAML 动态渲染 days_text，删除唯一性外泄文本于 YAML 中

import random
import itertools

# 全局可选池，确保可生成200+不同题目
NAMES_POOL = [
    'Ava','Ben','Chloe','Drew','Eli','Faye','Gus','Hope','Ivan','Jade','Kai','Lena',
    'Mia','Noah','Owen','Pia','Quin','Rex','Sara','Troy','Una','Vera','Will','Xena','Yara','Zed'
]
SUBJECT_POOL = [
    'Math','Chem','Phys','Bio','History','Music','Art','Literature','CS','Geo','Econ','Philo'
]
DAYS_FIXED = ['Mon','Tue','Wed','Thu']

def pick_names(n):
    return random.sample(NAMES_POOL, n)

def pick_subjects(n):
    return random.sample(SUBJECT_POOL, n)

def get_days():
    return list(DAYS_FIXED)

# 句式工具
def _choose(lst):
    return random.choice(lst)

def _fmt(patterns, **kw):
    pat = _choose(patterns)
    return pat.format(**kw)

# 约束构造（返回：文本、检查函数、类别kind）
# perm_p2d: tuple, 第 i 个为 names[i] 所在的 day index
# perm_s2d: tuple, 第 j 个为 subjects[j] 所在的 day index

def _constraint_person_earlier(names, a_idx, b_idx):
    def check(perm_p2d, perm_s2d):
        return perm_p2d[a_idx] < perm_p2d[b_idx]
    text = _fmt(
        ['{A} 早于 {B}','{A} 在 {B} 之前','{A} 比 {B} 更早'],
        A=names[a_idx], B=names[b_idx]
    )
    return text, check, 'rel_pp'

def _constraint_person_not_on_day(names, days, a_idx, d_idx):
    def check(perm_p2d, perm_s2d):
        return perm_p2d[a_idx] != d_idx
    text = _fmt(
        ['{A} 不在 {D}','{A} 的安排不在 {D}','{D} 当天没有 {A} 的课程'],
        A=names[a_idx], D=days[d_idx]
    )
    return text, check, 'neg_p'

def _constraint_subject_not_on_day(subjects, days, s_idx, d_idx):
    def check(perm_p2d, perm_s2d):
        return perm_s2d[s_idx] != d_idx
    text = _fmt(
        ['{S} 不在 {D}','{S} 的课程不在 {D}','{D} 当天不开设 {S}'],
        S=subjects[s_idx], D=days[d_idx]
    )
    return text, check, 'neg_s'

def _constraint_subject_same_as_person(names, subjects, a_idx, s_idx):
    def check(perm_p2d, perm_s2d):
        return perm_p2d[a_idx] == perm_s2d[s_idx]
    text = _fmt(
        ['{S} 与 {A} 在同一天','{S} 安排与 {A} 同一天','{A} 的那天进行 {S}'],
        S=subjects[s_idx], A=names[a_idx]
    )
    return text, check, 'eq_link'

def _constraint_subject_after_person(names, subjects, a_idx, s_idx, k):
    def check(perm_p2d, perm_s2d):
        return perm_s2d[s_idx] == perm_p2d[a_idx] + k
    text = _fmt(
        ['{S} 恰好在 {A} 之后 {K} 天','{S} 比 {A} 晚 {K} 天','{A} 之后第 {K} 天是 {S}'],
        S=subjects[s_idx], A=names[a_idx], K=k
    )
    return text, check, 'dist'

def _constraint_person_after_subject(names, subjects, a_idx, s_idx, k):
    def check(perm_p2d, perm_s2d):
        return perm_p2d[a_idx] == perm_s2d[s_idx] + k
    text = _fmt(
        ['{A} 恰好在 {S} 之后 {K} 天','{A} 比 {S} 晚 {K} 天','{S} 之后第 {K} 天是 {A}'],
        A=names[a_idx], S=subjects[s_idx], K=k
    )
    return text, check, 'dist'

def _constraint_subject_earlier(subjects, s1_idx, s2_idx):
    def check(perm_p2d, perm_s2d):
        return perm_s2d[s1_idx] < perm_s2d[s2_idx]
    text = _fmt(
        ['{S1} 早于 {S2}','{S1} 在 {S2} 之前','{S1} 比 {S2} 更早'],
        S1=subjects[s1_idx], S2=subjects[s2_idx]
    )
    return text, check, 'rel_ss'

def _constraint_person_gap_person(names, a_idx, b_idx, k):
    def check(perm_p2d, perm_s2d):
        return abs(perm_p2d[a_idx] - perm_p2d[b_idx]) == k
    text = _fmt(
        ['{A} 与 {B} 相隔 {K} 天','{A} 和 {B} 的安排相差 {K} 天'],
        A=names[a_idx], B=names[b_idx], K=k
    )
    return text, check, 'gap_pp'

def _constraint_person_subject_not_adjacent(names, subjects, a_idx, s_idx):
    def check(perm_p2d, perm_s2d):
        return abs(perm_p2d[a_idx] - perm_s2d[s_idx]) != 1
    text = _fmt(
        ['{A} 与 {S} 的安排不相邻','{A} 和 {S} 不在相邻的两天','{S} 与 {A} 之间至少间隔一天'],
        A=names[a_idx], S=subjects[s_idx]
    )
    return text, check, 'adj_neg'

def _constraint_person_earlier_than_subject(names, subjects, a_idx, s_idx):
    def check(perm_p2d, perm_s2d):
        return perm_p2d[a_idx] < perm_s2d[s_idx]
    text = _fmt(
        ['{A} 早于 {S}','{A} 在 {S} 之前'],
        A=names[a_idx], S=subjects[s_idx]
    )
    return text, check, 'rel_ps'

# 新增复合与高隐蔽线索
def _constraint_person_between_persons(names, a_idx, b_idx, c_idx):
    def check(perm_p2d, perm_s2d):
        da, db, dc = perm_p2d[a_idx], perm_p2d[b_idx], perm_p2d[c_idx]
        return min(db, dc) < da < max(db, dc)
    text = _fmt(
        ['{A} 在 {B} 和 {C} 之间','{A} 的日期位于 {B} 与 {C} 之间','{B} 与 {C} 之间是 {A}'],
        A=names[a_idx], B=names[b_idx], C=names[c_idx]
    )
    return text, check, 'between_pp'

def _constraint_subject_gap(subjects, s1_idx, s2_idx, k):
    def check(perm_p2d, perm_s2d):
        return abs(perm_s2d[s1_idx] - perm_s2d[s2_idx]) == k
    text = _fmt(
        ['{S1} 与 {S2} 相隔 {K} 天','{S1} 和 {S2} 的安排相差 {K} 天'],
        S1=subjects[s1_idx], S2=subjects[s2_idx], K=k
    )
    return text, check, 'gap_ss'

def _constraint_person_not_same_as_subject(names, subjects, a_idx, s_idx):
    def check(perm_p2d, perm_s2d):
        return perm_p2d[a_idx] != perm_s2d[s_idx]
    text = _fmt(
        ['{A} 与 {S} 不在同一天','{A} 的安排与 {S} 不同日'],
        A=names[a_idx], S=subjects[s_idx]
    )
    return text, check, 'neq_link'

def _constraint_person_not_adjacent_person(names, a_idx, b_idx):
    def check(perm_p2d, perm_s2d):
        return abs(perm_p2d[a_idx] - perm_p2d[b_idx]) != 1
    text = _fmt(
        ['{A} 与 {B} 不相邻','{A} 和 {B} 不在相邻的两天'],
        A=names[a_idx], B=names[b_idx]
    )
    return text, check, 'not_adj_pp'

def _constraint_subject_not_extreme(subjects, s_idx, which):
    if which == 'first':
        def check(perm_p2d, perm_s2d):
            return perm_s2d[s_idx] != 0
        text = _fmt(
            ['{S} 不是最早','{S} 不在第一天'],
            S=subjects[s_idx]
        )
    elif which == 'last':
        def check(perm_p2d, perm_s2d):
            return perm_s2d[s_idx] != 3
        text = _fmt(
            ['{S} 不是最晚','{S} 不在最后一天'],
            S=subjects[s_idx]
        )
    else:  # both
        def check(perm_p2d, perm_s2d):
            return perm_s2d[s_idx] not in (0, 3)
        text = _fmt(
            ['{S} 既不是最早也不是最晚','{S} 不在第一天也不在最后一天'],
            S=subjects[s_idx]
        )
    return text, check, 'not_extreme_s'

def _constraint_day_not_person_and_subject(days, names, subjects, d_idx, a_idx, s_idx):
    def check(perm_p2d, perm_s2d):
        return (perm_p2d[a_idx] != d_idx) and (perm_s2d[s_idx] != d_idx)
    text = _fmt(
        ['{D} 这天既不是 {A} 的安排也不开设 {S}','{D} 当天没有 {A} 也没有 {S}'],
        D=days[d_idx], A=names[a_idx], S=subjects[s_idx]
    )
    return text, check, 'day_block'

def _count_solutions(n, constraints):
    days_idx = (0,1,2,3)
    count = 0
    for perm_p2d in itertools.permutations(days_idx, n):
        for perm_s2d in itertools.permutations(days_idx, n):
            ok = True
            for (_t, checker, _kind) in constraints:
                if not checker(perm_p2d, perm_s2d):
                    ok = False
                    break
            if ok:
                count += 1
                if count > 1:
                    return count
    return count

def _build_solution(n):
    days_idx = list(range(n))
    perm_p2d = tuple(random.sample(days_idx, n))
    perm_s2d = tuple(random.sample(days_idx, n))
    return perm_p2d, perm_s2d

def _limits_by_difficulty(difficulty):
    # 线索上限与总数范围
    # 新增类别：between_pp, gap_ss, neq_link, not_adj_pp, not_extreme_s, day_block
    if difficulty <= 1:
        limits = {
            'eq_link': 2, 'neg_p': 2, 'neg_s': 2, 'rel_pp': 2,
            'rel_ss': 2, 'dist': 2, 'gap_pp': 1, 'adj_neg': 1, 'rel_ps': 1,
            'between_pp': 1, 'gap_ss': 1, 'neq_link': 1, 'not_adj_pp': 1, 'not_extreme_s': 1, 'day_block': 1
        }
        clue_range = (6, 9)
    elif difficulty == 2:
        limits = {
            'eq_link': 1, 'neg_p': 3, 'neg_s': 3, 'rel_pp': 2,
            'rel_ss': 2, 'dist': 3, 'gap_pp': 1, 'adj_neg': 1, 'rel_ps': 2,
            'between_pp': 1, 'gap_ss': 2, 'neq_link': 1, 'not_adj_pp': 1, 'not_extreme_s': 1, 'day_block': 1
        }
        clue_range = (7, 10)
    else:
        limits = {
            'eq_link': 1, 'neg_p': 3, 'neg_s': 3, 'rel_pp': 3,
            'rel_ss': 3, 'dist': 3, 'gap_pp': 1, 'adj_neg': 2, 'rel_ps': 2,
            'between_pp': 1, 'gap_ss': 2, 'neq_link': 1, 'not_adj_pp': 1, 'not_extreme_s': 1, 'day_block': 1
        }
        clue_range = (8, 10)
    return limits, clue_range

def _instantiate_clue_candidates(names, subjects, days, perm_p2d, perm_s2d):
    n = len(names)
    candidates = []

    # 人之间的先后关系与相隔关系、非相邻、介于两人之间
    for a in range(n):
        for b in range(n):
            if a == b:
                continue
            if perm_p2d[a] < perm_p2d[b]:
                candidates.append(_constraint_person_earlier(names, a, b))
            gap = abs(perm_p2d[a] - perm_p2d[b])
            if gap in (1,2,3):
                candidates.append(_constraint_person_gap_person(names, a, b, gap))
            if gap != 1:
                candidates.append(_constraint_person_not_adjacent_person(names, a, b))
    # 三元关系：a 在 b 与 c 之间
    for a in range(n):
        for b in range(n):
            for c in range(n):
                if len({a,b,c}) == 3:
                    da, db, dc = perm_p2d[a], perm_p2d[b], perm_p2d[c]
                    if min(db, dc) < da < max(db, dc):
                        candidates.append(_constraint_person_between_persons(names, a, b, c))

    # 人不在某日、学科不在某日、学科不在极端
    for a in range(n):
        for d in range(n):
            if perm_p2d[a] != d:
                candidates.append(_constraint_person_not_on_day(names, days, a, d))
    for s in range(n):
        for d in range(n):
            if perm_s2d[s] != d:
                candidates.append(_constraint_subject_not_on_day(subjects, days, s, d))
        if perm_s2d[s] != 0:
            candidates.append(_constraint_subject_not_extreme(subjects, s, 'first'))
        if perm_s2d[s] != 3:
            candidates.append(_constraint_subject_not_extreme(subjects, s, 'last'))
        if perm_s2d[s] not in (0,3):
            candidates.append(_constraint_subject_not_extreme(subjects, s, 'both'))

    # 学科与人：同一天、距离与相对顺序、非相邻、不同日
    for a in range(n):
        for s in range(n):
            if perm_p2d[a] == perm_s2d[s]:
                candidates.append(_constraint_subject_same_as_person(names, subjects, a, s))
            diff = perm_s2d[s] - perm_p2d[a]
            if diff in (1,2,3):
                candidates.append(_constraint_subject_after_person(names, subjects, a, s, diff))
            if -diff in (1,2,3):
                candidates.append(_constraint_person_after_subject(names, subjects, a, s, -diff))
            if perm_p2d[a] < perm_s2d[s]:
                candidates.append(_constraint_person_earlier_than_subject(names, subjects, a, s))
            if abs(diff) != 1:
                candidates.append(_constraint_person_subject_not_adjacent(names, subjects, a, s))
            if perm_p2d[a] != perm_s2d[s]:
                candidates.append(_constraint_person_not_same_as_subject(names, subjects, a, s))

    # 学科之间的先后与相隔
    for s1 in range(n):
        for s2 in range(n):
            if s1 == s2:
                continue
            if perm_s2d[s1] < perm_s2d[s2]:
                candidates.append(_constraint_subject_earlier(subjects, s1, s2))
            g = abs(perm_s2d[s1] - perm_s2d[s2])
            if g in (1,2,3):
                candidates.append(_constraint_subject_gap(subjects, s1, s2, g))

    # 某天同时排除某人和某学科
    for d in range(n):
        for a in range(n):
            for s in range(n):
                if perm_p2d[a] != d and perm_s2d[s] != d:
                    candidates.append(_constraint_day_not_person_and_subject(DAYS_FIXED, names, subjects, d, a, s))

    # 按文本去重
    uniq = {}
    uniq_list = []
    for (t, chk, kind) in candidates:
        if t not in uniq:
            uniq[t] = True
            uniq_list.append((t, chk, kind))
    random.shuffle(uniq_list)
    return uniq_list

def _format_answer_parts(names, subjects, days, perm_p2d, perm_s2d):
    by_day_people = [None]*len(days)
    for i, d in enumerate(perm_p2d):
        by_day_people[d] = names[i]
    part1 = '[' + ','.join(by_day_people) + ']'
    subj_order = sorted(range(len(subjects)), key=lambda i: subjects[i])
    pairs = []
    for idx in subj_order:
        pairs.append('(' + subjects[idx] + ',' + days[perm_s2d[idx]] + ')')
    part2 = '[' + ','.join(pairs) + ']'
    first_person = by_day_people[0]
    last_person = by_day_people[-1]
    part3 = '[' + first_person + ',' + last_person + ']'
    checksum = 0
    for rank, idx in enumerate(subj_order):
        checksum += (rank + 1) * (perm_s2d[idx] + 1)
    part4 = '[' + str(checksum) + ']'
    return [part1, part2, part3, part4]

def example_answer():
    # 示例仅用于题面格式说明，不包含引号
    # 示例不对应实际题目数据
    return '[A,B,C,D]====[(S1,Mon),(S2,Tue),(S3,Wed),(S4,Thu)]====[A,D]====[10]'

def _satisfy_minimal_variety(used):
    # 至少包含：1) 早于关系类；2) 距离或间隔类；3) 人与学科关联类
    g1 = used.get('rel_pp',0) + used.get('rel_ps',0) + used.get('rel_ss',0) >= 1
    g2 = used.get('dist',0) + used.get('gap_pp',0) + used.get('gap_ss',0) >= 1
    g3 = used.get('eq_link',0) + used.get('neq_link',0) >= 1
    return g1 and g2 and g3

def build_puzzle(names, days, subjects, difficulty):
    """
    构建谜题：
    - 隐藏解
    - 从候选线索库中抽取线索，逐步增加，直到唯一解
    - 唯一解达成后，如未满足多样性，则继续在不破坏唯一性的前提下补充
    返回：
    {
      'clues': [str,...],
      'answer_parts': [str,str,str,str],
      'meta': {...}
    }
    """
    n = len(names)
    limits, clue_range = _limits_by_difficulty(difficulty)
    min_clues, max_clues = clue_range

    group1 = {'rel_pp','rel_ps','rel_ss'}
    group2 = {'dist','gap_pp','gap_ss'}
    group3 = {'eq_link','neq_link'}

    for _attempt in range(200):
        perm_p2d, perm_s2d = _build_solution(n)
        candidates = _instantiate_clue_candidates(names, subjects, days, perm_p2d, perm_s2d)
        constraints = []
        texts = []
        used_kinds_count = {
            k: 0 for k in [
                'eq_link','neg_p','neg_s','rel_pp','rel_ss','dist',
                'gap_pp','adj_neg','rel_ps','between_pp','gap_ss',
                'neq_link','not_adj_pp','not_extreme_s','day_block'
            ]
        }
        unique_reached = False

        for (t, chk, kind) in candidates:
            # 类型上限控制
            if kind in limits and used_kinds_count.get(kind, 0) >= limits[kind]:
                continue
            trial_constraints = constraints + [(t, chk, kind)]
            sol_count = _count_solutions(n, trial_constraints)
            if sol_count == 0:
                continue

            if not unique_reached:
                # 接受该线索
                constraints = trial_constraints
                texts.append(t)
                used_kinds_count[kind] = used_kinds_count.get(kind, 0) + 1

                # 若已唯一且线索数量在范围下限以上，尝试收敛
                if sol_count == 1 and len(texts) >= min_clues:
                    unique_reached = True
                    # 若已满足多样性且数量不超上限，立即返回
                    if _satisfy_minimal_variety(used_kinds_count) and len(texts) <= max_clues:
                        ans_parts = _format_answer_parts(names, subjects, days, perm_p2d, perm_s2d)
                        return {
                            'clues': texts,
                            'answer_parts': ans_parts,
                            'meta': {
                                'solution': {
                                    'perm_p2d': perm_p2d,
                                    'perm_s2d': perm_s2d
                                },
                                'used_kinds': used_kinds_count
                            }
                        }
                    # 否则继续循环以追加保持唯一性的线索
            else:
                # 已达唯一解：仅在不破坏唯一解前提下，追加补充多样性所需线索
                if sol_count == 1 and len(texts) < max_clues:
                    sum_g1 = used_kinds_count.get('rel_pp',0) + used_kinds_count.get('rel_ps',0) + used_kinds_count.get('rel_ss',0)
                    sum_g2 = used_kinds_count.get('dist',0) + used_kinds_count.get('gap_pp',0) + used_kinds_count.get('gap_ss',0)
                    sum_g3 = used_kinds_count.get('eq_link',0) + used_kinds_count.get('neq_link',0)
                    need_g1 = (sum_g1 == 0)
                    need_g2 = (sum_g2 == 0)
                    need_g3 = (sum_g3 == 0)

                    accept = False
                    if need_g1 and kind in group1:
                        accept = True
                    if need_g2 and kind in group2:
                        accept = True
                    if need_g3 and kind in group3:
                        accept = True
                    # 可选：当三组均已满足而线索数低于上限时，可以适度加入中性线索
                    if accept:
                        constraints = trial_constraints
                        texts.append(t)
                        used_kinds_count[kind] = used_kinds_count.get(kind, 0) + 1
                        if _satisfy_minimal_variety(used_kinds_count):
                            ans_parts = _format_answer_parts(names, subjects, days, perm_p2d, perm_s2d)
                            return {
                                'clues': texts,
                                'answer_parts': ans_parts,
                                'meta': {
                                    'solution': {
                                        'perm_p2d': perm_p2d,
                                        'perm_s2d': perm_s2d
                                    },
                                    'used_kinds': used_kinds_count
                                }
                            }

        # 若未收敛到唯一解或多样性不满足，继续尝试不同隐藏解与候选顺序

    # 兜底：贪心收敛至唯一解并尽可能满足多样性
    perm_p2d, perm_s2d = _build_solution(n)
    ans_parts = _format_answer_parts(names, subjects, days, perm_p2d, perm_s2d)
    base_cands = _instantiate_clue_candidates(names, subjects, days, perm_p2d, perm_s2d)

    constraints = []
    texts = []
    used_kinds = {}
    # 第一步：达到唯一解
    for (t, chk, kind) in base_cands:
        trial = constraints + [(t, chk, kind)]
        sol_count = _count_solutions(n, trial)
        if sol_count == 0:
            continue
        constraints = trial
        texts.append(t)
        used_kinds[kind] = used_kinds.get(kind,0) + 1
        if sol_count == 1 and len(texts) >= 6:
            break

    # 第二步：在不破坏唯一性的前提下补充多样性
    if not _satisfy_minimal_variety(used_kinds):
        for (t, chk, kind) in base_cands:
            if t in texts:
                continue
            trial = constraints + [(t, chk, kind)]
            sol_count = _count_solutions(n, trial)
            if sol_count == 1:
                constraints = trial
                texts.append(t)
                used_kinds[kind] = used_kinds.get(kind,0) + 1
                if _satisfy_minimal_variety(used_kinds):
                    break

    return {
        'clues': texts[:10] if texts else ['已知部分线索可用 但构造回退触发'],
        'answer_parts': ans_parts,
        'meta': {
            'fallback': True
        }
    }

def answer_from_puzzle(puzzle):
    # 返回标准答案字符串，四段用====连接
    return '===='.join(puzzle['answer_parts'])