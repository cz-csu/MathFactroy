# puzzle_3_0.py
import random
from typing import List, Tuple, Dict, Optional

def _falling_factorial(n: int, r: int) -> int:
    """Compute nPr = n * (n-1) * ... * (n-r+1) for 0 <= r <= n."""
    if r < 0 or r > n:
        return 0
    res = 1
    for i in range(r):
        res *= (n - i)
    return res

def gen_letter_bag(min_size: int, max_size: int) -> List[str]:
    """
    Generate a random bag of distinct lowercase letters.
    - min_size, max_size inclusive bounds, with 2 <= min_size <= max_size <= 26.
    - Returns a list of lowercase letters (unordered set semantics).
    """
    low = max(2, int(min_size))
    high = min(26, int(max_size))
    if low > high:
        low, high = high, low
    size = random.randint(low, high)
    alphabet = [chr(ord('a') + i) for i in range(26)]
    letters = random.sample(alphabet, size)
    return letters

def format_items(items: List[str], empty_word: str) -> str:
    """
    Join items with a single space. If empty, return the provided placeholder word.
    """
    if not items:
        return empty_word
    return ' '.join(items)

def _is_vowel(ch: str) -> bool:
    return ch.lower() in {'a', 'e', 'i', 'o', 'u'}

def gen_rules(letters: List[str]) -> Dict[str, object]:
    """
    Randomize rule configuration for a letter bag:
    - ban: list of lowercase letters to remove from usable set
    - first_allowed: list of lowercase letters allowed for the first position (non-empty)
    - order_mode: one of ['a2z', 'z2a', 'vowel_first', 'consonant_first', 'custom']
    - order_map: dict letter -> priority number when order_mode == 'custom', else {}
    """
    base = sorted([c.lower() for c in letters])
    n = len(base)
    # ensure at least 2 letters remain
    max_ban = max(0, min(2, n - 2))
    ban_count = random.randint(0, max_ban)
    ban = random.sample(base, ban_count) if ban_count > 0 else []

    order_mode = random.choice(['a2z', 'z2a', 'vowel_first', 'consonant_first', 'custom'])
    order_map: Dict[str, int] = {}
    if order_mode == 'custom':
        after_ban = [c for c in base if c not in ban]
        prios = random.sample(range(1, 100), len(after_ban))
        order_map = {c: p for c, p in zip(after_ban, prios)}

    after_ban = [c for c in base if c not in ban]
    if not after_ban:
        ban = []
        after_ban = base[:]

    mode = random.choice(['any', 'subset', 'vowels', 'consonants'])
    if mode == 'any':
        first_allowed = after_ban[:]
    elif mode == 'vowels':
        first_allowed = [c for c in after_ban if _is_vowel(c)]
        if not first_allowed:
            first_allowed = after_ban[:]
    elif mode == 'consonants':
        first_allowed = [c for c in after_ban if not _is_vowel(c)]
        if not first_allowed:
            first_allowed = after_ban[:]
    else:
        k = random.randint(1, min(3, len(after_ban)))
        first_allowed = sorted(random.sample(after_ban, k))

    return {
        'ban': ban,
        'first_allowed': first_allowed,
        'order_mode': order_mode,
        'order_map': order_map
    }

def finalize_pool(letters: List[str], rules: Dict[str, object]) -> List[str]:
    """
    Produce the final usable lowercase letters after applying bans.
    Sorted a..z for display purposes.
    """
    base = sorted([c.lower() for c in letters])
    ban = set(rules.get('ban', []))
    pool = [c for c in base if c not in ban]
    return sorted(pool)

def _ordered_pool(pool: List[str], rules: Dict[str, object]) -> List[str]:
    """
    Return the pool ordered according to rules['order_mode'] and rules['order_map'] if needed.
    """
    mode: str = rules.get('order_mode', 'a2z')
    order_map: Dict[str, int] = rules.get('order_map', {})
    if mode == 'a2z':
        return sorted(pool)
    if mode == 'z2a':
        return sorted(pool, reverse=True)
    if mode == 'vowel_first':
        return sorted(pool, key=lambda c: (0 if _is_vowel(c) else 1, c))
    if mode == 'consonant_first':
        return sorted(pool, key=lambda c: (0 if not _is_vowel(c) else 1, c))
    # custom
    return sorted(pool, key=lambda c: (order_map.get(c, 0), c))

def get_ordered_pool(letters: List[str], rules: Dict[str, object]) -> List[str]:
    """
    External operator: return the ordered usable letters for a group.
    """
    pool = finalize_pool(letters, rules)
    return _ordered_pool(pool, rules)

def letter_rank_map(letters: List[str], rules: Dict[str, object]) -> Dict[str, int]:
    """
    Map each usable letter to its 1-based position in the group's comparison order.
    """
    ordered = get_ordered_pool(letters, rules)
    return {c: i + 1 for i, c in enumerate(ordered)}

def word_score(word: str, letters: List[str], rules: Dict[str, object]) -> int:
    """
    Sum of per-letter ranks in the group's comparison order.
    """
    ranks = letter_rank_map(letters, rules)
    return sum(ranks.get(ch, 0) for ch in word)

def format_order_desc(rules: Dict[str, object]) -> str:
    """
    Return a human-readable description for the ordering mode.
    Avoid braces in output. For custom mode, return mapping as a->n b->m ...
    """
    mode: str = rules.get('order_mode', 'a2z')
    if mode == 'a2z':
        return '按照字母表从a到z的升序比较'
    if mode == 'z2a':
        return '按照字母表从z到a的降序比较'
    if mode == 'vowel_first':
        return '元音优先的升序比较 先比较元音a e i o u 再比较其他字母'
    if mode == 'consonant_first':
        return '辅音优先的升序比较 先比较非元音字母 再比较元音字母'
    order_map: Dict[str, int] = rules.get('order_map', {})
    if not order_map:
        return '自定义优先级顺序'
    pairs = ' '.join([f'{k}->{order_map[k]}' for k in sorted(order_map.keys())])
    return f'自定义优先级顺序 按以下数字从小到大比较 {pairs}'

def _total_count_for_length(pool: List[str], first_allowed: List[str], L: int) -> int:
    """
    Count valid strings of length L with no repeated letters and first letter in first_allowed.
    """
    n = len(pool)
    if L < 1 or L > n:
        return 0
    m = len([c for c in first_allowed if c in pool])
    if m == 0:
        return 0
    return m * _falling_factorial(n - 1, L - 1)

def gen_tasks_rules(letters: List[str], rules: Dict[str, object], task_num: int,
                    min_len: int, max_len: int, max_total: Optional[int] = None) -> Dict[str, List[int]]:
    """
    Generate tasks under rules with optional complexity cap:
    - Compute feasible (L, k) pairs while respecting first-letter constraint.
    - If max_total is provided, for each L only consider up to max_total total candidates.
    - Ensure pairs are unique and valid.
    """
    pool = finalize_pool(letters, rules)
    n = len(pool)
    if n < 2:
        rules = dict(rules)
        rules['ban'] = []
        pool = finalize_pool(letters, rules)
        n = len(pool)
    Lmin = max(2, int(min_len))
    Lmax = int(max_len)
    if Lmax < Lmin:
        Lmax = Lmin
    Lmax = min(Lmax, n)

    first_allowed = [c for c in rules.get('first_allowed', []) if c in pool]
    if not first_allowed:
        first_allowed = pool[:]

    candidates: List[Tuple[int, int]] = []
    for L in range(Lmin, Lmax + 1):
        total = _total_count_for_length(pool, first_allowed, L)
        if total <= 0:
            continue
        limit = total if (max_total is None) else min(total, int(max_total))
        for k in range(1, limit + 1):
            candidates.append((L, k))

    # Fallback: if still empty, relax first-letter constraint to all usable pool
    if not candidates:
        first_allowed = pool[:]
        for L in range(Lmin, Lmax + 1):
            total = _total_count_for_length(pool, first_allowed, L)
            if total <= 0:
                continue
            limit = total if (max_total is None) else min(total, int(max_total))
            for k in range(1, limit + 1):
                candidates.append((L, k))

    if task_num > len(candidates):
        task_num = len(candidates)
    chosen = random.sample(candidates, task_num)
    random.shuffle(chosen)
    lengths = [L for (L, _) in chosen]
    ranks = [k for (_, k) in chosen]
    return {'lengths': lengths, 'ranks': ranks}

def _kth_word_with_rules(letters: List[str], rules: Dict[str, object], L: int, k: int) -> str:
    """
    Compute the k-th word (1-based) among valid strings under rules:
    - Use lowercase letters from 'letters' after bans.
    - No repeated letters within a word.
    - First letter must be in rules['first_allowed'] intersect usable pool; if empty, default to full pool.
    - Lexicographic order defined by rules['order_mode'] and order_map if custom.
    """
    pool = finalize_pool(letters, rules)
    ordered = _ordered_pool(pool, rules)
    n = len(ordered)
    if L < 1 or L > n:
        raise ValueError('Invalid length')
    first_allowed = [c for c in rules.get('first_allowed', []) if c in pool]
    if not first_allowed:
        first_allowed = ordered[:]

    total = _total_count_for_length(ordered, first_allowed, L)
    if k < 1 or k > total:
        raise ValueError('k out of range for given L and letters under rules')

    k_remaining = k - 1
    out_chars: List[str] = []
    # Position 1 with first-letter constraint
    for i, c in enumerate(list(ordered)):
        if c not in first_allowed:
            continue
        block_size = _falling_factorial(n - 1, L - 1)
        if k_remaining >= block_size:
            k_remaining -= block_size
        else:
            out_chars.append(c)
            ordered.pop(i)
            n -= 1
            break
    # Positions 2..L without extra constraints
    for pos in range(2, L + 1):
        block_size = _falling_factorial(n - 1, L - pos)
        idx = k_remaining // block_size if block_size > 0 else 0
        if idx >= n:
            idx = n - 1
        out_chars.append(ordered[idx])
        k_remaining = k_remaining % block_size if block_size > 0 else 0
        ordered.pop(idx)
        n -= 1
    return ''.join(out_chars)

def kth_words_rules(letters: List[str], lengths: List[int], ranks: List[int], rules: Dict[str, object]) -> List[str]:
    """
    Compute the list of words for given lengths and ranks under the rule configuration.
    Output order matches the input (length,k) pair order.
    """
    if len(lengths) != len(ranks):
        raise ValueError('Lengths and ranks must have the same size')
    res: List[str] = []
    for L, k in zip(lengths, ranks):
        res.append(_kth_word_with_rules(letters, rules, int(L), int(k)))
    return res

def rank_merge(letters1: List[str], lengths1: List[int], ranks1: List[int], rules1: Dict[str, object],
               letters2: List[str], lengths2: List[int], ranks2: List[int], rules2: Dict[str, object]) -> List[str]:
    """
    Compute group1 and group2 word lists, score each word by sum of letter ranks in its group's order,
    then merge and sort by (score asc, word asc in a..z). Return the merged word list.
    """
    words1 = kth_words_rules(letters1, lengths1, ranks1, rules1)
    words2 = kth_words_rules(letters2, lengths2, ranks2, rules2)
    # rank maps
    r1 = letter_rank_map(letters1, rules1)
    r2 = letter_rank_map(letters2, rules2)
    scored = []
    for w in words1:
        s = sum(r1.get(ch, 0) for ch in w)
        scored.append((s, w))
    for w in words2:
        s = sum(r2.get(ch, 0) for ch in w)
        scored.append((s, w))
    scored.sort(key=lambda t: (t[0], t[1]))
    return [w for _, w in scored]

def format_answer(words: List[str]) -> str:
    """
    Format the list of words into the required double square brackets.
    Output example: [[abc def]]
    """
    return f"[[{' '.join(words)}]]"

def format_pairs(lengths: List[int], ranks: List[int]) -> str:
    """
    Format paired (length, rank) as 'L1,k1 L2,k2 ...'
    """
    return ' '.join([f'{int(L)},{int(k)}' for L, k in zip(lengths, ranks)])

def format_first_allowed(letters: List[str], rules: Dict[str, object], first_allowed: List[str], placeholder: str) -> str:
    """
    If first_allowed equals the full usable pool, return placeholder; otherwise return joined list.
    """
    pool = finalize_pool(letters, rules)
    fa = [c for c in first_allowed if c in pool]
    if not fa:
        fa = pool[:]
    if set(fa) == set(pool):
        return placeholder
    return ' '.join(sorted(fa))

def format_rank_map(letters: List[str], rules: Dict[str, object]) -> str:
    """
    Produce a plain-text 'a:1 b:2 c:3' mapping following the group's comparison order.
    """
    rmap = letter_rank_map(letters, rules)
    # Sort by the actual letter order list to make it intuitive
    ordered = get_ordered_pool(letters, rules)
    return ' '.join([f'{ch}:{rmap[ch]}' for ch in ordered])

def validate_group(letters: List[str], lengths: List[int], ranks: List[int], rules: Dict[str, object],
                   words: List[str]) -> bool:
    """
    Validate a group's answer list:
    - recomputed words match exactly
    - each word length matches specified length
    - letters all from usable pool, no repeats per word
    """
    try:
        expected = kth_words_rules(letters, lengths, ranks, rules)
    except Exception:
        return False
    if expected != words:
        return False
    pool = set(finalize_pool(letters, rules))
    for w, L in zip(words, lengths):
        if len(w) != int(L):
            return False
        if any(ch not in pool for ch in w):
            return False
        if len(set(w)) != len(w):
            return False
    return True

def validate_uniqueness(letters1: List[str], lengths1: List[int], ranks1: List[int], rules1: Dict[str, object],
                        letters2: List[str], lengths2: List[int], ranks2: List[int], rules2: Dict[str, object],
                        merged: List[str]) -> bool:
    """
    Validate:
    - group answers are deterministic and correct
    - two groups produce disjoint word sets to avoid ambiguity as stated in the puzzle text
    - merged ranking equals recomputed ranking
    """
    try:
        w1 = kth_words_rules(letters1, lengths1, ranks1, rules1)
        w2 = kth_words_rules(letters2, lengths2, ranks2, rules2)
    except Exception:
        return False
    # Disallow same word appearing in both groups (align with textual constraint)
    if set(w1) & set(w2):
        return False
    merged2 = rank_merge(letters1, lengths1, ranks1, rules1, letters2, lengths2, ranks2, rules2)
    return merged == merged2

def gen_tasks(letters: List[str], task_num: int, min_len: int, max_len: int) -> Dict[str, List[int]]:
    """
    Original fixed-rule generator: no bans, standard a..z order, no first-letter constraint.
    """
    n = len(letters)
    Lmin = max(2, int(min_len))
    Lmax = int(max_len)
    if Lmax < Lmin:
        Lmax = Lmin
    Lmax = min(Lmax, n)
    base = sorted([c.lower() for c in letters])
    candidates: List[Tuple[int, int]] = []
    for L in range(Lmin, Lmax + 1):
        total = _falling_factorial(n, L)
        for k in range(1, total + 1):
            candidates.append((L, k))
    if task_num > len(candidates):
        task_num = len(candidates)
    chosen = random.sample(candidates, task_num)
    random.shuffle(chosen)
    lengths = [L for (L, _) in chosen]
    ranks = [k for (_, k) in chosen]
    return {'lengths': lengths, 'ranks': ranks}

def _kth_word_from_letters(letters: List[str], L: int, k: int) -> str:
    """
    Original fixed-rule k-th word solver: a..z order, no bans, no first-letter constraint.
    """
    if L < 0 or L > len(letters):
        raise ValueError("Invalid length")
    pool = sorted([c.lower() for c in letters])
    total = _falling_factorial(len(pool), L)
    if k < 1 or k > total:
        raise ValueError("k out of range for given L and letters")
    k_remaining = k - 1
    out_chars: List[str] = []
    for pos in range(1, L + 1):
        block_size = _falling_factorial(len(pool) - 1, L - pos)
        idx = k_remaining // block_size if block_size > 0 else 0
        if idx >= len(pool):
            idx = len(pool) - 1
        out_chars.append(pool[idx])
        k_remaining = k_remaining % block_size if block_size > 0 else 0
        pool.pop(idx)
    return ''.join(out_chars)

def kth_words(letters: List[str], lengths: List[int], ranks: List[int]) -> List[str]:
    """
    Original fixed-rule list solver.
    """
    if len(lengths) != len(ranks):
        raise ValueError("Lengths and ranks must have the same size")
    res: List[str] = []
    for L, k in zip(lengths, ranks):
        res.append(_kth_word_from_letters(letters, int(L), int(k)))
    return res

def combined_answer(letters1: List[str], lengths1: List[int], ranks1: List[int], rules1: Dict[str, object],
                    letters2: List[str], lengths2: List[int], ranks2: List[int], rules2: Dict[str, object]) -> str:
    """
    Build the unified final answer string:
    [[group1_words]]====[[group2_words]]====[[merged_sorted_words]]
    """
    words1 = kth_words_rules(letters1, lengths1, ranks1, rules1)
    words2 = kth_words_rules(letters2, lengths2, ranks2, rules2)
    merged = rank_merge(letters1, lengths1, ranks1, rules1, letters2, lengths2, ranks2, rules2)
    return f"{format_answer(words1)}===={format_answer(words2)}===={format_answer(merged)}"

def validate_combined(letters1: List[str], lengths1: List[int], ranks1: List[int], rules1: Dict[str, object],
                      letters2: List[str], lengths2: List[int], ranks2: List[int], rules2: Dict[str, object],
                      tasks_num1: int, tasks_num2: int, combined: str) -> bool:
    """
    Validate the unified final answer string equals the recomputed standard and all internal checks pass.
    """
    try:
        words1 = kth_words_rules(letters1, lengths1, ranks1, rules1)
        words2 = kth_words_rules(letters2, lengths2, ranks2, rules2)
        merged = rank_merge(letters1, lengths1, ranks1, rules1, letters2, lengths2, ranks2, rules2)
    except Exception:
        return False
    if len(words1) != int(tasks_num1) or len(words2) != int(tasks_num2):
        return False
    # Group-level validations
    if not validate_group(letters1, lengths1, ranks1, rules1, words1):
        return False
    if not validate_group(letters2, lengths2, ranks2, rules2, words2):
        return False
    if not validate_uniqueness(letters1, lengths1, ranks1, rules1, letters2, lengths2, ranks2, rules2, merged):
        return False
    expected = f"{format_answer(words1)}===={format_answer(words2)}===={format_answer(merged)}"
    return combined == expected