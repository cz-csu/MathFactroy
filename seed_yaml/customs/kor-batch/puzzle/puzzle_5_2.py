# puzzle_5_6.py
# 外部自定义算子：为 YAML 中的自定义操作符提供实现
from typing import List, Dict, Any, Tuple, Optional
import random


def _to_int(model: Any, sym: Any) -> int:
    v = model.eval(sym, model_completion=True)
    try:
        return v.as_long()
    except Exception:
        return int(str(v))


def mapping_str(model: Any, letters_order: List[str], letter_s: Dict[str, Any]) -> str:
    digits = []
    for ch in letters_order:
        val = _to_int(model, letter_s[ch])
        digits.append(str(val))
    return "".join(digits)


def compute_word_value(model: Any, word: str, letter_s: Dict[str, Any]) -> int:
    total = 0
    for ch in word:
        total = total * 10 + _to_int(model, letter_s[ch])
    return total


def unique_letters(words: List[str]) -> List[str]:
    seen = set()
    order: List[str] = []
    for w in words:
        if not w:
            continue
        for ch in w:
            if ch not in seen:
                seen.add(ch)
                order.append(ch)
    return order


def build_coeffs(word: str) -> List[int]:
    n = len(word)
    return [10 ** (n - 1 - i) for i in range(n)]


def _rand_word(pool: List[str], length: int) -> str:
    if length <= 0:
        return ""
    return "".join(random.choice(pool) for _ in range(length))


def rand_choice(seq: List[Any]) -> Any:
    return random.choice(seq)


def rand_int(a: int, b: int) -> int:
    if a > b:
        a, b = b, a
    return random.randint(a, b)


def generate_doubling_pair(pool: List[str], len_word: int, len_result: int) -> Tuple[str, str]:
    for _ in range(1000):
        w = _rand_word(pool, len_word)
        r = _rand_word(pool, len_result)
        if w == r:
            continue
        letters = unique_letters([w, w, r])
        if len(letters) > 10:
            continue
        if len(unique_letters([w])) < 3:
            continue
        return (w, r)
    base_w = "EIGHT"[:len_word] if len_word <= 5 else "EIGHTY"[:len_word]
    base_r = "SIXTY"[:len_result] if len_result <= 5 else "SIXTYS"[:len_result]
    letters = unique_letters([base_w, base_w, base_r])
    if len(letters) > 10:
        pool2 = pool[:10]
        base_w = _rand_word(pool2, len_word)
        base_r = _rand_word(pool2, len_result)
    return (base_w, base_r)


def _accept_letters_limit(words: List[str], max_letters: int = 10, min_diversity: int = 3) -> bool:
    letters = unique_letters(words)
    if len(letters) > max_letters:
        return False
    non_empty = [w for w in words if w]
    if non_empty and min(len(unique_letters([w])) for w in non_empty) < min_diversity:
        return False
    return True


def generate_words(pool: List[str], op_type: str, len1: int, len2: int, len_adjust: int, k: int) -> Tuple[str, str, str]:
    if op_type == 'mul':
        rlen = max(1, len1 + int(len_adjust))
        for _ in range(1500):
            w1 = _rand_word(pool, len1)
            res = _rand_word(pool, rlen)
            if w1 == res:
                continue
            if not _accept_letters_limit([w1, res], max_letters=10, min_diversity=3):
                continue
            return (w1, "", res)
        w1 = _rand_word(pool[:10], max(1, len1))
        res = _rand_word(pool[:10], max(1, rlen))
        return (w1, "", res)
    else:
        rlen = max(1, max(len1, len2) + int(len_adjust))
        for _ in range(2000):
            w1 = _rand_word(pool, len1)
            w2 = _rand_word(pool, len2)
            res = _rand_word(pool, rlen)
            if w1 == res or w2 == res:
                continue
            if not _accept_letters_limit([w1, w2, res], max_letters=10, min_diversity=2):
                continue
            if len(unique_letters([w1 + w2])) < 4:
                continue
            return (w1, w2, res)
        w1 = _rand_word(pool[:10], max(1, len1))
        w2 = _rand_word(pool[:10], max(1, len2))
        res = _rand_word(pool[:10], max(1, rlen))
        return (w1, w2, res)


def build_equation_text(op_type: str, w1: str, w2: Optional[str], res: str, k: int) -> str:
    if op_type == 'mul':
        return f"{k}倍{w1}等于{res}"
    else:
        w2 = w2 or ""
        return f"{w1}加{w2}等于{res}"


def mul_prefix(op_type: str, k: int) -> str:
    return f"{k}倍" if op_type == 'mul' else ""


def alphabet_upper() -> List[str]:
    return list('ABCDEFGHIJKLMNOPQRSTUVWXYZ')


def str_len(s: str) -> int:
    return len(s)


def list_len(lst: List[Any]) -> int:
    return len(lst)


def sort_letters(lst: List[str]) -> List[str]:
    return sorted(lst)


def range_list(n: int) -> List[int]:
    if n < 0:
        return []
    return list(range(n))


def max_int(a: int, b: int) -> int:
    return a if a >= b else b


def make_pos_cols(len1: int, len2: int, lenr: int) -> List[int]:
    m = max(len1, len2, lenr)
    return list(range(m + 1))


def carry_range_text(op_type: str) -> str:
    if op_type == 'mul':
        return '乘法各列进位只能取0到2之间的整数'
    else:
        return '加法各列进位只能取0或1'


def carry_flow_text(op_type: str, k: int) -> str:
    if op_type == 'mul':
        return f'按十进制竖式从右到左逐列计算乘法时本列被乘数字对应的数字乘以{k}再加上本列进位等于该列结果位加上十倍的下一列进位'
    else:
        return '按十进制竖式从右到左逐列计算加法时本列两个加数对应的数字与本列进位之和等于该列结果位加上十倍的下一列进位'


def carry_initial_final_text(op_type: str, len_adjust: int) -> str:
    if op_type == 'mul':
        if len_adjust == 0:
            return '最右侧额外的进位为零且若结果长度与被乘数长度相同则最高位进位为零'
        else:
            return '最右侧额外的进位为零且若结果长度比被乘数长度多一位则最高位进位至少为一'
    else:
        if len_adjust == 0:
            return '最右侧额外的进位为零且若结果长度与较长被加数长度相同则最高位进位为零'
        else:
            return '最右侧额外的进位为零且若结果长度比较长被加数长度多一位则最高位进位等于一'