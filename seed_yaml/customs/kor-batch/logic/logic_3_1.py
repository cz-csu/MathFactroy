# logic_3_16.py
import random
from typing import List, Set

def generate_var_order(n: int) -> List[str]:
    """
    Generate a list of n distinct propositional variable names.
    """
    pool = ['p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z']
    if n > len(pool):
        pool = pool + [f'a{i}' for i in range(n)]
    return random.sample(pool, n)

def pick_form_type() -> str:
    """
    Randomly pick the canonical form type: 'PCNF' or 'PDNF'.
    """
    return random.choices(['PCNF', 'PDNF'], weights=[1, 1], k=1)[0]

def random_class_target() -> str:
    """
    Randomly choose a target class: 'T' (tautology), 'U' (unsatisfiable), 'S' (satisfiable non-tautology).
    """
    return random.choices(['S', 'T', 'U'], weights=[7, 2, 1], k=1)[0]

def pick_pattern_style(n: int, class_target: str, form_type: str) -> str:
    """
    Pick a generation pattern to create varied index sets.
    """
    patterns = ['random', 'block', 'mod', 'complement', 'edge', 'middle']
    return random.choice(patterns)

def _bits_from_index(idx: int, n: int) -> List[int]:
    """
    Return a list of bits [b0, ..., b{n-1}], MSB to LSB.
    """
    return [(idx >> (n - 1 - j)) & 1 for j in range(n)]

def maxterm_clause_from_index(var_order: List[str], idx: int) -> str:
    """
    Build the maxterm (OR clause) for index idx under given variable order.
    Convention for maxterm: bit=1 => ¬var, bit=0 => var, joined with ' ∨ '.
    The clause is false exactly on the assignment represented by idx.
    """
    bits = _bits_from_index(idx, len(var_order))
    literals = []
    for var, b in zip(var_order, bits):
        lit = f'¬{var}' if b == 1 else var
        literals.append(lit)
    return ' ∨ '.join(literals)

def minterm_term_from_index(var_order: List[str], idx: int) -> str:
    """
    Build the minterm (AND term) for index idx under given variable order.
    Convention for minterm: bit=1 => var, bit=0 => ¬var, joined with ' ∧ '.
    The term is true exactly on the assignment represented by idx.
    """
    bits = _bits_from_index(idx, len(var_order))
    literals = []
    for var, b in zip(var_order, bits):
        lit = var if b == 1 else f'¬{var}'
        literals.append(lit)
    return ' ∧ '.join(literals)

def build_pcnf_expression(var_order: List[str], indices: List[int]) -> str:
    """
    Build full PCNF as conjunction of maxterms in ascending index order.
    Empty set → 'True'; full set → 'False'.
    """
    total = 1 << len(var_order)
    if not indices:
        return 'True'
    if len(indices) == total:
        return 'False'
    clauses = [f'({maxterm_clause_from_index(var_order, i)})' for i in sorted(indices)]
    return ' ∧ '.join(clauses)

def build_pdnf_expression(var_order: List[str], indices: List[int]) -> str:
    """
    Build full PDNF as disjunction of minterms in ascending index order.
    Empty set → 'False'; full set → 'True'.
    """
    total = 1 << len(var_order)
    if not indices:
        return 'False'
    if len(indices) == total:
        return 'True'
    terms = [f'({minterm_term_from_index(var_order, i)})' for i in sorted(indices)]
    return ' ∨ '.join(terms)

def notation_for(form_type: str, indices: List[int]) -> str:
    """
    Return ΠM(...) for PCNF; Σm(...) for PDNF, with indices in ascending order.
    """
    inner = ','.join(str(i) for i in sorted(indices))
    if form_type == 'PCNF':
        return f'ΠM({inner})'
    return f'Σm({inner})'

def generate_indices(n: int, class_target: str, form_type: str, pattern_style: str) -> List[int]:
    """
    Unified index generation honoring class_target and form_type, with a chosen pattern style.
    Ensures distinct, sorted indices.
    """
    total = 1 << n

    def subset_random():
        k = random.randint(1, max(1, total - 1))
        if k >= total:
            k = total - 1
        return sorted(random.sample(range(total), k))

    def subset_block():
        if total <= 2:
            return subset_random()
        k = random.randint(1, max(1, total - 1))
        start = random.randint(0, total - 1)
        vals = [(start + i) % total for i in range(k)]
        return sorted(set(vals))

    def subset_mod():
        if total <= 2:
            return subset_random()
        m = random.randint(2, min(total, 6))
        r = random.randint(0, m - 1)
        vals = [i for i in range(total) if i % m == r]
        if not vals:
            return subset_random()
        return sorted(vals)

    def subset_complement_small():
        small_k = random.randint(1, min(3, total - 1)) if total > 1 else 1
        small = set(random.sample(range(total), small_k))
        vals = [i for i in range(total) if i not in small]
        return sorted(vals)

    def subset_edge():
        k = random.randint(1, max(1, min(4, total - 1)))
        front = list(range(min(k, total)))
        back = list(range(max(0, total - k), total))
        vals = sorted(set(front + back))
        if not vals:
            return subset_random()
        return vals

    def subset_middle():
        if total <= 3:
            return subset_random()
        mid = total // 2
        half_span = random.randint(1, max(1, total // 3))
        start = max(0, mid - half_span)
        end = min(total - 1, mid + half_span)
        vals = list(range(start, end + 1))
        if not vals:
            return subset_random()
        return sorted(vals)

    pattern_map = {
        'random': subset_random,
        'block': subset_block,
        'mod': subset_mod,
        'complement': subset_complement_small,
        'edge': subset_edge,
        'middle': subset_middle
    }

    if form_type == 'PCNF':
        if class_target == 'T':
            return []
        if class_target == 'U':
            return list(range(total))
        vals = pattern_map.get(pattern_style, subset_random)()
        if len(vals) == 0 or len(vals) == total:
            vals = subset_random()
        return vals
    else:
        if class_target == 'U':
            return []
        if class_target == 'T':
            return list(range(total))
        vals = pattern_map.get(pattern_style, subset_random)()
        if len(vals) == 0 or len(vals) == total:
            vals = subset_random()
        return vals

def format_q1_answer_general(var_order: List[str], form_type: str, indices: List[int]) -> str:
    """
    Return the unified Q1 answer:
    [[(explicit)];[ΠM(...)]]
    or
    [[(explicit)];[Σm(...)]]
    """
    if form_type == 'PCNF':
        explicit = build_pcnf_expression(var_order, indices)
    else:
        explicit = build_pdnf_expression(var_order, indices)
    notation = notation_for(form_type, indices)
    return f'[[({explicit})];[{notation}]]'

def count_satisfying_assignments_general(n: int, form_type: str, indices: List[int]) -> int:
    """
    Count satisfying assignments:
    - PCNF: 2^n - |indices|
    - PDNF: |indices|
    """
    total = 1 << n
    distinct = len(set(indices))
    if form_type == 'PCNF':
        return total - distinct
    return distinct

def classify_formula_general(n: int, form_type: str, indices: List[int]) -> str:
    """
    Classify into [[T]], [[U]], [[S]] across both forms.
    """
    total = 1 << n
    distinct = len(set(indices))
    if form_type == 'PCNF':
        if distinct == 0:
            return '[[T]]'
        if distinct == total:
            return '[[U]]'
        return '[[S]]'
    else:
        if distinct == 0:
            return '[[U]]'
        if distinct == total:
            return '[[T]]'
        return '[[S]]'

def get_len(xs: List[int]) -> int:
    """
    Safe len for YAML variables.
    """
    return len(xs)

def get_op_word(form_type: str) -> str:
    """
    Return '合取' for PCNF and '析取' for PDNF to be used in desc text.
    """
    return '合取' if form_type == 'PCNF' else '析取'

def build_instr_line(form_type: str) -> str:
    """
    Instruction line with complete mapping rules and format, no English quotes.
    """
    common = (
        '索引解释规则 变量顺序按题面所列 从左到右依次对应二进制的高位到低位 '
        '将索引 i 展开为 n 位二进制 与各变量一一对应 使用符号 ¬ 表示否定 '
        '每个索引对应的子表达式外层加一层括号 所有子表达式按索引从小到大连接 '
    )
    if form_type == 'PCNF':
        return (
            '答案格式为 [[(显式合取形式)];[ΠM(...)] ] 示例 [[(p ∨ ¬q ∨ r)];[ΠM(1,2)]] '
            + common +
            '在主合取范式中 位为1写成该变量的否定 位为0写成该变量本身 子表达式内使用 ∨ 连接 '
            '整体各子表达式使用 ∧ 连接 记号写作 ΠM(升序索引列表)'
        )
    else:
        return (
            '答案格式为 [[(显式析取形式)];[Σm(...)] ] 示例 [[(p ∧ ¬q ∧ r)];[Σm(1,2)]] '
            + common +
            '在主析取范式中 位为1写成该变量本身 位为0写成该变量的否定 子表达式内使用 ∧ 连接 '
            '整体各子表达式使用 ∨ 连接 记号写作 Σm(升序索引列表)'
        )

def join_names_desc(var_order: List[str]) -> str:
    """
    Join variable names into a comma-separated string for desc.
    """
    return ', '.join(var_order)

def join_indices_desc(indices: List[int]) -> str:
    """
    Join integer indices into a comma-separated string for desc.
    """
    return ', '.join(str(i) for i in indices)

def power_of_two(n: int) -> int:
    """
    Return 2^n as integer.
    """
    return 1 << n

def select_sensitivity_var(var_order: List[str]) -> str:
    """
    Pick a variable name from var_order to compute sensitivity for.
    """
    return random.choice(var_order) if var_order else 'p'

def _evaluate_truth(n: int, form_type: str, indices_set: Set[int], a: int) -> bool:
    """
    Evaluate formula truth for assignment a.
    PDNF: True iff a in indices_set.
    PCNF: True iff a not in indices_set.
    """
    if form_type == 'PDNF':
        return a in indices_set
    else:
        return a not in indices_set

def sensitivity_count_general(var_order: List[str], form_type: str, indices: List[int], variable_name: str) -> int:
    """
    Sensitivity for the given variable: number of assignments for which flipping that variable changes the formula truth value.
    """
    n = len(var_order)
    if n == 0:
        return 0
    try:
        pos = var_order.index(variable_name)
    except ValueError:
        pos = 0
    indices_set = set(indices)
    total = 1 << n
    count = 0
    for a in range(total):
        truth_a = _evaluate_truth(n, form_type, indices_set, a)
        flip_mask = 1 << (n - 1 - pos)
        a2 = a ^ flip_mask
        truth_a2 = _evaluate_truth(n, form_type, indices_set, a2)
        if truth_a != truth_a2:
            count += 1
    return count

def adjacency_count_general(n: int, form_type: str, indices: List[int]) -> int:
    """
    Count unordered pairs of satisfying assignments with Hamming distance 1.
    """
    total = 1 << n
    indices_set = set(indices)
    if form_type == 'PDNF':
        sat = set(indices_set)
    else:
        sat = set(i for i in range(total) if i not in indices_set)
    cnt = 0
    for a in sat:
        for k in range(n):
            b = a ^ (1 << (n - 1 - k))
            if b in sat and b > a:
                cnt += 1
    return cnt

def verify_uniqueness(n: int, form_type: str, indices: List[int]) -> bool:
    """
    Uniqueness/consistency validator:
    - Check classification equals what satisfying count implies.
    - Ensures deterministic outputs.
    """
    sat_count = count_satisfying_assignments_general(n, form_type, indices)
    total = 1 << n
    if sat_count == total:
        expected = '[[T]]'
    elif sat_count == 0:
        expected = '[[U]]'
    else:
        expected = '[[S]]'
    actual = classify_formula_general(n, form_type, indices)
    return actual == expected