# puzzle_6_6.py
import random
import string
from typing import Dict, List, Tuple, Iterable, Optional

VOWELS_DEFAULT = ['A', 'E', 'I', 'O', 'U']
ALL_UPPER = list(string.ascii_uppercase)

def _is_vowel(c: str, vowels: Iterable[str]) -> bool:
    V = set(x.upper() for x in vowels)
    return c.upper() in V

def _random_letter_of_class(is_vowel: bool, vowels: Iterable[str]) -> str:
    V = set(x.upper() for x in vowels)
    if is_vowel:
        pool = list(V)
    else:
        pool = [c for c in ALL_UPPER if c not in V]
    return random.choice(pool)

def _build_word_from_pattern(pattern: List[bool], vowels: Iterable[str]) -> str:
    return ''.join(_random_letter_of_class(flag, vowels) for flag in pattern)

def _hamming_distance(a: str, b: str) -> int:
    return sum(1 for x, y in zip(a, b) if x != y)

def _vowel_count(s: str, vowels: Iterable[str]) -> int:
    V = set(x.upper() for x in vowels)
    return sum(1 for ch in s if ch.upper() in V)

def _validate_locked_positions(s: str, t: str, locked_positions: List[int]) -> bool:
    for i in locked_positions:
        if s[i] != t[i]:
            return False
    return True

def _validate_vowel_constraint(s: str, t: str, vowels: Iterable[str], preserve_mode: str) -> bool:
    if preserve_mode == 'pattern':
        for i in range(len(s)):
            if _is_vowel(s[i], vowels) != _is_vowel(t[i], vowels):
                return False
        return True
    # preserve_mode == 'count'
    return _vowel_count(s, vowels) == _vowel_count(t, vowels)

def _validate_forbidden_last_step_rule(s: str, t: str, forbidden: List[str]) -> bool:
    F = set(x.upper() for x in forbidden)
    cnt = 0
    for i in range(len(s)):
        if s[i] != t[i] and t[i].upper() in F:
            cnt += 1
            if cnt > 1:
                return False
    return True

def _beneficial_swap_exists(a: str, b: str, locked_positions: List[int], vowels: Iterable[str], require_same_class: bool) -> bool:
    n = len(a)
    for i in range(n):
        if i in locked_positions or a[i] == b[i]:
            continue
        for j in range(i + 1, n):
            if j in locked_positions or a[j] == b[j]:
                continue
            if a[i] == b[j] and a[j] == b[i]:
                if require_same_class and (_is_vowel(a[i], vowels) != _is_vowel(a[j], vowels)):
                    continue
                return True
    return False

def min_steps_vowel_preserving(start_word: str, end_word: str, vowels: Iterable[str], forbidden_letter: str) -> int:
    forbidden = [forbidden_letter] if isinstance(forbidden_letter, str) and len(forbidden_letter) == 1 else []
    scenario = {
        'start_word': start_word,
        'end_word': end_word,
        'vowel_set': list(vowels),
        'forbidden_letters': [x.upper() for x in forbidden],
        'locked_positions': [],
        'preserve_mode': 'count',
        'must_visit_checkpoint': False,
        'checkpoint_word': None,
        'allow_one_swap': False
    }
    return compute_min_steps(scenario)

def compute_min_steps(scenario: Dict) -> int:
    s = scenario['start_word'].upper()
    t = scenario['end_word'].upper()
    vowels = scenario.get('vowel_set', VOWELS_DEFAULT)
    forbidden = [c.upper() for c in scenario.get('forbidden_letters', [])]
    locked_positions = scenario.get('locked_positions', [])
    preserve_mode = scenario.get('preserve_mode', 'count')
    must_visit_checkpoint = scenario.get('must_visit_checkpoint', False)
    checkpoint = scenario.get('checkpoint_word', None)
    allow_one_swap = scenario.get('allow_one_swap', False)

    if len(s) != len(t):
        return -1
    if not _validate_locked_positions(s, t, locked_positions):
        return -1
    if not _validate_vowel_constraint(s, t, vowels, preserve_mode):
        return -1
    if not _validate_forbidden_last_step_rule(s, t, forbidden):
        return -1

    # Additional safety: if preserve_mode == 'count' but vowel pattern differs and no swap allowed, unsolvable
    if preserve_mode == 'count':
        pattern_diff = any(_is_vowel(s[i], vowels) != _is_vowel(t[i], vowels) for i in range(len(s)))
        if pattern_diff and not allow_one_swap:
            return -1

    if not must_visit_checkpoint:
        base = _hamming_distance(s, t)
        if base == 0:
            return 0
        if allow_one_swap:
            require_same_class = (preserve_mode == 'pattern')
            if _beneficial_swap_exists(s, t, locked_positions, vowels, require_same_class):
                return max(0, base - 1)
        return base

    # must visit checkpoint
    if checkpoint is None:
        return -1
    c = checkpoint.upper()
    if len(c) != len(s):
        return -1
    F = set(forbidden)
    for ch in c:
        if ch.upper() in F:
            return -1
    if not _validate_locked_positions(s, c, locked_positions):
        return -1
    if not _validate_locked_positions(c, t, locked_positions):
        return -1
    if not _validate_vowel_constraint(s, c, vowels, preserve_mode):
        return -1
    if not _validate_vowel_constraint(c, t, vowels, preserve_mode):
        return -1

    d1 = _hamming_distance(s, c)
    d2 = _hamming_distance(c, t)
    base_total = d1 + d2
    if base_total == 0:
        return 0

    if not allow_one_swap:
        return base_total

    require_same_class = (preserve_mode == 'pattern')
    reduce1 = _beneficial_swap_exists(s, c, locked_positions, vowels, require_same_class)
    reduce2 = _beneficial_swap_exists(c, t, locked_positions, vowels, require_same_class)
    if reduce1 or reduce2:
        return max(0, base_total - 1)
    return base_total

def _try_pick_letter_same_class(exclude: List[str], is_vowel: bool, vowels: Iterable[str]) -> Optional[str]:
    V = set(x.upper() for x in vowels)
    if is_vowel:
        pool = [x for x in V if x.upper() not in set(e.upper() for e in exclude)]
    else:
        pool = [c for c in ALL_UPPER if c not in V and c.upper() not in set(e.upper() for e in exclude)]
    if not pool:
        return None
    return random.choice(pool)

def gen_vowel_puzzle(word_len: int) -> Dict:
    vowels = VOWELS_DEFAULT[:]
    tries = 0
    while tries < 120:
        tries += 1
        L = int(word_len)
        pattern = [random.random() < 0.4 for _ in range(L)]
        s = _build_word_from_pattern(pattern, vowels)

        # 锁定位：0~2个（长度小可为0~1）
        lock_count = random.choice([0, 1]) if L < 5 else random.choice([0, 1, 2])
        locked_positions = sorted(random.sample(range(L), k=lock_count)) if lock_count > 0 else []

        changeable_positions = [i for i in range(L) if i not in locked_positions]
        if not changeable_positions:
            continue

        # 控制最小变化位数：L>=5时至少3处，否则至少2处
        min_changes = 2 if L <= 4 else 3
        max_changes = len(changeable_positions)
        if max_changes < 1:
            continue
        if max_changes < min_changes:
            min_changes = max(1, max_changes)
        change_count = random.randint(min_changes, max_changes)
        change_positions = sorted(random.sample(changeable_positions, k=change_count))

        # 构造目标词，保持每个位置的元音/辅音类别
        t_list = list(s)
        for i in change_positions:
            is_v = pattern[i]
            cand = _random_letter_of_class(is_v, vowels)
            for _ in range(50):
                if cand != s[i]:
                    break
                cand = _random_letter_of_class(is_v, vowels)
            t_list[i] = cand
        t = ''.join(t_list)

        # 禁用字母：增加出现概率，同时不破坏可行性
        forbid_size = random.choice([0, 1, 2, 1])
        forbidden_letters: List[str] = []
        include_forbidden_in_target = (forbid_size > 0) and (random.random() < 0.6) and (len(change_positions) >= 1)
        if include_forbidden_in_target:
            pos = random.choice(change_positions)
            target_letter = t[pos]
            forbidden_letters = [target_letter]
            extra_pool = [c for c in ALL_UPPER if c != target_letter]
            random.shuffle(extra_pool)
            while len(forbidden_letters) < forbid_size and extra_pool:
                c = extra_pool.pop()
                if c not in forbidden_letters and c not in t:
                    forbidden_letters.append(c)
        else:
            pool = ALL_UPPER[:]
            random.shuffle(pool)
            while len(forbidden_letters) < forbid_size and pool:
                c = pool.pop()
                if c not in t:
                    forbidden_letters.append(c)

        preserve_mode = random.choice(['count', 'pattern'])

        # 基础校验
        if not _validate_locked_positions(s, t, locked_positions):
            continue
        if not _validate_vowel_constraint(s, t, vowels, preserve_mode):
            continue
        if not _validate_forbidden_last_step_rule(s, t, forbidden_letters):
            continue

        # 允许一次双换步：提升复杂度
        allow_one_swap = random.random() < 0.6

        # 中继词：提升复杂度（若能成功构造）
        must_visit_checkpoint = (random.random() < 0.5) and (L >= 4)
        checkpoint_word: Optional[str] = None
        if must_visit_checkpoint:
            c_list = list(s)
            num_c_changes = random.randint(1, min(2, len(change_positions)))
            c_positions = sorted(random.sample(change_positions, k=num_c_changes))
            ok = True
            for i in c_positions:
                is_v = pattern[i]
                cand = None
                for _ in range(60):
                    cand = _try_pick_letter_same_class([s[i], t[i]] + forbidden_letters, is_v, vowels)
                    if cand is None:
                        break
                    if cand != s[i] and cand != t[i] and cand.upper() not in set(x.upper() for x in forbidden_letters):
                        break
                if cand is None:
                    ok = False
                    break
                c_list[i] = cand
            if not ok:
                must_visit_checkpoint = False
            else:
                c = ''.join(c_list)
                if c == s or c == t:
                    must_visit_checkpoint = False
                else:
                    if not _validate_locked_positions(s, c, locked_positions):
                        must_visit_checkpoint = False
                    elif not _validate_locked_positions(c, t, locked_positions):
                        must_visit_checkpoint = False
                    elif not _validate_vowel_constraint(s, c, vowels, preserve_mode):
                        must_visit_checkpoint = False
                    elif not _validate_vowel_constraint(c, t, vowels, preserve_mode):
                        must_visit_checkpoint = False
                    else:
                        F = set(x.upper() for x in forbidden_letters)
                        if any(ch.upper() in F for ch in c):
                            must_visit_checkpoint = False
                        else:
                            checkpoint_word = c

        # 规则文本（与算法保持一致）
        rule_lines = []
        rule_lines.append(f"- 位置从1开始计数")
        rule_lines.append(f"- 元音字母集合为 {' '.join(vowels)}")
        if allow_one_swap:
            rule_lines.append('- 每一步只改动一个位置 可在任意一步至多使用一次双换步 将两个不同位置的字母在同一步互换')
        else:
            rule_lines.append('- 每一步只改动一个位置')
        if preserve_mode == 'pattern':
            rule_lines.append('- 各位置的元音辅音类别在整个过程保持不变 被修改的位置也必须替换为同类字母')
        else:
            rule_lines.append('- 每一步操作后整词的元音总数与起点相同 因此单步修改时被改位置必须在同类字母内变更')
        if forbidden_letters:
            rule_lines.append(f"- 中间词不得包含以下禁用字母 {' '.join(forbidden_letters)}")
            rule_lines.append('- 若目标词包含禁用字母 则这些目标位置至多有1个 且该字母只能在最后一步引入')
        else:
            rule_lines.append('- 本题没有禁用字母')
        if locked_positions:
            locks = [f"{i+1}位为{s[i]}" for i in locked_positions]
            rule_lines.append(f"- 以下位置被锁定不能修改 {' '.join(locks)}")
        if must_visit_checkpoint and checkpoint_word is not None:
            rule_lines.append(f"- 路径中必须至少一次出现以下中继词 {checkpoint_word}")
        if allow_one_swap:
            swap_line = '- 若双换步涉及禁用字母则该步必须作为最后一步'
            rule_lines.append(swap_line)

        rule_desc = '\n'.join(rule_lines)
        answer_example = '5'

        scenario = {
            'start_word': s,
            'end_word': t,
            'vowel_set': vowels[:],
            'forbidden_letters': [x.upper() for x in forbidden_letters],
            'locked_positions': locked_positions[:],
            'preserve_mode': preserve_mode,
            'must_visit_checkpoint': must_visit_checkpoint,
            'checkpoint_word': checkpoint_word if must_visit_checkpoint else None,
            'allow_one_swap': allow_one_swap,
            'rule_desc': rule_desc,
            'answer_example': answer_example
        }

        # 质量门槛：步数下限与约束复合度
        ans = compute_min_steps(scenario)
        if not isinstance(ans, int) or ans < 0:
            continue
        features = 0
        if forbidden_letters:
            features += 1
        if locked_positions:
            features += 1
        if must_visit_checkpoint and checkpoint_word:
            features += 1
        if allow_one_swap:
            features += 1
        if ans >= (2 if L <= 4 else 3) and features >= 2:
            return scenario

    # 兜底方案（仍保证基本一致性和可解性）
    L = max(4, int(word_len))
    pattern = [True if i % 2 == 0 else False for i in range(L)]
    s = _build_word_from_pattern(pattern, VOWELS_DEFAULT)
    t_list = list(s)
    for i in range(min(2, L)):
        t_list[i] = _random_letter_of_class(pattern[i], VOWELS_DEFAULT)
        for _ in range(20):
            if t_list[i] != s[i]:
                break
            t_list[i] = _random_letter_of_class(pattern[i], VOWELS_DEFAULT)
    t = ''.join(t_list)
    forbidden_letters = ['Z']
    rule_lines = []
    rule_lines.append(f"- 位置从1开始计数")
    rule_lines.append(f"- 元音字母集合为 {' '.join(VOWELS_DEFAULT)}")
    rule_lines.append('- 每一步只改动一个位置')
    rule_lines.append('- 每一步操作后整词的元音总数与起点相同 因此单步修改时被改位置必须在同类字母内变更')
    rule_lines.append(f"- 中间词不得包含以下禁用字母 {' '.join(forbidden_letters)}")
    rule_lines.append('- 若目标词包含禁用字母 则这些目标位置至多有1个 且该字母只能在最后一步引入')
    rule_desc = '\n'.join(rule_lines)
    return {
        'start_word': s,
        'end_word': t,
        'vowel_set': VOWELS_DEFAULT[:],
        'forbidden_letters': forbidden_letters,
        'locked_positions': [],
        'preserve_mode': 'count',
        'must_visit_checkpoint': False,
        'checkpoint_word': None,
        'allow_one_swap': False,
        'rule_desc': rule_desc,
        'answer_example': '4'
    }

def is_unique_puzzle(scenario: Dict) -> bool:
    try:
        ans = compute_min_steps(scenario)
        if not isinstance(ans, int) or ans < 0:
            return False

        # 质量与难度门槛
        s = scenario['start_word'].upper()
        t = scenario['end_word'].upper()
        L = len(s)
        min_required = 2 if L <= 4 else 3
        if ans < min_required:
            return False

        features = 0
        if scenario.get('forbidden_letters', []):
            features += 1
        if scenario.get('locked_positions', []):
            features += 1
        if scenario.get('must_visit_checkpoint', False) and scenario.get('checkpoint_word'):
            features += 1
        if scenario.get('allow_one_swap', False):
            features += 1
        if features < 2:
            return False

        # 基本一致性检查
        preserve_mode = scenario.get('preserve_mode', 'count')
        vowels = scenario.get('vowel_set', VOWELS_DEFAULT)
        if not _validate_locked_positions(s, t, scenario.get('locked_positions', [])):
            return False
        if not _validate_vowel_constraint(s, t, vowels, preserve_mode):
            return False
        if not _validate_forbidden_last_step_rule(s, t, scenario.get('forbidden_letters', [])):
            return False

        # 严格的最短步数一致性断言
        locked_positions = scenario.get('locked_positions', [])
        allow_one_swap = scenario.get('allow_one_swap', False)
        must_visit_checkpoint = scenario.get('must_visit_checkpoint', False)
        require_same_class = (preserve_mode == 'pattern')

        if not must_visit_checkpoint:
            base = _hamming_distance(s, t)
            # 不允许双换步，答案应等于base
            if not allow_one_swap:
                if ans != base:
                    return False
            else:
                # 允许双换步，答案应等于base或base-1，且与是否存在可减一步的互换严格一致
                can_reduce = _beneficial_swap_exists(s, t, locked_positions, vowels, require_same_class)
                if can_reduce:
                    if ans != max(0, base - 1):
                        return False
                else:
                    if ans != base:
                        return False
        else:
            c = scenario.get('checkpoint_word', None)
            if not c:
                return False
            c = c.upper()
            d1 = _hamming_distance(s, c)
            d2 = _hamming_distance(c, t)
            base_total = d1 + d2
            if not allow_one_swap:
                if ans != base_total:
                    return False
            else:
                reduce1 = _beneficial_swap_exists(s, c, locked_positions, vowels, require_same_class)
                reduce2 = _beneficial_swap_exists(c, t, locked_positions, vowels, require_same_class)
                can_reduce_total = reduce1 or reduce2
                if can_reduce_total:
                    if ans != max(0, base_total - 1):
                        return False
                else:
                    if ans != base_total:
                        return False

        return True
    except Exception:
        return False