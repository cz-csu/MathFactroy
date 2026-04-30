# filename: puzzle_3_7.py
import random
from typing import List

VOWELS = ['A', 'E', 'I', 'O', 'U']

def generate_letters_set(n: int) -> List[str]:
    """
    生成一个升序的大写字母集合，至少包含两个元音，提升可解性与多样性。
    """
    if n < 5:
        n = 5
    alphabet = [chr(ord('A') + i) for i in range(26)]
    # 保证至少2个元音，避免末位类型计数无字母可用
    vowel_count = random.randint(2, min(3, n - 3))
    chosen_vowels = random.sample(VOWELS, vowel_count)
    consonants = [c for c in alphabet if c not in VOWELS]
    remaining = n - vowel_count
    chosen_cons = random.sample(consonants, remaining)
    s = list(set(chosen_vowels + chosen_cons))
    s.sort()
    return s

def get_vowel_indices(letters: List[str]) -> List[int]:
    """返回letters中元音的位置索引。"""
    return [i for i, ch in enumerate(letters) if ch in VOWELS]

def pick_mid_position(code_len: int, intra_strict: bool, fix_to_min: bool) -> int:
    """
    选择一个用于统一为极值的列索引：
    - 若为严格递增：固定极值只能在边界，否则与严格递增矛盾。
      fix_to_min=True -> 选首位0；fix_to_min=False -> 选末位code_len-1。
    - 若为非严格：可选中间位置（非首末），若长度过短则退化为0或末位。
    """
    if code_len <= 1:
        return 0
    if intra_strict:
        return 0 if fix_to_min else (code_len - 1)
    # 非严格时尽量选中间列
    if code_len <= 2:
        return 0
    low = 1
    high = max(1, code_len - 2)
    return random.randint(low, high)

def pick_consonant_end_count(code_num: int, letters: List[str], vowel_indices: List[int], distinct_ends_flag: bool) -> int:
    """
    以辅音结尾的代码数量，考虑 distinct_ends_flag 的可行上界。
    上界 = code_num-1 与 可用辅音种类数（若末位互异）/ code_num（若不互异） 取较小值。
    下界至少为1（保持有信息量）。
    """
    letters_num = len(letters)
    cons_kinds = letters_num - len(vowel_indices)
    if distinct_ends_flag:
        max_possible = min(code_num - 1, cons_kinds)
    else:
        max_possible = min(code_num - 1, code_num)
    if max_possible < 1:
        return 1
    return random.randint(1, max_possible)

def pick_vowel_end_count(code_num: int, letters: List[str], vowel_indices: List[int], distinct_ends_flag: bool) -> int:
    """
    以元音结尾的代码数量，考虑 distinct_ends_flag 的可行上界。
    上界 = code_num-1 与 可用元音种类数（若末位互异）/ code_num（若不互异） 取较小值。
    下界至少为1（保持有信息量）。
    """
    vowel_kinds = len(vowel_indices)
    if distinct_ends_flag:
        max_possible = min(code_num - 1, vowel_kinds)
    else:
        max_possible = min(code_num - 1, code_num)
    if max_possible < 1:
        return 1
    return random.randint(1, max_possible)

def pick_intra_code_strict() -> bool:
    """随机选择单词内部顺序是否严格递增。"""
    return random.choice([True, False])

def pick_fix_to_min() -> bool:
    """随机选择统一位置固定为最小字母或最大字母。"""
    return random.choice([True, False])

def pick_last_is_vowel() -> bool:
    """
    随机选择首尾元音规则：
    True: 最后一个代码以元音结尾；
    False: 第一个代码以元音开头。
    """
    return random.choice([True, False])

def pick_distinct_starts_flag(code_num: int) -> bool:
    """
    随机选择是否启用首字母互不相同约束。
    偏向True以减少等价解。
    """
    return random.random() < 0.85

def pick_distinct_ends_flag(code_num: int) -> bool:
    """随机选择是否启用末字母互不相同约束。"""
    return random.random() < 0.65

def pick_col_increase_flag() -> bool:
    """是否启用列严格递增（跨代码）约束。"""
    return random.random() < 0.6

def pick_col_increase_position(code_len: int, pos_equal: int) -> int:
    """
    选择一列用于跨代码严格递增。
    尽量避免与 pos_equal 相同以减少冲突；长度很小时退化为0。
    """
    if code_len <= 1:
        return 0
    cand = random.randint(0, code_len - 1)
    if code_len >= 2:
        # 尽量选不同列
        tries = 0
        while cand == pos_equal and tries < 5:
            cand = random.randint(0, code_len - 1)
            tries += 1
    return cand

def pick_use_sum_strict() -> bool:
    """是否启用代码权值严格递增约束。"""
    return random.random() < 0.5

def pick_bridge_chain_flag() -> bool:
    """是否启用相邻桥接约束：前一代码末位<=后一代码首位。"""
    return random.random() < 0.5

def format_letters_desc(letters: List[str]) -> str:
    """生成可用字母的描述串，不使用引号。"""
    return ", ".join(letters)

def format_index_map(letters: List[str]) -> str:
    """生成字母到编号的映射串：按可用字母列表的字母序，依次编号为0..n-1。"""
    return ", ".join([f"{ch}:{i}" for i, ch in enumerate(letters)])

def build_rules_desc(code_num: int,
                     code_len: int,
                     letters_desc: str,
                     pos_equal: int,
                     intra_strict: bool,
                     distinct_starts: bool,
                     distinct_ends: bool,
                     fix_to_min: bool,
                     use_consonant_end_exact: bool,
                     consonant_end_count: int,
                     use_vowel_end_exact: bool,
                     vowel_end_count: int,
                     last_is_vowel: bool,
                     pal_count: int,
                     use_col_increase: bool,
                     pos_col_increase: int,
                     use_sum_strict: bool,
                     use_bridge_chain: bool) -> str:
    """
    生成题面规则说明文本，避免引号与复杂拼接，确保与约束一致。
    使用传入的修正后参数，保证文本与约束一致。
    """
    lines = []
    lines.append("各代码整体按字母序严格递增")
    lines.append("每个代码内部字母严格递增" if intra_strict else "每个代码内部字母非递减")
    if distinct_starts:
        lines.append("各代码的首字母互不相同")
    if distinct_ends:
        lines.append("各代码的末字母互不相同")
    lines.append(f"所有代码的第{pos_equal + 1}位统一为最小字母" if fix_to_min else f"所有代码的第{pos_equal + 1}位统一为最大字母")
    if last_is_vowel:
        lines.append("最后一个代码以元音结尾")
    else:
        lines.append("第一个代码以元音开头")
    if use_consonant_end_exact:
        lines.append(f"共有{consonant_end_count}个代码以辅音结尾")
    if use_vowel_end_exact:
        lines.append(f"共有{vowel_end_count}个代码以元音结尾")
    lines.append(f"共有{pal_count}个代码是回文")
    if use_col_increase:
        lines.append(f"所有代码在第{pos_col_increase + 1}位从上到下严格递增")
    if use_sum_strict:
        lines.append("各代码的字母编号之和从上到下严格递增")
    if use_bridge_chain:
        lines.append("相邻代码满足前者的末位不大于后者的首位")
    return "；".join(lines)

def format_answer_from_list(codes_chars: List[List[str]]) -> str:
    """将字符列表格式化为答案字符串 [[word1 word2 ...]]"""
    words = ["".join(code) for code in codes_chars]
    return "[[" + " ".join(words) + "]]"