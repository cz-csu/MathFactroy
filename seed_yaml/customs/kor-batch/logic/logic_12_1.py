# logic_12_14.py

import random

# -----------------------------
# Base pools for variety
# -----------------------------
_BASE_EXAMS = [
    '开卷考试', '闭卷考试', '上机考试', '实验考试', '随堂测验',
    '期末考试', '补考', '小测验'
]

_BASE_ACTIONS = [
    '携带教材', '携带资料', '携带电子设备', '使用计算器',
    '携带草稿纸', '使用网络查找资料', '携带笔记', '佩戴耳机'
]

# Synonym pools, grouped by semantic modality
# Allow-class (including conditional allow)
_BASE_ALLOW = [
    '被允许', '允许', '可', '可以', '准许', '不禁止'
]
_BASE_ALLOW_COND = [
    '须经批准方可', '经监考允许可', '在获得许可后可以'
]

# Forbid-class (including conditional forbid)
_BASE_FORBID = [
    '被禁止', '禁止', '严禁', '不被允许', '不得', '不允许'
]
_BASE_FORBID_COND = [
    '未经批准不得', '除非获得许可否则不允许', '未获许可严禁'
]

# Rendering helpers (pair-line connector)
_CONNECTORS = ['与', '和', '以及']
_ENUM_STYLES = ['digit', 'chinese']
_CHINESE_NUMERALS = ['一', '二', '三', '四', '五', '六', '七', '八', '九', '十',
                     '十一', '十二', '十三', '十四', '十五', '十六', '十七', '十八', '十九', '二十']

# Composite sentence internal connectors
_COMPOSITE_CONNS = ['并且', '或者']


def _compose_single(exam: str, action: str, modal_word: str) -> str:
    """
    Compose a single clause: exam + action + modality.
    Example: '闭卷考试携带资料被禁止'
    """
    return f'{exam}{action}{modal_word}'


def _all_allow_tokens():
    return sorted(list(set(_BASE_ALLOW + _BASE_ALLOW_COND)), key=len, reverse=True)


def _all_forbid_tokens():
    return sorted(list(set(_BASE_FORBID + _BASE_FORBID_COND)), key=len, reverse=True)


def _find_longest_token(text: str, tokens):
    """Return the longest token from tokens that appears in text, or None."""
    for tok in tokens:  # tokens are already sorted by len desc
        if tok in text:
            return tok
    return None


def _detect_mode_and_token(segment: str):
    """
    Detect modality of a segment with longest-match-first strategy.
    Returns: ('allow'|'forbid'|'unknown', matched_token or None)
    """
    allow_tokens = _all_allow_tokens()
    forbid_tokens = _all_forbid_tokens()
    a_tok = _find_longest_token(segment, allow_tokens)
    f_tok = _find_longest_token(segment, forbid_tokens)

    if not a_tok and not f_tok:
        return 'unknown', None
    if a_tok and not f_tok:
        return 'allow', a_tok
    if f_tok and not a_tok:
        return 'forbid', f_tok
    # both matched: choose by longer token
    if len(a_tok) > len(f_tok):
        return 'allow', a_tok
    if len(f_tok) > len(a_tok):
        return 'forbid', f_tok
    # tie: fallback to forbid for safety
    return 'forbid', f_tok


def _split_segments(sentence: str):
    """Split a sentence by a composite connector if exists; return (parts, connector or None)."""
    if _COMPOSITE_CONNS[0] in sentence:
        parts = [p for p in sentence.split(_COMPOSITE_CONNS[0]) if p]
        return parts, _COMPOSITE_CONNS[0]
    if _COMPOSITE_CONNS[1] in sentence:
        parts = [p for p in sentence.split(_COMPOSITE_CONNS[1]) if p]
        return parts, _COMPOSITE_CONNS[1]
    return [sentence], None


def _flip_segment_mode(segment: str) -> str:
    """
    Flip the modality of a single segment by replacing the matched modal token
    with a token from the opposite class. If unknown, return as-is.
    """
    mode, tok = _detect_mode_and_token(segment)
    if mode == 'unknown' or tok is None:
        return segment
    if mode == 'allow':
        repl = random.choice(_all_forbid_tokens())
    else:
        repl = random.choice(_all_allow_tokens())
    return segment.replace(tok, repl, 1)


def _flip_sentence_modes(sentence: str) -> str:
    """
    Flip all segment modalities in the sentence.
    If composite, flip both segments keeping the original connector.
    """
    parts, conn = _split_segments(sentence)
    flipped = [_flip_segment_mode(p) for p in parts]
    if conn:
        return conn.join(flipped)
    return flipped[0]


def _replace_with_same_class(segment: str) -> str:
    """
    Replace the modality token with a different token from the same class
    to keep semantics (allow/forbid) while avoiding identical text.
    """
    mode, tok = _detect_mode_and_token(segment)
    if mode == 'unknown' or tok is None:
        return segment
    pool = _all_allow_tokens() if mode == 'allow' else _all_forbid_tokens()
    candidates = [t for t in pool if t != tok]
    if not candidates:
        return segment
    repl = random.choice(candidates)
    return segment.replace(tok, repl, 1)


def _promote_to_conditional(segment: str) -> str:
    """
    Promote a segment token to a conditional token of the same class if possible.
    Keep semantics unchanged; if already conditional or unknown, return as-is.
    """
    mode, tok = _detect_mode_and_token(segment)
    if mode == 'unknown':
        return segment
    # choose conditional pool
    if mode == 'allow':
        pool = list(_BASE_ALLOW_COND)
    else:
        pool = list(_BASE_FORBID_COND)
    if not pool:
        return segment
    # If already conditional, keep
    if tok in pool:
        return segment
    repl = random.choice(pool)
    return segment.replace(tok, repl, 1) if tok else segment


def _promote_sentence_to_conditional(sentence: str) -> str:
    """
    Promote at least one segment in the sentence to conditional wording, preserving connector.
    """
    parts, conn = _split_segments(sentence)
    if not parts:
        return sentence
    # promote first segment; if one-part sentence, that's enough
    parts[0] = _promote_to_conditional(parts[0])
    if conn:
        return conn.join(parts)
    return parts[0]


def _change_connector(sentence: str, new_conn: str) -> str:
    """
    Change composite connector to new_conn if composite; otherwise return as-is.
    """
    parts, conn = _split_segments(sentence)
    if conn is None:
        return sentence
    return new_conn.join(parts)


def _recompute_labels_from_text(pair_texts):
    """
    Recompute labels from text by recognizing modality synonyms and handling composite sentences.
    - A: every corresponding segment has same modality (allow/forbid)
    - B: otherwise (including every corresponding segment opposite, or partial-match/unknown)
    """
    labels = []
    for s1, s2 in pair_texts:
        segs1, _ = _split_segments(s1)
        segs2, _ = _split_segments(s2)
        if len(segs1) != len(segs2):
            labels.append('B')
            continue
        m1 = [_detect_mode_and_token(x)[0] for x in segs1]
        m2 = [_detect_mode_and_token(x)[0] for x in segs2]
        if any(x == 'unknown' for x in m1 + m2):
            labels.append('B')
            continue
        eq = all(m1[i] == m2[i] for i in range(len(m1)))
        opp = all((m1[i] != m2[i]) for i in range(len(m1)))
        if eq and not opp:
            labels.append('A')
        else:
            labels.append('B')
    return labels


def verify_strict_uniqueness(pair_texts, pair_labels):
    """
    强一致唯一性校验：文本解析得到的标签需与pair_labels完全一致。
    """
    recomputed = _recompute_labels_from_text(pair_texts)
    return recomputed == list(pair_labels)


def _avoid_identical_eq_sentence(s1: str, s2: str) -> str:
    """
    When two sentences are intended to be equivalent but identical in text,
    alter s2 by replacing modality tokens with same-class synonyms to avoid trivial identity.
    """
    if s1 != s2:
        return s2
    parts, conn = _split_segments(s2)
    new_parts = [_replace_with_same_class(p) for p in parts]
    adjusted = (conn.join(new_parts) if conn else new_parts[0])
    if adjusted == s1:
        # Second attempt if still identical: try replacement again
        parts2, conn2 = _split_segments(adjusted)
        new_parts2 = [_replace_with_same_class(p) for p in parts2]
        adjusted2 = (conn2.join(new_parts2) if conn2 else new_parts2[0])
        return adjusted2
    return adjusted


def contains_conditional_modalities(pair_texts):
    """
    Check if any sentence contains conditional allow/forbid tokens.
    """
    cond_tokens = set(_BASE_ALLOW_COND + _BASE_FORBID_COND)
    for s1, s2 in pair_texts:
        for s in (s1, s2):
            if any(t in s for t in cond_tokens):
                return True
    return False


def has_both_composite_connectors(pair_texts):
    """
    Check if both '并且' and '或者' appear at least once across pairs (only counts composite sentences).
    """
    seen = set()
    for s1, s2 in pair_texts:
        for s in (s1, s2):
            parts, conn = _split_segments(s)
            if conn in _COMPOSITE_CONNS:
                seen.add(conn)
    return ('并且' in seen) and ('或者' in seen)


def gen_policy_pairs(policy_pairs_num: int,
                     ensure_mixed_relations: bool,
                     exam_set_size: int,
                     action_set_size: int,
                     allow_pool_size: int,
                     forbid_pool_size: int,
                     use_conditional_modals: bool,
                     conditional_ratio: int,
                     composite_ratio: int,
                     require_conditional_presence: bool,
                     require_composite_variation: bool):
    """
    Generate pairs of statements about identical exam and one or two actions.
    Returns:
    - 'pair_texts': List[[sent1, sent2], ...]
    - 'pair_labels': List['A'|'B'] where A means 等价, B means 矛盾

    Enhancements:
    - Conditional modalities optionally used with tunable frequency, and can be enforced.
    - Composite sentence (two actions joined by '并且' or '或者') used with tunable probability; variation across connectors can be enforced.
    - Ensures mixed relations when requested.
    - Guarantees at least one composite pair if possible.
    - Avoids creating evidently identical strings when switching from all-B to include an A.
    - Avoid identical strings for ordinary 'A' cases as well (semantic-preserving rewording).
    """

    # Pick working pools for exams and actions
    exam_set_size = max(2, min(exam_set_size, len(_BASE_EXAMS)))
    action_set_size = max(2, min(action_set_size, len(_BASE_ACTIONS)))
    exams = random.sample(_BASE_EXAMS, exam_set_size)
    actions = random.sample(_BASE_ACTIONS, action_set_size)

    # Sample base synonyms
    allow_pool_size = max(1, min(allow_pool_size, len(_BASE_ALLOW)))
    forbid_pool_size = max(1, min(forbid_pool_size, len(_BASE_FORBID)))
    allow_syns = random.sample(_BASE_ALLOW, allow_pool_size)
    forbid_syns = random.sample(_BASE_FORBID, forbid_pool_size)

    # Conditional pools (used optionally)
    allow_cond_syns = list(_BASE_ALLOW_COND)
    forbid_cond_syns = list(_BASE_FORBID_COND)

    # Decide target relations per pair
    n = max(2, policy_pairs_num)
    if ensure_mixed_relations and n >= 2:
        target = ['eq', 'con']
        for _ in range(n - 2):
            target.append(random.choice(['eq', 'con']))
        random.shuffle(target)
    else:
        target = [random.choice(['eq', 'con']) for _ in range(n)]

    # Conditional usage probability
    conditional_ratio = max(1, min(conditional_ratio, 5))
    use_cond_prob = 0.15 * conditional_ratio if use_conditional_modals else 0.0
    use_cond_prob = min(use_cond_prob, 0.75)

    # Composite usage probability
    composite_ratio = max(0, min(composite_ratio, 5))
    use_comp_prob = 0.15 * composite_ratio
    use_comp_prob = min(use_comp_prob, 0.75)

    def pick_word(m: str) -> str:
        if m == 'allow':
            if random.random() < use_cond_prob and len(allow_cond_syns) > 0:
                return random.choice(allow_cond_syns)
            return random.choice(allow_syns)
        else:
            if random.random() < use_cond_prob and len(forbid_cond_syns) > 0:
                return random.choice(forbid_cond_syns)
            return random.choice(forbid_syns)

    pair_texts = []
    pair_labels = []

    # Guarantee at least one composite pair when possible
    force_one_composite = len(actions) >= 2
    composite_made = False
    composite_connectors_seen = set()

    for idx, rel in enumerate(target):
        exam = random.choice(exams)

        # force composite for the first feasible pair if not yet made
        force_composite_now = force_one_composite and not composite_made
        is_composite = force_composite_now or (random.random() < use_comp_prob and len(actions) >= 2)

        if is_composite:
            composite_made = True
            a1, a2 = random.sample(actions, 2)
            conn = random.choice(_COMPOSITE_CONNS)
            composite_connectors_seen.add(conn)

            # modalities for sentence 1
            m1a = random.choice(['allow', 'forbid'])
            m1b = random.choice(['allow', 'forbid'])

            if rel == 'eq':
                m2a, m2b = m1a, m1b
                label = 'A'
            else:
                # strict opposite on both segments
                m2a = 'allow' if m1a == 'forbid' else 'forbid'
                m2b = 'allow' if m1b == 'forbid' else 'forbid'
                label = 'B'

            s1 = _compose_single(exam, a1, pick_word(m1a)) + conn + _compose_single('', a2, pick_word(m1b))
            s2 = _compose_single(exam, a1, pick_word(m2a)) + conn + _compose_single('', a2, pick_word(m2b))

            if label == 'A':
                s2 = _avoid_identical_eq_sentence(s1, s2)

        else:
            action = random.choice(actions)
            m1 = random.choice(['allow', 'forbid'])
            if rel == 'eq':
                m2 = m1
                label = 'A'
            else:
                m2 = 'allow' if m1 == 'forbid' else 'forbid'
                label = 'B'
            s1 = _compose_single(exam, action, pick_word(m1))
            s2 = _compose_single(exam, action, pick_word(m2))

            if label == 'A':
                s2 = _avoid_identical_eq_sentence(s1, s2)

        pair_texts.append([s1, s2])
        pair_labels.append(label)

    # Recompute and align with text
    recomputed = _recompute_labels_from_text(pair_texts)

    # Enforce mixed when requested
    if ensure_mixed_relations and len(recomputed) >= 2:
        has_a = any(lbl == 'A' for lbl in recomputed)
        has_b = any(lbl == 'B' for lbl in recomputed)
        if not (has_a and has_b):
            if all(lbl == 'A' for lbl in recomputed):
                pair_texts[0][1] = _flip_sentence_modes(pair_texts[0][1])
            elif all(lbl == 'B' for lbl in recomputed):
                s1 = pair_texts[0][0]
                parts, conn = _split_segments(s1)
                new_parts = [_replace_with_same_class(p) for p in parts]
                pair_texts[0][1] = (conn.join(new_parts) if conn else new_parts[0])
            recomputed = _recompute_labels_from_text(pair_texts)

    # Enforce at least one conditional modality if required
    if require_conditional_presence and not contains_conditional_modalities(pair_texts):
        # Promote one pair's sentences to conditional wording (same class)
        idx = random.randrange(len(pair_texts))
        s1, s2 = pair_texts[idx]
        s1_new = _promote_sentence_to_conditional(s1)
        s2_new = _promote_sentence_to_conditional(s2)
        pair_texts[idx] = [s1_new, s2_new]
        recomputed = _recompute_labels_from_text(pair_texts)

    # Enforce composite connector variation if required and composite exists
    if require_composite_variation and composite_made and not has_both_composite_connectors(pair_texts):
        # Find a composite pair and flip its connector to the other variant
        for i, (s1, s2) in enumerate(pair_texts):
            parts1, conn1 = _split_segments(s1)
            parts2, conn2 = _split_segments(s2)
            if conn1 in _COMPOSITE_CONNS and conn2 in _COMPOSITE_CONNS:
                new_conn = '或者' if conn1 == '并且' else '并且'
                pair_texts[i] = [_change_connector(s1, new_conn), _change_connector(s2, new_conn)]
                break
        recomputed = _recompute_labels_from_text(pair_texts)

    pair_labels = recomputed

    return {
        'pair_texts': pair_texts,
        'pair_labels': pair_labels
    }


def choose_connector():
    """Randomly choose a connector word for rendering two sentences in a pair."""
    return random.choice(_CONNECTORS)


def choose_enumerate_style():
    """Randomly choose enumerate style: 'digit' or 'chinese'."""
    return random.choice(_ENUM_STYLES)


def pairs_to_desc(pair_texts, connector_word='与', enumerate_style='digit'):
    """
    Render pairs into a multi-line description block enumerated from 1.
    Each line: (i) <sent1> <connector> <sent2>。
    - connector_word: one of Chinese connectors
    - enumerate_style: 'digit' or 'chinese'
    """
    lines = []
    for i, (s1, s2) in enumerate(pair_texts, start=1):
        if enumerate_style == 'chinese' and i <= len(_CHINESE_NUMERALS):
            idx = _CHINESE_NUMERALS[i - 1]
            prefix = f'（{idx}）'
        else:
            prefix = f'({i})'
        lines.append(f'{prefix} {s1} {connector_word} {s2}。')
    return '\n'.join(lines)


def compute_exam_policy_answer(pair_labels):
    """
    Turn a list like ['A','B',...] into the required answer string format:
    [[A];[B];...]
    """
    parts = ['[' + lbl + ']' for lbl in pair_labels]
    return '[' + ';'.join(parts) + ']'


def compute_eq_count(pair_labels):
    """Count how many pairs are 'A' (等价). Return as string for easy equality check."""
    cnt = sum(1 for lbl in pair_labels if lbl == 'A')
    return str(cnt)


def compute_con_indices(pair_labels):
    """Return one-based indices of all 'B' (矛盾) pairs as a list string, e.g., '[2,3]'."""
    indices = [str(i + 1) for i, lbl in enumerate(pair_labels) if lbl == 'B']
    return '[' + ','.join(indices) + ']'


# -----------------------------
# Guard utilities
# -----------------------------
def has_mixed_relations(pair_labels):
    """At least one 'A' and at least one 'B'."""
    has_a = any(lbl == 'A' for lbl in pair_labels)
    has_b = any(lbl == 'B' for lbl in pair_labels)
    return has_a and has_b


def no_duplicate_pairs(pair_texts):
    """
    Ensure no identical pair lines appear.
    Duplicate check is strict on text identity for (s1, s2).
    """
    seen = set()
    for s1, s2 in pair_texts:
        key = (s1, s2)
        if key in seen:
            return False
        seen.add(key)
    return True


def final_guard(pair_texts, pair_labels, require_mixed=True, require_conditional=False, require_both_connectors=False):
    """
    Unified guard for assertions:
    - textual-logic consistency
    - no duplicated pairs
    - mixed relations if required
    - at least one conditional modality if required
    - both composite connectors appear if required (only meaningful when composite exists)
    """
    if not verify_strict_uniqueness(pair_texts, pair_labels):
        return False
    if not no_duplicate_pairs(pair_texts):
        return False
    if require_mixed and not has_mixed_relations(pair_labels):
        return False
    if require_conditional and not contains_conditional_modalities(pair_texts):
        return False
    if require_both_connectors and not has_both_composite_connectors(pair_texts):
        return False
    return True