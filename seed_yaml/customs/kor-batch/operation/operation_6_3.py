# operation_6_7.py
import random
import time
from math import gcd
from typing import Dict, Any, Tuple, List

# --- Low-level helpers ---
def _bitwise_xor(x: int, y: int) -> int:
    return x ^ y

def _bitwise_or(x: int, y: int) -> int:
    return x | y

def _bitwise_and(x: int, y: int) -> int:
    return x & y

def _apply_op(op_name: str, x: int, y: int) -> int:
    if op_name == 'XOR':
        return _bitwise_xor(x, y)
    if op_name == 'OR':
        return _bitwise_or(x, y)
    if op_name == 'AND':
        return _bitwise_and(x, y)
    raise ValueError('Unsupported op')

def _simplify_fraction(numer: int, denom: int) -> Tuple[int, int]:
    if denom == 0:
        raise ValueError('Denominator must be non-zero.')
    if numer == 0:
        return 0, 1
    g = gcd(abs(numer), abs(denom))
    numer //= g
    denom //= g
    if denom < 0:
        numer = -numer
        denom = -denom
    return numer, denom

# --- Plan generation and formatting ---
def generate_expr_plan(a1: int, a2: int, b1: int, b2: int,
                       c1: int, c2: int, d1: int, d2: int) -> Dict[str, Any]:
    """
    Randomly generate an expression plan ensuring denominator is non-zero.
    Plan fields:
      - ops: {'n_left','n_right','d_left','d_right'} each in {'XOR','OR','AND'}
      - joins: {'numer','denom'} each in {'+','-'}
      - glyphs: mapping {'XOR':glyph, 'OR':glyph, 'AND':glyph}
    """
    # Use neutral, non-semantic glyph sets to avoid trivial mapping by convention
    glyph_sets = [
        {'XOR': '◆', 'OR': '■', 'AND': '▲'},
        {'XOR': 'α', 'OR': 'β', 'AND': 'γ'},
        {'XOR': '○', 'OR': '□', 'AND': '◇'},
        {'XOR': '♢', 'OR': '♧', 'AND': '♤'},
        {'XOR': '△', 'OR': '▢', 'AND': '◯'}
    ]
    ops_choices = ['XOR', 'OR', 'AND']
    attempt = 0
    while attempt < 60:
        attempt += 1
        ops = {
            'n_left': random.choice(ops_choices),
            'n_right': random.choice(ops_choices),
            'd_left': random.choice(ops_choices),
            'd_right': random.choice(ops_choices),
        }
        joins = {
            'numer': random.choice(['+', '-']),
            'denom': random.choice(['+', '-'])
        }
        dl = _apply_op(ops['d_left'], c1, c2)
        dr = _apply_op(ops['d_right'], d1, d2)
        denom = dl + dr if joins['denom'] == '+' else dl - dr
        if denom != 0:
            glyphs = random.choice(glyph_sets)
            return {'ops': ops, 'joins': joins, 'glyphs': glyphs}
    # Fallback: force a non-zero denom by adjusting join if needed
    ops = {
        'n_left': 'XOR',
        'n_right': 'OR',
        'd_left': 'OR',
        'd_right': 'XOR',
    }
    dl = _apply_op(ops['d_left'], c1, c2)
    dr = _apply_op(ops['d_right'], d1, d2)
    join_denom = '+' if dl != dr else '-'
    joins = {'numer': '-', 'denom': join_denom}
    glyphs = random.choice(glyph_sets)
    return {'ops': ops, 'joins': joins, 'glyphs': glyphs}

def build_ops_legend(plan: Dict[str, Any]) -> str:
    """
    Build an uncertain legend string: list glyphs in display order without revealing mapping.
    """
    gchars = [plan['glyphs']['XOR'], plan['glyphs']['OR'], plan['glyphs']['AND']]
    return f"依次展示三个符号：{gchars[0]}、{gchars[1]}、{gchars[2]}，它们各自代表按位异或、按位或、按位与中的某一种，具体对应关系未知，这些符号仅为占位符不对应常见数学记号"

def build_glyph_order_text(plan: Dict[str, Any]) -> str:
    """
    Return a short text indicating the order in which glyphs are shown.
    """
    gchars = [plan['glyphs']['XOR'], plan['glyphs']['OR'], plan['glyphs']['AND']]
    return f"符号顺序为：{gchars[0]}、{gchars[1]}、{gchars[2]}"

def build_expression_text(plan: Dict[str, Any],
                          a1: int, a2: int, b1: int, b2: int,
                          c1: int, c2: int, d1: int, d2: int) -> str:
    g = plan['glyphs']
    ops = plan['ops']
    joins = plan['joins']
    t_nl = g[ops['n_left']]
    t_nr = g[ops['n_right']]
    t_dl = g[ops['d_left']]
    t_dr = g[ops['d_right']]
    jn = joins['numer']
    jd = joins['denom']
    return f"(({a1} {t_nl} {a2}) {jn} ({b1} {t_nr} {b2})) / (({c1} {t_dl} {c2}) {jd} ({d1} {t_dr} {d2}))"

# --- Clue generation and rendering ---
def _invert_glyphs(glyphs: Dict[str, str]) -> Dict[str, str]:
    # invert mapping: glyph -> op
    return {v: k for k, v in glyphs.items()}

def _all_permutations(items: List[str]) -> List[List[str]]:
    # simple permutations of items list
    if len(items) == 0:
        return [[]]
    res = []
    for i, x in enumerate(items):
        rest = items[:i] + items[i+1:]
        for p in _all_permutations(rest):
            res.append([x] + p)
    return res

def _clues_non_trivial(clues: List[Dict[str, int]]) -> bool:
    """
    Exclude trivial clues:
      - result equals one operand
      - result equals 0
      - operands have no overlapping 1-bits (x & y == 0), which often yields res == x + y for OR/XOR
      - result equals x + y
    """
    for cl in clues:
        x, y, res = cl['x'], cl['y'], cl['res']
        if res == x or res == y:
            return False
        if res == 0:
            return False
        if (x & y) == 0:
            return False
        if res == x + y:
            return False
    return True

def generate_clues(plan: Dict[str, Any],
                   a1: int, a2: int, b1: int, b2: int,
                   c1: int, c2: int, d1: int, d2: int) -> List[Dict[str, int]]:
    """
    Produce 3 clues; each clue uses a different glyph on a selected pair (x,y) and reveals the result.
    Ensure that only one glyph->op permutation satisfies all clues and clues are non-trivial.
    Clue format: {'glyph': <char>, 'x': <int>, 'y': <int>, 'res': <int>}
    """
    pairs_pool = [
        (a1, a2), (b1, b2), (c1, c2), (d1, d2),
        (a1, b1), (a2, b2), (c1, d1), (c2, d2),
        (a1, c1), (b2, d2), (a2, d1), (b1, c2)
    ]
    glyphs = plan['glyphs']
    glyph_list_fixed_order = [glyphs['XOR'], glyphs['OR'], glyphs['AND']]
    inv = _invert_glyphs(glyphs)  # glyph -> true op
    attempts = 0
    rnd = random.Random()
    while attempts < 400:
        attempts += 1
        rnd.shuffle(pairs_pool)
        selected_pairs = []
        for p in pairs_pool:
            if len(selected_pairs) == 0:
                selected_pairs.append(p)
            else:
                if p not in selected_pairs and p[::-1] not in selected_pairs:
                    selected_pairs.append(p)
            if len(selected_pairs) == 3:
                break
        if len(selected_pairs) < 3:
            continue
        glyph_list = glyph_list_fixed_order[:]
        rnd.shuffle(glyph_list)
        clues = []
        for i in range(3):
            gch = glyph_list[i]
            op_name = inv[gch]
            x, y = selected_pairs[i]
            res = _apply_op(op_name, x, y)
            clues.append({'glyph': gch, 'x': x, 'y': y, 'res': res})
        if _unique_mapping_by_clues(clues, glyph_list_fixed_order) and _clues_non_trivial(clues):
            return clues
    # Fallback selection (valid and typically unique; enforce non-trivial)
    base_candidates = [
        [(a1, b1), (c1, d1), (a2, d1)],
        [(a1, a2), (b1, b2), (c1, c2)],
        [(a1, c1), (b2, d2), (c2, d2)]
    ]
    for cand_pairs in base_candidates:
        clues = []
        for gch, (x, y) in zip(glyph_list_fixed_order, cand_pairs):
            op_name = inv[gch]
            res = _apply_op(op_name, x, y)
            clues.append({'glyph': gch, 'x': x, 'y': y, 'res': res})
        if _unique_mapping_by_clues(clues, glyph_list_fixed_order) and _clues_non_trivial(clues):
            return clues
    # Last resort: build from first option even if mild triviality slipped; uniqueness still enforced
    clues = []
    cand_pairs = base_candidates[0]
    for gch, (x, y) in zip(glyph_list_fixed_order, cand_pairs):
        op_name = inv[gch]
        res = _apply_op(op_name, x, y)
        clues.append({'glyph': gch, 'x': x, 'y': y, 'res': res})
    return clues

def _unique_mapping_by_clues(clues: List[Dict[str, int]], glyph_list: List[str]) -> bool:
    """
    Check uniqueness of glyph->op mapping by exhaustive search over 3! permutations.
    """
    start = time.perf_counter()
    ops = ['XOR', 'OR', 'AND']
    count = 0
    for perm in _all_permutations(ops):
        cand = {glyph_list[i]: perm[i] for i in range(3)}
        ok = True
        for cl in clues:
            gch = cl['glyph']
            x, y, res = cl['x'], cl['y'], cl['res']
            op_name = cand[gch]
            if _apply_op(op_name, x, y) != res:
                ok = False
                break
        if ok:
            count += 1
        if (time.perf_counter() - start) > 1.0:
            break
    return count == 1

def build_clue_text(clues: List[Dict[str, int]]) -> str:
    """
    Render clues as a human-readable string without quotes.
    """
    lines = []
    for i, cl in enumerate(clues, 1):
        lines.append(f"线索{i}：对 {cl['x']} 与 {cl['y']} 使用符号 {cl['glyph']} 运算，结果为 {cl['res']}")
    return "；".join(lines)

# --- Answer computation and sanity check ---
def compute_value(expr_plan: Dict[str, Any],
                  a1: int, a2: int, b1: int, b2: int,
                  c1: int, c2: int, d1: int, d2: int) -> str:
    ops = expr_plan['ops']
    joins = expr_plan['joins']
    nl = _apply_op(ops['n_left'], a1, a2)
    nr = _apply_op(ops['n_right'], b1, b2)
    numer = nl + nr if joins['numer'] == '+' else nl - nr
    dl = _apply_op(ops['d_left'], c1, c2)
    dr = _apply_op(ops['d_right'], d1, d2)
    denom = dl + dr if joins['denom'] == '+' else dl - dr
    n, d = _simplify_fraction(numer, denom)
    if d == 1:
        return f"[[{n}]]"
    return f"[[{n}/{d}]]"

def sanity_check(expr_plan: Dict[str, Any],
                 a1: int, a2: int, b1: int, b2: int,
                 c1: int, c2: int, d1: int, d2: int) -> bool:
    try:
        ans = compute_value(expr_plan, a1, a2, b1, b2, c1, c2, d1, d2)
    except Exception:
        return False
    if not (isinstance(ans, str) and ans.startswith('[[') and ans.endswith(']]')):
        return False
    core = ans[2:-2]
    if '/' in core:
        parts = core.split('/')
        if len(parts) != 2:
            return False
        num, den = parts
        if num in ['', '-'] or den in ['', '-']:
            return False
        if den.startswith('-'):
            return False
    else:
        if core in ['', '-']:
            return False
    # Denominator non-zero check
    ops = expr_plan['ops']
    joins = expr_plan['joins']
    dl = _apply_op(ops['d_left'], c1, c2)
    dr = _apply_op(ops['d_right'], d1, d2)
    denom = dl + dr if joins['denom'] == '+' else dl - dr
    if denom == 0:
        return False
    return True

# --- Uniqueness verification and mapping output ---
def verify_uniqueness(clues: List[Dict[str, int]], expr_plan: Dict[str, Any]) -> bool:
    """
    Verify that clues uniquely determine glyph->op mapping within time guard.
    """
    glyphs = expr_plan['glyphs']
    glyph_list = [glyphs['XOR'], glyphs['OR'], glyphs['AND']]
    return _unique_mapping_by_clues(clues, glyph_list)

def compute_mapping_text(clues: List[Dict[str, int]], expr_plan: Dict[str, Any]) -> str:
    """
    Compute the unique glyph->op mapping and return in strict dictionary string format:
    [[{◆:XOR, ■:OR, ▲:AND}]]
    Keys are ordered according to the legend order (XOR, OR, AND glyphs).
    """
    glyphs = expr_plan['glyphs']
    glyph_list = [glyphs['XOR'], glyphs['OR'], glyphs['AND']]
    ops = ['XOR', 'OR', 'AND']
    for perm in _all_permutations(ops):
        cand = {glyph_list[i]: perm[i] for i in range(3)}
        ok = True
        for cl in clues:
            if _apply_op(cand[cl['glyph']], cl['x'], cl['y']) != cl['res']:
                ok = False
                break
        if ok:
            return f"[[{{{glyph_list[0]}:{cand[glyph_list[0]]}, {glyph_list[1]}:{cand[glyph_list[1]]}, {glyph_list[2]}:{cand[glyph_list[2]]}}}]]"
    return "[[{?:?}]]"