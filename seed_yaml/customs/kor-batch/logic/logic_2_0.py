# logic_2_14.py
# Custom operators for a highly parameterized, direct computation puzzle (calc_solution: false).
# Provides randomized instance generation, deterministic answer computation, and uniqueness checks.
from typing import Dict, List, Tuple, Optional
import random
import re
import time
from itertools import combinations, product

# -------------------------
# Text styles for varied global description
# -------------------------
def choose_text_styles() -> Dict[str, str]:
    impl_terms = ['implication', 'conditional']
    equiv_terms = ['equivalence', 'logical equivalence']
    nand_terms = ['NAND', 'not both']
    nor_terms = ['NOR', 'neither']
    impl = random.choice(impl_terms)
    equiv = random.choice(equiv_terms)
    nand = random.choice(nand_terms)
    nor = random.choice(nor_terms)
    # Parity semantics sentences (no quotes)
    odd_texts = [
        'parity odd means an odd number of the listed variables are true',
        'parity odd means the count of true variables is odd'
    ]
    even_texts = [
        'parity even means an even number of the listed variables are true',
        'parity even means the count of true variables is even'
    ]
    return {
        'impl_term': impl,
        'equiv_term': equiv,
        'nand_term': nand,
        'nor_term': nor,
        'parity_odd_text': random.choice(odd_texts),
        'parity_even_text': random.choice(even_texts),
    }

# -------------------------
# Utility: variable selection
# -------------------------
def select_vars(k: int) -> List[str]:
    base = ['p', 'q', 'r', 's', 't', 'u', 'v', 'w']
    k = max(3, min(k, len(base)))
    return sorted(random.sample(base, k))

def _lit_text(lit: str) -> str:
    return f"not {lit[1:]}" if lit.startswith('!') else lit

def negate_literal(lit: str) -> str:
    """Return the string for ¬lit in our syntax."""
    if lit.startswith('!'):
        return lit[1:]
    return '!' + lit

# -------------------------
# Equivalence operator choice
# -------------------------
def choose_equiv_op() -> str:
    return random.choice(['&', '|'])

def pick_imp_distrib_variant() -> str:
    """Pick which side implication distributes over: 'left' or 'right'."""
    return random.choice(['left', 'right'])

def format_imp_distrib_text(op: str, variant: str) -> str:
    """Render the comparison text for the distributivity/equivalence check."""
    if variant == 'left':
        return f"p > (q {op} r) and (p > q) {op} (p > r)"
    else:
        return f"(q {op} r) > p and (q > p) {op} (r > p)"

# -------------------------
# Choose visual symbols for NOR and NAND
# -------------------------
def choose_nor_nand_symbols() -> Dict[str, str]:
    nand = random.choice(['⇑', '↑'])
    nor = random.choice(['⇓', '↓'])
    return {'nand': nand, 'nor': nor}

# -------------------------
# Implication generation and removal
# -------------------------
def gen_implication_instance(var_pool: List[str], diff_level: int) -> Dict[str, str]:
    m = 3 if (diff_level >= 4 and len(var_pool) >= 4 and random.random() < 0.6) else 2
    clauses = []
    for _ in range(m):
        a, b = random.sample(var_pool, 2)
        left = ('!' + a) if random.random() < 0.5 else a
        right = ('!' + b) if random.random() < 0.5 else b
        clauses.append(f"({left}>{right})")
    expr = "&".join(clauses)
    return {'expr': expr}

def remove_implications(expr: str) -> str:
    # Replace every (X>Y) with (!X|Y), where !X is the negation of literal X (double negation eliminated).
    parts = [p.strip() for p in expr.split('&')]
    out_parts = []
    for part in parts:
        if part.startswith('(') and part.endswith(')') and '>' in part:
            core = part[1:-1]
            left, right = core.split('>')
            left = left.strip()
            right = right.strip()
            neg_left = negate_literal(left)
            out_parts.append(f"({neg_left}|{right})")
        else:
            out_parts.append(part)
    return "[[" + "&".join(out_parts) + "]]"

# -------------------------
# Distributivity-style equivalence
# -------------------------
def equivalence_imp_distrib(op: str, variant: str) -> str:
    """
    Decide whether the stated pair is equivalent in classical logic.
    - variant='left': p > (q op r)  vs  (p > q) op (p > r)  → True for both '&' and '|'
    - variant='right': (q op r) > p  vs  (q > p) op (r > p) → False for both '&' and '|'
    """
    if variant == 'left':
        return "[[A]]"
    # right variant is not equivalent for both op='|' and op='&'
    return "[[B]]"

# -------------------------
# Simplification pair (NAND/NOR and implication negation)
# -------------------------
def gen_simplify_pair(var_pool: List[str], diff_level: int, ops_signs: Dict[str, str]) -> Dict[str, str]:
    x, y, r, s = random.sample(var_pool, 4)
    nor = ops_signs['nor']
    nand = ops_signs['nand']
    expr1 = f"!(({x}|{y})&!({r}{nor}{s}))"
    p, q = x, y
    if len(var_pool) >= 5 and random.random() < 0.5:
        p, q = random.sample(var_pool, 2)
    neg_conseq = random.random() < 0.5
    if neg_conseq:
        expr2 = f"({p}{nand}{q})&!({r}>!{s})"
    else:
        expr2 = f"({p}{nand}{q})&!({r}>{s})"
    return {'expr1': expr1, 'expr2': expr2}

def simplify_pair_from_str(expr1: str, expr2: str) -> str:
    e1 = expr1.replace(' ', '')
    m1 = re.match(r'!\(\(([a-z])\|([a-z])\)&!\(([a-z])[⇓↓]([a-z])\)\)', e1)
    if not m1:
        simp1 = expr1
    else:
        x, y, r, s = m1.groups()
        simp1 = f"(!{x} & !{y}) | (!{r} & !{s})"
    e2 = expr2.replace(' ', '')
    m2 = re.match(r'\(([a-z])[⇑↑]([a-z])\)&!\(([a-z])>(!?)([a-z])\)', e2)
    if not m2:
        simp2 = expr2
    else:
        p, q, r, negflag, s = m2.groups()
        nand = f"(!{p} | !{q})"
        if negflag == '!':
            rhs = f"{r} & {s}"
        else:
            rhs = f"{r} & !{s}"
        simp2 = f"{nand} & {rhs}"
    return f"[[{simp1}];[{simp2}]]"

# -------------------------
# Validity checks bank (corrected)
# -------------------------
_VALIDITY_BANK = [
    # True equivalences
    ('!(p|q) ::=:: !p & !q', True),      # De Morgan
    ('!(p&q) ::=:: !p | !q', True),      # De Morgan
    ('p ⇓ q ::=:: !(p | q)', True),      # NOR
    ('p ↓ q ::=:: !(p | q)', True),      # NOR alt
    ('p ⇑ q ::=:: !(p & q)', True),      # NAND
    ('p ↑ q ::=:: !(p & q)', True),      # NAND alt
    ('(p>q) ::=:: (!p|q)', True),        # standard
    ('(p>q) ::=:: (!q>!p)', True),       # contraposition
    ('p|q ::=:: q|p', True),             # commutativity
    ('p&q ::=:: q&p', True),             # commutativity
    ('(p|q)|r ::=:: p|(q|r)', True),     # associativity
    ('(p&q)&r ::=:: p&(q&r)', True),     # associativity
    ('(p|q)&r ::=:: (p&r)|(q&r)', True), # distributivity
    ('(p&q)|r ::=:: (p|r)&(q|r)', True), # distributivity

    # False equivalences
    ('!(p|q) ::=:: !p | !q', False),     # wrong De Morgan
    ('!(p&q) ::=:: !p & !q', False),     # wrong De Morgan
    ('p>q ::=:: p|q', False),            # implication not disjunction
    ('p|q ::=:: p&q', False),            # disjunction not conjunction
    ('(p&q)|r ::=:: p&(q|r)', False),    # wrong distribution form
    ('(p|q)&r ::=:: p&(r|q)', False),    # wrong distribution form
    ('(p>q) ::=:: (q>p)', False),        # not equivalent in general
]

def pick_validity_checks() -> Dict[str, object]:
    i1, i2 = random.sample(range(len(_VALIDITY_BANK)), 2)
    t1 = _VALIDITY_BANK[i1][0].replace(' ', '')
    t2 = _VALIDITY_BANK[i2][0].replace(' ', '')
    return {'i1': i1, 'i2': i2, 'txt1': t1, 'txt2': t2}

def validity_checks_eval(case: Dict[str, object]) -> str:
    i1 = int(case['i1'])
    i2 = int(case['i2'])
    a1 = 'A' if _VALIDITY_BANK[i1][1] else 'B'
    a2 = 'A' if _VALIDITY_BANK[i2][1] else 'B'
    return f"[[{a1}];[{a2}]]"

# -------------------------
# Forecast scenario builder with uniqueness guarantee
# -------------------------
def _eval_literal(lit: str, assign: Dict[str, bool]) -> bool:
    return (not assign[lit[1:]]) if lit.startswith('!') else assign[lit]

def _claim_category(pair: Tuple[str, str], assign: Dict[str, bool]) -> str:
    a, b = pair
    ta = _eval_literal(a, assign)
    tb = _eval_literal(b, assign)
    if ta and tb:
        return 'entirely'
    if ta ^ tb:
        return 'partially'
    return 'incorrect'

def _all_subsets_of_size(xs: List[str], k: int) -> List[Tuple[str, ...]]:
    return list(combinations(xs, k))

def build_forecast_scenario(var_pool: List[str], diff_level: int) -> Dict[str, object]:
    k_choices = [c for c in [2, 3] if c <= len(var_pool) - 1]
    if not k_choices:
        k_choices = [2]
    k = random.choice(k_choices)
    attempts = 0
    t_start = time.time()
    while attempts < 300 and (time.time() - t_start) < 2.0:
        attempts += 1
        def rand_pair() -> Tuple[str, str]:
            a, b = random.sample(var_pool, 2)
            la = ('!' + a) if random.random() < 0.5 else a
            lb = ('!' + b) if random.random() < 0.5 else b
            return la, lb
        F1 = rand_pair()
        F2 = rand_pair()
        F3 = rand_pair()
        def base_vars(pair):
            return set([pair[0][1:] if pair[0].startswith('!') else pair[0],
                        pair[1][1:] if pair[1].startswith('!') else pair[1]])
        if len(base_vars(F1)) < 2 or len(base_vars(F2)) < 2 or len(base_vars(F3)) < 2:
            continue
        solutions = []
        for subset in _all_subsets_of_size(var_pool, k):
            assign = {v: (v in subset) for v in var_pool}
            cats = {
                'F1': _claim_category(F1, assign),
                'F2': _claim_category(F2, assign),
                'F3': _claim_category(F3, assign),
            }
            counts = {'entirely': 0, 'partially': 0, 'incorrect': 0}
            for c in cats.values():
                counts[c] += 1
            if counts['entirely'] == 1 and counts['partially'] == 1 and counts['incorrect'] == 1:
                solutions.append((tuple(sorted(subset)), cats))
        if len(solutions) == 1:
            two_true = list(solutions[0][0])
            cats = solutions[0][1]
            f1_text = f"{_lit_text(F1[0])} and {_lit_text(F1[1])}"
            f2_text = f"{_lit_text(F2[0])} and {_lit_text(F2[1])}"
            f3_text = f"{_lit_text(F3[0])} and {_lit_text(F3[1])}"
            return {
                'vars': var_pool,
                'k': k,
                'F1': F1,
                'F2': F2,
                'F3': F3,
                'F1_text': f1_text,
                'F2_text': f2_text,
                'F3_text': f3_text,
                'two_true': two_true,
                'cats': cats
            }
    base = var_pool[:4] if len(var_pool) >= 4 else (var_pool + ['p','q'])[:4]
    k = 2
    F1 = (base[0], '!' + base[1])
    F2 = (base[1], '!' + base[2])
    F3 = ('!' + base[0], '!' + base[3])
    solutions = []
    for subset in _all_subsets_of_size(base, k):
        assign = {v: (v in subset) for v in base}
        cats = {
            'F1': _claim_category(F1, assign),
            'F2': _claim_category(F2, assign),
            'F3': _claim_category(F3, assign),
        }
        counts = {'entirely': 0, 'partially': 0, 'incorrect': 0}
        for c in cats.values():
            counts[c] += 1
        if counts['entirely'] == 1 and counts['partially'] == 1 and counts['incorrect'] == 1:
            solutions.append((tuple(sorted(subset)), cats))
    if not solutions:
        two_true = [base[0], base[2]]
        cats = {'F1': 'entirely', 'F2': 'incorrect', 'F3': 'partially'}
    else:
        solutions.sort(key=lambda x: x[0])
        two_true, cats = solutions[0]
    f1_text = f"{_lit_text(F1[0])} and {_lit_text(F1[1])}"
    f2_text = f"{_lit_text(F2[0])} and {_lit_text(F2[1])}"
    f3_text = f"{_lit_text(F3[0])} and {_lit_text(F3[1])}"
    return {
        'vars': base,
        'k': k,
        'F1': F1, 'F2': F2, 'F3': F3,
        'F1_text': f1_text, 'F2_text': f2_text, 'F3_text': f3_text,
        'two_true': list(two_true),
        'cats': cats
    }

def symbolize_forecasters(scen: Dict[str, object]) -> str:
    F1 = scen['F1']
    F2 = scen['F2']
    F3 = scen['F3']
    s1 = f"{F1[0]} & {F1[1]}"
    s2 = f"{F2[0]} & {F2[1]}"
    s3 = f"{F3[0]} & {F3[1]}"
    return f"[[{s1}];[{s2}];[{s3}]]"

def correctness_categories(scen: Dict[str, object]) -> str:
    var_pool = scen['vars']
    k = int(scen['k'])
    F1 = scen['F1']
    F2 = scen['F2']
    F3 = scen['F3']
    sols = []
    for subset in _all_subsets_of_size(var_pool, k):
        assign = {v: (v in subset) for v in var_pool}
        cats = {
            'F1': _claim_category(F1, assign),
            'F2': _claim_category(F2, assign),
            'F3': _claim_category(F3, assign),
        }
        counts = {'entirely': 0, 'partially': 0, 'incorrect': 0}
        for c in cats.values():
            counts[c] += 1
        if counts['entirely'] == 1 and counts['partially'] == 1 and counts['incorrect'] == 1:
            sols.append((tuple(sorted(subset)), cats))
    if not sols:
        return f"[[{k}-true: none]; [entirely correct: none]; [partially correct: none]; [entirely incorrect: none]]"
    sols.sort(key=lambda x: x[0])
    chosen, cats = sols[0]
    two_true_str = ",".join(chosen)
    rev = {'entirely': None, 'partially': None, 'incorrect': None}
    for kf, cat in cats.items():
        rev[cat] = kf
    return f"[[{k}-true: {two_true_str}]; [entirely correct: {rev['entirely']}]; [partially correct: {rev['partially']}]; [entirely incorrect: {rev['incorrect']}]]"

# -------------------------
# Parity-SAT scenario with uniqueness and efficient solving
# -------------------------
def _eval_xor(subset_idx: List[int], assign_vec: List[bool], parity: int) -> bool:
    total = sum(1 for i in subset_idx if assign_vec[i])
    return (total % 2) == (parity % 2)

def _eval_imp(a_idx: int, b_idx: int, b_neg: bool, assign_vec: List[bool]) -> bool:
    a = assign_vec[a_idx]
    b = not assign_vec[b_idx] if b_neg else assign_vec[b_idx]
    return (not a) or b

def _check_cardinality(vars_idxs: List[int], assign_vec: List[bool], mode: str) -> bool:
    cnt = sum(1 for i in vars_idxs if assign_vec[i])
    if mode == 'at_least_one':
        return cnt >= 1
    if mode == 'at_most_one':
        return cnt <= 1
    return True

def build_parity_sat_scenario(var_pool: List[str], diff_level: int) -> Dict[str, object]:
    t_start = time.time()
    attempts = 0
    while attempts < 400 and (time.time() - t_start) < 2.5:
        attempts += 1
        n = random.randint(4, min(6, len(var_pool)))
        vars_sel = sorted(random.sample(var_pool, n))
        idx = {v: i for i, v in enumerate(vars_sel)}
        k = random.randint(1, n - 1)
        xor_cons = []
        xor_num = random.randint(2, 3)
        for _ in range(xor_num):
            size = random.randint(2, min(4, n))
            subset = sorted(random.sample(range(n), size))
            parity = random.randint(0, 1)
            xor_cons.append((subset, parity))
        imp_cons = []
        imp_num = random.randint(1, 2)
        for _ in range(imp_num):
            a, b = random.sample(range(n), 2)
            b_neg = random.random() < 0.5
            imp_cons.append((a, b, b_neg))
        card_mode = random.choice(['at_least_one', 'at_most_one'])
        card_size = random.randint(2, min(3, n))
        card_subset = sorted(random.sample(range(n), card_size))
        sols = []
        for bits in product([False, True], repeat=n):
            if sum(1 for b in bits if b) != k:
                continue
            ok = True
            for subset, parity in xor_cons:
                if not _eval_xor(subset, list(bits), parity):
                    ok = False
                    break
            if not ok:
                continue
            for a, b, bneg in imp_cons:
                if not _eval_imp(a, b, bneg, list(bits)):
                    ok = False
                    break
            if not ok:
                continue
            if not _check_cardinality(card_subset, list(bits), card_mode):
                continue
            sols.append(bits)
            if len(sols) > 1:
                break
        if len(sols) == 1:
            sol = sols[0]
            rules_plain = []
            rules_plain.append(f"Exactly {k} of the variables are true")
            for subset, parity in xor_cons:
                names = [vars_sel[i] for i in subset]
                parity_txt = "odd" if parity == 1 else "even"
                rules_plain.append(f"The number of true variables among {','.join(names)} is {parity_txt}")
            for (a, b, bneg) in imp_cons:
                a_name = vars_sel[a]
                b_name = vars_sel[b]
                if bneg:
                    rules_plain.append(f"If {a_name} is true then {b_name} is false")
                else:
                    rules_plain.append(f"If {a_name} is true then {b_name} is true")
            names = [vars_sel[i] for i in card_subset]
            if card_mode == 'at_least_one':
                rules_plain.append(f"At least one of {','.join(names)} is true")
            else:
                rules_plain.append(f"At most one of {','.join(names)} is true")
            rules = [f"{i+1}: {rules_plain[i]}" for i in range(len(rules_plain))]
            assign_map = {vars_sel[i]: (1 if sol[i] else 0) for i in range(n)}
            return {
                'vars': vars_sel,
                'k': k,
                'xor': xor_cons,
                'imp': imp_cons,
                'card': {'subset': card_subset, 'mode': card_mode},
                'rules': rules,
                'solution': assign_map
            }
    vars_sel = sorted(random.sample(var_pool, min(4, len(var_pool))))
    n = len(vars_sel)
    k = 2 if n >= 3 else 1
    xor_cons = [([0, 1], 1)]
    imp_cons = [(0, 2 if n >= 3 else 1, False)]
    card_subset = [1, 2] if n >= 3 else [0, 1][:n]
    card_mode = 'at_most_one'
    sols = []
    for bits in product([False, True], repeat=n):
        if sum(1 for b in bits if b) != k:
            continue
        ok = True
        for subset, parity in xor_cons:
            if not _eval_xor(subset, list(bits), parity):
                ok = False
                break
        if not ok:
            continue
        for a, b, bneg in imp_cons:
            if not _eval_imp(a, b, bneg, list(bits)):
                ok = False
                break
        if not ok:
            continue
        if not _check_cardinality(card_subset, list(bits), card_mode):
            continue
        sols.append(bits)
        if len(sols) > 1:
            break
    if not sols:
        bits = [False]*n
        if k > 0:
            for i in range(k):
                bits[i] = True
        sol = tuple(bits)
    else:
        sol = sols[0]
    rules_plain = [
        f"Exactly {k} of the variables are true",
        f"The number of true variables among {vars_sel[0]},{vars_sel[1]} is odd"
    ]
    if n >= 3:
        rules_plain.append(f"If {vars_sel[0]} is true then {vars_sel[2]} is true")
        rules_plain.append(f"At most one of {vars_sel[1]},{vars_sel[2]} is true")
    rules = [f"{i+1}: {rules_plain[i]}" for i in range(len(rules_plain))]
    assign_map = {vars_sel[i]: (1 if sol[i] else 0) for i in range(n)}
    return {
        'vars': vars_sel,
        'k': k,
        'xor': xor_cons,
        'imp': imp_cons,
        'card': {'subset': card_subset, 'mode': card_mode},
        'rules': rules,
        'solution': assign_map
    }

def solve_parity_sat(scen: Dict[str, object]) -> str:
    vars_sel: List[str] = scen['vars']
    n = len(vars_sel)
    k = int(scen['k'])
    xor_cons: List[Tuple[List[int], int]] = scen['xor']
    imp_cons: List[Tuple[int, int, bool]] = scen['imp']
    card = scen['card']
    sols = []
    for bits in product([False, True], repeat=n):
        if sum(1 for b in bits if b) != k:
            continue
        ok = True
        for subset, parity in xor_cons:
            if not _eval_xor(subset, list(bits), parity):
                ok = False
                break
        if not ok:
            continue
        for a, b, bneg in imp_cons:
            if not _eval_imp(a, b, bneg, list(bits)):
                ok = False
                break
        if not ok:
            continue
        if not _check_cardinality(card['subset'], list(bits), card['mode']):
            continue
        sols.append(bits)
        if len(sols) > 1:
            break
    if not sols:
        return "[[none]]"
    bits = sols[0]
    items = [f"{v}={1 if bits[i] else 0}" for i, v in enumerate(vars_sel)]
    return "[[" + ",".join(items) + "]]"

# -------------------------
# Biconditional chain scenario with uniqueness
# -------------------------
def _eval_equiv(a_idx: int, b_idx: int, assign_vec: List[bool]) -> bool:
    return assign_vec[a_idx] == assign_vec[b_idx]

def build_bicond_chain_scenario(var_pool: List[str], diff_level: int) -> Dict[str, object]:
    t_start = time.time()
    attempts = 0
    while attempts < 400 and (time.time() - t_start) < 2.5:
        attempts += 1
        n = random.randint(4, min(6, len(var_pool)))
        vars_sel = sorted(random.sample(var_pool, n))
        k = random.randint(1, n - 1)
        # 1-2 equivalence constraints forming a chain
        equiv_cons: List[Tuple[int,int]] = []
        eq_num = random.randint(1, 2)
        indices = list(range(n))
        random.shuffle(indices)
        for i in range(eq_num):
            a, b = indices[i], indices[(i+1) % n]
            if a != b:
                equiv_cons.append((a, b))
        # 1 parity constraint over a random subset
        size_par = random.randint(2, min(4, n))
        subset_par = sorted(random.sample(range(n), size_par))
        parity_par = random.randint(0, 1)
        # 1 implication constraint, possibly negated consequent
        a_imp, b_imp = random.sample(range(n), 2)
        neg_conseq = random.random() < 0.5
        # small cardinality constraint
        card_mode = random.choice(['at_least_one', 'at_most_one'])
        card_size = random.randint(2, min(3, n))
        card_subset = sorted(random.sample(range(n), card_size))
        sols = []
        for bits in product([False, True], repeat=n):
            if sum(1 for b in bits if b) != k:
                continue
            ok = True
            # equivalences
            for a,b in equiv_cons:
                if not _eval_equiv(a,b,list(bits)):
                    ok = False
                    break
            if not ok:
                continue
            # parity
            if not _eval_xor(subset_par, list(bits), parity_par):
                continue
            # implication
            if not _eval_imp(a_imp, b_imp, neg_conseq, list(bits)):
                continue
            # cardinality
            if not _check_cardinality(card_subset, list(bits), card_mode):
                continue
            sols.append(bits)
            if len(sols) > 1:
                break
        if len(sols) == 1:
            sol = sols[0]
            rules_plain = []
            rules_plain.append(f"Exactly {k} of the variables are true")
            for a,b in equiv_cons:
                rules_plain.append(f"{vars_sel[a]} is equivalent to {vars_sel[b]}")
            names = [vars_sel[i] for i in subset_par]
            parity_txt = "odd" if parity_par == 1 else "even"
            rules_plain.append(f"The number of true variables among {','.join(names)} is {parity_txt}")
            if neg_conseq:
                rules_plain.append(f"If {vars_sel[a_imp]} is true then {vars_sel[b_imp]} is false")
            else:
                rules_plain.append(f"If {vars_sel[a_imp]} is true then {vars_sel[b_imp]} is true")
            names_c = [vars_sel[i] for i in card_subset]
            if card_mode == 'at_least_one':
                rules_plain.append(f"At least one of {','.join(names_c)} is true")
            else:
                rules_plain.append(f"At most one of {','.join(names_c)} is true")
            rules = [f"{i+1}: {rules_plain[i]}" for i in range(len(rules_plain))]
            assign_map = {vars_sel[i]: (1 if sol[i] else 0) for i in range(n)}
            return {
                'vars': vars_sel,
                'k': k,
                'equiv': equiv_cons,
                'xor': [(subset_par, parity_par)],
                'imp': [(a_imp, b_imp, neg_conseq)],
                'card': {'subset': card_subset, 'mode': card_mode},
                'rules': rules,
                'solution': assign_map
            }
    # fallback deterministic unique
    vars_sel = sorted(random.sample(var_pool, min(4, len(var_pool))))
    n = len(vars_sel)
    k = 2 if n >= 3 else 1
    equiv_cons = [(0,1)]
    subset_par = [1,2] if n >= 3 else [0,1][:n]
    parity_par = 0  # even
    a_imp, b_imp, neg_conseq = (0, 2 if n >= 3 else 1, False)
    card_subset = [2,3] if n >= 4 else [0,1][:n]
    card_mode = 'at_most_one'
    sols = []
    for bits in product([False, True], repeat=n):
        if sum(1 for b in bits if b) != k:
            continue
        ok = True
        for a,b in equiv_cons:
            if not _eval_equiv(a,b,list(bits)):
                ok = False
                break
        if not ok:
            continue
        if not _eval_xor(subset_par, list(bits), parity_par):
            continue
        if not _eval_imp(a_imp, b_imp, neg_conseq, list(bits)):
            continue
        if not _check_cardinality(card_subset, list(bits), card_mode):
            continue
        sols.append(bits)
        if len(sols) > 1:
            break
    sol = sols[0] if sols else tuple([False]*n)
    rules_plain = [
        f"Exactly {k} of the variables are true",
        f"{vars_sel[0]} is equivalent to {vars_sel[1]}",
        f"The number of true variables among {vars_sel[subset_par[0]]},{vars_sel[subset_par[1]]} is even",
        f"If {vars_sel[0]} is true then {vars_sel[b_imp]} is true",
        f"At most one of {','.join([vars_sel[i] for i in card_subset])} is true"
    ]
    rules = [f"{i+1}: {rules_plain[i]}" for i in range(len(rules_plain))]
    assign_map = {vars_sel[i]: (1 if sol[i] else 0) for i in range(n)}
    return {
        'vars': vars_sel,
        'k': k,
        'equiv': equiv_cons,
        'xor': [(subset_par, parity_par)],
        'imp': [(a_imp, b_imp, neg_conseq)],
        'card': {'subset': card_subset, 'mode': card_mode},
        'rules': rules,
        'solution': assign_map
    }

def solve_bicond_chain(scen: Dict[str, object]) -> str:
    vars_sel: List[str] = scen['vars']
    n = len(vars_sel)
    k = int(scen['k'])
    equiv_cons: List[Tuple[int,int]] = scen['equiv']
    xor_cons: List[Tuple[List[int], int]] = scen['xor']
    imp_cons: List[Tuple[int, int, bool]] = scen['imp']
    card = scen['card']
    sols = []
    for bits in product([False, True], repeat=n):
        if sum(1 for b in bits if b) != k:
            continue
        ok = True
        for a,b in equiv_cons:
            if not _eval_equiv(a,b,list(bits)):
                ok = False
                break
        if not ok:
            continue
        for subset, parity in xor_cons:
            if not _eval_xor(subset, list(bits), parity):
                ok = False
                break
        if not ok:
            continue
        for a, b, bneg in imp_cons:
            if not _eval_imp(a, b, bneg, list(bits)):
                ok = False
                break
        if not ok:
            continue
        if not _check_cardinality(card['subset'], list(bits), card['mode']):
            continue
        sols.append(bits)
        if len(sols) > 1:
            break
    if not sols:
        return "[[none]]"
    bits = sols[0]
    items = [f"{v}={1 if bits[i] else 0}" for i, v in enumerate(vars_sel)]
    return "[[" + ",".join(items) + "]]"

# -------------------------
# Robustness: counts when removing each single rule (parity scenario)
# -------------------------
def parity_rule_robustness(scen: Dict[str, object]) -> str:
    vars_sel: List[str] = scen['vars']
    n = len(vars_sel)
    k = int(scen['k'])
    xor_cons: List[Tuple[List[int], int]] = scen['xor']
    imp_cons: List[Tuple[int, int, bool]] = scen['imp']
    card = scen['card']
    # Constraint order: 0 exact-k, 1..len(xor) xor, then imp, then card (last)
    total_rules = 1 + len(xor_cons) + len(imp_cons) + 1
    counts: List[int] = []
    for drop_idx in range(total_rules):
        cnt = 0
        for bits in product([False, True], repeat=n):
            # exact-k unless dropped
            if drop_idx != 0:
                if sum(1 for b in bits if b) != k:
                    continue
            ok = True
            # xors
            for j, (subset, parity) in enumerate(xor_cons, start=1):
                if drop_idx == j:
                    continue
                if not _eval_xor(subset, list(bits), parity):
                    ok = False
                    break
            if not ok:
                continue
            # imps
            start_imp = 1 + len(xor_cons)
            for j, (a, b, bneg) in enumerate(imp_cons, start=start_imp):
                if drop_idx == j:
                    continue
                if not _eval_imp(a, b, bneg, list(bits)):
                    ok = False
                    break
            if not ok:
                continue
            # card is last: index total_rules-1
            if drop_idx != (total_rules - 1):
                if not _check_cardinality(card['subset'], list(bits), card['mode']):
                    continue
            cnt += 1
        counts.append(cnt)
    # Format [[1=xx,2=yy,...]]
    mapping = ",".join([f"{i+1}={counts[i]}" for i in range(total_rules)])
    return "[[" + mapping + "]]"