# puzzle_4_6.py
import random
from collections import Counter
from typing import List, Tuple, Dict

# -----------------------------
# 数据池：基础单词 -> 常见7字母变位词（小写，常见词形）
# -----------------------------
_BASE_TO_ANAGRAMS: Dict[str, List[str]] = {
    'allergy': ['gallery', 'largely', 'regally'],
    'stapler': ['palters', 'plaster', 'platers', 'psalter', 'stapler'],
    'smother': ['mothers', 'smother', 'thermos'],
    'parsley': ['parleys', 'parsley', 'players', 'replays', 'sparely'],
    'dealing': ['aligned', 'dealing', 'leading'],
    'trainer': ['retrain', 'terrain', 'trainer'],
    'scarlet': ['clarets', 'rectals', 'scarlet'],
    'retains': ['nastier', 'retains', 'retinas', 'stainer', 'stearin'],
    'present': ['present', 'repents', 'serpent'],
    'treadle': ['alerted', 'altered', 'related', 'treadle'],
    'laments': ['laments', 'mantels', 'mantles', 'mentals'],
    'mothers': ['mothers', 'smother', 'thermos'],
    'relapse': ['relapse', 'repeals', 'pleaser'],
    'repaint': ['painter', 'repaint', 'pertain'],
    'teacher': ['cheater', 'hectare', 'teacher'],
    'saltier': ['realist', 'saltier', 'retails'],
    'recital': ['article', 'recital', 'lactier'],
    'reprint': ['printer', 'reprint'],
}

# -----------------------------
# 动物词表（小写）
# -----------------------------
_ANIMALS_4 = sorted(list({
    'bear', 'boar', 'wolf', 'lion', 'duck', 'goat', 'mule', 'deer', 'moth', 'seal',
    'crab', 'toad', 'frog', 'orca', 'mole', 'pony', 'puma', 'ibis', 'hare', 'tern',
    'lynx', 'vole', 'crow', 'dove'
}))
_ANIMALS_5 = sorted(list({
    'eagle', 'horse', 'llama', 'lemur', 'koala', 'otter', 'shark', 'manta', 'cobra',
    'crane', 'heron', 'sloth', 'viper', 'tapir', 'zebra', 'bison', 'whale', 'mouse',
    'ratel', 'eland', 'mynah'
}))

# -----------------------------
# 基础工具
# -----------------------------
def _multiset_leq(word: str, letters: List[str]) -> bool:
    return Counter(word) <= Counter(letters)

def letters_of(word: str) -> List[str]:
    return list(word)

def list_len(xs: List) -> int:
    return len(xs)

def anagrams_of(base_word: str) -> List[str]:
    lst = _BASE_TO_ANAGRAMS.get(base_word.lower(), [])
    return sorted(set(lst))

def get_animals_4() -> List[str]:
    return list(_ANIMALS_4)

def get_animals_5() -> List[str]:
    return list(_ANIMALS_5)

def animals_pool_text() -> str:
    four = ', '.join(_ANIMALS_4)
    five = ', '.join(_ANIMALS_5)
    return f'四字动物集合为：{four}\n五字动物集合为：{five}'

# -----------------------------
# 选择基础单词与其变位词
# -----------------------------
def pick_base_word() -> str:
    """
    随机选择一个基础单词：
    - 至少2个常见7字母变位词
    - 至少一种长度在{4,5}的动物可以由其字母构成
    """
    candidates = []
    keys = list(_BASE_TO_ANAGRAMS.keys())
    random.shuffle(keys)
    for bw in keys:
        anas = sorted(set(_BASE_TO_ANAGRAMS[bw]))
        if len(anas) < 2:
            continue
        L = letters_of(bw)
        ok4 = any(_multiset_leq(a, L) for a in _ANIMALS_4)
        ok5 = any(_multiset_leq(a, L) for a in _ANIMALS_5)
        if ok4 or ok5:
            candidates.append(bw)
    if not candidates:
        return 'allergy'
    return random.choice(candidates)

# -----------------------------
# 变位词规则模板相关（仅保留非显见线索规则）
# -----------------------------
def _start_letters(anagrams: List[str]) -> List[str]:
    return sorted(set([w[0] for w in anagrams if w]))

def _end_letters(anagrams: List[str]) -> List[str]:
    return sorted(set([w[-1] for w in anagrams if w]))

def _letters_at_pos(anagrams: List[str], pos: int) -> List[str]:
    # pos 为 1-based
    idx = pos - 1
    if idx < 0 or idx >= 7:
        return []
    return sorted(set([w[idx] for w in anagrams if len(w) > idx]))

def get_smallest_by_start(anagrams: List[str], ch: str) -> str:
    cand = [w for w in anagrams if w.startswith(ch)]
    if not cand:
        raise ValueError('No word starts with the given letter.')
    return sorted(cand)[0]

def get_smallest_by_end(anagrams: List[str], ch: str) -> str:
    cand = [w for w in anagrams if w.endswith(ch)]
    if not cand:
        raise ValueError('No word ends with the given letter.')
    return sorted(cand)[0]

def get_smallest_by_pos(anagrams: List[str], pos: int, ch: str) -> str:
    idx = pos - 1
    cand = [w for w in anagrams if len(w) > idx and w[idx] == ch]
    if not cand:
        raise ValueError('No word has the given letter at the given position.')
    return sorted(cand)[0]

def _feasible_positions_for_pos_rule(anagrams: List[str]) -> List[int]:
    # 返回所有在该位置上可能字母种类>=2的1-based位置
    res = []
    for p in range(1, 8):
        letters = _letters_at_pos(anagrams, p)
        if len(letters) >= 2:
            res.append(p)
    return res

def pick_pos_targets(anagrams: List[str]) -> Tuple[int, int]:
    """
    为 by_pos 规则选择两个不同的可行位置 pos1, pos2（1..7），要求每个位置上至少有两种不同字母。
    若可行位置不足两个，做平滑回退但仍保证生成规则可执行。
    """
    feas = _feasible_positions_for_pos_rule(anagrams)
    if len(feas) >= 2:
        a = random.choice(feas)
        b = random.choice(feas)
        while b == a:
            b = random.choice(feas)
        i1, i2 = (a, b) if a < b else (b, a)
        return i1, i2
    if len(feas) == 1:
        other = feas[0] + 1 if feas[0] < 7 else feas[0] - 1
        if other < 1:
            other = 2
        if other > 7:
            other = 6
        return min(feas[0], other), max(feas[0], other)
    p1 = random.randint(1, 7)
    p2 = random.randint(1, 7)
    while p2 == p1:
        p2 = random.randint(1, 7)
    return min(p1, p2), max(p1, p2)

def pick_pair_diff_pos(anagrams: List[str]) -> Tuple[int, int]:
    """
    选择两个不同的位置 dp1, dp2（1..7），期望在这些位置上变位词字母存在多样性，从而利于形成可行的二元组。
    优先从具有至少两种不同字母的位置中选取两个不同位置；不足时平滑回退为不同随机位置。
    """
    feas = _feasible_positions_for_pos_rule(anagrams)
    if len(feas) >= 2:
        a = random.choice(feas)
        b = random.choice(feas)
        while b == a:
            b = random.choice(feas)
        i1, i2 = (a, b) if a < b else (b, a)
        return i1, i2
    # 退化回退：随机两个不同位置
    p1 = random.randint(1, 7)
    p2 = random.randint(1, 7)
    while p2 == p1:
        p2 = random.randint(1, 7)
    return min(p1, p2), max(p1, p2)

def pick_rule_kind(anagrams: List[str]) -> str:
    """
    仅返回非显见线索规则：
    - by_start：两个不同首字母各取字典序最小
    - by_end：两个不同尾字母各取字典序最小
    - by_pos：两个不同位置与两个不同字母筛选各取字典序最小者
    """
    kinds = []
    if len(_start_letters(anagrams)) >= 2:
        kinds.append('by_start')
    if len(_end_letters(anagrams)) >= 2:
        kinds.append('by_end')
    if len(_feasible_positions_for_pos_rule(anagrams)) >= 2:
        kinds.append('by_pos')
    if not kinds:
        return 'by_pos'
    return random.choice(kinds)

def pick_letter_mode(rule_kind: str, anagrams: List[str]) -> str:
    """
    返回 'start' 或 'end' 或 'pos'
    """
    if rule_kind == 'by_start':
        return 'start'
    if rule_kind == 'by_end':
        return 'end'
    if rule_kind == 'by_pos':
        return 'pos'
    # 兜底
    start_ok = len(_start_letters(anagrams)) >= 2
    end_ok = len(_end_letters(anagrams)) >= 2
    if start_ok and end_ok:
        return random.choice(['start', 'end'])
    if start_ok:
        return 'start'
    if end_ok:
        return 'end'
    return 'pos'

def pick_letter_targets(anagrams: List[str], mode: str) -> Tuple[str, str]:
    """
    老版本接口（start/end），保留供 v2 调用回退。
    """
    pool = _start_letters(anagrams) if mode == 'start' else _end_letters(anagrams)
    if len(pool) < 2:
        alt = _end_letters(anagrams) if mode == 'start' else _start_letters(anagrams)
        if len(alt) < 2:
            pool = _start_letters(anagrams) + _end_letters(anagrams)
            pool = sorted(set(pool))
            if len(pool) < 2:
                return 'a', 'b'
        else:
            pool = alt
    a = random.choice(pool)
    b = random.choice(pool)
    while b == a:
        b = random.choice(pool)
    return tuple(sorted((a, b)))

def pick_letter_targets_v2(anagrams: List[str], mode: str, pos1: int, pos2: int) -> Tuple[str, str]:
    """
    v2版本：支持 'pos' 模式
    """
    if mode == 'pos':
        pool1 = _letters_at_pos(anagrams, pos1)
        pool2 = _letters_at_pos(anagrams, pos2)
        if len(pool1) == 0 or len(pool2) == 0:
            all_letters = sorted(set(''.join(anagrams)))
            if len(all_letters) < 2:
                return 'a', 'b'
            a = random.choice(all_letters)
            b = random.choice(all_letters)
            while b == a:
                b = random.choice(all_letters)
            return tuple(sorted((a, b)))
        a = random.choice(pool1)
        b = random.choice(pool2)
        tries = 0
        while b == a and tries < 10:
            b = random.choice(pool2)
            tries += 1
        if a == b:
            alt2 = [x for x in pool2 if x != a] or pool2
            b = random.choice(alt2)
        return tuple(sorted((a, b)))
    return pick_letter_targets(anagrams, mode)

# -----------------------------
# 候选集与成对选择
# -----------------------------
def _candidates_by_rule(anagrams: List[str],
                        rule_kind: str,
                        ch1: str,
                        ch2: str,
                        pos1: int,
                        pos2: int) -> Tuple[List[str], List[str]]:
    if rule_kind == 'by_start':
        c1 = sorted([w for w in anagrams if w.startswith(ch1)])
        c2 = sorted([w for w in anagrams if w.startswith(ch2)])
    elif rule_kind == 'by_end':
        c1 = sorted([w for w in anagrams if w.endswith(ch1)])
        c2 = sorted([w for w in anagrams if w.endswith(ch2)])
    elif rule_kind == 'by_pos':
        i1 = pos1 - 1
        i2 = pos2 - 1
        c1 = sorted([w for w in anagrams if len(w) > i1 and w[i1] == ch1])
        c2 = sorted([w for w in anagrams if len(w) > i2 and w[i2] == ch2])
    else:
        raise ValueError('Unsupported rule kind.')
    return c1, c2

def select_anagram_pair(anagrams: List[str],
                        rule_kind: str,
                        ch1: str,
                        ch2: str,
                        pos1: int,
                        pos2: int,
                        dp1: int,
                        dp2: int) -> Tuple[str, str]:
    """
    在各自候选集中选出两个不同的变位词，且在 dp1 与 dp2 位置字母分别不同。
    在所有满足条件的二元组中，将二元组内部按字典序升序排序后，选择字典序最小的一对。
    返回 (w1, w2) 保证 w1 < w2（字典序）。
    """
    c1, c2 = _candidates_by_rule(anagrams, rule_kind, ch1, ch2, pos1, pos2)
    if not c1 or not c2:
        raise ValueError('No candidate words for one of the letter constraints.')
    i1 = dp1 - 1
    i2 = dp2 - 1
    valid_pairs = set()
    for a in c1:
        for b in c2:
            if a == b:
                continue
            if len(a) <= max(i1, i2) or len(b) <= max(i1, i2):
                continue
            if a[i1] != b[i1] and a[i2] != b[i2]:
                t = tuple(sorted((a, b)))
                valid_pairs.add(t)
    if not valid_pairs:
        raise ValueError('No valid pair satisfies the position-difference constraints.')
    best = sorted(valid_pairs)[0]
    return best[0], best[1]

def _enumerate_valid_pairs(anagrams: List[str],
                           rule_kind: str,
                           ch1: str,
                           ch2: str,
                           pos1: int,
                           pos2: int,
                           dp1: int,
                           dp2: int) -> List[Tuple[str, str]]:
    """
    列出满足位置差异约束的所有二元组（内部字典序升序，整体按字典序排序）。
    """
    c1, c2 = _candidates_by_rule(anagrams, rule_kind, ch1, ch2, pos1, pos2)
    if not c1 or not c2:
        return []
    i1 = dp1 - 1
    i2 = dp2 - 1
    valid_pairs = set()
    for a in c1:
        for b in c2:
            if a == b:
                continue
            if len(a) <= max(i1, i2) or len(b) <= max(i1, i2):
                continue
            if a[i1] != b[i1] and a[i2] != b[i2]:
                t = tuple(sorted((a, b)))
                valid_pairs.add(t)
    return sorted(valid_pairs)

# -----------------------------
# 动物候选与选择（与题面严格一致）
# -----------------------------
def animal_candidates(letters: List[str], length: int) -> List[str]:
    if length == 4:
        pool = _ANIMALS_4
    elif length == 5:
        pool = _ANIMALS_5
    else:
        return []
    cand = [a for a in pool if _multiset_leq(a, letters)]
    return sorted(set(cand))

def pick_animal_length(letters: List[str]) -> int:
    ok = []
    if animal_candidates(letters, 4):
        ok.append(4)
    if animal_candidates(letters, 5):
        ok.append(5)
    if not ok:
        return 4
    return random.choice(ok)

def pick_animal_pick_rule(letters: List[str], length: int) -> str:
    """
    随机选择动物取法：'min' 或 'max'；若候选仅有一个元素则必为 'min'
    """
    cand = animal_candidates(letters, length)
    if len(cand) <= 1:
        return 'min'
    return random.choice(['min', 'max'])

def _vowel_count(s: str) -> int:
    return sum(1 for ch in s if ch in 'aeiou')

def pick_animal_filter_rule(letters: List[str], length: int) -> str:
    """
    在候选非空前提下选择过滤规则：
    - 若同时存在偶数元音与奇数元音候选，随机选择 'even_vowel' 或 'odd_vowel'
    - 若仅存在其中一种，则选择该种
    - 若均不可区分，则返回 'none'
    """
    cand = animal_candidates(letters, length)
    if not cand:
        return 'none'
    even = [a for a in cand if _vowel_count(a) % 2 == 0]
    odd = [a for a in cand if _vowel_count(a) % 2 == 1]
    if even and odd:
        return random.choice(['even_vowel', 'odd_vowel'])
    if even and not odd:
        return 'even_vowel'
    if odd and not even:
        return 'odd_vowel'
    return 'none'

def animal_filtered_candidates(letters: List[str], length: int, filter_rule: str) -> List[str]:
    cand = animal_candidates(letters, length)
    if filter_rule == 'even_vowel':
        cand = [a for a in cand if _vowel_count(a) % 2 == 0]
    elif filter_rule == 'odd_vowel':
        cand = [a for a in cand if _vowel_count(a) % 2 == 1]
    return sorted(set(cand))

# ------- 扩展：与变位词参数联动的首字母禁止集 --------
def animal_filtered_candidates_ext(letters: List[str],
                                   length: int,
                                   filter_rule: str,
                                   forbid_starts: List[str]) -> List[str]:
    cand = animal_filtered_candidates(letters, length, filter_rule)
    if forbid_starts:
        fs = set(forbid_starts)
        cand = [a for a in cand if a and a[0] not in fs]
    return sorted(set(cand))

def animal_filtered_candidates_ext2(letters: List[str],
                                    length: int,
                                    filter_rule: str,
                                    forbid_starts: List[str],
                                    forbid_letters: List[str]) -> List[str]:
    """
    进一步扩展：在首字母禁集基础上，排除包含 forbid_letters 中任意字母的候选
    """
    cand = animal_filtered_candidates_ext(letters, length, filter_rule, forbid_starts)
    if forbid_letters:
        fl = set(forbid_letters)
        cand = [a for a in cand if not any(ch in fl for ch in a)]
    return sorted(set(cand))

def pick_animal_by_rule_ext(letters: List[str], length: int, pick: str, filter_rule: str) -> str:
    """
    原版本（不含首字母禁止集），保留兼容
    """
    cand = animal_filtered_candidates(letters, length, filter_rule)
    if not cand:
        raise ValueError('No animal candidate for given length after applying the filter rule.')
    if pick == 'max':
        return cand[-1]
    return cand[0]

def pick_animal_by_rule_ext2(letters: List[str],
                             length: int,
                             pick: str,
                             filter_rule: str,
                             forbid_starts: List[str]) -> str:
    """
    扩展版本：先应用过滤规则，再排除首字母在禁止集中的候选，然后按字典序取最小或最大者
    """
    cand = animal_filtered_candidates_ext(letters, length, filter_rule, forbid_starts)
    if not cand:
        raise ValueError('No animal candidate for given length after applying the extended filter rule.')
    if pick == 'max':
        return cand[-1]
    return cand[0]

def pick_animal_forbid_starts(letter_mode: str,
                              ch1: str,
                              ch2: str,
                              letters: List[str],
                              length: int,
                              filter_rule: str) -> List[str]:
    """
    生成首字母禁止集：
    - 默认尝试使用 {ch1, ch2} 作为禁止集（体现与变位词约束的联动）
    - 若应用该禁止集导致候选为空，则回退为 []（无额外首字母约束）
    """
    base_forbid = sorted(set([ch1, ch2]))
    cand_after_filter = animal_filtered_candidates(letters, length, filter_rule)
    if not cand_after_filter:
        return []
    cand_after_forbid = [a for a in cand_after_filter if a and a[0] not in set(base_forbid)]
    if cand_after_forbid:
        return base_forbid
    return []

# -----------------------------
# 规则描述与答案构造（严格遵循题面）
# -----------------------------
def generate_rule_desc_v5(rule_kind: str,
                          ch1: str,
                          ch2: str,
                          letter_mode: str,
                          pos1: int,
                          pos2: int,
                          dp1: int,
                          dp2: int,
                          animal_pick: str,
                          animal_len: int,
                          animal_filter: str,
                          animal_forbid_starts: List[str]) -> str:
    """
    新版本：加入二元组位置差异约束、二元组选择准则、以及动物名不得包含这两个位置字母中的任意一个。
    同时明确：若存在多个满足二元组约束的候选，则按字典序从小到大依次尝试并结合动物规则选择首个可行的二元组。
    进一步加入回退规则：若严格扩展过滤（包含位置字母禁集）下依次尝试所有二元组均无可行动物，则放宽该项禁止，仅保留首字母禁止集与元音过滤，继续按顺序选择第一个可行的二元组。
    """
    parts = []
    # 变位词规则与各自字母约束
    if rule_kind == 'by_start':
        parts.append(f'分别从变位词中选择满足首字母为{ch1}与首字母为{ch2}的两个不同单词')
    elif rule_kind == 'by_end':
        parts.append(f'分别从变位词中选择满足尾字母为{ch1}与尾字母为{ch2}的两个不同单词')
    elif rule_kind == 'by_pos':
        parts.append(f'分别从变位词中选择满足第{pos1}个字母为{ch1}与第{pos2}个字母为{ch2}的两个不同单词')
    # 二元组联动约束与选择准则
    parts.append(f'此外这两个单词在第{dp1}个位置与第{dp2}个位置上的字母分别不同')
    parts.append('若存在多个满足上述条件的二元组则按字典序从小到大依次尝试配合动物规则选择第一个可行的二元组')
    parts.append('上述两个变位词必须来自给定的变位词列表')

    # 动物规则
    pick_text = '最小' if animal_pick == 'min' else '最大'
    if animal_filter == 'even_vowel':
        flt = '仅在可能结果中选择元音字母个数为偶数的候选'
    elif animal_filter == 'odd_vowel':
        flt = '仅在可能结果中选择元音字母个数为奇数的候选'
    else:
        flt = '不对候选进行元音个数过滤'
    parts.append(
        f'动物名称应仅使用基础单词的字母且每个字母的使用次数不超过其在基础单词中的出现次数'
        f'从中挑选正好{animal_len}个字母重排得到一个动物名称首先应用过滤规则：{flt}'
    )
    if animal_forbid_starts:
        forbid_text = '或'.join(sorted(set(animal_forbid_starts)))
        parts.append(f'此外动物名称的首字母不得为{forbid_text}')
    else:
        parts.append('此外动物名称的首字母不作额外限制')
    parts.append(f'同时动物名称不得包含前述两个被选单词在第{dp1}与第{dp2}个位置上出现的字母中的任意一个')
    parts.append(f'随后在所有可能结果中取字典序{pick_text}者')
    # 新增回退规则的公开说明
    parts.append('若按上述要求依次尝试所有二元组后仍无可行动物则放宽上一条禁止仅保留首字母限制与元音过滤继续按顺序选择第一个可行的二元组')
    parts.append('元音定义为 a e i o u')
    return '；'.join(parts)

def compute_answer_v5(anagrams: List[str],
                      rule_kind: str,
                      ch1: str,
                      ch2: str,
                      pos1: int,
                      pos2: int,
                      dp1: int,
                      dp2: int,
                      letters: List[str],
                      animal_len: int,
                      animal_pick: str,
                      animal_filter: str,
                      animal_forbid_starts: List[str]) -> str:
    """
    新版本：两阶段策略
    阶段1：遍历所有满足位置差异约束的二元组（按字典序升序），
           基于 dp1、dp2 提取禁止字母集合，应用扩展动物过滤（首字母禁集 + 位置字母禁集 + 元音过滤），
           找到首个动物候选非空的二元组即返回。
    阶段2（回退规则）：若阶段1无解，则放宽位置字母禁集，仅保留首字母禁止集与元音过滤，
           仍按二元组字典序从小到大选择第一个可行的二元组并返回。
    若仍无动物候选，则抛出异常（此时题干参数本身不可行，应重试生成）。
    """
    pairs = _enumerate_valid_pairs(anagrams, rule_kind, ch1, ch2, pos1, pos2, dp1, dp2)
    if not pairs:
        raise ValueError('No valid pair satisfies the position-difference constraints.')

    # 阶段1：严格扩展过滤（含位置字母禁集）
    for w1, w2 in pairs:
        forbid_letters = sorted(set([w1[dp1 - 1], w1[dp2 - 1], w2[dp1 - 1], w2[dp2 - 1]]))
        cand = animal_filtered_candidates_ext2(letters, animal_len, animal_filter, animal_forbid_starts, forbid_letters)
        if cand:
            a = cand[-1] if animal_pick == 'max' else cand[0]
            return f'[[{w1}, {w2}, {a}]]'

    # 阶段2：放宽位置字母禁集，仅保留首字母禁集与元音过滤
    cand_global = animal_filtered_candidates_ext(letters, animal_len, animal_filter, animal_forbid_starts)
    if cand_global:
        a = cand_global[-1] if animal_pick == 'max' else cand_global[0]
        w1, w2 = pairs[0]
        return f'[[{w1}, {w2}, {a}]]'

    # 若仍无候选，生成失败
    raise ValueError('No animal candidate after applying extended constraints.')

def verify_unique_answer_v7(base_word: str,
                            anagrams: List[str],
                            rule_kind: str,
                            ch1: str,
                            ch2: str,
                            pos1: int,
                            pos2: int,
                            dp1: int,
                            dp2: int,
                            letters: List[str],
                            animal_len: int,
                            animal_pick: str,
                            animal_filter: str,
                            animal_forbid_starts: List[str]) -> bool:
    """
    强化版唯一性验证：
    1）严格复现 compute_answer_v5 的两阶段流程，计算标准答案 ans。
    2）阶段1：找到按字典序的第一个可行动物的二元组（若存在），并构造三元组，必须与 ans 完全一致。
       若在它之前存在其他可行动物的二元组，则判定失败。
    3）若阶段1无解，阶段2：仅保留首字母禁集与元音过滤，选取 pairs[0] 与全局候选，构造三元组并与 ans 比对。
       若全局候选为空，则失败。
    4）返回上述一致性核验结果。
    """
    try:
        ans = compute_answer_v5(anagrams, rule_kind, ch1, ch2, pos1, pos2,
                                dp1, dp2, letters, animal_len, animal_pick,
                                animal_filter, animal_forbid_starts)
    except Exception:
        return False

    # 解析出答案三元组
    # 形式：[[w1, w2, a]]
    try:
        txt = ans.strip()
        inner = txt.strip('[] ')
        # inner like [w1, w2, a]
        inner = inner.strip('[] ')
        parts = [p.strip() for p in inner.split(',')]
        if len(parts) != 3:
            return False
        aw1, aw2, aa = parts[0], parts[1], parts[2]
    except Exception:
        return False

    pairs = _enumerate_valid_pairs(anagrams, rule_kind, ch1, ch2, pos1, pos2, dp1, dp2)
    if not pairs:
        return False

    # 阶段1核验
    stage1_found = False
    for idx, (w1, w2) in enumerate(pairs):
        forbid_letters = sorted(set([w1[dp1 - 1], w1[dp2 - 1], w2[dp1 - 1], w2[dp2 - 1]]))
        cand = animal_filtered_candidates_ext2(letters, animal_len, animal_filter, animal_forbid_starts, forbid_letters)
        if cand:
            stage1_found = True
            a_sel = cand[-1] if animal_pick == 'max' else cand[0]
            # 必须是第一个可行二元组且与答案一致
            if idx != 0:
                # 检查 idx 之前是否存在 cand 非空（存在则违反“第一个可行”）
                for j in range(idx):
                    wj1, wj2 = pairs[j]
                    forb = sorted(set([wj1[dp1 - 1], wj1[dp2 - 1], wj2[dp1 - 1], wj2[dp2 - 1]]))
                    cj = animal_filtered_candidates_ext2(letters, animal_len, animal_filter, animal_forbid_starts, forb)
                    if cj:
                        return False
            return (w1 == aw1 and w2 == aw2 and a_sel == aa)

    # 阶段2核验（阶段1无解）
    if not stage1_found:
        cand_global = animal_filtered_candidates_ext(letters, animal_len, animal_filter, animal_forbid_starts)
        if not cand_global:
            return False
        a_sel = cand_global[-1] if animal_pick == 'max' else cand_global[0]
        w1, w2 = pairs[0]
        return (w1 == aw1 and w2 == aw2 and a_sel == aa)

    return False