# logic_5_21.py
import random
import itertools
import time

# ----------------------------
# Basic random helpers
# ----------------------------
def random_stage(min_v: int, max_v: int) -> int:
    if min_v > max_v:
        raise ValueError('min_v must be <= max_v')
    return random.randint(min_v, max_v)

def generate_token_pair() -> list:
    """
    Generate a pair of polarity tokens in the order [pos, neg].
    Examples: ['+', '-'], ['H', 'L'], ['1', '0'].
    """
    pairs = [
        ['+', '-'],
        ['H', 'L'],
        ['1', '0']
    ]
    return random.choice(pairs)

def generate_input_sequence(n: int, tokens: list) -> list:
    """
    Create a length-n sequence over the given tokens [pos, neg].
    """
    if not isinstance(tokens, list) or len(tokens) != 2:
        raise ValueError('tokens must be a list of length 2')
    pos, neg = tokens[0], tokens[1]
    return [random.choice([pos, neg]) for _ in range(n)]

def list_to_canonical(seq: list) -> str:
    """
    Render a list as a canonical string '[x0, x1, ...]' with a space after comma.
    Tokens are printed without quotes to match problem requirements.
    """
    if not isinstance(seq, list):
        raise ValueError('seq must be a list')
    return '[' + ', '.join(str(x) for x in seq) + ']'

def canonical_int_list(idxs: list) -> str:
    """
    Render an integer list as a canonical string '[i0, i1, ...]'.
    """
    return '[' + ', '.join(str(i) for i in idxs) + ']'

# ----------------------------
# Signal operations
# ----------------------------
def invert_signal(sig: str, pos: str, neg: str) -> str:
    """
    Swap pos/neg token for inversion.
    """
    if sig == pos:
        return neg
    if sig == neg:
        return pos
    raise ValueError('Signal not in provided tokens')

def _parse_canonical_list_str(s: str) -> list:
    """
    Parse canonical list string like '[+, -, +]' or '[H, L]' or '[1, 0]'.
    """
    inner = s.strip()[1:-1].strip()
    if inner == '':
        return []
    return [t.strip() for t in inner.split(',')]

# ----------------------------
# Periodicity check and schedule generation (aperiodic)
# ----------------------------
def _is_periodic(s: str) -> bool:
    n = len(s)
    for p in range(1, n // 2 + 1):
        ok = True
        for i in range(p, n):
            if s[i] != s[i - p]:
                ok = False
                break
        if ok:
            return True
    return False

def generate_schedule(n: int) -> str:
    """
    Generate an aperiodic schedule over I, B, M with length n.
    Ensures:
      - n >= 3
      - contains I, B, M at least once
      - not periodic for any period p in [1..n//2]
    I: invert all positions
    B: bypass (pass-through)
    M: invert only masked positions
    """
    if n < 3:
        raise ValueError('n must be >= 3')
    for _ in range(3000):
        sched_list = [random.choice(['I', 'B', 'M']) for _ in range(n)]
        sched = ''.join(sched_list)
        has_i = ('I' in sched)
        has_b = ('B' in sched)
        has_m = ('M' in sched)
        if has_i and has_b and has_m and not _is_periodic(sched):
            return sched
    base = ['I', 'B', 'M']
    random.shuffle(base)
    while len(base) < n:
        base.append(random.choice(['I', 'B', 'M']))
    sched = ''.join(base)
    if _is_periodic(sched):
        idx = random.randint(0, n - 1)
        flip_map = {'I': 'B', 'B': 'M', 'M': 'I'}
        lst = list(sched)
        lst[idx] = flip_map[lst[idx]]
        sched = ''.join(lst)
    return sched

def mask_to_canonical(mask: list) -> str:
    """
    Render mask indices (sorted unique) as canonical string.
    """
    return canonical_int_list(mask)

def generate_mask(seq_len: int) -> list:
    """
    Generate a nontrivial mask (positions to be affected by M).
    Ensures both masked and unmasked sets are non-empty.
    Returned indices are sorted and unique.
    """
    if seq_len < 2:
        raise ValueError('seq_len must be >= 2')
    k = random.randint(1, seq_len - 1)
    idxs = sorted(random.sample(range(seq_len), k))
    return idxs

def describe_schedule_plus(sched: str, mask_desc: str, tokens: list) -> str:
    """
    Optional readable description (not required by puzzle text).
    """
    return (
        'I 表示翻转 B 表示直通 M 表示仅对掩码位置进行翻转 掩码位置索引为 ' + mask_desc +
        ' 极性符号为 ' + str(tokens[0]) + ' 表示正 与 ' + str(tokens[1]) + ' 表示负 ' +
        '从左到右依次为 ' + sched
    )

# ----------------------------
# Schedule application: no faults and with faults
# ----------------------------
def apply_schedule_list(seq: list, sched: str, mask: list, pos: str, neg: str) -> list:
    """
    Apply planned schedule to sequence (list form).
    Eager pipeline semantics: each stage acts on the whole sequence, then passes to next.
    I: invert all positions
    B: pass through
    M: invert only positions in mask
    """
    if not isinstance(seq, list):
        raise ValueError('seq must be a list')
    out = list(seq)
    mask_set = set(mask)
    for ch in sched:
        if ch == 'I':
            out = [invert_signal(s, pos, neg) for s in out]
        elif ch == 'B':
            out = list(out)
        elif ch == 'M':
            out = [invert_signal(s, pos, neg) if i in mask_set else s for i, s in enumerate(out)]
        else:
            raise ValueError('Unknown schedule symbol')
    return out

def apply_schedule(seq: list, sched: str, mask: list, pos: str, neg: str) -> str:
    out = apply_schedule_list(seq, sched, mask, pos, neg)
    return list_to_canonical(out)

def validate_sequence_no_fault(ans_str: str, seq: list, sched: str, mask: list, pos: str, neg: str) -> bool:
    try:
        expected = apply_schedule(seq, sched, mask, pos, neg)
        return ans_str == expected
    except Exception:
        return False

def apply_chain_with_faults(seq: list, sched: str, faults: list, mask: list, pos: str, neg: str) -> str:
    """
    Apply schedule but flip the behavior for stages in 'faults':
    - I <-> B
    - M flips to invert only positions not in mask (complement)
    Return canonical list-string.
    """
    if not isinstance(seq, list):
        raise ValueError('seq must be a list')
    fault_set = set(faults)
    out = list(seq)
    mask_set = set(mask)
    for i, ch in enumerate(sched):
        eff = ch
        if i in fault_set:
            if ch == 'I':
                eff = 'B'
            elif ch == 'B':
                eff = 'I'
            elif ch == 'M':
                eff = 'm_comp'
            else:
                raise ValueError('Unknown schedule symbol')
        if eff == 'I':
            out = [invert_signal(s, pos, neg) for s in out]
        elif eff == 'B':
            out = list(out)
        elif eff == 'M':
            out = [invert_signal(s, pos, neg) if j in mask_set else s for j, s in enumerate(out)]
        elif eff == 'm_comp':
            out = [invert_signal(s, pos, neg) if j not in mask_set else s for j, s in enumerate(out)]
        else:
            raise ValueError('Unknown effective symbol')
    return list_to_canonical(out)

# ----------------------------
# Difference helper
# ----------------------------
def diff_positions_between_str(seq: list, seq_str2: str) -> str:
    """
    Return index list where seq (list) and seq_str2 (canonical string) differ.
    """
    b = _parse_canonical_list_str(seq_str2)
    diffs = [i for i, (x, y) in enumerate(zip(seq, b)) if x != y]
    return canonical_int_list(diffs)

def validate_diff_positions_between(ans_str: str, seq: list, seq_str2: str) -> bool:
    try:
        expected = diff_positions_between_str(seq, seq_str2)
        return ans_str == expected
    except Exception:
        return False

# ----------------------------
# Minimal fault sets enumeration with time limit
# ----------------------------
def _matches_with_faults(seq: list, sched: str, faults: list, mask: list, pos: str, neg: str, target_str: str) -> bool:
    out = apply_chain_with_faults(seq, sched, faults, mask, pos, neg)
    return out == target_str

def find_all_fault_sets(seq: list, sched: str, target_str: str, mask: list, pos: str, neg: str,
                        n: int, max_faults: int, time_limit_sec: float = 170.0) -> list:
    """
    Enumerate all fault sets up to size max_faults that produce target_str.
    Return list of sorted lists (each a solution set).
    Only keep sets with minimal cardinality (global minimal k within the bound).
    Abort if time limit exceeded.
    """
    t0 = time.time()
    for k in range(0, max_faults + 1):
        if time.time() - t0 > time_limit_sec:
            return []
        found_k = []
        for comb in itertools.combinations(range(n), k):
            if time.time() - t0 > time_limit_sec:
                return []
            faults = list(comb)
            if _matches_with_faults(seq, sched, faults, mask, pos, neg, target_str):
                found_k.append(list(comb))
        if found_k:
            seen = set()
            uniq = []
            for s in found_k:
                t = tuple(s)
                if t not in seen:
                    seen.add(t)
                    uniq.append(s)
            return uniq
    return []

# ----------------------------
# Lexicographic-min selection to ensure a single standard answer
# ----------------------------
def _lexicographic_min(solutions: list) -> list:
    if not solutions:
        return []
    return list(min((tuple(s) for s in solutions)))

def derive_min_lex_faults_answer(seq: list, sched: str, target_str: str,
                                 mask: list, pos: str, neg: str, n: int, max_faults: int) -> str:
    sols = find_all_fault_sets(seq, sched, target_str, mask, pos, neg, n, max_faults)
    if not sols:
        return '[]'
    pick = _lexicographic_min(sols)
    return canonical_int_list(pick)

def verify_min_lex_faults_answer(ans_str: str, seq: list, sched: str, target_str: str,
                                 mask: list, pos: str, neg: str, n: int, max_faults: int) -> bool:
    sols = find_all_fault_sets(seq, sched, target_str, mask, pos, neg, n, max_faults, 170.0)
    if not sols:
        return False
    expected = canonical_int_list(_lexicographic_min(sols))
    return ans_str == expected

# ----------------------------
# Schedule application wrapper for YAML
# ----------------------------
def apply_schedule_to_canonical(seq: list, sched: str, mask: list, pos: str, neg: str) -> str:
    return apply_schedule(seq, sched, mask, pos, neg)

# ----------------------------
# Fault set picker: prefer nontrivial targets when possible
# ----------------------------
def pick_fault_set_min_lex(seq: list, sched: str, mask: list, pos: str, neg: str,
                           n: int, max_faults: int) -> list:
    """
    Pick a target with a valid minimal-lex solution within the bound.
    Preference:
      - target output != planned (no-fault) output
      - and preferably != input sequence
      - minimal cardinality, lexicographic-min within that cardinality
    Fallback to any feasible target if necessary (including empty set).
    """
    planned_out = apply_schedule(seq, sched, mask, pos, neg)
    input_out = list_to_canonical(seq)

    # First, try randomized candidates with k in [1..max_faults] to avoid trivial zero-fault cases
    k_upper = min(max_faults, n)
    indices = list(range(n))
    random.shuffle(indices)

    def viable_faults(f):
        t = apply_chain_with_faults(seq, sched, f, mask, pos, neg)
        if t == planned_out:
            return None
        sols = find_all_fault_sets(seq, sched, t, mask, pos, neg, n, max_faults, 30.0)
        if not sols:
            return None
        pick = _lexicographic_min(sols)
        # Ensure picked equals enumeration's lexicographic min and target differs from planned_out
        if apply_chain_with_faults(seq, sched, pick, mask, pos, neg) != planned_out:
            return pick
        return None

    # Try non-empty faults first
    for k in range(1, k_upper + 1):
        # sample a few combinations at random to speed up
        attempts = min(50, max(1, (n if n < 10 else 10)))
        for _ in range(attempts):
            comb = sorted(random.sample(range(n), k))
            pick = viable_faults(comb)
            if pick is not None:
                # Prefer target also different from input if possible; if not, still accept
                t_pick = apply_chain_with_faults(seq, sched, pick, mask, pos, neg)
                if t_pick != input_out:
                    return pick
                # keep as candidate if nothing better is found
                candidate = pick
                return candidate

    # Systematic small-k scan if randomized attempt fails
    for k in range(1, k_upper + 1):
        for comb in itertools.combinations(range(n), k):
            pick = viable_faults(list(comb))
            if pick is not None:
                return pick

    # Allow empty set if nothing else works
    sols_zero = find_all_fault_sets(seq, sched, planned_out, mask, pos, neg, n, max_faults, 10.0)
    if sols_zero:
        return _lexicographic_min(sols_zero)

    # Last resort: try any target even if equals planned_out (should be rare)
    for k in range(0, k_upper + 1):
        for comb in itertools.combinations(range(n), k):
            t = apply_chain_with_faults(seq, sched, list(comb), mask, pos, neg)
            sols = find_all_fault_sets(seq, sched, t, mask, pos, neg, n, max_faults, 10.0)
            if sols:
                return _lexicographic_min(sols)
    return []