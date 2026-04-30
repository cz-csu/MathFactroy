# logic_8_5.py
import random
import re

# -----------------------------
# 基础词库（尽量使用规则复数）
# -----------------------------
NOUNS = [
    'plant', 'animal', 'organism', 'reptile', 'mammal', 'bird', 'fish', 'insect',
    'tree', 'flower', 'engineer', 'doctor', 'student', 'musician', 'writer',
    'city', 'country', 'vehicle', 'machine', 'tool', 'structure', 'material',
    'metal', 'mineral', 'rock', 'computer', 'device', 'system', 'robot',
    'molecule', 'compound', 'chemical', 'teacher', 'scientist', 'artist',
    'farmer', 'driver', 'sailor', 'worker', 'manager', 'researcher'
]

ADJECTIVES = [
    'aquatic', 'desert', 'tropical', 'domestic', 'wild', 'venomous', 'large', 'small',
    'ancient', 'modern', 'electric', 'mechanical', 'wooden', 'metallic',
    'urban', 'rural', 'flying', 'marine', 'freshwater', 'smart', 'diligent',
    'skilled', 'novice', 'cold', 'warm', 'soft', 'hard', 'synthetic', 'natural',
    'fragile', 'robust', 'lightweight', 'heavy', 'polar', 'temperate'
]

TAIL_NOTES = [
    'per field survey', 'by local records', 'per expert review', 'as commonly reported',
    'in routine observation', 'by comparative study', 'under standard condition'
]

# -----------------------------
# 工具函数
# -----------------------------
def _pluralize(noun: str) -> str:
    """简单规则复数化。"""
    noun = noun.strip().lower()
    if noun.endswith(('s', 'x', 'ch', 'sh')):
        return noun + 'es'
    if noun.endswith('y') and len(noun) > 1 and noun[-2] not in 'aeiou':
        return noun[:-1] + 'ies'
    return noun + 's'

def _gen_noun_phrase() -> str:
    """生成形容词+名词的复数短语，形容词数量1~2随机。"""
    noun = random.choice(NOUNS)
    k = random.choice([1, 2])
    adjs = random.sample(ADJECTIVES, k)
    return '{} {}'.format(' '.join(adjs), _pluralize(noun))

def gen_subject_phrase() -> str:
    """生成主项短语（复数）。"""
    return _gen_noun_phrase()

def gen_predicate_phrase(subject_phrase: str = '') -> str:
    """生成谓项短语（复数），确保与主项不同。"""
    for _ in range(100):
        p = _gen_noun_phrase()
        if subject_phrase.strip().lower() != p.strip().lower():
            return p
    return _gen_noun_phrase() + ' group'

def gen_quantifier() -> str:
    """随机量词：all/no/some/some not（I/O/A/E）"""
    return random.choice(['all', 'no', 'some', 'some not'])

def gen_copula(quantifier: str, subject_phrase: str) -> str:
    """根据语法选择系词，主要返回are，少量样本返回is以增加变体。"""
    return 'is' if random.random() < 0.15 else 'are'

def _maybe_tail_note() -> str:
    """生成可选尾注括号字符串或空串。"""
    if random.random() < 0.35:
        return ' ({})'.format(random.choice(TAIL_NOTES))
    return ''

def make_sentence_text(quantifier: str, subject_phrase: str, copula: str, predicate_phrase: str) -> str:
    """
    构造范畴命题句子文本（不加句号）。
    - 量词变体：all the S, some S, some of the S, some S are not P 等
    - 尾注噪声：句末可带括号附注
    - 系词：are 或 is 随机
    """
    q = quantifier.strip().lower()
    s = subject_phrase.strip().lower()
    c = copula.strip().lower()
    p = predicate_phrase.strip().lower()

    # 量词后的限定词或短语变体
    subj_variant = s
    if q in ['all', 'some', 'some not']:
        use_the = (random.random() < 0.5)
        use_of_the = (q.startswith('some') and random.random() < 0.5)
        if use_of_the:
            subj_variant = s
            prefix = 'some of the '
            if q == 'some not':
                sent = '{}{} {} not {}'.format(prefix, s, c, p)
            else:
                sent = '{}{} {} {}'.format(prefix, s, c, p)
            return sent + _maybe_tail_note()
        if use_the:
            subj_variant = 'the ' + s

    if q == 'no':
        base = 'no {} {} {}'.format(s, c, p)
    elif q == 'all':
        base = 'all {} {} {}'.format(subj_variant, c, p)
    elif q == 'some':
        base = 'some {} {} {}'.format(subj_variant, c, p)
    elif q == 'some not':
        base = 'some {} {} not {}'.format(subj_variant, c, p)
    else:
        base = 'some {} {} {}'.format(subj_variant, c, p)

    return base + _maybe_tail_note()

def make_choices_text(quantifier: str, subject_phrase: str, copula: str, predicate_phrase: str) -> str:
    """随机排列四要素并生成选项文本 A./B./C./D. 格式。"""
    items = [('Q', quantifier.strip().lower()),
             ('S', subject_phrase.strip().lower()),
             ('C', copula.strip().lower()),
             ('P', predicate_phrase.strip().lower())]
    random.shuffle(items)
    letters = ['A', 'B', 'C', 'D']
    parts = []
    for i, (_, phrase) in enumerate(items):
        parts.append(f'{letters[i]}.{phrase}')
    return ' '.join(parts)

def count_tokens(sentence_text: str) -> int:
    """粗略词数统计（按空格分词）。"""
    return len(sentence_text.strip().split())

# -----------------------------
# 解析与唯一性校验
# -----------------------------
def _strip_tail_parenthesis(s: str) -> str:
    """去掉句末括号尾注。"""
    return re.sub(r'\s*\([^)]*\)\s*$', '', s.strip())

def _parse_core(sentence_text: str):
    """
    解析句子为 (Q, S, C, P)，全部小写且规范化：
    - 支持 are 或 is
    - 支持 all the / some of the / some the 前缀剥离
    - 对 some not，去除 not 后提取纯 P
    - 去除句末括号尾注
    """
    s = _strip_tail_parenthesis(sentence_text).strip().lower()

    # 寻找系词位置（最早出现的 are/is）
    copulas = [' are ', ' is ']
    copula_word = None
    cop_pos = -1
    first_pos = len(s) + 10
    for c in copulas:
        idx = s.find(c)
        if idx != -1 and idx < first_pos:
            first_pos = idx
            copula_word = c.strip()
            cop_pos = idx
    if copula_word is None or cop_pos < 0:
        raise ValueError('Copula not found')

    # 量词识别（句首）
    q_word = None
    if s.startswith('no '):
        q_word = 'no'
        q_prefix_len = len('no ')
    elif s.startswith('all '):
        q_word = 'all'
        q_prefix_len = len('all ')
    elif s.startswith('some '):
        q_word = 'some'
        q_prefix_len = len('some ')
    else:
        raise ValueError('Quantifier not found')

    # 主项：q_prefix 到 cop_pos
    subject_raw = s[q_prefix_len:cop_pos].strip()
    # 主项前置限定词剥离：the 或 of the
    if subject_raw.startswith('of the '):
        subject_raw = subject_raw[len('of the '):].strip()
    elif subject_raw.startswith('the '):
        subject_raw = subject_raw[len('the '):].strip()

    # 谓项：在系词后，若为 some not 则去除 not
    after_cop = s[cop_pos + len(copula_word) + 1:].strip()
    if q_word == 'some':
        not_pos = after_cop.find('not ')
        if not_pos == 0:
            q_word = 'some not'
            predicate_raw = after_cop[len('not '):].strip()
        else:
            predicate_raw = after_cop
    elif q_word in ['all', 'no']:
        predicate_raw = after_cop
    else:
        predicate_raw = after_cop

    if not subject_raw or not predicate_raw:
        raise ValueError('S or P empty')

    return q_word, subject_raw, copula_word, predicate_raw

def identify_spcq(sentence_text: str, choices_text: str) -> str:
    """
    解析SPCQ并返回[[S];[P];[C];[Q]]固定格式。
    - 支持：no/all/some/some not，以及are/is
    - 对 some not，Q 识别为 some not，P 识别为纯谓项（不含 not）
    - 容忍 all the、some of the 变体与句末括号尾注
    - 唯一性校验：四个字母互异且一一对应
    """
    q_word, subject_phrase, copula_word, predicate_phrase = _parse_core(sentence_text)

    # 解析选项：letter -> phrase
    pattern = r'([A-D])\.\s*([A-Za-z ]+?)(?=\s+[A-D]\.|$)'
    pairs = re.findall(pattern, choices_text)
    if len(pairs) != 4:
        raise ValueError('Choices parsing failed or count != 4.')
    letter_to_phrase = {letter: phrase.strip().lower() for letter, phrase in pairs}
    phrase_to_letter = {phrase: letter for letter, phrase in letter_to_phrase.items()}

    # 与选项映射
    try:
        L_Q = phrase_to_letter[q_word]
        L_C = phrase_to_letter[copula_word]
        L_S = phrase_to_letter[subject_phrase]
        L_P = phrase_to_letter[predicate_phrase]
    except KeyError:
        raise ValueError('Required phrase not found among choices.')

    letters = [L_S, L_P, L_C, L_Q]
    if len(set(letters)) != 4:
        raise ValueError('Non-unique mapping in options.')

    return f'[[{L_S}];[{L_P}];[{L_C}];[{L_Q}]]'

def identify_type_aeio(sentence_text: str) -> str:
    """
    识别范畴命题类型字母：
    A: All S are P
    E: No S are P
    I: Some S are P
    O: Some S are not P
    """
    q_word, _, _, _ = _parse_core(sentence_text)
    if q_word == 'all':
        return 'A'
    if q_word == 'no':
        return 'E'
    if q_word == 'some':
        return 'I'
    if q_word == 'some not':
        return 'O'
    raise ValueError('Unknown type')

def invalid_inference_letter(sentence_text: str) -> str:
    """
    返回无效的立即推理选项字母：
    固定映射：A -> conversion, B -> obversion, C -> contraposition
    规则：
      - obversion：对A E I O均有效
      - conversion：仅对E I有效；对A O无效
      - contraposition：仅对A O有效；对E I无效
    """
    t = identify_type_aeio(sentence_text)
    if t in ('A', 'O'):
        return 'A'  # conversion 无效
    if t in ('E', 'I'):
        return 'C'  # contraposition 无效
    return 'A'

# -----------------------------
# 补集与标准化输出
# -----------------------------
def _complement(phrase: str) -> str:
    """补集操作：若以 non 开头则去除，否则添加 non 前缀。"""
    p = phrase.strip().lower()
    return p[4:].strip() if p.startswith('non ') else 'non ' + p

def _canonical_spcq(q: str, s: str, p: str) -> str:
    """将Q,S,P标准化为固定输出字符串，系词统一为 are。"""
    return f'[[{q}];[{s}];[are];[{p}]]'

def apply_obversion(sentence_text: str) -> str:
    """
    对给定句子执行 obversion 并返回标准化SPCQ字符串：
    A -> E：all S are P  =>  no S are non P
    E -> A：no S are P   =>  all S are non P
    I -> O：some S are P =>  some S are not non P
    O -> I：some S are not P => some S are non P
    """
    t = identify_type_aeio(sentence_text)
    q, s, _, p = _parse_core(sentence_text)
    if t == 'A':
        return _canonical_spcq('no', s, _complement(p))
    if t == 'E':
        return _canonical_spcq('all', s, _complement(p))
    if t == 'I':
        # some S are not non P
        return _canonical_spcq('some not', s, _complement(p))
    if t == 'O':
        # some S are non P
        return _canonical_spcq('some', s, _complement(p))
    raise ValueError('Unknown type in obversion')

def apply_conversion(sentence_text: str) -> str:
    """
    对给定句子执行 conversion 并返回标准化SPCQ字符串或 invalid：
    有效：E -> no P are S，I -> some P are S
    无效：A, O -> invalid
    """
    t = identify_type_aeio(sentence_text)
    q, s, _, p = _parse_core(sentence_text)
    if t == 'E':
        return _canonical_spcq('no', p, s)
    if t == 'I':
        return _canonical_spcq('some', p, s)
    return 'invalid'

def apply_contraposition(sentence_text: str) -> str:
    """
    对给定句子执行 contraposition 并返回标准化SPCQ字符串或 invalid：
    有效：A -> all non P are non S，O -> some non P are not non S
    无效：E, I -> invalid
    """
    t = identify_type_aeio(sentence_text)
    q, s, _, p = _parse_core(sentence_text)
    if t == 'A':
        return _canonical_spcq('all', _complement(p), _complement(s))
    if t == 'O':
        # some non P are not non S
        return _canonical_spcq('some not', _complement(p), _complement(s))
    return 'invalid'

def verify_instance(sentence_text: str, choices_text: str) -> str:
    """
    生成阶段唯一性验证模块：
    - 能成功解析为 Q,S,C,P
    - 四要素能在选项中一一对应且互不相同
    - 返回 ok，否则抛出异常以丢弃实例
    """
    q_word, subject_phrase, copula_word, predicate_phrase = _parse_core(sentence_text)

    # 解析选项并校验唯一映射
    pattern = r'([A-D])\.\s*([A-Za-z ]+?)(?=\s+[A-D]\.|$)'
    pairs = re.findall(pattern, choices_text)
    if len(pairs) != 4:
        raise ValueError('Choices parsing failed or count != 4.')
    letter_to_phrase = {letter: phrase.strip().lower() for letter, phrase in pairs}
    phrase_to_letter = {phrase: letter for letter, phrase in letter_to_phrase.items()}

    needed = [q_word, subject_phrase, copula_word, predicate_phrase]
    for w in needed:
        if w not in phrase_to_letter:
            raise ValueError('A required component is not in choices.')

    Ls = [phrase_to_letter[subject_phrase], phrase_to_letter[predicate_phrase],
          phrase_to_letter[copula_word], phrase_to_letter[q_word]]
    if len(set(Ls)) != 4:
        raise ValueError('Non-unique mapping in options.')

    if subject_phrase == predicate_phrase:
        raise ValueError('S equals P, invalid instance.')

    return 'ok'