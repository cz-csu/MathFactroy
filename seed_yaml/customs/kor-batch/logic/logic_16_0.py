# logic_16_0.py
from typing import List, Dict, Tuple
import random
import time

# -------------------------
# Primitive helpers
# -------------------------
def _make_instance_labels(n: int) -> List[str]:
    """
    Generate n distinct instance labels with randomized style.
    Styles avoid English quotes and remain simple.
    """
    styles = [('A', True), ('X', True), ('a', True), ('x', True)]
    base, with_numbers = random.choice(styles)
    labels = []
    for i in range(1, n + 1):
        if with_numbers:
            labels.append(f'{base}{i}')
        else:
            labels.append(f'{base}')
    return labels

# -------------------------
# Core arithmetic for cleaned effective count
# -------------------------
def compute_effective_count_adv(observed_count: int,
                                naive_duplicates: int,
                                alias_pairs: int,
                                alias_triples: int,
                                out_of_class: int,
                                invalid_props: int,
                                reinstated: int) -> int:
    """
    Compute the number of distinct valid instances after cleaning:
    1) remove literal duplicate records
    2) merge alias groups:
       - each pair group reduces 1
       - each triple group reduces 2
    3) remove out of class records
    4) remove invalid property records
    5) add back those reinstated by recheck
    Formula:
        effective = observed_count
                    - naive_duplicates
                    - out_of_class
                    - invalid_props
                    + reinstated
                    - alias_pairs
                    - 2 * alias_triples
    All inputs are nonnegative integers and the result is clamped to be >= 0.
    """
    for v in [observed_count, naive_duplicates, alias_pairs, alias_triples,
              out_of_class, invalid_props, reinstated]:
        if not isinstance(v, int) or v < 0:
            return 0
    eff = (observed_count
           - naive_duplicates
           - out_of_class
           - invalid_props
           + reinstated
           - alias_pairs
           - 2 * alias_triples)
    return eff if eff > 0 else 0

def classify_induction_adv(class_size: int,
                           observed_count: int,
                           naive_duplicates: int,
                           alias_pairs: int,
                           alias_triples: int,
                           out_of_class: int,
                           invalid_props: int,
                           reinstated: int) -> str:
    """
    Classify reasoning as:
    [[A]] for star induction if cleaned distinct < class_size
    [[B]] for phi induction if cleaned distinct >= class_size
    """
    eff = compute_effective_count_adv(observed_count, naive_duplicates, alias_pairs,
                                      alias_triples, out_of_class, invalid_props, reinstated)
    return '[[B]]' if eff >= class_size else '[[A]]'

def symbolize_induction(instances: List[str], class_symbol: str, property_symbol: str) -> str:
    """
    Formal symbolisation of premises and conclusion:
    Return [[premises];[conclusion]]
    Premises: P(x1),P(x2),...
    Conclusion: forall a in S,P(a)
    """
    premise = ','.join([f'{property_symbol}({x})' for x in instances])
    conclusion = f'forall a in {class_symbol},{property_symbol}(a)'
    return f'[[{premise}];[{conclusion}]]'

def min_extra_to_phi_adv(class_size: int,
                         observed_count: int,
                         naive_duplicates: int,
                         alias_pairs: int,
                         alias_triples: int,
                         out_of_class: int,
                         invalid_props: int,
                         reinstated: int) -> int:
    """
    Minimal extra distinct clean instances needed to reach phi induction.
    """
    eff = compute_effective_count_adv(observed_count, naive_duplicates, alias_pairs,
                                      alias_triples, out_of_class, invalid_props, reinstated)
    need = class_size - eff
    return need if need > 0 else 0

def will_phi_after_additional_adv(class_size: int,
                                  observed_count: int,
                                  naive_duplicates: int,
                                  alias_pairs: int,
                                  alias_triples: int,
                                  out_of_class: int,
                                  invalid_props: int,
                                  reinstated: int,
                                  add_count: int) -> str:
    """
    Decide if adding add_count further distinct clean instances yields phi induction.
    We assume the plan adds distinct clean instances directly to the effective total.
    """
    eff = compute_effective_count_adv(observed_count, naive_duplicates, alias_pairs,
                                      alias_triples, out_of_class, invalid_props, reinstated)
    future = eff + (add_count if add_count > 0 else 0)
    return '[[YES]]' if future >= class_size else '[[NO]]'

# -------------------------
# Scenario generation with uniqueness verification
# -------------------------
def _random_split(total: int, parts: int) -> List[int]:
    """
    Split a nonnegative integer 'total' into 'parts' nonnegative integers uniformly.
    """
    if parts <= 0:
        return []
    cuts = sorted(random.sample(range(total + parts - 1), parts - 1))
    arr = []
    prev = -1
    for c in cuts + [total + parts - 1]:
        arr.append(c - prev - 1)
        prev = c
    return arr

def _choose_alias_groups(eff: int) -> Tuple[int, int]:
    """
    Choose a reasonable number of alias pair and triple groups based on effective distinct size.
    """
    # upper bounded by effective to avoid pathological cases
    max_pairs = max(0, min(eff // 2, 6))
    max_triples = max(0, min(eff // 3, 3))
    g2 = random.randint(0, max_pairs)
    g3 = random.randint(0, max_triples)
    return g2, g3

def verify_uniqueness(payload: Dict[str, object]) -> bool:
    """
    Ensure unique answers given the exposed counts:
    - The computed effective_count equals the stored one.
    - Classification, minimal extra, and plan outcome are determined uniquely.
    - All invariants are met and values in valid ranges.
    Fast check, returns bool.
    """
    try:
        cls = int(payload['class_size'])
        obs = int(payload['observed_count'])
        nd = int(payload['naive_duplicates'])
        g2 = int(payload['alias_pairs'])
        g3 = int(payload['alias_triples'])
        oc = int(payload['out_of_class'])
        bad = int(payload['invalid_props'])
        re = int(payload['reinstated'])
        eff_stored = int(payload['effective_count'])
        addp = int(payload['additional_plan'])
    except Exception:
        return False

    # basic sanity
    for v in [cls, obs, nd, g2, g3, oc, bad, re, eff_stored, addp]:
        if v < 0:
            return False
    if cls == 0:
        return False
    # compute effective
    eff_calc = compute_effective_count_adv(obs, nd, g2, g3, oc, bad, re)
    if eff_calc != eff_stored:
        return False
    # bounds
    if eff_calc > cls + 10:  # overly loose upper bound guard
        return False
    # check minimal extra
    m = min_extra_to_phi_adv(cls, obs, nd, g2, g3, oc, bad, re)
    if m < 0:
        return False
    # classification consistency
    c = classify_induction_adv(cls, obs, nd, g2, g3, oc, bad, re)
    if (c == '[[B]]' and eff_calc < cls) or (c == '[[A]]' and eff_calc >= cls):
        return False
    # will phi after additional
    yf = will_phi_after_additional_adv(cls, obs, nd, g2, g3, oc, bad, re, addp)
    # internal cross-check
    if yf == '[[YES]]' and eff_calc + addp < cls:
        return False
    if yf == '[[NO]]' and eff_calc + addp >= cls:
        return False

    # uniqueness proxy: with deterministic arithmetic, the above defines a single outcome.
    # Additional guard: small perturbations of addp by +/-1 should change yf iff crossing boundary
    y1 = will_phi_after_additional_adv(cls, obs, nd, g2, g3, oc, bad, re, max(0, addp - 1))
    y2 = will_phi_after_additional_adv(cls, obs, nd, g2, g3, oc, bad, re, addp + 1)
    # Always consistent with monotonicity
    if y1 == '[[YES]]' and yf == '[[NO]]':
        return False
    if yf == '[[YES]]' and y2 == '[[NO]]':
        return False
    return True

def gen_scenario_adv() -> Dict[str, object]:
    """
    Randomly generate a coherent and uniquely solvable induction scenario.
    Two types:
      - phi: effective_count == class_size
      - star: effective_count < class_size
    Observed_count is constructed from the latent cleaned count by adding
    alias expansion, contamination, invalid flags and literal duplicates,
    then a recheck reinstates some invalid items.
    """
    t0 = time.time()
    attempts = 0
    while True:
        attempts += 1
        if time.time() - t0 > 2.0:
            # keep well under limits
            raise RuntimeError('Scenario generation timed out')

        scenario_type = random.choice(['star', 'phi'])

        if scenario_type == 'phi':
            class_size = random.randint(6, 12)
            target_eff = class_size
        else:
            class_size = random.randint(15, 60)
            # keep a meaningful gap but avoid trivial zero-gap
            gap = random.randint(1, max(2, class_size // 3))
            target_eff = class_size - gap

        # choose alias groups
        g2, g3 = _choose_alias_groups(target_eff)

        # choose contamination and invalid counts small relative to totals
        oc = random.randint(0, max(0, target_eff // 4))
        bad = random.randint(0, max(0, target_eff // 3))
        re = random.randint(0, min(bad, max(0, target_eff // 6)))

        # choose literal duplicates
        nd = random.randint(0, max(0, target_eff // 2))

        # Build observed count so that cleaning yields target_eff exactly:
        # target_eff = observed
        #              - nd
        #              - oc
        #              - bad
        #              + re
        #              - g2
        #              - 2*g3
        observed = target_eff + nd + oc + bad - re + g2 + 2 * g3

        # Additional plan up to the remaining gap
        add_plan_max = max(0, class_size - target_eff)
        additional_plan = random.randint(0, add_plan_max) if add_plan_max > 0 else random.randint(0, 2)

        # symbols for class and property
        class_symbol = random.choice(['S', 'T', 'U', 'C', 'D'])
        property_symbol = random.choice(['P', 'Q', 'R', 'H', 'M'])
        # canonical instance labels for target_eff
        instances = _make_instance_labels(target_eff)

        payload = {
            'class_size': class_size,
            'observed_count': observed,
            'naive_duplicates': nd,
            'alias_pairs': g2,
            'alias_triples': g3,
            'out_of_class': oc,
            'invalid_props': bad,
            'reinstated': re,
            'effective_count': target_eff,
            'additional_plan': additional_plan,
            'class_symbol': class_symbol,
            'property_symbol': property_symbol,
            'instances': instances
        }

        if verify_uniqueness(payload):
            return payload
        # else retry with fresh parameters

# -------------------------
# Dynamic desc builders
# -------------------------
def build_q1_desc_adv(observed_count: int,
                      naive_duplicates: int,
                      alias_pairs: int,
                      alias_triples: int,
                      out_of_class: int,
                      invalid_props: int,
                      reinstated: int,
                      class_size: int,
                      class_symbol: str,
                      property_symbol: str) -> str:
    """
    Build a varied natural language description for Q1, explaining the cleaning model and answer format.
    """
    templates = [
        ('We study an induction on class {cls} of size {size} observing property {prop} '
         'The log contains {obs} records Among them {dup} are literal repeats '
         'Aliases were detected where some labels refer to the same individual exactly {g2} pair groups and {g3} triple groups '
         'Each pair group merges into one removing 1 and each triple group merges into one removing 2 '
         'There are {oc} records that are not in class {cls} and {bad} that were judged not to have property {prop} '
         'A recheck restored {re} of those invalid judgements '
         'After cleaning we draw a universal conclusion that every member of {cls} has property {prop} '
         'Classify the reasoning as star induction or phi induction '
         'Answer format [[A]] for star or [[B]] for phi example [[A]]'),
        ('Data pipeline for class {cls} size {size} with target property {prop} '
         'Observed records {obs} literal repeats {dup} alias groups {g2} pairs and {g3} triples '
         'Out of class entries {oc} invalid property entries {bad} of which {re} are reinstated after recheck '
         'Cleaning removes repeats merges aliases excludes outsiders removes invalids and adds back reinstated '
         'Then we infer that all in {cls} satisfy {prop} Choose star versus phi by coverage of distinct valid members '
         'Answer format [[A]] for star or [[B]] for phi example [[B]]'),
        ('We audit observations for class {cls} size {size} on property {prop} '
         'There are {obs} observed records with {dup} literal repeats Aliases form {g2} pairs and {g3} triples '
         'Additionally {oc} are outside the class and {bad} are flagged invalid with {re} later reinstated '
         'After cleaning state whether the inference to all of {cls} having {prop} is star or phi '
         'Answer format [[A]] for star or [[B]] for phi example [[A]]')
    ]
    t = random.choice(templates)
    return t.format(
        cls=class_symbol, size=class_size, prop=property_symbol,
        obs=observed_count, dup=naive_duplicates, g2=alias_pairs, g3=alias_triples,
        oc=out_of_class, bad=invalid_props, re=reinstated
    )

def build_q2_desc(instances: List[str], class_symbol: str, property_symbol: str) -> str:
    """
    Build a varied natural language description for question 2 with an explicit example.
    """
    listed = ', '.join(instances)
    ex_parts = []
    for x in instances[:2]:
        ex_parts.append(f'{property_symbol}({x})')
    ex_prem = ','.join(ex_parts) if ex_parts else f'{property_symbol}(x1)'
    ex_conc = f'forall a in {class_symbol},{property_symbol}(a)'
    templates = [
        (f'Premise the cleaned distinct instances {listed} all satisfy property {property_symbol} and belong to class {class_symbol} '
         f'Conclusion express that for all a in {class_symbol} property {property_symbol}(a) holds '
         f'Provide a formal symbolisation '
         f'Answer format [[premises];[conclusion]] example [[{ex_prem}];[{ex_conc}]]'),
        (f'List of verified distinct cases {listed} each has property {property_symbol} in class {class_symbol} '
         f'Write the formal premise set and the universal conclusion '
         f'Answer format [[premises];[conclusion]] example [[{ex_prem}];[{ex_conc}]]'),
        (f'From the checked instances {listed} each satisfies {property_symbol} within class {class_symbol} '
         f'Symbolise the premises and the conjectured universal statement '
         f'Answer format [[premises];[conclusion]] example [[{ex_prem}];[{ex_conc}]]')
    ]
    return random.choice(templates)

def build_q3_desc() -> str:
    """
    Build the description for question 3.
    """
    templates = [
        'Compute the minimum additional number m of distinct clean instances needed so that the reasoning becomes phi induction Answer format integer m example 3',
        'Find the least nonnegative integer m such that after adding m new distinct clean cases the coverage is complete and the reasoning is phi induction Answer format integer m example 2',
        'Determine the smallest m of further distinct clean observations required to reach full distinct coverage Answer format integer m example 1'
    ]
    return random.choice(templates)

def build_q4_desc(additional_plan: int) -> str:
    """
    Build the description for question 4 using the given additional plan.
    """
    templates = [
        f'Suppose we plan to observe {additional_plan} further distinct clean instances Will the reasoning become phi induction '
        f'Answer format [[YES]] or [[NO]] example [[NO]]',
        f'Given a plan to add {additional_plan} new distinct clean cases decide whether coverage becomes complete '
        f'Answer format [[YES]] or [[NO]] example [[YES]]',
        f'If {additional_plan} more distinct clean members are observed will the argument reach phi induction '
        f'Answer format [[YES]] or [[NO]] example [[NO]]'
    ]
    return random.choice(templates)