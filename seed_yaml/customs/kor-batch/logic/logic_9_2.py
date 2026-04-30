# logic_9_5.py
# -*- coding: utf-8 -*-
from typing import List, Dict, Tuple, Any
import random

# Local z3 usage to synthesize and validate clue sets for uniqueness.
from z3 import Solver, Bool, Sum, If, Or, And, Not, Xor, Implies, is_true

def _next_alpha(s: str) -> str:
    """
    Given an uppercase alphabetic string, return the next in A..Z, AA..AZ, BA..ZZ, AAA.. order.
    """
    s = s.upper()
    chars = list(s)
    i = len(chars) - 1
    carry = 1
    while i >= 0 and carry:
        if chars[i] == 'Z':
            chars[i] = 'A'
            carry = 1
            i -= 1
        else:
            chars[i] = chr(ord(chars[i]) + 1)
            carry = 0
    if carry:
        chars.insert(0, 'A')
    return ''.join(chars)

def gen_labels(n: int, prefix: str = 'A') -> List[str]:
    """
    Generate n distinct labels.
    If prefix is a single letter, continue alphabetically with A..Z, AA.. etc.
    Otherwise, produce prefix1, prefix2, ...
    """
    labels: List[str] = []
    if len(prefix) == 1 and prefix.isalpha():
        cur = prefix.upper()
        labels.append(cur)
        for _ in range(1, n):
            cur = _next_alpha(cur)
            labels.append(cur)
    else:
        for i in range(1, n + 1):
            labels.append(f"{prefix}{i}")
    return labels

def pick_prefix() -> str:
    """
    Pick a readable label prefix. Either a single letter or a base token.
    Ensures simple, readable naming.
    """
    choices = ['A', 'C', 'M', 'N', 'P', 'S', 'X', 'Z', 'ID', 'PFX']
    return random.choice(choices)

def pick_category_and_items(n: int) -> Tuple[str, List[str]]:
    """
    Pick a category and sample n distinct items.
    Always returns string items to maintain uniform formatting.
    """
    categories = {
        '水果': ['Apple', 'Banana', 'Cherry', 'Date', 'Grape', 'Lemon', 'Mango', 'Peach', 'Pear', 'Plum', 'Orange', 'Kiwi', 'Lychee', 'Melon'],
        '颜色': ['Red', 'Blue', 'Green', 'Yellow', 'Purple', 'Orange', 'Black', 'White', 'Pink', 'Brown', 'Cyan', 'Magenta', 'Grey'],
        '动物': ['Cat', 'Dog', 'Horse', 'Cow', 'Sheep', 'Goat', 'Tiger', 'Lion', 'Wolf', 'Fox', 'Deer', 'Bear', 'Rabbit', 'Monkey'],
        '乐器': ['Piano', 'Violin', 'Flute', 'Drum', 'Guitar', 'Harp', 'Trumpet', 'Cello', 'Saxophone', 'Clarinet', 'Trombone', 'Oboe', 'Bass'],
        '城市': ['Paris', 'Tokyo', 'Berlin', 'Madrid', 'Rome', 'London', 'Vienna', 'Prague', 'Dublin', 'Lisbon', 'Athens', 'Zurich', 'Oslo'],
        '房间号': [f"R{i}" for i in range(101, 101 + 40)],
        '座位号': [f"S{i}" for i in range(1, 60)],
        '编号': [f"No{i}" for i in range(1, 80)]
    }
    category = random.choice(list(categories.keys()))
    items_pool = categories[category]
    items = random.sample(items_pool, n)
    return category, items

def randint_in_range(a: int, b: int) -> int:
    return random.randint(a, b)

def make_bijection(names: List[str], items: List[str]) -> Dict[str, str]:
    """
    Create a random bijection mapping each name to a unique item.
    """
    shuffled = items[:]
    random.shuffle(shuffled)
    return {p: it for p, it in zip(names, shuffled)}

def range_list(k: int) -> List[int]:
    return list(range(k))

def join_list(lst: List[str]) -> str:
    """
    Join list into a comma-separated string without quotes, e.g., A, B, C.
    """
    return ', '.join(lst)

# =========================
# Internal helpers for uniqueness synthesis
# =========================
def _mk_vars(names: List[str], items: List[str]):
    """Internal: create local z3 variables for uniqueness checking."""
    v = {(p, it): Bool(f"v_{p}_{it}") for p in names for it in items}
    return v

def _base_constraints(v: Dict[Tuple[str, str], Any], names: List[str], items: List[str]):
    """Internal: base bijection constraints."""
    cons = []
    for p in names:
        cons.append(Sum([If(v[(p, it)], 1, 0) for it in items]) == 1)
    for it in items:
        cons.append(Sum([If(v[(p, it)], 1, 0) for p in names]) == 1)
    return cons

def _sorted_items(items: List[str]) -> List[str]:
    """Sorted items by lexicographic order."""
    return sorted(items)

def _clue_expr_from_dict(v: Dict[Tuple[str, str], Any], clue: Dict[str, Any], items: List[str]) -> Any:
    """Internal: map a clue dict to a z3 Bool expression using local v mapping."""
    t = clue['type']
    sitems = _sorted_items(items)
    if t == 'is':
        p, i = clue['p'], clue['i']
        return v[(p, i)]
    if t == 'not':
        p, i = clue['p'], clue['i']
        return Not(v[(p, i)])
    if t == 'xor2':
        p1, i1 = clue['p1'], clue['i1']
        p2, i2 = clue['p2'], clue['i2']
        return Xor(v[(p1, i1)], v[(p2, i2)])
    if t == 'if':
        p1, i1 = clue['p1'], clue['i1']
        p2, i2 = clue['p2'], clue['i2']
        return Implies(v[(p1, i1)], v[(p2, i2)])
    if t == 'either':
        p, i1, i2 = clue['p'], clue['i1'], clue['i2']
        return Or(v[(p, i1)], v[(p, i2)])
    if t == 'not2':
        p, i1, i2 = clue['p'], clue['i1'], clue['i2']
        return And(Not(v[(p, i1)]), Not(v[(p, i2)]))
    if t == 'noswap':
        p1, i1 = clue['p1'], clue['i1']
        p2, i2 = clue['p2'], clue['i2']
        return Not(And(v[(p1, i2)], v[(p2, i1)]))
    if t == 'iff':
        p1, i1 = clue['p1'], clue['i1']
        p2, i2 = clue['p2'], clue['i2']
        a = v[(p1, i1)]
        b = v[(p2, i2)]
        return And(Implies(a, b), Implies(b, a))
    if t == 'or2':
        p1, i1 = clue['p1'], clue['i1']
        p2, i2 = clue['p2'], clue['i2']
        return Or(v[(p1, i1)], v[(p2, i2)])
    if t == 'not_both':
        p1, i1 = clue['p1'], clue['i1']
        p2, i2 = clue['p2'], clue['i2']
        return Not(And(v[(p1, i1)], v[(p2, i2)]))
    if t == 'order_lt':
        p1, p2 = clue['p1'], clue['p2']
        return Or([And(v[(p1, sitems[i])], v[(p2, sitems[j])]) for i in range(len(sitems)) for j in range(len(sitems)) if i < j])
    if t == 'order_gt':
        p1, p2 = clue['p1'], clue['p2']
        return Or([And(v[(p1, sitems[i])], v[(p2, sitems[j])]) for i in range(len(sitems)) for j in range(len(sitems)) if i > j])
    if t == 'adjacent':
        p1, p2 = clue['p1'], clue['p2']
        return Or([And(v[(p1, sitems[i])], v[(p2, sitems[j])]) for i in range(len(sitems)) for j in range(len(sitems)) if abs(i - j) == 1])
    if t == 'in_set':
        p, S = clue['p'], clue['S']
        return Or([v[(p, it)] for it in S])
    if t == 'not_in_set':
        p, S = clue['p'], clue['S']
        return And([Not(v[(p, it)]) for it in S])
    if t == 'k_in_set':
        Ps, S, k = clue['Ps'], clue['S'], clue['k']
        return Sum([If(Or([v[(p, it)] for it in S]), 1, 0) for p in Ps]) == k
    if t == 'sum_index_eq':
        p1, p2, K = clue['p1'], clue['p2'], clue['K']
        return Or([And(v[(p1, sitems[i])], v[(p2, sitems[j])]) for i in range(len(sitems)) for j in range(len(sitems)) if (i+1) + (j+1) == K])
    # Fallback True to avoid crashes
    return And(True)

def _is_unique(names: List[str], items: List[str], clues: List[Dict[str, Any]]) -> bool:
    v = _mk_vars(names, items)
    s = Solver()
    s.set(timeout=180000)  # 3 minutes timeout
    for c in _base_constraints(v, names, items):
        s.add(c)
    for cl in clues:
        s.add(_clue_expr_from_dict(v, cl, items))
    r = s.check()
    if str(r) != 'sat':
        return False
    # First model:
    m = s.model()
    # Block this model: force at least one decision to differ for some person
    block = []
    for p in names:
        chosen_terms = []
        for it in items:
            if is_true(m.eval(v[(p, it)], model_completion=True)):
                chosen_terms.append(v[(p, it)])
        if chosen_terms:
            block.append(Not(And(chosen_terms)))
    if block:
        s.add(Or(block))
    r2 = s.check()
    return str(r2) != 'sat'

def _norm_key(cl: Dict[str, Any]) -> str:
    """Build a normalized, hashable key for deduplication of clues."""
    t = cl['type']
    if t in ('is', 'not'):
        return f"{t}|{cl['p']}|{cl['i']}"
    if t in ('xor2', 'iff', 'or2', 'not_both', 'noswap'):
        a = (cl.get('p1'), cl.get('i1'))
        b = (cl.get('p2'), cl.get('i2'))
        pair = sorted([a, b])
        return f"{t}|{pair[0][0]}|{pair[0][1]}|{pair[1][0]}|{pair[1][1]}"
    if t == 'if':
        return f"if|{cl['p1']}|{cl['i1']}|{cl['p2']}|{cl['i2']}"
    if t in ('order_lt', 'order_gt'):
        return f"{t}|{cl['p1']}|{cl['p2']}"
    if t == 'adjacent':
        pair = sorted([cl['p1'], cl['p2']])
        return f"adjacent|{pair[0]}|{pair[1]}"
    if t in ('in_set', 'not_in_set'):
        S = sorted(cl['S'])
        cl['S'] = S
        return f"{t}|{cl['p']}|{'#'.join(S)}"
    if t == 'k_in_set':
        Ps = sorted(cl['Ps'])
        S = sorted(cl['S'])
        cl['Ps'] = Ps
        cl['S'] = S
        return f"k_in_set|{'#'.join(Ps)}|{'#'.join(S)}|{cl['k']}"
    if t == 'sum_index_eq':
        pair = sorted([cl['p1'], cl['p2']])
        return f"sum_index_eq|{pair[0]}|{pair[1]}|{cl['K']}"
    return f"other|{t}"

def _add_text(texts: List[str], cl: Dict[str, Any], category: str, items: List[str]):
    """Format human-readable clue sentences with clear punctuation."""
    t = cl['type']
    if t == 'is':
        texts.append(f"{cl['p']} 的{category}是 {cl['i']}。")
    elif t == 'not':
        texts.append(f"{cl['p']} 不对应 {cl['i']}。")
    elif t == 'xor2':
        texts.append(f"{cl['p1']} 对应 {cl['i1']} 或 {cl['p2']} 对应 {cl['i2']} 且不能同时成立。")
    elif t == 'if':
        texts.append(f"如果 {cl['p1']} 对应 {cl['i1']} 则 {cl['p2']} 必须对应 {cl['i2']}。")
    elif t == 'either':
        texts.append(f"{cl['p']} 的{category}在 {cl['i1']} 与 {cl['i2']} 之中。")
    elif t == 'not2':
        texts.append(f"{cl['p']} 的{category}既不是 {cl['i1']} 也不是 {cl['i2']}。")
    elif t == 'noswap':
        texts.append(f"{cl['p1']} 与 {cl['p2']} 不会形成互换关系。")
    elif t == 'iff':
        texts.append(f"{cl['p1']} 对应 {cl['i1']} 当且仅当 {cl['p2']} 对应 {cl['i2']}。")
    elif t == 'or2':
        texts.append(f"{cl['p1']} 对应 {cl['i1']} 或 {cl['p2']} 对应 {cl['i2']}。")
    elif t == 'not_both':
        texts.append(f"{cl['p1']} 对应 {cl['i1']} 与 {cl['p2']} 对应 {cl['i2']} 不会同时成立。")
    elif t == 'order_lt':
        texts.append(f"{cl['p1']} 的{category}在 {cl['p2']} 的{category}之前。")
    elif t == 'order_gt':
        texts.append(f"{cl['p1']} 的{category}在 {cl['p2']} 的{category}之后。")
    elif t == 'adjacent':
        texts.append(f"{cl['p1']} 与 {cl['p2']} 的{category}相邻。")
    elif t == 'in_set':
        texts.append(f"{cl['p']} 的{category}属于集合 {join_list(cl['S'])}。")
    elif t == 'not_in_set':
        texts.append(f"{cl['p']} 的{category}不属于集合 {join_list(cl['S'])}。")
    elif t == 'k_in_set':
        texts.append(f"在集合人员 {join_list(cl['Ps'])} 中，恰好有 {cl['k']} 人的{category}属于集合 {join_list(cl['S'])}。")
    elif t == 'sum_index_eq':
        texts.append(f"{cl['p1']} 与 {cl['p2']} 的{category}的序号之和为 {cl['K']}。")
    else:
        texts.append("约束成立。")

def generate_unique_clues(names: List[str], items: List[str], assign: Dict[str, str],
                          target_num: int, category: str) -> Dict[str, Any]:
    """
    Compose a clue set from several templates, validate uniqueness,
    and return {'clues': [...], 'texts': [...], 'count': int}.
    Clue templates include: is, not, xor2, if, either, not2, noswap, iff, or2, not_both,
    plus order_lt, order_gt, adjacent, in_set, not_in_set, k_in_set, sum_index_eq.
    All initial clues are constructed to be true under 'assign'.
    """
    pool: List[Dict[str, Any]] = []
    texts: List[str] = []
    seen = set()
    eq_count = 0
    max_is = max(1, len(names) // 3)

    def add_if_new(cl):
        nonlocal eq_count
        key = _norm_key(cl)
        if key in seen:
            return False
        seen.add(key)
        pool.append(cl)
        _add_text(texts, cl, category, items)
        if cl['type'] == 'is':
            eq_count += 1
        return True

    sitems = sorted(items)

    # Strong anchor: include exactly one "is" assertion
    p_anchor = random.choice(names)
    add_if_new({'type': 'is', 'p': p_anchor, 'i': assign[p_anchor]})

    # Optional second anchor with lower probability, but cap by max_is
    if random.random() < 0.25 and eq_count < max_is and len(names) > 3:
        candidates = [x for x in names if x != p_anchor]
        random.shuffle(candidates)
        for p2 in candidates:
            if add_if_new({'type': 'is', 'p': p2, 'i': assign[p2]}):
                break

    # Add some negatives to prune (avoid duplicates)
    neg_count = random.randint(1, 3)
    for _ in range(neg_count):
        p = random.choice(names)
        wrong_items = [it for it in items if it != assign[p]]
        if wrong_items:
            i = random.choice(wrong_items)
            add_if_new({'type': 'not', 'p': p, 'i': i})

    # Add a cross-person relational constraint (chosen from extended set)
    p1, p2 = random.sample(names, 2)
    i1 = assign[p1]
    i2 = assign[p2]
    cross_types = ['xor2', 'if', 'iff', 'or2', 'not_both', 'noswap', 'order_lt', 'order_gt', 'adjacent']
    random.shuffle(cross_types)
    for ct in cross_types:
        added = False
        if ct == 'xor2':
            added = add_if_new({'type': 'xor2', 'p1': p1, 'i1': i1, 'p2': p2, 'i2': i2})
        elif ct == 'if':
            added = add_if_new({'type': 'if', 'p1': p1, 'i1': i1, 'p2': p2, 'i2': i2})
        elif ct == 'iff':
            added = add_if_new({'type': 'iff', 'p1': p1, 'i1': i1, 'p2': p2, 'i2': i2})
        elif ct == 'or2':
            added = add_if_new({'type': 'or2', 'p1': p1, 'i1': i1, 'p2': p2, 'i2': i2})
        elif ct == 'not_both':
            added = add_if_new({'type': 'not_both', 'p1': p1, 'i1': i1, 'p2': p2, 'i2': i2})
        elif ct == 'noswap':
            added = add_if_new({'type': 'noswap', 'p1': p1, 'i1': i1, 'p2': p2, 'i2': i2})
        elif ct == 'order_lt':
            idx1 = sitems.index(i1); idx2 = sitems.index(i2)
            if idx1 < idx2:
                added = add_if_new({'type': 'order_lt', 'p1': p1, 'p2': p2})
        elif ct == 'order_gt':
            idx1 = sitems.index(i1); idx2 = sitems.index(i2)
            if idx1 > idx2:
                added = add_if_new({'type': 'order_gt', 'p1': p1, 'p2': p2})
        elif ct == 'adjacent':
            idx1 = sitems.index(i1); idx2 = sitems.index(i2)
            if abs(idx1 - idx2) == 1:
                added = add_if_new({'type': 'adjacent', 'p1': p1, 'p2': p2})
        if added:
            break

    # Person-local set constraints
    p3 = random.choice(names)
    good = assign[p3]
    bad_candidates = [it for it in items if it != good]
    if len(bad_candidates) >= 2 and random.random() < 0.5:
        S = random.sample(bad_candidates, k=2)
        add_if_new({'type': 'not_in_set', 'p': p3, 'S': S})
    else:
        others = [it for it in items if it != good]
        sample_k = 2 if len(others) >= 2 else (1 if len(others) >= 1 else 0)
        S = [good] + (random.sample(others, k=sample_k) if sample_k > 0 else [])
        add_if_new({'type': 'in_set', 'p': p3, 'S': S})

    # Group cardinality clue
    if len(names) >= 4 and len(items) >= 3 and random.random() < 0.6:
        Ps = random.sample(names, k=min(3, len(names)))
        S = random.sample(items, k=min(3, len(items)))
        k = sum(1 for p in Ps if assign[p] in S)
        add_if_new({'type': 'k_in_set', 'Ps': Ps, 'S': S, 'k': k})

    # Index sum clue
    if len(items) >= 3 and random.random() < 0.6:
        q1, q2 = random.sample(names, 2)
        K = sitems.index(assign[q1]) + 1 + sitems.index(assign[q2]) + 1
        add_if_new({'type': 'sum_index_eq', 'p1': q1, 'p2': q2, 'K': K})

    # Ensure uniqueness; add structured constraints with priority on not/relations
    tries = 0
    max_tries = 60
    while tries < max_tries and not _is_unique(names, items, pool):
        choice = random.random()
        added = False
        if choice < 0.45:
            # Prefer adding a new not
            p = random.choice(names)
            wrong_items = [it for it in items if it != assign[p]]
            if wrong_items:
                i = random.choice(wrong_items)
                added = add_if_new({'type': 'not', 'p': p, 'i': i})
        elif choice < 0.8:
            # Add relational constraint
            p1, p2 = random.sample(names, 2)
            i1 = assign[p1]; i2 = assign[p2]
            idx1 = sitems.index(i1); idx2 = sitems.index(i2)
            typ = random.choice(['order_lt', 'order_gt', 'noswap', 'iff', 'not_both', 'or2'])
            if typ == 'order_lt' and idx1 < idx2:
                added = add_if_new({'type': 'order_lt', 'p1': p1, 'p2': p2})
            elif typ == 'order_gt' and idx1 > idx2:
                added = add_if_new({'type': 'order_gt', 'p1': p1, 'p2': p2})
            elif typ == 'noswap':
                added = add_if_new({'type': 'noswap', 'p1': p1, 'i1': i1, 'p2': p2, 'i2': i2})
            elif typ == 'iff':
                added = add_if_new({'type': 'iff', 'p1': p1, 'i1': i1, 'p2': p2, 'i2': i2})
            elif typ == 'not_both':
                added = add_if_new({'type': 'not_both', 'p1': p1, 'i1': i1, 'p2': p2, 'i2': i2})
            elif typ == 'or2':
                added = add_if_new({'type': 'or2', 'p1': p1, 'i1': i1, 'p2': p2, 'i2': i2})
        else:
            # As last resort, add 'is' but cap by max_is
            if eq_count < max_is:
                p = random.choice(names)
                added = add_if_new({'type': 'is', 'p': p, 'i': assign[p]})
        if not added:
            # Try a simple different 'not' if previous attempt failed
            p = random.choice(names)
            wrong_items = [it for it in items if it != assign[p]]
            if wrong_items:
                i = random.choice(wrong_items)
                add_if_new({'type': 'not', 'p': p, 'i': i})
        tries += 1

    # If still not unique, add minimal 'is' anchors within cap, then break if necessary
    strong_guard = 0
    while tries < max_tries * 2 and not _is_unique(names, items, pool):
        if eq_count < max_is:
            p = random.choice(names)
            add_if_new({'type': 'is', 'p': p, 'i': assign[p]})
        else:
            # fallback: relational or not
            p1, p2 = random.sample(names, 2)
            i1 = assign[p1]; i2 = assign[p2]
            idx1 = sitems.index(i1); idx2 = sitems.index(i2)
            if idx1 < idx2:
                add_if_new({'type': 'order_lt', 'p1': p1, 'p2': p2})
            elif idx1 > idx2:
                add_if_new({'type': 'order_gt', 'p1': p1, 'p2': p2})
            else:
                add_if_new({'type': 'not_both', 'p1': p1, 'i1': i1, 'p2': p2, 'i2': i2})
        tries += 1
        strong_guard += 1
        if strong_guard > len(names) * 3:
            break

    # Trim to target length while preserving uniqueness (remove from the end)
    while len(pool) > target_num:
        candidate = pool[:-1]
        if _is_unique(names, items, candidate):
            pool = candidate
            texts = texts[:-1]
        else:
            break

    # If too short, softly add informative equals but still respect max_is
    while len(pool) < target_num:
        if eq_count < max_is:
            p = random.choice(names)
            if add_if_new({'type': 'is', 'p': p, 'i': assign[p]}):
                continue
        # else add a safe not or relation
        p = random.choice(names)
        wrong_items = [it for it in items if it != assign[p]]
        if wrong_items and add_if_new({'type': 'not', 'p': p, 'i': random.choice(wrong_items)}):
            continue
        # final fall back
        p1, p2 = random.sample(names, 2)
        i1 = assign[p1]; i2 = assign[p2]
        add_if_new({'type': 'noswap', 'p1': p1, 'i1': i1, 'p2': p2, 'i2': i2})

    return {'clues': pool, 'texts': texts, 'count': len(pool)}

def clue_formula_dispatch(events: Any, names: List[str], items: List[str], clue: Dict[str, Any]):
    """
    Build a z3 constraint over the symbol dictionary 'events' from a clue dict.
    'events[(p, it)]' should return a z3 Bool symbol in the host environment.
    Supports all clue types used in generation.
    """
    t = clue['type']
    sitems = sorted(items)
    if t == 'is':
        p, i = clue['p'], clue['i']
        return Not(Not(events[(p, i)]))
    if t == 'not':
        p, i = clue['p'], clue['i']
        return Not(events[(p, i)])
    if t == 'xor2':
        p1, i1 = clue['p1'], clue['i1']
        p2, i2 = clue['p2'], clue['i2']
        return Xor(events[(p1, i1)], events[(p2, i2)])
    if t == 'if':
        p1, i1 = clue['p1'], clue['i1']
        p2, i2 = clue['p2'], clue['i2']
        return Implies(events[(p1, i1)], events[(p2, i2)])
    if t == 'either':
        p, i1, i2 = clue['p'], clue['i1'], clue['i2']
        return Or(events[(p, i1)], events[(p, i2)])
    if t == 'not2':
        p, i1, i2 = clue['p'], clue['i1'], clue['i2']
        return And(Not(events[(p, i1)]), Not(events[(p, i2)]))
    if t == 'noswap':
        p1, i1 = clue['p1'], clue['i1']
        p2, i2 = clue['p2'], clue['i2']
        return Not(And(events[(p1, i2)], events[(p2, i1)]))
    if t == 'iff':
        p1, i1 = clue['p1'], clue['i1']
        p2, i2 = clue['p2'], clue['i2']
        a = events[(p1, i1)]
        b = events[(p2, i2)]
        return And(Implies(a, b), Implies(b, a))
    if t == 'or2':
        p1, i1 = clue['p1'], clue['i1']
        p2, i2 = clue['p2'], clue['i2']
        return Or(events[(p1, i1)], events[(p2, i2)])
    if t == 'not_both':
        p1, i1 = clue['p1'], clue['i1']
        p2, i2 = clue['p2'], clue['i2']
        return Not(And(events[(p1, i1)], events[(p2, i2)]))
    if t == 'order_lt':
        p1, p2 = clue['p1'], clue['p2']
        return Or([And(events[(p1, sitems[i])], events[(p2, sitems[j])]) for i in range(len(sitems)) for j in range(len(sitems)) if i < j])
    if t == 'order_gt':
        p1, p2 = clue['p1'], clue['p2']
        return Or([And(events[(p1, sitems[i])], events[(p2, sitems[j])]) for i in range(len(sitems)) for j in range(len(sitems)) if i > j])
    if t == 'adjacent':
        p1, p2 = clue['p1'], clue['p2']
        return Or([And(events[(p1, sitems[i])], events[(p2, sitems[j])]) for i in range(len(sitems)) for j in range(len(sitems)) if abs(i - j) == 1])
    if t == 'in_set':
        p, S = clue['p'], clue['S']
        return Or([events[(p, it)] for it in S])
    if t == 'not_in_set':
        p, S = clue['p'], clue['S']
        return And([Not(events[(p, it)]) for it in S])
    if t == 'k_in_set':
        Ps, S, k = clue['Ps'], clue['S'], clue['k']
        return Sum([If(Or([events[(p, it)] for it in S]), 1, 0) for p in Ps]) == k
    if t == 'sum_index_eq':
        p1, p2, K = clue['p1'], clue['p2'], clue['K']
        return Or([And(events[(p1, sitems[i])], events[(p2, sitems[j])]) for i in range(len(sitems)) for j in range(len(sitems)) if (i+1) + (j+1) == K])
    return And(True)

def extract_assignment(solutions: List[Any], names: List[str], items: List[str], events: Any) -> Dict[str, str]:
    """
    From the first model in _solutions, extract the mapping {name: item}.
    """
    if not solutions:
        return {}
    m = solutions[0]
    result = {}
    for p in names:
        for it in items:
            try:
                val = m.eval(events[(p, it)], model_completion=True)
                if is_true(val):
                    result[p] = it
                    break
            except Exception:
                pass
    return result

def format_assignment(assign_dict: Dict[str, str]) -> str:
    """
    Format as {A:Apple, B:Banana, ...} with keys sorted alphabetically.
    No quotes around keys or values.
    """
    items = sorted(assign_dict.items(), key=lambda x: x[0])
    inner = ', '.join([f"{k}:{v}" for k, v in items])
    return '{' + inner + '}'