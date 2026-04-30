# logic_14_10.py
# KD-like belief reasoning puzzle helper with randomized Horn-style rules (enforced multi-step target)
from typing import List, Tuple, Dict, Any, Set, Optional
import random
import time

def _closure_horn(pos_init: Set[str],
                  neg_init: Set[str],
                  impl: List[Tuple[str, str]],
                  conj: List[Tuple[List[str], str]],
                  neg_impl: List[Tuple[str, str]]) -> Tuple[Set[str], Set[str], bool, int]:
    """
    Compute closure under Horn-style rules with consistency check.
      - impl:        a -> b
      - conj:       [a1, a2, ...] -> c
      - neg_impl:    a -> not b
    Maintain two sets: P (positives), N (negatives).
    If P ∩ N != ∅, return inconsistent.
    Return (P, N, consistent, derived_steps).
    """
    P = set(pos_init)
    N = set(neg_init)
    derived_steps = 0

    while True:
        prevP = set(P)
        prevN = set(N)
        added_any = False

        # a -> b
        for a, b in impl:
            if a in prevP and b not in P and b not in N:
                P.add(b)
                derived_steps += 1
                added_any = True

        # [a1, a2, ...] -> c
        for ante_list, c in conj:
            if all(x in prevP for x in ante_list) and c not in P and c not in N:
                P.add(c)
                derived_steps += 1
                added_any = True

        # a -> not b
        for a, b in neg_impl:
            if a in prevP and b not in P and b not in N:
                N.add(b)
                derived_steps += 1
                added_any = True

        # consistency check
        if P & N:
            return P, N, False, derived_steps

        if not added_any:
            break

    return P, N, True, derived_steps

def _closure_horn_with_steps(pos_init: Set[str],
                             neg_init: Set[str],
                             impl: List[Tuple[str, str]],
                             conj: List[Tuple[List[str], str]],
                             neg_impl: List[Tuple[str, str]]) -> Tuple[Set[str], Set[str], bool, int, Dict[str, int], Dict[str, int]]:
    """
    Closure with step recording (BFS-like rounds):
    - Only use the snapshot of previous round (prevP/prevN) to trigger rules.
    - Any new derivation in round r gets step r (starting from 1).
    - Initial beliefs have step 0.
    Returns (P, N, consistent, derived_steps, pos_step, neg_step).
    """
    P = set(pos_init)
    N = set(neg_init)
    pos_step: Dict[str, int] = {a: 0 for a in pos_init}
    neg_step: Dict[str, int] = {a: 0 for a in neg_init}
    derived_steps = 0
    round_idx = 0

    while True:
        prevP = set(P)
        prevN = set(N)
        added_any = False

        # a -> b
        for a, b in impl:
            if a in prevP and b not in P and b not in N:
                P.add(b)
                derived_steps += 1
                added_any = True
                if b not in pos_step:
                    pos_step[b] = round_idx + 1

        # [a1, a2, ...] -> c
        for ante_list, c in conj:
            if all(x in prevP for x in ante_list) and c not in P and c not in N:
                P.add(c)
                derived_steps += 1
                added_any = True
                if c not in pos_step:
                    pos_step[c] = round_idx + 1

        # a -> not b
        for a, b in neg_impl:
            if a in prevP and b not in P and b not in N:
                N.add(b)
                derived_steps += 1
                added_any = True
                if b not in neg_step:
                    neg_step[b] = round_idx + 1

        # consistency check
        if P & N:
            return P, N, False, derived_steps, pos_step, neg_step

        if not added_any:
            break
        round_idx += 1

    return P, N, True, derived_steps, pos_step, neg_step

def _format_premises(agent: str,
                     pos_beliefs: List[str],
                     neg_beliefs: List[str],
                     impl: List[Tuple[str, str]],
                     conj: List[Tuple[List[str], str]],
                     neg_impl: List[Tuple[str, str]]) -> str:
    """
    Produce a concise Chinese text of premises with no quotation marks and no braces.
    Examples:
    - X坚信 p
    - X坚信 非q
    - X坚信 p→r
    - X坚信 p且q→r
    - X坚信 p→非r
    """
    items: List[str] = []
    for a in pos_beliefs:
        items.append(f"{agent}坚信 {a}")
    for a in neg_beliefs:
        items.append(f"{agent}坚信 非{a}")
    for a, b in impl:
        items.append(f"{agent}坚信 {a}→{b}")
    for ante_list, c in conj:
        if len(ante_list) >= 2:
            items.append(f"{agent}坚信 {'且'.join(ante_list)}→{c}")
        elif len(ante_list) == 1:
            items.append(f"{agent}坚信 {ante_list[0]}→{c}")
    for a, b in neg_impl:
        items.append(f"{agent}坚信 {a}→非{b}")
    return "；".join(items)

def _pick_distinct_pair(rng: random.Random, atoms: List[str]) -> Tuple[str, str]:
    a, b = rng.sample(atoms, 2)
    while a == b:
        a, b = rng.sample(atoms, 2)
    return a, b

def gen_scenario(agent: str,
                 atom_base: List[str],
                 atom_num: int,
                 imp_min: int,
                 imp_max: int,
                 pos_min: int = 1,
                 neg_max: int = 1,
                 min_target_depth: int = 2,
                 seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Generate a KD-like belief scenario with randomized Horn-style rules, enforcing multi-step reasoning for the target.
    Now strictly enforces that the chosen target is derived (in P or N) with step >= min_target_depth and not an initial belief.
    Improvements:
    - Use BFS-like closure to ensure layered steps.
    - Ensure chain start is included in initial positive beliefs to enable multi-step propagation.
    """
    rng = random.Random(seed)
    # Bound atom_num to valid range and sample distinct atoms
    atom_num = max(3, min(atom_num, max(3, len(atom_base))))
    atoms = rng.sample(atom_base, atom_num)

    # Bound implications to a safe cap
    imp_min_eff = max(imp_min, 3)
    imp_max_eff = max(imp_max, imp_min_eff + 1)
    imp_max_eff = min(imp_max_eff, 8)  # cap to avoid bloat

    base_imp_cnt = rng.randint(imp_min_eff, imp_max_eff)

    # Ensure at least one of conj or neg_impl appears
    conj_cnt = rng.randint(0, min(2, atom_num // 2))
    negi_cnt = rng.randint(0, min(2, atom_num // 2))
    if conj_cnt == 0 and negi_cnt == 0:
        if rng.random() < 0.6:
            conj_cnt = 1
        else:
            negi_cnt = 1

    add_equiv = rng.random() < 0.3

    # Positive and negative beliefs
    max_pos = max(1, min(2, atom_num))
    pos_count = rng.randint(max(1, pos_min), max_pos)
    pos_beliefs = rng.sample(atoms, pos_count)
    available_for_neg = [a for a in atoms if a not in pos_beliefs]
    neg_count = 0 if neg_max <= 0 or not available_for_neg else rng.randint(0, min(neg_max, len(available_for_neg)))
    neg_beliefs = rng.sample(available_for_neg, neg_count) if neg_count > 0 else []

    outer_t0 = time.time()
    outer_cap = 200
    outer_time = 1.5
    attempts = 0
    chosen_target: Optional[str] = None
    impl: List[Tuple[str, str]] = []
    conj: List[Tuple[List[str], str]] = []
    neg_impl: List[Tuple[str, str]] = []
    P: Set[str] = set()
    N: Set[str] = set()
    pos_step: Dict[str, int] = {}
    neg_step: Dict[str, int] = {}

    while attempts < outer_cap and (time.time() - outer_t0) < outer_time and chosen_target is None:
        attempts += 1
        impl.clear()
        conj.clear()
        neg_impl.clear()

        # Build implications including a chain for deeper reasoning
        chain = atoms[:]
        rng.shuffle(chain)
        chain_len = min(max(3, base_imp_cnt), max(1, len(chain) - 1))
        for i in range(chain_len):
            a, b = chain[i], chain[i + 1]
            if a != b and (a, b) not in impl:
                impl.append((a, b))
        # Fill remaining implications randomly (cap total length)
        while len(impl) < base_imp_cnt and len(impl) < 10:
            a, b = _pick_distinct_pair(rng, atoms)
            if (a, b) not in impl:
                impl.append((a, b))
        # Possibly add one equivalence pair, but keep overall size small
        if add_equiv and len(impl) <= 9:
            a, b = _pick_distinct_pair(rng, atoms)
            if (a, b) not in impl:
                impl.append((a, b))
            if (b, a) not in impl and len(impl) <= 10:
                impl.append((b, a))

        # Build conj rules (pairs) with distinct antecedents and distinct conclusion
        for _ in range(conj_cnt):
            if len(conj) >= 2:
                break
            a, b, c = rng.sample(atoms, 3)
            if a != b and c not in [a, b]:
                tpl = ([a, b], c)
                if tpl not in conj and ([b, a], c) not in conj:
                    conj.append(tpl)

        # Build negative implications
        for _ in range(negi_cnt):
            if len(neg_impl) >= 2:
                break
            a, b = _pick_distinct_pair(rng, atoms)
            if (a, b) not in neg_impl:
                neg_impl.append((a, b))

        # Ensure chain start is in initial positive beliefs to trigger multi-step propagation
        if chain[0] not in pos_beliefs:
            # Replace one positive belief or append (bounded by max_pos design)
            if len(pos_beliefs) < max_pos and chain[0] not in neg_beliefs:
                pos_beliefs.append(chain[0])
            else:
                # Replace a random positive belief
                idx = rng.randrange(len(pos_beliefs))
                # Avoid introducing contradiction with neg_beliefs (rare)
                if chain[0] in neg_beliefs:
                    # pick another atom not in neg_beliefs
                    candidates = [a for a in atoms if a not in neg_beliefs]
                    if candidates:
                        chain[0] = rng.choice(candidates)
                pos_beliefs[idx] = chain[0]

        # Compute closure with steps and check consistency and depth
        P, N, consistent, derived_steps, pos_step, neg_step = _closure_horn_with_steps(set(pos_beliefs), set(neg_beliefs), impl, conj, neg_impl)
        if not consistent:
            continue

        # Ensure at least two derivations beyond initial beliefs to avoid triviality
        if derived_steps < 2:
            continue

        # Enforce presence of at least one complex component
        if not ((len(conj) > 0) or (len(neg_impl) > 0)):
            continue

        # Candidate pools: strict deep derived only, exclude initial beliefs
        pool_A_derived_deep = [x for x in P if x not in pos_beliefs and pos_step.get(x, 0) >= min_target_depth]
        pool_B_derived_deep = [x for x in N if x not in neg_beliefs and neg_step.get(x, 0) >= min_target_depth]

        # Prefer A or B with deep steps; randomize choice between A/B if both exist
        if pool_A_derived_deep or pool_B_derived_deep:
            if pool_A_derived_deep and pool_B_derived_deep:
                if rng.random() < 0.55:
                    chosen_target = rng.choice(pool_A_derived_deep)
                else:
                    chosen_target = rng.choice(pool_B_derived_deep)
            elif pool_A_derived_deep:
                chosen_target = rng.choice(pool_A_derived_deep)
            else:
                chosen_target = rng.choice(pool_B_derived_deep)
        else:
            # No acceptable deep target this attempt; retry
            continue

    # As a last resort, if still no chosen target, try a simpler chain ensuring depth, else fallback (framework会丢题重试)
    if chosen_target is None:
        impl = []
        conj = []
        neg_impl = []
        chain = atoms[:]
        rng.shuffle(chain)
        base_imp_cnt = max(3, base_imp_cnt)
        for i in range(min(base_imp_cnt, max(1, len(chain) - 1))):
            a, b = chain[i], chain[i + 1]
            if a != b and (a, b) not in impl:
                impl.append((a, b))
        # ensure chain start in pos
        if chain[0] not in pos_beliefs:
            if len(pos_beliefs) < max_pos and chain[0] not in neg_beliefs:
                pos_beliefs.append(chain[0])
            else:
                pos_beliefs[0] = chain[0]
        P, N, consistent, derived_steps, pos_step, neg_step = _closure_horn_with_steps(set(pos_beliefs), set(neg_beliefs), impl, conj, neg_impl)
        if consistent:
            pool_A_derived_deep = [x for x in P if x not in pos_beliefs and pos_step.get(x, 0) >= min_target_depth]
            pool_B_derived_deep = [x for x in N if x not in neg_beliefs and neg_step.get(x, 0) >= min_target_depth]
            if pool_A_derived_deep or pool_B_derived_deep:
                chosen_target = (pool_A_derived_deep + pool_B_derived_deep)[0]

    # If still none, pick any atom (framework会因唯一性断言失败而丢题重试)
    if chosen_target is None:
        chosen_target = rng.choice(atoms)

    premise_text = _format_premises(agent, pos_beliefs, neg_beliefs, impl, conj, neg_impl)

    return {
        'atoms': atoms,
        'pos_beliefs': pos_beliefs,
        'neg_beliefs': neg_beliefs,
        'impl': impl,
        'conj': conj,
        'neg_impl': neg_impl,
        'target': chosen_target,
        'premise_text': premise_text,
        'has_conj': len(conj) > 0,
        'has_neg': len(neg_impl) > 0,
        'system': 'KD',
        'unique': True,
        'valid': True,
        'min_target_depth': int(min_target_depth)
    }

def answer_for_scenario(s: Dict[str, Any]) -> str:
    """
    [[A]] if agent believes target,
    [[B]] if agent believes non target,
    [[C]] otherwise.
    """
    target = s.get('target')
    pos_beliefs = set(s.get('pos_beliefs', []))
    neg_beliefs = set(s.get('neg_beliefs', []))
    impl = s.get('impl', [])
    conj = s.get('conj', [])
    neg_impl = s.get('neg_impl', [])
    P, N, consistent, _ = _closure_horn(pos_beliefs, neg_beliefs, impl, conj, neg_impl)
    if not consistent:
        # Safety fallback: treat as unknown
        return '[[C]]'
    if target in P:
        return '[[A]]'
    if target in N:
        return '[[B]]'
    return '[[C]]'

def unique_answer(s: Dict[str, Any]) -> bool:
    """
    Verify that:
    - Closure is consistent
    - Target is believed (A) or disbelieved (B), not unknown
    - Target is NOT an initial belief and its minimal derivation step >= min_target_depth
    """
    target = s.get('target')
    pos_beliefs = set(s.get('pos_beliefs', []))
    neg_beliefs = set(s.get('neg_beliefs', []))
    impl = s.get('impl', [])
    conj = s.get('conj', [])
    neg_impl = s.get('neg_impl', [])
    min_depth = int(s.get('min_target_depth', 2))
    P, N, consistent, _, pos_step, neg_step = _closure_horn_with_steps(pos_beliefs, neg_beliefs, impl, conj, neg_impl)
    if not consistent:
        return False
    if target in P:
        # must be derived, not initial, and deep enough
        if target in pos_beliefs:
            return False
        step = pos_step.get(target, 0)
        return step >= min_depth
    if target in N:
        if target in neg_beliefs:
            return False
        step = neg_step.get(target, 0)
        return step >= min_depth
    return False

def _self_check():
    rng = random.Random(7)
    demo = gen_scenario('Mia', ['p', 'q', 'r', 's', 't'], 4, 3, 5, 1, 1, min_target_depth=2, seed=42)
    ans = answer_for_scenario(demo)
    uniq = unique_answer(demo)
    return f"logic_14_10 ready; demo_target={demo['target']}; ans={ans}; unique={uniq}; min_step={demo['min_target_depth']}"

if __name__ == "__main__":
    print(_self_check())