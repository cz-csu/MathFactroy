# puzzle_6_7.py
import random
from collections import deque
from typing import List, Dict, Set, Tuple, Optional

UPPER = [chr(ord('A') + i) for i in range(26)]

def _normalize_words(words: List[str]) -> List[str]:
    return [w.strip().upper() for w in words if isinstance(w, str) and len(w.strip()) > 0]

def _same_pos_count(a: str, b: str) -> int:
    if len(a) != len(b):
        return -1
    cnt = 0
    for ca, cb in zip(a, b):
        if ca == cb:
            cnt += 1
    return cnt

def _diff_positions(a: str, b: str) -> List[int]:
    if len(a) != len(b):
        return []
    return [i for i, (ca, cb) in enumerate(zip(a, b)) if ca != cb]

def _letters_freq(words: List[str]) -> Dict[str, int]:
    freq: Dict[str, int] = {}
    for w in words:
        for ch in w:
            freq[ch] = freq.get(ch, 0) + 1
    return freq

def _violates_intermediate(word: str,
                           rules: Dict,
                           start_word: str,
                           is_end: bool) -> bool:
    # 中间词限制（终点不受中间词限制）
    if is_end:
        return False
    forbidden_any: List[str] = rules.get('forbidden_any', [])
    if forbidden_any:
        s_forbidden = set(forbidden_any)
        for ch in word:
            if ch in s_forbidden:
                return True
    forbidden_by_pos: Dict[int, List[str]] = rules.get('forbidden_by_pos', {})
    if forbidden_by_pos:
        for pos, letters in forbidden_by_pos.items():
            if 0 <= pos < len(word):
                if word[pos] in letters:
                    return True
    allowed_any: List[str] = rules.get('allowed_any', [])
    if allowed_any:
        s_allowed = set(allowed_any)
        for ch in word:
            if ch not in s_allowed:
                return True
    return False

def _violates_locked(word: str, rules: Dict, start_word: str) -> bool:
    # 锁定位置：该位置字母必须与起点一致
    locked_positions: List[int] = rules.get('locked_positions', [])
    if not locked_positions:
        return False
    for p in locked_positions:
        if 0 <= p < len(word):
            if word[p] != start_word[p]:
                return True
    return False

def _valid_transition(prev: str, nxt: str, rules: Dict) -> bool:
    # 检查局部步进约束（变更字母数范围、位置限制、连续块、映射等）
    if len(prev) != len(nxt) or prev == nxt:
        return False

    same = _same_pos_count(prev, nxt)
    if same < 0:
        return False
    diff_positions = _diff_positions(prev, nxt)
    diff = len(diff_positions)

    same_min: int = int(rules.get('same_min', 0))
    same_max: Optional[int] = rules.get('same_max', None)
    diff_min: int = int(rules.get('diff_min', 1))
    diff_max: int = int(rules.get('diff_max', max(1, len(prev) - same_min)))

    if same < same_min:
        return False
    if same_max is not None and same > same_max:
        return False
    if diff < diff_min or diff > diff_max:
        return False

    change_whitelist: List[int] = rules.get('change_positions_whitelist', [])
    if change_whitelist:
        s_white = set(change_whitelist)
        for p in diff_positions:
            if p not in s_white:
                return False

    change_forbidden: List[int] = rules.get('change_positions_forbidden', [])
    if change_forbidden:
        s_forb = set(change_forbidden)
        for p in diff_positions:
            if p in s_forb:
                return False

    if rules.get('diff_contiguous_block', False):
        if diff > 1:
            sorted_pos = sorted(diff_positions)
            for i in range(1, len(sorted_pos)):
                if sorted_pos[i] != sorted_pos[i - 1] + 1:
                    return False

    transition_map: Dict[str, List[str]] = rules.get('transition_map', {})
    if transition_map:
        for p in diff_positions:
            ch_from = prev[p]
            ch_to = nxt[p]
            if ch_from in transition_map:
                allowed_list = transition_map[ch_from]
                # 非空列表代表仅允许列出的目标
                if len(allowed_list) > 0 and ch_to not in allowed_list:
                    return False

    return True

def _count_shortest_paths(start_word: str,
                          end_word: str,
                          word_list: List[str],
                          rules: Dict) -> Tuple[int, int]:
    # BFS计算最短步数，支持可选检查点与步变更奇偶约束
    start = start_word.strip().upper()
    end = end_word.strip().upper()
    words = set(_normalize_words(word_list))
    if start not in words:
        words.add(start)
    if end not in words:
        words.add(end)
    if len(start) != len(end):
        return (-1, 0)

    parity_mode: str = str(rules.get('parity_mode', 'none'))
    first_parity: str = str(rules.get('first_parity', 'even'))  # 用于 alt
    mandatory_visit: List[str] = [w.strip().upper() for w in rules.get('mandatory_visit', []) if isinstance(w, str)]
    anchors = [w for w in mandatory_visit if w in words and w not in (start, end)]
    anchor_index: Dict[str, int] = {w: i for i, w in enumerate(anchors)}
    target_mask = (1 << len(anchors)) - 1

    def parity_of_step(prev: str, nxt: str) -> int:
        diff = len(_diff_positions(prev, nxt))
        return diff % 2

    def parity_allowed(cur_parity: int, step_parity: int, steps_done: int) -> bool:
        if parity_mode == 'none':
            return True
        if parity_mode == 'fixed_even':
            return step_parity == 0
        if parity_mode == 'fixed_odd':
            return step_parity == 1
        if parity_mode == 'alt':
            if cur_parity == -1:
                req = 0 if first_parity == 'even' else 1
                return step_parity == req
            return step_parity != cur_parity
        return True

    dist: Dict[Tuple[str, int, int], int] = {}
    paths: Dict[Tuple[str, int, int], int] = {}
    q = deque()

    init_parity = -1
    init_mask = 0
    dist[(start, init_parity, init_mask)] = 0
    paths[(start, init_parity, init_mask)] = 1
    q.append((start, init_parity, init_mask))

    expansions = 0
    expansions_cap = max(120000, len(words) * 400)

    while q:
        cur_word, cur_parity, cur_mask = q.popleft()
        cur_dist = dist[(cur_word, cur_parity, cur_mask)]
        expansions += 1
        if expansions > expansions_cap:
            return (-1, 0)

        for w in words:
            if w == cur_word:
                continue
            is_end = (w == end)

            if _violates_locked(w, rules, start):
                continue
            if _violates_intermediate(w, rules, start, is_end):
                continue
            if not _valid_transition(cur_word, w, rules):
                continue

            step_parity = parity_of_step(cur_word, w)
            if not parity_allowed(cur_parity, step_parity, cur_dist):
                continue

            new_mask = cur_mask
            if w in anchor_index:
                new_mask = new_mask | (1 << anchor_index[w])

            new_state = (w, step_parity if parity_mode != 'none' else cur_parity, new_mask)

            if new_state not in dist:
                dist[new_state] = cur_dist + 1
                paths[new_state] = paths[(cur_word, cur_parity, cur_mask)]
                q.append(new_state)
            elif dist[new_state] == cur_dist + 1:
                paths[new_state] += paths[(cur_word, cur_parity, cur_mask)]

    all_states_at_end = [(state, d) for state, d in dist.items() if state[0] == end and state[2] == target_mask]
    if not all_states_at_end:
        return (-1, 0)
    min_steps = min(d for _, d in all_states_at_end)
    total_paths = sum(paths[state] for state, d in all_states_at_end if d == min_steps)
    return (min_steps, total_paths)

def compute_min_steps(start_word: str,
                      end_word: str,
                      word_list: List[str],
                      rules: Dict) -> int:
    steps, _ = _count_shortest_paths(start_word, end_word, word_list, rules)
    return steps

def validate_instance(start_word: str,
                      end_word: str,
                      word_list: List[str],
                      rules: Dict) -> bool:
    # 基础一致性检查：起终点必须在词表中且等长
    s = start_word.strip().upper()
    e = end_word.strip().upper()
    words = set(_normalize_words(word_list))
    if s not in words or e not in words:
        return False
    if len(s) != len(e):
        return False

    # 锁定位置一致性（仅在启用时检查）
    locked_positions: List[int] = rules.get('locked_positions', [])
    for p in locked_positions:
        if p < 0 or p >= len(s) or s[p] != e[p]:
            return False

    # 额外一致性：若设置固定或交替奇偶但 diff_max 为 1，则不合理
    parity_mode = str(rules.get('parity_mode', 'none'))
    diff_max = int(rules.get('diff_max', 1))
    if parity_mode in ('fixed_even', 'fixed_odd', 'alt') and diff_max < 2:
        return False

    min_steps, count = _count_shortest_paths(start_word, end_word, word_list, rules)
    if min_steps < 1 or min_steps > 20:
        return False
    return count == 1

def _sample_pos_letter_sets(word_len: int) -> List[List[str]]:
    # 每个位置采样3到5个字母，词表紧凑可读
    pos_sets: List[List[str]] = []
    for _ in range(word_len):
        size = random.randint(3, 5)
        pos_sets.append(random.sample(UPPER, size))
    return pos_sets

def _sample_random_word(pos_sets: List[List[str]]) -> str:
    return ''.join(random.choice(pos_sets[i]) for i in range(len(pos_sets)))

def _build_words(pos_sets: List[List[str]], vocab_target: int) -> List[str]:
    words_set: Set[str] = set()
    attempts = 0
    max_attempts = vocab_target * 40
    while len(words_set) < vocab_target and attempts < max_attempts:
        attempts += 1
        words_set.add(_sample_random_word(pos_sets))
    for _ in range(vocab_target * 4):
        if len(words_set) >= vocab_target:
            break
        words_set.add(_sample_random_word(pos_sets))
    return list(words_set)

def _rules_text(rules: Dict) -> str:
    # 根据实际启用的约束生成简洁中文规则文本
    parts: List[str] = []
    # 基础且不可省略的规则：每一步得到的新词必须在词表中
    parts.append("每一步得到的新词必须在给定词表中")

    diff_min = int(rules.get('diff_min', 1))
    diff_max = int(rules.get('diff_max', 1))
    if diff_min == 1 and diff_max == 1:
        parts.append("每一步必须恰好改变 1 个字母")
    else:
        parts.append(f"每一步改变的字母数量在 {diff_min} 到 {diff_max} 之间")

    parity_mode = str(rules.get('parity_mode', 'none'))
    first_parity = str(rules.get('first_parity', 'even'))
    if parity_mode != 'none':
        if parity_mode == 'fixed_even':
            parts.append("每一步必须改变偶数个字母")
        elif parity_mode == 'fixed_odd':
            parts.append("每一步必须改变奇数个字母")
        elif parity_mode == 'alt':
            parts.append(f"每一步的字母改变奇偶需交替 首步为{'偶数' if first_parity == 'even' else '奇数'}个字母变化")

    locked_positions = rules.get('locked_positions', [])
    if locked_positions:
        human_pos = ' '.join([str(p + 1) for p in sorted(locked_positions)])
        parts.append(f"以下位置字母始终与起点一致 位置编号从1开始 {human_pos}")

    whitelist = rules.get('change_positions_whitelist', [])
    if whitelist:
        human_pos = ' '.join([str(p + 1) for p in sorted(whitelist)])
        parts.append(f"仅允许在以下位置进行变更 位置编号从1开始 {human_pos}")

    forb = rules.get('change_positions_forbidden', [])
    if forb:
        human_pos = ' '.join([str(p + 1) for p in sorted(forb)])
        parts.append(f"以下位置不得进行变更 位置编号从1开始 {human_pos}")

    if rules.get('diff_contiguous_block', False) and diff_max > 1:
        parts.append("若一次改变多个字母 则这些位置必须连续")

    mandatory_visit = rules.get('mandatory_visit', [])
    if mandatory_visit:
        parts.append(f"路径必须经过以下检查点 {' '.join([w.strip().upper() for w in mandatory_visit])}")

    forbidden_any = rules.get('forbidden_any', [])
    forbidden_by_pos = rules.get('forbidden_by_pos', {})
    allowed_any = rules.get('allowed_any', [])

    inter_restrict = False

    if forbidden_any:
        inter_restrict = True
        parts.append(f"中间词不得包含以下任意字母 {' '.join(forbidden_any)}")

    if forbidden_by_pos:
        inter_restrict = True
        items = []
        for p in sorted(forbidden_by_pos.keys()):
            items.append(f"{p+1}:{' '.join(sorted(forbidden_by_pos[p]))}")
        parts.append(f"中间词在下列位置不得使用指定字母 {', '.join(items)}")

    if allowed_any:
        inter_restrict = True
        parts.append(f"中间词在所有位置只能使用以下字母 {' '.join(sorted(allowed_any))}")

    if inter_restrict:
        parts.append("上述关于中间词的限制不作用于终点")

    transition_map: Dict[str, List[str]] = rules.get('transition_map', {})
    if transition_map:
        segs = []
        for k in sorted(transition_map.keys()):
            vlist = transition_map[k]
            if vlist:
                v = ' 或 '.join(vlist)
                segs.append(f"{k}→{v}")
            else:
                segs.append(f"{k}→")
        parts.append(f"字母变更限制 若原字母为以下之一 则仅可变更为所列目标 {', '.join(segs)}")

    return '；'.join(parts) if parts else "每一步得到的新词必须在给定词表中；每一步必须恰好改变 1 个字母"

def _active_constraints_count(rules: Dict) -> int:
    cnt = 0
    if str(rules.get('parity_mode', 'none')) != 'none':
        cnt += 1
    if rules.get('locked_positions', []):
        cnt += 1
    if rules.get('change_positions_whitelist', []):
        cnt += 1
    if rules.get('change_positions_forbidden', []):
        cnt += 1
    if rules.get('diff_contiguous_block', False) and int(rules.get('diff_max', 1)) > 1:
        cnt += 1
    if rules.get('transition_map', {}):
        cnt += 1
    if rules.get('mandatory_visit', []):
        cnt += 1
    if rules.get('forbidden_any', []):
        cnt += 1
    if rules.get('forbidden_by_pos', {}):
        cnt += 1
    if rules.get('allowed_any', []):
        cnt += 1
    return cnt

def _try_augment_constraints(rules: Dict,
                             start: str,
                             end: str,
                             words: List[str],
                             word_len: int) -> Dict:
    # 若约束类别数不足2，尝试增加一到两类简单而有效的约束
    # 尝试顺序尽量避免冲突
    def add_locked():
        matches = [i for i in range(word_len) if start[i] == end[i]]
        if matches and not rules.get('locked_positions'):
            rules['locked_positions'] = [random.choice(matches)]
            return True
        return False

    def add_mandatory_visit():
        cands = [w for w in words if w not in (start, end)]
        if cands and not rules.get('mandatory_visit'):
            rules['mandatory_visit'] = [random.choice(cands)]
            return True
        return False

    def add_whitelist_or_forbidden():
        cand_pos = list(range(word_len))
        for p in rules.get('locked_positions', []):
            if p in cand_pos:
                cand_pos.remove(p)
        if not cand_pos:
            return False
        k = 1 if word_len <= 4 else random.choice([1, 2])
        choice = random.choice(['white', 'black'])
        if choice == 'white' and not rules.get('change_positions_whitelist'):
            rules['change_positions_whitelist'] = sorted(random.sample(cand_pos, min(k, len(cand_pos))))
            return True
        if choice == 'black' and not rules.get('change_positions_forbidden'):
            rules['change_positions_forbidden'] = sorted(random.sample(cand_pos, min(k, len(cand_pos))))
            return True
        return False

    def add_parity_or_block():
        # 若允许最多2字母变化则更适合添加奇偶或连续块
        if int(rules.get('diff_max', 1)) >= 2 and str(rules.get('parity_mode', 'none')) == 'none':
            rules['parity_mode'] = random.choice(['fixed_even', 'alt'])
            rules['first_parity'] = random.choice(['even', 'odd'])
            return True
        if int(rules.get('diff_max', 1)) >= 2 and not rules.get('diff_contiguous_block', False):
            rules['diff_contiguous_block'] = True
            return True
        return False

    def add_transition_map():
        if not rules.get('transition_map'):
            src_ch = random.choice(UPPER)
            tgt_pool = [ch for ch in UPPER if ch != src_ch]
            rules['transition_map'] = {src_ch: sorted(random.sample(tgt_pool, min(2, len(tgt_pool))))}
            return True
        return False

    def add_forbidden_any_or_by_pos():
        # 避免禁止起终点字母
        if not rules.get('forbidden_any'):
            pool = [ch for ch in UPPER if ch not in set(start + end)]
            if pool:
                rules['forbidden_any'] = sorted(random.sample(pool, min(2, len(pool))))
                return True
        if not rules.get('forbidden_by_pos'):
            p = random.randrange(word_len)
            ban_pool = [ch for ch in UPPER if ch not in (start[p], end[p])]
            if ban_pool:
                rules['forbidden_by_pos'] = {p: sorted(random.sample(ban_pool, min(2, len(ban_pool))))}
                return True
        return False

    def add_allowed_any():
        # 从词表中选取高频字母作为中间词允许集合，确保包含起终点用到的字母
        if rules.get('allowed_any'):
            return False
        freq = _letters_freq(words)
        if not freq:
            return False
        # 选取排名靠前的若干个字母（8~12），并并入起终点用到的字母，去重
        sorted_letters = [ch for ch, _ in sorted(freq.items(), key=lambda x: (-x[1], x[0]))]
        k = min(max(8, random.randint(8, 12)), len(sorted_letters))
        allow_set = set(sorted_letters[:k])
        for ch in start + end:
            allow_set.add(ch)
        rules['allowed_any'] = sorted(allow_set)
        return True

    attempts = 0
    while _active_constraints_count(rules) < 2 and attempts < 6:
        attempts += 1
        # 随机排列尝试顺序，尽量多样化
        actions = [add_locked, add_mandatory_visit, add_whitelist_or_forbidden,
                   add_parity_or_block, add_transition_map, add_forbidden_any_or_by_pos, add_allowed_any]
        random.shuffle(actions)
        for act in actions:
            if _active_constraints_count(rules) >= 2:
                break
            act()

    return rules

def generate_puzzle_instance(word_len: int,
                             vocab_target: int,
                             target_steps_min: int,
                             target_steps_max: int) -> Dict:
    """
    逆向生成：
    - 词表适中（18~36）
    - 基础规则：每步恰改1个字母（或少量实例放宽至最多2个）
    - 引入附加约束（必经检查点、位置锁定、位置白/黑名单、两字母变化及奇偶/连续要求、字母变更映射、中间词限制等）
    - 保证唯一最短路径，步数在目标范围内
    - 强制至少两类附加约束启用，确保逻辑深度
    """
    tries_total = 1000
    for _ in range(tries_total):
        pos_sets = _sample_pos_letter_sets(word_len)
        words = _build_words(pos_sets, vocab_target)
        if len(words) < 2:
            continue
        start = random.choice(words)
        end = random.choice(words)
        guard = 50
        while end == start and guard > 0:
            end = random.choice(words)
            guard -= 1
        if start == end:
            continue

        # 默认：一步恰改1个字母
        diff_min = 1
        diff_max = 1
        same_min = word_len - 1
        same_max = word_len - 1

        parity_mode = 'none'
        first_parity = 'even'
        diff_contiguous_block = False

        # 以一定概率允许每步改变至多2个字母，并可能启用奇偶或交替模式、连续块约束
        if random.random() < 0.25:
            diff_min = 1
            diff_max = 2
            same_min = word_len - 2
            same_max = word_len - 1
            if random.random() < 0.5:
                parity_mode = 'fixed_even'
            elif random.random() < 0.5:
                parity_mode = 'alt'
                first_parity = 'even' if random.random() < 0.5 else 'odd'
            diff_contiguous_block = (random.random() < 0.5)

        # 30% 概率加入一个必经检查点
        mandatory_visit: List[str] = []
        if random.random() < 0.3:
            cands = [w for w in words if w not in (start, end)]
            if cands:
                mandatory_visit = [random.choice(cands)]

        # 位置锁定：仅选择起终点相同字母的位置
        locked_positions: List[int] = []
        if random.random() < 0.25:
            matches = [i for i in range(word_len) if start[i] == end[i]]
            if matches:
                locked_positions = [random.choice(matches)]

        # 位置白名单/黑名单（避免与锁定冲突）
        change_positions_whitelist: List[int] = []
        change_positions_forbidden: List[int] = []
        if random.random() < 0.2:
            k = 1 if word_len <= 4 else random.choice([1, 2])
            cand_pos = list(range(word_len))
            if locked_positions:
                cand_pos = [p for p in cand_pos if p not in locked_positions]
            if cand_pos:
                change_positions_whitelist = sorted(random.sample(cand_pos, min(k, len(cand_pos))))
        elif random.random() < 0.2:
            k = 1 if word_len <= 4 else random.choice([1, 2])
            cand_pos = list(range(word_len))
            if locked_positions:
                cand_pos = [p for p in cand_pos if p not in locked_positions]
            if cand_pos:
                change_positions_forbidden = sorted(random.sample(cand_pos, min(k, len(cand_pos))))

        # 中间词按位置禁止个别字母（不禁止起终点字母）
        forbidden_by_pos: Dict[int, List[str]] = {}
        if random.random() < 0.2:
            p = random.randrange(word_len)
            ban_pool = [ch for ch in UPPER if ch not in (start[p], end[p])]
            if ban_pool:
                forbidden_by_pos[p] = sorted(random.sample(ban_pool, min(2, len(ban_pool))))

        # 中间词不得包含某些字母（避免禁止起终点字母）
        forbidden_any: List[str] = []
        if random.random() < 0.2:
            ban_pool = [ch for ch in UPPER if ch not in set(start + end)]
            if ban_pool:
                forbidden_any = sorted(random.sample(ban_pool, min(2, len(ban_pool))))

        # 字母变更映射（轻量）
        transition_map: Dict[str, List[str]] = {}
        if random.random() < 0.2:
            src_ch = random.choice(UPPER)
            tgt_pool = [ch for ch in UPPER if ch != src_ch]
            transition_map[src_ch] = sorted(random.sample(tgt_pool, min(2, len(tgt_pool))))

        rules = {
            'same_min': same_min,
            'same_max': same_max,
            'diff_min': diff_min,
            'diff_max': diff_max,
            'forbidden_any': forbidden_any,
            'forbidden_by_pos': forbidden_by_pos,
            'allowed_any': [],
            'locked_positions': locked_positions,
            'change_positions_whitelist': change_positions_whitelist,
            'change_positions_forbidden': change_positions_forbidden,
            'diff_contiguous_block': diff_contiguous_block,
            'transition_map': transition_map,
            'parity_mode': parity_mode,
            'first_parity': first_parity,
            'mandatory_visit': mandatory_visit
        }

        # 强制至少两类附加约束
        rules = _try_augment_constraints(rules, start, end, words, word_len)

        steps, num_paths = _count_shortest_paths(start, end, words, rules)
        if steps >= target_steps_min and steps <= target_steps_max and num_paths == 1 and _active_constraints_count(rules) >= 2:
            instance = {
                'word_list': words,
                'start': start,
                'end': end,
                'rules': rules,
                'words_text': ' '.join(sorted(words)),
                'rules_text': _rules_text(rules)
            }
            return instance

    # 回退方案：尝试增加附加约束后再验证
    for _ in range(800):
        pos_sets = _sample_pos_letter_sets(word_len)
        words = _build_words(pos_sets, vocab_target)
        if len(words) < 2:
            continue
        start = random.choice(words)
        end = random.choice(words)
        while end == start:
            end = random.choice(words)

        rules = {
            'same_min': word_len - 1,
            'same_max': word_len - 1,
            'diff_min': 1,
            'diff_max': 1,
            'forbidden_any': [],
            'forbidden_by_pos': {},
            'allowed_any': [],
            'locked_positions': [],
            'change_positions_whitelist': [],
            'change_positions_forbidden': [],
            'diff_contiguous_block': False,
            'transition_map': {},
            'parity_mode': 'none',
            'first_parity': 'even',
            'mandatory_visit': []
        }

        # 回退也做一次约束增强，确保至少两类
        rules = _try_augment_constraints(rules, start, end, words, word_len)

        steps, num_paths = _count_shortest_paths(start, end, words, rules)
        if steps >= target_steps_min and steps <= target_steps_max and num_paths == 1 and _active_constraints_count(rules) >= 2:
            instance = {
                'word_list': words,
                'start': start,
                'end': end,
                'rules': rules,
                'words_text': ' '.join(sorted(words)),
                'rules_text': _rules_text(rules)
            }
            return instance

    # 最后兜底（可能被上层断言丢弃）
    start = 'SAIL' if word_len == 4 else 'SAILYX'[:word_len]
    end = 'MAIL' if word_len == 4 else 'MAILYX'[:word_len]
    words = [start, end]
    rules = {
        'same_min': word_len - 1,
        'same_max': word_len - 1,
        'diff_min': 1,
        'diff_max': 1,
        'forbidden_any': [],
        'forbidden_by_pos': {},
        'allowed_any': [],
        'locked_positions': [],
        'change_positions_whitelist': [],
        'change_positions_forbidden': [],
        'diff_contiguous_block': False,
        'transition_map': {},
        'parity_mode': 'none',
        'first_parity': 'even',
        'mandatory_visit': []
    }
    # 兜底也尽量增加约束
    rules = _try_augment_constraints(rules, start, end, words, word_len)
    instance = {
        'word_list': words,
        'start': start,
        'end': end,
        'rules': rules,
        'words_text': ' '.join(sorted(words)),
        'rules_text': _rules_text(rules)
    }
    return instance