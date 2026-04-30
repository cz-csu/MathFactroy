# puzzle_19_0.py
# Custom operators: coordinate generation, adjacency by mode, block partitions,
# region listing, parsing, formatting, randomized choices, text helpers,
# and cross-grid link utilities for advanced constraints.

from typing import List, Tuple, Dict, Any
import random

def generate_coords(rows: int, cols: int) -> List[str]:
    """Generate all 1-based grid coordinate KEYS as strings 'i_j'."""
    return [f"{i}_{j}" for i in range(1, rows + 1) for j in range(1, cols + 1)]

def generate_adjacent_pairs_by_mode(rows: int, cols: int, mode: str) -> List[Tuple[str, str]]:
    """
    Generate unordered adjacent pairs under a chosen mode:
    - 'king': 8-neighborhood (includes diagonals)
    - 'rook': 4-neighborhood (up, down, left, right only)
    Pairs are ('i_j', 'ni_nj') with i_j <= ni_nj for uniqueness.
    """
    if mode not in ('king', 'rook'):
        mode = 'king'
    if mode == 'king':
        offsets = [(-1,-1), (-1,0), (-1,1),
                   (0,-1),          (0,1),
                   (1,-1),  (1,0),  (1,1)]
    else:
        offsets = [(-1,0), (1,0), (0,-1), (0,1)]
    seen = set()
    pairs: List[Tuple[str, str]] = []
    for i in range(1, rows + 1):
        for j in range(1, cols + 1):
            for di, dj in offsets:
                ni, nj = i + di, j + dj
                if 1 <= ni <= rows and 1 <= nj <= cols:
                    a = f"{i}_{j}"
                    b = f"{ni}_{nj}"
                    key = (a, b) if a <= b else (b, a)
                    if key not in seen:
                        seen.add(key)
                        pairs.append(key)
    return pairs

def _label_name(idx: int) -> str:
    """
    Produce region labels: A,B,...,Z,A1,B1,...,Z1,A2,...
    """
    base = idx % 26
    suffix = idx // 26
    name = chr(ord('A') + base)
    if suffix > 0:
        name = f"{name}{suffix}"
    return name

def choose_factor(n: int, low: int, high: int) -> int:
    """
    Choose a random factor k of n within [low, high].
    If none exists, fall back to 1 (which always divides n).
    """
    candidates = [k for k in range(low, high + 1) if k > 0 and n % k == 0]
    if candidates:
        return random.choice(candidates)
    return 1

def block_partition(rows: int, cols: int, blocks_r: int, blocks_c: int) -> List[List[str]]:
    """
    Partition an rows x cols grid into blocks_r x blocks_c rectangular blocks.
    Returns label matrix labels[i][j] with region names.
    Requires rows % blocks_r == 0 and cols % blocks_c == 0 for full coverage.
    """
    if rows <= 0 or cols <= 0:
        raise ValueError("rows and cols must be positive")
    if blocks_r <= 0 or blocks_c <= 0:
        raise ValueError("blocks_r and blocks_c must be positive")
    if rows % blocks_r != 0 or cols % blocks_c != 0:
        raise ValueError("blocks_r must divide rows and blocks_c must divide cols")
    chunk_r = rows // blocks_r
    chunk_c = cols // blocks_c
    labels: List[List[str]] = [['' for _ in range(cols)] for _ in range(rows)]
    reg_idx = 0
    for br in range(blocks_r):
        for bc in range(blocks_c):
            name = _label_name(reg_idx)
            reg_idx += 1
            r_start = br * chunk_r
            r_end = r_start + chunk_r
            c_start = bc * chunk_c
            c_end = c_start + chunk_c
            for i in range(r_start, r_end):
                for j in range(c_start, c_end):
                    labels[i][j] = name
    return labels

def regions_from_grid(labels: List[List[str]]) -> List[str]:
    """Return sorted unique region names from label matrix."""
    s = set()
    for row in labels:
        for x in row:
            s.add(x)
    return sorted(s)

def parse_key(key: str) -> Tuple[int, int]:
    """Parse a grid key 'i_j' into integer tuple (i, j)."""
    i_str, j_str = key.split('_')
    return int(i_str), int(j_str)

def format_coords(coords: List[Tuple[int, int]], labels: List[List[str]], regions: List[str]) -> str:
    """
    Format coordinates into required string:
    [[A(r,c)(...) \n B(r,c)(...) \n ...]]
    Regions in alphabetical order; within each region sort by (row, col).
    """
    reg_map: Dict[str, List[Tuple[int, int]]] = {r: [] for r in regions}
    for (i, j) in coords:
        r = labels[i - 1][j - 1]
        reg_map[r].append((i, j))
    for r in reg_map:
        reg_map[r].sort(key=lambda t: (t[0], t[1]))
    lines = []
    for r in regions:
        coords_str = ''.join([f'({i},{j})' for (i, j) in reg_map[r]])
        lines.append(f'{r}{coords_str}')
    return '[[' + '\n'.join(lines) + ']]'

def combine_two(s1: str, s2: str) -> str:
    """Concatenate two formatted blocks with '===='."""
    return s1 + '====' + s2

def count_compare(sum_expr: Any, n: int, mode: str) -> Any:
    """
    Compare Sum to n according to mode:
    - 'exact' -> ==
    - 'at_most' -> <=
    - 'at_least' -> >=
    Default: exact.
    Returns a Z3 BoolRef.
    """
    if mode == 'at_most':
        return sum_expr <= n
    if mode == 'at_least':
        return sum_expr >= n
    return sum_expr == n

def pick_from(options: List[Any]) -> Any:
    """Pick one element from a list."""
    return random.choice(options)

def sample_wo_replace(items: List[Any], k: int) -> List[Any]:
    """Sample k distinct elements without replacement (truncate if k>len)."""
    if k <= 0:
        return []
    if k >= len(items):
        return items[:]
    return random.sample(items, k)

def sample_excluding(items: List[Any], k: int, exclude: List[Any]) -> List[Any]:
    """Sample k distinct elements from items excluding the given list."""
    pool = [x for x in items if x not in set(exclude)]
    return sample_wo_replace(pool, k)

def sample_no_adjacent(items: List[int], k: int) -> List[int]:
    """
    Sample k distinct integers from items with the constraint that
    no two chosen numbers are consecutive. If not enough can be found,
    fall back to a simple sample_wo_replace.
    """
    if k <= 0:
        return []
    items = sorted(items)
    best = []
    for _ in range(10):
        random.shuffle(items)
        ans = []
        for x in items:
            if all(abs(x - y) > 1 for y in ans):
                ans.append(x)
                if len(ans) == k:
                    break
        if len(ans) == k:
            return sorted(ans)
        if len(ans) > len(best):
            best = ans[:]
    if len(best) >= k:
        return sorted(best[:k])
    return sorted(sample_wo_replace(items, k))

def assign_region_counts(labels: List[List[str]], regions: List[str], base: int, uniform: bool) -> Dict[str, int]:
    """
    Assign per-region target counts.
    If uniform is True: all regions get 'base'.
    Else: each region gets a value in {base, base-1, base+1} clipped to [0, cap].
    """
    if uniform:
        return {r: base for r in regions}
    counts: Dict[str, int] = {r: 0 for r in regions}
    for i in range(len(labels)):
        for j in range(len(labels[0])):
            counts[labels[i][j]] += 1
    result: Dict[str, int] = {}
    for r in regions:
        cap = counts[r]
        choices = [base, max(0, base - 1)]
        if cap >= base + 1:
            choices.append(base + 1)
        val = random.choice(choices)
        val = min(max(val, 0), cap)
        result[r] = val
    return result

def format_key_list(keys: List[str]) -> str:
    """Format a list of 'i_j' keys into '(i,j)' strings joined by spaces. If empty, return '无'."""
    if not keys:
        return '无'
    parts = []
    for k in keys:
        i, j = parse_key(k)
        parts.append(f'({i},{j})')
    return ' '.join(parts)

def adjacency_text(mode: str) -> str:
    """Text for adjacency rule."""
    if mode == 'rook':
        return '星之间不能相邻不含对角仅上下左右'
    return '星之间不能相邻包含对角'

def mode_phrase(mode: str) -> str:
    """Text phrase for count mode."""
    if mode == 'at_most':
        return '至多'
    if mode == 'at_least':
        return '至少'
    return '恰有'

def describe_region_rule(regions: List[str], counts: Dict[str, int], phrase: str) -> str:
    """Summarize region rule text. If all equal, use compact form, else list per-region."""
    if not regions:
        return '无分区规则'
    vals = [counts[r] for r in regions]
    all_same = all(v == vals[0] for v in vals)
    if all_same:
        return f'每个分区{phrase} {vals[0]} 颗星'
    pairs = [f'{r}:{counts[r]}' for r in regions]
    return f'各分区{phrase}要求如下 ' + '，'.join(pairs)

# -----------------------
# Cross-grid helpers
# -----------------------
def range_list(n: int) -> List[int]:
    """Return [1, 2, ..., n]."""
    return list(range(1, n + 1))

def pair_lists(a: List[Any], b: List[Any]) -> List[Tuple[Any, Any]]:
    """Zip two lists into pairs; length equals min(len(a), len(b))."""
    return list(zip(a, b))

def format_rowcol_pairs(pairs: List[Tuple[int, int]]) -> str:
    """Format row-col equality pairs for text."""
    if not pairs:
        return '无行列链接'
    return '，'.join([f'行{r}↔列{c}' for r, c in pairs])

def choose_region_link_num(regions1: List[str], regions2: List[str]) -> int:
    """Choose number of region link pairs based on availability, up to 3."""
    m = min(len(regions1), len(regions2))
    if m <= 0:
        return 0
    return random.randint(1, min(3, m))

def choose_row_link_num(n: int) -> int:
    """Choose number of row↔col position links; small to keep feasibility."""
    # For n=6 return 2; for larger up to 3
    return min(3, max(2, n // 3))

def pair_regions(regions1: List[str], regions2: List[str], k: int) -> List[Tuple[str, str]]:
    """Pair k regions from two lists without replacement."""
    if k <= 0:
        return []
    k = min(k, len(regions1), len(regions2))
    left = sample_wo_replace(regions1, k)
    right = sample_wo_replace(regions2, k)
    return list(zip(left, right))

def format_region_pairs(pairs: List[Tuple[str, str]]) -> str:
    """Format region-region equality pairs for text."""
    if not pairs:
        return '无分区配对'
    return '，'.join([f'{a}↔{b}' for a, b in pairs])

def checkerboard_black_keys(rows: int, cols: int) -> List[str]:
    """Return all keys 'i_j' where (i+j) is even (black squares)."""
    return [f'{i}_{j}' for i in range(1, rows + 1) for j in range(1, cols + 1) if (i + j) % 2 == 0]

def complement_keys(rows: int, cols: int, keys: List[str]) -> List[str]:
    """Return the complement of a given key set within rows x cols."""
    all_keys = set(generate_coords(rows, cols))
    return [k for k in all_keys if k not in set(keys)]

def color_link_phrase(mode: str) -> str:
    """Describe the color link rule in text."""
    if mode == 'black1_eq_white2':
        return '网格1黑格星数等于网格2白格星数'
    return '网格1黑格星数等于网格2黑格星数'

def color_target_keys(rows: int, cols: int, mode: str) -> List[str]:
    """Return target color keys in grid2 based on mode."""
    black = checkerboard_black_keys(rows, cols)
    if mode == 'black1_eq_white2':
        return complement_keys(rows, cols, black)
    return black

def region_pairs_to_col_index_pairs(regions1: List[str], regions2: List[str], pairs: List[Tuple[str, str]]) -> List[Tuple[int, int]]:
    """
    For per-column partitions, regions are labeled in alphabetical order from left to right.
    Since 'regions' is sorted, its index+1 equals the column index.
    Convert region name pairs into (col_index1, col_index2) 1-based pairs.
    """
    res: List[Tuple[int, int]] = []
    for a, b in pairs:
        if a in regions1 and b in regions2:
            j1 = regions1.index(a) + 1
            j2 = regions2.index(b) + 1
            res.append((j1, j2))
    return res

# -----------------------
# New helpers to enforce feasibility
# -----------------------
def choose_rowcol_pairs(rows_list: List[int], cols_list: List[int], k: int) -> List[Tuple[int, int]]:
    """
    Choose k (row, col) pairs with:
    - columns pairwise non-adjacent,
    - rows distinct,
    - parity(row) == parity(col).
    """
    if k <= 0:
        return []
    # pick columns first with no adjacency
    cols_sel = sample_no_adjacent(cols_list, k)
    # Partition rows by parity
    rows_even = [r for r in rows_list if r % 2 == 0]
    rows_odd = [r for r in rows_list if r % 2 == 1]
    random.shuffle(rows_even)
    random.shuffle(rows_odd)
    used_rows: set = set()
    pairs: List[Tuple[int, int]] = []
    for c in cols_sel:
        pool = rows_even if (c % 2 == 0) else rows_odd
        # choose a row from the correct parity pool not used
        r_choice = None
        for r in pool:
            if r not in used_rows:
                r_choice = r
                break
        # fallback: if none left (should be rare), pick any unused row matching parity from all rows
        if r_choice is None:
            candidates = [r for r in rows_list if (r % 2 == c % 2) and (r not in used_rows)]
            if candidates:
                r_choice = random.choice(candidates)
            else:
                # ultimate fallback: ignore parity to avoid failure
                candidates2 = [r for r in rows_list if r not in used_rows]
                if not candidates2:
                    break
                r_choice = random.choice(candidates2)
        used_rows.add(r_choice)
        pairs.append((r_choice, c))
        if len(pairs) == k:
            break
    return pairs

def pair_regions_avoid_cols(regions1: List[str], regions2: List[str], k: int, exclude_cols: List[int]) -> List[Tuple[str, str]]:
    """
    Pair up to k regions (columns) between two grids such that:
    - right-side regions avoid columns in 'exclude_cols' (1-based indices),
    - parity of the column indices (odd/even) matches between the paired regions,
    - no right-side region is reused.
    Greedy pairing with randomness; returns as many pairs as feasible up to k.
    """
    if k <= 0:
        return []
    # Build candidate right regions excluding columns in exclude_cols
    cand_right: List[str] = []
    right_parity: Dict[str, int] = {}
    for idx, name in enumerate(regions2, start=1):
        if idx not in set(exclude_cols):
            cand_right.append(name)
            right_parity[name] = idx % 2
    if not cand_right:
        return []
    # Prepare left region list and compute their parities
    left_list = regions1[:]
    random.shuffle(left_list)
    left_parity: Dict[str, int] = {name: (regions1.index(name) + 1) % 2 for name in regions1}
    # Available right pool
    available_right = set(cand_right)
    pairs: List[Tuple[str, str]] = []
    # Try to satisfy up to k pairs with parity matching
    for left in left_list:
        if len(pairs) >= k:
            break
        lp = left_parity[left]
        candidates = [r for r in available_right if right_parity[r] == lp]
        if not candidates:
            continue
        r_choice = random.choice(candidates)
        available_right.remove(r_choice)
        pairs.append((left, r_choice))
    return pairs