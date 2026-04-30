# logic_13_18.py
# 自定义操作函数文件：用于在直算模式下完成复杂一致性判定、随机生成与答案格式化
from typing import List, Tuple, Dict, Any
from random import choice, random, randint, sample
from itertools import combinations
from z3 import Solver, Bool, Not, And, Or, Xor, Implies, sat, unsat

def _build_rule_exprs(p, Hp, Hnotp, Ap, Bp, Cp, Dp, Ep, Fp, Gp):
    """
    返回扩展规则池映射：编号->Z3布尔公式
    """
    return {
        1: Implies(Hp, p),             # Hp -> p
        2: Implies(Hnotp, Not(p)),     # Hnotp -> ¬p
        3: Implies(Ap, Hp),            # Ap -> Hp
        4: Not(And(Hp, Hnotp)),        # ¬(Hp ∧ Hnotp)
        5: Implies(Bp, Hnotp),         # Bp -> Hnotp
        6: Implies(Cp, Not(Hp)),       # Cp -> ¬Hp
        7: Implies(Dp, p),             # Dp -> p
        8: Xor(Hp, Hnotp),             # 恰有一个为真
        9: Implies(Ep, Ap),            # Ep -> Ap
        10: Implies(Fp, Bp),           # Fp -> Bp
        11: Implies(Gp, Cp),           # Gp -> Cp
        12: Implies(Hp, Not(Gp)),      # Hp -> ¬Gp
        13: Implies(Hnotp, Not(Dp)),   # Hnotp -> ¬Dp
        14: Implies(Ap, Not(Cp)),      # Ap -> ¬Cp
    }

def _assert_facts(s: Solver,
                  fact_Ap_true: bool, fact_Bp_true: bool, fact_Cp_true: bool, fact_Dp_true: bool,
                  fact_Ep_true: bool, fact_Fp_true: bool, fact_Gp_true: bool,
                  fact_Hnotp_true: bool, fact_notHp_true: bool, fact_p_true: bool,
                  Ap, Bp, Cp, Dp, Ep, Fp, Gp, Hnotp, Hp, p):
    """
    将事实加入求解器，带可追踪标签，以便核分析。仅规则编号作为答案的一部分，事实不计入答案编号。
    """
    if fact_Ap_true:
        s.assert_and_track(Ap == True, Bool('F_Ap'))
    if fact_Bp_true:
        s.assert_and_track(Bp == True, Bool('F_Bp'))
    if fact_Cp_true:
        s.assert_and_track(Cp == True, Bool('F_Cp'))
    if fact_Dp_true:
        s.assert_and_track(Dp == True, Bool('F_Dp'))
    if fact_Ep_true:
        s.assert_and_track(Ep == True, Bool('F_Ep'))
    if fact_Fp_true:
        s.assert_and_track(Fp == True, Bool('F_Fp'))
    if fact_Gp_true:
        s.assert_and_track(Gp == True, Bool('F_Gp'))
    if fact_Hnotp_true:
        s.assert_and_track(Hnotp == True, Bool('F_Hnotp'))
    if fact_notHp_true:
        s.assert_and_track(Hp == False, Bool('F_notHp'))
    if fact_p_true:
        s.assert_and_track(p == True, Bool('F_p'))

def _is_unsat_with_rules(rule_ids_subset: List[int],
                         rule_exprs: Dict[int, Any],
                         facts: Dict[str, bool]) -> bool:
    """
    给定规则子集与事实，判断是否不可满足。
    """
    p = Bool('p'); Hp = Bool('Hp'); Hnotp = Bool('Hnotp')
    Ap = Bool('Ap'); Bp = Bool('Bp'); Cp = Bool('Cp'); Dp = Bool('Dp')
    Ep = Bool('Ep'); Fp = Bool('Fp'); Gp = Bool('Gp')

    s = Solver()
    _assert_facts(s,
                  facts['fact_Ap_true'], facts['fact_Bp_true'], facts['fact_Cp_true'], facts['fact_Dp_true'],
                  facts['fact_Ep_true'], facts['fact_Fp_true'], facts['fact_Gp_true'],
                  facts['fact_Hnotp_true'], facts['fact_notHp_true'], facts['fact_p_true'],
                  Ap, Bp, Cp, Dp, Ep, Fp, Gp, Hnotp, Hp, p)
    for rid in rule_ids_subset:
        s.assert_and_track(rule_exprs[rid], Bool(f'R{rid}'))
    return s.check() == unsat

def _all_min_unsat_cores(active_rule_ids: List[int],
                         facts: Dict[str, bool]) -> List[List[int]]:
    """
    穷举所有最小不可满足核（仅对 4~6 条规则的规模，成本可控）。
    返回按升序排列的规则编号列表组成的列表。
    """
    p = Bool('p'); Hp = Bool('Hp'); Hnotp = Bool('Hnotp')
    Ap = Bool('Ap'); Bp = Bool('Bp'); Cp = Bool('Cp'); Dp = Bool('Dp')
    Ep = Bool('Ep'); Fp = Bool('Fp'); Gp = Bool('Gp')
    rule_exprs = _build_rule_exprs(p, Hp, Hnotp, Ap, Bp, Cp, Dp, Ep, Fp, Gp)

    unsat_sets = []
    n = len(active_rule_ids)
    # 先按规模从小到大枚举，便于后续做最小性判定
    for r in range(1, n + 1):
        for comb in combinations(active_rule_ids, r):
            subset = list(comb)
            if _is_unsat_with_rules(subset, rule_exprs, facts):
                unsat_sets.append(sorted(subset))

    # 过滤出真正的最小核：没有任何真子集仍然是不可满足
    min_cores = []
    for S in unsat_sets:
        is_minimal = True
        for r in range(1, len(S)):
            for sub in combinations(S, r):
                if list(sub) in unsat_sets:
                    is_minimal = False
                    break
            if not is_minimal:
                break
        if is_minimal and (S not in min_cores):
            min_cores.append(S)

    min_cores.sort()
    return min_cores

def check_consistency(active_rule_ids: List[int],
                      fact_Ap_true: bool,
                      fact_Bp_true: bool,
                      fact_Cp_true: bool,
                      fact_Dp_true: bool,
                      fact_Ep_true: bool,
                      fact_Fp_true: bool,
                      fact_Gp_true: bool,
                      fact_Hnotp_true: bool,
                      fact_notHp_true: bool,
                      fact_p_true: bool) -> Tuple[bool, List[int]]:
    """
    基于所选规则与给定事实进行一致性判定。
    若一致，返回 (True, [])。
    若不一致，返回 (False, unique_core)：
      - unique_core 为按升序排列的唯一最小不可满足核的规则编号列表。
      - 若存在多个最小核，返回字典序最小的一个（生成阶段会筛除多核情形）。
    """
    p = Bool('p'); Hp = Bool('Hp'); Hnotp = Bool('Hnotp')
    Ap = Bool('Ap'); Bp = Bool('Bp'); Cp = Bool('Cp'); Dp = Bool('Dp')
    Ep = Bool('Ep'); Fp = Bool('Fp'); Gp = Bool('Gp')

    s = Solver()
    _assert_facts(s,
                  fact_Ap_true, fact_Bp_true, fact_Cp_true, fact_Dp_true,
                  fact_Ep_true, fact_Fp_true, fact_Gp_true,
                  fact_Hnotp_true, fact_notHp_true, fact_p_true,
                  Ap, Bp, Cp, Dp, Ep, Fp, Gp, Hnotp, Hp, p)

    rule_exprs = _build_rule_exprs(p, Hp, Hnotp, Ap, Bp, Cp, Dp, Ep, Fp, Gp)
    for rid in active_rule_ids:
        s.assert_and_track(rule_exprs[rid], Bool(f'R{rid}'))

    res = s.check()
    if res == sat:
        return True, []

    if res == unsat:
        facts = {
            'fact_Ap_true': fact_Ap_true, 'fact_Bp_true': fact_Bp_true, 'fact_Cp_true': fact_Cp_true, 'fact_Dp_true': fact_Dp_true,
            'fact_Ep_true': fact_Ep_true, 'fact_Fp_true': fact_Fp_true, 'fact_Gp_true': fact_Gp_true,
            'fact_Hnotp_true': fact_Hnotp_true, 'fact_notHp_true': fact_notHp_true, 'fact_p_true': fact_p_true
        }
        min_cores = _all_min_unsat_cores(active_rule_ids, facts)
        if len(min_cores) >= 1:
            return False, min_cores[0]
        else:
            return False, []
    return False, []

def _pick_rule_text(rid: int, labels: Dict[str, str]) -> str:
    """
    为每条规则选择自然语言描述文本（含编号），保持通俗易懂且逻辑一致。
    """
    p = labels['p']; Hp = labels['Hp']; Hnotp = labels['Hnotp']
    Ap = labels['Ap']; Bp = labels['Bp']; Cp = labels['Cp']; Dp = labels['Dp']
    Ep = labels['Ep']; Fp = labels['Fp']; Gp = labels['Gp']; notHp = labels['notHp']

    templates = {
        1: [f'规则1 若知道{Hp} 则 {p} 为真', f'规则1 {Hp} 推出 {p}'],
        2: [f'规则2 若知道{Hnotp} 则 {p} 为假', f'规则2 {Hnotp} 推出 非{p}'],
        3: [f'规则3 {Ap} 推出 {Hp}', f'规则3 若 {Ap} 为真 则 {Hp} 为真'],
        4: [f'规则4 不能同时知道{Hp}与{Hnotp}', f'规则4 {Hp}与{Hnotp} 至多其一为真'],
        5: [f'规则5 {Bp} 推出 {Hnotp}', f'规则5 若 {Bp} 为真 则 {Hnotp} 为真'],
        6: [f'规则6 {Cp} 推出 {notHp}', f'规则6 若 {Cp} 为真 则 {Hp} 为假'],
        7: [f'规则7 {Dp} 推出 {p}', f'规则7 若 {Dp} 为真 则 {p} 为真'],
        8: [f'规则8 {Hp}与{Hnotp} 恰有一个为真', f'规则8 {Hp}与{Hnotp} 不能同真也不能同假'],
        9: [f'规则9 {Ep} 推出 {Ap}', f'规则9 若 {Ep} 为真 则 {Ap} 为真'],
        10:[f'规则10 {Fp} 推出 {Bp}', f'规则10 若 {Fp} 为真 则 {Bp} 为真'],
        11:[f'规则11 {Gp} 推出 {Cp}', f'规则11 若 {Gp} 为真 则 {Cp} 为真'],
        12:[f'规则12 若 {Hp} 为真 则 {Gp} 为假', f'规则12 {Hp} 推出 非{Gp}'],
        13:[f'规则13 若 {Hnotp} 为真 则 {Dp} 为假', f'规则13 {Hnotp} 推出 非{Dp}'],
        14:[f'规则14 {Ap} 推出 非{Cp}', f'规则14 若 {Ap} 为真 则 {Cp} 为假'],
    }
    choices = templates.get(rid, [f'规则{rid} 未定义'])
    return choice(choices)

def _score_complexity(active_rule_ids: List[int], facts: Dict[str, bool]) -> int:
    """
    难度评分启发：规则越多、事实越多，复杂度越高；并适度奖励更深链条可能性。
    """
    fact_count = sum(int(v) for v in facts.values())
    depth_hint = 0
    if 9 in active_rule_ids and 3 in active_rule_ids and 1 in active_rule_ids and facts.get('fact_Ep_true', False):
        depth_hint += 10
    if 10 in active_rule_ids and 5 in active_rule_ids and 2 in active_rule_ids and facts.get('fact_Fp_true', False):
        depth_hint += 10
    if 11 in active_rule_ids and 6 in active_rule_ids and facts.get('fact_Gp_true', False):
        depth_hint += 8
    base = len(active_rule_ids) * 12 + fact_count * 6
    return base + depth_hint

def gen_config() -> Dict[str, Any]:
    """
    高参数化样本生成器：
    - 随机选择基础命题字母 base ∈ {p,q,r,s,t,u,v}
    - 随机激活 4~6 条规则（从 14 条规则池中抽取）
    - 随机选择事实集合
    质量控制：
      * 一致类：必须存在三步以上链式推理（如 Ep -> Ap -> Hp -> p 或 Fp -> Bp -> Hnotp -> 非p），且整体可满足
      * 不一致类：必须为不可满足，且“最小不可满足核”唯一且核大小≥2
    返回：
      {
        'active_rule_ids': List[int],
        'labels': {...},
        'rule_texts': Dict[int,str],
        'complexity_score': int,
        以及各事实布尔开关
      }
    """
    letters = ['p', 'q', 'r', 's', 't', 'u', 'v']
    base = choice(letters)
    labels = {
        'base': base,
        'p': base,
        'Hp': 'H' + base,
        'Hnotp': 'H非' + base,
        'Ap': 'A' + base,
        'Bp': 'B' + base,
        'Cp': 'C' + base,
        'Dp': 'D' + base,
        'Ep': 'E' + base,
        'Fp': 'F' + base,
        'Gp': 'G' + base,
        'notHp': '非H' + base
    }

    rule_pool = list(range(1, 15))  # 1..14

    def random_rules() -> List[int]:
        k = randint(4, 6)  # 下限提高到4，增强逻辑深度
        return sorted(sample(rule_pool, k))

    def random_facts(target_inconsistent: bool) -> Dict[str, bool]:
        # 控制事实密度：偏向通过 E/F/G 触发更长链，直接给 Ap/Bp/Cp 的概率相对较低
        pa = random() < (0.45 if not target_inconsistent else 0.5)   # Ap
        pb = random() < (0.35 if not target_inconsistent else 0.5)   # Bp
        pc = random() < 0.3                                          # Cp
        pd = random() < (0.35 if not target_inconsistent else 0.5)   # Dp
        pe = random() < (0.55 if not target_inconsistent else 0.6)   # Ep
        pf = random() < (0.5 if not target_inconsistent else 0.6)    # Fp
        pg = random() < 0.45                                         # Gp
        phn = random() < 0.25                                        # Hnotp
        pnh = random() < 0.2                                         # notHp
        pp  = random() < 0.15                                        # p
        return {
            'fact_Ap_true': pa, 'fact_Bp_true': pb, 'fact_Cp_true': pc, 'fact_Dp_true': pd,
            'fact_Ep_true': pe, 'fact_Fp_true': pf, 'fact_Gp_true': pg,
            'fact_Hnotp_true': phn, 'fact_notHp_true': pnh, 'fact_p_true': pp
        }

    # 多次尝试采样直到满足质量要求
    for _ in range(500):
        target_inconsistent = (random() < 0.5)
        active_rule_ids = random_rules()
        facts = random_facts(target_inconsistent)

        p = Bool('p'); Hp = Bool('Hp'); Hnotp = Bool('Hnotp')
        Ap = Bool('Ap'); Bp = Bool('Bp'); Cp = Bool('Cp'); Dp = Bool('Dp')
        Ep = Bool('Ep'); Fp = Bool('Fp'); Gp = Bool('Gp')
        rule_exprs = _build_rule_exprs(p, Hp, Hnotp, Ap, Bp, Cp, Dp, Ep, Fp, Gp)

        s = Solver()
        _assert_facts(s,
                      facts['fact_Ap_true'], facts['fact_Bp_true'], facts['fact_Cp_true'], facts['fact_Dp_true'],
                      facts['fact_Ep_true'], facts['fact_Fp_true'], facts['fact_Gp_true'],
                      facts['fact_Hnotp_true'], facts['fact_notHp_true'], facts['fact_p_true'],
                      Ap, Bp, Cp, Dp, Ep, Fp, Gp, Hnotp, Hp, p)
        for rid in active_rule_ids:
            s.assert_and_track(rule_exprs[rid], Bool(f'R{rid}'))
        res = s.check()

        if not target_inconsistent:
            # 一致类：可满足，且存在≥3步链式推理到 p 或 ¬p 的迹象
            chain_p = (9 in active_rule_ids and 3 in active_rule_ids and 1 in active_rule_ids and facts['fact_Ep_true'])
            chain_not_p = (10 in active_rule_ids and 5 in active_rule_ids and 2 in active_rule_ids and facts['fact_Fp_true'])
            chain_side = (11 in active_rule_ids and 6 in active_rule_ids and facts['fact_Gp_true'])
            if res == sat and (chain_p or chain_not_p or (chain_side and (1 in active_rule_ids or 2 in active_rule_ids))):
                rule_texts = {rid: _pick_rule_text(rid, labels) for rid in rule_pool}
                score = _score_complexity(active_rule_ids, facts)
                return {
                    'active_rule_ids': active_rule_ids,
                    'labels': labels,
                    'rule_texts': rule_texts,
                    'complexity_score': score,
                    **facts
                }
        else:
            # 不一致类：不可满足，且最小不可满足核唯一、核大小≥2
            if res == unsat:
                min_cores = _all_min_unsat_cores(active_rule_ids, facts)
                if len(min_cores) == 1 and len(min_cores[0]) >= 2:
                    rule_texts = {rid: _pick_rule_text(rid, labels) for rid in rule_pool}
                    score = _score_complexity(active_rule_ids, facts) + 20
                    return {
                        'active_rule_ids': active_rule_ids,
                        'labels': labels,
                        'rule_texts': rule_texts,
                        'complexity_score': score,
                        **facts
                    }

    # 兜底：稳定的不一致样本，确保唯一核且多规则参与
    active_rule_ids = [1, 3, 4, 6, 9, 11]
    facts = {
        'fact_Ap_true': False, 'fact_Bp_true': False, 'fact_Cp_true': True, 'fact_Dp_true': False,
        'fact_Ep_true': True, 'fact_Fp_true': False, 'fact_Gp_true': True,
        'fact_Hnotp_true': False, 'fact_notHp_true': False, 'fact_p_true': False
    }
    rule_texts = {rid: _pick_rule_text(rid, labels) for rid in rule_pool}
    score = _score_complexity(active_rule_ids, facts) + 20
    return {
        'active_rule_ids': active_rule_ids,
        'labels': labels,
        'rule_texts': rule_texts,
        'complexity_score': score,
        **facts
    }

def format_answer(result) -> str:
    """
    将一致性判定结果格式化为固定答案格式：
    - 一致: [[Y;]]
    - 不一致: [[N;编号用逗号分隔]]
    """
    is_consistent, conflict_rule_ids = result
    label = 'Y' if is_consistent else 'N'
    nums = ','.join(str(i) for i in conflict_rule_ids) if (not is_consistent and conflict_rule_ids) else ''
    return f'[[{label};{nums}]]'