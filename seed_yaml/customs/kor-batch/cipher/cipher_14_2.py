# cipher_14_1.py
# 说明：
# 提供以下函数：
# - encrypt_r: 使用规则加密（明文 -> 数字串密文），支持三元字段重排、索引进制转换、配对输出顺序重排、数字重标。
# - decrypt_r: 使用规则解密（数字串密文 -> 明文），逆置上述所有变换并按组落位还原原始顺序，最终剔除填充 '#'.
# - gen_plain: 随机生成 A-Z 的大写明文，长度在指定范围内。
# - build_rule: 随机构造密码规则（分组、配对模式与顺序、网格、索引进制、三元组顺序、数字重标）。
# - describe_rule: 将规则转为单行摘要文本，明确公开 pairs、pair_permute 与 digit_map 的具体值及解释。
# - verify_uniqueness: 唯一性验证（超时保护），对所有 27×27 字母对映射到三元组的最终数字进行碰撞检查，要求为双射。

from typing import Dict, Tuple, List, Any
import random
import string
import time


# ------------------------------
# 工具：字符网格与位置映射
# ------------------------------
def _shuffle_grid_letters() -> List[str]:
    letters = list(string.ascii_uppercase) + ['#']
    random.shuffle(letters)
    return letters


def _build_grid1_rows(shuffled_letters: List[str]) -> List[str]:
    assert len(shuffled_letters) == 27
    return [
        "".join(shuffled_letters[0:9]),
        "".join(shuffled_letters[9:18]),
        "".join(shuffled_letters[18:27]),
    ]


def _build_grid2_rows(shuffled_letters: List[str]) -> List[str]:
    assert len(shuffled_letters) == 27
    rows = []
    for i in range(0, 27, 3):
        rows.append("".join(shuffled_letters[i:i+3]))
    return rows  # 9 行，每行 3 个字符


def _build_grid_positions(grid_rows: List[str]) -> Dict[str, Tuple[int, int]]:
    pos: Dict[str, Tuple[int, int]] = {}
    for r, row_str in enumerate(grid_rows):
        for c, ch in enumerate(row_str):
            pos[ch] = (r, c)
    return pos


def _build_grid3() -> List[List[int]]:
    nums = list(range(1, 10))
    random.shuffle(nums)
    return [
        nums[0:3],
        nums[3:6],
        nums[6:9],
    ]


def _find_in_grid3(grid3: List[List[int]], val: int) -> Tuple[int, int]:
    for r in range(3):
        for c in range(3):
            if grid3[r][c] == val:
                return r, c
    raise ValueError(f"value {val} not found in grid3")


# ------------------------------
# 配对模板与顺序
# ------------------------------
def _make_pairs_adjacent(group_size: int) -> List[Tuple[int, int]]:
    return [(i, i + 1) for i in range(0, group_size, 2)]


def _make_pairs_mirror(group_size: int) -> List[Tuple[int, int]]:
    return [(i, group_size - 1 - i) for i in range(group_size // 2)]


def _make_pairs_stride2(group_size: int) -> List[Tuple[int, int]]:
    if group_size % 4 != 0:
        return []
    evens = list(range(0, group_size, 2))
    odds = list(range(1, group_size, 2))
    pairs: List[Tuple[int, int]] = []
    for i in range(0, len(evens), 2):
        if i + 1 < len(evens):
            pairs.append((evens[i], evens[i + 1]))
    for i in range(0, len(odds), 2):
        if i + 1 < len(odds):
            pairs.append((odds[i], odds[i + 1]))
    used = set()
    for a, b in pairs:
        used.add(a); used.add(b)
    if len(used) != group_size:
        return []
    return pairs


# ------------------------------
# 明文预处理与生成
# ------------------------------
def _sanitize_plaintext(s: str) -> str:
    s_upper = (s or "").upper()
    cleaned = []
    for ch in s_upper:
        if ("A" <= ch <= "Z") or (ch == "#"):
            cleaned.append(ch)
    return "".join(cleaned)


def gen_plain(min_len: int, max_len: int) -> str:
    if min_len <= 0:
        min_len = 1
    if max_len < min_len:
        max_len = min_len
    length = random.randint(min_len, max_len)
    return "".join(random.choice(string.ascii_uppercase) for _ in range(length))


# ------------------------------
# 规则构造与描述
# ------------------------------
def build_rule(group_min: int,
               group_max: int,
               pair_mode_pool: List[str],
               idx_base_pool: List[int],
               shuffle_grids: bool,
               digit_map_enabled_pool: List[bool]) -> Dict[str, Any]:
    low = max(2, group_min)
    high = max(low, group_max)
    candidates = [g for g in range(low, high + 1) if g % 2 == 0]
    if not candidates:
        candidates = [6]
    group_size = random.choice(candidates)

    mode = random.choice(pair_mode_pool) if pair_mode_pool else 'adjacent'
    if mode == 'adjacent':
        pairs = _make_pairs_adjacent(group_size)
    elif mode == 'mirror':
        pairs = _make_pairs_mirror(group_size)
    else:
        pairs = _make_pairs_stride2(group_size)
        if not pairs:
            mode = 'adjacent'
            pairs = _make_pairs_adjacent(group_size)

    pair_permute = list(range(len(pairs)))
    random.shuffle(pair_permute)

    if shuffle_grids:
        letters1 = _shuffle_grid_letters()
        letters2 = _shuffle_grid_letters()
        grid1_rows = _build_grid1_rows(letters1)
        grid2_rows = _build_grid2_rows(letters2)
    else:
        grid1_rows = ["QWERTYUIO", "PASDFGHJK", "LZXCVBNM#"]
        grid2_rows = ["QWE", "RTY", "UIO", "PAS", "DFG", "HJK", "LZX", "CVB", "NM#"]

    grid3 = _build_grid3()

    idx_base = random.choice(idx_base_pool) if idx_base_pool else 0
    fields = [0, 1, 2]
    random.shuffle(fields)

    digit_map_enabled = random.choice(digit_map_enabled_pool) if digit_map_enabled_pool else False
    digit_map = list(range(10))
    inv_digit_map = list(range(10))
    if digit_map_enabled:
        digit_map = list(range(10))
        random.shuffle(digit_map)
        inv_digit_map = [0] * 10
        for i, v in enumerate(digit_map):
            inv_digit_map[v] = i

    rule = {
        "group_size": group_size,
        "pair_mode": mode,
        "pairs": pairs,
        "pair_permute": pair_permute,
        "grid1_rows": grid1_rows,
        "grid2_rows": grid2_rows,
        "grid3": grid3,
        "idx_base": idx_base,
        "triple_order": fields,
        "digit_map_enabled": digit_map_enabled,
        "digit_map": digit_map,
        "inv_digit_map": inv_digit_map,
    }
    return rule


def describe_rule(rule: Dict[str, Any]) -> str:
    group_size = rule["group_size"]
    mode = rule["pair_mode"]
    idx_base = rule["idx_base"]
    order = rule["triple_order"]
    g1 = " / ".join(rule["grid1_rows"])
    g2 = "; ".join(rule["grid2_rows"])
    g3 = " / ".join([" ".join(str(x) for x in row) for row in rule["grid3"]])
    perm = rule["pair_permute"]
    pairs = rule["pairs"]
    digit_on = rule["digit_map_enabled"]
    digit_map = rule["digit_map"]

    label_map = {0: "l1_col_base", 1: "num3", 2: "l2_row_base"}
    triple_order_text = "[" + ", ".join(label_map[i] for i in order) + "]"

    if mode == "adjacent":
        mode_desc = "adjacent pairs like (0,1),(2,3)..."
    elif mode == "mirror":
        mode_desc = "mirror pairs like (0,G-1),(1,G-2)..."
    else:
        mode_desc = "stride-2 pairs covering even and odd chains (G divisible by 4; otherwise fallback)"

    pairs_text = "[" + ", ".join(f"({a},{b})" for (a, b) in pairs) + "]"
    perm_text = "[" + ", ".join(str(i) for i in perm) + "]"

    if digit_on:
        # map[i] 的值含义：输出数字 i 替换为 digit_map[i]
        digit_text = "digit map ON with map[i] -> " + "[" + ", ".join(str(x) for x in digit_map) + "]"
    else:
        digit_text = "digit map OFF"

    return f"Group size = {group_size}; pair mode = {mode} ({mode_desc}); pairs {pairs_text}; pair output order (index list) {perm_text}; index base = {idx_base}; triple order = {triple_order_text}; {digit_text}; grid1 [{g1}]; grid2 [{g2}]; grid3 [{g3}]"


# ------------------------------
# 加密与解密
# ------------------------------
def encrypt_r(plaintext: str, rule: Dict[str, Any]) -> str:
    grid1_rows = rule["grid1_rows"]
    grid2_rows = rule["grid2_rows"]
    grid3 = rule["grid3"]
    idx_base = rule["idx_base"]
    pairs = rule["pairs"]
    pair_permute = rule["pair_permute"]
    group_size = rule["group_size"]
    triple_order = rule["triple_order"]
    digit_on = rule["digit_map_enabled"]
    digit_map = rule["digit_map"]

    g1_pos = _build_grid_positions(grid1_rows)
    g2_pos = _build_grid_positions(grid2_rows)

    text = _sanitize_plaintext(plaintext)
    if len(text) % group_size != 0:
        pad = group_size - (len(text) % group_size)
        text += "#" * pad

    out_digits: List[str] = []
    for i in range(0, len(text), group_size):
        group = text[i:i+group_size]
        for idx in pair_permute:
            a, b = pairs[idx]
            L1 = group[a]
            L2 = group[b]
            if L1 not in g1_pos:
                raise ValueError(f"L1='{L1}' not in grid1")
            if L2 not in g2_pos:
                raise ValueError(f"L2='{L2}' not in grid2")
            l1_row, l1_col = g1_pos[L1]
            l2_row, l2_col = g2_pos[L2]
            num3 = grid3[l1_row][l2_col]
            l1_col_base = l1_col + idx_base
            l2_row_base = l2_row + idx_base
            fields = [l1_col_base, num3, l2_row_base]
            triple = [fields[idx2] for idx2 in triple_order]
            if digit_on:
                triple = [digit_map[d] for d in triple]
            out_digits.extend(str(d) for d in triple)
    return "".join(out_digits)


def decrypt_r(ciphertext: str, rule: Dict[str, Any]) -> str:
    grid1_rows = rule["grid1_rows"]
    grid2_rows = rule["grid2_rows"]
    grid3 = rule["grid3"]
    idx_base = rule["idx_base"]
    triple_order = rule["triple_order"]
    digit_on = rule["digit_map_enabled"]
    inv_digit_map = rule["inv_digit_map"]
    pairs = rule["pairs"]
    pair_permute = rule["pair_permute"]
    group_size = rule["group_size"]

    inv_order = [0, 0, 0]
    for out_pos, field_idx in enumerate(triple_order):
        inv_order[out_pos] = field_idx

    s = "".join(ch for ch in (ciphertext or "") if ch.isdigit())
    if len(s) % 3 != 0:
        raise ValueError("Ciphertext length must be a multiple of 3.")

    triples_total = len(s) // 3
    triples_per_group = len(pairs)
    if triples_total % triples_per_group != 0:
        raise ValueError("Ciphertext groups do not align with rule pairs.")

    groups_count = triples_total // triples_per_group

    pos = 0
    rebuilt_chars: List[str] = []
    for g in range(groups_count):
        group_chars = ["?"] * group_size
        for j in range(triples_per_group):
            d0 = int(s[pos]); d1 = int(s[pos + 1]); d2 = int(s[pos + 2]); pos += 3
            digits = [d0, d1, d2]
            if digit_on:
                digits = [inv_digit_map[d] for d in digits]

            fields = [None, None, None]  # [l1_col_base, num3, l2_row_base]
            fields[inv_order[0]] = digits[0]
            fields[inv_order[1]] = digits[1]
            fields[inv_order[2]] = digits[2]

            l1_col_base = int(fields[0])
            num3 = int(fields[1])
            l2_row_base = int(fields[2])

            l1_col = l1_col_base - idx_base
            l2_row = l2_row_base - idx_base

            if not (0 <= l1_col < 9):
                raise ValueError(f"Grid1 col out of range: {l1_col}")
            if not (1 <= num3 <= 9):
                raise ValueError(f"grid3 value must be 1..9, got {num3}")
            if not (0 <= l2_row < 9):
                raise ValueError(f"Grid2 row out of range: {l2_row}")

            l1_row, l2_col = _find_in_grid3(grid3, num3)
            p1 = grid1_rows[l1_row][l1_col]
            p2 = grid2_rows[l2_row][l2_col]

            a, b = pairs[pair_permute[j]]
            group_chars[a] = p1
            group_chars[b] = p2

        rebuilt_chars.extend(group_chars)
    return "".join(rebuilt_chars).rstrip("#")


# ------------------------------
# 唯一性验证
# ------------------------------
def verify_uniqueness(rule: Dict[str, Any], timeout_sec: int) -> bool:
    start = time.time()
    grid1_rows = rule["grid1_rows"]
    grid2_rows = rule["grid2_rows"]
    grid3 = rule["grid3"]
    idx_base = rule["idx_base"]
    triple_order = rule["triple_order"]
    digit_on = rule["digit_map_enabled"]
    digit_map = rule["digit_map"]

    g1_pos = _build_grid_positions(grid1_rows)
    g2_pos = _build_grid_positions(grid2_rows)

    chars1 = [grid1_rows[r][c] for r in range(3) for c in range(9)]
    chars2 = [grid2_rows[r][c] for r in range(9) for c in range(3)]

    seen: Dict[Tuple[int, int, int], Tuple[str, str]] = {}
    for L1 in chars1:
        for L2 in chars2:
            if time.time() - start > timeout_sec:
                return False
            l1_row, l1_col = g1_pos[L1]
            l2_row, l2_col = g2_pos[L2]
            num3 = grid3[l1_row][l2_col]
            l1_col_base = l1_col + idx_base
            l2_row_base = l2_row + idx_base
            fields = [l1_col_base, num3, l2_row_base]
            triple = [fields[idx2] for idx2 in triple_order]
            if digit_on:
                triple = [digit_map[d] for d in triple]
            key = (triple[0], triple[1], triple[2])
            if key in seen:
                prev = seen[key]
                if prev != (L1, L2):
                    return False
            else:
                seen[key] = (L1, L2)
    return True