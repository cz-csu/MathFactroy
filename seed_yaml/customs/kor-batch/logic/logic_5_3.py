# logic_5_23.py

import random
import time
from typing import List, Dict, Tuple, Any

# -------------------------
# Low-level boolean helpers
# -------------------------
def sign_to_bool(x: str) -> bool:
    if x == '+':
        return True
    if x == '-':
        return False
    raise ValueError('Invalid sign')

def bool_to_sign(b: bool) -> str:
    return '+' if b else '-'

def _eval_op(op: str, a: bool, b: bool) -> bool:
    if op == 'AND':
        return a and b
    if op == 'OR':
        return a or b
    if op == 'XOR':
        return a != b
    if op == 'NAND':
        return not (a and b)
    if op == 'NOR':
        return not (a or b)
    if op == 'XNOR':
        return a == b
    if op == 'IMP':
        return (not a) or b
    if op == 'EQV':
        return a == b
    raise ValueError('Unsupported operator')

def _fold_gate(op: str, vals: List[bool]) -> bool:
    if not vals:
        raise ValueError('Gate has no inputs')
    acc = vals[0]
    for x in vals[1:]:
        acc = _eval_op(op, acc, x)
    return acc

def _op_weight(op: str) -> int:
    if op in ('AND', 'OR'):
        return 1
    if op in ('XOR', 'IMP'):
        return 2
    return 3

def op_name_cn(op: str) -> str:
    mapping = {
        'AND': '且',
        'OR': '或',
        'XOR': '异或',
        'NAND': '非且',
        'NOR': '非或',
        'XNOR': '同或',
        'IMP': '蕴含',
        'EQV': '等价'
    }
    if op not in mapping:
        raise ValueError('Unsupported operator')
    return mapping[op]

def neg_text(flag: Any) -> str:
    if flag is None:
        return '未知'
    return '取反' if flag else '不取反'

# -------------------------
# Utilities
# -------------------------
def _balanced_partition(indices: List[int], k: int) -> List[List[int]]:
    if k <= 0:
        raise ValueError('k must be positive')
    n = len(indices)
    if k > n:
        k = n
    base = n // k
    rem = n % k
    sizes = [base + (1 if i < rem else 0) for i in range(k)]
    parts = []
    p = 0
    for s in sizes:
        parts.append(indices[p:p+s])
        p += s
    return parts

def _eval_layers_with_assignment(case: Dict[str, Any], raw: List[str], neg: List[bool]) -> Dict[str, Any]:
    in_vals_bool = []
    for i, s in enumerate(raw):
        b = sign_to_bool(s)
        if neg[i]:
            b = not b
        in_vals_bool.append(b)
    # layer 1
    L1_b = []
    for g in case['layers'][0]['gates']:
        vals = []
        for src in g['ins']:
            kind = src[0]
            if kind != 'in':
                raise ValueError('Invalid source in layer 1')
            vals.append(in_vals_bool[src[1]])
        L1_b.append(_fold_gate(g['op'], vals))
    # layer 2
    L2_b = []
    for g in case['layers'][1]['gates']:
        vals = []
        for src in g['ins']:
            kind, prev_layer, gi = src
            if kind != 'l' or prev_layer != 0:
                raise ValueError('Invalid source in layer 2')
            vals.append(L1_b[gi])
        L2_b.append(_fold_gate(g['op'], vals))
    # layer 3
    L3_b = []
    for g in case['layers'][2]['gates']:
        vals = []
        for src in g['ins']:
            kind, prev_layer, gi = src
            if kind != 'l' or prev_layer != 1:
                raise ValueError('Invalid source in layer 3')
            vals.append(L2_b[gi])
        L3_b.append(_fold_gate(g['op'], vals))
    return {
        'in_after_neg_b': in_vals_bool,
        'in_after_neg_s': [bool_to_sign(x) for x in in_vals_bool],
        'L1_s': [bool_to_sign(x) for x in L1_b],
        'L2_s': [bool_to_sign(x) for x in L2_b],
        'L3_s': [bool_to_sign(x) for x in L3_b],
    }

def _count_plus(sign_list: List[str]) -> int:
    return sum(1 for s in sign_list if s == '+')

def _used_ops(layers: List[Dict[str, Any]]) -> List[str]:
    ops = set()
    for L in layers:
        for g in L['gates']:
            ops.add(g['op'])
    return sorted(list(ops))

def _build_gate_legend(ops: List[str]) -> str:
    lines = []
    for op in ops:
        name = op_name_cn(op)
        if op == 'AND':
            lines.append(f'{name} 全部为真则真 其余为假')
        elif op == 'OR':
            lines.append(f'{name} 至少一个为真则真')
        elif op == 'XOR':
            lines.append(f'{name} 真的个数为奇数则真')
        elif op == 'NAND':
            lines.append(f'{name} 对全部输入先计算且再取反')
        elif op == 'NOR':
            lines.append(f'{name} 对全部输入先计算或再取反')
        elif op == 'XNOR':
            lines.append(f'{name} 真的个数为偶数则真')
        elif op == 'IMP':
            lines.append(f'{name} 对两个输入仅在前者为真且后者为假时为假 其余为真 多于两个输入时按从左到右逐次组合')
        elif op == 'EQV':
            lines.append(f'{name} 输入相同为真 不同为假 多于两个输入时按从左到右逐次组合')
    lines.append('若某门仅有一个输入 则该门输出等于该输入 与门类型无关')
    return '；'.join(lines)

# -------------------------
# Case generation and uniqueness verification
# -------------------------
def generate_logic_case() -> Dict[str, Any]:
    """
    Generate a deduction-style three-layer boolean network with unknown inputs and unknown neg flags.
    Constraints are chosen adaptively to ensure a unique solution within a time limit.
    """
    start_time = time.time()
    ops_pool = ['AND', 'OR', 'XOR', 'NAND', 'NOR', 'XNOR', 'IMP', 'EQV']

    while time.time() - start_time < 170:
        n = random.randint(5, 7)
        raw_full = [random.choice(['+', '-']) for _ in range(n)]
        neg_full = [random.choice([False, True]) for _ in range(n)]

        # Layer 1
        g1_choices = [k for k in [2, 3] if k <= n]
        g1 = random.choice(g1_choices)
        idxs = list(range(n))
        parts1 = _balanced_partition(idxs, g1)
        layer1 = {'gates': []}
        for group in parts1:
            op = random.choice(ops_pool)
            ins = [('in', i) for i in group]
            layer1['gates'].append({'op': op, 'ins': ins})

        # Layer 2 with at least one multi-input gate when possible
        m1 = len(layer1['gates'])
        if m1 >= 2:
            g2_choices = [k for k in [1, 2] if k < m1]
            g2 = random.choice(g2_choices) if g2_choices else 1
        else:
            g2 = 1
        idxs1 = list(range(m1))
        parts2 = _balanced_partition(idxs1, g2)
        # ensure at least one multi-input gate when possible
        if m1 >= 2 and all(len(gr) < 2 for gr in parts2):
            parts2 = [idxs1]
        layer2 = {'gates': []}
        for group in parts2:
            op = random.choice(ops_pool)
            ins = [('l', 0, gi) for gi in group]
            layer2['gates'].append({'op': op, 'ins': ins})

        # Layer 3 (single output)
        m2 = len(layer2['gates'])
        layer3 = {'gates': []}
        op3 = random.choice(ops_pool)
        ins3 = [('l', 1, gi) for gi in range(m2)]
        layer3['gates'].append({'op': op3, 'ins': ins3})

        layers = [layer1, layer2, layer3]

        # Unknown masks
        u_raw = random.randint(2, min(4, n))
        u_neg = random.randint(1, min(2, n))
        raw_unknown_idxs = random.sample(range(n), u_raw)
        remaining = [i for i in range(n) if i not in raw_unknown_idxs]
        neg_unknown_idxs = random.sample(range(n), min(u_neg, len(remaining)))

        raw_masked = [(None if i in raw_unknown_idxs else raw_full[i]) for i in range(n)]
        neg_masked = [(None if i in neg_unknown_idxs else neg_full[i]) for i in range(n)]

        eval_true = _eval_layers_with_assignment({'layers': layers}, raw_full, neg_full)
        total_plus_after_neg = _count_plus(eval_true['in_after_neg_s'])
        counts_l1 = []
        for g in layers[0]['gates']:
            cnt = 0
            for src in g['ins']:
                idx = src[1]
                if eval_true['in_after_neg_s'][idx] == '+':
                    cnt += 1
            counts_l1.append(cnt)

        cons = {
            'total_plus_after_neg': total_plus_after_neg,
            'counts_l1': counts_l1,
            'equal_pairs_after_neg': [],
            'xor_relations': [],
            'num_plus_L1_outputs': None,
            'num_plus_L2_outputs': None
        }

        # First attempt: is uniqueness already achieved?
        if _ensure_unique_solution({'n_inputs': n, 'layers': layers, 'I': raw_masked, 'neg': neg_masked, 'cons': cons}):
            # Enforce at least one additional constraint to enhance reasoning depth
            added = False
            pairs_candidates = []
            for i in range(n):
                for j in range(i + 1, n):
                    if eval_true['in_after_neg_s'][i] == eval_true['in_after_neg_s'][j]:
                        pairs_candidates.append((i, j))
            random.shuffle(pairs_candidates)
            if pairs_candidates:
                cons['equal_pairs_after_neg'].append(pairs_candidates[0])
                added = True
            else:
                xor_candidates = []
                for i in range(n):
                    for j in range(i + 1, n):
                        for k in range(n):
                            if k != i and k != j:
                                val = sign_to_bool(eval_true['in_after_neg_s'][i]) ^ sign_to_bool(eval_true['in_after_neg_s'][j])
                                if bool_to_sign(val) == eval_true['in_after_neg_s'][k]:
                                    xor_candidates.append((i, j, k))
                random.shuffle(xor_candidates)
                if xor_candidates:
                    cons['xor_relations'].append(xor_candidates[0])
                    added = True
            if not added:
                # fall back: add layer outputs count
                choice_layer = random.choice([0, 1]) if layers[1]['gates'] else 0
                if choice_layer == 0:
                    cons['num_plus_L1_outputs'] = _count_plus(eval_true['L1_s'])
                else:
                    cons['num_plus_L2_outputs'] = _count_plus(eval_true['L2_s'])

            # Final uniqueness check (should still be unique)
            if _ensure_unique_solution({'n_inputs': n, 'layers': layers, 'I': raw_masked, 'neg': neg_masked, 'cons': cons}):
                diff = _compute_complexity(layers, neg_full)
                case = {
                    'n_inputs': n,
                    'I': raw_masked,
                    'neg': neg_masked,
                    'layers': layers,
                    'complexity': diff,
                    'cons': cons
                }
                sol = _solve_unique(case)
                case['solution'] = sol
                return case
            # If adding constraints broke uniqueness (extremely rare), continue search
        else:
            # Try to add constraints progressively until uniqueness holds
            start_iter = time.time()
            pairs_candidates = []
            for i in range(n):
                for j in range(i + 1, n):
                    if eval_true['in_after_neg_s'][i] == eval_true['in_after_neg_s'][j]:
                        pairs_candidates.append((i, j))
            random.shuffle(pairs_candidates)
            for p in pairs_candidates[:2]:
                cons['equal_pairs_after_neg'].append(p)
                if _ensure_unique_solution({'n_inputs': n, 'layers': layers, 'I': raw_masked, 'neg': neg_masked, 'cons': cons}):
                    diff = _compute_complexity(layers, neg_full)
                    case = {
                        'n_inputs': n,
                        'I': raw_masked,
                        'neg': neg_masked,
                        'layers': layers,
                        'complexity': diff,
                        'cons': cons
                    }
                    sol = _solve_unique(case)
                    case['solution'] = sol
                    return case
                if time.time() - start_iter > 50 or time.time() - start_time > 170:
                    break
            if time.time() - start_time > 170:
                break

            xor_candidates = []
            for i in range(n):
                for j in range(i + 1, n):
                    for k in range(n):
                        if k != i and k != j:
                            val = sign_to_bool(eval_true['in_after_neg_s'][i]) ^ sign_to_bool(eval_true['in_after_neg_s'][j])
                            if bool_to_sign(val) == eval_true['in_after_neg_s'][k]:
                                xor_candidates.append((i, j, k))
            random.shuffle(xor_candidates)
            for r in xor_candidates[:2]:
                cons['xor_relations'].append(r)
                if _ensure_unique_solution({'n_inputs': n, 'layers': layers, 'I': raw_masked, 'neg': neg_masked, 'cons': cons}):
                    diff = _compute_complexity(layers, neg_full)
                    case = {
                        'n_inputs': n,
                        'I': raw_masked,
                        'neg': neg_masked,
                        'layers': layers,
                        'complexity': diff,
                        'cons': cons
                    }
                    sol = _solve_unique(case)
                    case['solution'] = sol
                    return case
                if time.time() - start_iter > 100 or time.time() - start_time > 170:
                    break
            if time.time() - start_time > 170:
                break

            choice_layer = random.choice([0, 1]) if layers[1]['gates'] else 0
            if choice_layer == 0:
                cons['num_plus_L1_outputs'] = _count_plus(eval_true['L1_s'])
            else:
                cons['num_plus_L2_outputs'] = _count_plus(eval_true['L2_s'])
            if _ensure_unique_solution({'n_inputs': n, 'layers': layers, 'I': raw_masked, 'neg': neg_masked, 'cons': cons}):
                diff = _compute_complexity(layers, neg_full)
                case = {
                    'n_inputs': n,
                    'I': raw_masked,
                    'neg': neg_masked,
                    'layers': layers,
                    'complexity': diff,
                    'cons': cons
                }
                sol = _solve_unique(case)
                case['solution'] = sol
                return case

            continue

    raise RuntimeError('Failed to generate a unique-case puzzle within time limit')

def _compute_complexity(layers: List[Dict[str, Any]], neg_full: List[bool]) -> int:
    neg_score = sum(1 for f in neg_full if f)
    op_score = 0
    for li, L in enumerate(layers):
        for g in L['gates']:
            op_score += _op_weight(g['op']) + max(0, len(g['ins']) - 1)
    depth_score = 2
    raw = neg_score + op_score + depth_score
    if raw <= 8:
        return 1
    elif raw <= 12:
        return 2
    elif raw <= 16:
        return 3
    elif raw <= 20:
        return 4
    else:
        return 5

def _ensure_unique_solution(case: Dict[str, Any]) -> bool:
    count = 0
    for sol in _iterate_assignments(case):
        if _check_constraints(case, sol['raw'], sol['neg']):
            count += 1
            if count > 1:
                return False
    return count == 1

def _solve_unique(case: Dict[str, Any]) -> Dict[str, Any]:
    for sol in _iterate_assignments(case):
        if _check_constraints(case, sol['raw'], sol['neg']):
            evald = _eval_layers_with_assignment(case, sol['raw'], sol['neg'])
            return {
                'I_raw': sol['raw'],
                'neg': sol['neg'],
                'I_after_neg': evald['in_after_neg_s'],
                'L1': evald['L1_s'],
                'L2': evald['L2_s'],
                'L3': evald['L3_s'][0]
            }
    raise RuntimeError('No solution found though uniqueness was asserted')

def _iterate_assignments(case: Dict[str, Any]):
    n = case['n_inputs']
    I_mask = case['I']
    neg_mask = case['neg']
    unknown_raw_idxs = [i for i in range(n) if I_mask[i] is None]
    unknown_neg_idxs = [i for i in range(n) if neg_mask[i] is None]
    for raw_bits in range(1 << len(unknown_raw_idxs)):
        candidate_raw = list(I_mask)
        for k, idx in enumerate(unknown_raw_idxs):
            bit = (raw_bits >> k) & 1
            candidate_raw[idx] = '+' if bit == 1 else '-'
        for neg_bits in range(1 << len(unknown_neg_idxs)):
            candidate_neg = list(neg_mask)
            for k, idx in enumerate(unknown_neg_idxs):
                bit = (neg_bits >> k) & 1
                candidate_neg[idx] = True if bit == 1 else False
            yield {'raw': candidate_raw, 'neg': candidate_neg}

def _check_constraints(case: Dict[str, Any], raw: List[str], neg: List[bool]) -> bool:
    evald = _eval_layers_with_assignment(case, raw, neg)
    if _count_plus(evald['in_after_neg_s']) != case['cons']['total_plus_after_neg']:
        return False
    for gi, g in enumerate(case['layers'][0]['gates']):
        cnt = 0
        for src in g['ins']:
            idx = src[1]
            if evald['in_after_neg_s'][idx] == '+':
                cnt += 1
        if cnt != case['cons']['counts_l1'][gi]:
            return False
    for (i, j) in case['cons']['equal_pairs_after_neg']:
        if evald['in_after_neg_s'][i] != evald['in_after_neg_s'][j]:
            return False
    for (i, j, k) in case['cons']['xor_relations']:
        a = sign_to_bool(evald['in_after_neg_s'][i])
        b = sign_to_bool(evald['in_after_neg_s'][j])
        c = sign_to_bool(evald['in_after_neg_s'][k])
        if (a ^ b) != c:
            return False
    num_L1 = case['cons'].get('num_plus_L1_outputs')
    if num_L1 is not None:
        if _count_plus(evald['L1_s']) != num_L1:
            return False
    num_L2 = case['cons'].get('num_plus_L2_outputs')
    if num_L2 is not None:
        if _count_plus(evald['L2_s']) != num_L2:
            return False
    return True

# -------------------------
# Rendering text for puzzle
# -------------------------
def _format_inputs_with_unknown(I: List[Any]) -> str:
    parts = []
    for i, s in enumerate(I, start=1):
        if s is None:
            parts.append(f'I{i} 为 ？')
        else:
            parts.append(f'I{i} 为 {s}')
    return '，'.join(parts)

def _format_negs_with_unknown(neg: List[Any]) -> str:
    parts = []
    for i, f in enumerate(neg, start=1):
        txt = neg_text(f)
        parts.append(f'I{i} {txt}')
    return '，'.join(parts)

def _describe_layer(case: Dict[str, Any], layer_idx: int) -> str:
    layers = case['layers']
    lines = []
    if layer_idx == 0:
        title = '第一层'
    elif layer_idx == 1:
        title = '第二层'
    else:
        title = '第三层'
    lines.append(f'{title}门连接关系如下')
    gates = layers[layer_idx]['gates']
    for gi, g in enumerate(gates, start=1):
        op_cn = op_name_cn(g['op'])
        in_names = []
        for src in g['ins']:
            if src[0] == 'in':
                in_names.append(f'I{src[1] + 1}')
            else:
                prev_layer = src[1]
                prev_gate = src[2]
                in_names.append(f'L{prev_layer + 1}G{prev_gate + 1}')
        joined = '、'.join(in_names)
        lines.append(f'G{gi} 使用 {op_cn} 对 {joined} 按顺序逐次组合')
    return '；'.join(lines)

def render_network_text(case: Dict[str, Any]) -> str:
    n = case['n_inputs']
    m1 = len(case['layers'][0]['gates'])
    m2 = len(case['layers'][1]['gates'])
    header = f'共有 {n} 路输入 记为 I1 至 I{n} 加号表示真 减号表示假 每一路在进入第一层前若标注为取反 则先取反'
    inputs_line = f'当前输入为 { _format_inputs_with_unknown(case["I"]) }'
    neg_line = f'取反设置为 { _format_negs_with_unknown(case["neg"]) }'
    rule_line = '任一门连接多个信号时按从左到右逐次组合 若仅有一个输入则该门输出等于该输入 与门类型无关 所有门与中间信号的输出仍用加号真与减号假表示'
    counts_line = f'层门数量 第一层 {m1} 个 第二层 {m2} 个 第三层 1 个'
    legend = _build_gate_legend(_used_ops(case['layers']))
    legend_line = f'门语义说明 {legend}'
    L1 = _describe_layer(case, 0)
    L2 = _describe_layer(case, 1)
    L3 = _describe_layer(case, 2)

    cons = case['cons']
    cons_lines = []
    cons_lines.append(f'经过取反后的全部输入中加号的数量为 {cons["total_plus_after_neg"]}')
    for gi, cnt in enumerate(cons['counts_l1'], start=1):
        cons_lines.append(f'第一层第 {gi} 个门的输入中加号数量为 {cnt}')
    for (i, j) in cons['equal_pairs_after_neg']:
        cons_lines.append(f'取反后 I{i+1} 与 I{j+1} 的逻辑值相同')
    for (i, j, k) in cons['xor_relations']:
        cons_lines.append(f'取反后 I{i+1} 与 I{j+1} 的异或结果等于取反后 I{k+1} 的逻辑值')
    if cons.get('num_plus_L1_outputs') is not None:
        cons_lines.append(f'第一层输出中加号的数量为 {cons["num_plus_L1_outputs"]}')
    if cons.get('num_plus_L2_outputs') is not None:
        cons_lines.append(f'第二层输出中加号的数量为 {cons["num_plus_L2_outputs"]}')
    cons_text = '；'.join(cons_lines)

    return '。'.join([header, inputs_line, neg_line, rule_line, counts_line, legend_line, L1, L2, L3, cons_text])

def render_format_text(n: int, g1_count: int, g2_count: int,
                       ex_raw: str, ex_after: str, ex_l1: str, ex_l2: str, ex_final: str) -> str:
    lines = []
    lines.append('答案格式说明')
    lines.append('统一要求 所有答案使用双方括号列表 以英文逗号分隔 严禁出现空格 示例仅作格式参考 非本题答案')
    lines.append(f'第一问写出原始输入的符号序列 按 I1 至 I{n} 顺序 共 {n} 个符号 仅允许加号或减号 长度必须为 {n} 示例 [[{ex_raw}]]')
    lines.append(f'第二问写出取反后的输入符号序列 共 {n} 个符号 仅允许加号或减号 长度必须为 {n} 示例 [[{ex_after}]]')
    lines.append(f'第三问写出第一层所有门的输出 按门序从左到右 共 {g1_count} 个符号 仅允许加号或减号 长度必须为 {g1_count} 示例 [[{ex_l1}]]')
    lines.append(f'第四问写出第二层所有门的输出 按门序从左到右 共 {g2_count} 个符号 仅允许加号或减号 长度必须为 {g2_count} 示例 [[{ex_l2}]]')
    lines.append(f'第五问写出最终输出 用单符号格式 仅允许加号或减号 示例 [[{ex_final}]]')
    return '；'.join(lines)

# -------------------------
# Example generators (for consistent samples)
# -------------------------
def build_example_sequence(length: int, start_plus: bool) -> str:
    seq = []
    flag = start_plus
    for _ in range(length):
        seq.append(bool_to_sign(flag))
        flag = not flag
    return ','.join(seq)

def build_single_example(start_plus: bool) -> str:
    return bool_to_sign(start_plus)

# -------------------------
# Answer helpers for YAML
# -------------------------
def evaluate_inputs_raw(case: Dict[str, Any]) -> str:
    return ','.join(case['solution']['I_raw'])

def evaluate_inputs_after_neg(case: Dict[str, Any]) -> str:
    return ','.join(case['solution']['I_after_neg'])

def evaluate_layer_signs(case: Dict[str, Any], layer_idx: int) -> str:
    if layer_idx == 0:
        return ','.join(case['solution']['L1'])
    if layer_idx == 1:
        return ','.join(case['solution']['L2'])
    raise ValueError('Invalid layer_idx for intermediate outputs')

def evaluate_final_sign(case: Dict[str, Any]) -> str:
    return case['solution']['L3']