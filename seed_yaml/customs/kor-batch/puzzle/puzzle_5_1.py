# puzzle_5_5.py
# 自定义算子与答案构造工具（支持多加数与多模板，含额外取样工具）

import random
from typing import List, Tuple, Set, Dict, Any

_ALPHABET = [chr(ord('A') + i) for i in range(26)]

def _rand_letters(k: int, banned: Set[str] = None) -> List[str]:
    banned = banned or set()
    pool = [ch for ch in _ALPHABET if ch not in banned]
    if k > len(pool):
        raise ValueError('Not enough letters to sample')
    return random.sample(pool, k)

def choose_random_element(lst: List[str]) -> str:
    if not lst:
        return ''
    return random.choice(lst)

def choose_two_distinct(lst: List[str]) -> List[str]:
    if len(lst) < 2:
        raise ValueError('Need at least two letters to choose a distinct pair')
    return random.sample(lst, 2)

def choose_three_distinct(lst: List[str]) -> List[str]:
    if len(lst) < 3:
        raise ValueError('Need at least three letters to choose a distinct triple')
    return random.sample(lst, 3)

def display_word(letters_l2h: List[str]) -> str:
    """
    将低位到高位的字母列表翻转成高位到低位并拼接显示。
    """
    return ''.join(list(reversed(letters_l2h)))

def make_carry_names(length: int) -> List[str]:
    """
    生成进位名列表 ['c1', 'c2', ..., f'c{length}']。
    """
    return [f'c{i+1}' for i in range(length)]

def generate_addend_letters(word_len: int, addend_num: int) -> List[List[str]]:
    """
    旧版：随机生成多加数的字母布局（不保证可解）。保留以兼容，但在当前YAML中不再使用。
    """
    pool = _rand_letters(10)
    template_type = random.choice(['same', 'mix', 'distinct'])

    if template_type == 'same':
        base = random.sample(pool, word_len)
        return [base[:] for _ in range(addend_num)]

    elif template_type == 'mix':
        addends = []
        base = random.sample(pool, word_len)
        addends.append(base)
        for _ in range(addend_num - 1):
            cur = []
            for i in range(word_len):
                if random.random() < 0.5:
                    cur.append(base[i])
                else:
                    candidates = [ch for ch in pool if ch not in cur]
                    if not candidates:
                        candidates = pool[:]
                    cur.append(random.choice(candidates))
            addends.append(cur)
        return addends

    else:  # distinct
        addends = []
        used = set()
        for _ in range(addend_num):
            available_new = [ch for ch in pool if ch not in used]
            cur = []
            take_new = min(len(available_new), word_len)
            new_part = random.sample(available_new, take_new)
            cur.extend(new_part)
            while len(cur) < word_len:
                candidates = [ch for ch in pool if ch not in cur]
                if not candidates:
                    candidates = pool[:]
                cur.append(random.choice(candidates))
            addends.append(cur)
            used |= set(cur)
        return addends

def generate_result_letters_multi(length: int, addends: List[List[str]]) -> List[str]:
    """
    旧版：从多加数布局生成结果字母（不保证可解）。保留以兼容，但在当前YAML中不再使用。
    """
    all_used = set()
    for a in addends:
        all_used |= set(a)
    uniq_count = len(all_used)
    max_new = max(0, 10 - uniq_count)

    result = []
    used_new = set()
    banned = set(all_used)

    top_new_letter = None
    if max_new >= 1:
        top_new_letter = _rand_letters(1, banned=banned | used_new)[0]
        used_new.add(top_new_letter)
        max_new -= 1

    for i in range(length):
        use_reuse = random.random() < 0.7
        if use_reuse:
            idx = random.randrange(len(addends))
            result.append(addends[idx][i])
        else:
            if max_new > 0:
                nl = _rand_letters(1, banned=banned | used_new)[0]
                used_new.add(nl)
                max_new -= 1
                result.append(nl)
            else:
                idx = random.randrange(len(addends))
                result.append(addends[idx][i])

    if top_new_letter is not None:
        result.append(top_new_letter)
    else:
        idx = random.randrange(len(addends))
        result.append(addends[idx][length - 1])

    return result

def merge_unique_multi(addends: List[List[str]], result_letters: List[str]) -> List[str]:
    """
    多列表按出现顺序去重合并，保留首次出现顺序。
    """
    seen = set()
    res = []
    for arr in addends:
        for x in arr:
            if x not in seen:
                seen.add(x)
                res.append(x)
    for x in result_letters:
        if x not in seen:
            seen.add(x)
            res.append(x)
    return res

def display_words_list(addends: List[List[str]]) -> List[str]:
    """
    对每个加数低位到高位的字母列表翻转为高位到低位字符串。
    """
    return [display_word(a) for a in addends]

def compute_answer_order_multi(addends: List[List[str]], result_letters: List[str]) -> List[str]:
    """
    多加数版：以人读顺序（高位到低位）依次拼接所有加数与结果，然后去重保留首次出现。
    """
    left_to_right = []
    for a in addends:
        left_to_right.extend(list(reversed(a)))
    left_to_right.extend(list(reversed(result_letters)))
    seen = set()
    order = []
    for ch in left_to_right:
        if ch not in seen:
            seen.add(ch)
            order.append(ch)
    return order

def make_example_list_by_order(order: List[str]) -> str:
    """
    构造一个示例答案列表字符串，格式如：[8, 3, 6, 1]（仅作为格式示例，与实际答案无关）。
    """
    digits = list(range(10))
    random.shuffle(digits)
    sample = digits[:len(order)]
    return '[' + ', '.join(str(x) for x in sample) + ']'

def build_answer_from_model(model, digits_s, order: List[str]) -> List[int]:
    """
    提取按给定顺序order的数字列表。
    model: Z3 模型（_solutions[0]）
    digits_s: 符号字典，键为字母字符串，值为对应的 Z3 IntVar
    order: 字母输出顺序（高位到低位拼接后去重）
    """
    try:
        def eval_int(sym):
            v = model.eval(sym, model_completion=True)
            try:
                return v.as_long()
            except Exception:
                return int(str(v))
        return [eval_int(digits_s[ch]) for ch in order]
    except Exception as e:
        raise RuntimeError(f'build_answer_from_model failed: {e}')

def generate_consistent_structure(word_len: int, addend_num: int) -> Dict[str, Any]:
    """
    保证可解的结构生成器：
    - 先在数字层面构造一个满足多加数列加法、首位非零、最高位进位非零的实例；
    - 控制整体使用的不同数字个数在 [6, 10] 内；
    - 将出现过的数字一一映射为不同字母，得到 addends(低->高) 与 result(低->高，含最高位)。
    返回：
      {
        'addends': List[List[str]],   # 形如 [[L0,L1,...],[...],...], 每个子列表长度为 word_len
        'result': List[str]           # 长度为 word_len + 1
      }
    """
    for _try in range(2000):
        addends_digits = [[0 for _ in range(word_len)] for __ in range(addend_num)]
        result_digits = [0 for _ in range(word_len + 1)]
        carry = 0

        # 先生成前 word_len-1 列（从低位开始）
        for i in range(word_len - 1):
            for j in range(addend_num):
                addends_digits[j][i] = random.randint(0, 9)
            s = sum(addends_digits[j][i] for j in range(addend_num)) + carry
            result_digits[i] = s % 10
            carry = s // 10

        # 最后一列（最高位以下的一列），保证最高位进位 > 0
        def sample_top_column(min_sum_needed: int) -> Tuple[List[int], int, int]:
            # 返回 (top_col_digits, res_digit, carry_out)
            for _ in range(500):
                top = [random.randint(1, 9) for _ in range(addend_num)]
                s = sum(top) + carry
                if s >= min_sum_needed:
                    return top, s % 10, s // 10
            top = [9 for _ in range(addend_num)]
            s = sum(top) + carry
            return top, s % 10, s // 10

        min_needed_sum = 10
        top_col, top_res, carry_out = sample_top_column(min_needed_sum)
        i = word_len - 1
        for j in range(addend_num):
            addends_digits[j][i] = top_col[j]
        result_digits[i] = top_res
        result_digits[word_len] = carry_out

        if carry_out == 0:
            continue

        used_digits = set()
        for j in range(addend_num):
            for i in range(word_len):
                used_digits.add(addends_digits[j][i])
        for i in range(word_len + 1):
            used_digits.add(result_digits[i])

        if not (6 <= len(used_digits) <= 10):
            continue

        k = len(used_digits)
        letters_pool = _rand_letters(k)
        digits_sorted = sorted(list(used_digits))
        d2l = {d: letters_pool[idx] for idx, d in enumerate(digits_sorted)}

        addends_letters = []
        for j in range(addend_num):
            addends_letters.append([d2l[addends_digits[j][i]] for i in range(word_len)])
        result_letters = [d2l[result_digits[i]] for i in range(word_len + 1)]

        return {'addends': addends_letters, 'result': result_letters}

    # 兜底构造（极少触发）
    addends_digits = [[0]*word_len for _ in range(addend_num)]
    for j in range(addend_num):
        for i in range(word_len - 1):
            addends_digits[j][i] = random.randint(0, 9)
        addends_digits[j][word_len - 1] = random.randint(1, 9)
    carry = 0
    result_digits = [0]*(word_len + 1)
    for i in range(word_len):
        s = sum(addends_digits[j][i] for j in range(addend_num)) + carry
        result_digits[i] = s % 10
        carry = s // 10
    if carry == 0:
        addends_digits[0][word_len - 1] = 9
        addends_digits[1 % addend_num][word_len - 1] = 9
        carry = 0
        for i in range(word_len):
            s = sum(addends_digits[j][i] for j in range(addend_num)) + carry
            result_digits[i] = s % 10
            carry = s // 10
    result_digits[word_len] = carry

    used_digits = set()
    for j in range(addend_num):
        for i in range(word_len):
            used_digits.add(addends_digits[j][i])
    for i in range(word_len + 1):
        used_digits.add(result_digits[i])
    k = min(max(6, len(used_digits)), 10)
    used_digits = set(sorted(list(used_digits))[:k])
    letters_pool = _rand_letters(len(used_digits))
    d2l = {d: letters_pool[idx] for idx, d in enumerate(sorted(list(used_digits)))}
    fallback = letters_pool[0]
    addends_letters = []
    for j in range(addend_num):
        addends_letters.append([d2l.get(addends_digits[j][i], fallback) for i in range(word_len)])
    result_letters = [d2l.get(result_digits[i], fallback) for i in range(word_len + 1)]
    return {'addends': addends_letters, 'result': result_letters}