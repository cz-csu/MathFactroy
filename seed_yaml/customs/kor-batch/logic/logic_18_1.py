# logic_18_18.py

import random
from typing import Dict, List, Set, Tuple, Any

# ----------------------------
# Text helpers for YAML rendering
# ----------------------------
def join_by_comma(items: List[str]) -> str:
    # Join a list into a comma-separated text without quotes
    return ', '.join(items)

def enumerate_core_text(enabling_core: List[str]) -> str:
    # Render "K1:feat1, K2:feat2, ..."
    parts = [f'K{i+1}:{enabling_core[i]}' for i in range(len(enabling_core))]
    return ', '.join(parts)

def list_len(seq: List[Any]) -> int:
    return len(seq)

# ----------------------------
# Vocabulary synthesizer
# ----------------------------
def _synthesize_terms(count: int, kind: str) -> List[str]:
    """
    Generate 'count' distinct, readable feature/property phrases using token patterns.
    kind in {'enabling','output','filler'} controls pattern.
    """
    adj_a = [
        'adaptive', 'dynamic', 'stochastic', 'hybrid', 'multiscale', 'highresolution',
        'ensemble', 'probabilistic', 'processaware', 'physicsguided', 'regional', 'global'
    ]
    adj_b = [
        'ocean', 'land', 'atmosphere', 'cryosphere', 'biosphere', 'stratosphere',
        'boundarylayer', 'deepconvection', 'aerosol', 'cloud', 'soil', 'terrain'
    ]
    mech_nouns = [
        'coupling', 'interactions', 'feedbacks', 'exchange', 'assimilation', 'microphysics',
        'convection', 'radiation', 'fluxes', 'circulation', 'transport'
    ]
    filler_nouns = [
        'tuning', 'parameterization', 'filtering', 'smoothing', 'biascorrection',
        'routing', 'masking', 'downscaling', 'upscaling'
    ]
    out_nouns = [
        'onsetdates', 'cyclonetracks', 'rainfalldistribution', 'diurnalamplitude',
        'temperaturepattern', 'teleconnectionstrength', 'windclimatology', 'humidityprofile'
    ]
    quality = [
        'accurate', 'realistic', 'credible', 'stable', 'sharp', 'robust', 'consistent'
    ]

    seen: Set[str] = set()
    res: List[str] = []
    attempts = 0
    while len(res) < count and attempts < count * 50:
        attempts += 1
        if kind == 'enabling':
            head = random.choice(adj_a) + ' ' if random.random() < 0.4 else ''
            phrase = f"{head}{random.choice(adj_b)} {random.choice(mech_nouns)}"
        elif kind == 'output':
            qual = random.choice(quality)
            tail = '' if random.random() < 0.5 else ' index'
            phrase = f"{qual} {random.choice(out_nouns)}{tail}"
        else:  # filler
            if random.random() < 0.5:
                phrase = f"{random.choice(adj_a)} {random.choice(filler_nouns)}"
            else:
                phrase = f"{random.choice(adj_b)} {random.choice(filler_nouns)}"
        if phrase not in seen:
            seen.add(phrase)
            res.append(phrase)
    while len(res) < count:
        extra = f"{kind}feature{len(res)+1}"
        if extra not in seen:
            seen.add(extra)
            res.append(extra)
    return res

# ----------------------------
# Scenario builder
# ----------------------------
def build_feature_sets(core_min: int,
                       core_max: int,
                       enabling_pool_size: int,
                       output_pool_size: int,
                       filler_pool_size: int,
                       filler_complex_max: int,
                       filler_simple_max: int,
                       include_core_prob_percent: int,
                       exclusion_count: int) -> Dict[str, List[str]]:
    """
    Construct a randomized scenario:
    - enabling_core: sample from enabling_pool with size in [core_min, core_max]
    - target_property: pick one from output_pool
    - exclusions: features that invalidate A判定若包含在简化模型中
    - complex_features: enabling_core + [target_property] + up to filler_complex_max fillers
    - simple_features: may include all or part of core; may include fillers; may include some exclusions;
                       with a small probability, include target_property to make ban_target rule meaningful
    """
    enabling_pool = _synthesize_terms(enabling_pool_size, 'enabling')
    output_pool = _synthesize_terms(output_pool_size, 'output')
    filler_pool = _synthesize_terms(filler_pool_size, 'filler')

    size = random.randint(core_min, core_max)
    enabling_core = random.sample(enabling_pool, min(size, len(enabling_pool)))
    target_property = random.choice(output_pool)

    not_core = [x for x in enabling_pool if x not in enabling_core]
    excl_candidates = list(set(not_core + filler_pool))
    random.shuffle(excl_candidates)
    exclusions = excl_candidates[:max(1, min(exclusion_count, len(excl_candidates)))]

    complex_features: List[str] = list(enabling_core)
    complex_features.append(target_property)
    if filler_complex_max > 0:
        k = random.randint(0, filler_complex_max)
        if k > 0:
            complex_features += random.sample(filler_pool, min(k, len(filler_pool)))
    seen: Set[str] = set()
    tmp: List[str] = []
    for x in complex_features:
        if x not in seen:
            seen.add(x)
            tmp.append(x)
    complex_features = tmp

    include_all = random.random() < (include_core_prob_percent / 100.0)
    if include_all:
        simple_features = list(enabling_core)
    else:
        miss_max = max(1, len(enabling_core) - 1)
        miss_count = random.randint(1, miss_max)
        kept = random.sample(enabling_core, len(enabling_core) - miss_count)
        simple_features = kept

    if filler_simple_max > 0:
        k2 = random.randint(0, filler_simple_max)
        if k2 > 0:
            extra_candidates = list(set(filler_pool + enabling_pool))
            pickable = [x for x in extra_candidates if x not in simple_features]
            if pickable:
                simple_features += random.sample(pickable, min(k2, len(pickable)))

    # With some probability, include target_property into simplified model to make ban_target rule nontrivial
    if random.random() < 0.35:
        if target_property not in simple_features:
            simple_features.append(target_property)

    seen2: Set[str] = set()
    tmp2: List[str] = []
    for x in simple_features:
        if x not in seen2:
            seen2.add(x)
            tmp2.append(x)
    simple_features = tmp2

    return {
        'enabling_core': enabling_core,
        'target_property': target_property,
        'complex_features': complex_features,
        'simple_features': simple_features,
        'exclusions': exclusions
    }

# ----------------------------
# Computation helpers
# ----------------------------
def compute_overlap_count(enabling_core: List[str], simple_features: List[str]) -> int:
    return len(set(enabling_core).intersection(simple_features))

def core_missing_indices(enabling_core: List[str], simple_features: List[str]) -> List[int]:
    simp = set(simple_features)
    missing: List[int] = []
    for i, v in enumerate(enabling_core, start=1):
        if v not in simp:
            missing.append(i)
    return missing

# ----------------------------
# Dynamic ruleset builder and evaluator
# ----------------------------
def _eval_rule(rule: Dict[str, Any],
               enabling_core: List[str],
               complex_features: List[str],
               simple_features: List[str],
               exclusions: List[str],
               target_property: str) -> bool:
    simp = set(simple_features)
    if rule['type'] == 'all_core':
        return all(x in simp for x in enabling_core)
    if rule['type'] == 'min_core':
        m = int(rule.get('m', 1))
        return len(set(enabling_core).intersection(simp)) >= m
    if rule['type'] == 'no_exclusion':
        return all(x not in simp for x in exclusions)
    if rule['type'] == 'ban_target':
        return target_property not in simp
    if rule['type'] == 'min_complex_overlap':
        pool = [x for x in complex_features if x != target_property]
        r = int(rule.get('r', 1))
        return len(set(pool).intersection(simp)) >= r
    return False

def build_ruleset(enabling_core: List[str],
                  complex_features: List[str],
                  simple_features: List[str],
                  exclusions: List[str],
                  target_property: str) -> Dict[str, Any]:
    """
    Build a randomized ruleset dict:
    {
      'mode': 'all' or 'k_of_n',
      'k': int (only when mode == 'k_of_n'),
      'rules': [ { 'type': <str>, ... }, ... ]
    }
    """
    core_n = len(enabling_core)
    # Candidate rules
    candidates: List[Dict[str, Any]] = []

    # Ensure at least one core-related rule
    if random.random() < 0.5:
        candidates.append({'type': 'all_core'})
    else:
        m_low = max(1, int(core_n * 0.6))
        m_high = core_n
        m = random.randint(m_low, m_high)
        candidates.append({'type': 'min_core', 'm': m})

    # Ensure at least one exclusion-related rule
    candidates.append({'type': 'no_exclusion'})

    # Add optional rules
    optional: List[Dict[str, Any]] = []
    optional.append({'type': 'ban_target'})
    pool_len = len([x for x in complex_features if x != target_property])
    if pool_len >= 2:
        r = random.randint(1, pool_len)
        optional.append({'type': 'min_complex_overlap', 'r': r})

    # Sample 0–2 optional rules
    add_count = random.randint(0, 2)
    random.shuffle(optional)
    candidates.extend(optional[:add_count])

    # Mode selection
    mode = 'all' if random.random() < 0.5 else 'k_of_n'
    rules = candidates
    if mode == 'k_of_n':
        k = random.randint(2, max(2, len(rules)))
        ruleset = {'mode': 'k_of_n', 'k': k, 'rules': rules}
    else:
        ruleset = {'mode': 'all', 'rules': rules}
    return ruleset

def ruleset_block_text(ruleset: Dict[str, Any]) -> str:
    # Render "规则1：...；规则2：...；..."
    items = []
    for i, rule in enumerate(ruleset['rules']):
        idx = i + 1
        if rule['type'] == 'all_core':
            txt = f'简化模型必须包含全部核心特征'
        elif rule['type'] == 'min_core':
            txt = f'简化模型至少包含 {int(rule.get("m", 1))} 个核心特征'
        elif rule['type'] == 'no_exclusion':
            txt = f'简化模型不得包含排除特征列表中的任何条目'
        elif rule['type'] == 'ban_target':
            txt = f'简化模型不得包含目标属性条目'
        elif rule['type'] == 'min_complex_overlap':
            txt = f'简化模型至少包含 {int(rule.get("r", 1))} 个可靠模型中的非目标特征'
        else:
            txt = f'规则定义缺失'
        items.append(f'规则{idx}：{txt}')
    return '； '.join(items)

def classification_summary_text(ruleset: Dict[str, Any]) -> str:
    if ruleset['mode'] == 'all':
        return '若简化模型满足全部规则则判为A即Ψ Method，否则判为B即⌘ Method'
    else:
        k = int(ruleset.get('k', 2))
        return f'若简化模型满足至少 {k} 条规则则判为A即Ψ Method，否则判为B即⌘ Method'

def rule_count(ruleset: Dict[str, Any]) -> int:
    return len(ruleset['rules'])

def classify_method_dynamic(enabling_core: List[str],
                            simple_features: List[str],
                            exclusions: List[str],
                            ruleset: Dict[str, Any],
                            complex_features: List[str],
                            target_property: str) -> str:
    satisfied = 0
    for rule in ruleset['rules']:
        if _eval_rule(rule, enabling_core, complex_features, simple_features, exclusions, target_property):
            satisfied += 1
    if ruleset['mode'] == 'all':
        ok = satisfied == len(ruleset['rules'])
    else:
        k = int(ruleset.get('k', 2))
        ok = satisfied >= k
    return 'A' if ok else 'B'

def validate_consistency_dynamic(enabling_core: List[str],
                                 simple_features: List[str],
                                 exclusions: List[str],
                                 ruleset: Dict[str, Any],
                                 complex_features: List[str],
                                 target_property: str) -> bool:
    """
    - 一致性：分类结果与规则满足度一致；
    - 覆盖计数公式：overlap == len(core) - len(missing)；
    - 若判为A则满足模式阈值；判为B则不满足模式阈值。
    """
    label = classify_method_dynamic(enabling_core, simple_features, exclusions, ruleset, complex_features, target_property)
    miss = core_missing_indices(enabling_core, simple_features)
    overlap = compute_overlap_count(enabling_core, simple_features)

    # overlap 等式
    if overlap != (len(enabling_core) - len(miss)):
        return False

    # 满足度与阈值一致
    satisfied = 0
    for rule in ruleset['rules']:
        if _eval_rule(rule, enabling_core, complex_features, simple_features, exclusions, target_property):
            satisfied += 1

    if ruleset['mode'] == 'all':
        ok = satisfied == len(ruleset['rules'])
    else:
        k = int(ruleset.get('k', 2))
        ok = satisfied >= k

    if label == 'A' and not ok:
        return False
    if label == 'B' and ok:
        return False

    return True

# ----------------------------
# New composite reasoning helpers
# ----------------------------
def satisfied_rule_indices(enabling_core: List[str],
                           simple_features: List[str],
                           exclusions: List[str],
                           ruleset: Dict[str, Any],
                           complex_features: List[str],
                           target_property: str) -> List[int]:
    res: List[int] = []
    for i, rule in enumerate(ruleset['rules'], start=1):
        if _eval_rule(rule, enabling_core, complex_features, simple_features, exclusions, target_property):
            res.append(i)
    return res

def violated_rule_indices(enabling_core: List[str],
                          simple_features: List[str],
                          exclusions: List[str],
                          ruleset: Dict[str, Any],
                          complex_features: List[str],
                          target_property: str) -> List[int]:
    res: List[int] = []
    for i, rule in enumerate(ruleset['rules'], start=1):
        if not _eval_rule(rule, enabling_core, complex_features, simple_features, exclusions, target_property):
            res.append(i)
    return res

def _counts_snapshot(enabling_core: List[str],
                     simple_features: List[str],
                     complex_features: List[str],
                     target_property: str,
                     exclusions: List[str]) -> Dict[str, Any]:
    simp = set(simple_features)
    core_set = set(enabling_core)
    pool_items = set([x for x in complex_features if x != target_property])
    overlap = len(core_set.intersection(simp))
    pool_count = len(pool_items.intersection(simp))
    pool_noncore_current = len((pool_items - core_set).intersection(simp))
    pool_noncore_available = len((pool_items - core_set) - simp)
    missing_core = len(enabling_core) - overlap
    excl_present_count = len(simp.intersection(exclusions))
    target_present = (target_property in simp)
    return {
        'overlap': overlap,
        'pool_count': pool_count,
        'pool_noncore_current': pool_noncore_current,
        'pool_noncore_available': pool_noncore_available,
        'missing_core': missing_core,
        'core_n': len(enabling_core),
        'pool_len_total': len(pool_items),
        'excl_present_count': excl_present_count,
        'target_present': target_present,
    }

def _rule_params(ruleset: Dict[str, Any]) -> Dict[str, Any]:
    has_all_core = any(r['type'] == 'all_core' for r in ruleset['rules'])
    min_core_m = None
    min_complex_r = None
    for r in ruleset['rules']:
        if r['type'] == 'min_core':
            min_core_m = int(r.get('m', 1))
        elif r['type'] == 'min_complex_overlap':
            min_complex_r = int(r.get('r', 1))
    need_no_excl = any(r['type'] == 'no_exclusion' for r in ruleset['rules'])
    need_ban_target = any(r['type'] == 'ban_target' for r in ruleset['rules'])
    return {
        'has_all_core': has_all_core,
        'min_core_m': min_core_m,
        'min_complex_r': min_complex_r,
        'need_no_excl': need_no_excl,
        'need_ban_target': need_ban_target
    }

def min_changes_to_flip_classification(enabling_core: List[str],
                                       simple_features: List[str],
                                       exclusions: List[str],
                                       ruleset: Dict[str, Any],
                                       complex_features: List[str],
                                       target_property: str) -> int:
    """
    Compute minimal number of single-feature modifications to flip classification label.
    Allowed operations (each costs 1):
      - add one core feature to simplified model
      - add one non-core pool feature to simplified model
      - remove one core feature from simplified model
      - remove one non-core pool feature from simplified model
      - add target_property to simplified model
      - remove target_property from simplified model
      - add one exclusion to simplified model
      - remove one exclusion from simplified model

    Search space is bounded by counts; runs in negligible time for our sizes.
    """
    label = classify_method_dynamic(enabling_core, simple_features, exclusions, ruleset, complex_features, target_property)
    snap = _counts_snapshot(enabling_core, simple_features, complex_features, target_property, exclusions)
    params = _rule_params(ruleset)

    # Helper to evaluate rules from counts after hypothetical modifications
    def eval_from_counts(overlap: int, pool_count: int, excl_count: int, target_present: bool) -> Tuple[int, bool]:
        satisfied = 0
        for rule in ruleset['rules']:
            t = rule['type']
            if t == 'all_core':
                cond = (overlap == snap['core_n'])
            elif t == 'min_core':
                m = int(rule.get('m', 1))
                cond = (overlap >= m)
            elif t == 'no_exclusion':
                cond = (excl_count == 0)
            elif t == 'ban_target':
                cond = (not target_present)
            elif t == 'min_complex_overlap':
                r = int(rule.get('r', 1))
                cond = (pool_count >= r)
            else:
                cond = False
            if cond:
                satisfied += 1
        if ruleset['mode'] == 'all':
            ok = (satisfied == len(ruleset['rules']))
        else:
            k = int(ruleset.get('k', 2))
            ok = (satisfied >= k)
        return satisfied, ok

    # Current satisfied and label
    cur_sat, cur_ok = eval_from_counts(snap['overlap'], snap['pool_count'], snap['excl_present_count'], snap['target_present'])

    # If label == 'A', we need to reach not ok; if 'B', we need to reach ok.
    target_ok = (not cur_ok)

    best = None

    # Upper bounds for loops
    for add_core in range(0, snap['missing_core'] + 1):
        for add_noncore in range(0, snap['pool_noncore_available'] + 1):
            for rem_core in range(0, snap['overlap'] + 1):
                for rem_noncore in range(0, snap['pool_noncore_current'] + 1):
                    for add_t in (0, 1):
                        # If already present, adding target again keeps present True
                        new_target_present_add = snap['target_present'] or (add_t == 1)
                        for rem_t in (0, 1):
                            # Removing target only allowed if present
                            if not snap['target_present'] and rem_t == 1:
                                continue
                            new_target_present = new_target_present_add
                            if rem_t == 1:
                                new_target_present = False

                            for add_ex in (0, 1):
                                for rem_ex in range(0, snap['excl_present_count'] + 1):
                                    # Compute new counts after operations
                                    overlap_new = snap['overlap'] + add_core - rem_core
                                    if overlap_new < 0 or overlap_new > snap['core_n']:
                                        continue

                                    pool_count_new = snap['pool_count'] + add_core + add_noncore - rem_core - rem_noncore
                                    if pool_count_new < 0 or pool_count_new > snap['pool_len_total']:
                                        continue

                                    excl_new = snap['excl_present_count'] + add_ex - rem_ex
                                    if excl_new < 0:
                                        continue

                                    cost = add_core + add_noncore + rem_core + rem_noncore + add_t + rem_t + add_ex + rem_ex
                                    if cost == 0:
                                        continue

                                    sat_new, ok_new = eval_from_counts(overlap_new, pool_count_new, excl_new, new_target_present)

                                    if ok_new == target_ok:
                                        if best is None or cost < best:
                                            best = cost
    return best if best is not None else 0

def validate_unique_solution_dynamic(enabling_core: List[str],
                                     simple_features: List[str],
                                     exclusions: List[str],
                                     ruleset: Dict[str, Any],
                                     complex_features: List[str],
                                     target_property: str) -> bool:
    """
    Uniqueness guard:
    - Answers for Q1–Q6 are deterministic functions of inputs.
    - Ensure satisfied/violated indices partition the rules.
    - Ensure minimal flip cost is non-negative and consistent with label change when simulated.
    """
    # Deterministic label
    label = classify_method_dynamic(enabling_core, simple_features, exclusions, ruleset, complex_features, target_property)
    sat_idx = satisfied_rule_indices(enabling_core, simple_features, exclusions, ruleset, complex_features, target_property)
    vio_idx = violated_rule_indices(enabling_core, simple_features, exclusions, ruleset, complex_features, target_property)

    # Partition check
    all_idx = set(range(1, len(ruleset['rules']) + 1))
    if set(sat_idx).intersection(vio_idx):
        return False
    if set(sat_idx).union(vio_idx) != all_idx:
        return False

    # Minimal flip cost sanity
    cost = min_changes_to_flip_classification(enabling_core, simple_features, exclusions, ruleset, complex_features, target_property)
    if cost < 0:
        return False
    if cost == 0:
        return False

    # Basic consistency reused
    return validate_consistency_dynamic(enabling_core, simple_features, exclusions, ruleset, complex_features, target_property)

# ----------------------------
# Legacy functions (kept)
# ----------------------------
def classify_method(enabling_core: List[str], simple_features: List[str], exclusions: List[str]) -> str:
    simp = set(simple_features)
    core_ok = all(x in simp for x in enabling_core)
    excl_ok = all(x not in simp for x in exclusions)
    return 'A' if (core_ok and excl_ok) else 'B'

def validate_consistency(enabling_core: List[str], simple_features: List[str], exclusions: List[str]) -> bool:
    label = classify_method(enabling_core, simple_features, exclusions)
    miss = core_missing_indices(enabling_core, simple_features)
    overlap = compute_overlap_count(enabling_core, simple_features)
    excl_hit = len(set(simple_features).intersection(exclusions)) > 0
    if label == 'A':
        if miss or excl_hit:
            return False
    else:
        if not miss and not excl_hit:
            return False
    if overlap != (len(enabling_core) - len(miss)):
        return False
    return True