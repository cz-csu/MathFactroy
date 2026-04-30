# filename: puzzle_5_0.py
# Utilities for generating and encoding generalized alphametic puzzles
# with column-wise carry constraints and consistent hint pools.

import random
from typing import Dict, List, Tuple

def _num_with_len(nlen: int) -> int:
    """Generate a random integer with exactly nlen digits, no leading zero."""
    if nlen <= 0:
        nlen = 3
    lo = 10 ** (nlen - 1)
    hi = 10 ** nlen - 1
    return random.randint(lo, hi)

def _digits_str(n: int) -> str:
    """Return the string form of n with no leading zeros."""
    return str(n)

def _distinct_letters_from_words(w1: str, w2: str, w3: str) -> List[str]:
    """Collect distinct letters appearing in the three words, return as a list."""
    s = set()
    for ch in w1 + w2 + w3:
        s.add(ch)
    return list(s)

def _invert_map(d2l: Dict[str, str]) -> Dict[str, int]:
    """Invert {digit_char -> letter} into {letter -> int_digit}."""
    inv = {}
    for d, L in d2l.items():
        inv[L] = int(d)
    return inv

def _compute_carries_from_numbers(a_str: str, b_str: str, c_str: str) -> List[int]:
    """
    Compute column-wise carries for the equation a + b = c.
    Rightmost column index is 0. carry[0] is the initial carry-in (0).
    Returns a list of length len(c_str) + 1, where carry[len(c_str)] == 0.
    """
    ra = list(map(int, a_str[::-1]))
    rb = list(map(int, b_str[::-1]))
    rc = list(map(int, c_str[::-1]))
    l3 = len(c_str)
    carries = [0] * (l3 + 1)
    for i in range(l3):
        ai = ra[i] if i < len(ra) else 0
        bi = rb[i] if i < len(rb) else 0
        s = ai + bi + carries[i]
        # rc[i] must equal s % 10 in the true numbers
        # Next carry:
        carries[i + 1] = 1 if s >= 10 else 0
    # Final carry-out is 0 (already reflected in c_str length)
    carries[-1] = 0
    return carries

def generate_alphametic(min_len: int, max_len: int) -> Dict[str, object]:
    """
    Generate a cryptarithm W1 + W2 = W3 with randomized structure.
    Returns a dict: {
      'word1': str, 'word2': str, 'word3': str,
      'letters': List[str],
      'sol_map': Dict[str, int],           # letter -> digit true mapping
      'carry_solution': List[int]          # true carries per column (len(word3)+1)
    }
    The letters are uppercase and unique across all digits used in the equation.
    """
    # Safety clamps
    if min_len < 3:
        min_len = 3
    if max_len < min_len:
        max_len = min_len
    if max_len > 6:
        max_len = 6

    alphabet = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    for _ in range(5000):
        l1 = random.randint(min_len, max_len)
        l2 = random.randint(min_len, max_len)
        a = _num_with_len(l1)
        b = _num_with_len(l2)
        c = a + b
        a_str, b_str, c_str = _digits_str(a), _digits_str(b), _digits_str(c)

        # Result length bounds, keep reasonable size
        if len(c_str) < 3 or len(c_str) > 7:
            continue

        used_digits = sorted(set(list(a_str + b_str + c_str)))
        if len(used_digits) > 10:
            continue

        # Heuristic: require at least 7 distinct digits to increase complexity
        if len(used_digits) < 7:
            continue

        # Map each used digit to a unique uppercase letter
        letters_pool = alphabet.copy()
        random.shuffle(letters_pool)
        chosen_letters = letters_pool[:len(used_digits)]
        digit_to_letter = {d: chosen_letters[i] for i, d in enumerate(used_digits)}

        def encode_word_from_number_str(s: str) -> str:
            return "".join(digit_to_letter[ch] for ch in s)

        w1 = encode_word_from_number_str(a_str)
        w2 = encode_word_from_number_str(b_str)
        w3 = encode_word_from_number_str(c_str)
        letters = _distinct_letters_from_words(w1, w2, w3)

        # Build true solution: letter -> digit
        sol_map = _invert_map(digit_to_letter)
        carry_solution = _compute_carries_from_numbers(a_str, b_str, c_str)

        return {
            'word1': w1,
            'word2': w2,
            'word3': w3,
            'letters': letters,
            'sol_map': sol_map,
            'carry_solution': carry_solution
        }

    # Fallback: deterministic simple case (unlikely)
    a, b = 123, 456
    c = a + b
    a_str, b_str, c_str = str(a), str(b), str(c)
    used_digits = sorted(set(list(a_str + b_str + c_str)))
    letters_pool = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    chosen_letters = letters_pool[:len(used_digits)]
    digit_to_letter = {d: chosen_letters[i] for i, d in enumerate(used_digits)}
    def enc(s: str) -> str:
        return "".join(digit_to_letter[ch] for ch in s)
    w1, w2, w3 = enc(a_str), enc(b_str), enc(c_str)
    letters = _distinct_letters_from_words(w1, w2, w3)
    sol_map = _invert_map(digit_to_letter)
    carry_solution = _compute_carries_from_numbers(a_str, b_str, c_str)
    return {
        'word1': w1, 'word2': w2, 'word3': w3,
        'letters': letters,
        'sol_map': sol_map,
        'carry_solution': carry_solution
    }

def encode_word_value(word: str, digit_map: Dict[str, object]):
    """
    Build a Z3 linear expression for the numeric value of the given word.
    Uses Horner form to avoid Python's sum() and pow() inside YAML formulas.
    digit_map is expected to be the 'digit' symbol dictionary from the YAML.
    """
    res = 0
    for ch in word:
        res = res * 10 + digit_map[ch]
    return res

def column_addition_eq(word1: str, word2: str, word3: str,
                       digit_map: Dict[str, object],
                       carry_map: Dict[int, object]) -> List[object]:
    """
    Generate per-column addition constraints with carries.
    Rightmost column is index 0. For each i:
        a_i + b_i + carry[i] == c_i + 10 * carry[i+1]
    Missing digits are treated as 0.
    Returns a list of Z3 equality expressions. Use And(...) in YAML to combine.
    """
    l1 = len(word1)
    l2 = len(word2)
    l3 = len(word3)
    constraints = []
    for i in range(l3):
        a = digit_map[word1[l1 - 1 - i]] if i < l1 else 0
        b = digit_map[word2[l2 - 1 - i]] if i < l2 else 0
        c = digit_map[word3[l3 - 1 - i]]
        constraints.append(a + b + carry_map[i] == c + 10 * carry_map[i + 1])
    return constraints

def parity_eq(expr, parity: int):
    """
    Return a Z3 boolean expression asserting expr has the given parity.
    parity = 0 for even, 1 for odd.
    Using Python '%' on Z3 Int expressions yields Z3 Mod internally.
    """
    return (expr % 2) == parity

# -----------------------------
# Consistent hint pool builders
# -----------------------------

def compute_parity_pool(letters: List[str], sol_map: Dict[str, int]) -> List[Tuple[str, int]]:
    """Return list of (letter, parity) pairs consistent with the true mapping."""
    return [(l, 0 if sol_map[l] % 2 == 0 else 1) for l in letters]

def compute_relation_pool(letters: List[str], sol_map: Dict[str, int]) -> List[Tuple[str, str, int]]:
    """
    Return list of (a, b, dir) triples with a != b.
    dir = 0 means a > b; dir = 1 means a < b, consistent with true mapping.
    """
    triples = []
    n = len(letters)
    for i in range(n):
        a = letters[i]
        for j in range(n):
            if i == j:
                continue
            b = letters[j]
            dirv = 0 if sol_map[a] > sol_map[b] else 1
            triples.append((a, b, dirv))
    return triples

def compute_carry_pool(carry_solution: List[int]) -> List[Tuple[int, int]]:
    """
    Return list of (position, value) pairs for informative carry positions.
    To avoid repeating obvious environment clues, exclude position 0 (initial carry)
    and the final position len(word3) (final carry-out).
    """
    n = len(carry_solution)
    # positions: 1..n-2 (inclusive) when n >= 3; else empty
    res: List[Tuple[int, int]] = []
    for i in range(1, max(1, n - 1)):
        if i < n - 1:
            res.append((i, carry_solution[i]))
    return res

def compute_even_thresholds(letters: List[str], sol_map: Dict[str, int]) -> List[int]:
    """
    Return a small set of thresholds that are guaranteed feasible:
    {max(0, evens-1), evens}
    """
    evens = sum(1 for l in letters if sol_map[l] % 2 == 0)
    cand = {max(0, evens - 1), evens}
    return sorted(list(cand))

def compute_linear_combos_pool(letters: List[str], sol_map: Dict[str, int]) -> List[Tuple[str, str, str, int]]:
    """
    Return valid quadruples (a, b, c, k) with distinct a, b, c, and k in {0,1,2}
    such that sol_map[a] + sol_map[b] == sol_map[c] + k.
    """
    combos: List[Tuple[str, str, str, int]] = []
    n = len(letters)
    for i in range(n):
        a = letters[i]
        for j in range(n):
            if j == i:
                continue
            b = letters[j]
            for t in range(n):
                if t == i or t == j:
                    continue
                c = letters[t]
                sa = sol_map[a] + sol_map[b]
                sc = sol_map[c]
                diff = sa - sc
                if diff in (0, 1, 2):
                    combos.append((a, b, c, diff))
    random.shuffle(combos)
    return combos[:80] if len(combos) > 80 else combos