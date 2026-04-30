# logic_3_0.py
import random
import time
from typing import List, Dict, Tuple, Set, Optional

# -----------------------------
# Low-level encoding utilities
# -----------------------------
def _hex_of(i: int) -> str:
    return format(i, 'X')

def _sorted_unique(indices: List[int]) -> List[int]:
    # Defensive normalization: sort ascending, remove duplicates
    return sorted(set(indices))

def _m_notation(indices: List[int]) -> str:
    # Notation for PDNF indices: ensure ascending order for display robustness
    idxs = _sorted_unique(indices)
    return '∨'.join([f"m{_hex_of(i)}" for i in idxs])

def _M_notation(indices: List[int], op: str = '^') -> str:
    # Notation for PCNF indices: ensure ascending order for display robustness
    idxs = _sorted_unique(indices)
    return op.join([f"M{_hex_of(i)}" for i in idxs])

def _index_from_assignment(var_order: List[str], assignment: Dict[str, int]) -> int:
    bits = ''.join(str(assignment[v]) for v in var_order)
    return int(bits, 2)

def _index_for_conj_term(var_order: List[str], literals: Dict[str, bool]) -> int:
    assignment = {v: (1 if literals[v] else 0) for v in var_order}
    return _index_from_assignment(var_order, assignment)

def _index_for_disj_term_false(var_order: List[str], literals: Dict[str, bool]) -> int:
    assignment = {v: (0 if literals[v] else 1) for v in var_order}
    return _index_from_assignment(var_order, assignment)

def _conj_text(var_order: List[str], literals: Dict[str, bool], and_sym: str = '^') -> str:
    parts = [('' if literals[v] else '¬') + v for v in var_order]
    return and_sym.join(parts)

def _disj_text(var_order: List[str], literals: Dict[str, bool], or_sym: str = '∨') -> str:
    parts = [('' if literals[v] else '¬') + v for v in var_order]
    return or_sym.join(parts)

def _lits_from_index(var_order: List[str], idx: int) -> Dict[str, bool]:
    n = len(var_order)
    bits = format(idx, f'0{n}b')
    return {v: (bits[i] == '1') for i, v in enumerate(var_order)}

def _pdnf_text_from_indices(var_order: List[str], indices: List[int]) -> str:
    idxs = _sorted_unique(indices)
    terms = [_conj_text(var_order, _lits_from_index(var_order, i)) for i in idxs]
    return '∨'.join(terms)

def _pcnf_text_from_indices(var_order: List[str], indices: List[int]) -> str:
    idxs = _sorted_unique(indices)
    clauses = []
    for idx in idxs:
        lits = _lits_from_index(var_order, idx)
        inv = {v: (not lits[v]) for v in var_order}
        clauses.append(f"({_disj_text(var_order, inv)})")
    return '^'.join(clauses)

def _hamming_distance(a_bits: str, b_bits: str) -> int:
    return sum(1 for x, y in zip(a_bits, b_bits) if x != y)

def _bits_of_index(idx: int, n: int) -> str:
    return format(idx, f'0{n}b')

# -----------------------------
# Randomized generators
# -----------------------------
def gen_var_order(k: int) -> List[str]:
    base = ['p', 'q', 'r', 's']
    pool = base[:k]
    return random.sample(pool, k)

def gen_paired_conj(var_order: List[str]) -> Dict:
    assign1 = {v: random.choice([0, 1]) for v in var_order}
    flip_var = var_order[-1]
    assign2 = assign1.copy()
    assign2[flip_var] = 1 - assign2[flip_var]
    lit1 = {v: (assign1[v] == 1) for v in var_order}
    lit2 = {v: (assign2[v] == 1) for v in var_order}
    i1 = _index_for_conj_term(var_order, lit1)
    i2 = _index_for_conj_term(var_order, lit2)
    and_sym = '^'
    t1 = _conj_text(var_order, lit1, and_sym=and_sym)
    t2 = _conj_text(var_order, lit2, and_sym=and_sym)
    return {
        'lits': [lit1, lit2],
        'indices': [i1, i2],         # 顺序为项1、项2（不排序，保持与题面严格对应）
        'text': f"{t1} 或 {t2}",
        'terms_text': f"{t1},{t2}",
        'first_text': t1
    }

def gen_paired_disj(var_order: List[str]) -> Dict:
    lit1 = {v: random.choice([True, False]) for v in var_order}
    flip_var = var_order[-1]
    lit2 = lit1.copy()
    lit2[flip_var] = not lit2[flip_var]
    j1 = _index_for_disj_term_false(var_order, lit1)
    j2 = _index_for_disj_term_false(var_order, lit2)
    or_sym = '∨'
    d1 = _disj_text(var_order, lit1, or_sym=or_sym)
    d2 = _disj_text(var_order, lit2, or_sym=or_sym)
    return {
        'lits': [lit1, lit2],
        'indices': [j1, j2],         # 顺序为项1、项2（不排序，保持与题面严格对应）
        'text': f"{d1} 且 {d2}",
        'terms_text': f"{d1},{d2}",
        'first_text': d1
    }

def gen_pdnf_terms(var_order: List[str], k: int) -> Dict:
    n = len(var_order)
    total = 2 ** n
    k = max(1, min(k, total))
    indices = sorted(random.sample(list(range(total)), k))
    expr_text = _pdnf_text_from_indices(var_order, indices)
    return {'indices': indices, 'text': expr_text}

def gen_pcnf_terms(var_order: List[str], k: int) -> Dict:
    n = len(var_order)
    total = 2 ** n
    k = max(1, min(k, total))
    indices = sorted(random.sample(list(range(total)), k))
    expr_text = _pcnf_text_from_indices(var_order, indices)
    return {'indices': indices, 'text': expr_text}

def gen_classify_term(var_order: List[str]) -> Dict:
    n = len(var_order)
    idx = random.randrange(0, 2 ** n)
    text = _pdnf_text_from_indices(var_order, [idx])
    return {'index': idx, 'text': text}

def gen_pdnf_mixed(var_order: List[str]) -> Dict:
    n = len(var_order)
    total = 2 ** n
    for _ in range(100):
        k = random.randint(2, min(5, total))
        indices = set(random.sample(list(range(total)), k))
        parities = {i % 2 for i in indices}
        if parities == {0, 1}:
            indices = _sorted_unique(list(indices))
            expr_text = _pdnf_text_from_indices(var_order, indices)
            return {'indices': indices, 'text': expr_text}
    # Fallback to ensure包含奇偶混合
    even = random.choice([i for i in range(total) if i % 2 == 0])
    odd = random.choice([i for i in range(total) if i % 2 == 1])
    extra_pool = [i for i in range(total) if i not in {even, odd}]
    k_extra = random.randint(0, min(3, len(extra_pool)))
    indices_list = [even, odd] + random.sample(extra_pool, k_extra)
    indices_list = _sorted_unique(indices_list)
    expr_text = _pdnf_text_from_indices(var_order, indices_list)
    return {'indices': indices_list, 'text': expr_text}

def gen_nf_expr(var_order: List[str], k_hint: Optional[int] = None) -> Dict:
    r = random.random()
    n = len(var_order)
    total = 2 ** n
    if k_hint is None:
        k = random.randint(1, min(6, total))
    else:
        k = max(1, min(k_hint, total))
    if r < 0.6:
        pd = gen_pdnf_terms(var_order, k)
        return {'kind': 'PDNF', 'indices': pd['indices'], 'text': pd['text']}
    elif r < 0.9:
        pc = gen_pcnf_terms(var_order, k)
        return {'kind': 'PCNF', 'indices': pc['indices'], 'text': pc['text']}
    else:
        # Neither：构造一个非规范表达式
        idx1 = random.randrange(0, total)
        idx2 = random.randrange(0, total)
        t1_full = _conj_text(var_order, _lits_from_index(var_order, idx1))
        parts = t1_full.split('^')
        if len(parts) > 1:
            parts.pop(random.randrange(0, len(parts)))
        t1_short = '^'.join(parts)
        t2 = _conj_text(var_order, _lits_from_index(var_order, idx2))
        text = f"{t1_short}∨{t2}"
        return {'kind': 'Neither', 'indices': [], 'text': text}

# -----------------------------
# Classification utilities
# -----------------------------
def classify_support(indices: List[int], n: int, is_pdnf: bool) -> str:
    letters: List[str] = []
    total = 2 ** n
    idx_set: Set[int] = set(indices)
    if len(idx_set) == total:
        letters.append('A')
    if len(idx_set) == 0:
        letters.append('B')
    if is_pdnf and len(idx_set) > 0:
        letters.append('C')
    if len(idx_set) > 0 and all(i % 2 == 0 for i in idx_set):
        letters.append('D')
    if len(idx_set) > 0 and all(i % 2 == 1 for i in idx_set):
        letters.append('E')
    if not letters:
        letters.append('F')
    order = {ch: i for i, ch in enumerate(['A', 'B', 'C', 'D', 'E', 'F'])}
    letters = sorted(set(letters), key=lambda x: order[x])
    return ''.join(letters)

# -----------------------------
# Answer functions (standardized tokens)
# -----------------------------
def ans_q1(var_order: Optional[List[str]] = None, pair_conj: Optional[Dict] = None) -> str:
    if var_order is None:
        var_order = gen_var_order(3)
    if pair_conj is None:
        pair_conj = gen_paired_conj(var_order)
    idxs = pair_conj['indices']  # 顺序严格保持为项1、项2
    terms_str = pair_conj['terms_text']
    # 记号顺序不可改变
    notation = '∨'.join([f"m{_hex_of(i)}" for i in idxs])
    return f"[[pairedconjunctiveterms:{terms_str}];[denoted:{notation}]]"

def ans_q2(var_order: Optional[List[str]] = None, pair_disj: Optional[Dict] = None) -> str:
    if var_order is None:
        var_order = gen_var_order(3)
    if pair_disj is None:
        pair_disj = gen_paired_disj(var_order)
    idxs = pair_disj['indices']  # 顺序严格保持为项1、项2
    terms_str = pair_disj['terms_text']
    notation = '^'.join([f"M{_hex_of(i)}" for i in idxs])
    return f"[[paireddisjunctiveterms:{terms_str}];[denoted:{notation}]]"

def ans_q3(var_order: Optional[List[str]] = None, classify_term: Optional[Dict] = None) -> str:
    if var_order is None:
        var_order = gen_var_order(3)
    if classify_term is None:
        classify_term = gen_classify_term(var_order)
    idx = classify_term['index']
    letters = classify_support([idx], len(var_order), is_pdnf=True)
    return f"[[{letters}]]"

def ans_q4(var_order: Optional[List[str]] = None, nf_expr: Optional[Dict] = None) -> str:
    if var_order is None:
        var_order = gen_var_order(3)
    if nf_expr is None:
        nf_expr = gen_nf_expr(var_order, None)
    kind = nf_expr.get('kind', 'Neither')
    if kind == 'PDNF':
        idxs = _sorted_unique(nf_expr['indices'])
        notation = _m_notation(idxs)
        return f"[[PDNF];[{notation}]]"
    elif kind == 'PCNF':
        idxs = _sorted_unique(nf_expr['indices'])
        notation = _M_notation(idxs, op='^')
        return f"[[PCNF];[{notation}]]"
    else:
        return f"[[Neither]]"

def ans_q5(var_order4: Optional[List[str]] = None) -> str:
    # 四元全体最小项（十六进制大写，升序）
    notation = '∨'.join([f"m{_hex_of(i)}" for i in range(16)])
    return f"[[{notation}]]"

def ans_q6(n_four: Optional[int] = 4) -> str:
    if n_four is None:
        n_four = 4
    even_count = 2 ** (n_four - 1)
    total = (2 ** even_count) - 1
    return f"[[{total}]]"

def ans_q7(var_order: Optional[List[str]] = None, pdnf_mixed: Optional[Dict] = None) -> str:
    if var_order is None:
        var_order = gen_var_order(3)
    if pdnf_mixed is None:
        pdnf_mixed = gen_pdnf_mixed(var_order)
    idxs = _sorted_unique(pdnf_mixed['indices'])
    notation = _m_notation(idxs)
    letters = classify_support(idxs, len(var_order), is_pdnf=True)
    return f"[[{notation}];[{letters}]]"

def ans_q8(var_order: Optional[List[str]] = None, nf_expr: Optional[Dict] = None) -> str:
    """
    若第4题为PCNF，输出其等价PDNF的m记号；否则输出[[None]]。
    等价PDNF的支持集为全集减去PCNF所含最大项的M索引集合。
    """
    if var_order is None:
        var_order = gen_var_order(3)
    if nf_expr is None:
        nf_expr = gen_nf_expr(var_order, None)
    kind = nf_expr.get('kind', 'Neither')
    if kind != 'PCNF':
        return '[[None]]'
    idxs_M = nf_expr.get('indices', [])
    n = len(var_order)
    total = 2 ** n
    pdnf_indices = _sorted_unique([i for i in range(total) if i not in set(idxs_M)])
    notation = _m_notation(pdnf_indices)
    return f"[[{notation}]]"

# -----------------------------
# Uniqueness and consistency validator
# -----------------------------
def unique_validate(var_order3: List[str],
                    var_order4: List[str],
                    var_order_nf: List[str],
                    pair_conj: Dict,
                    pair_disj: Dict,
                    classify_term: Dict,
                    nf_expr: Dict,
                    pdnf_mixed: Dict,
                    n_four: int) -> bool:
    start = time.perf_counter()
    try:
        # 时限保护
        if time.perf_counter() - start > 180.0:
            return False

        # 基本健壮性校验
        n3 = len(var_order3)
        if n3 < 2:
            return False

        # q1 校验：仅最右变量取反且文本顺序一致
        idxs_c = pair_conj.get('indices', [])
        if len(idxs_c) != 2:
            return False
        b0, b1 = _bits_of_index(idxs_c[0], n3), _bits_of_index(idxs_c[1], n3)
        if _hamming_distance(b0, b1) != 1:
            return False
        diff_pos = [i for i, (x, y) in enumerate(zip(b0, b1)) if x != y]
        if diff_pos != [n3 - 1]:
            return False
        t_c1 = _conj_text(var_order3, _lits_from_index(var_order3, idxs_c[0]))
        lits_flip = _lits_from_index(var_order3, idxs_c[0])
        last_var = var_order3[-1]
        lits_flip[last_var] = not lits_flip[last_var]
        t_c2_expected = _conj_text(var_order3, lits_flip)
        if pair_conj.get('first_text') != t_c1:
            return False
        if pair_conj.get('terms_text') != f"{t_c1},{t_c2_expected}":
            return False

        # q2 校验：仅最右变量取反且文本顺序一致
        idxs_d = pair_disj.get('indices', [])
        if len(idxs_d) != 2:
            return False
        b0, b1 = _bits_of_index(idxs_d[0], n3), _bits_of_index(idxs_d[1], n3)
        if _hamming_distance(b0, b1) != 1:
            return False
        diff_pos = [i for i, (x, y) in enumerate(zip(b0, b1)) if x != y]
        if diff_pos != [n3 - 1]:
            return False
        lit_d1 = _lits_from_index(var_order3, idxs_d[0])
        inv_d1 = {v: (not lit_d1[v]) for v in var_order3}
        d1_text = _disj_text(var_order3, inv_d1)
        lit_d2 = lit_d1.copy()
        last_var = var_order3[-1]
        lit_d2[last_var] = not lit_d2[last_var]
        inv_d2 = {v: (not lit_d2[v]) for v in var_order3}
        d2_text_expected = _disj_text(var_order3, inv_d2)
        if pair_disj.get('first_text') != d1_text:
            return False
        if pair_disj.get('terms_text') != f"{d1_text},{d2_text_expected}":
            return False

        # q3 校验：文本与索引一致
        idx = classify_term.get('index', None)
        if idx is None:
            return False
        text_one = _pdnf_text_from_indices(var_order3, [idx])
        if classify_term.get('text') != text_one:
            return False
        letters_c3 = classify_support([idx], n3, is_pdnf=True)
        if not letters_c3 or not isinstance(letters_c3, str):
            return False

        # q4 校验：NF表达式类型与文本一致
        n_nf = len(var_order_nf)
        if n_nf < 2 or n_nf > 4:
            return False
        kind = nf_expr.get('kind', 'Neither')
        if kind == 'PDNF':
            idxs_p = nf_expr.get('indices', [])
            if not idxs_p or not all(isinstance(i, int) for i in idxs_p):
                return False
            if nf_expr.get('text') != _pdnf_text_from_indices(var_order_nf, idxs_p):
                return False
        elif kind == 'PCNF':
            idxs_q = nf_expr.get('indices', [])
            if not idxs_q or not all(isinstance(i, int) for i in idxs_q):
                return False
            if nf_expr.get('text') != _pcnf_text_from_indices(var_order_nf, idxs_q):
                return False
        elif kind == 'Neither':
            t = nf_expr.get('text', '')
            if not isinstance(t, str) or len(t.strip()) == 0:
                return False
        else:
            return False

        # q7 校验：混合奇偶、文本一致
        idxs_m = pdnf_mixed.get('indices', [])
        if not idxs_m or {i % 2 for i in idxs_m} != {0, 1}:
            return False
        if pdnf_mixed.get('text') != _pdnf_text_from_indices(var_order_nf, idxs_m):
            return False

        # q6/q5 参数约束校验
        if n_four != 4:
            return False
        even_count = 2 ** (n_four - 1)
        total = (2 ** even_count) - 1
        if total != 255:
            return False

        if time.perf_counter() - start > 180.0:
            return False

        return True
    except Exception:
        return False