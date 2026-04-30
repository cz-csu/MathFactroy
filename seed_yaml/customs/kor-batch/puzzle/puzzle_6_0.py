# puzzle_6_0.py
import random
import time
from collections import deque
from typing import List, Dict, Set, Tuple, Optional


def _differ_by_one(a: str, b: str) -> Tuple[bool, int]:
    """Return (True, idx) if a and b differ by exactly one character at index idx, else (False, -1)."""
    if not isinstance(a, str) or not isinstance(b, str):
        return (False, -1)
    if len(a) != len(b) or len(a) == 0:
        return (False, -1)
    diff = 0
    pos = -1
    for i, (ca, cb) in enumerate(zip(a, b)):
        if ca != cb:
            diff += 1
            pos = i
            if diff > 1:
                return (False, -1)
    return (diff == 1, pos if diff == 1 else -1)


def _neighbors_rule(word: str,
                    words: Set[str],
                    allowed_positions: Optional[Set[int]] = None,
                    banned_words: Optional[Set[str]] = None,
                    allowed_letters: Optional[Set[str]] = None,
                    banned_letters: Optional[Set[str]] = None,
                    exempt_words: Optional[Set[str]] = None) -> List[str]:
    """
    Rule-aware neighbors:
    - differ by exactly one letter
    - if allowed_positions provided, the differing position must be in it
    - exclude banned_words (but allow exempt_words)
    - if allowed_letters provided, the new char at differing position must be in it
    - if banned_letters provided, neighbor word must not contain any of them (but allow exempt_words)
    """
    exempt_words = exempt_words or set()
    res = []
    for w in words:
        if w == word:
            continue
        ok, pos = _differ_by_one(word, w)
        if not ok:
            continue
        if allowed_positions is not None and pos not in allowed_positions:
            continue
        if banned_words and w in banned_words and w not in exempt_words:
            continue
        if allowed_letters is not None:
            new_char = w[pos]
            if new_char not in allowed_letters and w not in exempt_words:
                continue
        if banned_letters is not None and w not in exempt_words:
            bad = False
            for ch in w:
                if ch in banned_letters:
                    bad = True
                    break
            if bad:
                continue
        res.append(w)
    return res


def _bfs_distance_and_count(start: str,
                            end: Optional[str],
                            words: Set[str],
                            allowed_positions: Optional[Set[int]] = None,
                            banned_words: Optional[Set[str]] = None,
                            allowed_letters: Optional[Set[str]] = None,
                            banned_letters: Optional[Set[str]] = None,
                            exempt_words: Optional[Set[str]] = None) -> Tuple[Dict[str, int], Dict[str, int]]:
    """
    BFS from start; returns (dist, cnt) for all reachable words.
    cnt[w] = number of shortest paths from start to w under rule constraints.
    If end is provided, computation still runs over all nodes.
    """
    dist: Dict[str, int] = {}
    cnt: Dict[str, int] = {}
    for w in words:
        dist[w] = float('inf')
        cnt[w] = 0
    if start not in words:
        return dist, cnt

    # never treat start as banned even if user rule lists it
    if banned_words:
        banned_words = set(banned_words)
        banned_words.discard(start)

    dist[start] = 0
    cnt[start] = 1
    q = deque([start])
    while q:
        cur = q.popleft()
        neigh = _neighbors_rule(cur, words, allowed_positions, banned_words, allowed_letters, banned_letters, exempt_words)
        for nb in neigh:
            if dist[nb] == float('inf'):
                dist[nb] = dist[cur] + 1
                cnt[nb] = cnt[cur]
                q.append(nb)
            elif dist[nb] == dist[cur] + 1:
                cnt[nb] += cnt[cur]
    return dist, cnt


def _rule_unpack(rule: Optional[Dict[str, object]]) -> Tuple[Optional[Set[int]], Optional[Set[str]], Optional[Set[str]], Optional[Set[str]], List[str]]:
    """Extract rule fields into typed sets/lists."""
    allowed_positions: Optional[Set[int]] = None
    banned_words: Optional[Set[str]] = None
    allowed_letters: Optional[Set[str]] = None
    banned_letters: Optional[Set[str]] = None
    checkpoints: List[str] = []

    if rule:
        ap = rule.get('allowed_positions')
        if isinstance(ap, list):
            allowed_positions = set(int(i) for i in ap if isinstance(i, int))
        bw = rule.get('banned_words')
        if isinstance(bw, list):
            banned_words = set(w for w in bw if isinstance(w, str))
        al = rule.get('allowed_letters')
        if isinstance(al, list):
            allowed_letters = set(ch for ch in al if isinstance(ch, str) and len(ch) == 1)
        bl = rule.get('banned_letters')
        if isinstance(bl, list):
            banned_letters = set(ch for ch in bl if isinstance(ch, str) and len(ch) == 1)
        cps = rule.get('checkpoints')
        if isinstance(cps, list):
            checkpoints = [c for c in cps if isinstance(c, str)]
    return allowed_positions, banned_words, allowed_letters, banned_letters, checkpoints


def min_word_ladder_steps(start_word: str,
                          end_word: str,
                          word_list: List[str],
                          rule: Optional[Dict[str, object]] = None) -> int:
    """
    Minimal steps from start_word to end_word obeying combined rules:
    - one-letter change per step
    - all intermediate words in word_list
    - restrict positions / ban words / checkpoints / allowed letters / ban letters
    Return -1 if unreachable under rule.
    """
    if not isinstance(start_word, str) or not isinstance(end_word, str):
        return -1
    if len(start_word) == 0 or len(start_word) != len(end_word):
        return -1

    L = len(start_word)
    words: Set[str] = set(w for w in word_list if isinstance(w, str) and len(w) == L)
    if start_word not in words or end_word not in words:
        return -1
    if start_word == end_word:
        return 0

    allowed_positions, banned_words, allowed_letters, banned_letters, checkpoints = _rule_unpack(rule)
    # never ban end_word
    if banned_words:
        banned_words.discard(end_word)
    exempt = {start_word, end_word}

    # No checkpoint requirement
    if not checkpoints:
        dist, _ = _bfs_distance_and_count(start_word, end_word, words, allowed_positions, banned_words, allowed_letters, banned_letters, exempt)
        if dist[end_word] == float('inf'):
            return -1
        return int(dist[end_word])

    # With checkpoints: path must include at least one checkpoint
    dist_s, _ = _bfs_distance_and_count(start_word, None, words, allowed_positions, banned_words, allowed_letters, banned_letters, exempt)
    best = float('inf')
    for ck in checkpoints:
        if ck == start_word or ck == end_word or ck not in words or dist_s[ck] == float('inf'):
            continue
        dist_ck, _ = _bfs_distance_and_count(ck, None, words, allowed_positions, banned_words, allowed_letters, banned_letters, exempt)
        if dist_ck[end_word] == float('inf'):
            continue
        total = dist_s[ck] + dist_ck[end_word]
        if total < best:
            best = total
    if best == float('inf'):
        return -1
    return int(best)


def canonical_shortest_path(start_word: str,
                            end_word: str,
                            word_list: List[str],
                            rule: Optional[Dict[str, object]] = None) -> List[str]:
    """
    Return lexicographically smallest shortest path obeying the rule set.
    If checkpoints are required, pick lexicographically smallest among minimal-length checkpoint choices.
    Empty list if unreachable.
    """
    if not isinstance(start_word, str) or not isinstance(end_word, str):
        return []
    if len(start_word) == 0 or len(start_word) != len(end_word):
        return []

    L = len(start_word)
    words: Set[str] = set(w for w in word_list if isinstance(w, str) and len(w) == L)
    if start_word not in words or end_word not in words:
        return []
    if start_word == end_word:
        return [start_word]

    allowed_positions, banned_words, allowed_letters, banned_letters, checkpoints = _rule_unpack(rule)
    # ensure start/end are allowed even if listed in banned_words
    if banned_words:
        banned_words.discard(start_word)
        banned_words.discard(end_word)
    exempt = {start_word, end_word}

    def bfs_pred(s: str, t: str) -> List[str]:
        visited: Set[str] = {s}
        pred: Dict[str, str] = {}
        q = deque([s])
        found = False
        while q and not found:
            cur = q.popleft()
            neigh = sorted(_neighbors_rule(cur, words, allowed_positions, banned_words, allowed_letters, banned_letters, exempt))
            for nb in neigh:
                if nb not in visited:
                    visited.add(nb)
                    pred[nb] = cur
                    if nb == t:
                        found = True
                        break
                    q.append(nb)
        if not found:
            return []
        path = [t]
        while path[-1] != s:
            path.append(pred[path[-1]])
        path.reverse()
        return path

    if not checkpoints:
        return bfs_pred(start_word, end_word)

    # With checkpoints
    dist_s, _ = _bfs_distance_and_count(start_word, None, words, allowed_positions, banned_words, allowed_letters, banned_letters, exempt)
    best_len = float('inf')
    candidates: List[List[str]] = []
    for ck in sorted([c for c in checkpoints if c in words and c != start_word and c != end_word]):
        if dist_s[ck] == float('inf'):
            continue
        p1 = bfs_pred(start_word, ck)
        if not p1:
            continue
        p2 = bfs_pred(ck, end_word)
        if not p2:
            continue
        total_len = len(p1) + len(p2) - 1
        if total_len < best_len:
            best_len = total_len
            candidates = [p1 + p2[1:]]
        elif total_len == best_len:
            candidates.append(p1 + p2[1:])
    if not candidates:
        return []
    candidates.sort()
    return candidates[0]


def count_neighbors(word: str,
                    start_word: str,
                    end_word: str,
                    word_list: List[str],
                    rule: Optional[Dict[str, object]] = None) -> int:
    """
    Count legal neighbors under combined rule constraints.
    Start and end are exempted from banned_words and banned_letters as per problem statement.
    """
    if not isinstance(word, str) or len(word) == 0:
        return 0
    L = len(word)
    words: Set[str] = set(w for w in word_list if isinstance(w, str) and len(w) == L)
    allowed_positions, banned_words, allowed_letters, banned_letters, _ = _rule_unpack(rule)
    # ensure start/end exemption
    if banned_words:
        banned_words.discard(start_word)
        banned_words.discard(end_word)
    exempt = {start_word, end_word}
    return len(_neighbors_rule(word, words, allowed_positions, banned_words, allowed_letters, banned_letters, exempt))


def count_shortest_paths(start_word: str,
                         end_word: str,
                         word_list: List[str],
                         rule: Optional[Dict[str, object]] = None) -> int:
    """
    Count the number of shortest paths under combined rule constraints.
    If checkpoints are required, count paths that include at least one checkpoint and have minimal total length; sum across all minimal checkpoint choices.
    """
    if not isinstance(start_word, str) or not isinstance(end_word, str):
        return 0
    if len(start_word) == 0 or len(start_word) != len(end_word):
        return 0

    L = len(start_word)
    words: Set[str] = set(w for w in word_list if isinstance(w, str) and len(w) == L)
    if start_word not in words or end_word not in words:
        return 0
    if start_word == end_word:
        return 1

    allowed_positions, banned_words, allowed_letters, banned_letters, checkpoints = _rule_unpack(rule)
    if banned_words:
        banned_words.discard(start_word)
        banned_words.discard(end_word)
    exempt = {start_word, end_word}

    dist_s, cnt_s = _bfs_distance_and_count(start_word, None, words, allowed_positions, banned_words, allowed_letters, banned_letters, exempt)

    if not checkpoints:
        if dist_s[end_word] == float('inf'):
            return 0
        return int(cnt_s[end_word])

    best = float('inf')
    total_count = 0
    for ck in checkpoints:
        if ck == start_word or ck == end_word or ck not in words:
            continue
        if dist_s[ck] == float('inf'):
            continue
        dist_ck, cnt_ck = _bfs_distance_and_count(ck, None, words, allowed_positions, banned_words, allowed_letters, banned_letters, exempt)
        if dist_ck[end_word] == float('inf'):
            continue
        total_len = dist_s[ck] + dist_ck[end_word]
        if total_len < best:
            best = total_len
            total_count = cnt_s[ck] * cnt_ck[end_word]
        elif total_len == best:
            total_count += cnt_s[ck] * cnt_ck[end_word]
    if best == float('inf'):
        return 0
    return int(total_count)


def _random_upper_word(length: int) -> str:
    return ''.join(random.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ') for _ in range(length))


def choose_pivot_word(start_word: str,
                      end_word: str,
                      word_list: List[str],
                      rule: Optional[Dict[str, object]] = None) -> str:
    """
    选择枢纽词：
    - 以60%概率直接在起点与终点中随机选取
    - 否则在合法词中选择邻居数适中（接近3且非零）的词
    """
    L = len(start_word)
    candidates = [w for w in word_list if isinstance(w, str) and len(w) == L]
    if not candidates:
        return start_word
    allowed_positions, banned_words, allowed_letters, banned_letters, _ = _rule_unpack(rule)
    banned_words = banned_words or set()
    legal = [w for w in candidates if w not in banned_words]
    if not legal:
        legal = candidates
    if random.random() < 0.6:
        return random.choice([start_word, end_word])
    # pick word with mid-range neighbor count to improve Q3 challenge
    scored = []
    exempt = {start_word, end_word}
    for w in legal:
        c = len(_neighbors_rule(w, set(candidates), allowed_positions, banned_words, allowed_letters, banned_letters, exempt))
        scored.append((abs(c - 3), c, w))  # prefer counts around 3
    scored.sort()
    return scored[0][2]


def generate_word_ladder_instance(min_words: int,
                                  max_words: int,
                                  min_steps: int,
                                  max_steps: int,
                                  word_len: int) -> Dict[str, object]:
    """
    Generate a randomized word ladder instance with:
      - fixed word length word_len
      - guaranteed shortest path length within [min_steps, max_steps] under a randomly chosen rule family
      - lexicon size within [min_words, max_words]
      - rule families: standard, restrict_positions, ban_words, checkpoints, allowed_letters, ban_letters
      - canonical shortest path exists, pivot neighbors > 0
    Returns dict:
      {
        'start': str,
        'end': str,
        'words': List[str],
        'min_steps': int,
        'rule': Dict[str, object],
        'rule_desc': str
      }
    """
    # sanitize inputs
    L = max(1, int(word_len))
    min_words = max(2, int(min_words))
    max_words = max(min_words, int(max_words))
    min_steps = max(1, int(min_steps))
    max_steps = max(min_steps, int(max_steps))

    def build_rule_desc(rule: Dict[str, object]) -> str:
        rtype = rule.get('type', 'standard')
        if rtype == 'standard':
            return '除每步仅改动一处字母且每个中间词都必须在词表之外不添加其他额外限制'
        elif rtype == 'restrict_positions':
            ap = rule.get('allowed_positions', [])
            idx_str = ','.join(str(i + 1) for i in ap) if ap else ''
            return f'每一步只能在指定位置改动字母 允许的位置索引从 1 开始计数 本题允许的索引为 {idx_str}'
        elif rtype == 'ban_words':
            bw = rule.get('banned_words', [])
            bw_str = ','.join(bw) if bw else ''
            return f'以下词不可作为中间词使用 {bw_str} 起始词和目标词不受此限制'
        elif rtype == 'checkpoints':
            cps = rule.get('checkpoints', [])
            cp_str = ','.join(cps) if cps else ''
            return f'路径必须经过下列至少一个检查点词 {cp_str}'
        elif rtype == 'allowed_letters':
            al = rule.get('allowed_letters', [])
            al_str = ','.join(al) if al else ''
            return f'每一步改动后新字符必须属于允许集合 {al_str}'
        elif rtype == 'ban_letters':
            bl = rule.get('banned_letters', [])
            bl_str = ','.join(bl) if bl else ''
            return f'所有中间词中不得包含以下字母 {bl_str} 起始词和目标词不受此限制'
        else:
            return '除每步仅改动一处字母且每个中间词都必须在词表之外不添加其他额外限制'

    start_time = time.monotonic()
    rule_types = ['standard', 'restrict_positions', 'ban_words', 'checkpoints', 'allowed_letters', 'ban_letters']

    for _attempt in range(1200):
        if time.monotonic() - start_time > 175.0:
            break

        target_steps = random.randint(min_steps, max_steps)

        # construct a simple base path of target_steps one-letter transformations
        start = _random_upper_word(L)
        path = [start]
        used = {start}
        changed_positions: List[int] = []
        changed_chars: List[str] = []

        ok = True
        for _s in range(target_steps):
            cur = path[-1]
            success = False
            for _try in range(400):
                pos = random.randint(0, L - 1)
                new_char = random.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ')
                if new_char == cur[pos]:
                    continue
                nxt = cur[:pos] + new_char + cur[pos + 1:]
                if nxt not in used:
                    path.append(nxt)
                    used.add(nxt)
                    changed_positions.append(pos)
                    changed_chars.append(new_char)
                    success = True
                    break
            if not success:
                ok = False
                break
        if not ok or len(path) != target_steps + 1:
            continue

        end = path[-1]
        base_words = set(path)
        target_size = random.randint(min_words, max_words)

        # rule selection and construction
        rtype = random.choice(rule_types)
        rule: Dict[str, object] = {'type': rtype}
        allowed_positions_set: Optional[Set[int]] = None
        banned_set: Set[str] = set()
        checkpoints_list: List[str] = []
        allowed_letters_set: Optional[Set[str]] = None
        banned_letters_set: Optional[Set[str]] = None

        if rtype == 'restrict_positions':
            ap = sorted(set(changed_positions)) or [0]
            # sometimes add one extra random position to avoid overly sparse connectivity
            if random.random() < 0.5:
                extra = random.randint(0, L - 1)
                if extra not in ap:
                    ap.append(extra)
            rule['allowed_positions'] = ap
            allowed_positions_set = set(ap)
        elif rtype == 'ban_words':
            # generate distractors pool
            distractors = []
            pool_trials = 0
            while len(base_words) + len(distractors) < target_size and pool_trials < 4000:
                pool_trials += 1
                w = _random_upper_word(L)
                if w in base_words or w in distractors:
                    continue
                distractors.append(w)
            banned_candidates = [w for w in distractors if w not in base_words]
            random.shuffle(banned_candidates)
            banned_pick = banned_candidates[:random.randint(1, min(3, len(banned_candidates)))] if banned_candidates else []
            banned_set = set(banned_pick)
            rule['banned_words'] = list(banned_set)
        elif rtype == 'checkpoints':
            interior = [w for w in path if w not in {start, end}]
            if not interior:
                continue
            ck = random.choice(interior)
            checkpoints_list = [ck]
            rule['checkpoints'] = checkpoints_list
        elif rtype == 'allowed_letters':
            # include all changed new chars to guarantee base path feasibility, plus random extras
            base_chars = set(changed_chars)
            extras = set()
            while len(base_chars | extras) < min(len(base_chars) + random.randint(0, 5), 10):
                extras.add(random.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ'))
            allowed_letters_set = base_chars | extras
            rule['allowed_letters'] = sorted(allowed_letters_set)
        elif rtype == 'ban_letters':
            # ban letters not used in base path to avoid killing the base path
            all_chars_in_path = set(''.join(path))
            candidates = [ch for ch in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if ch not in all_chars_in_path]
            random.shuffle(candidates)
            ban_pick = candidates[:random.randint(1, min(4, len(candidates)))] if candidates else []
            banned_letters_set = set(ban_pick)
            rule['banned_letters'] = sorted(banned_letters_set)
        else:
            # standard rule
            pass

        # fill the lexicon up to target_size with distractors that do not reduce minimal steps
        trials = 0
        while len(base_words) < target_size and trials < 12000:
            trials += 1
            w = _random_upper_word(L)
            if w in base_words:
                continue
            tmp_words = base_words | {w}
            steps = min_word_ladder_steps(start, end, list(tmp_words), rule)
            if steps == target_steps:
                base_words.add(w)

        # final verification under rule
        final_steps = min_word_ladder_steps(start, end, list(base_words), rule)
        if final_steps != target_steps or start not in base_words or end not in base_words:
            continue

        # path count range control: allow 1..8 shortest paths
        spc = count_shortest_paths(start, end, list(base_words), rule)
        if spc <= 0 or spc > 8:
            continue

        cpath = canonical_shortest_path(start, end, list(base_words), rule)
        if not cpath or len(cpath) != final_steps + 1:
            continue
        # pivot neighbor count must be positive to make Q3 nontrivial
        pivot = choose_pivot_word(start, end, list(base_words), rule)
        neigh_c = count_neighbors(pivot, start, end, list(base_words), rule)
        if neigh_c <= 0:
            continue

        desc = build_rule_desc(rule)
        return {
            'start': start,
            'end': end,
            'words': list(base_words),
            'min_steps': final_steps,
            'rule': rule,
            'rule_desc': desc
        }

    # fallback deterministic instance ensuring feasibility; may keep unique path
    if L == 3:
        fallback_path = ['AAA', 'AAB', 'ABB', 'BBB']
        changed_positions = [2, 1, 0]
    else:
        s = 'A' * L
        p1 = s[:-1] + 'B'
        p2 = ('B' * (L - 1)) + 'B'
        e = 'B' * L
        fallback_path = [s, p1, p2, e]
        changed_positions = [L - 1, 0, 1]
    start = fallback_path[0]
    end = fallback_path[-1]
    words = set(fallback_path)

    rule = {'type': 'restrict_positions', 'allowed_positions': sorted(set(changed_positions))}
    # add safe distractors that do not connect the ends faster and control path count moderately
    for _ in range(40):
        w = _random_upper_word(L)
        if w in words:
            continue
        tmp = words | {w}
        if min_word_ladder_steps(start, end, list(tmp), rule) == len(fallback_path) - 1:
            words.add(w)

    steps = min_word_ladder_steps(start, end, list(words), rule)
    if steps != len(fallback_path) - 1:
        steps = len(fallback_path) - 1

    desc = build_rule_desc(rule)
    return {
        'start': start,
        'end': end,
        'words': list(words),
        'min_steps': steps,
        'rule': rule,
        'rule_desc': desc
    }


# ---------- Lightweight presentation helpers (custom_operators) ----------

def join_sorted(items: List[str]) -> str:
    """Return items joined by ', ' in lexicographic order; robust to non-list inputs."""
    try:
        return ', '.join(sorted([x for x in items if isinstance(x, str)]))
    except Exception:
        return ', '.join(str(x) for x in items)


def format_rule_extras(allowed_positions, banned_words, allowed_letters, banned_letters) -> str:
    """
    Format optional rule details only when present:
    - allowed_positions listed as 1-based indices
    - banned_words, allowed_letters, banned_letters printed as comma-joined lists
    Empty when nothing to supplement.
    """
    parts: List[str] = []
    try:
        if isinstance(allowed_positions, list) and len(allowed_positions) > 0:
            idx = ', '.join(str(int(i) + 1) for i in allowed_positions)
            parts.append(f'若规则涉及位置限制则允许的位置索引为 {idx}')
    except Exception:
        pass
    try:
        if isinstance(allowed_letters, list) and len(allowed_letters) > 0:
            al = ', '.join(allowed_letters)
            parts.append(f'允许字母集为 {al}')
    except Exception:
        pass
    try:
        if isinstance(banned_letters, list) and len(banned_letters) > 0:
            bl = ', '.join(banned_letters)
            parts.append(f'禁止字母集为 {bl}')
    except Exception:
        pass
    try:
        if isinstance(banned_words, list) and len(banned_words) > 0:
            bw = ', '.join(banned_words)
            parts.append(f'禁止使用的中间词为 {bw} 起始词和目标词不受此限制')
    except Exception:
        pass
    return ' '.join(parts)


def list_join_commas(items: List[str]) -> str:
    """Join a list of strings by comma without spaces."""
    try:
        return ','.join(items)
    except Exception:
        return ','.join(str(x) for x in items)