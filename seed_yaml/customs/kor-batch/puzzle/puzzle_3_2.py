# puzzle_3_6.py

import random
import itertools
import time
from typing import Dict, List, Tuple

VOWELS = set("aeiou")

# Curated dictionary by initial and word length.
# All words are lowercase ASCII and contain at least one vowel.
DICT: Dict[str, Dict[int, List[str]]] = {
    "a": {
        3: ["aim", "arm", "ash", "ant", "age"],
        4: ["area", "able", "also", "auto", "axis"],
        5: ["apple", "alarm", "angel", "amaze", "arena"],
        6: ["animal", "anchor", "advice", "agenda", "aiming"],
    },
    "b": {
        3: ["bag", "bed", "boy", "bus", "bay"],
        4: ["bear", "boil", "book", "bell", "bolt"],
        5: ["beach", "berry", "begin", "broad", "bread"],
        6: ["beacon", "better", "butter", "breeze", "borrow"],
    },
    "c": {
        3: ["can", "car", "cod", "cup", "cow"],
        4: ["coal", "core", "cure", "case", "cell"],
        5: ["coral", "cider", "cabin", "cocoa", "cumin"],
        6: ["cereal", "cancel", "candle", "canyon", "copper"],
    },
    "d": {
        3: ["dog", "dig", "day", "den", "dye"],
        4: ["door", "deer", "deal", "dine", "dove"],
        5: ["dance", "drive", "draft", "dough", "delta"],
        6: ["doctor", "drawer", "donuts", "dancer", "demand"],
    },
    "e": {
        3: ["era", "eel", "elf", "egg", "ego"],
        4: ["else", "ever", "echo", "even", "edit"],
        5: ["eager", "eagle", "ember", "event", "enact"],
        6: ["energy", "eleven", "esteem", "easing", "engine"],
    },
    "l": {
        3: ["log", "lip", "lid", "lag", "lot"],
        4: ["lane", "lime", "loan", "lobe", "lure"],
        5: ["lemon", "liver", "linen", "lodge", "laser"],
        6: ["listen", "lizard", "ladder", "letter", "loosen"],
    },
    "m": {
        3: ["man", "map", "mat", "mud", "mop"],
        4: ["moon", "main", "mine", "mail", "mild"],
        5: ["metal", "magic", "motor", "mouse", "miner"],
        6: ["market", "mirror", "minute", "modern", "medial"],
    },
    "n": {
        3: ["net", "nap", "nod", "nun", "new"],
        4: ["note", "nice", "nine", "nail", "neon"],
        5: ["never", "night", "noble", "nurse", "noise"],
        6: ["nation", "nature", "native", "nearly", "needle"],
    },
    "p": {
        3: ["pen", "pan", "pot", "pig", "pie"],
        4: ["pale", "pine", "port", "pole", "peal"],
        5: ["power", "paper", "piano", "pilot", "pearl"],
        6: ["planet", "pepper", "pillow", "pocket", "prefer"],
    },
    "r": {
        3: ["ram", "rug", "rim", "rod", "run"],
        4: ["road", "role", "rail", "rain", "rune"],
        5: ["river", "ruler", "royal", "robin", "reach"],
        6: ["reason", "rocket", "record", "remote", "return"],
    },
    "s": {
        3: ["sun", "sap", "saw", "sit", "sea"],
        4: ["sale", "send", "sign", "soda", "seat"],
        5: ["sugar", "solar", "steel", "super", "shade"],
        6: ["season", "secret", "simple", "silent", "silver"],
    },
    "t": {
        3: ["tea", "tan", "toy", "ten", "tub"],
        4: ["time", "tone", "tale", "tall", "tune"],
        5: ["table", "tiger", "train", "toast", "trace"],
        6: ["travel", "ticket", "timber", "tinker", "treats"],
    },
}

def _has_vowel(word: str) -> bool:
    return any(ch in VOWELS for ch in word)

def _end_key(word: str, kind: str) -> str:
    if kind == "last_letter":
        return word[-1]
    return word[-2:]

def _supported_initials() -> List[str]:
    return sorted(list(DICT.keys()))

def _pools_for_acronym_and_lengths(acronym: str, lengths: List[int]) -> List[List[str]]:
    pools: List[List[str]] = []
    for i, ch in enumerate(acronym):
        ch = ch.lower()
        L = lengths[i]
        pool = DICT.get(ch, {}).get(L, [])
        pool = [w for w in pool if _has_vowel(w)]
        pools.append(pool)
    return pools

def _all_quads_with_end_rule(pools: List[List[str]], kind: str) -> List[Tuple[str, str, str, str]]:
    quads: List[Tuple[str, str, str, str]] = []
    for combo in itertools.product(*pools):
        ends = [_end_key(w, kind) for w in combo]
        if len(set(ends)) == len(ends):
            quads.append(combo)
    return quads

def _count_letter(words: Tuple[str, str, str, str], letter: str) -> int:
    lt = letter.lower()
    return sum(1 for w in words if lt in w)

def _match_theme_spec(words: Tuple[str, str, str, str], letter: str, relation: str, k: int) -> bool:
    c = _count_letter(words, letter)
    if relation == "exactly":
        return c == k
    if relation == "at_least":
        return c >= k
    return c <= k  # at_most

def _candidate_theme_specs_for_quad(words: Tuple[str, str, str, str]) -> List[Tuple[str, str, int]]:
    letters = set("abcdefghijklmnopqrstuvwxyz")
    specs: List[Tuple[str, str, int]] = []
    for lt in letters:
        c = _count_letter(words, lt)
        if c in (2, 3, 4):
            specs.append((lt, "exactly", c))
            specs.append((lt, "at_least", c))
        if c in (1, 2, 3, 4):
            specs.append((lt, "exactly", c))
        if c in (0, 1, 2, 3):
            specs.append((lt, "at_most", c))
    random.shuffle(specs)
    return specs

def _adjacency_links(words: Tuple[str, str, str, str]) -> int:
    cnt = 0
    for i in range(3):
        if words[i][-1] == words[i+1][0]:
            cnt += 1
    return cnt

def _end_with_vowel_count(words: Tuple[str, str, str, str]) -> int:
    return sum(1 for w in words if w[-1] in VOWELS)

def _vowel_total_sum(words: Tuple[str, str, str, str]) -> int:
    return sum(sum(1 for ch in w if ch in VOWELS) for w in words)

def _middle_is_vowel(word: str) -> bool:
    L = len(word)
    mid = L // 2  # even lengths take the second of the two central letters; odd take the central
    return word[mid] in VOWELS

def _middle_vowel_count(words: Tuple[str, str, str, str]) -> int:
    return sum(1 for w in words if _middle_is_vowel(w))

def _candidate_extra_specs_for_quad(words: Tuple[str, str, str, str]) -> List[Dict]:
    specs: List[Dict] = []
    # adjacency links exact value
    k_adj = _adjacency_links(words)
    specs.append({
        "kind": "adjacency_links",
        "value": k_adj,
        "desc": f"Exactly {k_adj} of the three adjacent pairs satisfy that the last letter of the earlier word equals the first letter of the next word",
        "checker": (lambda ww, kk=k_adj: _adjacency_links(ww) == kk)
    })
    # end with vowel count
    k_endv = _end_with_vowel_count(words)
    if 1 <= k_endv <= 3:
        specs.append({
            "kind": "end_with_vowel_count",
            "value": k_endv,
            "desc": f"Exactly {k_endv} of the four words end with a vowel a e i o u",
            "checker": (lambda ww, kk=k_endv: _end_with_vowel_count(ww) == kk)
        })
    # vowel total sum
    k_vsum = _vowel_total_sum(words)
    specs.append({
        "kind": "vowel_total_sum",
        "value": k_vsum,
        "desc": f"The total number of vowels across all four words equals {k_vsum}",
        "checker": (lambda ww, kk=k_vsum: _vowel_total_sum(ww) == kk)
    })
    # middle vowel count
    k_mvc = _middle_vowel_count(words)
    if 1 <= k_mvc <= 3:
        specs.append({
            "kind": "middle_vowel_count",
            "value": k_mvc,
            "desc": f"Exactly {k_mvc} of the four words have the middle letter being a vowel a e i o u",
            "checker": (lambda ww, kk=k_mvc: _middle_vowel_count(ww) == kk)
        })
    random.shuffle(specs)
    return specs

def _build_pool_lines(acronym: str, lengths: List[int], pools: List[List[str]]) -> List[str]:
    lines: List[str] = []
    for i in range(4):
        initU = acronym[i]
        L = lengths[i]
        words = " ".join(sorted(pools[i]))
        lines.append(f"Position {i+1} initial {initU} length {L} choices {words}")
    return lines

def create_scenario() -> Dict:
    """
    Generate a unique-acronym puzzle instance with randomized rule set plus an extra structural rule.
    Returns a dict with fields:
      - acronym: str of 4 uppercase letters
      - lengths: list of 4 ints
      - endings_kind: 'last_letter' or 'last_bigram'
      - endings_desc: human-readable description for endings rule
      - theme_letter: single lowercase letter
      - theme_relation: 'exactly' or 'at_least' or 'at_most'
      - theme_relation_desc: human word for relation
      - theme_count: int
      - extra_kind: one of the extra rule kinds
      - extra_value: int payload for extra rule
      - extra_desc: human-readable description of the extra rule
      - extra_explain: optional clarification string if needed, else empty
      - words: list of 4 words [w1,...,w4]
      - pools: list of 4 lists, allowed words per position
      - pools_lines: list of 4 strings for display
      - word_count: 4
      - unique: True if uniqueness verified
    """
    t0 = time.time()
    initials = _supported_initials()
    relation_word = {"exactly": "exactly", "at_least": "at least", "at_most": "at most"}

    while time.time() - t0 < 180.0:
        endings_kind = random.choice(["last_letter", "last_bigram"])
        endings_desc = (
            "The last letters of the four words are all different"
            if endings_kind == "last_letter"
            else "The last two letter endings of the four words are all different that is for each word take its last two letters they must form four distinct pairs"
        )

        acronym_letters = random.sample(initials, 4)
        acronym = "".join(acronym_letters).upper()
        lengths = [random.choice(sorted(DICT[ch].keys())) for ch in acronym_letters]
        pools = _pools_for_acronym_and_lengths(acronym, lengths)
        if any(len(p) == 0 for p in pools):
            continue

        quads = _all_quads_with_end_rule(pools, endings_kind)
        if not quads:
            continue
        random.shuffle(quads)

        found = None  # (quad, theme_letter, theme_relation, theme_count, extra_spec)
        for q in quads:
            theme_specs = _candidate_theme_specs_for_quad(q)
            extra_specs = _candidate_extra_specs_for_quad(q)
            # Try combined uniqueness: theme + extra
            for (lt, rel, k) in theme_specs:
                matches_theme = [qq for qq in quads if _match_theme_spec(qq, lt, rel, k)]
                if not matches_theme:
                    continue
                for ex in extra_specs:
                    checker = ex["checker"]
                    matches_both = [qq for qq in quads if _match_theme_spec(qq, lt, rel, k) and checker(qq)]
                    if len(matches_both) == 1:
                        found = (q, lt, rel, k, ex)
                        break
                if found:
                    break
            if found:
                break

        # Fallback: theme-only uniqueness if needed
        if not found:
            for q in quads:
                specs = _candidate_theme_specs_for_quad(q)
                ok = None
                for (lt, rel, k) in specs:
                    matches = [qq for qq in quads if _match_theme_spec(qq, lt, rel, k)]
                    if len(matches) == 1:
                        ok = (q, lt, rel, k)
                        break
                if ok:
                    # Pick an extra rule that still keeps uniqueness (theme + extra) if possible; else pick any descriptive extra for puzzle richness
                    extras = _candidate_extra_specs_for_quad(q)
                    chosen_extra = None
                    for ex in extras:
                        matches_both = [qq for qq in quads if _match_theme_spec(qq, ok[1], ok[2], ok[3]) and ex["checker"](qq)]
                        if len(matches_both) == 1:
                            chosen_extra = ex
                            break
                    if chosen_extra is None and extras:
                        chosen_extra = extras[0]
                    found = (ok[0], ok[1], ok[2], ok[3], chosen_extra)
                    break

        if not found:
            continue

        unique_quad, theme_letter, theme_relation, theme_count, extra_spec = found
        words = list(unique_quad)
        ends = [_end_key(w, endings_kind) for w in words]
        assert len(set(ends)) == 4
        assert all(_has_vowel(w) for w in words)
        assert _match_theme_spec(tuple(words), theme_letter, theme_relation, theme_count)

        # Clarification for middle-vowel rule only
        extra_explain = ""
        if extra_spec and extra_spec["kind"] == "middle_vowel_count":
            extra_explain = "For odd lengths the middle letter is the central letter for even lengths the middle letter means the second letter of the two central letters"

        # Verify uniqueness under theme + extra if extra exists
        if extra_spec:
            checker = extra_spec["checker"]
            matches_final = [qq for qq in quads if _match_theme_spec(qq, theme_letter, theme_relation, theme_count) and checker(qq)]
            assert len(matches_final) == 1

        pools_lines = _build_pool_lines(acronym, lengths, pools)

        return {
            "acronym": acronym,
            "lengths": lengths,
            "endings_kind": endings_kind,
            "endings_desc": endings_desc,
            "theme_letter": theme_letter,
            "theme_relation": theme_relation,
            "theme_relation_desc": relation_word[theme_relation],
            "theme_count": theme_count,
            "extra_kind": extra_spec["kind"] if extra_spec else "",
            "extra_value": extra_spec["value"] if extra_spec else 0,
            "extra_desc": extra_spec["desc"] if extra_spec else "",
            "extra_explain": extra_explain,
            "words": words,
            "pools": pools,
            "pools_lines": pools_lines,
            "word_count": 4,
            "unique": True,
        }

    raise ValueError("Unable to generate a unique scenario within 180 seconds.")