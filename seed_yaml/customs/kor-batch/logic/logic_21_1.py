# logic_21_1.py
import random
from typing import List, Dict, Any, Tuple

LETTER_MAP = ['A', 'B', 'C', 'D']

# 固定类别集合
ALL_CATEGORIES = ['Assertives', 'Directives', 'Commissives', 'Expressives', 'Declarations']

# 词汇线索池
BELIEF_VERBS = ['believe', 'think', 'suppose', 'reckon', 'maintain', 'hold', 'assume', 'consider', 'feel', 'argue']
BELIEF_HEDGES = ['might', 'could', 'perhaps', 'seems', 'appears']

PROPOSITIONS = [
    'the plan is feasible',
    'we will succeed',
    'the data is accurate',
    'the result is correct',
    'the approach is sound',
    'the outcome is likely',
    'the forecast is reliable',
    'the schedule is realistic',
    'our estimate is robust',
    'the hypothesis holds',
]

REQUEST_STARTS = ['Please', 'Kindly', 'Could you', 'Would you please', 'Please kindly', 'Would you']
REQUEST_VERBS = ['assist', 'help', 'send', 'fetch', 'provide', 'bring', 'share', 'supply', 'deliver', 'forward']
REQUEST_OBJECTS = ['the report', 'that item', 'the files', 'your support', 'the document', 'the summary', 'the data', 'the details', 'the invoice', 'the draft']

COMMIT_VERBS = ['will', 'intend to', 'plan to', 'promise to', 'aim to', 'commit to']
ACTIONS = ['submit the report', 'complete the task', 'deliver the work', 'finish the draft', 'return the book', 'call the client', 'update the dataset', 'prepare the slides', 'ship the package', 'fix the bug']
TIMES = ['tomorrow', 'by Friday', 'next week', 'later today', 'this evening', 'by noon', 'by end of day', 'soon', 'shortly']

GRATITUDE_PATTERNS = [
    'feel deeply grateful for your help',
    'am grateful for your support',
    'appreciate your assistance',
    'am thankful for your guidance',
    'am grateful for the opportunity',
    'appreciate your patience',
    'am thankful for your time',
    'appreciate your kindness',
]

DECLARE_VERBS = ['declare', 'appoint', 'name', 'pronounce', 'open', 'adjourn', 'inaugurate', 'announce']
DECLARE_EVENTS = [
    'the meeting open',
    'you the chair',
    'this session concluded',
    'the project launched',
    'the winner announced',
    'the team formed',
    'the office opened',
    'the case dismissed',
]

# 标记集合
MARKER_POOL = {
    'Assertives': ['♥', '★', '◆'],
    'Directives': ['→✧', '→★', '→◆'],
    'Commissives': ['→✊', '→⚑', '→◆'],
    'Expressives': ['~', '≈', '∽'],
    'Declarations': ['↔', '⇄', '⇆'],
}

def _meta_text_for(cat: str, marker: str) -> str:
    if cat == 'Assertives':
        return 'Adaptation Direction From words to the world star Psychological State Belief heart'
    if cat == 'Directives':
        return 'Adaptation Direction From the world to words arrow Psychological State Want or desire star'
    if cat == 'Commissives':
        return 'Adaptation Direction From the world to words arrow Psychological State Intention fist'
    if cat == 'Expressives':
        return 'Adaptation Direction None phi Psychological State Gratitude Quality'
    return 'Adaptation Direction From words to the world star Psychological State Belief heart'

def build_rulebook() -> Dict[str, Any]:
    rb: Dict[str, Any] = {}
    # 信息性阈值，仅展示，不作为硬门槛
    rb['threshold'] = random.choice([2, 3, 4])

    # 随机为每类选择一个可见标记
    markers: Dict[str, str] = {}
    for cat in ALL_CATEGORIES:
        markers[cat] = random.choice(MARKER_POOL[cat])
    rb['markers'] = markers

    # 每类词汇线索
    cues: Dict[str, List[str]] = {
        'Assertives': random.sample(BELIEF_VERBS, k=min(random.choice([3, 4, 5]), len(BELIEF_VERBS))),
        'Directives': random.sample(REQUEST_VERBS, k=min(random.choice([3, 4, 5]), len(REQUEST_VERBS))),
        'Commissives': [v for v in COMMIT_VERBS],
        'Expressives': ['grateful', 'appreciate', 'thankful', 'gratitude', 'thanks'],
        'Declarations': random.sample(DECLARE_VERBS, k=min(random.choice([3, 4]), len(DECLARE_VERBS))),
    }
    rb['cues'] = cues

    # 权重
    rb['weights'] = {
        'marker': {cat: random.choice([2, 3]) for cat in ALL_CATEGORIES},
        'lexical': {cat: random.choice([1, 2]) for cat in ALL_CATEGORIES},
    }

    # 削弱词
    rb['hedges'] = BELIEF_HEDGES[:]

    # 协同加分规则
    rb['synergy'] = {
        'Directives': {'needs_start_and_verb': True, 'bonus': 1},
        'Commissives': {'needs_commit_and_time': True, 'bonus': 1},
        'Assertives': {'bonus': 0},
        'Expressives': {'bonus': 0},
        'Declarations': {'bonus': 0},
    }

    # 并列优先级
    rb['priority'] = ['Declarations', 'Commissives', 'Directives', 'Assertives', 'Expressives']

    # 元映射
    meta_map: Dict[str, str] = {}
    for cat in ALL_CATEGORIES:
        meta_map[cat] = _meta_text_for(cat, markers[cat])
    rb['meta'] = meta_map

    return rb

def generate_rulebook_desc(rulebook: Dict[str, Any]) -> str:
    parts = []
    parts.append('Categories and markers')
    for cat in ALL_CATEGORIES:
        parts.append(f'{cat} marked by {rulebook["markers"][cat]}')
    parts.append(f'Informational threshold {rulebook["threshold"]}')

    # 权重
    mw = rulebook['weights']['marker']
    lw = rulebook['weights']['lexical']
    parts.append(
        'Marker weights per category Assertives ' + str(mw['Assertives']) +
        ' Directives ' + str(mw['Directives']) +
        ' Commissives ' + str(mw['Commissives']) +
        ' Expressives ' + str(mw['Expressives']) +
        ' Declarations ' + str(mw['Declarations'])
    )
    parts.append(
        'Lexical weights per category Assertives ' + str(lw['Assertives']) +
        ' Directives ' + str(lw['Directives']) +
        ' Commissives ' + str(lw['Commissives']) +
        ' Expressives ' + str(lw['Expressives']) +
        ' Declarations ' + str(lw['Declarations'])
    )

    # 词汇线索清单与削弱词
    parts.append('Assertives lexical cues ' + ', '.join(rulebook['cues']['Assertives']))
    parts.append('Assertives hedges reduce this category score by one once ' + ', '.join(rulebook['hedges']))
    parts.append('Directives politeness openers ' + ', '.join(REQUEST_STARTS))
    parts.append('Directives request verbs ' + ', '.join(rulebook['cues']['Directives']))
    parts.append('Commissives commit verbs ' + ', '.join(rulebook['cues']['Commissives']))
    parts.append('Commissives time phrases ' + ', '.join(TIMES))
    parts.append('Expressives gratitude words ' + ', '.join(rulebook['cues']['Expressives']))
    parts.append('Declarations verbs ' + ', '.join(rulebook['cues']['Declarations']))

    # 协同与裁决规则
    parts.append('Synergy rule Directives gain one bonus when a politeness opener and a request verb co occur')
    parts.append('Synergy rule Commissives gain one bonus when a commit verb and a time phrase co occur')
    parts.append('Scoring rule For each category add its marker weight if its marker appears in the sentence add its lexical weight for each matched lexical cue multiple lexical matches stack hedges for Assertives subtract one once apply synergy bonuses if conditions hold')
    parts.append('Decision rule Choose the category with the highest total score if top scores tie use the priority order below the shown threshold is informational only')
    parts.append('Tie break priority order Declarations then Commissives then Directives then Assertives then Expressives')

    # 元映射说明
    parts.append('Meta mapping used in this test')
    parts.append('Assertives correspond to From words to the world star and Belief heart')
    parts.append('Directives correspond to From the world to words arrow and Want or desire star')
    parts.append('Commissives correspond to From the world to words arrow and Intention fist')
    parts.append('Expressives correspond to None phi and Gratitude Quality')
    return '; '.join(parts)

def choose_meta_index(q_num: int) -> int:
    return min(5, q_num - 1)

def _synthesize_assertive(marker: str, include_marker: bool) -> str:
    v = random.choice(BELIEF_VERBS)
    p = random.choice(PROPOSITIONS)
    hedge = random.choice(BELIEF_HEDGES) if random.random() < 0.35 else ''
    hedge_text = f' {hedge}' if hedge else ''
    if include_marker:
        return f'I {marker}{hedge_text} {v} that {p}.'
    else:
        return f'I{hedge_text} {v} that {p}.'

def _synthesize_directive(marker: str, include_marker: bool) -> str:
    start = random.choice(REQUEST_STARTS) if random.random() < 0.7 else ''
    v = random.choice(REQUEST_VERBS)
    obj = random.choice(REQUEST_OBJECTS)
    # 根据动词选择搭配：with 型或直接宾语型
    with_group = {'assist', 'help', 'provide', 'supply', 'share'}
    if v in with_group:
        phrase = f'{v} me with {obj}'
    else:
        phrase = f'{v} me {obj}'
    if start:
        sent = f'{start} {phrase}.'
    else:
        # 无礼貌开头时首字母大写
        sent = phrase[0].upper() + phrase[1:] + '.'
    if include_marker:
        return f'{marker} {sent}'
    else:
        return sent

def _synthesize_commissive(marker: str, include_marker: bool) -> str:
    v = random.choice(COMMIT_VERBS)
    act = random.choice(ACTIONS)
    t = random.choice(TIMES) if random.random() < 0.8 else ''
    t_text = f' {t}' if t else ''
    if include_marker:
        if v == 'will':
            return f'I {marker} will {act}{t_text}.'
        else:
            return f'I {marker} {v} {act}{t_text}.'
    else:
        if v == 'will':
            return f'I will {act}{t_text}.'
        else:
            return f'I {v} {act}{t_text}.'

def _synthesize_expressive(marker: str, include_marker: bool) -> str:
    pat = random.choice(GRATITUDE_PATTERNS)
    if include_marker:
        return f'I {marker} {pat}.'
    else:
        return f'I {pat}.'

def _synthesize_declaration(marker: str, include_marker: bool) -> str:
    v = random.choice(DECLARE_VERBS)
    ev = random.choice(DECLARE_EVENTS)
    if include_marker:
        return f'By this utterance I {marker} {v} {ev}.'
    else:
        return f'By this utterance I {v} {ev}.'

def _synthesize(sentence_cat: str, rulebook: Dict[str, Any], include_marker: bool) -> str:
    m = rulebook['markers'][sentence_cat]
    if sentence_cat == 'Assertives':
        return _synthesize_assertive(m, include_marker)
    if sentence_cat == 'Directives':
        return _synthesize_directive(m, include_marker)
    if sentence_cat == 'Commissives':
        return _synthesize_commissive(m, include_marker)
    if sentence_cat == 'Expressives':
        return _synthesize_expressive(m, include_marker)
    if sentence_cat == 'Declarations':
        return _synthesize_declaration(m, include_marker)
    return _synthesize_assertive(m, include_marker)

def generate_sentence_pack(rulebook: Dict[str, Any]) -> List[str]:
    first_four_pool = ['Assertives', 'Directives', 'Commissives', 'Expressives']
    sents = []
    for _ in range(4):
        cat = random.choice(first_four_pool)
        include_marker = random.random() < 0.6
        sents.append(_synthesize(cat, rulebook, include_marker))
    sents.append(_synthesize('Declarations', rulebook, include_marker=True))
    sents.append(_synthesize(random.choice(first_four_pool), rulebook, include_marker=random.random() < 0.6))
    return sents

def _score_by_cues(sentence: str, cat: str, rulebook: Dict[str, Any]) -> int:
    weights = rulebook['weights']
    score = 0
    marker = rulebook['markers'][cat]
    marker_w = weights['marker'][cat]
    lexical_w = weights['lexical'][cat]

    # 标记加分
    if marker in sentence:
        score += marker_w

    # 词汇线索可叠加
    for cue in rulebook['cues'][cat]:
        if cue.lower() in sentence.lower():
            score += lexical_w

    # 协同加分
    syn = rulebook['synergy'].get(cat, {})
    if cat == 'Directives' and syn.get('needs_start_and_verb', False):
        has_start = any(s in sentence for s in REQUEST_STARTS)
        has_verb = any(v in sentence.lower() for v in REQUEST_VERBS)
        if has_start and has_verb:
            score += syn.get('bonus', 0)
    if cat == 'Commissives' and syn.get('needs_commit_and_time', False):
        has_commit = any(v in sentence for v in COMMIT_VERBS)
        has_time = any(t in sentence for t in TIMES)
        if has_commit and has_time:
            score += syn.get('bonus', 0)

    # Assertives削弱词仅减一次
    if cat == 'Assertives':
        hedge_hit = any(h in sentence for h in rulebook['hedges'])
        if hedge_hit:
            score -= 1

    return score

def _detect_category(sentence: str, rulebook: Dict[str, Any]) -> str:
    # 取最高分，分数并列按优先级；阈值仅信息性
    scores: List[Tuple[str, int]] = []
    for cat in ALL_CATEGORIES:
        scores.append((cat, _score_by_cues(sentence, cat, rulebook)))
    priority = rulebook['priority']
    scores.sort(key=lambda x: (x[1], -priority.index(x[0])), reverse=True)
    best_cat, _ = scores[0]
    return best_cat

def build_option_sets(sentences: List[str], rulebook: Dict[str, Any]) -> List[List[str]]:
    option_sets: List[List[str]] = []
    for s in sentences:
        true_cat = _detect_category(s, rulebook)
        distractors = [c for c in ALL_CATEGORIES if c != true_cat]
        picks = random.sample(distractors, 3)
        opts = [true_cat] + picks
        random.shuffle(opts)
        option_sets.append(opts)
    return option_sets

def make_meta_options_for_sentence(sentence: str, rulebook: Dict[str, Any]) -> List[str]:
    base_cats = ['Assertives', 'Directives', 'Commissives', 'Expressives']
    base = [rulebook['meta'][c] for c in base_cats]
    random.shuffle(base)
    return base

def classify_to_letter(sentence: str, options: List[str], rulebook: Dict[str, Any]) -> str:
    cat = _detect_category(sentence, rulebook)
    try:
        idx = options.index(cat)
    except ValueError:
        normalized_options = [opt.strip().lower().rstrip('s') for opt in options]
        norm_cat = cat.strip().lower().rstrip('s')
        idx = normalized_options.index(norm_cat) if norm_cat in normalized_options else -1
    if idx < 0 or idx >= 4:
        return 'A'
    return LETTER_MAP[idx]

def classify_adapt_psy_to_letter(sentence: str, options: List[str], rulebook: Dict[str, Any]) -> str:
    cat = _detect_category(sentence, rulebook)
    target = rulebook['meta'][cat]
    try:
        idx = options.index(target)
    except ValueError:
        candidates = []
        for i, opt in enumerate(options):
            score = 0
            if ('From the world to words' in opt) and (cat in ['Directives', 'Commissives']):
                score += 1
            if ('From words to the world' in opt) and (cat == 'Assertives'):
                score += 1
            if ('None phi' in opt) and (cat == 'Expressives'):
                score += 1
            if ('Want or desire' in opt) and (cat == 'Directives'):
                score += 1
            if ('Intention' in opt) and (cat == 'Commissives'):
                score += 1
            if ('Belief' in opt) and (cat == 'Assertives'):
                score += 1
            if ('Gratitude' in opt) and (cat == 'Expressives'):
                score += 1
            candidates.append((score, i))
        candidates.sort(reverse=True)
        idx = candidates[0][1] if candidates else 0
    if idx < 0 or idx >= 4:
        return 'A'
    return LETTER_MAP[idx]

def verify_uniqueness(sentences: List[str], opt_sets: List[List[str]], meta_index: int, meta_opts: List[str], rulebook: Dict[str, Any]) -> bool:
    # 前五题：每题选项中目标类字符串应当恰好出现一次
    for i in range(min(5, len(sentences))):
        cat = _detect_category(sentences[i], rulebook)
        count = sum(1 for opt in opt_sets[i] if opt == cat)
        if count != 1:
            return False
    # 第六题：元映射目标文本在选项中恰好出现一次
    cat6 = _detect_category(sentences[meta_index], rulebook)
    target = rulebook['meta'][cat6]
    count6 = sum(1 for opt in meta_opts if opt == target)
    if count6 != 1:
        return False
    return True

def compute_difficulty(sentences: List[str], rulebook: Dict[str, Any]) -> int:
    marker = rulebook['markers']
    threshold = rulebook['threshold']
    score = threshold

    # 无标记句子数量加大难度
    no_marker = 0
    for s in sentences:
        has_any_marker = any(marker[c] in s for c in ALL_CATEGORIES)
        if not has_any_marker:
            no_marker += 1
    score += no_marker

    # 句中若存在多类线索叠加，提高难度
    for s in sentences:
        hits = 0
        for cat in ALL_CATEGORIES:
            for cue in rulebook['cues'][cat]:
                if cue.lower() in s.lower():
                    hits += 1
                    break
        if hits >= 2:
            score += 1

    mean_marker_w = sum(rulebook['weights']['marker'].values()) / len(ALL_CATEGORIES)
    mean_lex_w = sum(rulebook['weights']['lexical'].values()) / len(ALL_CATEGORIES)
    score += int(round(mean_marker_w + mean_lex_w)) - 2

    return int(score)

def _has_directive_synergy(sent: str) -> bool:
    has_start = any(s in sent for s in REQUEST_STARTS)
    has_verb = any(v in sent.lower() for v in REQUEST_VERBS)
    return has_start and has_verb

def _has_commissive_synergy(sent: str) -> bool:
    has_commit = any(v in sent for v in COMMIT_VERBS)
    has_time = any(t in sent for t in TIMES)
    return has_commit and has_time

def ensure_unique_and_difficult(q_num: int) -> Dict[str, Any]:
    max_tries = 80
    target_difficulty = random.choice([6, 7, 8, 9])
    for _ in range(max_tries):
        rulebook = build_rulebook()
        sentences = generate_sentence_pack(rulebook)
        opt_sets = build_option_sets(sentences, rulebook)
        meta_index = choose_meta_index(q_num)
        meta_opts = make_meta_options_for_sentence(sentences[meta_index], rulebook)

        unique_ok = verify_uniqueness(sentences, opt_sets, meta_index, meta_opts, rulebook)
        difficulty_score = compute_difficulty(sentences, rulebook)

        # 至少两句无标记
        marker = rulebook['markers']
        no_marker_cnt = sum(1 for s in sentences if not any(marker[c] in s for c in ALL_CATEGORIES))

        # 至少一题触发协同加分
        synergy_present = any(_has_directive_synergy(s) or _has_commissive_synergy(s) for s in sentences)

        # 至少一题包含Assertives削弱词
        hedge_present = any(h in s for s in sentences for h in rulebook['hedges'])

        if unique_ok and difficulty_score >= target_difficulty and no_marker_cnt >= 2 and synergy_present and hedge_present:
            return {
                'rulebook': rulebook,
                'sentences': sentences,
                'opt_sets': opt_sets,
                'meta_index': meta_index,
                'meta_opts': meta_opts,
                'unique_ok': True,
                'difficulty_score': difficulty_score,
            }

    # 兜底返回，仍尽量保证唯一性标记
    return {
        'rulebook': rulebook,
        'sentences': sentences,
        'opt_sets': opt_sets,
        'meta_index': meta_index,
        'meta_opts': meta_opts,
        'unique_ok': verify_uniqueness(sentences, opt_sets, meta_index, meta_opts, rulebook),
        'difficulty_score': compute_difficulty(sentences, rulebook),
    }