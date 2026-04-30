# logic_18_5.py
import random

# -----------------------------
# Catalogs and vocabularies
# -----------------------------
_FACTORY_NAME_POOL = [
    'Factory Alpha', 'Factory Beta', 'Factory Gamma', 'Factory Delta',
    'Plant Orion', 'Plant Vega', 'Plant Sirius', 'Plant Altair',
    'Unit Nova', 'Unit Atlas', 'Unit Horizon', 'Unit Zenith',
    'Line A1', 'Line B2', 'Line C3', 'Line D4',
    'Workshop Kappa', 'Workshop Sigma', 'Workshop Lambda', 'Workshop Theta',
    'Facility Terra', 'Facility Aether', 'Facility Chronos', 'Facility Helios'
]

_BASE_ATTR_VOCAB = [
    'automated quality control',
    'real time sensor feedback',
    'predictive maintenance',
    'statistical process control',
    'closed loop calibration',
    'in line metrology',
    'digital twin synchronization',
    'batch traceability',
    'rapid changeover readiness',
    'standardized work procedures',
    'structured root cause logging',
    'machine learning anomaly detection',
    'error proofing fixtures',
    'automated deviation alerts',
    'controlled material flow',
    'process capability monitoring',
    'operator checklist compliance',
    'on line SPC dashboards'
]

_TARGET_ATTR_POOL = [
    'low defect rates',
    'high first pass yield',
    'stable throughput',
    'reduced downtime',
    'low scrap rate',
    'consistent product quality'
]

_EXCEPTION_POOL_VOCAB = [
    'severe vibration patterns',
    'sensor outages',
    'process drift beyond limits',
    'frequent manual overrides',
    'calibration overdue alarms',
    'unscheduled equipment downtime',
    'abnormal temperature spikes'
]

_NEUTRAL_FILLER_POOL = [
    'lean audit pending',
    'operator training in progress',
    'trial materials used',
    'prototype tooling installed',
    'line balancing ongoing',
    'supplier change recently reported',
    'layout reconfiguration planned',
    'stabilization plan documented'
]

# -----------------------------
# Utility helpers for YAML-safe text
# -----------------------------
def list_to_text(lst):
    """Join a list of strings into a comma-separated text."""
    return ', '.join(lst)

# -----------------------------
# Random generators and builders
# -----------------------------
def gen_factory_names():
    """Return two distinct factory names."""
    return random.sample(_FACTORY_NAME_POOL, 2)

def gen_base_attrs(count):
    """
    Sample distinct base attributes of given count.
    Enforce minimum 3 and upper bound by vocab size.
    """
    count = max(3, min(int(count), len(_BASE_ATTR_VOCAB)))
    return random.sample(_BASE_ATTR_VOCAB, count)

def gen_attr_role_label():
    """
    Randomly decide the role of the focus attribute for Q2 classification.
    Returns:
      'A' for #Ψ attribute (structural/base attribute)
      'B' for +Ψ attribute (to-be-inferred outcome attribute)
    """
    return random.choice(['A', 'B'])

def gen_target_attr(base_attrs, attr_role_label):
    """
    Generate the focus attribute string consistent with its role:
      - If role == 'A' (#Ψ), pick one from base_attrs.
      - If role == 'B' (+Ψ), pick an outcome not in base_attrs.
    """
    if str(attr_role_label) == 'A':
        return random.choice(list(base_attrs))
    candidates = [t for t in _TARGET_ATTR_POOL if t not in base_attrs]
    if not candidates:
        candidates = ['predictable cycle times', 'defect containment effectiveness']
    return random.choice(candidates)

def gen_exception_pool():
    """Return a shuffled list of exception signals."""
    pool = _EXCEPTION_POOL_VOCAB[:]
    random.shuffle(pool)
    return pool

def build_new_attrs(base_attrs, shared_count, exception_pool, exception_count,
                    rule_family, override_token, exception_override_token):
    """
    Construct the attribute list observed on the new line:
    - Include exactly 'shared_count' items from base_attrs.
    - Include exactly 'exception_count' items from exception_pool.
    - Include 1–3 neutral filler attributes to avoid triviality.
    - If rule_family == 'B', bias towards injecting the override tokens
      to activate the override rules described in the puzzle text.
    - If rule_family == 'A', explicitly exclude override tokens to reduce noise.
    Ensure uniqueness of all items.
    """
    base_attrs = list(base_attrs)
    exception_pool = list(exception_pool)
    shared_count = max(1, min(int(shared_count), len(base_attrs)))
    exception_count = max(0, min(int(exception_count), len(exception_pool)))
    shared = random.sample(base_attrs, shared_count)
    exceptions = random.sample(exception_pool, exception_count) if exception_count > 0 else []
    used = set(shared) | set(exceptions)

    # Prepare fillers that are not base attributes nor already used
    filler_candidates = [x for x in (_NEUTRAL_FILLER_POOL + _BASE_ATTR_VOCAB)
                         if x not in used and x not in base_attrs]

    # If Ψ Method, exclude override tokens to avoid confusion
    if str(rule_family) != 'B':
        filler_candidates = [x for x in filler_candidates if x not in (override_token, exception_override_token)]
    else:
        # If ⌘ Method, bias towards injecting the override tokens
        if override_token not in used and override_token not in base_attrs and random.random() < 0.6:
            filler_candidates = [x for x in filler_candidates if x != override_token] + [override_token]
        if exception_override_token not in used and exception_override_token not in base_attrs and random.random() < 0.5:
            filler_candidates = [x for x in filler_candidates if x != exception_override_token] + [exception_override_token]

    filler_num = random.randint(1, 3)
    fcount = min(filler_num, len(filler_candidates))
    filler = random.sample(filler_candidates, fcount) if fcount > 0 else []

    new_attrs = list(dict.fromkeys(shared + exceptions + filler))
    random.shuffle(new_attrs)
    return new_attrs

def gen_exception_phrase(exceptions_allowed):
    """
    Phrase for exception allowance to embed in desc.
      exceptions_allowed == 0 -> none of the rule breaking signals
      exceptions_allowed == 1 -> at most 1 rule breaking signal
    """
    if int(exceptions_allowed) <= 0:
        return 'none of the rule breaking signals'
    return 'at most 1 rule breaking signal'

def gen_threshold(base_attr_count):
    """
    Generate a threshold with two regimes for variety:
    - With ~45% probability, pick a threshold strictly below 60% of base_attr_count (⌘ Method likely).
    - Otherwise, pick between ceil(> 50%) and base_attr_count (Ψ Method likely).
    Kept in Python to avoid builtins in YAML.
    """
    bac = int(base_attr_count)
    bac = max(3, bac)
    if random.random() < 0.45:
        hi_b = int(0.6 * bac) - 1
        hi_b = max(1, hi_b)
        lo_b = 1
        if hi_b < lo_b:
            hi_b = lo_b
        return random.randint(lo_b, hi_b)
    lo_a = max(2, bac // 2 + 1)
    hi_a = bac
    return random.randint(lo_a, hi_a)

# -----------------------------
# Explanatory and classification helpers
# -----------------------------
def gen_rule_family(base_attr_count, threshold, exceptions_allowed):
    """
    Deterministic family decision exposed to the user in the instructions:
    - If threshold >= 60 percent of base_attr_count: Ψ Method (return 'A')
    - Else: ⌘ Method (return 'B')
    """
    bac = max(1, int(base_attr_count))
    thr = int(threshold)
    ratio = thr / bac
    return 'A' if ratio >= 0.6 else 'B'

def gen_method_block():
    """
    Provide a concise explanation block for both method families and attribute roles.
    No quotes are used to comply with DSL constraints. Also describes the override rules.
    """
    lines = []
    lines.append('Two named methods are available for this task')
    lines.append('Ψ Method emphasizes similarity if the required similarity threshold covers at least sixty percent of the base attributes')
    lines.append('⌘ Method emphasizes contrast by elimination when the similarity threshold is below sixty percent and violation signals play a decisive role')
    lines.append('Under ⌘ Method if the new line contains a stabilization plan documented token the similarity threshold is reduced by 1')
    lines.append('Under ⌘ Method if the new line contains a trial materials used token the exception tolerance increases by 1')
    lines.append('#Ψ attributes are structural base attributes observed on the prototype lines')
    lines.append('+Ψ attributes are outcome attributes that may be carried over if the rule is satisfied')
    return ' '.join(lines)

def compute_attr_role(base_attrs, target_attr):
    """
    Compute attribute role directly from visible puzzle data:
      - Return 'A' (#Ψ) if target_attr is one of base_attrs
      - Otherwise return 'B' (+Ψ)
    This ties Q2's answer strictly to the puzzle statement.
    """
    return 'A' if target_attr in set(base_attrs) else 'B'

# -----------------------------
# Answer evaluators for queries
# -----------------------------
def infer_method(rule_family):
    """Return 'A' or 'B' depending on which family the instantiated rule follows."""
    return 'A' if str(rule_family) == 'A' else 'B'

def classify_attribute(attr_role_label):
    """
    Map the decided role directly:
      'A' for #Ψ attribute
      'B' for +Ψ attribute
    """
    return 'A' if str(attr_role_label) == 'A' else 'B'

def _compute_counts_from_lists(base_attrs, new_attrs, exception_pool):
    """Compute intersection count and exception hit count from presented lists."""
    base_set = set(base_attrs)
    exc_set = set(exception_pool)
    new_set = set(new_attrs)
    shared_cnt = len(new_set & base_set)
    exception_cnt = len(new_set & exc_set)
    return shared_cnt, exception_cnt

def decide_support(base_attrs, new_attrs, exception_pool, threshold, exceptions_allowed, rule_family, override_token, exception_override_token):
    """
    Decision rule combining multiple constraints with method-dependent overrides:
    - Compute shared_count and exception_count from lists.
    - Effective threshold = threshold - 1 if rule_family == 'B' and override_token is present in new_attrs, else threshold.
    - Effective exceptions_allowed = exceptions_allowed + 1 if rule_family == 'B' and exception_override_token is present in new_attrs, else exceptions_allowed.
    - The new line must share at least effective_threshold base attributes.
    - The new line must have exceptions no more than effective_exceptions_allowed.
    Return 'YES' if both satisfied, else 'NO'.
    """
    sc, ec = _compute_counts_from_lists(base_attrs, new_attrs, exception_pool)
    effective_thr = int(threshold)
    effective_exc_allow = int(exceptions_allowed)
    if str(rule_family) == 'B':
        if override_token in new_attrs:
            effective_thr = max(1, effective_thr - 1)
        if exception_override_token in new_attrs:
            effective_exc_allow = effective_exc_allow + 1
    ok_shared = sc >= effective_thr
    ok_exceptions = int(ec) <= effective_exc_allow
    return 'YES' if (ok_shared and ok_exceptions) else 'NO'

# -----------------------------
# Uniqueness and consistency checks
# -----------------------------
def ensure_unique(base_attrs, new_attrs, exception_pool, target_attr,
                  base_attr_count, threshold, exceptions_allowed,
                  override_token, exception_override_token,
                  rule_family, attr_role_label):
    """
    Validate instance coherence and uniqueness of the three answers:
    - Recompute family using the public threshold rule and match provided rule_family.
    - Recompute attribute role classification by membership and match provided attr_role_label.
    - Recompute support decision from observable lists and rule parameters, including two method-dependent overrides.
    Return True only if all checks pass and intermediate values are well-defined.
    """
    try:
        base_attrs = list(base_attrs)
        new_attrs = list(new_attrs)
        exception_pool = list(exception_pool)
    except Exception:
        return False

    # Base sanity
    if len(base_attrs) != int(base_attr_count):
        return False

    # Method family is deterministic from parameters
    fam = gen_rule_family(base_attr_count, threshold, exceptions_allowed)
    if fam not in ('A', 'B'):
        return False
    if str(rule_family) != fam:
        return False

    # Attribute role deduced from text by membership must match the labeled role
    role = 'A' if target_attr in base_attrs else 'B'
    if role not in ('A', 'B'):
        return False
    if str(attr_role_label) != role:
        return False

    # Support decision computed consistently from lists and parameters with overrides
    support = decide_support(base_attrs, new_attrs, exception_pool, threshold, exceptions_allowed, fam, override_token, exception_override_token)
    if support not in ('YES', 'NO'):
        return False

    return True