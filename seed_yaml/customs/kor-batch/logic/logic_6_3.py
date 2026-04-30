# filename: logic_6_0.py
import random
import string


def _choose_distinct(items, k):
    items = list(items)
    random.shuffle(items)
    return items[:k]


def gen_params(diff_level=1):
    """
    Generate randomized parameters, tokens, and per-subquestion predicate/relation selections.
    Returns a dict with:
      - integers: a, b, u, v, w, z
      - tokens: univ_sym ('∀'), exist_sym ('∃'), imp_sym ('→'), and_sym ('&')
      - domain_sym: 'D'
      - unary predicates: pF, pP, pG, pL (distinct uppercase letters except 'A','E')
      - binary relations: rR, rH (distinct uppercase letters)
      - ternary relations: rM, rN (distinct uppercase letters)
      - constants: const_main, const_aux
      - bound variables: var_x, var_y
      - Greek letters: eps_sym, lam_sym
      - selected predicate/relation for each subquestion: pU, rBin, pA, pB, pC, pD, p3_pred, p3_cond, r_forall, pAnte, pLam
      - example string: example (format-only, decoupled from actual parameters)
    """

    # Numeric pools based on difficulty
    if diff_level <= 1:
        pool_unary = list(range(2, 9))     # 2..8
        pool_binary = list(range(2, 10))   # 2..9
    elif diff_level == 2:
        pool_unary = list(range(2, 12))    # 2..11
        pool_binary = list(range(2, 13))   # 2..12
    else:
        pool_unary = list(range(2, 15))    # 2..14
        pool_binary = list(range(2, 16))   # 2..15

    a = random.choice(pool_unary)
    b = random.choice([x for x in pool_unary if x != a])

    u = random.choice(pool_binary)
    v = random.choice(pool_binary)

    # ensure (w,z) != (u,v) for diversity; w kept though no longer used in part1
    while True:
        w = random.choice(pool_binary)
        z = random.choice(pool_binary)
        if (w, z) != (u, v):
            break

    # Canonical tokens
    univ_sym = '∀'
    exist_sym = '∃'
    imp_sym = '→'
    and_sym = '&'

    # Predicate and relation letters (distinct uppercase, avoid 'A','E')
    upper_pool = [ch for ch in string.ascii_uppercase if ch not in ('A', 'E')]
    labels = _choose_distinct(upper_pool, 8)  # need 8 distinct labels
    pF, pP, pG, pL, rR, rH, rM, rN = labels

    # Constants and bound variables
    var_candidates = ['x', 'y', 't']
    var_x = random.choice(var_candidates)
    var_y = random.choice([vv for vv in var_candidates if vv != var_x])

    const_candidates = ['c', 'd', 's']
    const_main = random.choice(const_candidates)
    const_aux = const_main + '0'

    # Greek letters
    greek_pool = ['ε', 'η', 'θ', 'ι', 'κ', 'λ', 'μ', 'ν', 'ξ', 'ρ', 'σ', 'τ', 'υ', 'φ', 'χ', 'ψ']
    eps_sym, lam_sym = _choose_distinct(greek_pool, 2)

    domain_sym = 'D'

    # --- Selections for subquestions ---
    base_unaries = [pF, pP, pG, pL]
    pU = random.choice(base_unaries)
    rBin = random.choice([rR, rH])

    random.shuffle(base_unaries)
    pA, pB, pC, pD = base_unaries  # all distinct

    p3_pred = random.choice(base_unaries)
    p3_cond_candidates = [q for q in base_unaries if q != p3_pred]
    p3_cond = random.choice(p3_cond_candidates) if random.random() < 0.7 else random.choice(base_unaries)
    r_forall = random.choice([rH, rR])

    pAnte = random.choice(base_unaries)
    pLam_candidates = [q for q in base_unaries if q != pAnte]
    pLam = random.choice(pLam_candidates) if random.random() < 0.7 else random.choice(base_unaries)

    # --- Format-only Example string (updated: part1 second sentence uses conjunction antecedent) ---
    demo_univ = '∀'
    demo_exist = '∃'
    demo_imp = '→'
    demo_and = '&'
    demo_p1, demo_q1, demo_r1, demo_r2, demo_m, demo_n = 'P', 'Q', 'R', 'S', 'M', 'N'
    demo_x, demo_y = 'x', 'y'
    demo_eps, demo_lam = 'ε', 'λ'
    demo_c, demo_c0 = 'c', 'c0'
    # part1: second sentence now (R(3,4)&R(4,6))→R(3,6)
    ex1 = f'[[{demo_p1}(1){demo_imp}{demo_p1}(2);({demo_r1}(3,4){demo_and}{demo_r1}(4,6)){demo_imp}{demo_r1}(3,6)]]'
    # part2: 3 sentences
    ex2 = f'[[{demo_univ}{demo_x}({demo_p1}({demo_x}){demo_imp}{demo_q1}({demo_x}));{demo_univ}{demo_x}{demo_q1}({demo_x});{demo_univ}{demo_x}{demo_r2}({demo_x})]]'
    ex3 = f'[[{demo_exist}{demo_x}({demo_p1}({demo_x}){demo_and}{demo_univ}{demo_y}({demo_q1}({demo_y}){demo_imp}{demo_r1}({demo_x},{demo_y})))]]'
    ex4 = f'[[{demo_univ}{demo_eps}({demo_q1}({demo_eps}){demo_imp}({demo_exist}{demo_lam}({demo_p1}({demo_lam}){demo_and}({demo_m}({demo_c},{demo_c0},{demo_lam}){demo_imp}{demo_n}({demo_c},{demo_c0},{demo_eps})))))]]'
    example = ex1 + '====' + ex2 + '====' + ex3 + '====' + ex4

    return {
        'a': a, 'b': b, 'u': u, 'v': v, 'w': w, 'z': z,
        'univ_sym': univ_sym, 'exist_sym': exist_sym,
        'imp_sym': imp_sym, 'and_sym': and_sym,
        'domain_sym': domain_sym,
        'pF': pF, 'pP': pP, 'pG': pG, 'pL': pL,
        'rR': rR, 'rH': rH, 'rM': rM, 'rN': rN,
        'const_main': const_main, 'const_aux': const_aux,
        'var_x': var_x, 'var_y': var_y,
        'eps_sym': eps_sym, 'lam_sym': lam_sym,
        'pU': pU, 'rBin': rBin,
        'pA': pA, 'pB': pB, 'pC': pC, 'pD': pD,
        'p3_pred': p3_pred, 'p3_cond': p3_cond, 'r_forall': r_forall,
        'pAnte': pAnte, 'pLam': pLam,
        'example': example
    }


def generate_logic_answers(params):
    """
    Construct the four required formalizations with strict canonical formatting.
    Returns a single string:
      [[part1]]====[[part2]]====[[part3]]====[[part4]]
    Where:
      - part1 contains two implications separated by ';'
        (0) pU(a)→pU(b)
        (1) (rBin(u,v)&rBin(v,z))→rBin(u,z)
      - part2 contains three sentences separated by ';':
         (0) ∀x(pA(x)→pC(x))
         (1) ∀x pC(x)
         (2) ∀x pD(x)
      - part3 and part4 are single statements
    """
    a = params['a']; b = params['b']
    u = params['u']; v = params['v']; w = params['w']; z = params['z']
    univ = params['univ_sym']; exist = params['exist_sym']
    imp = params['imp_sym']; conj = params['and_sym']
    rM = params['rM']; rN = params['rN']
    const_main = params['const_main']; const_aux = params['const_aux']
    x = params['var_x']; y = params['var_y']
    eps = params['eps_sym']; lam = params['lam_sym']

    # Selected per-question
    pU = params['pU']; rBin = params['rBin']
    pA = params['pA']; pB = params['pB']; pC = params['pC']; pD = params['pD']
    p3_pred = params['p3_pred']; p3_cond = params['p3_cond']; r_forall = params['r_forall']
    pAnte = params['pAnte']; pLam = params['pLam']

    # part1
    part1_stmt1 = f'{pU}({a}){imp}{pU}({b})'
    part1_stmt2 = f'({rBin}({u},{v}){conj}{rBin}({v},{z})){imp}{rBin}({u},{z})'
    part1 = f'[[{part1_stmt1};{part1_stmt2}]]'

    # part2: 3-sentence chain
    s2_0 = f'{univ}{x}({pA}({x}){imp}{pC}({x}))'  # axiom c formalization
    s2_1 = f'{univ}{x}{pC}({x})'                   # from a and c
    s2_2 = f'{univ}{x}{pD}({x})'                   # from s2_1 and d
    part2 = f'[[{s2_0};{s2_1};{s2_2}]]'

    # part3
    part3 = f'[[{exist}{x}({p3_pred}({x}){conj}{univ}{y}({p3_cond}({y}){imp}{r_forall}({x},{y})))]]'

    # part4
    part4 = f'[[{univ}{eps}({pAnte}({eps}){imp}({exist}{lam}({pLam}({lam}){conj}({rM}({const_main},{const_aux},{lam}){imp}{rN}({const_main},{const_aux},{eps})))))]]'

    return part1 + '====' + part2 + '====' + part3 + '====' + part4


def check_format(ans):
    """
    Validate structural format only (tokens vary).
    Rules:
      - ans is a string
      - no spaces anywhere
      - exactly 4 segments separated by '===='
      - each segment starts with '[[' and ends with ']]'
      - part1 has exactly one ';' (two sentences)
      - part2 has exactly two ';' (three sentences)
      - part3/part4 present and of reasonable length
    """
    if not isinstance(ans, str):
        return False
    if ' ' in ans:
        return False
    parts = ans.split('====')
    if len(parts) != 4:
        return False
    for p in parts:
        if not (p.startswith('[[') and p.endswith(']]')):
            return False
    p1_body = parts[0][2:-2]
    p2_body = parts[1][2:-2]
    if p1_body.count(';') != 1:
        return False
    if p2_body.count(';') != 2:
        return False
    if len(parts[2]) < 6 or len(parts[3]) < 6:
        return False
    return True


def _strip_outer_square(s):
    """Remove one level of outer [ ... ] if present."""
    if len(s) >= 2 and s[0] == '[' and s[-1] == ']':
        return s[1:-1]
    return s


def check_semantics(params, ans):
    """
    Verify that the generated answer matches the parameterized semantics exactly:
      - Part1:
         (0) pU(a)→pU(b)
         (1) (rBin(u,v)&rBin(v,z))→rBin(u,z)
      - Part2 (3-sentence chain):
         (0) ∀x(pA(x)→pC(x))
         (1) ∀x pC(x)
         (2) ∀x pD(x)
      - Part3: ∃x(p3_pred(x)&∀y(p3_cond(y)→r_forall(x,y)))
      - Part4: ∀eps(pAnte(eps)→(∃lam(pLam(lam)&(rM(c,c0,lam)→rN(c,c0,eps)))))
    """
    try:
        parts = ans.split('====')
        p1 = parts[0][2:-2]
        p2 = parts[1][2:-2]
        p3 = parts[2][2:-2]
        p4 = parts[3][2:-2]
    except Exception:
        return False

    a = params['a']; b = params['b']
    u = params['u']; v = params['v']; w = params['w']; z = params['z']
    univ = params['univ_sym']; exist = params['exist_sym']
    imp = params['imp_sym']; conj = params['and_sym']
    rM = params['rM']; rN = params['rN']
    const_main = params['const_main']; const_aux = params['const_aux']
    x = params['var_x']; y = params['var_y']
    eps = params['eps_sym']; lam = params['lam_sym']

    pU = params['pU']; rBin = params['rBin']
    pA = params['pA']; pB = params['pB']; pC = params['pC']; pD = params['pD']
    p3_pred = params['p3_pred']; p3_cond = params['p3_cond']; r_forall = params['r_forall']
    pAnte = params['pAnte']; pLam = params['pLam']

    # Part1 expected
    exp1 = f'{pU}({a}){imp}{pU}({b})'
    exp2 = f'({rBin}({u},{v}){conj}{rBin}({v},{z})){imp}{rBin}({u},{z})'
    p1_tokens = [t for t in p1.split(';')]
    if len(p1_tokens) != 2:
        return False
    p1_tokens = [_strip_outer_square(t) for t in p1_tokens]
    if p1_tokens[0] != exp1 or p1_tokens[1] != exp2:
        return False

    # Part2 expected (3 sentences)
    s2_0 = f'{univ}{x}({pA}({x}){imp}{pC}({x}))'
    s2_1 = f'{univ}{x}{pC}({x})'
    s2_2 = f'{univ}{x}{pD}({x})'
    p2_tokens = [t for t in p2.split(';')]
    if len(p2_tokens) != 3:
        return False
    p2_tokens = [_strip_outer_square(t) for t in p2_tokens]
    if p2_tokens != [s2_0, s2_1, s2_2]:
        return False

    # Part3 expected
    exp3 = f'{exist}{x}({p3_pred}({x}){conj}{univ}{y}({p3_cond}({y}){imp}{r_forall}({x},{y})))'
    if p3 != exp3:
        return False

    # Part4 expected
    exp4 = f'{univ}{eps}({pAnte}({eps}){imp}({exist}{lam}({pLam}({lam}){conj}({rM}({const_main},{const_aux},{lam}){imp}{rN}({const_main},{const_aux},{eps})))))'
    if p4 != exp4:
        return False

    return True


def check_uniqueness(params, ans):
    """
    Enforce unique canonical solution:
      - The only correct answer is the exact string produced by generate_logic_answers(params).
      - Prevents alternative ordering or equivalent variants.
    """
    expected = generate_logic_answers(params)
    return ans == expected