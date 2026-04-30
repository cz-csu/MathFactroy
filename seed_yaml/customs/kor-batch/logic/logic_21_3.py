# logic_21_6.py

import random
import re
from typing import List, Dict, Tuple


def gen_category_counts(total: int, n_cats: int, min_per_cat: int = 1) -> List[int]:
    """
    Generate a partition of `total` into `n_cats` nonnegative integers,
    each >= min_per_cat when feasible. If total < n_cats * min_per_cat,
    fallback to a near-uniform distribution without the min_per_cat guarantee.

    We slightly bias to avoid the extreme all-ones pattern when total == n_cats,
    but since the caller uses u_num in [6,7], and cat_num in [3,5], we always have
    total >= n_cats + 1, hence at least one category will get >= 2.
    """
    if n_cats <= 0:
        return []
    if total <= 0:
        return [0] * n_cats
    needed = n_cats * min_per_cat
    if total < needed:
        base = [0] * n_cats
        for i in range(total):
            base[i % n_cats] += 1
        random.shuffle(base)
        return base
    base = [min_per_cat] * n_cats
    remain = total - needed
    for _ in range(remain):
        base[random.randrange(n_cats)] += 1
    random.shuffle(base)
    return base


def _normalize(text: str) -> str:
    if text is None:
        return ''
    t = text.lower()
    t = re.sub(r'[^a-z0-9\s]', ' ', t)
    t = re.sub(r'\s+', ' ', t).strip()
    return t


def classify_speech_act(sentence: str) -> str:
    """
    A simple heuristic classifier mapping a sentence to a speech act label:
    A: Assertives, B: Directives, C: Commissives, D: Expressives.
    Note: Provided for potential extension; the current YAML puzzle does not use it directly.
    """
    if not isinstance(sentence, str):
        return 'A'
    norm = _normalize(sentence)
    directive_phrases: List[str] = [
        'please', 'could you', 'can you', 'would you', 'kindly', 'do me a favor',
        'upload', 'submit', 'send', 'attach', 'place', 'move', 'put'
    ]
    commissive_phrases: List[str] = [
        'i will', 'we will', 'i shall', 'we shall', 'i promise', 'we promise',
        'promise', 'commit', 'guarantee', 'ensure', 'i am going to', 'we are going to'
    ]
    expressive_stems: List[str] = [
        'sorry', 'thank', 'congrat', 'apolog', 'appreciate', 'regret', 'glad', 'happy', 'sad'
    ]
    if any(p in norm for p in directive_phrases):
        return 'B'
    if any(p in norm for p in commissive_phrases):
        return 'C'
    if any(stem in norm for stem in expressive_stems):
        return 'D'
    return 'A'


def gen_band_map(cat_num: int) -> List[int]:
    """
    Generate a hidden 2-way partition of categories as a 0-1 list of length cat_num.
    Ensures both 0 and 1 appear at least once. Bias toward balanced splits for stability.
    """
    if cat_num <= 1:
        return [0] * max(1, cat_num)
    if cat_num >= 4:
        low = 1
        high = cat_num - 1
        candidates = list(range(low, high + 1))
        weights = [1.0 / (abs(k - cat_num / 2.0) + 0.5) for k in candidates]
        s = sum(weights)
        r = random.random() * s
        acc = 0.0
        ones = candidates[-1]
        for k, w in zip(candidates, weights):
            acc += w
            if r <= acc:
                ones = k
                break
    else:
        ones = random.randint(1, cat_num - 1)
    arr = [0] * cat_num
    idxs = list(range(cat_num))
    random.shuffle(idxs)
    for i in idxs[:ones]:
        arr[i] = 1
    return arr


def choose_extra_clues(cat_of: List[int], cat_num: int, band_map: List[int]) -> Dict[str, object]:
    """
    Given a concrete assignment cat_of (length u_num), choose five robust extra clues:
    - triplet: 3 distinct utterance indices, and cat: an integer category,
               such that among the three, exactly one belongs to 'cat'.
    - pair_same: two utterance indices with the same category.
    - pair_diff: two utterance indices with different categories.
    - triplet_group: 3 distinct utterance indices, and g: 0 or 1,
                     such that among the three, exactly one belongs to hidden group g.
    - four: 4 distinct utterance indices, and two_cat: a category,
            such that among the four, exactly two belong to 'two_cat'.
    Additionally return one anchor:
    - anchor_u: an utterance index and anchor_cat: its exact category (hard clue to improve uniqueness).
    """
    u_num = len(cat_of)
    idxs = list(range(u_num))
    by_cat: Dict[int, List[int]] = {c: [] for c in range(cat_num)}
    for i, c in enumerate(cat_of):
        by_cat.setdefault(c, []).append(i)

    # Build a category with at least 1 element and at least 2 elements outside it
    cats_with_one_plus = [c for c in range(cat_num) if len(by_cat.get(c, [])) >= 1]
    random.shuffle(cats_with_one_plus)
    chosen_cat = cats_with_one_plus[0] if cats_with_one_plus else 0
    outside = [i for i in idxs if cat_of[i] != chosen_cat]
    inside = list(by_cat.get(chosen_cat, []))
    if len(inside) < 1 or len(outside) < 2:
        # fallback: pick any distinct three and set 'cat' to the category that occurs exactly once among them
        three = random.sample(idxs, 3) if u_num >= 3 else [0, 0, 0]
        if u_num < 3:
            three = [i % u_num for i in range(3)]
        counts: Dict[int, int] = {}
        for t in three:
            counts[cat_of[t]] = counts.get(cat_of[t], 0) + 1
        single_cat = None
        for k, v in counts.items():
            if v == 1:
                single_cat = k
                break
        if single_cat is None:
            pool = [i for i in idxs if cat_of[i] != cat_of[three[0]] and cat_of[i] != cat_of[three[1]]] or idxs
            three = three[:2] + [random.choice(pool)]
            counts = {}
            for t in three:
                counts[cat_of[t]] = counts.get(cat_of[t], 0) + 1
            single_cat = [k for k, v in counts.items() if v == 1][0]
        triplet = three
        chosen_cat = single_cat
    else:
        triplet = [random.choice(inside)] + random.sample(outside, 2)
        random.shuffle(triplet)

    # pair_same: pick some category with at least 2
    cats_with_two_plus = [c for c, ls in by_cat.items() if len(ls) >= 2]
    if not cats_with_two_plus:
        if u_num >= 2:
            pair_same = (0, 1)
        else:
            pair_same = (0, 0)
    else:
        c = random.choice(cats_with_two_plus)
        pair_same = tuple(random.sample(by_cat[c], 2))

    # pair_diff: pick any two utterances from different categories
    exist_cats = [c for c, ls in by_cat.items() if len(ls) >= 1]
    if len(exist_cats) >= 2:
        a, b = random.sample(exist_cats, 2)
        pair_diff = (random.choice(by_cat[a]), random.choice(by_cat[b]))
    else:
        if u_num >= 2:
            pair_diff = (0, 1)
        else:
            pair_diff = (0, 0)

    # Hidden group assignment per utterance
    group_of: List[int] = [band_map[cat_of[i]] for i in range(u_num)]
    # triplet_group: exactly one in chosen group g
    g_candidates = [0, 1]
    random.shuffle(g_candidates)
    chosen_g = g_candidates[0]
    in_g = [i for i in idxs if group_of[i] == chosen_g]
    not_in_g = [i for i in idxs if group_of[i] != chosen_g]
    if len(in_g) >= 1 and len(not_in_g) >= 2:
        triplet_group = [random.choice(in_g)] + random.sample(not_in_g, 2)
        random.shuffle(triplet_group)
    else:
        # fallback similar to category case: craft a triple with exactly one in a group
        if u_num >= 3:
            triple = random.sample(idxs, 3)
        else:
            triple = [i % u_num for i in range(3)]
        counts_g: Dict[int, int] = {}
        for t in triple:
            counts_g[group_of[t]] = counts_g.get(group_of[t], 0) + 1
        if any(v == 1 for v in counts_g.values()):
            triplet_group = triple
            chosen_g = [k for k, v in counts_g.items() if v == 1][0]
        else:
            # force exactly one by replacing last element with one from a different group
            pool = [i for i in idxs if group_of[i] != group_of[triple[0]] and group_of[i] != group_of[triple[1]]] or idxs
            triple = triple[:2] + [random.choice(pool)]
            counts_g = {}
            for t in triple:
                counts_g[group_of[t]] = counts_g.get(group_of[t], 0) + 1
            triplet_group = triple
            chosen_g = [k for k, v in counts_g.items() if v == 1][0]

    # four with exactly two in a chosen category
    if cats_with_two_plus:
        two_cat = random.choice(cats_with_two_plus)
        inside2 = list(by_cat[two_cat])
        outside2 = [i for i in idxs if cat_of[i] != two_cat]
        if len(inside2) >= 2 and len(outside2) >= 2:
            four = random.sample(inside2, 2) + random.sample(outside2, 2)
            random.shuffle(four)
        else:
            # fallback to any 4 with exactly two in some category
            four = random.sample(idxs, min(4, u_num)) if u_num >= 4 else [i % u_num for i in range(4)]
            counts4: Dict[int, int] = {}
            for t in four:
                counts4[cat_of[t]] = counts4.get(cat_of[t], 0) + 1
            candidates_two = [k for k, v in counts4.items() if v == 2]
            if candidates_two:
                two_cat = random.choice(candidates_two)
            else:
                # adjust one element to ensure exactly two
                any_cat = cat_of[four[0]]
                pool_out = [i for i in idxs if cat_of[i] != any_cat]
                pool_in = [i for i in idxs if cat_of[i] == any_cat]
                if len(pool_in) >= 2 and len(pool_out) >= 2:
                    four = random.sample(pool_in, 2) + random.sample(pool_out, 2)
                    random.shuffle(four)
                    two_cat = any_cat
                else:
                    two_cat = any_cat
    else:
        # if no category has 2+, craft a four similarly
        any_cat = cat_of[0] if u_num > 0 else 0
        pool_in = [i for i in idxs if cat_of[i] == any_cat]
        pool_out = [i for i in idxs if cat_of[i] != any_cat]
        if len(pool_in) >= 2 and len(pool_out) >= 2:
            four = random.sample(pool_in, 2) + random.sample(pool_out, 2)
            random.shuffle(four)
            two_cat = any_cat
        else:
            four = random.sample(idxs, min(4, u_num)) if u_num >= 4 else [i % u_num for i in range(4)]
            two_cat = any_cat

    # Anchor selection: prefer a category with count == 1 (most informative).
    # If none, pick any utterance as anchor.
    counts_by_cat = {c: len(by_cat.get(c, [])) for c in range(cat_num)}
    singletons = [c for c, v in counts_by_cat.items() if v == 1]
    if singletons:
        anchor_cat = random.choice(singletons)
        anchor_u = by_cat[anchor_cat][0]
    else:
        anchor_u = random.randrange(u_num) if u_num > 0 else 0
        anchor_cat = cat_of[anchor_u]

    return {
        'triplet': triplet,
        'cat': chosen_cat,
        'pair_same': pair_same,
        'pair_diff': pair_diff,
        'triplet_group': triplet_group,
        'g': chosen_g,
        'four': four,
        'two_cat': two_cat,
        'anchor_u': anchor_u,
        'anchor_cat': anchor_cat,
    }