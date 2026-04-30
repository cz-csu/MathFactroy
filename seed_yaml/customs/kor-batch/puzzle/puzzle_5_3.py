# puzzle_5_7.py
import random
import string
from typing import List

try:
    from z3 import Or, And
except Exception:
    def Or(*args, **kwargs):
        raise ImportError("Z3 Or not available")
    def And(*args, **kwargs):
        raise ImportError("Z3 And not available")

def generate_addition_words(add_len: int) -> List[str]:
    """
    生成三个单词：word1 长度为 add_len，word2 长度为 add_len，word3 长度为 add_len+1。
    采用“先随机构造一组满足逐位加法的数字解，再映射为字母”的方式，
    保证至少存在一个可行解，避免初次求解阶段无解导致的错误。
    返回 [word1, word2, word3]（均为大写字母组成）。
    """
    L = add_len

    for _ in range(500):
        a = [random.randint(0, 9) for _ in range(L)]
        b = [random.randint(0, 9) for _ in range(L)]
        # 首位非零
        a[0] = random.randint(1, 9)
        b[0] = random.randint(1, 9)

        # 逐位加法
        r = [0] * (L + 1)
        carry = 0
        for i in range(L - 1, -1, -1):
            s = a[i] + b[i] + carry
            r[i + 1] = s % 10
            carry = s // 10
        r[0] = carry

        # 要求结果首位为 1（典型竖式加法环境）
        if r[0] != 1:
            continue

        used_digits = sorted(set(a + b + r))
        if len(used_digits) > 10:
            continue

        letters_pool = list(string.ascii_uppercase)
        random.shuffle(letters_pool)
        digit_to_letter = {}
        for d in used_digits:
            digit_to_letter[d] = letters_pool.pop()

        w1 = ''.join(digit_to_letter[d] for d in a)
        w2 = ''.join(digit_to_letter[d] for d in b)
        w3 = ''.join(digit_to_letter[d] for d in r)

        # 避免三个词首字母完全相同，提升多样性
        if not (w1[0] == w2[0] == w3[0]):
            return [w1, w2, w3]

    # 兜底：给出经典可行样例或随机可行样例
    if L == 4:
        return ['SEND', 'MORE', 'MONEY']
    else:
        a = [random.randint(1, 9)] + [random.randint(0, 9) for _ in range(L - 1)]
        b = [random.randint(1, 9)] + [random.randint(0, 9) for _ in range(L - 1)]
        # 提升可行率
        a[0] = random.randint(5, 9)
        b[0] = random.randint(5, 9)
        r = [0] * (L + 1)
        carry = 0
        for i in range(L - 1, -1, -1):
            s = a[i] + b[i] + carry
            r[i + 1] = s % 10
            carry = s // 10
        r[0] = max(carry, 1)
        used_digits = sorted(set(a + b + r))
        letters_pool = list(string.ascii_uppercase)
        random.shuffle(letters_pool)
        digit_to_letter = {}
        for d in used_digits:
            digit_to_letter[d] = letters_pool.pop()
        w1 = ''.join(digit_to_letter[d] for d in a)
        w2 = ''.join(digit_to_letter[d] for d in b)
        w3 = ''.join(digit_to_letter[d] for d in r)
        return [w1, w2, w3]

def z3_in_set(z, set_name: str, squares: List[int], primes: List[int], evens: List[int], odds: List[int]):
    """
    生成 z ∈ S 的Z3布尔表达式，其中 S 为命名集合：
    set_name ∈ {'squares','primes','evens','odds'}
    """
    if set_name == 'squares':
        S = squares
    elif set_name == 'primes':
        S = primes
    elif set_name == 'evens':
        S = evens
    elif set_name == 'odds':
        S = odds
    else:
        S = []
    exprs = [z == v for v in S]
    return Or(*exprs) if exprs else And(z == -1, z == -2)

def pretty_set_name(name: str) -> str:
    """
    将内部集合名转换为中文描述。
    """
    mapping = {
        'squares': '平方数集合 0 1 4 9',
        'primes': '素数集合 2 3 5 7',
        'evens': '偶数集合 0 2 4 6 8',
        'odds': '奇数集合 1 3 5 7 9',
    }
    return mapping.get(name, '给定集合')

def gen_weights(n: int) -> List[int]:
    """
    生成长度为 n 的权重序列，取值为 1..3，避免全部相同以提升区分度。
    """
    if n <= 0:
        return []
    for _ in range(100):
        ws = [random.randint(1, 3) for _ in range(n)]
        if len(set(ws)) > 1:
            return ws
    base = [1, 2, 3]
    ws = [base[i % 3] for i in range(n)]
    return ws

def format_weights(weights: List[int]) -> str:
    """
    将权重序列美化为中文提示文本（用空格分隔的数字）。
    """
    return ' '.join(str(x) for x in weights)

def pick_set_name_for_digit(d: int, squares: List[int], primes: List[int], evens: List[int], odds: List[int]) -> str:
    """
    基于数字 d 挑选一个信息量较高且相容的集合名：
    优先返回'squares'或'primes'，否则返回'evens'或'odds'。
    """
    if d in squares and d in primes:
        return 'primes'
    if d in squares:
        return 'squares'
    if d in primes:
        return 'primes'
    if d in evens:
        return 'evens'
    return 'odds'

def choose_hint_letters(letters: List[str], forbid: str) -> List[str]:
    """
    从 letters 中选出 3 个用于集合线索的字母：
    - 尽量避开 forbid（结果首字母）
    - 保证互不相同
    - 若可选不足 3 个，则从全体补齐，仍保持去重
    """
    pool = [ch for ch in letters if ch != forbid]
    res: List[str] = []
    if len(pool) >= 3:
        res = random.sample(pool, 3)
    else:
        for ch in pool:
            if ch not in res:
                res.append(ch)
        for ch in letters:
            if len(res) >= 3:
                break
            if ch not in res and ch != forbid:
                res.append(ch)
        if len(res) < 3 and forbid in letters and forbid not in res:
            res.append(forbid)
        i = 0
        while len(res) < 3 and letters:
            ch = letters[i % len(letters)]
            if ch not in res:
                res.append(ch)
            i += 1
        res = res[:3]
    return res

def compute_word_value(model, letters_d, word: str, place_weights: List[int]) -> int:
    """
    基于给定模型，从 letters_d 中取出 word 每一位字母对应的数字，
    按 place_weights 计算该单词的十进制数值。
    """
    total = 0
    try:
        for j, ch in enumerate(word):
            sym = letters_d[ch]
            v = model.eval(sym, model_completion=True)
            if hasattr(v, 'as_long'):
                digit = v.as_long()
            else:
                digit = int(str(v))
            total += digit * place_weights[j]
    except Exception:
        for j, ch in enumerate(word):
            try:
                sym = letters_d[ch]
                digit = int(sym)
            except Exception:
                digit = 0
            total += digit * place_weights[j]
    return total