# logic_1_23.py
# -*- coding: utf-8 -*-
import random
import time
from typing import List, Dict, Tuple, Any

# ----------------------------
# Utility: proposition name generator
# ----------------------------
def gen_props(n: int) -> List[str]:
    return [f"p{i}" for i in range(1, n + 1)]

# ----------------------------
# Helpers for text rendering
# ----------------------------
def props_text(props: List[str]) -> str:
    return '、'.join(props)

def _style_line_prefix(i: int, style: int) -> str:
    if style == 2:
        return f"- 规则{i} "
    if style == 3:
        return f"• 规则{i} "
    return f"（{i}）"

def symbolization_guide(style: int = 1) -> str:
    # 零空格规范与核心对照，仅保留必要映射示例
    base_lines = [
        "【符号化规则】",
        "一 原子命题写作 pi 例如 p1 p2",
        "二 仅可使用 & || ~ 与括号 需遵循以下规范：",
        "  1 若 X 则 Y 映射为 (~X||Y)",
        "  2 X 与 Y 恰有一个为真 映射为 ((X&~Y)||(~X&Y))",
        "  3 X 与 Y 的真值相反 映射为 (X||Y)&(~X||~Y)",
        "  4 非(...) 写作 ~(...)",
        "  5 非(A 与 B) 写作 ~(A&B) 非(A 或 B) 写作 ~(A||B)",
        "  6 每个二元与或子式需要一层外括号 如 (A&B) 或 (A||B)",
        "  7 整体以最外层括号包裹 并按示例风格嵌套",
        "  8 零空格规范 所有输出不得包含空格",
        "示例 自然语言 非(p1 与 p2) 对应 ~(p1&p2)",
        "示例 自然语言 非(p1 或 p3) 对应 ~(p1||p3)",
        "示例 自然语言 若 p1 则 p3 对应 (~p1||p3)",
        "示例 自然语言 p2 与 p4 恰有一个为真 对应 ((p2&~p4)||(~p2&p4))"
    ]
    return '\n'.join(base_lines)

# ----------------------------
# Rule evaluation and rendering
# ----------------------------
def _eval_rule(rule: Dict[str, Any], assign: Dict[str, bool], conf: Dict[str, Any]) -> bool:
    kind = rule['kind']
    props = conf['props']
    aux = conf.get('aux', {})
    weights: Dict[str, int] = aux.get('weights', {})
    groups: Dict[str, List[str]] = aux.get('groups', {})

    if kind == 'exactly_k_true':
        k = rule['k']
        return sum(1 for v in assign.values() if v) == k
    if kind == 'at_most_k_true':
        k = rule['k']
        return sum(1 for v in assign.values() if v) <= k
    if kind == 'implication':
        a, b = rule['a'], rule['b']
        return (not assign[a]) or assign[b]
    if kind == 'iff':
        a, b = rule['a'], rule['b']
        return assign[a] == assign[b]
    if kind == 'not_both':
        a, b = rule['a'], rule['b']
        return not (assign[a] and assign[b])
    if kind == 'xor_pair':
        a, b = rule['a'], rule['b']
        return (assign[a] and not assign[b]) or (not assign[a] and assign[b])
    if kind == 'equiv_neg':
        a, b = rule['a'], rule['b']
        return assign[a] == (not assign[b])
    if kind == 'at_least_k_in_subset':
        subset, k = rule['subset'], rule['k']
        return sum(1 for p in subset if assign[p]) >= k
    if kind == 'exactly_k_in_subset':
        subset, k = rule['subset'], rule['k']
        return sum(1 for p in subset if assign[p]) == k
    if kind == 'parity_odd':
        subset = rule['subset']
        return (sum(1 for p in subset if assign[p]) % 2) == 1
    if kind == 'parity_even':
        subset = rule['subset']
        return (sum(1 for p in subset if assign[p]) % 2) == 0
    if kind == 'majority_true':
        n = len(props)
        return sum(1 for v in assign.values() if v) > n // 2
    if kind == 'weight_sum_eq':
        subset, target = rule['subset'], rule['target']
        total = sum(weights.get(p, 1) for p in subset if assign[p])
        return total == target
    if kind == 'at_most_weight':
        subset, cap = rule['subset'], rule['cap']
        total = sum(weights.get(p, 1) for p in subset if assign[p])
        return total <= cap
    if kind == 'link_parity':
        a, subset, parity = rule['a'], rule['subset'], rule['parity']
        val = (sum(1 for p in subset if assign[p]) % 2) == (1 if parity == 'odd' else 0)
        return assign[a] == val
    if kind == 'link_count_eq':
        a, subset, kk = rule['a'], rule['subset'], rule['k']
        val = (sum(1 for p in subset if assign[p]) == kk)
        return assign[a] == val
    if kind == 'exactly_k_in_group':
        g, k = rule['group'], rule['k']
        members = groups.get(g, [])
        return sum(1 for p in members if assign[p]) == k
    if kind == 'at_least_k_in_group':
        g, k = rule['group'], rule['k']
        members = groups.get(g, [])
        return sum(1 for p in members if assign[p]) >= k
    if kind == 'link_weight_ge':
        a, subset, cap = rule['a'], rule['subset'], rule['cap']
        total = sum(weights.get(p, 1) for p in subset if assign[p])
        return assign[a] == (total >= cap)
    # --- new kinds ---
    if kind == 'iff_xor':
        a, b, c = rule['a'], rule['b'], rule['c']
        xval = (assign[b] and not assign[c]) or (not assign[b] and assign[c])
        return assign[a] == xval
    if kind == 'link_count_mod':
        a, subset, mod, rem = rule['a'], rule['subset'], rule['mod'], rule['rem']
        cnt = sum(1 for p in subset if assign[p])
        return assign[a] == ((cnt % mod) == rem)
    if kind == 'link_weight_rem':
        a, subset, mod, rem = rule['a'], rule['subset'], rule['mod'], rule['rem']
        total = sum(weights.get(p, 1) for p in subset if assign[p])
        return assign[a] == ((total % mod) == rem)
    return False

def _render_rule_text(rule: Dict[str, Any], conf: Dict[str, Any]) -> str:
    kind = rule['kind']
    if kind == 'exactly_k_true':
        variants = [
            f"恰有 {rule['k']} 个命题为真",
            f"为真的命题个数恰好为 {rule['k']} 个"
        ]
        return random.choice(variants)
    if kind == 'at_most_k_true':
        variants = [
            f"至多有 {rule['k']} 个命题为真",
            f"为真的命题个数不超过 {rule['k']} 个"
        ]
        return random.choice(variants)
    if kind == 'implication':
        variants = [
            f"若 {rule['a']} 则 {rule['b']}",
            f"{rule['a']} 为真会推出 {rule['b']} 为真"
        ]
        return random.choice(variants)
    if kind == 'iff':
        variants = [
            f"{rule['a']} 当且仅当 {rule['b']} 为真",
            f"{rule['a']} 与 {rule['b']} 同真同假"
        ]
        return random.choice(variants)
    if kind == 'not_both':
        variants = [
            f"{rule['a']} 与 {rule['b']} 不可同时为真",
            f"{rule['a']} 和 {rule['b']} 不能同时为真"
        ]
        return random.choice(variants)
    if kind == 'xor_pair':
        variants = [
            f"{rule['a']} 与 {rule['b']} 恰有一个为真",
            f"{rule['a']} 和 {rule['b']} 中有且仅有一个为真"
        ]
        return random.choice(variants)
    if kind == 'equiv_neg':
        variants = [
            f"{rule['a']} 与 {rule['b']} 的真值相反",
            f"{rule['a']} 为真当且仅当 {rule['b']} 为假"
        ]
        return random.choice(variants)
    if kind == 'at_least_k_in_subset':
        s = '、'.join(rule['subset'])
        variants = [
            f"在集合 {s} 中至少有 {rule['k']} 个命题为真",
            f"集合 {s} 中为真的命题不低于 {rule['k']} 个"
        ]
        return random.choice(variants)
    if kind == 'exactly_k_in_subset':
        s = '、'.join(rule['subset'])
        variants = [
            f"集合 {s} 中恰有 {rule['k']} 个命题为真",
            f"在集合 {s} 里为真的命题个数正好是 {rule['k']}"
        ]
        return random.choice(variants)
    if kind == 'parity_odd':
        s = '、'.join(rule['subset'])
        variants = [
            f"集合 {s} 中为真的命题个数为奇数",
            f"集合 {s} 中为真的命题数目是奇数"
        ]
        return random.choice(variants)
    if kind == 'parity_even':
        s = '、'.join(rule['subset'])
        variants = [
            f"集合 {s} 中为真的命题个数为偶数",
            f"集合 {s} 中为真的命题数目是偶数"
        ]
        return random.choice(variants)
    if kind == 'majority_true':
        return "为真的命题多于一半"
    if kind == 'weight_sum_eq':
        s = '、'.join(rule['subset'])
        return f"集合 {s} 的取真命题的权重总和等于 {rule['target']}"
    if kind == 'at_most_weight':
        s = '、'.join(rule['subset'])
        return f"集合 {s} 的取真命题的权重总和不超过 {rule['cap']}"
    if kind == 'link_parity':
        s = '、'.join(rule['subset'])
        parity_text = '奇数' if rule['parity'] == 'odd' else '偶数'
        return f"{rule['a']} 的真值等价于 集合 {s} 中为真的命题个数为{parity_text}"
    if kind == 'link_count_eq':
        s = '、'.join(rule['subset'])
        return f"{rule['a']} 的真值等价于 集合 {s} 中恰有 {rule['k']} 个命题为真"
    if kind == 'exactly_k_in_group':
        return f"在组 {rule['group']} 中恰有 {rule['k']} 个命题为真"
    if kind == 'at_least_k_in_group':
        return f"在组 {rule['group']} 中至少有 {rule['k']} 个命题为真"
    if kind == 'link_weight_ge':
        s = '、'.join(rule['subset'])
        return f"{rule['a']} 的真值等价于 集合 {s} 的取真命题的权重总和至少为 {rule['cap']}"
    # --- new kinds text ---
    if kind == 'iff_xor':
        return f"{rule['a']} 的真值等价于 {rule['b']} 与 {rule['c']} 恰有一个为真"
    if kind == 'link_count_mod':
        s = '、'.join(rule['subset'])
        return f"{rule['a']} 的真值等价于 集合 {s} 中为真的命题个数模 {rule['mod']} 的余数为 {rule['rem']}"
    if kind == 'link_weight_rem':
        s = '、'.join(rule['subset'])
        return f"{rule['a']} 的真值等价于 集合 {s} 的取真命题权重和模 {rule['mod']} 的余数为 {rule['rem']}"
    return "未知约束"

def _build_explainer(rules: List[Dict[str, Any]]) -> str:
    # 仍保留能力，但默认不在题面展示
    kinds = sorted({r['kind'] for r in rules})
    lines = []
    lines.append("【术语说明】取真命题指真值为真的命题")
    if kinds:
        lines.append("【规则解释】")
    for k in kinds:
        if k == 'exactly_k_true':
            lines.append("恰有 k 个命题为真 指全部命题中为真的个数正好等于 k")
        elif k == 'at_most_k_true':
            lines.append("至多 k 个命题为真 指全部命题中为真的个数不超过 k")
        elif k == 'implication':
            lines.append("若 a 则 b 指 a 为真时 b 必为真 若 a 为假 则不作要求")
        elif k == 'iff':
            lines.append("a 当且仅当 b 指 a 与 b 要么同时为真 要么同时为假")
        elif k == 'not_both':
            lines.append("不可同时为真 指两者不能同为真")
        elif k == 'xor_pair':
            lines.append("恰有一个为真 指两者中有且仅有一个为真")
        elif k == 'equiv_neg':
            lines.append("真值相反 指其中一个为真 则另一个为假 反之亦然")
        elif k == 'at_least_k_in_subset':
            lines.append("集合中至少 k 个为真 指该集合里为真的命题个数不小于 k")
        elif k == 'exactly_k_in_subset':
            lines.append("集合中恰有 k 个为真 指该集合里为真的命题个数正好等于 k")
        elif k == 'parity_odd':
            lines.append("集合中为真的命题个数为奇数 指该集合里为真的命题个数是奇数")
        elif k == 'parity_even':
            lines.append("集合中为真的命题个数为偶数 指该集合里为真的命题数目是偶数")
        elif k == 'majority_true':
            lines.append("多数为真 指为真的命题个数严格多于一半")
        elif k == 'weight_sum_eq':
            lines.append("加权等和 指取真命题的权重总和恰好等于给定目标值")
        elif k == 'at_most_weight':
            lines.append("加权上界 指取真命题的权重总和不超过给定上限")
        elif k == 'link_parity':
            lines.append("真值与奇偶绑定 指某命题的真值等价于某集合为真命题的个数是奇数或偶数")
        elif k == 'link_count_eq':
            lines.append("真值与计数绑定 指某命题的真值等价于某集合恰有 k 个命题为真")
        elif k == 'exactly_k_in_group':
            lines.append("组内恰有 k 个为真 指指定的组内恰好有 k 个命题为真")
        elif k == 'at_least_k_in_group':
            lines.append("组内至少 k 个为真 指指定的组内至少有 k 个命题为真")
        elif k == 'link_weight_ge':
            lines.append("真值与加权阈值绑定 指某命题的真值等价于某集合的取真命题权重总和至少达到给定阈值")
        elif k == 'iff_xor':
            lines.append("等价于异或 指 a 的真值等价于 b 与 c 恰有一个为真")
        elif k == 'link_count_mod':
            lines.append("真值与计数模绑定 指某命题的真值等价于某集合为真命题的个数模 m 的余数等于 r")
        elif k == 'link_weight_rem':
            lines.append("真值与加权和模绑定 指某命题的真值等价于某集合取真命题权重和模 m 的余数等于 r")
    return '\n'.join(lines)

def render_rules(conf: Dict[str, Any], style: int = 1) -> str:
    lines = []
    for i, r in enumerate(conf['rules'], 1):
        prefix = _style_line_prefix(i, style)
        text = _render_rule_text(r, conf)
        lines.append(prefix + text)
    return '\n'.join(lines)

def _build_rules_text_core(conf: Dict[str, Any], with_explainer: bool = True, style: int = 1) -> str:
    parts = []
    if with_explainer:
        exp = _build_explainer(conf['rules'])
        if exp:
            parts.append(exp)
    aux = conf.get('aux', {})
    weights: Dict[str, int] = aux.get('weights', {})
    groups: Dict[str, List[str]] = aux.get('groups', {})
    aux_lines = []
    kinds = {r['kind'] for r in conf['rules']}
    if weights and any(k in kinds for k in ('weight_sum_eq', 'at_most_weight', 'link_weight_ge', 'link_weight_rem')):
        ws = '、'.join([f"{p}={w}" for p, w in sorted(weights.items(), key=lambda t: int(t[0][1:]))])
        aux_lines.append(f"权重说明 每个命题的权重如下 {ws}")
    if groups and any(k in kinds for k in ('exactly_k_in_group', 'at_least_k_in_group')):
        for gname, members in groups.items():
            mtxt = '、'.join(members)
            aux_lines.append(f"组 {gname} 包含 {mtxt}")
    if aux_lines:
        parts.append("【辅助信息】\n" + '\n'.join(aux_lines))
    parts.append(render_rules(conf, style))
    return '\n'.join(parts)

def build_rules_text(*args, **kwargs) -> str:
    if not args:
        raise TypeError("build_rules_text 需要至少一个参数 conf")
    conf = args[0]
    with_explainer = True
    style = 1
    if len(args) >= 2:
        with_explainer = args[1]
    if len(args) >= 3:
        style = args[2]
    if 'with_explainer' in kwargs:
        with_explainer = kwargs['with_explainer']
    if 'style' in kwargs:
        style = kwargs['style']
    return _build_rules_text_core(conf, with_explainer, style)

# ----------------------------
# Assignment enumeration and uniqueness
# ----------------------------
def _enumerate_assignments(props: List[str]) -> List[Dict[str, bool]]:
    res = []
    n = len(props)
    for mask in range(1 << n):
        assign = {}
        for i, p in enumerate(props):
            assign[p] = bool((mask >> i) & 1)
        res.append(assign)
    return res

def _solutions_under_rules(conf: Dict[str, Any]) -> List[Dict[str, bool]]:
    props = conf['props']
    rules = conf['rules']
    sols = []
    for a in _enumerate_assignments(props):
        ok = True
        for r in rules:
            if not _eval_rule(r, a, conf):
                ok = False
                break
        if ok:
            sols.append(a)
    return sols

def count_solutions_under_rules(conf: Dict[str, Any], stop_after: int = 2, timeout_sec: float = 180.0) -> Tuple[int, Dict[str, bool]]:
    props = conf['props']
    rules = conf['rules']
    start = time.time()
    count = 0
    first_sol = None
    for a in _enumerate_assignments(props):
        if (time.time() - start) > timeout_sec:
            break
        ok = True
        for r in rules:
            if not _eval_rule(r, a, conf):
                ok = False
                break
        if ok:
            count += 1
            if first_sol is None:
                first_sol = a
            if count >= stop_after:
                break
    return count, first_sol if first_sol is not None else {p: False for p in props}

def ensure_unique(conf: Dict[str, Any]) -> bool:
    cnt, _ = count_solutions_under_rules(conf, stop_after=2, timeout_sec=180.0)
    return cnt == 1

def solve_unique_assignment(conf: Dict[str, Any]) -> Dict[str, bool]:
    cnt, first_sol = count_solutions_under_rules(conf, stop_after=2, timeout_sec=180.0)
    if cnt == 1:
        return first_sol
    sols = _solutions_under_rules(conf)
    return sols[0] if sols else {p: False for p in conf['props']}

# ----------------------------
# Rule signatures and generators
# ----------------------------
def _sig_rule(rule: Dict[str, Any]) -> Tuple:
    k = rule['kind']
    if k in ('implication', 'iff', 'not_both', 'xor_pair', 'equiv_neg'):
        a, b = rule['a'], rule['b']
        return (k, a, b)
    if k in ('at_least_k_in_subset', 'exactly_k_in_subset'):
        return (k, tuple(sorted(rule['subset'])), rule['k'])
    if k in ('parity_odd', 'parity_even'):
        return (k, tuple(sorted(rule['subset'])))
    if k in ('exactly_k_true', 'at_most_k_true'):
        return (k, rule['k'])
    if k == 'majority_true':
        return (k,)
    if k in ('weight_sum_eq', 'at_most_weight'):
        return (k, tuple(sorted(rule['subset'])), rule.get('target', rule.get('cap')))
    if k == 'link_parity':
        return (k, rule['a'], tuple(sorted(rule['subset'])), rule['parity'])
    if k == 'link_count_eq':
        return (k, rule['a'], tuple(sorted(rule['subset'])), rule['k'])
    if k in ('exactly_k_in_group', 'at_least_k_in_group'):
        return (k, rule['group'], rule['k'])
    if k == 'link_weight_ge':
        return (k, rule['a'], tuple(sorted(rule['subset'])), rule['cap'])
    # new kinds signatures
    if k == 'iff_xor':
        return (k, rule['a'], rule['b'], rule['c'])
    if k == 'link_count_mod':
        return (k, rule['a'], tuple(sorted(rule['subset'])), rule['mod'], rule['rem'])
    if k == 'link_weight_rem':
        return (k, rule['a'], tuple(sorted(rule['subset'])), rule['mod'], rule['rem'])
    return (k,)

def _pick_two(props: List[str]) -> Tuple[str, str]:
    a, b = random.sample(props, 2)
    return a, b

def _pick_subset(props: List[str], min_size: int = 2, max_size: int = None) -> List[str]:
    if max_size is None:
        max_size = len(props)
    size = random.randint(min_size, max_size)
    size = max(min_size, min(size, len(props)))
    return random.sample(props, size)

def _pick_subset_excluding(props: List[str], exclude: str, min_size: int = 2, max_size: int = None) -> List[str]:
    pool = [p for p in props if p != exclude]
    if not pool:
        return []
    if max_size is None or max_size > len(pool):
        max_size = len(pool)
    min_size = min(min_size, len(pool))
    size = random.randint(min_size, max_size)
    size = max(min_size, min(size, len(pool)))
    return random.sample(pool, size)

def _make_groups(props: List[str]) -> Dict[str, List[str]]:
    n = len(props)
    if n >= 6:
        k = random.randint(2, n - 2)
    else:
        k = random.randint(1, n - 1)
    shuffled = props[:]
    random.shuffle(shuffled)
    return {'A': shuffled[:k], 'B': shuffled[k:]}

def _mk_weight_rule(weights: Dict[str, int], props: List[str]) -> Dict[str, Any]:
    subset = _pick_subset(props, 2, max(3, len(props)))
    all_sums = set()
    m = len(subset)
    for mask in range(1 << m):
        s = 0
        for i in range(m):
            if (mask >> i) & 1:
                s += weights[subset[i]]
        all_sums.add(s)
    max_sum = sum(weights[p] for p in subset)
    candidates = [v for v in all_sums if v not in (0, max_sum)]
    if candidates:
        target = random.choice(candidates)
        return {'kind': 'weight_sum_eq', 'subset': subset, 'target': target}
    cap = max(1, max_sum - 1)
    return {'kind': 'at_most_weight', 'subset': subset, 'cap': cap}

def _mk_link_weight_ge(weights: Dict[str, int], props: List[str]) -> Dict[str, Any]:
    a = random.choice(props)
    subset = _pick_subset_excluding(props, a, 2, max(3, len(props)))
    if not subset:
        subset = _pick_subset(props, 2, max(3, len(props)))
    total_max = sum(weights[p] for p in subset)
    cap_candidates = list(range(1, max(1, total_max)))
    cap = random.choice(cap_candidates) if cap_candidates else 1
    return {'kind': 'link_weight_ge', 'a': a, 'subset': subset, 'cap': cap}

def _mk_iff_xor(props: List[str]) -> Dict[str, Any]:
    a, b, c = random.sample(props, 3) if len(props) >= 3 else (props[0], props[0], props[-1])
    if b == c:
        b, c = _pick_two(props)
    return {'kind': 'iff_xor', 'a': a, 'b': b, 'c': c}

def _mk_link_count_mod(props: List[str]) -> Dict[str, Any]:
    a = random.choice(props)
    subset = _pick_subset_excluding(props, a, 2, max(3, len(props)))
    if not subset:
        subset = _pick_subset(props, 2, max(3, len(props)))
    mod = random.choice([3, 4])
    rem = random.randint(0, mod - 1)
    return {'kind': 'link_count_mod', 'a': a, 'subset': subset, 'mod': mod, 'rem': rem}

def _mk_link_weight_rem(weights: Dict[str, int], props: List[str]) -> Dict[str, Any]:
    a = random.choice(props)
    subset = _pick_subset_excluding(props, a, 2, max(3, len(props)))
    if not subset:
        subset = _pick_subset(props, 2, max(3, len(props)))
    mod = random.choice([3, 4, 5])
    rem = random.randint(0, mod - 1)
    return {'kind': 'link_weight_rem', 'a': a, 'subset': subset, 'mod': mod, 'rem': rem}

def _apply_rule_pool_once(props: List[str], aux: Dict[str, Any]) -> List[Dict[str, Any]]:
    rules = []
    n = len(props)
    groups = aux.get('groups', {})
    weights = aux.get('weights', {})

    choice = random.choice([
        'implication', 'iff', 'not_both', 'xor_pair', 'equiv_neg',
        'at_least_k_in_subset', 'exactly_k_in_subset', 'parity_odd', 'parity_even',
        'link_parity', 'link_count_eq',
        'exactly_k_in_group', 'at_least_k_in_group',
        'weight_sum_eq', 'at_most_weight',
        'link_weight_ge',
        # new family
        'iff_xor', 'link_count_mod', 'link_weight_rem'
    ])

    if choice == 'implication':
        a, b = _pick_two(props)
        rules.append({'kind': 'implication', 'a': a, 'b': b})
    elif choice == 'iff':
        a, b = _pick_two(props)
        rules.append({'kind': 'iff', 'a': a, 'b': b})
    elif choice == 'not_both':
        a, b = _pick_two(props)
        rules.append({'kind': 'not_both', 'a': a, 'b': b})
    elif choice == 'xor_pair':
        a, b = _pick_two(props)
        rules.append({'kind': 'xor_pair', 'a': a, 'b': b})
    elif choice == 'equiv_neg':
        a, b = _pick_two(props)
        rules.append({'kind': 'equiv_neg', 'a': a, 'b': b})
    elif choice == 'at_least_k_in_subset':
        subset = _pick_subset(props, 3 if n >= 4 else 2, max(3, n - 1))
        kk = random.randint(1, max(1, len(subset) - 1))
        rules.append({'kind': 'at_least_k_in_subset', 'subset': subset, 'k': kk})
    elif choice == 'exactly_k_in_subset':
        subset = _pick_subset(props, 3 if n >= 4 else 2, max(3, n - 1))
        kk = random.randint(1, max(1, len(subset) - 1))
        rules.append({'kind': 'exactly_k_in_subset', 'subset': subset, 'k': kk})
    elif choice == 'parity_odd':
        subset = _pick_subset(props, 3 if n >= 4 else 2, max(3, n))
        rules.append({'kind': 'parity_odd', 'subset': subset})
    elif choice == 'parity_even':
        subset = _pick_subset(props, 3 if n >= 4 else 2, max(3, n))
        rules.append({'kind': 'parity_even', 'subset': subset})
    elif choice == 'link_parity':
        a = random.choice(props)
        subset = _pick_subset_excluding(props, a, 2, max(3, n))
        if subset:
            parity = random.choice(['odd', 'even'])
            rules.append({'kind': 'link_parity', 'a': a, 'subset': subset, 'parity': parity})
    elif choice == 'link_count_eq':
        a = random.choice(props)
        subset = _pick_subset_excluding(props, a, 2, max(3, n))
        if subset:
            kk = random.randint(1, max(1, len(subset) - 1))
            rules.append({'kind': 'link_count_eq', 'a': a, 'subset': subset, 'k': kk})
    elif choice == 'exactly_k_in_group':
        if groups:
            gname = random.choice(list(groups.keys()))
            members = groups[gname]
            if len(members) >= 2:
                kk = random.randint(1, len(members) - 1)
                rules.append({'kind': 'exactly_k_in_group', 'group': gname, 'k': kk})
    elif choice == 'at_least_k_in_group':
        if groups:
            gname = random.choice(list(groups.keys()))
            members = groups[gname]
            if len(members) >= 2:
                kk = random.randint(1, len(members) - 1)
                rules.append({'kind': 'at_least_k_in_group', 'group': gname, 'k': kk})
    elif choice in ('weight_sum_eq', 'at_most_weight'):
        if weights:
            rules.append(_mk_weight_rule(weights, props))
    elif choice == 'link_weight_ge':
        if weights:
            rules.append(_mk_link_weight_ge(weights, props))
    elif choice == 'iff_xor':
        rules.append(_mk_iff_xor(props))
    elif choice == 'link_count_mod':
        rules.append(_mk_link_count_mod(props))
    elif choice == 'link_weight_rem':
        if weights:
            rules.append(_mk_link_weight_rem(weights, props))
    return rules

def _mk_supportive_rule(props: List[str], aux: Dict[str, Any], sol: Dict[str, bool]) -> Dict[str, Any]:
    weights = aux.get('weights', {})
    groups = aux.get('groups', {})
    trues = [p for p in props if sol[p]]
    falses = [p for p in props if not sol[p]]

    rnd = random.random()
    if rnd < 0.15 and len(trues) >= 1 and len(falses) >= 1:
        a = random.choice(falses)
        b = random.choice(trues)
        return {'kind': 'implication', 'a': a, 'b': b}
    if rnd < 0.3 and len(trues) >= 1 and len(falses) >= 1:
        a = random.choice(trues)
        b = random.choice(falses)
        return {'kind': 'equiv_neg', 'a': a, 'b': b}
    if rnd < 0.45 and len(props) >= 3:
        subset = _pick_subset(props, 3 if len(props) >= 4 else 2, max(3, len(props)))
        k = sum(1 for p in subset if sol[p])
        return {'kind': 'exactly_k_in_subset', 'subset': subset, 'k': k}
    if rnd < 0.6 and len(props) >= 3:
        subset = _pick_subset(props, 3 if len(props) >= 4 else 2, max(3, len(props)))
        parity = 'odd' if (sum(1 for p in subset if sol[p]) % 2) == 1 else 'even'
        a = random.choice(props)
        if a in subset and len(props) > 2:
            subset = [x for x in subset if x != a]
        if not subset:
            subset = _pick_subset_excluding(props, a, 2, max(3, len(props)))
        return {'kind': 'link_parity', 'a': a, 'subset': subset, 'parity': parity}
    if rnd < 0.75 and len(props) >= 3:
        return _mk_iff_xor(props)
    if weights:
        if random.random() < 0.5:
            return _mk_link_weight_ge(weights, props)
        if random.random() < 0.5:
            return _mk_link_weight_rem(weights, props)
        subset = _pick_subset(props, 2, max(3, len(props)))
        target = sum(weights[p] for p in subset if sol[p])
        return {'kind': 'weight_sum_eq', 'subset': subset, 'target': target}
    if groups:
        gname = random.choice(list(groups.keys()))
        members = groups[gname]
        if members:
            k = sum(1 for p in members if sol[p])
            k = min(max(k, 1 if len(members) >= 2 else 0), len(members) - 1 if len(members) >= 2 else len(members))
            return {'kind': 'exactly_k_in_group', 'group': gname, 'k': k}
    a, b = _pick_two(props)
    return {'kind': 'not_both', 'a': a, 'b': b} if not (sol[a] and sol[b]) else {'kind': 'implication', 'a': b, 'b': a}

def gen_constraints(props: List[str], difficulty_factor: int) -> Dict[str, Any]:
    start = time.time()
    max_time = 5.0
    tries = 0
    max_tries = 3000

    while tries < max_tries and (time.time() - start) < max_time:
        tries += 1
        rules: List[Dict[str, Any]] = []
        sigset = set()
        used_kinds = set()
        aux: Dict[str, Any] = {}

        n = len(props)

        want_weights = (difficulty_factor >= 2 and random.random() < 0.7)
        want_groups = (n >= 5 and random.random() < 0.7)
        if want_weights:
            aux['weights'] = {p: random.randint(1, 3) for p in props}
        if want_groups:
            aux['groups'] = _make_groups(props)

        base_choice = random.choice(['exactly', 'at_most', 'majority'])
        if base_choice == 'exactly':
            k = random.randint(1, max(1, n - 1))
            r = {'kind': 'exactly_k_true', 'k': k}
        elif base_choice == 'at_most':
            k = random.randint(1, max(1, n - 1))
            r = {'kind': 'at_most_k_true', 'k': k}
        else:
            r = {'kind': 'majority_true'}
        s = _sig_rule(r)
        rules.append(r)
        sigset.add(s)
        used_kinds.add(r['kind'])

        base = 4 + difficulty_factor
        target_rules = random.randint(base + 1, base + 3)

        def _add_if_new(rule: Dict[str, Any]) -> bool:
            sig = _sig_rule(rule)
            if sig in sigset:
                return False
            rules.append(rule)
            sigset.add(sig)
            used_kinds.add(rule['kind'])
            return True

        while len(rules) < target_rules:
            candidates = _apply_rule_pool_once(props, aux)
            added = False
            for cand in candidates:
                if cand is None:
                    continue
                tmp = {'props': props, 'rules': rules + [cand], 'aux': aux}
                sols_now_cnt, _ = count_solutions_under_rules({'props': props, 'rules': rules, 'aux': aux}, stop_after=9999, timeout_sec=1.0)
                sols_new_cnt, _ = count_solutions_under_rules(tmp, stop_after=9999, timeout_sec=1.0)
                if sols_new_cnt == 0:
                    continue
                if sols_new_cnt <= sols_now_cnt:
                    if _add_if_new(cand):
                        added = True
                        break
            if not added:
                if random.random() < 0.2:
                    break

        kinds_now = {r['kind'] for r in rules}
        if 'weights' in aux and not any(k in kinds_now for k in ('weight_sum_eq', 'at_most_weight', 'link_weight_ge', 'link_weight_rem')):
            if random.random() < 0.5:
                wr = _mk_link_weight_ge(aux['weights'], props)
            elif random.random() < 0.5:
                wr = _mk_link_weight_rem(aux['weights'], props)
            else:
                wr = _mk_weight_rule(aux['weights'], props)
            _add_if_new(wr)
        if 'groups' in aux and not any(k in kinds_now for k in ('exactly_k_in_group', 'at_least_k_in_group')):
            gname = random.choice(list(aux['groups'].keys()))
            members = aux['groups'][gname]
            if len(members) >= 2:
                kk = random.randint(1, len(members) - 1)
                _add_if_new({'kind': 'exactly_k_in_group', 'group': gname, 'k': kk})

        conf = {'props': props, 'rules': rules, 'aux': aux}
        cnt, _ = count_solutions_under_rules(conf, stop_after=2, timeout_sec=2.0)
        if cnt == 1 and len(used_kinds) >= 3 and len(rules) >= 5:
            kinds_now = {r['kind'] for r in rules}
            if 'weights' in aux and not any(k in kinds_now for k in ('weight_sum_eq', 'at_most_weight', 'link_weight_ge', 'link_weight_rem')):
                aux.pop('weights', None)
            if 'groups' in aux and not any(k in kinds_now for k in ('exactly_k_in_group', 'at_least_k_in_group')):
                aux.pop('groups', None)
            return {'props': props, 'rules': rules, 'aux': aux}

    # fallback
    props_local = props[:]
    aux: Dict[str, Any] = {}
    if difficulty_factor >= 2 and random.random() < 0.7:
        aux['weights'] = {p: random.randint(1, 3) for p in props_local}
    if len(props_local) >= 5 and random.random() < 0.7:
        aux['groups'] = _make_groups(props_local)

    rules: List[Dict[str, Any]] = []
    used_kinds = set()
    k0 = random.randint(1, max(1, len(props_local) - 1))
    rules.append({'kind': 'exactly_k_true', 'k': k0})
    used_kinds.add('exactly_k_true')

    cnt_prev, _ = count_solutions_under_rules({'props': props_local, 'rules': rules, 'aux': aux}, stop_after=9999, timeout_sec=1.0)
    protect = 0
    while protect < 400:
        protect += 1
        if cnt_prev <= 1:
            break
        cands = _apply_rule_pool_once(props_local, aux)
        random.shuffle(cands)
        added = False
        for cand in cands:
            if not cand:
                continue
            tmp_rules = rules + [cand]
            tmp_conf = {'props': props_local, 'rules': tmp_rules, 'aux': aux}
            cnt_new, _ = count_solutions_under_rules(tmp_conf, stop_after=9999, timeout_sec=1.0)
            if cnt_new == 0:
                continue
            if cnt_new < cnt_prev:
                rules.append(cand)
                used_kinds.add(cand['kind'])
                cnt_prev = cnt_new
                added = True
                break
        if not added and random.random() < 0.15:
            continue

    conf = {'props': props_local, 'rules': rules, 'aux': aux}
    sols = _solutions_under_rules(conf)
    if not sols:
        return {
            'props': props_local,
            'rules': [{'kind': 'exactly_k_true', 'k': max(1, min(2, len(props_local) - 1))},
                      {'kind': 'not_both', 'a': props_local[0], 'b': props_local[1]},
                      {'kind': 'implication', 'a': props_local[min(2, len(props_local) - 1)], 'b': props_local[0]}],
            'aux': {}
        }

    sol = sols[0]
    while (len(rules) < 5 or len(used_kinds) < 3) and len(rules) < 12:
        sup = _mk_supportive_rule(props_local, aux, sol)
        sigset = {_sig_rule(r) for r in rules}
        if _sig_rule(sup) in sigset:
            continue
        rules.append(sup)
        used_kinds.add(sup['kind'])

    kinds_now = {r['kind'] for r in rules}
    if 'weights' in aux and not any(k in kinds_now for k in ('weight_sum_eq', 'at_most_weight', 'link_weight_ge', 'link_weight_rem')):
        aux.pop('weights', None)
    if 'groups' in aux and not any(k in kinds_now for k in ('exactly_k_in_group', 'at_least_k_in_group')):
        aux.pop('groups', None)

    return {'props': props_local, 'rules': rules, 'aux': aux}

# ----------------------------
# Statements to translate and evaluate
# ----------------------------
def _mk_atom(atoms: List[str]) -> Tuple[str, str]:
    a = random.choice(atoms)
    return a, a

def _mk_two_distinct_atoms(atoms: List[str]) -> Tuple[Tuple[str, str], Tuple[str, str]]:
    a = random.choice(atoms)
    b = a
    if len(atoms) > 1:
        while b == a:
            b = random.choice(atoms)
    return (a, a), (b, b)

def _need_wrap(nat: str) -> bool:
    if nat.startswith('p') and '(' not in nat and ' ' not in nat and '与' not in nat and '或' not in nat and '恰有一个为真' not in nat and '若' not in nat and '真值相反' not in nat:
        return False
    return True

def _wrap(nat: str) -> str:
    return f"({nat})" if _need_wrap(nat) else nat

def _mk_unary(nat_s: str, sym_s: str) -> Tuple[str, str]:
    return f"非({_wrap(nat_s)})", f"~({sym_s})"

def _mk_binary(op: str, left_nat: str, left_sym: str, right_nat: str, right_sym: str) -> Tuple[str, str]:
    L, R = _wrap(left_nat), _wrap(right_nat)
    if op == 'and':
        return f"{L} 与 {R}", f"({left_sym}&{right_sym})"
    if op == 'or':
        return f"{L} 或 {R}", f"({left_sym}||{right_sym})"
    if op == 'nand':
        return f"非({L} 与 {R})", f"~({left_sym}&{right_sym})"
    if op == 'nor':
        return f"非({L} 或 {R})", f"~({left_sym}||{right_sym})"
    if op == 'xor':
        return f"{L} 与 {R} 恰有一个为真", f"(({left_sym}&~{right_sym})||(~{left_sym}&{right_sym}))"
    if op == 'imp':
        return f"若 {L} 则 {R}", f"(~{left_sym}||{right_sym})"
    if op == 'iffneg':
        return f"{L} 与 {R} 的真值相反", f"({left_sym}||{right_sym})&(~{left_sym}||~{right_sym})"
    return f"{L} 与 {R}", f"({left_sym}&{right_sym})"

def _rand_expr(atoms: List[str], depth: int) -> Tuple[str, str]:
    if depth <= 1:
        (a_nat, a_sym), (b_nat, b_sym) = _mk_two_distinct_atoms(atoms)
        t = random.choice(['and', 'or', 'nand', 'nor', 'xor', 'imp', 'iffneg'])
        nat, sym = _mk_binary(t, a_nat, a_sym, b_nat, b_sym)
        if random.random() < 0.25:
            nat, sym = _mk_unary(nat, sym)
        return nat, sym
    left_nat, left_sym = _rand_expr(atoms, depth - 1)
    right_nat, right_sym = _rand_expr(atoms, depth - 1)
    t = random.choice(['and', 'or', 'nand', 'nor', 'xor', 'imp', 'iffneg'])
    nat, sym = _mk_binary(t, left_nat, left_sym, right_nat, right_sym)
    if random.random() < 0.25:
        nat, sym = _mk_unary(nat, sym)
    return nat, sym

def gen_statements(props: List[str], complexity: int = 1) -> Dict[str, Any]:
    depth = max(1, min(3, complexity))
    k = random.randint(2, 4)
    atoms = props[:]
    random.shuffle(atoms)
    nat_list: List[str] = []
    sym_list: List[str] = []
    seen = set()
    i = 0
    guard = 0
    while i < k and guard < 100:
        guard += 1
        nat, sym = _rand_expr(atoms, depth)
        if sym in seen:
            continue
        seen.add(sym)
        nat_list.append(f"（{i+1}）" + nat)
        sym_list.append(sym.replace(' ', ''))  # 零空格保障
        i += 1
    return {
        'nat_text': '\n'.join(nat_list),
        'sym_list': sym_list
    }

def build_statements(props: List[str], complexity: int = 1, style: int = 1) -> Dict[str, Any]:
    pack = gen_statements(props, complexity)
    pack['sym_list'] = [e.replace(' ', '') for e in pack['sym_list']]
    if style == 2:
        lines = pack['nat_text'].split('\n')
        lines = [line.replace('（', '(').replace('）', ')') for line in lines]
        pack['nat_text'] = '\n'.join(lines)
    elif style == 3:
        lines = pack['nat_text'].split('\n')
        lines = [line.replace('（', '【').replace('）', '】') for line in lines]
        pack['nat_text'] = '\n'.join(lines)
    return pack

# ----------------------------
# Expression evaluation
# ----------------------------
class _Lexer:
    def __init__(self, s: str):
        self.s = s.replace(' ', '')
        self.i = 0
    def peek(self) -> str:
        return self.s[self.i] if self.i < len(self.s) else ''
    def get(self) -> str:
        ch = self.peek()
        if ch:
            self.i += 1
        return ch
    def match(self, text: str) -> bool:
        if self.s[self.i:self.i+len(text)] == text:
            self.i += len(text)
            return True
        return False

def _parse_expr(lex: _Lexer, env: Dict[str, bool]) -> bool:
    val = _parse_and(lex, env)
    while True:
        if lex.match('||'):
            rhs = _parse_and(lex, env)
            val = val or rhs
        else:
            break
    return val

def _parse_and(lex: _Lexer, env: Dict[str, bool]) -> bool:
    val = _parse_not(lex, env)
    while True:
        if lex.peek() == '&':
            lex.get()
            rhs = _parse_not(lex, env)
            val = val and rhs
        else:
            break
    return val

def _parse_not(lex: _Lexer, env: Dict[str, bool]) -> bool:
    if lex.peek() == '~':
        lex.get()
        return not _parse_not(lex, env)
    return _parse_atom(lex, env)

def _parse_atom(lex: _Lexer, env: Dict[str, bool]) -> bool:
    ch = lex.peek()
    if ch == '(':
        lex.get()
        val = _parse_expr(lex, env)
        assert lex.get() == ')'
        return val
    assert ch == 'p'
    lex.get()
    digits = []
    while lex.peek().isdigit():
        digits.append(lex.get())
    name = 'p' + ''.join(digits)
    return env[name]

def evaluate_exprs(exprs: List[str], assignment: Dict[str, bool]) -> List[bool]:
    outs = []
    for e in exprs:
        lex = _Lexer(e)
        val = _parse_expr(lex, assignment)
        outs.append(val)
    return outs

# ----------------------------
# Formatting helpers
# ----------------------------
def format_expr_list(exprs: List[str]) -> str:
    # 严格输出 [[[expr1];[expr2];...]]]
    inner = ';'.join([f"[{e}]" for e in exprs])
    return f"[[[{inner}]]]"

def format_assignment(props: List[str], assignment: Dict[str, bool]) -> str:
    ordered = sorted(props, key=lambda x: int(x[1:]))
    parts = [f"{p}={'T' if assignment[p] else 'F'}" for p in ordered]
    return '[[' + ';'.join(parts) + ']]'

def format_truth_list(vals: List[bool]) -> str:
    parts = [('T' if v else 'F') for v in vals]
    return '[[' + ';'.join(parts) + ']]'

# ----------------------------
# Top-level builders
# ----------------------------
def build_conf(props: List[str], difficulty_factor: int) -> Dict[str, Any]:
    # 多次尝试确保唯一解，减少丢弃
    start = time.time()
    hard_timeout = 12.0
    attempts = 0
    best_conf = None
    while (time.time() - start) < hard_timeout and attempts < 40:
        attempts += 1
        conf = gen_constraints(props, difficulty_factor)
        if ensure_unique(conf):
            return conf
        if best_conf is None:
            best_conf = conf
    return best_conf if best_conf is not None else gen_constraints(props, difficulty_factor)