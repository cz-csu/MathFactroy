# operation_12_5.py
import math
import ast
import random
from typing import List, Tuple, Optional

def E_multi(m: float, keys: List[float]) -> float:
    """
    Legacy helper, retained for compatibility. Not used by current puzzle.
    """
    r = m
    for k in keys:
        r = r % k
    return r

def _enumerate_strictly_increasing(r: int, start_v: int, end_v: int):
    """
    Generate all strictly increasing integer sequences of length r within [start_v, end_v], lexicographic order.
    """
    def helper(cur, next_min):
        if len(cur) == r:
            yield cur[:]
            return
        for v in range(next_min, end_v + 1):
            cur.append(v)
            yield from helper(cur, v + 1)
            cur.pop()
    yield from helper([], start_v)

def _enumerate_parity_alternating_increasing(r: int, start_v: int, end_v: int):
    """
    Generate strictly increasing sequences of length r within [start_v, end_v]
    with adjacent parity alternating. Lexicographic order preserved.
    This is a pruned enumerator specialized for condition family 1.
    """
    for first in range(start_v, end_v + 1):
        cur = [first]
        if r == 1:
            yield cur[:]
            continue

        def extend():
            if len(cur) == r:
                yield cur[:]
                return
            last = cur[-1]
            need_parity = 1 - (last % 2)
            # next must be > last, keep lex order
            for v in range(last + 1, end_v + 1):
                if (v % 2) == need_parity:
                    cur.append(v)
                    yield from extend()
                    cur.pop()

        yield from extend()

def _enumerate_multiples_chain(r: int, start_v: int, end_v: int):
    """
    Specialized generator for condition family 2:
    Generate all strictly increasing sequences of length r within [start_v, end_v]
    such that k_{i+1} is a positive integer multiple of k_i (ratio >= 2).
    Lexicographic order preserved by ascending choices.
    """
    def extend_chain(cur):
        if len(cur) == r:
            yield cur[:]
            return
        last = cur[-1]
        ratio = 2
        while True:
            nxt = last * ratio
            if nxt > end_v:
                break
            cur.append(nxt)
            yield from extend_chain(cur)
            cur.pop()
            ratio += 1

    for first in range(start_v, end_v + 1):
        if r == 1:
            yield [first]
        else:
            yield from extend_chain([first])

def _parity_alternating(seq: List[int]) -> bool:
    """
    Adjacent numbers have opposite parity.
    """
    for i in range(1, len(seq)):
        if (seq[i] % 2) == (seq[i - 1] % 2):
            return False
    return True

def _sum_divisible_by_r(seq: List[int], r: int) -> bool:
    return (sum(seq) % r) == 0

def _is_chain_of_multiples(seq: List[int]) -> Tuple[bool, List[int]]:
    """
    Check k_{j} is an integer multiple of k_{j-1}. Return (ok, ratios).
    ratios[j-1] = k_j // k_{j-1}.
    """
    ratios = []
    for j in range(1, len(seq)):
        if seq[j] % seq[j - 1] != 0:
            return (False, [])
        ratios.append(seq[j] // seq[j - 1])
    return (True, ratios)

def _distinct_ratio_condition(ratios: List[int]) -> bool:
    """
    Require at least two distinct integer ratios among adjacent pairs when there are at least two ratios.
    For r = 2 (only one ratio), this is vacuously satisfied.
    """
    return (len(ratios) < 2) or (len(set(ratios)) >= 2)

def _coprime_with_p(seq: List[int], p: int) -> bool:
    """
    Every key is coprime with p.
    """
    for v in seq:
        if math.gcd(v, p) != 1:
            return False
    return True

def _family1_filter(seq: List[int], r: int, p: int) -> bool:
    """
    Family 1: strictly increasing + parity alternating + sum divisible by r + each key coprime with p.
    """
    if not _parity_alternating(seq):
        return False
    if not _sum_divisible_by_r(seq, r):
        return False
    if not _coprime_with_p(seq, p):
        return False
    return True

def _family2_filter(seq: List[int], r: int, p: int) -> bool:
    """
    Family 2: strictly increasing + chain of multiples + sum divisible by r
              + ratio diversity (only when r >= 3) + each key coprime with p.
    """
    ok, ratios = _is_chain_of_multiples(seq)
    if not ok:
        return False
    if not _sum_divisible_by_r(seq, r):
        return False
    if not _distinct_ratio_condition(ratios):
        return False
    if not _coprime_with_p(seq, p):
        return False
    return True

def _collect_candidates(r: int, key_min: int, max_k: int, p: int, family: int, limit: Optional[int] = None) -> List[List[int]]:
    """
    Enumerate candidates in lexicographic order that pass the family filter.
    Early-stop when limit is reached.
    """
    res: List[List[int]] = []
    if family == 2:
        enumerator = _enumerate_multiples_chain(r, key_min, max_k)
    else:
        # Pruned enumerator for family 1 (parity alternating)
        enumerator = _enumerate_parity_alternating_increasing(r, key_min, max_k)

    for seq in enumerator:
        if family == 1:
            ok = _family1_filter(seq, r, p)
        elif family == 2:
            ok = _family2_filter(seq, r, p)
        else:
            raise ValueError('Unsupported condition_family')
        if ok:
            res.append(seq)
            if limit is not None and len(res) >= limit:
                break
    return res

def canonical_examples(r: int, p: int, example_count: int, key_min: int, max_k: int, condition_family: int) -> List[List[int]]:
    """
    Compute the lexicographically smallest example_count sequences that satisfy the chosen family.
    Raise ValueError if not enough sequences.
    """
    candidates = _collect_candidates(r, key_min, max_k, p, condition_family, limit=example_count)
    if len(candidates) < example_count:
        # Exhaustive search to be safe (in case limit early-stop missed any)
        candidates = _collect_candidates(r, key_min, max_k, p, condition_family, limit=None)
    if len(candidates) < example_count:
        raise ValueError('Not enough valid sequences under constraints to form canonical examples')
    return candidates[:example_count]

def build_answer_string(r: int, p: int, example_count: int, key_min: int, max_k: int, condition_family: int) -> str:
    """
    Construct the canonical answer string:
    condition_code=<condition_family>; examples=[[k11, ..., k1r], [k21, ..., k2r], ...]
    """
    if key_min < 1 or max_k <= key_min or r < 2 or example_count < 1:
        raise ValueError('Invalid parameter ranges for building the answer string')
    if condition_family not in (1, 2):
        raise ValueError('Invalid condition_family')
    examples = canonical_examples(r, p, example_count, key_min, max_k, condition_family)
    return f'condition_code={condition_family}; examples={examples}'

def _parse_prefix(ans: str):
    """
    Parse strings like: 'condition_code=<code>; examples=<payload>'
    Returns (code_int, payload_str) or raises ValueError.
    """
    if not isinstance(ans, str):
        raise ValueError('Answer is not a string')
    if not ans.startswith('condition_code='):
        raise ValueError('Missing condition_code prefix')
    semi = ans.find(';')
    if semi == -1:
        raise ValueError('Missing semicolon after condition_code')
    code_part = ans[len('condition_code='):semi].strip()
    try:
        code_int = int(code_part)
    except Exception:
        raise ValueError('condition_code must be integer')
    rest = ans[semi + 1:].strip()
    if not rest.startswith('examples='):
        raise ValueError('Missing examples prefix')
    payload = rest[len('examples='):].strip()
    return code_int, payload

def _is_lex_non_decreasing(list_of_seqs: List[List[int]]) -> bool:
    """
    Check sequences are in lexicographic non-decreasing order.
    """
    def cmp(a: List[int], b: List[int]) -> int:
        for x, y in zip(a, b):
            if x < y:
                return -1
            if x > y:
                return 1
        if len(a) < len(b):
            return -1
        if len(a) > len(b):
            return 1
        return 0
    for i in range(1, len(list_of_seqs)):
        if cmp(list_of_seqs[i - 1], list_of_seqs[i]) > 0:
            return False
    return True

def verify_answer_structure(ans: str, r: int, p: int, example_count: int, key_min: int, max_k: int, condition_family: int) -> bool:
    """
    Verify the returned answer string has:
      - header: condition_code=<condition_family>; examples=
      - examples equals the canonical lexicographically smallest valid set of size example_count
      - each sequence is r-length strictly increasing integer list within [key_min, max_k]
      - family-specific constraints, including coprimality with p
      - sequences ordered lexicographically non-decreasing
      - all groups mutually distinct (no duplicates)
    """
    try:
        code_int, payload = _parse_prefix(ans)
    except Exception:
        return False
    if code_int != condition_family:
        return False
    try:
        data = ast.literal_eval(payload)
    except Exception:
        return False
    if not isinstance(data, list) or len(data) != example_count:
        return False
    # group-level validation
    seen = set()
    for tup in data:
        if not isinstance(tup, list) or len(tup) != r:
            return False
        prev = key_min - 1
        for v in tup:
            if not isinstance(v, int):
                return False
            if v <= prev:
                return False
            if not (key_min <= v <= max_k):
                return False
            prev = v
        key = tuple(tup)
        if key in seen:
            return False
        seen.add(key)
    # Family-specific checks
    for tup in data:
        if condition_family == 1:
            if not _family1_filter(tup, r, p):
                return False
        elif condition_family == 2:
            if not _family2_filter(tup, r, p):
                return False
        else:
            return False
    # Lexicographic ordering check
    if not _is_lex_non_decreasing(data):
        return False
    # Canonical uniqueness check
    try:
        canon = canonical_examples(r, p, example_count, key_min, max_k, condition_family)
    except Exception:
        return False
    return data == canon

def demo_answer_format(r: int, example_count: int, condition_family: int) -> str:
    """
    Produce a format-only demo string matching the required structure with correct group count and length.
    Entries use alphabetical placeholders to emphasize that it is only a format example.
    Use comma+space separators to match the canonical printing style.
    """
    groups = []
    base_letters = 'abcdefghijklmnopqrstuvwxyz'
    for j in range(example_count):
        items = [f'{base_letters[(j + i) % 26]}{i + 1}' for i in range(r)]
        groups.append('[' + ', '.join(items) + ']')
    return f'condition_code={condition_family}; examples=[' + ', '.join(groups) + ']'

def pick_p(condition_family: int, r: int, key_min: int, max_k: int, example_count: int) -> int:
    """
    Choose p adaptively for the given parameters to ensure feasibility and maintain challenge:
      - Family 1 prefers odd p and delays p=1 to increase difficulty.
      - Family 2 mixes even/odd and also delays p=1.
    Strategy: try candidate p values and return the first that yields at least example_count valid sequences.
    If none meet the quota, return the one with the maximal count to reduce failure risk.
    """
    if condition_family == 1:
        candidate_ps = [3, 5, 7, 9, 11, 13, 15, 1]  # odd first, fallback to 1
        family = 1
    else:
        candidate_ps = [3, 4, 5, 6, 7, 8, 9, 10, 12, 2, 1]  # diverse, delay 1
        family = 2

    best_p = None
    best_count = -1
    for p in candidate_ps:
        try:
            found = _collect_candidates(r, key_min, max_k, p, family, limit=example_count)
            if len(found) >= example_count:
                return p
            # Full enumeration for accurate ranking
            found_full = _collect_candidates(r, key_min, max_k, p, family, limit=None)
            if len(found_full) > best_count:
                best_count = len(found_full)
                best_p = p
        except Exception:
            continue

    return best_p if best_p is not None else candidate_ps[-1]

def safe_max_key(key_min: int, r: int, condition_family: int, example_count: int) -> int:
    """
    Compute a robust upper bound for the key interval end to ensure feasibility.
    - Base: generous linear lower bound with randomness for diversity.
    - For family 2 (multiples chain), ensure end >= key_min * 2^(r-1) + slack.
    - For family 1 (parity alternating), ensure sufficient width for many combinations.
    """
    base = key_min + r + example_count + 50 + random.randint(0, 30)
    if condition_family == 2:
        # Ensure a chain with ratios >=2 can reach length r
        req = key_min * (2 ** (r - 1))
        slack = max(10, 5 * r)
        max_k = max(base, req + slack)
    else:
        # Ensure wide interval to allow alternating parity sequences under sum mod r and gcd constraints
        width_needed = r * 3 + 10
        max_k = max(base, key_min + width_needed)
    return int(max_k)