# filename: cipher_14_5.py
from typing import Dict, List
import random
import time
import ast

_ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
_ALPHA_SET = set(_ALPHABET)
_COPRIME_TO_26 = [1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25]


def _to_upper_letters_spaces(s: str) -> str:
    if not s:
        return ''
    s = s.upper()
    out = []
    prev_space = False
    for ch in s:
        if ch in _ALPHABET:
            out.append(ch)
            prev_space = False
        elif ch == ' ':
            if not prev_space:
                out.append(' ')
                prev_space = True
        # ignore other chars
    t = ''.join(out).strip()
    return t


def _rand_word(min_len: int, max_len: int) -> str:
    L = random.randint(min_len, max_len)
    return ''.join(random.choices(_ALPHABET, k=L))


def gen_plaintext(min_len: int, max_len: int) -> str:
    """
    生成只包含大写字母和单空格的明文，长度在[min_len, max_len]之间（按总字符计）。
    """
    min_len = max(4, int(min_len))
    max_len = max(min_len + 2, int(max_len))
    words = []
    for _ in range(random.randint(1, 4)):
        words.append(_rand_word(2, 8))
    base = ' '.join(words)
    base = _to_upper_letters_spaces(base)
    while len(base.replace(' ', '')) < min_len:
        extra = _rand_word(2, 8)
        base = (base + ' ' + extra).strip()
        base = _to_upper_letters_spaces(base)
    if len(base) > max_len:
        base = base[:max_len].rstrip()
        base = base.rstrip()
    if not base:
        base = _rand_word(min_len, min_len)
    return base


def _caesar_encrypt(s: str, k: int) -> str:
    k = k % 26
    res = []
    for ch in s:
        if ch in _ALPHA_SET:
            idx = ord(ch) - 65
            res.append(chr((idx + k) % 26 + 65))
        else:
            res.append(ch)
    return ''.join(res)


def _affine_encrypt(s: str, a: int, b: int) -> str:
    res = []
    for ch in s:
        if ch in _ALPHA_SET:
            x = ord(ch) - 65
            y = (a * x + b) % 26
            res.append(chr(y + 65))
        else:
            res.append(ch)
    return ''.join(res)


def _vigenere_encrypt(s: str, keyword: str) -> str:
    if not keyword:
        return s
    ks = [ord(c) - 65 for c in keyword if c in _ALPHA_SET]
    if not ks:
        return s
    res = []
    j = 0
    for ch in s:
        if ch in _ALPHA_SET:
            k = ks[j % len(ks)]
            idx = ord(ch) - 65
            res.append(chr(((idx + k) % 26) + 65))
            j += 1  # 仅字母推进关键字指针，非字母不前进
        else:
            res.append(ch)
    return ''.join(res)


def _atbash_encrypt(s: str) -> str:
    res = []
    for ch in s:
        if ch in _ALPHA_SET:
            idx = ord(ch) - 65
            res.append(chr((25 - idx) + 65))
        else:
            res.append(ch)
    return ''.join(res)


def _columnar_transposition(s: str, keyword: str, strip_spaces: bool, pad: bool, pad_char: str = 'X') -> str:
    # 仅处理字母与空格；写入按行从左到右
    t = ''.join(ch for ch in s if (ch in _ALPHA_SET or ch == ' '))
    if strip_spaces:
        t = t.replace(' ', '')
    n = len(keyword)
    if n <= 0:
        return t
    if pad:
        need = (-len(t)) % n
        if need:
            t = t + pad_char * need
    rows: List[str] = []
    for i in range(0, len(t), n):
        row = t[i:i + n]
        if len(row) < n and pad:
            row = row + pad_char * (n - len(row))
        rows.append(row)
    # 稳定排序：按关键字字母升序，字母相同按原始索引升序
    order = sorted(range(n), key=lambda i: (keyword[i], i))
    out = []
    for col in order:
        for r in rows:
            if col < len(r):
                out.append(r[col])
    return ''.join(out)


def _rail_fence(s: str, rails: int, strip_spaces: bool) -> str:
    # 仅处理字母与空格；写入从左到右；读出按行连接
    t = ''.join(ch for ch in s if (ch in _ALPHA_SET or ch == ' '))
    if strip_spaces:
        t = t.replace(' ', '')
    if rails <= 1 or len(t) <= 1:
        return t
    fence = [''] * rails
    rail = 0
    step = 1
    for ch in t:
        fence[rail] += ch
        rail += step
        if rail == 0 or rail == rails - 1:
            step *= -1
    return ''.join(fence)


def _rand_keyword(min_len: int, max_len: int) -> str:
    L = random.randint(min_len, max_len)
    return ''.join(random.choices(_ALPHABET, k=L))


def _choose_substitution_stage() -> Dict:
    op = random.choice(['caesar', 'affine', 'vigenere', 'atbash'])
    if op == 'caesar':
        return {'op': 'caesar', 'k': random.randint(1, 25)}
    elif op == 'affine':
        a = random.choice(_COPRIME_TO_26)
        b = random.randint(0, 25)
        return {'op': 'affine', 'a': a, 'b': b}
    elif op == 'vigenere':
        key = _rand_keyword(4, 8)
        return {'op': 'vigenere', 'keyword': key}
    else:
        return {'op': 'atbash'}


def _choose_transposition_stage() -> Dict:
    op = random.choice(['columnar', 'rail'])
    if op == 'columnar':
        key = _rand_keyword(4, 8)
        strip_spaces = random.choice([True, False])
        pad = random.choice([True, False])
        return {'op': 'columnar', 'keyword': key, 'strip_spaces': strip_spaces, 'pad': pad, 'pad_char': 'X'}
    else:
        rails = random.randint(2, 5)
        strip_spaces = random.choice([True, False])
        return {'op': 'rail', 'rails': rails, 'strip_spaces': strip_spaces}


def gen_pipeline_params() -> Dict:
    """
    随机生成2或3阶段的多阶段加密流水线配置。
    至少包含一类代换或置换，避免相邻两步完全相同且避免连续两次阿特巴什。
    """
    stage_num = random.choice([2, 3])
    stages: List[Dict] = []

    # 第一阶段：随机选择代换或置换
    if random.random() < 0.5:
        stages.append(_choose_substitution_stage())
    else:
        stages.append(_choose_transposition_stage())

    # 第二阶段：尽量与第一阶段类别不同
    if stages[0]['op'] in ['caesar', 'affine', 'vigenere', 'atbash']:
        stages.append(_choose_transposition_stage())
    else:
        stages.append(_choose_substitution_stage())

    # 第三阶段：可选，避免与第二阶段完全相同，避免连续两次阿特巴什
    if stage_num == 3:
        cand = [_choose_substitution_stage(), _choose_transposition_stage()]
        random.shuffle(cand)
        for c in cand:
            if c['op'] != stages[-1]['op']:
                if not (stages[-1]['op'] == 'atbash' and c['op'] == 'atbash'):
                    stages.append(c)
                    break
        if len(stages) < 3:
            pool = ['caesar', 'affine', 'vigenere', 'columnar', 'rail']
            op = random.choice([op for op in pool if op != stages[-1]['op']])
            if op == 'caesar':
                stages.append({'op': 'caesar', 'k': random.randint(1, 25)})
            elif op == 'affine':
                a = random.choice(_COPRIME_TO_26)
                b = random.randint(0, 25)
                stages.append({'op': 'affine', 'a': a, 'b': b})
            elif op == 'vigenere':
                stages.append({'op': 'vigenere', 'keyword': _rand_keyword(4, 8)})
            elif op == 'columnar':
                stages.append({'op': 'columnar', 'keyword': _rand_keyword(4, 8), 'strip_spaces': random.choice([True, False]), 'pad': random.choice([True, False]), 'pad_char': 'X'})
            else:
                stages.append({'op': 'rail', 'rails': random.randint(2, 5), 'strip_spaces': random.choice([True, False])})

    return {'type': 'multi', 'stages': stages}


def render_rule_desc(p: Dict) -> str:
    """
    生成中文规则描述，逐步解释每一阶段的操作与细节。
    对列置换与栅栏密码补充稳定规则细节，确保题面与代码一致。
    """
    if not isinstance(p, dict) or 'stages' not in p:
        return '规则说明生成失败'
    parts: List[str] = []
    for i, st in enumerate(p['stages'], start=1):
        op = st.get('op')
        if op == 'caesar':
            k = st['k']
            txt = f'第{i}步 使用凯撒加密 将每个字母向后平移{k}位 非字母保持不变'
        elif op == 'affine':
            a = st['a']
            b = st['b']
            txt = f'第{i}步 使用仿射加密 加密公式y等于a乘x加b模二十六 其中a等于{a} b等于{b} 字母A对应零 非字母保持不变'
        elif op == 'vigenere':
            key = st['keyword']
            txt = f'第{i}步 使用维吉尼亚加密 关键字为{key} 将关键字重复对齐明文 仅在处理字母时关键字指针前进 遇到非字母关键字指针不前进 字母A对应零 非字母保持不变'
        elif op == 'atbash':
            txt = f'第{i}步 使用阿特巴什替换 将字母按A对应Z B对应Y C对应X的规则进行替换 非字母保持不变'
        elif op == 'columnar':
            key = st['keyword']
            strip = st.get('strip_spaces', False)
            pad = st.get('pad', False)
            t1 = f'第{i}步 使用列置换 关键字为{key} 构建列数等于关键字长度的矩阵 按行从左到右写入'
            t2 = '在置换前去除空格' if strip else '在置换前保留空格'
            t3 = '若末行不足以填满则用X补齐' if pad else '不进行填充 读取时遇到该位置不存在字符则跳过'
            t4 = '读出顺序为按关键字字母从小到大排序后的列序逐列自上而下读出 如果关键字包含重复字母则采用稳定排序 相同字母按其在关键字中的原始位置从左到右保持顺序'
            txt = f'{t1} {t2} {t3} {t4}'
        elif op == 'rail':
            rails = st['rails']
            strip = st.get('strip_spaces', False)
            t1 = f'第{i}步 使用栅栏密码 深度等于{rails} 写入轨迹从第一行开始向下移动到最后一行再向上移动到第一行 往返循环形成Z字形 写入从左到右'
            t2 = '在本步开始前去除空格' if strip else '在本步开始前保留空格'
            t3 = '读出顺序为按行自上而下依次连接'
            txt = f'{t1} {t2} {t3}'
        else:
            txt = f'第{i}步 未知操作'
        parts.append(txt)
    parts.append('说明 各步骤的长度统计以该步骤输出文本的字符数为准 包括空格 若某步在规则中明确去除空格 则自该步开始长度不再包含空格')
    return ' 然后 '.join(parts)


def encrypt_pipeline(plaintext: str, p: Dict) -> str:
    """
    按流水线逐步加密，返回最终密文。
    """
    if not isinstance(p, dict) or 'stages' not in p:
        return ''
    s = _to_upper_letters_spaces(plaintext)
    for st in p['stages']:
        op = st.get('op')
        if op == 'caesar':
            s = _caesar_encrypt(s, int(st['k']))
        elif op == 'affine':
            s = _affine_encrypt(s, int(st['a']), int(st['b']))
        elif op == 'vigenere':
            s = _vigenere_encrypt(s, st['keyword'])
        elif op == 'atbash':
            s = _atbash_encrypt(s)
        elif op == 'columnar':
            s = _columnar_transposition(s, st['keyword'], bool(st.get('strip_spaces', False)), bool(st.get('pad', False)), st.get('pad_char', 'X'))
        elif op == 'rail':
            s = _rail_fence(s, int(st['rails']), bool(st.get('strip_spaces', False)))
        else:
            s = s
    return s


def compute_difficulty(p: Dict) -> int:
    """
    简单难度估计：阶段数为基准，叠加各阶段参数复杂度。
    """
    if not isinstance(p, dict) or 'stages' not in p:
        return 2
    score = len(p['stages'])
    for st in p['stages']:
        op = st.get('op')
        if op == 'caesar':
            k = int(st['k'])
            score += 1 if k not in (1, 2, 3) else 0
        elif op == 'affine':
            score += 1
            if int(st['a']) not in (1, 5):
                score += 1
            if int(st['b']) not in (0, 1, 2, 3):
                score += 1
        elif op == 'vigenere':
            keylen = len(st['keyword'])
            score += 1 + keylen // 3
        elif op == 'atbash':
            score += 1
        elif op == 'columnar':
            keylen = len(st['keyword'])
            score += 1 + keylen // 3
            if st.get('strip_spaces'):
                score += 1
            if st.get('pad'):
                score += 1
        elif op == 'rail':
            rails = int(st['rails'])
            score += max(1, rails - 1)
            if st.get('strip_spaces'):
                score += 1
    return score


def sample_answer_format() -> str:
    """
    提供答案格式示例（单密文示例）。
    """
    return '[[ABCDE]]'


def get_stage_num(p: Dict) -> int:
    """
    返回流水线阶段数。
    """
    if not isinstance(p, dict) or 'stages' not in p:
        return 0
    return len(p['stages'])


def pipeline_signature(p: Dict) -> Dict:
    """
    返回结构签名：阶段总数、代换类计数、置换类计数、是否存在去空格、是否存在填充、是否包含阿特巴什。
    """
    if not isinstance(p, dict) or 'stages' not in p:
        return {'stage_num': 0, 'subs': 0, 'trans': 0, 'strip_any': False, 'pad_any': False, 'has_atbash': False}
    subs = 0
    trans = 0
    strip_any = False
    pad_any = False
    has_atbash = False
    for st in p['stages']:
        op = st.get('op')
        if op in ('caesar', 'affine', 'vigenere', 'atbash'):
            subs += 1
            if op == 'atbash':
                has_atbash = True
        elif op in ('columnar', 'rail'):
            trans += 1
            if op == 'columnar' and bool(st.get('pad', False)):
                pad_any = True
            if bool(st.get('strip_spaces', False)):
                strip_any = True
        else:
            pass
    return {'stage_num': len(p['stages']), 'subs': subs, 'trans': trans, 'strip_any': strip_any, 'pad_any': pad_any, 'has_atbash': has_atbash}


def run_pipeline_with_traces(plaintext: str, p: Dict) -> List[str]:
    """
    执行流水线并返回每一步后的文本，便于多步推理。
    """
    traces: List[str] = []
    if not isinstance(p, dict) or 'stages' not in p:
        return traces
    s = _to_upper_letters_spaces(plaintext)
    for st in p['stages']:
        op = st.get('op')
        if op == 'caesar':
            s = _caesar_encrypt(s, int(st['k']))
        elif op == 'affine':
            s = _affine_encrypt(s, int(st['a']), int(st['b']))
        elif op == 'vigenere':
            s = _vigenere_encrypt(s, st['keyword'])
        elif op == 'atbash':
            s = _atbash_encrypt(s)
        elif op == 'columnar':
            s = _columnar_transposition(s, st['keyword'], bool(st.get('strip_spaces', False)), bool(st.get('pad', False)), st.get('pad_char', 'X'))
        elif op == 'rail':
            s = _rail_fence(s, int(st['rails']), bool(st.get('strip_spaces', False)))
        traces.append(s)
    return traces


def intermediate_lengths(plaintext: str, p: Dict) -> List[int]:
    """
    返回每一步加密后文本的长度列表（按各步骤输出字符串的总字符数计；若某步去除空格，则从该步开始不再计入空格）。
    """
    return [len(x) for x in run_pipeline_with_traces(plaintext, p)]


def _is_stage_invertible(st: Dict) -> bool:
    """
    粗略可逆性判断：本题所用阶段在给定参数下均为可逆操作（已避免退化情况）。
    去除空格本身不可逆，但对本题求唯一密文无影响，因此仅校验参数有效性。
    """
    op = st.get('op')
    if op == 'caesar':
        k = int(st.get('k', 0))
        return 1 <= k <= 25
    if op == 'affine':
        a = int(st.get('a', 0))
        b = int(st.get('b', 0))
        return a in _COPRIME_TO_26 and 0 <= b <= 25
    if op == 'vigenere':
        kw = st.get('keyword', '')
        return isinstance(kw, str) and len(kw) >= 1
    if op == 'atbash':
        return True
    if op == 'columnar':
        key = st.get('keyword', '')
        return isinstance(key, str) and len(key) >= 1
    if op == 'rail':
        rails = int(st.get('rails', 2))
        return rails >= 2
    return False


def validate_unique_solution(plaintext: str, p: Dict, cipher: str, timeout_sec: float = 2.0) -> bool:
    """
    唯一解验证：
    1 可逆性：各阶段参数满足可逆条件（去空格不逆可不影响唯一密文），整体前向映射对给定明文确定。
    2 非退化性：保证密文非空，且至少在一阶段发生变化。
    3 一致性：加密流水线的最终结果必须等于给定密文。
    4 运行时间限制：快速判断，默认2秒超时返回False。
    """
    start = time.time()
    if not isinstance(p, dict) or 'stages' not in p:
        return False
    if time.time() - start > timeout_sec:
        return False
    stages = p['stages']
    for st in stages:
        if not _is_stage_invertible(st):
            return False
        if time.time() - start > timeout_sec:
            return False
    canonical_plain = _to_upper_letters_spaces(plaintext)
    if not cipher or not isinstance(cipher, str):
        return False
    traces = run_pipeline_with_traces(plaintext, p)
    if not traces:
        return False
    final_cipher = traces[-1]
    if final_cipher != cipher:
        return False
    changed = any(traces[i] != (canonical_plain if i == 0 else traces[i - 1]) for i in range(len(traces)))
    if not changed:
        return False
    return time.time() - start <= timeout_sec


def wrap_cipher(s: str) -> str:
    """
    将纯密文包装为指定答案格式[[...]]，避免模板嵌套导致格式异常。
    """
    return f'[[{s}]]'


def bundle_answers(plaintext: str, p: Dict) -> str:
    """
    生成聚合答案：[[密文]]====[长度列表]====[结构摘要]
    """
    cipher = encrypt_pipeline(plaintext, p)
    wrapped = wrap_cipher(cipher)
    lengths = intermediate_lengths(plaintext, p)
    sig = pipeline_signature(p)
    sig_list = [sig['stage_num'], sig['subs'], sig['trans'], sig['strip_any'], sig['pad_any'], sig['has_atbash']]
    return f"{wrapped}===={str(lengths)}===={str(sig_list)}"


def sample_bundle_format() -> str:
    """
    提供聚合答案格式示例。
    """
    return '[[ABCDE]]====[10, 12, 12]====[3, 2, 1, True, False, False]'


def validate_bundle_format(ans: str) -> bool:
    """
    校验答案聚合字符串格式是否合法：
    形如 [[密文]]====[长度列表]====[结构摘要]
    - 密文仅由大写字母与空格组成
    - 长度列表为整数列表
    - 结构摘要为长度6的列表 [int, int, int, bool, bool, bool]
    """
    if not isinstance(ans, str):
        return False
    parts = ans.split('====')
    if len(parts) != 3:
        return False
    ciph, lens, sig = parts
    # 检查密文包裹
    if not (ciph.startswith('[[') and ciph.endswith(']]')):
        return False
    inner = ciph[2:-2]
    # 密文只包含A-Z和空格
    if any((ch not in _ALPHA_SET and ch != ' ') for ch in inner):
        return False
    # 解析长度列表
    try:
        lens_obj = ast.literal_eval(lens)
    except Exception:
        return False
    if not isinstance(lens_obj, list) or not all(isinstance(x, int) for x in lens_obj):
        return False
    # 解析结构摘要
    try:
        sig_obj = ast.literal_eval(sig)
    except Exception:
        return False
    if (not isinstance(sig_obj, list)) or len(sig_obj) != 6:
        return False
    a, b, c, d, e, f = sig_obj
    if not (isinstance(a, int) and isinstance(b, int) and isinstance(c, int)
            and isinstance(d, bool) and isinstance(e, bool) and isinstance(f, bool)):
        return False
    return True


def plaintext_length(s: str) -> int:
    """
    返回规范化明文的总字符数（保留单空格）。
    """
    return len(_to_upper_letters_spaces(s))