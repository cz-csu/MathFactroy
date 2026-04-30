# filename: puzzle_4_7.py
import random
import time
from collections import Counter
from typing import List, Tuple, Dict, Any

# -----------------------------
# Master bank and helpers
# -----------------------------
def _master_bank() -> List[str]:
    # Astronomy-themed, lowercase, simple alphabet-only words
    return [
        # core celestial
        'star','moon','sun','sky','nova','comet','meteor','orbit','astro','space','galaxy','nebula','quasar',
        # instruments and related
        'scope','lens','probe','rover','radar','laser',
        # descriptors and phenomena
        'flare','gamma','burst','ray','light','dark','eclipse','shadow','polar','north','south','east','west',
        'blue','red','green',
        # matter and structures
        'ring','belt','dust','gas','ion','plasma','dwarf','giant','black','hole','void','pulse','cloud','field',
        # movements and zones
        'drift','tilt','equinox','solstice','axis','spin','phase','tidal',
        # extras
        'zenith','nadir','aurora','cosmic','helios','lunar','solar'
    ]

def _keywords() -> set:
    # Preferred anchors that read naturally
    return {'star','moon','sky','sun','nova','comet','orbit','astro','space'}

def _counter_of_words(words: List[str]) -> Counter:
    c = Counter()
    for w in words:
        c.update(w)
    return c

def _shuffle_letters(letters: str) -> str:
    arr = list(letters)
    random.shuffle(arr)
    return ''.join(arr)

def _format_bank_desc(bank: List[str]) -> str:
    # Render without English quotes
    return ', '.join(bank)

# -----------------------------
# Rule machinery
# -----------------------------
_VOWELS = set('aeiou')
_ALL_LETTERS = set('abcdefghijklmnopqrstuvwxyz')
_CONSONANTS = _ALL_LETTERS - _VOWELS

def _vowel_count(w: str) -> int:
    return sum(1 for ch in w if ch in _VOWELS)

def _consonant_count(w: str) -> int:
    return sum(1 for ch in w if ch in _CONSONANTS)

def _unique_letters_count(w: str) -> int:
    return len(set(w))

def _has_adjacent_double(w: str) -> bool:
    for i in range(len(w) - 1):
        if w[i] == w[i + 1]:
            return True
    return False

def _describe_single_rule(r: Dict[str, Any]) -> str:
    t = r['type']
    if t == 'len_eq':
        return f"长度为 {r['len']}"
    if t == 'starts':
        return f"首字母为 {r['ch']}"
    if t == 'ends':
        return f"尾字母为 {r['ch']}"
    if t == 'contains':
        return f"包含字母 {r['ch']}"
    if t == 'vowel_count_eq':
        return f"元音个数为 {r['v']} 元音字母为 a e i o u"
    if t == 'consonant_count_eq':
        return f"辅音个数为 {r['c']} 辅音为除去元音的英文小写字母"
    if t == 'no_adjacent_double':
        return "不含相邻重复字母"
    if t == 'unique_letters_count_eq':
        return f"不同字母的种类数为 {r['u']}"
    return ""

def _check_word_against_rules(w: str, rules: List[Dict[str, Any]]) -> bool:
    for r in rules:
        t = r['type']
        if t == 'len_eq':
            if len(w) != r['len']:
                return False
        elif t == 'starts':
            if not w.startswith(r['ch']):
                return False
        elif t == 'ends':
            if not w.endswith(r['ch']):
                return False
        elif t == 'contains':
            if r['ch'] not in w:
                return False
        elif t == 'vowel_count_eq':
            if _vowel_count(w) != r['v']:
                return False
        elif t == 'consonant_count_eq':
            if _consonant_count(w) != r['c']:
                return False
        elif t == 'no_adjacent_double':
            if _has_adjacent_double(w):
                return False
        elif t == 'unique_letters_count_eq':
            if _unique_letters_count(w) != r['u']:
                return False
        else:
            return False
    return True

def _describe_global_rule(r: Dict[str, Any]) -> str:
    t = r['type']
    if t == 'start_distinct':
        return "两词的首字母不同"
    if t == 'share_letter':
        return "两词至少共享一个字母"
    if t == 'disjoint_letters':
        return "两词没有共同字母"
    if t == 'length_diff_eq':
        return f"两词长度差为 {r['d']}"
    if t == 'union_unique_count_eq':
        return f"两词不同字母的总种类数为 {r['u']}"
    if t == 'common_letters_exact_k':
        return f"两词共享字母的个数为 {r['k']}"
    return ""

def _check_global_rules(w2: str, w3: str, rules: List[Dict[str, Any]]) -> bool:
    for r in rules:
        t = r['type']
        if t == 'start_distinct':
            if not (w2[0] != w3[0]):
                return False
        elif t == 'share_letter':
            if len(set(w2).intersection(set(w3))) == 0:
                return False
        elif t == 'disjoint_letters':
            if len(set(w2).intersection(set(w3))) != 0:
                return False
        elif t == 'length_diff_eq':
            if abs(len(w2) - len(w3)) != r['d']:
                return False
        elif t == 'union_unique_count_eq':
            if len(set(w2).union(set(w3))) != r['u']:
                return False
        elif t == 'common_letters_exact_k':
            if len(set(w2).intersection(set(w3))) != r['k']:
                return False
        else:
            return False
    return True

def _describe_anchor_rule(r: Dict[str, Any]) -> str:
    t = r['type']
    if t == 'anchor_common_slot2_k':
        return f"锚词与槽二共享字母的个数为 {r['k']}"
    if t == 'anchor_last_diff_both':
        return "锚词的尾字母与两词皆不同"
    if t == 'anchor_first_equal_exactly_one':
        return "锚词的首字母与两词中恰有一个相同"
    return ""

def _check_anchor_rules(anchor: str, w2: str, w3: str, rules: List[Dict[str, Any]]) -> bool:
    for r in rules:
        t = r['type']
        if t == 'anchor_common_slot2_k':
            if len(set(anchor).intersection(set(w2))) != r['k']:
                return False
        elif t == 'anchor_last_diff_both':
            if anchor[-1] == w2[-1] or anchor[-1] == w3[-1]:
                return False
        elif t == 'anchor_first_equal_exactly_one':
            cnt = int(anchor[0] == w2[0]) + int(anchor[0] == w3[0])
            if cnt != 1:
                return False
        else:
            return False
    return True

def _order_pair(a: str, b: str, ordering_name: str) -> Tuple[str, str]:
    # Slot assignment uses this ordering rule
    if ordering_name == 'alpha':
        return tuple(sorted([a, b]))
    elif ordering_name == 'len_alpha':
        # length ascending, then alphabetical
        if len(a) < len(b):
            return (a, b)
        if len(a) > len(b):
            return (b, a)
        return tuple(sorted([a, b]))
    else:
        # default to alpha
        return tuple(sorted([a, b]))

def _ordering_desc(ordering_name: str) -> str:
    # Human-readable description of slot-assignment ordering
    if ordering_name == 'alpha':
        return "字母序从小到大"
    if ordering_name == 'len_alpha':
        return "长度升序再按字母序 若长度相同按字母序"
    return "字母序从小到大"

def _enumerate_pairs_dynamic(
    bank: List[str],
    anchor: str,
    target_counter: Counter,
    ordering_name: str,
    slot2_rules: List[Dict[str, Any]],
    slot3_rules: List[Dict[str, Any]],
    global_rules: List[Dict[str, Any]],
    anchor_rules: List[Dict[str, Any]]
) -> List[Tuple[str, str]]:
    other = [w for w in bank if w != anchor]
    cands = []
    n = len(other)
    for i in range(n):
        for j in range(i + 1, n):
            a = other[i]
            b = other[j]
            w2, w3 = _order_pair(a, b, ordering_name)
            if not _check_word_against_rules(w2, slot2_rules):
                continue
            if not _check_word_against_rules(w3, slot3_rules):
                continue
            if not _check_global_rules(w2, w3, global_rules):
                continue
            if not _check_anchor_rules(anchor, w2, w3, anchor_rules):
                continue
            if _counter_of_words([anchor, w2, w3]) == target_counter:
                cands.append((w2, w3))
    # Deduplicate
    seen = set()
    uniq = []
    for p in cands:
        if p not in seen:
            seen.add(p)
            uniq.append(p)
    return uniq

def _make_slot_rule_pool(w: str) -> List[Dict[str, Any]]:
    pool: List[Dict[str, Any]] = []
    pool.append({'type': 'len_eq', 'len': len(w)})
    pool.append({'type': 'starts', 'ch': w[0]})
    pool.append({'type': 'ends', 'ch': w[-1]})
    uniq_letters = sorted(set(w))
    if uniq_letters:
        ch = random.choice(uniq_letters)
        pool.append({'type': 'contains', 'ch': ch})
    vc = _vowel_count(w)
    pool.append({'type': 'vowel_count_eq', 'v': vc})
    cc = _consonant_count(w)
    pool.append({'type': 'consonant_count_eq', 'c': cc})
    pool.append({'type': 'no_adjacent_double'})
    pool.append({'type': 'unique_letters_count_eq', 'u': _unique_letters_count(w)})
    return pool

def _render_slot_desc(rules: List[Dict[str, Any]]) -> str:
    if not rules:
        return ""
    parts = [_describe_single_rule(r) for r in rules]
    return " 且 ".join(parts)

def _pick_global_rule(w2: str, w3: str) -> Dict[str, Any]:
    candidates = []
    if w2[0] != w3[0]:
        candidates.append({'type': 'start_distinct'})
    if len(set(w2).intersection(set(w3))) > 0:
        candidates.append({'type': 'share_letter'})
        candidates.append({'type': 'common_letters_exact_k', 'k': len(set(w2).intersection(set(w3)))})
    if len(set(w2).intersection(set(w3))) == 0:
        candidates.append({'type': 'disjoint_letters'})
    candidates.append({'type': 'length_diff_eq', 'd': abs(len(w2) - len(w3))})
    candidates.append({'type': 'union_unique_count_eq', 'u': len(set(w2).union(set(w3)))})
    return random.choice(candidates) if candidates else {}

def _pick_anchor_rule(anchor: str, w2: str, w3: str) -> Dict[str, Any]:
    candidates = []
    candidates.append({'type': 'anchor_common_slot2_k', 'k': len(set(anchor).intersection(set(w2)))})
    if anchor[-1] != w2[-1] and anchor[-1] != w3[-1]:
        candidates.append({'type': 'anchor_last_diff_both'})
    cnt = int(anchor[0] == w2[0]) + int(anchor[0] == w3[0])
    if cnt == 1:
        candidates.append({'type': 'anchor_first_equal_exactly_one'})
    return random.choice(candidates) if candidates else {}

def _sample_bank(min_size: int, max_size: int) -> List[str]:
    master = _master_bank()
    size = random.randint(min_size, max_size)
    size = min(size, len(master))
    return sorted(random.sample(master, k=size))

# -----------------------------
# Core generator and solvers
# -----------------------------
def generate_flexible_anagram_instance(min_bank: int = 14, max_bank: int = 24, time_limit_sec: float = 120.0) -> Dict[str, Any]:
    """
    Reverse-generate a unique puzzle instance with dynamic internal rules:
    - Sample a bank
    - Choose anchor word and two other words
    - Choose ordering for slots (slot assignment only; final answer must be alphabetical)
    - Build slot and optional global and anchor rules from the chosen words
    - Ensure uniqueness under the bank, ordering, and rules
    """
    start_t = time.perf_counter()
    kw_set = _keywords()
    for _ in range(3000):
        if time.perf_counter() - start_t > time_limit_sec:
            break
        bank = _sample_bank(min_bank, max_bank)
        pref = sorted(list(kw_set.intersection(bank)))
        anchor_candidates = pref if pref else bank[:]
        if not anchor_candidates:
            continue
        for _ in range(300):
            if time.perf_counter() - start_t > time_limit_sec:
                break
            anchor = random.choice(anchor_candidates)
            others = [w for w in bank if w != anchor]
            if len(others) < 2:
                break
            w2_true, w3_true = random.sample(others, k=2)
            ordering_name = random.choices(['alpha', 'len_alpha'], weights=[3, 2], k=1)[0]
            w2o, w3o = _order_pair(w2_true, w3_true, ordering_name)
            # Build slot rule pools from ordered words
            pool2 = _make_slot_rule_pool(w2o)
            pool3 = _make_slot_rule_pool(w3o)
            # Choose initial rules (2~3 on average)
            def pick_rules(pool: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
                k = random.choices([1, 2, 3], weights=[2, 5, 3], k=1)[0]
                cand = pool[:]
                random.shuffle(cand)
                return cand[:k]
            slot2_rules = pick_rules(pool2)
            slot3_rules = pick_rules(pool3)
            base_letters = _shuffle_letters(anchor + w2o + w3o)
            target_counter = Counter(base_letters)
            global_rules: List[Dict[str, Any]] = []
            anchor_rules: List[Dict[str, Any]] = []
            # try to make unique; escalate by adding rules
            def try_unique(s2: List[Dict[str, Any]], s3: List[Dict[str, Any]], g: List[Dict[str, Any]], ar: List[Dict[str, Any]]) -> List[Tuple[str, str]]:
                return _enumerate_pairs_dynamic(bank, anchor, target_counter, ordering_name, s2, s3, g, ar)
            cands = try_unique(slot2_rules, slot3_rules, global_rules, anchor_rules)
            tries = 0
            used2 = set([id(r) for r in slot2_rules])
            used3 = set([id(r) for r in slot3_rules])
            while (len(cands) != 1 or cands[0] != (w2o, w3o)) and tries < 24:
                if time.perf_counter() - start_t > time_limit_sec:
                    break
                tries += 1
                # Add a new rule to the more permissive slot or alternate
                if len(slot2_rules) < 5 and len(pool2) > len(slot2_rules):
                    for r in pool2:
                        if id(r) not in used2:
                            slot2_rules.append(r)
                            used2.add(id(r))
                            break
                elif len(slot3_rules) < 5 and len(pool3) > len(slot3_rules):
                    for r in pool3:
                        if id(r) not in used3:
                            slot3_rules.append(r)
                            used3.add(id(r))
                            break
                else:
                    # consider adding a global rule first if none or too weak
                    if len(global_rules) < 2:
                        gr = _pick_global_rule(w2o, w3o)
                        if gr:
                            serialized = (gr['type'], tuple(sorted(gr.items())))
                            if serialized not in [(g['type'], tuple(sorted(g.items()))) for g in global_rules]:
                                global_rules.append(gr)
                    # then consider adding an anchor relation rule
                    if len(anchor_rules) < 1:
                        ar = _pick_anchor_rule(anchor, w2o, w3o)
                        if ar:
                            anchor_rules.append(ar)
                cands = try_unique(slot2_rules, slot3_rules, global_rules, anchor_rules)
            if len(cands) == 1 and cands[0] == (w2o, w3o):
                order_desc = _ordering_desc(ordering_name)
                slot2_desc = _render_slot_desc(slot2_rules)
                slot3_desc = _render_slot_desc(slot3_rules)
                global_desc = ""
                if global_rules:
                    global_desc = " 并且 " + " 且 ".join([_describe_global_rule(gr) for gr in global_rules])
                anchor_desc = ""
                if anchor_rules:
                    anchor_desc = " 另加 " + " 且 ".join([_describe_anchor_rule(ar) for ar in anchor_rules])
                answer_sorted = ' '.join(sorted([anchor, w2o, w3o]))
                # difficulty metrics moved here
                bank_size = len(bank)
                rule_count = len(slot2_rules) + len(slot3_rules) + len(global_rules) + len(anchor_rules)
                letter_count = len(base_letters)
                return {
                    'bank': bank,
                    'bank_desc': _format_bank_desc(bank),
                    'base_letters': base_letters,
                    'anchor_word': anchor,
                    'ordering_name': ordering_name,
                    'order_desc': order_desc,
                    'slot2_rules': slot2_rules,
                    'slot3_rules': slot3_rules,
                    'global_rules': global_rules,
                    'anchor_rules': anchor_rules,
                    'slot2_desc': slot2_desc,
                    'slot3_desc': slot3_desc,
                    'global_desc': global_desc,
                    'anchor_desc': anchor_desc,
                    'answer_str': answer_sorted,
                    'bank_size': bank_size,
                    'rule_count': rule_count,
                    'letter_count': letter_count
                }
    # Fallback: simple, always-unique style like original
    fallback_bank = sorted(['star','moon','sky','nova','comet','orbit','astro','space','lens','ring','belt','dust','gas','ray'])
    anchor = 'star'
    w2o, w3o = tuple(sorted([w for w in ['moon','sky']]))
    ordering_name = 'len_alpha'
    base_letters = _shuffle_letters(anchor + w2o + w3o)
    slot2_rules = [{'type': 'len_eq', 'len': len(w2o)}, {'type': 'starts', 'ch': w2o[0]}]
    slot3_rules = [{'type': 'len_eq', 'len': len(w3o)}, {'type': 'starts', 'ch': w3o[0]}]
    global_rules: List[Dict[str, Any]] = [{'type': 'length_diff_eq', 'd': abs(len(w2o) - len(w3o))}]
    anchor_rules: List[Dict[str, Any]] = []
    order_desc = _ordering_desc(ordering_name)
    slot2_desc = _render_slot_desc(slot2_rules)
    slot3_desc = _render_slot_desc(slot3_rules)
    global_desc = " 并且 " + " 且 ".join([_describe_global_rule(gr) for gr in global_rules]) if global_rules else ""
    answer_sorted = ' '.join(sorted([anchor, w2o, w3o]))
    bank_size = len(fallback_bank)
    rule_count = len(slot2_rules) + len(slot3_rules) + len(global_rules) + len(anchor_rules)
    letter_count = len(base_letters)
    return {
        'bank': fallback_bank,
        'bank_desc': _format_bank_desc(fallback_bank),
        'base_letters': base_letters,
        'anchor_word': anchor,
        'ordering_name': ordering_name,
        'order_desc': order_desc,
        'slot2_rules': slot2_rules,
        'slot3_rules': slot3_rules,
        'global_rules': global_rules,
        'anchor_rules': anchor_rules,
        'slot2_desc': slot2_desc,
        'slot3_desc': slot3_desc,
        'global_desc': global_desc,
        'anchor_desc': "",
        'answer_str': answer_sorted,
        'bank_size': bank_size,
        'rule_count': rule_count,
        'letter_count': letter_count
    }

def solve_from_dynamic_clues(
    base_letters: str,
    anchor_word: str,
    bank: List[str],
    ordering_name: str,
    slot2_rules: List[Dict[str, Any]],
    slot3_rules: List[Dict[str, Any]],
    global_rules: List[Dict[str, Any]],
    anchor_rules: List[Dict[str, Any]]
) -> str:
    """
    Deterministically solve given the dynamic clues by enumerating candidate pairs.
    Returns canonical string 'w1 w2 w3' with words in alphabetical order.
    """
    target_counter = Counter(base_letters)
    cands = _enumerate_pairs_dynamic(bank, anchor_word, target_counter, ordering_name, slot2_rules, slot3_rules, global_rules, anchor_rules)
    if len(cands) != 1:
        return ''
    w2, w3 = cands[0]
    triple = sorted([anchor_word, w2, w3])
    return ' '.join(triple)

def validate_answer_dynamic(
    ans: str,
    base_letters: str,
    anchor_word: str,
    bank: List[str],
    ordering_name: str,
    slot2_rules: List[Dict[str, Any]],
    slot3_rules: List[Dict[str, Any]],
    global_rules: List[Dict[str, Any]],
    anchor_rules: List[Dict[str, Any]]
) -> bool:
    """
    Validate the player's answer against:
    - format: three space-separated words in alphabetical order
    - membership: all in bank, include anchor
    - distinctness: three different words
    - per-slot rules and optional global rules (using the specified ordering for slots)
    - anchor relation rules
    - exact letter multiset match with base_letters
    - uniqueness of the solution under the clues
    """
    if not isinstance(ans, str):
        return False
    parts = [p.strip() for p in ans.strip().split() if p.strip()]
    if len(parts) != 3:
        return False
    if parts != sorted(parts):
        return False
    if len(set(parts)) != 3:
        return False
    for p in parts:
        if p not in bank:
            return False
    if anchor_word not in parts:
        return False
    others = [p for p in parts if p != anchor_word]
    if len(others) != 2:
        return False
    # Map the two non-anchor words into slot2 and slot3 by the ordering rule
    w2o, w3o = _order_pair(others[0], others[1], ordering_name)
    if not _check_word_against_rules(w2o, slot2_rules):
        return False
    if not _check_word_against_rules(w3o, slot3_rules):
        return False
    if not _check_global_rules(w2o, w3o, global_rules):
        return False
    if not _check_anchor_rules(anchor_word, w2o, w3o, anchor_rules):
        return False
    if Counter(''.join(parts)) != Counter(base_letters):
        return False
    # Uniqueness check
    target_counter = Counter(base_letters)
    cands = _enumerate_pairs_dynamic(bank, anchor_word, target_counter, ordering_name, slot2_rules, slot3_rules, global_rules, anchor_rules)
    if len(cands) != 1:
        return False
    return sorted([anchor_word, cands[0][0], cands[0][1]]) == parts

def format_bank_desc(bank: List[str]) -> str:
    return _format_bank_desc(bank)