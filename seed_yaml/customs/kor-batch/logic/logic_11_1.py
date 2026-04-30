# logic_11_5.py
import random
from typing import List, Tuple, Dict, Set

# ----------------------------
# Utility: bracketize a simple symbol name (kept for compatibility)
# ----------------------------
def bracketize(sym_name: str) -> str:
    """
    Return a very simple bracketized negation-of-contradiction example for a given symbol name.
    Primarily kept for compatibility; not used for main answer generation.
    """
    if sym_name and isinstance(sym_name, str):
        return f"[[¬({sym_name} ∧ ¬{sym_name})]]"
    return "[[¬(p ∧ ¬p)]]"


# ----------------------------
# Internal helpers for instance generation
# ----------------------------

MEANING_POOL = [
    "量子传感器失灵", "备用模块上线", "温度超标", "冷却阀开启", "电源重启",
    "网络断连", "自检通过", "报警触发", "舱门锁闭", "风扇启动",
    "压力升高", "信号丢失", "电压恢复", "熔断器熔断", "电池电量低",
    "数据包延迟", "舵机卡滞", "阈值校准完成", "主控进入保护模式", "防火墙规则更新",
    "姿态控制切换", "备用电源接管", "热管理策略调整", "传感器漂移补偿",
    "链路带宽下降", "任务队列清空", "指令缓存刷新", "调度优先级提升",
    "故障标记解除", "安全模式退出", "日志归档完成", "校准序列执行",
    "冗余通道启用", "主通道回退", "冷却泵停机", "阈值重新下发",
    "负载均衡调整", "实时监测开启", "灾备切换完成", "数据完整性校验通过"
]

# Primitive rule codes supported:
#   'AT_LEAST_ONE'  -> p or q
#   'NOT_BOTH'      -> not (p and q)
#   'P_IMP_Q'       -> (not p) or q
#   'Q_IMP_P'       -> (not q) or p
#   'NOT_Q'         -> not q
#   'P_TRUE'        -> p
#   'NOT_P'         -> not p
#   'Q_TRUE'        -> q

def _sent_at_least_one(p_txt: str, q_txt: str) -> str:
    patterns = [
        f"至少发生{p_txt}或{q_txt}",
        f"二者至少其一发生即{p_txt}或{q_txt}成立",
        f"不允许二者同时为假因此{p_txt}或{q_txt}至少一个为真"
    ]
    return random.choice(patterns)

def _sent_not_both(p_txt: str, q_txt: str) -> str:
    patterns = [
        f"不可能同时出现{p_txt}与{q_txt}",
        f"二者不能同时为真",
        f"{p_txt}与{q_txt}不可同时发生"
    ]
    return random.choice(patterns)

def _sent_if_then(a_txt: str, b_txt: str) -> str:
    patterns = [
        f"如果{a_txt}则{b_txt}",
        f"一旦{a_txt}发生则{b_txt}必然发生",
        f"{a_txt}发生是{b_txt}发生的充分条件"
    ]
    return random.choice(patterns)

def _sent_not(x_txt: str) -> str:
    patterns = [
        f"{x_txt}不发生",
        f"{x_txt}为假",
        f"不会发生{x_txt}"
    ]
    return random.choice(patterns)

def _sent_true(x_txt: str) -> str:
    patterns = [
        f"{x_txt}发生",
        f"{x_txt}为真",
        f"可以确定{x_txt}发生"
    ]
    return random.choice(patterns)

def _rule_text(rule_code: str, p_txt: str, q_txt: str) -> str:
    if rule_code == "AT_LEAST_ONE":
        return _sent_at_least_one(p_txt, q_txt)
    if rule_code == "NOT_BOTH":
        return _sent_not_both(p_txt, q_txt)
    if rule_code == "P_IMP_Q":
        return _sent_if_then(p_txt, q_txt)
    if rule_code == "Q_IMP_P":
        return _sent_if_then(q_txt, p_txt)
    if rule_code == "NOT_Q":
        return _sent_not(q_txt)
    if rule_code == "NOT_P":
        return _sent_not(p_txt)
    if rule_code == "P_TRUE":
        return _sent_true(p_txt)
    if rule_code == "Q_TRUE":
        return _sent_true(q_txt)
    raise ValueError(f"Unsupported rule_code for text: {rule_code}")

# Truth-model utilities for two variables (p, q)
def _eval_rule(rule_type: str, p: bool, q: bool) -> bool:
    if rule_type == "AT_LEAST_ONE":
        return p or q
    if rule_type == "NOT_BOTH":
        return not (p and q)
    if rule_type == "P_IMP_Q":
        return (not p) or q
    if rule_type == "Q_IMP_P":
        return (not q) or p
    if rule_type == "NOT_Q":
        return not q
    if rule_type == "P_TRUE":
        return p
    if rule_type == "NOT_P":
        return not p
    if rule_type == "Q_TRUE":
        return q
    raise ValueError(f"Unsupported rule_type: {rule_type}")

def _models_from_codes(rule_codes: List[str]) -> Set[Tuple[bool, bool]]:
    models = set()
    for p in [False, True]:
        for q in [False, True]:
            if all(_eval_rule(code, p, q) for code in rule_codes):
                models.add((p, q))
    return models

def _models_from_rules(rule_codes: List[str]) -> Set[Tuple[bool, bool]]:
    return _models_from_codes(rule_codes)

def _canonical_from_models(models: Set[Tuple[bool, bool]]) -> str:
    """
    Map the set of satisfying models to a canonical formula in terms of p and q.
    Recognized canonical targets (content WITHOUT the outer [[ ]]):
      'p', 'q', '¬p', '¬q', 'p ∧ q', 'p ∨ q',
      'p ⊕ q', 'p → q', 'q → p', 'p ↔ q',
      '¬p ∧ ¬q', 'p ∧ ¬q', '¬p ∧ q'
    """
    P = {(True, False), (True, True)}
    Q = {(False, True), (True, True)}
    NOT_P = {(False, False), (False, True)}
    NOT_Q = {(True, False), (False, False)}
    AND = {(True, True)}
    OR = {(True, False), (False, True), (True, True)}
    XOR = {(True, False), (False, True)}
    IFF = {(True, True), (False, False)}
    IMP_PQ = {(False, False), (False, True), (True, True)}   # ¬p ∨ q
    IMP_QP = {(False, False), (True, False), (True, True)}   # ¬q ∨ p
    NORALL = {(False, False)}  # ¬p ∧ ¬q
    P_AND_NOT_Q = {(True, False)}
    NOT_P_AND_Q = {(False, True)}

    if models == P:
        return "p"
    if models == Q:
        return "q"
    if models == NOT_P:
        return "¬p"
    if models == NOT_Q:
        return "¬q"
    if models == AND:
        return "p ∧ q"
    if models == OR:
        return "p ∨ q"
    if models == XOR:
        return "p ⊕ q"
    if models == IFF:
        return "p ↔ q"
    if models == IMP_PQ:
        return "p → q"
    if models == IMP_QP:
        return "q → p"
    if models == NORALL:
        return "¬p ∧ ¬q"
    if models == P_AND_NOT_Q:
        return "p ∧ ¬q"
    if models == NOT_P_AND_Q:
        return "¬p ∧ q"
    return ""

def _bracketize_formula(content: str) -> str:
    return f"[[{content}]]"

def _add_redundant_rule(expected: str, p_desc: str, q_desc: str, rules_text: List[str], rule_codes: List[str]) -> None:
    """
    Optionally add a redundant rule that does not change the target models for the given 'expected'.
    """
    safe_map = {
        "p ∧ q": ["AT_LEAST_ONE", "Q_TRUE"],
        "¬p ∧ ¬q": ["NOT_BOTH", "Q_IMP_P"],
        "p": ["AT_LEAST_ONE"],
        "q": ["AT_LEAST_ONE"],
        "¬p": ["NOT_BOTH"],
        "¬q": ["NOT_BOTH"],
        "p ∧ ¬q": ["AT_LEAST_ONE"],
        "¬p ∧ q": ["AT_LEAST_ONE"],
        "p ⊕ q": [],
        "p ↔ q": [],
        "p ∨ q": []
    }
    pool = safe_map.get(expected, [])
    if not pool:
        return
    if random.random() < 0.6:
        code = random.choice(pool)
        rules_text.append(_rule_text(code, p_desc, q_desc))
        rule_codes.append(code)

# ----------------------------
# Meta-aggregators
# ----------------------------
def _aggregate_truths(values: Tuple[bool, bool, bool], agg_type: str) -> bool:
    t = sum(1 for v in values if v)
    if agg_type == "AT_LEAST_TWO_TRUE":
        return t >= 2
    if agg_type == "EXACTLY_TWO_TRUE":
        return t == 2
    if agg_type == "EXACTLY_ONE_TRUE":
        return t == 1
    raise ValueError(f"Unsupported agg_type: {agg_type}")

def _meta_text(agg_type: str) -> str:
    if agg_type == "AT_LEAST_TWO_TRUE":
        return "上述三条叙述中至少两条为真"
    if agg_type == "EXACTLY_TWO_TRUE":
        return "上述三条叙述中恰有两条为真"
    if agg_type == "EXACTLY_ONE_TRUE":
        return "上述三条叙述中恰有一条为真"
    return "上述叙述满足特定真值计数约束"

def _evaluate_with_meta(line_codes: List[str], agg_type: str, extra_codes: List[str]) -> Set[Tuple[bool, bool]]:
    models = set()
    for p in [False, True]:
        for q in [False, True]:
            # Evaluate base three lines
            vals = tuple(_eval_rule(code, p, q) for code in line_codes)
            if not _aggregate_truths(vals, agg_type):
                continue
            # Evaluate extra direct rules
            if not all(_eval_rule(code, p, q) for code in extra_codes):
                continue
            models.add((p, q))
    return models

# ----------------------------
# Strongest uniqueness checking
# ----------------------------
def _candidate_dictionary() -> Dict[str, Set[Tuple[bool, bool]]]:
    # Build canonical model sets for all candidates we accept
    base = {
        "p": {(True, False), (True, True)},
        "q": {(False, True), (True, True)},
        "¬p": {(False, False), (False, True)},
        "¬q": {(True, False), (False, False)},
        "p ∧ q": {(True, True)},
        "p ∨ q": {(True, False), (False, True), (True, True)},
        "p ⊕ q": {(True, False), (False, True)},
        "p → q": {(False, False), (False, True), (True, True)},
        "q → p": {(False, False), (True, False), (True, True)},
        "p ↔ q": {(True, True), (False, False)},
        "¬p ∧ ¬q": {(False, False)},
        "p ∧ ¬q": {(True, False)},
        "¬p ∧ q": {(False, True)}
    }
    return base

def _ensure_unique_strongest(models: Set[Tuple[bool, bool]]) -> Tuple[bool, str]:
    """
    Ensure there is a unique strongest canonical formula entailed by the rules.
    Strongest = minimal (by set inclusion) canonical superset of 'models'.
    We also require that the minimal superset equals 'models' itself and is unique.
    """
    cand_dict = _candidate_dictionary()
    # All candidates whose model set includes 'models'
    superset = {k: v for k, v in cand_dict.items() if models.issubset(v)}
    if not superset:
        return False, ""
    # Find those with minimal cardinality
    min_size = min(len(v) for v in superset.values())
    strongest = [k for k, v in superset.items() if len(v) == min_size]
    # Require uniqueness and exact match of models
    exact = [k for k in strongest if cand_dict[k] == models]
    if len(exact) == 1:
        return True, exact[0]
    return False, ""

# ----------------------------
# Public generator
# ----------------------------
def gen_logic_instance() -> Dict:
    """
    Generate a single instance with:
      - two proposition meanings mapped to p and q
      - 多层自然语言规则：含三条基础叙述加一个真值计数元约束 可叠加一条安全冗余规则
      - 一个唯一且与题面一致的最强单一结论
      - 以 [[ ]] 包裹的标准答案字符串
    """
    # Choose two distinct meanings
    p_desc = random.choice(MEANING_POOL)
    q_desc = random.choice([x for x in MEANING_POOL if x != p_desc])

    # Two channels to build rules:
    #   1) Classic schemes (backward compatible)
    #   2) Meta-aggregator schemes (3 statements + truth-count constraint) with optional extra rule
    use_meta = random.random() < 0.7  # favor meta schemes for higher complexity

    rules_text: List[str] = []
    models: Set[Tuple[bool, bool]] = set()
    expected = ""
    rule_codes: List[str] = []  # for classic or extra rules

    if use_meta:
        # Select three distinct base statements
        base_pool = ["AT_LEAST_ONE", "NOT_BOTH", "P_IMP_Q", "Q_IMP_P", "NOT_Q", "NOT_P", "P_TRUE", "Q_TRUE"]
        line_codes = random.sample(base_pool, 3)
        agg_type = random.choice(["AT_LEAST_TWO_TRUE", "EXACTLY_TWO_TRUE", "EXACTLY_ONE_TRUE"])
        # With probability add one extra direct rule
        extra_codes = []
        if random.random() < 0.6:
            extra_codes = [random.choice(base_pool)]
        # Compose natural language rules
        # Three lines
        for code in line_codes:
            rules_text.append(_rule_text(code, p_desc, q_desc))
        # Meta aggregator explanation
        rules_text.append(_meta_text(agg_type))
        # Extra rule text if present
        for code in extra_codes:
            rules_text.append(_rule_text(code, p_desc, q_desc))
        # Compute models
        models = _evaluate_with_meta(line_codes, agg_type, extra_codes)
        # If models empty, regenerate
        if not models:
            return gen_logic_instance()
        # Determine canonical and verify uniqueness
        ok, strongest = _ensure_unique_strongest(models)
        if not ok:
            return gen_logic_instance()
        expected = strongest
        # No need to remember specific primitive codes; optional redundant rule added later using expected

    else:
        # Classic schemes retained with multi-step flavor
        schemes = [
            "XOR_BASE",                       # p ⊕ q
            "BICOND_BASE",                    # p ↔ q
            "AND_FROM_P_AND_IMP",             # p ∧ q
            "NOR_FROM_IMP_AND_NOTQ",          # ¬p ∧ ¬q
            "P_AND_NOT_BOTH",                 # p ∧ ¬q
            "Q_AND_NOT_BOTH",                 # ¬p ∧ q
            "P_ONLY",                         # p
            "Q_ONLY",                         # q
            "NOTP_ONLY",                      # ¬p
            "NOTQ_ONLY",                      # ¬q
        ]
        scheme = random.choice(schemes)

        if scheme == "XOR_BASE":
            rules_text.append(_sent_at_least_one(p_desc, q_desc))
            rules_text.append(_sent_not_both(p_desc, q_desc))
            rule_codes.extend(["AT_LEAST_ONE", "NOT_BOTH"])
            expected = "p ⊕ q"

        elif scheme == "BICOND_BASE":
            rules_text.append(_sent_if_then(p_desc, q_desc))
            rules_text.append(_sent_if_then(q_desc, p_desc))
            rule_codes.extend(["P_IMP_Q", "Q_IMP_P"])
            expected = "p ↔ q"

        elif scheme == "AND_FROM_P_AND_IMP":
            rules_text.append(_sent_true(p_desc))
            rules_text.append(_sent_if_then(p_desc, q_desc))
            rule_codes.extend(["P_TRUE", "P_IMP_Q"])
            expected = "p ∧ q"

        elif scheme == "NOR_FROM_IMP_AND_NOTQ":
            rules_text.append(_sent_if_then(p_desc, q_desc))
            rules_text.append(_sent_not(q_desc))
            rule_codes.extend(["P_IMP_Q", "NOT_Q"])
            expected = "¬p ∧ ¬q"

        elif scheme == "P_AND_NOT_BOTH":
            rules_text.append(_sent_true(p_desc))
            rules_text.append(_sent_not_both(p_desc, q_desc))
            rule_codes.extend(["P_TRUE", "NOT_BOTH"])
            expected = "p ∧ ¬q"

        elif scheme == "Q_AND_NOT_BOTH":
            rules_text.append(_sent_true(q_desc))
            rules_text.append(_sent_not_both(p_desc, q_desc))
            rule_codes.extend(["Q_TRUE", "NOT_BOTH"])
            expected = "¬p ∧ q"

        elif scheme == "P_ONLY":
            rules_text.append(_sent_true(p_desc))
            rules_text.append(_sent_if_then(q_desc, p_desc))
            rule_codes.extend(["P_TRUE", "Q_IMP_P"])
            expected = "p"

        elif scheme == "Q_ONLY":
            rules_text.append(_sent_true(q_desc))
            rules_text.append(_sent_if_then(p_desc, q_desc))
            rule_codes.extend(["Q_TRUE", "P_IMP_Q"])
            expected = "q"

        elif scheme == "NOTP_ONLY":
            rules_text.append(_sent_not(p_desc))
            rules_text.append(_sent_if_then(p_desc, q_desc))
            rule_codes.extend(["NOT_P", "P_IMP_Q"])
            expected = "¬p"

        elif scheme == "NOTQ_ONLY":
            rules_text.append(_sent_not(q_desc))
            rules_text.append(_sent_if_then(q_desc, p_desc))
            rule_codes.extend(["NOT_Q", "Q_IMP_P"])
            expected = "¬q"

        else:
            rules_text.append(_sent_not_both(p_desc, q_desc))
            rules_text.append(_sent_at_least_one(p_desc, q_desc))
            rule_codes.extend(["NOT_BOTH", "AT_LEAST_ONE"])
            expected = "p ⊕ q"

        models = _models_from_rules(rule_codes)
        canonical = _canonical_from_models(models)
        if canonical != expected or canonical == "":
            return gen_logic_instance()
        ok, strongest = _ensure_unique_strongest(models)
        if not ok or strongest != expected:
            return gen_logic_instance()

    # Optionally add a safe redundant rule to enrich multi-step feel
    _add_redundant_rule(expected, p_desc, q_desc, rules_text, rule_codes)

    # Verify again that models still yield the same strongest target if we added a redundant rule
    # For classic path 'models' already computed; for meta path, recompute if we appended any rule_codes
    if rule_codes:
        new_models = _models_from_rules(rule_codes)
        if new_models:
            ok2, strongest2 = _ensure_unique_strongest(new_models)
            if not ok2 or strongest2 != expected:
                # If redundancy broke uniqueness (should not), fallback regenerate
                return gen_logic_instance()

    answer = _bracketize_formula(expected)

    return {
        "p_desc": p_desc,
        "q_desc": q_desc,
        "rules": rules_text,
        "answer": answer
    }