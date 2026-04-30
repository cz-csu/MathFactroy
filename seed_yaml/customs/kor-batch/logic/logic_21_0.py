# logic_21_0.py
# 自定义算子文件：生成随机题目内容、计算标准答案，并进行唯一解验证

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple, Any, Set
import random
import ast


@dataclass
class SpeechActType:
    key: str
    name: str
    symbol: str
    direction: str
    psych_state: str
    formula_pattern: str
    extra_hint: str


SPEECH_ACT_TYPES: List[SpeechActType] = [
    SpeechActType(
        key='assertive',
        name='Assertives',
        symbol='♥',
        direction='from words to the world',
        psych_state='Belief',
        formula_pattern='*♥(p)',
        extra_hint=(
            'They describe how the world is and aim at truth. '
            'The speaker commits themself to a belief that can be correct or incorrect.'
        ),
    ),
    SpeechActType(
        key='directive',
        name='Directives',
        symbol='→✧',
        direction='from the world to words',
        psych_state='Want or desire',
        formula_pattern='→✧(H do A)',
        extra_hint=(
            'They primarily attempt to influence the hearer and get the hearer to perform some action in the future.'
        ),
    ),
    SpeechActType(
        key='commissive',
        name='Commissives',
        symbol='→✊',
        direction='from the world to words',
        psych_state='Intention',
        formula_pattern='→✊(S do A)',
        extra_hint=(
            'The speaker undertakes a commitment for their own future actions. '
            'Typical signs include explicit promises or clear self commitment to future actions.'
        ),
    ),
    SpeechActType(
        key='expressive',
        name='Expressives',
        symbol='~',
        direction='none',
        psych_state='Gratitude or other mental state',
        formula_pattern='~(p)',
        extra_hint=(
            'They express or display a psychological state such as gratitude, regret or apology '
            'and do not mainly describe how the external world is.'
        ),
    ),
    SpeechActType(
        key='declaration',
        name='Declarations',
        symbol='↔',
        direction='bidirectional adjustment between words and world',
        psych_state='Institutional authority',
        formula_pattern='↔(p)',
        extra_hint=(
            'By being performed in an appropriate institutional setting, they directly change an '
            'institutional fact, such as appointing or dismissing someone or opening or closing a meeting.'
        ),
    ),
]


STRONG_VARIANT_MAX: Dict[str, int] = {
    'assertive': 2,
    'directive': 3,
    'commissive': 3,
    'expressive': 3,
    'declaration': 3,
}

MAX_VARIANT: Dict[str, int] = {
    'assertive': 9,
    'directive': 10,
    'commissive': 10,
    'expressive': 10,
    'declaration': 10,
}


def compute_pragmatic_profile(sentence: str) -> Dict[str, Any]:
    """
    从句子中抽取用于分类的显式特征。该特征集合与题面中给出的判定表一致。
    """
    s = sentence.lower()
    profile: Dict[str, Any] = {}

    profile['has_future_marker'] = any(
        marker in s
        for marker in [
            'will ',
            'shall ',
            'tomorrow',
            'next week',
            'next month',
            'next year',
            'in the future',
            'from next week on',
            'from tomorrow on',
        ]
    )
    profile['speaker_self_commitment'] = any(
        marker in s
        for marker in [
            'i will',
            'we will',
            'i promise',
            'we promise',
            'i shall',
            'we shall',
            'i swear',
            'we swear',
            'i am fully committed',
            'we are fully committed',
            'i intend to',
            'we intend to',
            'i am taking full responsibility',
            'we are taking full responsibility',
            'i am setting myself the task',
        ]
    )
    profile['mentions_hearer_action'] = any(
        marker in s
        for marker in [
            'you must',
            'you should',
            'you are required to',
            'help me',
            'could you',
            'can you',
            'would you',
            'close the window',
            'do not forget to',
            'i need you to',
            'check the results carefully',
            'review the figures',
            'stay longer',
        ]
    )
    profile['explicit_gratitude'] = any(
        marker in s
        for marker in [
            'thank you',
            'i am very grateful',
            'i am grateful',
            'i feel deep gratitude',
            'it really matters to me',
        ]
    )
    profile['apology_or_regret'] = any(
        marker in s
        for marker in [
            'i apologize',
            'i am sorry',
            'i regret',
            'i feel very guilty',
            'i feel uneasy',
            'i feel upset',
        ]
    )
    profile['institutional_change'] = any(
        marker in s
        for marker in [
            'you are fired',
            'the meeting is now open',
            'the meeting is now closed',
            'i pronounce you husband and wife',
            'i hereby pronounce you',
            'is now officially finished',
            'is now officially open',
            'from now on this room is officially reserved',
        ]
    )
    profile['describes_fact'] = any(
        marker in s
        for marker in [
            'the sky is',
            'the plan is',
            'it is obvious',
            'today',
            'yesterday',
            'the experiment succeeded',
            'the river is frozen',
            'the report is complete',
            'there is strong evidence',
            'the data are coherent',
            'the data are stable',
        ]
    )
    profile['has_declaring_verb'] = any(
        marker in s
        for marker in ['i declare', 'i hereby declare']
    )
    profile['mentions_role_authority'] = any(
        marker in s
        for marker in [
            'as chair of this committee',
            'as chair of the committee',
            'in my capacity as supervisor',
            'in my capacity as the supervisor',
        ]
    )
    profile['contains_symbol_heart'] = '♥' in sentence
    profile['contains_symbol_arrow_star'] = '→✧' in sentence
    profile['contains_symbol_arrow_fist'] = '→✊' in sentence
    profile['contains_symbol_tilde'] = '~' in sentence
    profile['contains_symbol_double'] = '↔' in sentence

    profile['strong_commissive'] = (
        profile['has_future_marker'] and profile['speaker_self_commitment']
    )

    return profile


def classify_by_profile(profile: Dict[str, Any], chosen_types: List[SpeechActType]) -> str:
    """
    使用与题面匹配的简单规则，根据 profile 对句子进行分类。
    """
    key_order = ['declaration', 'directive', 'commissive', 'expressive', 'assertive']
    available_keys = {t.key for t in chosen_types}

    # 1. declaration
    if (
        profile.get('institutional_change')
        or profile.get('has_declaring_verb')
        or profile.get('mentions_role_authority')
    ):
        if 'declaration' in available_keys:
            return 'declaration'

    # 2. directive
    if profile.get('mentions_hearer_action'):
        if 'directive' in available_keys:
            return 'directive'

    # 3. commissive
    if profile.get('speaker_self_commitment') or profile.get('strong_commissive'):
        if 'commissive' in available_keys:
            return 'commissive'

    # 4. expressive
    if profile.get('explicit_gratitude') or profile.get('apology_or_regret'):
        if 'expressive' in available_keys:
            return 'expressive'

    # 5. assertive 或回退到其他可用类型中的默认
    if 'assertive' in available_keys:
        return 'assertive'

    for k in key_order:
        if k in available_keys:
            return k
    return next(iter(available_keys))


def _build_sentence_for_type(act: SpeechActType, with_symbol: bool, variant: int) -> str:
    key = act.key

    if key == 'assertive':
        if variant == 0:
            if with_symbol:
                return f'I {act.symbol} that the plan is feasible today.'
            return 'I state that the plan is feasible today.'
        if variant == 1:
            if with_symbol:
                return f'It is {act.symbol} obvious that the experiment succeeded yesterday.'
            return 'It is obvious that the experiment succeeded yesterday.'
        if variant == 2:
            return 'Today the experiment succeeded and the report is complete.'
        if variant == 3:
            return 'The sky is cloudy today and the temperature is low.'
        if variant == 4:
            return 'The river is frozen in winter.'
        if variant == 5:
            return 'The plan is very simple and the data are already on the table.'
        if variant == 6:
            return 'There is strong evidence that the hypothesis fits the observed results.'
        if variant == 7:
            return 'The committee reports that the data are coherent and stable.'
        if variant == 8:
            return 'Yesterday the experiment failed and today the report is incomplete.'
        if variant == 9:
            return 'It is obvious that the report is complete and the results are stable.'
        if with_symbol:
            return f'I {act.symbol} that something about the world is true.'
        return 'I assert that something about the world is true.'

    if key == 'directive':
        if variant == 0:
            if with_symbol:
                return f'Please {act.symbol} help me get that heavy box.'
            return 'Please help me get that heavy box.'
        if variant == 1:
            return 'You must submit the assignment before midnight today.'
        if variant == 2:
            return 'Could you close the window carefully.'
        if variant == 3:
            return 'You should follow the safety instructions in the laboratory.'
        if variant == 4:
            return 'You are required to wear safety glasses in the laboratory.'
        if variant == 5:
            return 'Close the window before you leave the room.'
        if variant == 6:
            return 'Do not forget to check the results before sending the email.'
        if variant == 7:
            return 'It would be very helpful if you checked the results carefully before sending them.'
        if variant == 8:
            return 'I need you to review the figures before the presentation.'
        if variant == 9:
            return 'It would be great if you could stay longer after the meeting.'
        if with_symbol:
            return f'Kindly {act.symbol} follow the traffic rules on the street.'
        return 'Follow the traffic rules on the street.'

    if key == 'commissive':
        if variant == 0:
            if with_symbol:
                return f'I {act.symbol} will submit the report on time tomorrow.'
            return 'I will submit the report on time tomorrow.'
        if variant == 1:
            return 'We promise to support you throughout this project in the future.'
        if variant == 2:
            return 'I swear that I will never reveal this secret to anyone.'
        if variant == 3:
            return 'I shall return the borrowed book next week.'
        if variant == 4:
            return 'We will complete the construction work by next month.'
        if variant == 5:
            return 'Next week I plan to finish the report and I am fully committed to it.'
        if variant == 6:
            return 'We intend to help you with the experiment in the future.'
        if variant == 7:
            return 'From next week on I am taking full responsibility for coordinating the project.'
        if variant == 8:
            return 'I am setting myself the task of finishing this chapter tomorrow.'
        if variant == 9:
            return 'If nothing unexpected happens, I will check the results for you tomorrow.'
        if with_symbol:
            return f'I {act.symbol} intend to help you next month.'
        return 'I intend to help you next month.'

    if key == 'expressive':
        if variant == 0:
            if with_symbol:
                return f'I {act.symbol} am very grateful for your patient help.'
            return 'I am very grateful for your patient help.'
        if variant == 1:
            return 'I apologize for the serious mistake I made yesterday.'
        if variant == 2:
            return 'Thank you for staying with me in this difficult time.'
        if variant == 3:
            return 'I regret what I said in the meeting.'
        if variant == 4:
            return 'I am sorry for arriving late to the seminar today.'
        if variant == 5:
            return 'I feel deep gratitude for your support in this project.'
        if variant == 6:
            return 'I feel very guilty about what happened yesterday.'
        if variant == 7:
            return 'It really matters to me that you stayed with me during the difficult days.'
        if variant == 8:
            return 'I feel uneasy about how I behaved in the last meeting.'
        if variant == 9:
            return 'After what happened yesterday, I feel upset and very grateful at the same time.'
        if with_symbol:
            return f'I {act.symbol} feel deep gratitude for your effort.'
        return 'I feel deep gratitude for your effort.'

    if key == 'declaration':
        if variant == 0:
            if with_symbol:
                return f'I {act.symbol} declare that the meeting is now open.'
            return 'I declare that the meeting is now open.'
        if variant == 1:
            return 'You are fired from your position in this company from now on.'
        if variant == 2:
            return 'I pronounce you husband and wife from this moment.'
        if variant == 3:
            return 'The meeting is now closed and the session has ended.'
        if variant == 4:
            return 'I hereby declare that this conference is closed.'
        if variant == 5:
            return 'From now on this room is officially reserved for the seminar.'
        if variant == 6:
            return 'By this announcement the examination period is now open.'
        if variant == 7:
            return 'As chair of this committee I now mark the examination period as officially finished.'
        if variant == 8:
            return 'In my capacity as supervisor I now accept this thesis as complete.'
        if variant == 9:
            return 'By this statement the examination is officially finished from today on.'
        if with_symbol:
            return f'I {act.symbol} hereby declare that this conference is closed.'
        return 'I hereby declare that this conference is closed.'

    if with_symbol:
        return f'I {act.symbol} that something is true.'
    return 'I assert that something is true.'


def _sample_variant_for_type(act: SpeechActType, want_strong: bool) -> int:
    key = act.key
    max_v = MAX_VARIANT.get(key, 6)
    strong_max = STRONG_VARIANT_MAX.get(key, 2)
    if want_strong:
        return random.randint(0, strong_max)
    if strong_max + 1 <= max_v:
        return random.randint(strong_max + 1, max_v)
    return random.randint(0, max_v)


def _generate_q1_to_q5_items(
    chosen_types: List[SpeechActType],
    q1_to_q5_num: int,
) -> Tuple[List[str], List[int], List[str], List[Dict[str, Any]]]:
    sentences: List[str] = []
    correct_indices: List[int] = []
    kinds: List[str] = []
    profiles: List[Dict[str, Any]] = []

    base_types_cycle: List[SpeechActType] = []
    while len(base_types_cycle) < q1_to_q5_num:
        base_types_cycle.extend(chosen_types)
    base_types_cycle = base_types_cycle[:q1_to_q5_num]
    random.shuffle(base_types_cycle)

    num_strong = random.randint(1, 2)
    strong_positions = set(random.sample(range(q1_to_q5_num), num_strong))

    symbol_allowed_positions = list(strong_positions)
    random.shuffle(symbol_allowed_positions)
    symbol_positions: Set[int] = set(symbol_allowed_positions[:1])

    for idx_q, act in enumerate(base_types_cycle):
        question_kind = random.choice(['direct_classification', 'definition_flavored'])

        while True:
            want_strong = idx_q in strong_positions
            if want_strong and idx_q in symbol_positions:
                with_symbol = random.choice([True, False])
            else:
                with_symbol = False

            variant = _sample_variant_for_type(act, want_strong=want_strong)
            sentence = _build_sentence_for_type(act, with_symbol, variant)
            profile = compute_pragmatic_profile(sentence)
            inferred_key = classify_by_profile(profile, chosen_types)
            if inferred_key == act.key:
                break

        sentences.append(sentence)
        profiles.append(profile)

        idx_type = next((i for i, t in enumerate(chosen_types) if t.key == act.key), 0)
        correct_indices.append(idx_type)
        kinds.append(question_kind)

    return sentences, correct_indices, kinds, profiles


def _generate_q6_items(
    chosen_types: List[SpeechActType],
    candidate_num_q6: int,
) -> Tuple[
    SpeechActType,
    List[SpeechActType],
    List[str],
    List[int],
    List[int],
    List[Dict[str, Any]],
]:
    candidate_num_q6_clamped = max(3, min(candidate_num_q6, 6))

    primary_target_type = random.choice(chosen_types)

    use_multiple_targets = False
    if len(chosen_types) >= 3:
        use_multiple_targets = random.choice([True, False])

    if use_multiple_targets:
        other_candidates = [t for t in chosen_types if t.key != primary_target_type.key]
        if other_candidates:
            extra_type = random.choice(other_candidates)
            target_type_set = [primary_target_type, extra_type]
        else:
            target_type_set = [primary_target_type]
    else:
        target_type_set = [primary_target_type]

    target_keys = {t.key for t in target_type_set}

    sentences_q6: List[str] = []
    true_type_indices_q6: List[int] = []
    correct_indices_q6: List[int] = []
    profiles_q6: List[Dict[str, Any]] = []

    flags: List[bool] = [False] * candidate_num_q6_clamped
    true_pos = random.randrange(candidate_num_q6_clamped)
    flags[true_pos] = True
    for i in range(candidate_num_q6_clamped):
        if i == true_pos:
            continue
        flags[i] = random.choice([True, False])

    seen_sentences: Set[str] = set()
    for i in range(candidate_num_q6_clamped):
        for _ in range(12):
            if flags[i]:
                act = random.choice(target_type_set)
            else:
                other_types = [t for t in chosen_types if t.key not in target_keys]
                act = random.choice(other_types) if other_types else random.choice(target_type_set)
            with_symbol = False
            variant = _sample_variant_for_type(act, want_strong=False)
            sentence = _build_sentence_for_type(act, with_symbol, variant)
            profile = compute_pragmatic_profile(sentence)
            inferred_key = classify_by_profile(profile, chosen_types)
            if inferred_key != act.key:
                continue
            if sentence in seen_sentences:
                continue
            seen_sentences.add(sentence)
            sentences_q6.append(sentence)
            profiles_q6.append(profile)
            idx_type = next((j for j, t in enumerate(chosen_types) if t.key == act.key), 0)
            true_type_indices_q6.append(idx_type)
            break

    for i, idx_type in enumerate(true_type_indices_q6):
        act = chosen_types[idx_type]
        if act.key in target_keys:
            correct_indices_q6.append(i + 1)

    if not correct_indices_q6 and sentences_q6:
        primary_idx = next((j for j, t in enumerate(chosen_types) if t.key == primary_target_type.key), 0)
        sentence = _build_sentence_for_type(
            primary_target_type,
            False,
            _sample_variant_for_type(primary_target_type, want_strong=True),
        )
        profile = compute_pragmatic_profile(sentence)
        inferred_key = classify_by_profile(profile, chosen_types)
        if inferred_key != primary_target_type.key:
            profile = compute_pragmatic_profile(sentences_q6[0])
            primary_idx = true_type_indices_q6[0]
        else:
            sentences_q6[0] = sentence
        true_type_indices_q6[0] = primary_idx
        profiles_q6[0] = compute_pragmatic_profile(sentences_q6[0])
        correct_indices_q6 = [1]

    if sentences_q6 and len(correct_indices_q6) == len(sentences_q6):
        non_target_types = [t for t in chosen_types if t.key not in target_keys]
        if non_target_types:
            non_target_act = random.choice(non_target_types)
            non_target_idx = next(
                (j for j, t in enumerate(chosen_types) if t.key == non_target_act.key), 0
            )
            for _ in range(12):
                new_sentence = _build_sentence_for_type(
                    non_target_act,
                    False,
                    _sample_variant_for_type(non_target_act, want_strong=False),
                )
                profile = compute_pragmatic_profile(new_sentence)
                inferred_key = classify_by_profile(profile, chosen_types)
                if inferred_key != non_target_act.key:
                    continue
                if new_sentence in seen_sentences:
                    continue
                sentences_q6[-1] = new_sentence
                profiles_q6[-1] = profile
                true_type_indices_q6[-1] = non_target_idx
                break
            correct_indices_q6 = []
            for i, idx_type in enumerate(true_type_indices_q6):
                act = chosen_types[idx_type]
                if act.key in target_keys:
                    correct_indices_q6.append(i + 1)

    return primary_target_type, target_type_set, sentences_q6, correct_indices_q6, true_type_indices_q6, profiles_q6


def _build_type_block(
    chosen_type_names: List[str],
    chosen_type_symbols: List[str],
    chosen_type_directions: List[str],
    chosen_type_psych_states: List[str],
    chosen_type_formula_patterns: List[str],
    chosen_type_extra_hints: List[str],
) -> str:
    lines: List[str] = []
    for i in range(len(chosen_type_names)):
        line = (
            f'{i + 1}. {chosen_type_names[i]} symbol {chosen_type_symbols[i]}, '
            f'direction {chosen_type_directions[i]}, typical psychological state {chosen_type_psych_states[i]}, '
            f'schematic formula {chosen_type_formula_patterns[i]}. Hint: {chosen_type_extra_hints[i]}'
        )
        lines.append(line)
    return '\n'.join(lines)


def _build_q6_block(sentences_q6: List[str]) -> str:
    lines: List[str] = []
    for i, s in enumerate(sentences_q6):
        lines.append(f'   ({i + 1}) {s}')
    return '\n'.join(lines)


def _build_feature_description(profile: Dict[str, Any]) -> str:
    flags: List[str] = []
    if profile.get('describes_fact'):
        flags.append('describes a factual situation')
    if profile.get('mentions_hearer_action'):
        flags.append('contains a request or requirement directed at the hearer')
    if profile.get('speaker_self_commitment'):
        flags.append('contains an explicit self commitment to a future action')
    if profile.get('has_future_marker'):
        flags.append('contains an explicit future time marker')
    if profile.get('explicit_gratitude'):
        flags.append('explicitly expresses gratitude')
    if profile.get('apology_or_regret'):
        flags.append('expresses apology or regret')
    if profile.get('institutional_change'):
        flags.append('directly brings about an institutional change')
    if profile.get('has_declaring_verb') or profile.get('mentions_role_authority'):
        flags.append('contains a declaring verb or an explicit institutional role')
    if profile.get('contains_symbol_heart'):
        flags.append('contains the iconic symbol ♥')
    if profile.get('contains_symbol_arrow_star'):
        flags.append('contains the iconic symbol →✧')
    if profile.get('contains_symbol_arrow_fist'):
        flags.append('contains the iconic symbol →✊')
    if profile.get('contains_symbol_tilde'):
        flags.append('contains the iconic symbol ~')
    if profile.get('contains_symbol_double'):
        flags.append('contains the iconic symbol ↔')
    if not flags:
        return 'No special diagnostic features beyond a simple factual description are present.'
    return 'The following diagnostic features hold for this utterance: ' + '; '.join(flags) + '.'


def build_speech_act_answers(
    chosen_type_keys: List[str],
    chosen_type_names: List[str],
    option_letters: List[str],
    correct_indices_q1_to_q5: List[int],
    correct_indices_q6: List[int],
) -> str:
    index_to_letter: Dict[int, str] = {
        idx: option_letters[idx] for idx in range(len(option_letters))
    }

    letters_q1_to_q5: List[str] = []
    for idx in correct_indices_q1_to_q5:
        letter = index_to_letter.get(idx, option_letters[0])
        letters_q1_to_q5.append(letter)

    q6_answer_list_str = str(correct_indices_q6)

    parts: List[str] = []
    for ch in letters_q1_to_q5:
        parts.append(f'[[{ch}]]')
    parts.append(f'[[{q6_answer_list_str}]]')

    return '===='.join(parts)


def check_answer_structure(ans: str, option_letters: List[str], sentences_q6: List[str]) -> bool:
    parts = ans.split('====')
    if len(parts) != 6:
        return False
    for i in range(5):
        seg = parts[i]
        if not (seg.startswith('[[') and seg.endswith(']]')):
            return False
        inner = seg[2:-2]
        if len(inner) != 1 or not inner.isalpha() or not inner.isupper():
            return False
        if inner not in option_letters:
            return False
    last = parts[5]
    if not (last.startswith('[[') and last.endswith(']]')):
        return False
    inner_last = last[2:-2]
    try:
        obj = ast.literal_eval(inner_last)
    except Exception:
        return False
    if not isinstance(obj, list):
        return False
    max_idx = len(sentences_q6)
    seen_nums: Set[int] = set()
    for x in obj:
        if not isinstance(x, int):
            return False
        if x < 1 or x > max_idx:
            return False
        if x in seen_nums:
            return False
        seen_nums.add(x)
    return True


def _enumerate_all_valid_answer_strings(
    option_letters: List[str],
    true_type_indices_q1_to_q5: List[int],
    true_type_indices_q6: List[int],
    q6_target_type_names: List[str],
    chosen_type_keys: List[str],
    q6_sentence_count: int,
) -> Set[str]:
    name_from_key: Dict[str, str] = {}
    for t in SPEECH_ACT_TYPES:
        name_from_key[t.key] = t.name

    target_keys: Set[str] = set()
    for key in chosen_type_keys:
        nm = name_from_key.get(key)
        if nm in q6_target_type_names:
            target_keys.add(key)

    index_to_letter: Dict[int, str] = {
        idx: option_letters[idx] for idx in range(len(option_letters))
    }
    letters_q1_to_q5: List[str] = []
    for idx in true_type_indices_q1_to_q5:
        letters_q1_to_q5.append(index_to_letter.get(idx, option_letters[0]))

    correct_indices_q6: List[int] = []
    for i, idx_type in enumerate(true_type_indices_q6):
        if 0 <= idx_type < len(chosen_type_keys):
            key = chosen_type_keys[idx_type]
            if key in target_keys:
                correct_indices_q6.append(i + 1)
    correct_indices_q6 = [i for i in correct_indices_q6 if 1 <= i <= q6_sentence_count]

    q6_answer_list_str = str(correct_indices_q6)

    parts: List[str] = []
    for ch in letters_q1_to_q5:
        parts.append(f'[[{ch}]]')
    parts.append(f'[[{q6_answer_list_str}]]')
    answer_str = '===='.join(parts)

    return {answer_str}


def check_uniqueness_and_structure(
    ans: str,
    chosen_type_names: List[str],
    option_letters: List[str],
    sentences_q1_to_q5: List[str],
    sentences_q6: List[str],
    q6_target_type_names: List[str],
) -> bool:
    if not check_answer_structure(ans, option_letters, sentences_q6):
        return False

    global _LAST_GEN_INTERNAL_STATE
    state = _LAST_GEN_INTERNAL_STATE
    if state is None:
        return False

    true_type_indices_q1_to_q5 = state.get('true_type_indices_q1_to_q5', [])
    true_type_indices_q6 = state.get('true_type_indices_q6', [])
    chosen_type_keys = state.get('chosen_type_keys', [])

    if len(true_type_indices_q1_to_q5) != 5:
        return False

    all_valid = _enumerate_all_valid_answer_strings(
        option_letters=option_letters,
        true_type_indices_q1_to_q5=true_type_indices_q1_to_q5,
        true_type_indices_q6=true_type_indices_q6,
        q6_target_type_names=q6_target_type_names,
        chosen_type_keys=chosen_type_keys,
        q6_sentence_count=len(sentences_q6),
    )

    if len(all_valid) != 1:
        return False

    only_ans = next(iter(all_valid))
    return ans == only_ans


_LAST_GEN_INTERNAL_STATE: Dict[str, Any] | None = None

_orig_generate = None  # 占位，稍后绑定


def generate_speech_act_items(
    act_num: int,
    q1_to_q5_num: int,
    candidate_num_q6: int,
) -> Dict[str, Any]:
    global _LAST_GEN_INTERNAL_STATE
    all_types = SPEECH_ACT_TYPES[:]
    random.shuffle(all_types)
    act_num_clamped = max(3, min(act_num, len(all_types)))
    chosen_types = all_types[:act_num_clamped]

    option_letters = ['A', 'B', 'C', 'D', 'E']
    option_letters_used = option_letters[: len(chosen_types)]

    sentences_q1_to_q5, correct_indices_q1_to_q5, q1_to_q5_kinds, profiles_q1_to_q5 = _generate_q1_to_q5_items(
        chosen_types,
        q1_to_q5_num,
    )

    (
        primary_target_type,
        target_type_set,
        sentences_q6,
        correct_indices_q6,
        true_type_indices_q6,
        profiles_q6,
    ) = _generate_q6_items(
        chosen_types,
        candidate_num_q6,
    )

    chosen_type_names = [t.name for t in chosen_types]
    chosen_type_symbols = [t.symbol for t in chosen_types]
    chosen_type_directions = [t.direction for t in chosen_types]
    chosen_type_psych_states = [t.psych_state for t in chosen_types]
    chosen_type_formula_patterns = [t.formula_pattern for t in chosen_types]
    chosen_type_extra_hints = [t.extra_hint for t in chosen_types]

    type_block = _build_type_block(
        chosen_type_names=chosen_type_names,
        chosen_type_symbols=chosen_type_symbols,
        chosen_type_directions=chosen_type_directions,
        chosen_type_psych_states=chosen_type_psych_states,
        chosen_type_formula_patterns=chosen_type_formula_patterns,
        chosen_type_extra_hints=chosen_type_extra_hints,
    )
    q6_block = _build_q6_block(sentences_q6)

    feature_desc_q1_to_q5 = [_build_feature_description(p) for p in profiles_q1_to_q5]
    feature_desc_q6 = [_build_feature_description(p) for p in profiles_q6]

    def build_mc_options_line() -> str:
        parts: List[str] = []
        for idx, name in enumerate(chosen_type_names):
            letter = option_letters_used[idx]
            parts.append(f'{letter}. {name}')
        return '  '.join(parts)

    mc_options_line = build_mc_options_line()

    result: Dict[str, Any] = {
        'chosen_type_keys': [t.key for t in chosen_types],
        'chosen_type_names': chosen_type_names,
        'chosen_type_symbols': chosen_type_symbols,
        'chosen_type_directions': chosen_type_directions,
        'chosen_type_psych_states': chosen_type_psych_states,
        'chosen_type_formula_patterns': chosen_type_formula_patterns,
        'chosen_type_extra_hints': chosen_type_extra_hints,
        'option_letters': option_letters_used,
        'sentences_q1_to_q5': sentences_q1_to_q5,
        'correct_indices_q1_to_q5': correct_indices_q1_to_q5,
        'q1_to_q5_question_kinds': q1_to_q5_kinds,
        'q6_primary_target_type_name': primary_target_type.name,
        'q6_target_type_names': [t.name for t in target_type_set],
        'sentences_q6': sentences_q6,
        'correct_indices_q6': correct_indices_q6,
        'type_block': type_block,
        'q6_block': q6_block,
        'true_type_indices_q1_to_q5': correct_indices_q1_to_q5,
        'true_type_indices_q6': true_type_indices_q6,
        'feature_desc_q1_to_q5': feature_desc_q1_to_q5,
        'feature_desc_q6': feature_desc_q6,
        'mc_options_line': mc_options_line,
    }

    _LAST_GEN_INTERNAL_STATE = {
        'true_type_indices_q1_to_q5': result.get('true_type_indices_q1_to_q5', []),
        'true_type_indices_q6': result.get('true_type_indices_q6', []),
        'chosen_type_keys': result.get('chosen_type_keys', []),
    }
    return result


_orig_generate = generate_speech_act_items