# puzzle_6_5.py
import random
import time
from collections import deque, defaultdict
from typing import List, Set, Tuple, Dict, Optional

# --------------------------
# Vowel utility
# --------------------------
_VOWELS = set("AEIOU")

def _is_vowel(ch: str) -> bool:
    return ch in _VOWELS

def _compute_step_deltas(a: str, b: str) -> Tuple[int, int]:
    """
    Returns (edit_delta, vflip_delta) from word a to word b.
    - edit_delta: 1 iff length changes (insertion or deletion), else 0
    - vflip_delta: 1 iff a single-letter substitution changes vowelness, else 0
    Assumes a and b differ by exactly one primitive operation (as per dictionary neighbor relation).
    """
    if len(a) == len(b):
        diff_pos = -1
        for i, (ca, cb) in enumerate(zip(a, b)):
            if ca != cb:
                if diff_pos != -1:
                    return (0, 0)
                diff_pos = i
        if diff_pos == -1:
            return (0, 0)
        ca, cb = a[diff_pos], b[diff_pos]
        vflip = 1 if (_is_vowel(ca) != _is_vowel(cb)) else 0
        return (0, vflip)
    else:
        return (1, 0)

# --------------------------
# Neighbor generators (base)
# --------------------------
def _neighbors_substitution(word: str, dict_set: Set[str]) -> List[str]:
    res: List[str] = []
    if len(word) == 0:
        return res
    for i in range(len(word)):
        ori = word[i]
        for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
            if ch == ori:
                continue
            cand = word[:i] + ch + word[i+1:]
            if cand in dict_set:
                res.append(cand)
    return res

def _neighbors_insertion(word: str, dict_set: Set[str]) -> List[str]:
    res: List[str] = []
    for i in range(len(word) + 1):
        for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
            cand = word[:i] + ch + word[i:]
            if cand in dict_set:
                res.append(cand)
    return res

def _neighbors_deletion(word: str, dict_set: Set[str]) -> List[str]:
    res: List[str] = []
    if len(word) == 0:
        return res
    for i in range(len(word)):
        cand = word[:i] + word[i+1:]
        if cand in dict_set:
            res.append(cand)
    return res

# --------------------------
# Legacy solver v1 (kept)
# --------------------------
def word_ladder_min_steps(start_word: str,
                          end_word: str,
                          word_list: List[str],
                          allow_insert_delete_times: int = 1,
                          require_once: bool = False) -> int:
    if not isinstance(start_word, str) or not isinstance(end_word, str):
        raise ValueError("start_word and end_word must be strings.")
    start = start_word.upper()
    end = end_word.upper()

    dict_set = set(w.upper() for w in word_list)
    dict_set.add(start)
    dict_set.add(end)

    allow = 1 if allow_insert_delete_times >= 1 else 0
    q = deque()
    q.append((start, 0, 0))  # (word, used_edits, dist)
    visited: Set[Tuple[str, int]] = {(start, 0)}

    while q:
        word, used, dist = q.popleft()
        if word == end and (not require_once or used == 1):
            return dist

        for nxt in _neighbors_substitution(word, dict_set):
            state = (nxt, used)
            if state not in visited:
                visited.add(state)
                q.append((nxt, used, dist + 1))

        if allow == 1 and used == 0:
            for nxt in _neighbors_insertion(word, dict_set):
                state = (nxt, 1)
                if state not in visited:
                    visited.add(state)
                    q.append((nxt, 1, dist + 1))
            for nxt in _neighbors_deletion(word, dict_set):
                state = (nxt, 1)
                if state not in visited:
                    visited.add(state)
                    q.append((nxt, 1, dist + 1))

    raise ValueError("No valid ladder path exists under the given rules.")

# --------------------------
# Solver v2 (kept)
# --------------------------
def word_ladder_min_steps_v2(start_word: str,
                             end_word: str,
                             word_list: List[str],
                             op_budget: int,
                             require_mode: str,
                             require_k: int) -> int:
    if not isinstance(start_word, str) or not isinstance(end_word, str):
        raise ValueError("start_word and end_word must be strings.")
    start = start_word.upper()
    end = end_word.upper()
    dict_set = set(w.upper() for w in word_list)
    dict_set.add(start)
    dict_set.add(end)

    def accept(used: int) -> bool:
        if require_mode == 'none':
            return True
        if require_mode == 'exact':
            return used == require_k
        if require_mode == 'atleast':
            return used >= require_k
        if require_mode == 'atmost':
            return used <= require_k
        return False

    q = deque()
    q.append((start, 0, 0))  # (word, used_edits, dist)
    visited: Set[Tuple[str, int]] = {(start, 0)}

    while q:
        word, used, dist = q.popleft()
        if word == end and accept(used):
            return dist

        for nxt in _neighbors_substitution(word, dict_set):
            st = (nxt, used)
            if st not in visited:
                visited.add(st)
                q.append((nxt, used, dist + 1))

        if used < op_budget:
            n_used = used + 1
            for nxt in _neighbors_insertion(word, dict_set):
                st = (nxt, n_used)
                if st not in visited:
                    visited.add(st)
                    q.append((nxt, n_used, dist + 1))
            for nxt in _neighbors_deletion(word, dict_set):
                st = (nxt, n_used)
                if st not in visited:
                    visited.add(st)
                    q.append((nxt, n_used, dist + 1))

    raise ValueError("No valid ladder path exists under the given rules.")

# --------------------------
# Default lexicon
# --------------------------
def default_word_list() -> List[str]:
    return [
        "LOCK", "LACK", "LACY", "LACS", "LAYS", "LEYS", "KEYS",
        "LEAD", "LOAD", "GOAD", "GOLD",
        "COLD", "CORD", "CARD", "WARD", "WARM",
        "HEAD", "HEAL", "TEAL", "SEAL", "SAIL", "TAIL",
        "FISH", "WISH", "WASH", "CASH", "CASE", "BASE"
    ]

# --------------------------
# Templates
# --------------------------
def _chain_substitution_templates() -> List[Dict]:
    return [
        {"start": "LOCK", "end": "KEYS", "path": ["LOCK", "LACK", "LACY", "LACS", "LAYS", "LEYS", "KEYS"]},
        {"start": "COLD", "end": "WARM", "path": ["COLD", "CORD", "CARD", "WARD", "WARM"]},
        {"start": "HEAD", "end": "TAIL", "path": ["HEAD", "HEAL", "TEAL", "SEAL", "SAIL", "TAIL"]},
        {"start": "FISH", "end": "BASE", "path": ["FISH", "WISH", "WASH", "CASH", "CASE", "BASE"]},
        {"start": "LEAD", "end": "GOLD", "path": ["LEAD", "LOAD", "GOAD", "GOLD"]},
        {"start": "LAMP", "end": "DIME", "path": ["LAMP", "LIMP", "LIME", "TIME", "DIME"]},
        {"start": "CAT", "end": "DOG", "path": ["CAT", "COT", "DOT", "DOG"]},
        {"start": "DARE", "end": "BONE", "path": ["DARE", "CARE", "CANE", "CONE", "BONE"]},
        {"start": "MAKE", "end": "MIND", "path": ["MAKE", "MALE", "MILE", "MINE", "MIND"]},
        {"start": "ROOM", "end": "FORM", "path": ["ROOM", "ROAM", "FOAM", "FORM"]},
        {"start": "CARS", "end": "DOGS", "path": ["CARS", "CATS", "COTS", "DOTS", "DOGS"]},
        {"start": "WARM", "end": "GOOD", "path": ["WARM", "WORM", "WORD", "WOOD", "GOOD"]},
        {"start": "CUBE", "end": "FIRE", "path": ["CUBE", "CURE", "SURE", "SIRE", "FIRE"]},
    ]

def _chain_mixed_templates() -> List[Dict]:
    return [
        {"start": "HEAT", "end": "BORED", "path": ["HEAT", "HEART", "HEARD", "BEARD", "BOARD", "BORED"]},
        {"start": "NOTE", "end": "SHARE", "path": ["NOTE", "STONE", "SHONE", "SHORE", "SHARE"]},
        {"start": "CODE", "end": "CIDER", "path": ["CODE", "CODER", "CIDER"]},
        {"start": "LATE", "end": "SLATE", "path": ["LATE", "PLATE", "SLATE"]},
        {"start": "CONE", "end": "GRATE", "path": ["CONE", "CRONE", "CRANE", "CRATE", "GRATE"]},
    ]

def _sample_distractors(path: List[str], kmin: int = 6, kmax: int = 20) -> List[str]:
    lengths = set(len(w) for w in path)
    pool: List[str] = []
    DISTRACTORS_BY_LEN: Dict[int, List[str]] = {
        3: [
            "CAT", "COT", "DOT", "DOG", "BAT", "BET", "BIT", "BUT", "CUT", "CUP",
            "MAP", "MAN", "MEN", "TEN", "TIN", "TON"
        ],
        4: [
            "LOOK", "BOOK", "MOON", "ROOT", "ROOF", "ROOK",
            "BOLD", "MOLD", "TOLD", "GOLD", "FOLD",
            "LAMP", "LIMP", "LIME", "TIME", "DIME",
            "LEAD", "LOAD", "GOAD", "GOLD",
            "COLD", "CORD", "CARD", "WARD", "WARM",
            "CONE", "BONE", "DINE", "MINE", "MIND", "FARM", "FORM",
            "COOK", "BOOK", "BOOT", "BOAT", "MOAT",
            "TONE", "BONE", "DONE", "DOVE"
        ],
        5: [
            "HEART", "HEARD", "BEARD", "BOARD", "BORED",
            "CRONE", "CRANE", "CRATE", "GRATE",
            "SHONE", "SHORE", "SHARE",
            "BRAWN", "BROWN", "BLOWN",
            "WORLD", "WORDS", "WORST", "WORSE",
            "CIDER", "CODER", "FIRED", "FIRES", "FIVER"
        ]
    }
    for L in lengths:
        pool.extend(DISTRACTORS_BY_LEN.get(L, []))
    path_set = set(x.upper() for x in path)
    pool = [w.upper() for w in set(pool) if w.upper() not in path_set]
    if not pool:
        return []
    k = random.randint(kmin, min(kmax, len(pool)))
    return random.sample(pool, k)

def _count_length_changes(path: List[str]) -> int:
    cnt = 0
    for i in range(len(path) - 1):
        if len(path[i]) != len(path[i+1]):
            cnt += 1
    return cnt

def _count_vowel_flips_on_path(path: List[str]) -> int:
    flips = 0
    for i in range(len(path) - 1):
        _, v = _compute_step_deltas(path[i], path[i+1])
        flips += v
    return flips

def _render_rule_text_v3(op_budget: int, require_mode: str, require_k: int,
                         v_budget: int, v_require_mode: str, v_require_k: int,
                         anchors: List[str], banned: List[str]) -> str:
    def mode_clause(mode: str, k: int, thing: str) -> str:
        if mode == 'exact':
            return f"此外实际{thing}次数必须等于 {k} 次"
        if mode == 'atmost':
            return f"此外实际{thing}次数不超过 {k} 次"
        if mode == 'atleast':
            return f"此外实际{thing}次数至少为 {k} 次"
        return f"此外对实际{thing}次数无额外要求"

    lines = []
    lines.append("每一步只能进行以下其一 操作一 仅替换一个字母 操作二 插入一个字母 操作三 删除一个字母")
    lines.append(f"插入或删除操作最多可用 {op_budget} 次；{mode_clause(require_mode, require_k, '插入或删除')}")
    lines.append("元音定义为 A E I O U 仅当替换把元音与辅音互换时计为一次元音翻转 插入与删除不计入元音翻转")
    lines.append(f"元音翻转最多可用 {v_budget} 次；{mode_clause(v_require_mode, v_require_k, '元音翻转')}")
    if anchors:
        lines.append(f"必须包含的锚点词 为 {', '.join(anchors)} 可以出现在任意位置")
    else:
        lines.append("必须包含的锚点词 为 无")
    if banned:
        lines.append(f"禁止出现在路径中的词 为 {', '.join(banned)}")
    else:
        lines.append("禁止出现在路径中的词 为 无")
    return "\n".join(lines)

# --------------------------
# Constrained solver v3 with uniqueness counting and path
# --------------------------
_CACHE_V3: Dict[Tuple, Dict[str, object]] = {}

def word_ladder_solve_v3(start_word: str,
                         end_word: str,
                         word_list: List[str],
                         op_budget: int,
                         require_mode: str,
                         require_k: int,
                         v_budget: int,
                         v_require_mode: str,
                         v_require_k: int,
                         anchors: List[str],
                         banned: List[str],
                         time_limit_sec: int = 10) -> Dict[str, object]:
    """
    Returns dict with keys:
      'steps': int (minimal steps)
      'path': List[str] (unique shortest path if unique, else [])
      'used_edits': int (insert/delete count on the returned unique path or -1 if non-unique)
      'used_vflips': int (vowel-flip substitution count on returned path or -1 if non-unique)
      'num_shortest_paths': int (number of constrained shortest paths)
    """
    start = start_word.upper()
    end = end_word.upper()
    dict_words = [w.upper() for w in word_list]
    dict_set: Set[str] = set(dict_words)
    dict_set.add(start)
    dict_set.add(end)
    anchors_u = [a.upper() for a in anchors if a.upper() not in (start, end)]
    banned_u = [b.upper() for b in banned if b.upper() not in (start, end)]
    banned_set = set(banned_u)

    key = (start, end, tuple(sorted(dict_set)), op_budget, require_mode, require_k,
           v_budget, v_require_mode, v_require_k, tuple(sorted(anchors_u)), tuple(sorted(banned_u)))
    if key in _CACHE_V3:
        return _CACHE_V3[key].copy()

    def accept_edits(used: int) -> bool:
        if require_mode == 'none':
            return True
        if require_mode == 'exact':
            return used == require_k
        if require_mode == 'atleast':
            return used >= require_k
        if require_mode == 'atmost':
            return used <= require_k
        return False

    def accept_vflips(used_v: int) -> bool:
        if v_require_mode == 'none':
            return True
        if v_require_mode == 'exact':
            return used_v == v_require_k
        if v_require_mode == 'atmost':
            return used_v <= v_require_k
        return False

    anchor_idx: Dict[str, int] = {w: i for i, w in enumerate(anchors_u)}
    full_mask = (1 << len(anchors_u)) - 1
    start_mask = 0
    if start in anchor_idx:
        start_mask |= 1 << anchor_idx[start]

    State = Tuple[str, int, int, int]  # (word, used_edits, used_vflips, mask)
    dist: Dict[State, int] = {}
    ways: Dict[State, int] = {}
    prevs: Dict[State, List[State]] = defaultdict(list)
    nexts: Dict[State, List[State]] = defaultdict(list)

    t0 = time.time()
    q_cur: List[State] = []
    start_state: State = (start, 0, 0, start_mask)
    dist[start_state] = 0
    ways[start_state] = 1
    q_cur.append(start_state)

    if start in banned_set:
        raise ValueError("Start word is banned by constraints.")
    if end in banned_set:
        raise ValueError("End word is banned by constraints.")

    if start == end:
        ok = accept_edits(0) and accept_vflips(0) and (start_mask == full_mask)
        res = {
            "steps": 0 if ok else -1,
            "path": [start] if ok else [],
            "used_edits": 0 if ok else -1,
            "used_vflips": 0 if ok else -1,
            "num_shortest_paths": 1 if ok else 0
        }
        _CACHE_V3[key] = res.copy()
        return res

    found_accept_states: List[State] = []
    min_steps: Optional[int] = None

    layer = 0
    while q_cur:
        if time.time() - t0 > time_limit_sec:
            raise TimeoutError("Solving exceeded time limit.")
        q_nxt: List[State] = []
        layer += 1

        for s in q_cur:
            w, used_e, used_v, m = s

            # Substitution neighbors
            for nxt in _neighbors_substitution(w, dict_set):
                if nxt in banned_set:
                    continue
                ed, vf = _compute_step_deltas(w, nxt)
                ne, nv = used_e + ed, used_v + vf
                if ne > op_budget or nv > v_budget:
                    continue
                nm = m
                if nxt in anchor_idx:
                    nm = m | (1 << anchor_idx[nxt])
                ns: State = (nxt, ne, nv, nm)
                if ns not in dist:
                    dist[ns] = layer
                    ways[ns] = ways[s]
                    prevs[ns].append(s)
                    nexts[s].append(ns)
                    q_nxt.append(ns)
                    if nxt == end and accept_edits(ne) and accept_vflips(nv) and nm == full_mask:
                        found_accept_states.append(ns)
                elif dist[ns] == layer:
                    ways[ns] += ways[s]
                    prevs[ns].append(s)
                    nexts[s].append(ns)

            # Insertion neighbors
            if used_e < op_budget:
                for nxt in _neighbors_insertion(w, dict_set):
                    if nxt in banned_set:
                        continue
                    ed, vf = _compute_step_deltas(w, nxt)
                    ne, nv = used_e + ed, used_v + vf
                    if ne > op_budget or nv > v_budget:
                        continue
                    nm = m
                    if nxt in anchor_idx:
                        nm = m | (1 << anchor_idx[nxt])
                    ns = (nxt, ne, nv, nm)
                    if ns not in dist:
                        dist[ns] = layer
                        ways[ns] = ways[s]
                        prevs[ns].append(s)
                        nexts[s].append(ns)
                        q_nxt.append(ns)
                        if nxt == end and accept_edits(ne) and accept_vflips(nv) and nm == full_mask:
                            found_accept_states.append(ns)
                    elif dist[ns] == layer:
                        ways[ns] += ways[s]
                        prevs[ns].append(s)
                        nexts[s].append(ns)

            # Deletion neighbors
            if used_e < op_budget:
                for nxt in _neighbors_deletion(w, dict_set):
                    if nxt in banned_set:
                        continue
                    ed, vf = _compute_step_deltas(w, nxt)
                    ne, nv = used_e + ed, used_v + vf
                    if ne > op_budget or nv > v_budget:
                        continue
                    nm = m
                    if nxt in anchor_idx:
                        nm = m | (1 << anchor_idx[nxt])
                    ns = (nxt, ne, nv, nm)
                    if ns not in dist:
                        dist[ns] = layer
                        ways[ns] = ways[s]
                        prevs[ns].append(s)
                        nexts[s].append(ns)
                        q_nxt.append(ns)
                        if nxt == end and accept_edits(ne) and accept_vflips(nv) and nm == full_mask:
                            found_accept_states.append(ns)
                    elif dist[ns] == layer:
                        ways[ns] += ways[s]
                        prevs[ns].append(s)
                        nexts[s].append(ns)

        if found_accept_states:
            min_steps = layer
            total_ways = sum(ways[st] for st in found_accept_states)
            path: List[str] = []
            used_edits_on_path = -1
            used_vflips_on_path = -1

            if total_ways == 1:
                # Compute ways-to-goal for backtracking unique path
                ways_to_goal: Dict[State, int] = defaultdict(int)
                for st in found_accept_states:
                    if ways[st] > 0:
                        ways_to_goal[st] = 1
                buckets: Dict[int, List[State]] = defaultdict(list)
                for st, d in dist.items():
                    if d <= min_steps:
                        buckets[d].append(st)
                for d in range(min_steps - 1, -1, -1):
                    for st in buckets[d]:
                        total = 0
                        for nx in nexts[st]:
                            if dist.get(nx, -1) == d + 1:
                                total += ways_to_goal.get(nx, 0)
                        if total > 0:
                            ways_to_goal[st] = total

                cur = start_state
                path = [cur[0]]
                for _d in range(min_steps):
                    candidates = [nx for nx in nexts[cur] if dist.get(nx, -1) == dist[cur] + 1 and ways_to_goal.get(nx, 0) > 0]
                    if len(candidates) != 1:
                        path = []
                        break
                    cur = candidates[0]
                    path.append(cur[0])

                if path:
                    e_sum, v_sum = 0, 0
                    for i in range(len(path) - 1):
                        de, dv = _compute_step_deltas(path[i], path[i+1])
                        e_sum += de
                        v_sum += dv
                    used_edits_on_path = e_sum
                    used_vflips_on_path = v_sum

            res = {
                "steps": min_steps,
                "path": path if total_ways == 1 else [],
                "used_edits": used_edits_on_path if total_ways == 1 else -1,
                "used_vflips": used_vflips_on_path if total_ways == 1 else -1,
                "num_shortest_paths": int(total_ways)
            }
            _CACHE_V3[key] = res.copy()
            return res

        q_cur = q_nxt

    raise ValueError("No valid constrained ladder path exists.")

# --------------------------
# Helper: safely add distractors while preserving unique shortest path
# --------------------------
def _augment_with_safe_distractors(start: str, end: str, base_path: List[str],
                                   distractors: List[str],
                                   op_budget: int, require_mode: str, require_k: int,
                                   v_budget: int, v_require_mode: str, v_require_k: int,
                                   anchors: List[str], banned: List[str],
                                   target_min: int = 5, target_max: int = 10) -> Tuple[List[str], Dict[str, object]]:
    """
    Start from base_path as dict and try to add distractors one by one while preserving
    (steps == intended) and (num_shortest_paths == 1). Returns (final_dict, final_res).
    """
    intended = len(base_path) - 1
    base_dict = list(dict.fromkeys([w.upper() for w in base_path]))
    cand_pool = [w.upper() for w in distractors if w.upper() not in base_dict]
    random.shuffle(cand_pool)

    # First, ensure base is valid
    res = word_ladder_solve_v3(start, end, base_dict, op_budget, require_mode, require_k,
                               v_budget, v_require_mode, v_require_k, anchors, banned, time_limit_sec=15)
    if not (res["steps"] == intended and res["num_shortest_paths"] == 1):
        # base already invalid; return as-is
        return base_dict, res

    added = 0
    for w in cand_pool:
        if added >= target_max:
            break
        trial_dict = base_dict + [w]
        try:
            r2 = word_ladder_solve_v3(start, end, trial_dict, op_budget, require_mode, require_k,
                                      v_budget, v_require_mode, v_require_k, anchors, banned, time_limit_sec=10)
        except Exception:
            continue
        if r2["steps"] == intended and r2["num_shortest_paths"] == 1:
            base_dict = trial_dict
            res = r2
            added += 1

    # Ensure at least target_min if possible by a second pass
    if added < target_min:
        for w in cand_pool:
            if w in base_dict:
                continue
            if added >= target_min:
                break
            trial_dict = base_dict + [w]
            try:
                r2 = word_ladder_solve_v3(start, end, trial_dict, op_budget, require_mode, require_k,
                                          v_budget, v_require_mode, v_require_k, anchors, banned, time_limit_sec=10)
            except Exception:
                continue
            if r2["steps"] == intended and r2["num_shortest_paths"] == 1:
                base_dict = trial_dict
                res = r2
                added += 1

    return base_dict, res

# --------------------------
# Instance generator v2 (kept)
# --------------------------
def generate_word_ladder_instance_v2() -> Dict[str, object]:
    chain_type = "mixed" if random.random() < 0.4 else "subst"
    if chain_type == "mixed":
        chain = random.choice(_chain_mixed_templates())
    else:
        chain = random.choice(_chain_substitution_templates())

    path = [w.upper() for w in chain["path"]]
    start = chain["start"].upper()
    end = chain["end"].upper()
    intended = len(path) - 1
    length_change_cnt = _count_length_changes(path)

    if length_change_cnt == 0:
        op_budget = random.choice([0, 1])
        mode_choice = random.choice(['none', 'exact', 'atmost'])
        if mode_choice == 'none':
            require_mode = 'none'
            require_k = 0
        elif mode_choice == 'exact':
            require_mode = 'exact'
            require_k = 0
        else:
            require_mode = 'atmost'
            require_k = 0 if op_budget == 0 else random.choice([0, 1])
    else:
        op_budget = random.choice([1, 2])
        mode_choice = random.choice(['none', 'exact', 'atleast', 'atmost'])
        if mode_choice == 'none':
            require_mode = 'none'
            require_k = 0
        elif mode_choice == 'exact':
            require_mode = 'exact'
            require_k = 1
        elif mode_choice == 'atleast':
            require_mode = 'atleast'
            require_k = 1
        else:
            require_mode = 'atmost'
            require_k = 1 if op_budget == 1 else random.choice([1, 2])

    distractors = _sample_distractors(path, kmin=6, kmax=20)
    dict_words = list(dict.fromkeys(path + distractors))

    try:
        steps = word_ladder_min_steps_v2(start, end, dict_words, op_budget, require_mode, require_k)
    except ValueError:
        dict_words = path[:]
        steps = word_ladder_min_steps_v2(start, end, dict_words, op_budget, require_mode, require_k)

    if steps < intended:
        dict_words = path[:]
        steps = word_ladder_min_steps_v2(start, end, dict_words, op_budget, require_mode, require_k)

    v_budget = max(0, _count_vowel_flips_on_path(path))
    v_mode, v_k = 'none', 0
    rule_text = _render_rule_text_v3(op_budget, require_mode, require_k, v_budget, v_mode, v_k, [], [])

    return {
        "start": start,
        "end": end,
        "dict": dict_words,
        "op_budget": op_budget,
        "require_mode": require_mode,
        "require_k": require_k,
        "v_budget": v_budget,
        "v_require_mode": v_mode,
        "v_require_k": v_k,
        "anchors": [],
        "banned": [],
        "steps": steps,
        "rule_text": rule_text
    }

# --------------------------
# Instance generator v3 (with anchors, forbiddens, vowel-flip constraints, uniqueness, robust)
# --------------------------
def generate_word_ladder_instance_v3() -> Dict[str, object]:
    # Try multiple times to ensure final instance has unique shortest path and intended steps
    for _attempt in range(40):
        chain_type = "mixed" if random.random() < 0.4 else "subst"
        chain = random.choice(_chain_mixed_templates() if chain_type == "mixed" else _chain_substitution_templates())

        path = [w.upper() for w in chain["path"]]
        start = chain["start"].upper()
        end = chain["end"].upper()
        intended = len(path) - 1
        len_changes = _count_length_changes(path)
        vowel_flips_on_path = _count_vowel_flips_on_path(path)

        # Randomized budgets and modes consistent with path existence
        if len_changes == 0:
            op_budget = random.choice([0, 1])
            require_mode = random.choice(['none', 'exact', 'atmost'])
            require_k = 0 if require_mode in ('none', 'exact') else (0 if op_budget == 0 else random.choice([0, 1]))
        else:
            op_budget = random.choice([1, 2])
            require_mode = random.choice(['none', 'exact', 'atleast', 'atmost'])
            if require_mode == 'exact':
                require_k = len_changes
            elif require_mode in ('atleast', 'atmost'):
                require_k = min(len_changes, op_budget)
            else:
                require_k = 0

        # Vowel-flip constraints
        v_budget = max(vowel_flips_on_path, random.choice([vowel_flips_on_path, vowel_flips_on_path + 1]))
        v_require_mode = random.choice(['none', 'exact', 'atmost'])
        if v_require_mode == 'exact':
            v_require_k = vowel_flips_on_path
        elif v_require_mode == 'atmost':
            v_require_k = v_budget
        else:
            v_require_k = 0

        # Anchors from inner nodes
        inner_nodes = [w for w in path[1:-1]]
        anchors_cnt = random.choice([0, 1, 1, 2]) if len(inner_nodes) >= 2 else (random.choice([0, 1]) if len(inner_nodes) >= 1 else 0)
        anchors = random.sample(inner_nodes, anchors_cnt) if anchors_cnt > 0 else []

        # Distractors & banned
        distractors = _sample_distractors(path, kmin=8, kmax=20)
        banned_cnt = random.choice([0, 0, 1, 2]) if len(distractors) >= 2 else (random.choice([0, 1]) if len(distractors) >= 1 else 0)
        banned = random.sample(distractors, banned_cnt) if banned_cnt > 0 else []

        dict_words = list(dict.fromkeys(path + distractors))

        # Validate uniqueness; if fail, calibrate to unique while keeping some distractors
        try:
            res = word_ladder_solve_v3(start, end, dict_words,
                                       op_budget, require_mode, require_k,
                                       v_budget, v_require_mode, v_require_k,
                                       anchors, banned, time_limit_sec=15)
            ok = (res["steps"] == intended and res["num_shortest_paths"] == 1)
            if not ok:
                raise ValueError("Non-unique or shorter-than-intended.")
        except Exception:
            # Start from path-only, then safely add distractors while preserving uniqueness
            safe_dict, res = _augment_with_safe_distractors(
                start, end, path, distractors,
                op_budget, require_mode, require_k,
                v_budget, v_require_mode, v_require_k,
                anchors, banned, target_min=5, target_max=10
            )
            dict_words = safe_dict[:]
            # If still not unique or wrong steps, force strict exact budgets and no anchors/banned
            if not (res["steps"] == intended and res["num_shortest_paths"] == 1):
                op_budget = max(op_budget, len_changes)
                require_mode = 'exact'
                require_k = len_changes
                v_budget = max(v_budget, vowel_flips_on_path)
                v_require_mode = 'exact'
                v_require_k = vowel_flips_on_path
                anchors = []
                banned = []
                res = word_ladder_solve_v3(start, end, dict_words,
                                           op_budget, require_mode, require_k,
                                           v_budget, v_require_mode, v_require_k,
                                           anchors, banned, time_limit_sec=15)

        # Final guard: if仍不唯一，回退为仅路径+严格预算；不满足则进行下一轮尝试
        if not (res["steps"] == intended and res["num_shortest_paths"] == 1):
            dict_words = path[:]
            anchors = []
            banned = []
            op_budget = len_changes
            require_mode = 'exact'
            require_k = len_changes
            v_budget = vowel_flips_on_path
            v_require_mode = 'exact'
            v_require_k = vowel_flips_on_path
            try:
                res2 = word_ladder_solve_v3(start, end, dict_words,
                                            op_budget, require_mode, require_k,
                                            v_budget, v_require_mode, v_require_k,
                                            anchors, banned, time_limit_sec=10)
            except Exception:
                continue
            if not (res2["steps"] == intended and res2["num_shortest_paths"] == 1):
                continue
            res = res2

        # Shuffle dictionary to avoid exposing path order as an obvious clue
        random.shuffle(dict_words)

        rule_text = _render_rule_text_v3(op_budget, require_mode, require_k,
                                         v_budget, v_require_mode, v_require_k,
                                         anchors, banned)

        return {
            "start": start,
            "end": end,
            "dict": dict_words,
            "op_budget": op_budget,
            "require_mode": require_mode,
            "require_k": require_k,
            "v_budget": v_budget,
            "v_require_mode": v_require_mode,
            "v_require_k": v_require_k,
            "anchors": anchors,
            "banned": banned,
            "steps": res["steps"],
            "path": res["path"],
            "rule_text": rule_text
        }

    # As a very last resort (should rarely happen), raise to let outer system retry
    raise RuntimeError("Failed to generate a unique shortest-path instance after multiple attempts.")

# --------------------------
# Formatter for path answer (no quotes)
# --------------------------
def format_path_no_quotes(path: List[str]) -> str:
    """
    Format a path like ['HEAD','HEAL','TEAL'] into [HEAD, HEAL, TEAL]
    """
    if not isinstance(path, list):
        return "[]"
    tokens = [str(w).upper() for w in path]
    return "[" + ", ".join(tokens) + "]"