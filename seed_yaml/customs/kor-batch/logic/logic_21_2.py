# logic_21_5.py
import random
import re
from typing import Optional, List

ALLOWED_LABELS = ('A', 'B', 'C', 'D')

def pick_bool(p: float = 0.5) -> bool:
    """Return True with probability p."""
    try:
        return random.random() < float(p)
    except Exception:
        return random.random() < 0.5

def rand_seed(low: int = 0, high: int = 10**9 - 1) -> int:
    """Return a random integer seed in [low, high]."""
    try:
        l = int(low)
        h = int(high)
        if l > h:
            l, h = h, l
        return random.randint(l, h)
    except Exception:
        return random.randint(0, 10**9 - 1)

def pick_label() -> str:
    """Pick one of A, B, C, D uniformly."""
    return random.choice(ALLOWED_LABELS)

def pick_theme() -> str:
    """Pick a domain theme to diversify content."""
    themes = [
        'finance', 'hr', 'tech', 'ops', 'support', 'sales', 'marketing', 'legal',
        'risk', 'procurement', 'strategy', 'product', 'engineering', 'compliance'
    ]
    return random.choice(themes)

def pick_tone() -> str:
    """Pick tone for wording."""
    return random.choice(['formal', 'neutral', 'casual'])

def _rng_from_seed(seed: Optional[int]) -> random.Random:
    if seed is None:
        return random.Random(random.randint(0, 10**9 - 1))
    return random.Random(int(seed))

def gen_utterance(
    distractor_strength: int = 0,
    theme: Optional[str] = None,
    prefer_question: bool = False,
    force_target: bool = False,
    forced_label: Optional[str] = None,
    style_seed: Optional[int] = None,
    allow_negation: bool = False,
    directive_strength: int = 0,
    tone: Optional[str] = None,
    allow_conflict: bool = False,
    require_conflict: bool = False
) -> str:
    """
    Generate a single sentence belonging to category:
    A: Assertives, B: Directives, C: Commissives, D: Expressives.
    If require_conflict is True, ensure the final text contains at least two
    different-category heavy cues so that priority A > C > B > D is required.
    Ensures no quotes in the returned text.
    """
    rng = _rng_from_seed(style_seed)

    # Pools
    quarters = ['Q1', 'Q2', 'Q3', 'Q4']
    weekdays = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
    months = ['January', 'March', 'May', 'July', 'September', 'November']
    regions = ['EMEA', 'APAC', 'North America', 'Latin America']
    depts = ['Finance', 'HR', 'IT', 'Operations', 'Support', 'Sales', 'Marketing', 'Legal']
    tone = tone or pick_tone()

    # Random facts
    percent = rng.randint(3, 35)
    q = rng.choice(quarters)
    weekday = rng.choice(weekdays)
    month = rng.choice(months)
    region = rng.choice(regions)
    dept = rng.choice(depts)

    # Neutral fillers (no category markers)
    neutral_prefix_pool = [
        'Given the update, ', 'In summary, ', 'As discussed, ', 'For context, ',
        'Per latest review, ', 'From the QBR, ', 'Heads up, '
    ]
    fillers = []
    if int(distractor_strength) >= 1:
        fillers.append(rng.choice(neutral_prefix_pool))
    if int(distractor_strength) >= 2:
        candidates = [p for p in neutral_prefix_pool if p not in fillers]
        fillers.append(rng.choice(candidates) if candidates else rng.choice(neutral_prefix_pool))
    prefix = ''.join(fillers)

    # Theme-specific nouns
    theme = theme or pick_theme()
    if theme == 'finance':
        obj_nouns = [f'{q} revenue', f'{q} cost', 'operating margin', 'cash flow', 'earnings', 'expenses']
    elif theme == 'hr':
        obj_nouns = ['hiring plan', 'onboarding process', 'training program', 'benefit policy', 'attrition', 'headcount']
    elif theme == 'tech':
        obj_nouns = ['release plan', 'system uptime', 'deployment schedule', 'feature roadmap', 'latency', 'availability']
    elif theme == 'ops':
        obj_nouns = ['inventory level', 'production output', 'supply plan', 'logistics route', 'throughput', 'downtime']
    elif theme == 'support':
        obj_nouns = ['ticket volume', 'response time', 'resolution rate', 'escalation flow', 'SLA', 'backlog']
    elif theme == 'sales':
        obj_nouns = ['pipeline', 'conversion rate', 'territory plan', 'quota attainment', 'bookings', 'win rate']
    elif theme == 'marketing':
        obj_nouns = ['campaign reach', 'brand awareness', 'lead quality', 'content calendar', 'engagement', 'impressions']
    elif theme == 'legal':
        obj_nouns = ['contract status', 'compliance update', 'policy draft', 'review process', 'risk clause', 'term sheet']
    elif theme == 'risk':
        obj_nouns = ['risk register', 'mitigation plan', 'incident report', 'control gap', 'remediation status']
    elif theme == 'procurement':
        obj_nouns = ['vendor scorecard', 'purchase order', 'cost baseline', 'sourcing plan', 'supplier audit']
    elif theme == 'strategy':
        obj_nouns = ['OKR progress', 'portfolio review', 'market outlook', 'initiative plan', 'milestone status']
    elif theme == 'product':
        obj_nouns = ['feature backlog', 'release notes', 'beta feedback', 'roadmap', 'adoption rate']
    elif theme == 'engineering':
        obj_nouns = ['build pipeline', 'code quality', 'test coverage', 'incident count', 'deployment cadence']
    elif theme == 'compliance':
        obj_nouns = ['audit finding', 'control status', 'policy exception', 'regulatory update', 'evidence pack']
    else:
        obj_nouns = ['project status', 'team performance', 'plan', 'report', 'timeline', 'deliverable']

    obj = rng.choice(obj_nouns)

    # Choose target category
    if force_target and forced_label in ALLOWED_LABELS:
        target = forced_label
    else:
        target = rng.choice(ALLOWED_LABELS)

    # Tone-driven variants
    please_word = 'Please ' if tone in ('formal', 'neutral') else rng.choice(['Please ', 'Kindly '])
    ensure_phrase = rng.choice(['make sure to', 'ensure that', 'remember to'])
    neg_phrase = rng.choice(['do not', 'avoid', 'please do not'])

    # Directive intensity words
    intensity = {0: rng.choice(['should', 'need to']), 1: rng.choice(['must', 'should']), 2: 'must'}
    must_word = intensity.get(int(directive_strength), 'should')

    # Builders by label (without prefix) so we can combine later
    def build_A():
        verb = rng.choice(['affirm', 'report', 'confirm', 'state', 'indicate', 'announce', 'note', 'observe'])
        delta_word = rng.choice(['rose', 'grew', 'increased', 'declined', 'decreased'])
        base = f"We {verb} that {obj} {delta_word} by {percent} percent year over year."
        if int(distractor_strength) == 2 and rng.random() < 0.35:
            base += f" The {obj} trend will be reviewed in {month}."
        return base

    def build_B():
        if prefer_question or rng.random() < 0.5:
            verbq = rng.choice(['review', 'submit', 'finalize', 'prepare', 'update'])
            return f"Could you {verbq} the {obj} by {weekday}?"
        else:
            act = rng.choice(['submit', 'send', 'review', 'finalize', 'prepare', 'update'])
            if allow_negation and rng.random() < 0.3:
                target_n = rng.choice([f"the {obj}", f"{obj} changes", f"{obj} update"])
                return f"{neg_phrase} modify {target_n} before {weekday}."
            if rng.random() < 0.5:
                return f"{please_word}{act} the {obj} by {weekday}."
            else:
                return f"You {must_word} {ensure_phrase} {act} the {obj} by {weekday}."

    def build_C():
        comm_pool = [
            f"We commit to improving {obj} by {percent} percent next {q}.",
            f"We will deliver the {obj} update in {month}.",
            f"We intend to expand support in {region} next year.",
            f"We plan to coordinate with {dept} on the {obj} this {q}.",
            f"We promise to raise {obj} by {percent} percent in {q}.",
            f"We pledge to complete the {obj} review by {weekday}.",
            f"We guarantee timely {obj} changes in {month}.",
            f"We shall finalize the {obj} in {month}."
        ]
        sent = rng.choice(comm_pool)
        if int(distractor_strength) >= 1 and rng.random() < 0.3:
            sent += f" From {region} feedback, adoption rate is improving."
        return sent

    def build_D():
        expr_pool = [
            f"We regret the delay in the {obj}.",
            f"We appreciate your support this {q}.",
            f"We apologize for the inconvenience in {region}.",
            f"We thank the {dept} team for the effort this {q}.",
            f"We are pleased to see progress on the {obj}.",
            f"We are grateful for the {dept} assistance in {q}.",
            f"We are delighted with the {obj} outcome.",
            f"Our congratulations to the {dept} team on the {obj}."
        ]
        sent = rng.choice(expr_pool)
        if int(distractor_strength) == 2 and rng.random() < 0.3:
            sent += f" The {obj} increased slightly."
        return sent

    label_to_builder = {'A': build_A, 'B': build_B, 'C': build_C, 'D': build_D}

    # Build primary
    primary = label_to_builder[target]()

    # Compose full sentence with optional or required conflict cue
    text = prefix + primary

    # If require_conflict, we must add a secondary from a different label
    if require_conflict:
        allow_conflict = True

    if allow_conflict:
        # Ensure secondary exists if require_conflict is True, otherwise probabilistic
        if require_conflict or rng.random() < 0.75:
            # Pick a different secondary label
            candidates = [l for l in ALLOWED_LABELS if l != target]
            sec = rng.choice(candidates)
            secondary = label_to_builder[sec]()
            # Join with neutral connector that is not a marker
            connector = rng.choice([' Also, ', ' Additionally, ', ' Moreover, '])
            if not text.endswith(('.', '!', '?')):
                text += '.'
            text = text + connector + secondary

    return text

def _normalize_text(utterance: str) -> str:
    if not isinstance(utterance, str):
        return ''
    return utterance.strip().lower()

def classify_speech_act(utterance: str) -> str:
    """
    Deterministic classifier returning one of [[A]], [[B]], [[C]], [[D]].
    Priority: Assertives > Commissives > Directives > Expressives.
    """
    text = _normalize_text(utterance)

    def has_any(patterns):
        return any(p in text for p in patterns)

    # Markers aligned with generator
    assertive_markers = [
        'affirm that', 'report that', 'confirm that', 'state that', 'announce that', 'indicate that', 'note that',
        'observe that',
        'rose by', 'grew by', 'increased by', 'declined by', 'decreased by',
        'year over year', 'percent', 'yoy'
    ]
    directive_markers = [
        'please ', 'kindly ', ' must ', ' should ', ' need to ', ' you need to', ' you must', ' you should',
        'could you', 'would you', 'we ask that', 'we request', 'request that', 'ask that',
        'make sure to', 'ensure that', 'remember to',
        'do not ', 'avoid ', 'please do not'
    ]
    commissive_markers = [
        'promise', 'commit to', 'commit that', 'pledge', 'guarantee', 'vow', ' shall ',
        'we will ', ' i will ', ' we plan to', ' i plan to', ' we intend to', ' i intend to'
    ]
    expressive_markers = [
        'sorry', 'apolog', 'regret', 'thank', 'appreciate', 'pleased', 'delighted', 'grateful', 'congratulation'
    ]

    is_question = text.endswith('?')

    # Priority 1: Assertives
    if has_any(assertive_markers):
        return '[[A]]'
    if (not is_question) and re.search(r'\b\d+(\.\d+)?\s*%', text):
        return '[[A]]'

    # Priority 2: Commissives
    if has_any(commissive_markers):
        return '[[C]]'

    # Priority 3: Directives
    if is_question or has_any(directive_markers):
        return '[[B]]'

    # Priority 4: Expressives
    if has_any(expressive_markers):
        return '[[D]]'

    # Default safe fallback
    return '[[A]]'

def ensure_unique_label(utterance: str) -> bool:
    """
    Uniqueness check with priority resolution.
    When multiple heavy cues appear, assert priority A > C > B > D and ensure
    the dominant class has its heavy cues present while higher-priority classes do not.
    """
    text = _normalize_text(utterance)
    is_question = text.endswith('?')

    heavy_A = any(k in text for k in [' percent', 'year over year', ' yoy']) or bool(
        re.search(r'\b\d+(\.\d+)?\s*%', text)
    )
    heavy_C = any(k in text for k in [' commit to', 'we will ', ' intend to', ' plan to', ' pledge', ' guarantee', ' shall '])
    heavy_B = is_question or any(k in text for k in [' please ', ' kindly ', ' must ', ' should ', ' need to ', ' ensure that', ' make sure to', ' remember to', ' could you', ' would you'])
    heavy_D = any(k in text for k in [' regret', ' appreciate', ' apolog', ' thank', ' pleased', ' delighted', ' grateful', ' congratulation'])

    counts_true = sum(1 for x in [heavy_A, heavy_B, heavy_C, heavy_D] if x)
    if counts_true == 1:
        return True

    # If multiple heavy cues present, enforce priority resolution:
    label = classify_speech_act(text)
    if label == '[[A]]' and heavy_A:
        return True
    if label == '[[C]]' and heavy_C and not heavy_A:
        return True
    if label == '[[B]]' and heavy_B and not (heavy_A or heavy_C):
        return True
    if label == '[[D]]' and heavy_D and not (heavy_A or heavy_C or heavy_B):
        return True
    return False

def _has_negation(text: str) -> int:
    return 1 if any(k in text for k in ['do not ', 'avoid ', 'please do not']) else 0

def _derive_strength(text: str, label: str) -> int:
    """Strength only meaningful for directives; otherwise 0."""
    if label != '[[B]]':
        return 0
    if ' must ' in text or ' you must' in text:
        return 2
    if ' should ' in text or ' need to ' in text or ' you should' in text or ' you need to' in text:
        return 1
    return 0

def classify_attrs_string(utterance: str) -> str:
    """
    Return fixed format: neg=0,q=1,strength=2
    neg: presence of do not, avoid, please do not
    q: ends with '?'
    strength: for directives, 0/1/2 as defined; else 0
    """
    text = _normalize_text(utterance)
    label = classify_speech_act(text)
    neg = _has_negation(text)
    q = 1 if text.endswith('?') else 0
    strength = _derive_strength(text, label)
    return f"neg={neg},q={q},strength={strength}"

def validate_attrs_string(utterance: str, s: str) -> bool:
    """Validate attrs string equals computed one."""
    try:
        expected = classify_attrs_string(utterance)
        return s == expected
    except Exception:
        return False

def marker_sets() -> dict:
    """Provide marker sets."""
    return {
        'A': [
            'affirm that', 'report that', 'confirm that', 'state that', 'announce that', 'indicate that', 'note that',
            'observe that',
            'rose by', 'grew by', 'increased by', 'declined by', 'decreased by',
            'year over year', 'percent', 'yoy'
        ],
        'B': [
            'please ', 'kindly ', ' must ', ' should ', ' need to ', ' you need to', ' you must', ' you should',
            'could you', 'would you', 'we ask that', 'we request', 'request that', 'ask that',
            'make sure to', 'ensure that', 'remember to',
            'do not ', 'avoid ', 'please do not'
        ],
        'C': [
            'promise', 'commit to', 'commit that', 'pledge', 'guarantee', 'vow', ' shall ',
            'we will ', ' i will ', ' we plan to', ' i plan to', ' we intend to', ' i intend to'
        ],
        'D': [
            'sorry', 'apolog', 'regret', 'thank', 'appreciate', 'pleased', 'delighted', 'grateful', 'congratulation'
        ],
    }

def marker_counts_list(utterance: str) -> List[int]:
    """
    Count occurrences of markers for A,B,C,D in text (case-insensitive).
    Returns list [countA, countB, countC, countD].
    Note: numeric percentage like '12%' is counted once in addition to the keyword counts.
    """
    text = _normalize_text(utterance)
    sets = marker_sets()
    counts = []
    for key in ['A', 'B', 'C', 'D']:
        total = 0
        for p in sets[key]:
            total += text.count(p)
        # Extra assertive numeric percent pattern as one count if present
        if key == 'A' and re.search(r'\b\d+(\.\d+)?\s*%', text):
            total += 1
        counts.append(total)
    return counts

def marker_counts_str(utterance: str) -> str:
    """
    Return counts as a compact string without spaces: '[a,b,c,d]'.
    """
    counts = marker_counts_list(utterance)
    return '[' + ','.join(str(x) for x in counts) + ']'

def validate_counts(utterance: str, ans: str) -> bool:
    """
    Validate that ans string equals str(actual_counts_list).
    ans should be like '[2, 0, 1, 0]'.
    """
    try:
        actual = marker_counts_list(utterance)
        return ans == str(actual)
    except Exception:
        return False

def validate_counts_str(utterance: str, ans: str) -> bool:
    """
    Validate compact counts string equals expected compact form '[a,b,c,d]'.
    """
    try:
        expected = marker_counts_str(utterance)
        return ans == expected
    except Exception:
        return False

def validate_ans_full(utterance: str, ans: str) -> bool:
    """
    Validate both format and correctness:
    - ans must be exactly one of '[[A]]','[[B]]','[[C]]','[[D]]'
    - ans must equal the classifier output for utterance
    """
    if ans not in ('[[A]]', '[[B]]', '[[C]]', '[[D]]'):
        return False
    expected = classify_speech_act(utterance)
    return ans == expected

def marker_catalog_text() -> str:
    """
    Return a human-readable catalog of markers and rules.
    No quotes in the returned text.
    """
    catalog = []
    catalog.append('A关键词 affirm that，report that，confirm that，state that，announce that，indicate that，note that，observe that，rose by，grew by，increased by，declined by，decreased by，year over year，percent，yoy 数字百分号形式例如 12% 额外计一次 单词 percent 短语 year over year 与缩写 yoy 各按出现次数累计')
    catalog.append('B关键词 please，kindly，must，should，need to，you need to，you must，you should，could you，would you，we ask that，we request，request that，ask that，make sure to，ensure that，remember to，do not，avoid，please do not')
    catalog.append('C关键词 promise，commit to，commit that，pledge，guarantee，vow，shall，we will，i will，we plan to，i plan to，we intend to，i intend to')
    catalog.append('D关键词 sorry，apolog，regret，thank，appreciate，pleased，delighted，grateful，congratulation')
    catalog.append('强度判定规则 仅对B类请求生效 2 包含 must 或 you must 1 包含 should need to you should you need to 0 其他请求例如 please kindly could you would you 或以问号结尾的请求 非请求情形强度为0')
    catalog.append('匹配不区分大小写 中性短语不计入线索 例如 Given the update, In summary, As discussed, For context, Per latest review, From the QBR, Heads up,')
    return ' '.join(catalog)