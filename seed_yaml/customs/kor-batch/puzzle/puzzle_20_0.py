# puzzle_20_0.py
from typing import List, Tuple, Dict, Set

def _key(i: int, j: int) -> str:
    return f"{i}_{j}"

def _parse_key(k: str) -> Tuple[int, int]:
    i_str, j_str = k.split("_")
    return int(i_str), int(j_str)

def build_cell_keys(n: int, m: int) -> List[str]:
    """Return all cell keys in row-major order, key format 'i_j'."""
    return [_key(i, j) for i in range(n) for j in range(m)]

def neighbors_orth_keys(keys: List[str], n: int, m: int) -> Dict[str, List[str]]:
    """Return a dict mapping each key to its orthogonal neighbors (by key)."""
    key_set: Set[str] = set(keys)
    res: Dict[str, List[str]] = {}
    for k in keys:
        i, j = _parse_key(k)
        nbrs: List[str] = []
        for di, dj in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            ni, nj = i + di, j + dj
            nk = _key(ni, nj)
            if 0 <= ni < n and 0 <= nj < m and nk in key_set:
                nbrs.append(nk)
        res[k] = nbrs
    return res

def neighbors_8_keys(keys: List[str], n: int, m: int) -> Dict[str, List[str]]:
    """Return a dict mapping each key to its 8-neighbors (including diagonals) by key."""
    key_set: Set[str] = set(keys)
    res: Dict[str, List[str]] = {}
    for k in keys:
        i, j = _parse_key(k)
        nbrs: List[str] = []
        for di in [-1, 0, 1]:
            for dj in [-1, 0, 1]:
                if di == 0 and dj == 0:
                    continue
                ni, nj = i + di, j + dj
                nk = _key(ni, nj)
                if 0 <= ni < n and 0 <= nj < m and nk in key_set:
                    nbrs.append(nk)
        res[k] = nbrs
    return res

def coords_to_keys(trees: List[Tuple[int, int]]) -> List[str]:
    """Convert list of (i, j) tuples to list of 'i_j' keys."""
    return [_key(i, j) for (i, j) in trees]

def build_rows(n: int, m: int) -> List[List[str]]:
    """Return list of rows, each row is a list of cell keys in row-major within that row."""
    return [[_key(i, j) for j in range(m)] for i in range(n)]

def build_cols(n: int, m: int) -> List[List[str]]:
    """Return list of columns, each column is a list of cell keys in top-down order."""
    return [[_key(i, j) for i in range(n)] for j in range(m)]

def build_blocks2x2(n: int, m: int) -> List[List[str]]:
    """Return all 2x2 blocks as lists of cell keys."""
    blocks: List[List[str]] = []
    for i in range(n - 1):
        for j in range(m - 1):
            blocks.append([_key(i, j), _key(i, j + 1), _key(i + 1, j), _key(i + 1, j + 1)])
    return blocks

def build_bands(n: int, m: int, mode: int, band_num: int) -> List[List[str]]:
    """
    Partition grid into 'band_num' bands.
    mode=1: vertical stripes by columns.
    mode=2: horizontal stripes by rows.
    """
    bands: List[List[str]] = []
    if mode == 1:
        # vertical
        base = m // band_num
        rem = m % band_num
        start = 0
        for b in range(band_num):
            width = base + (1 if b < rem else 0)
            cols = list(range(start, start + width))
            start += width
            group: List[str] = []
            for i in range(n):
                for j in cols:
                    group.append(_key(i, j))
            bands.append(group)
    else:
        # horizontal
        base = n // band_num
        rem = n % band_num
        start = 0
        for b in range(band_num):
            height = base + (1 if b < rem else 0)
            rows = list(range(start, start + height))
            start += height
            group: List[str] = []
            for i in rows:
                for j in range(m):
                    group.append(_key(i, j))
            bands.append(group)
    return bands

def _dir_between(a: str, b: str) -> str:
    """Return 'N','S','W','E' if b is orth neighbor of a in that direction."""
    ai, aj = _parse_key(a)
    bi, bj = _parse_key(b)
    if bi == ai - 1 and bj == aj:
        return 'N'
    if bi == ai + 1 and bj == aj:
        return 'S'
    if bi == ai and bj == aj - 1:
        return 'W'
    if bi == ai and bj == aj + 1:
        return 'E'
    return ''

def _neighbor_by_dir(a: str, d: str, n: int, m: int) -> str:
    """Return neighbor key from a by direction d if valid, else empty string."""
    ai, aj = _parse_key(a)
    if d == 'N':
        ni, nj = ai - 1, aj
    elif d == 'S':
        ni, nj = ai + 1, aj
    elif d == 'W':
        ni, nj = ai, aj - 1
    elif d == 'E':
        ni, nj = ai, aj + 1
    else:
        return ''
    if 0 <= ni < n and 0 <= nj < m:
        return _key(ni, nj)
    return ''

def _choose_alt_dir(actual: str, i: int, j: int, n: int, m: int) -> str:
    """
    Deterministic alternative direction choice:
    - If actual is vertical, alt is horizontal; if actual is horizontal, alt is vertical.
    - Tie-break by parity of (i + j) to diversify.
    - Ensure valid neighbor exists; if not, fall back to the opposite in the other axis.
    """
    if actual in ('N', 'S'):
        primary = 'E' if ((i + j) % 2 == 0) else 'W'
        fallback = 'W' if primary == 'E' else 'E'
    else:
        primary = 'N' if ((i + j) % 2 == 0) else 'S'
        fallback = 'S' if primary == 'N' else 'N'
    return primary if _neighbor_by_dir(_key(i, j), primary, n, m) != '' else fallback

def build_dir_hints_map(tree_keys: List[str], orth_nbrs: Dict[str, List[str]], tent_keys: List[str], hint_two_dirs: bool, n: int, m: int) -> Dict[str, List[str]]:
    """
    For a subset of trees (deterministic selection: first half by index),
    build allowed neighbor keys lists that must contain the true tent neighbor and one alternative direction if hint_two_dirs is True.
    """
    tset: Set[str] = set(tent_keys)
    hinted: Dict[str, List[str]] = {}
    # subset: first half of trees by iteration order
    take = max(1, len(tree_keys) // 2)
    for idx, tk in enumerate(tree_keys):
        if idx >= take:
            break
        # find actual tent neighbor among orth neighbors
        true_neighbor = ''
        true_dir = ''
        for nb in orth_nbrs.get(tk, []):
            if nb in tset:
                true_neighbor = nb
                true_dir = _dir_between(tk, nb)
                break
        if true_neighbor == '':
            continue
        if hint_two_dirs:
            ti, tj = _parse_key(tk)
            alt_dir = _choose_alt_dir(true_dir, ti, tj, n, m)
            alt_nb = _neighbor_by_dir(tk, alt_dir, n, m)
            allowed = [true_neighbor]
            if alt_nb != '' and alt_nb in orth_nbrs.get(tk, []):
                if alt_nb not in allowed:
                    allowed.append(alt_nb)
            hinted[tk] = allowed
        else:
            hinted[tk] = [true_neighbor]
    return hinted

def dir_hint_text_from_map(hint_map: Dict[str, List[str]]) -> str:
    """
    Render hint map as a compact string without braces:
    '[(i,j)->N/E; ...]' where directions are extracted from key deltas.
    """
    parts: List[str] = []
    for tk, nbs in hint_map.items():
        i, j = _parse_key(tk)
        dirs: List[str] = []
        for nb in nbs:
            d = _dir_between(tk, nb)
            if d != '':
                dirs.append(d)
        parts.append(f"({i},{j})->" + "/".join(dirs))
    return "[" + "; ".join(parts) + "]"

def compute_band_counts(bands: List[List[str]], tent_keys: List[str]) -> List[int]:
    """Count tents in each band."""
    tset: Set[str] = set(tent_keys)
    counts: List[int] = []
    for group in bands:
        c = 0
        for k in group:
            if k in tset:
                c += 1
        counts.append(c)
    return counts

def band_boundaries(n: int, m: int, mode: int, band_num: int) -> List[Tuple[int, int]]:
    """
    Return inclusive index ranges for each band along the split axis.
    mode=1: vertical split by columns -> ranges are (start_col, end_col)
    mode=2: horizontal split by rows    -> ranges are (start_row, end_row)
    """
    bounds: List[Tuple[int, int]] = []
    if mode == 1:
        base = m // band_num
        rem = m % band_num
        start = 0
        for b in range(band_num):
            width = base + (1 if b < rem else 0)
            bounds.append((start, start + width - 1))
            start += width
    else:
        base = n // band_num
        rem = n % band_num
        start = 0
        for b in range(band_num):
            height = base + (1 if b < rem else 0)
            bounds.append((start, start + height - 1))
            start += height
    return bounds

def format_band_ranges_text(boundaries: List[Tuple[int, int]], mode: int) -> str:
    """
    Human-readable band ranges, 0-based indices to match coordinates in the puzzle.
    Example: '分区1 列0-3；分区2 列4-7'
    """
    parts: List[str] = []
    for idx, (s, e) in enumerate(boundaries, start=1):
        axis = "列" if mode == 1 else "行"
        parts.append(f"分区{idx} {axis}{s}-{e}")
    # Use Chinese semicolon to avoid ambiguity in text
    return "；".join(parts)

def format_answer_values(n: int, m: int, trees: List[Tuple[int, int]], tent_values: List[bool]) -> str:
    """
    Build the final answer string in the format:
    [[row1,row2,...]], each row is tokens separated by spaces, rows separated by comma.
    Token per cell: 'T' if tree, 'C' if tent, else 'X'.
    The order of tent_values must be row-major (i then j).
    """
    tree_set = set(trees)
    rows = []
    idx = 0
    for i in range(n):
        row_tokens = []
        for j in range(m):
            is_tree = (i, j) in tree_set
            is_tent = tent_values[idx]
            idx += 1
            if is_tree:
                row_tokens.append('T')
            elif is_tent:
                row_tokens.append('C')
            else:
                row_tokens.append('X')
        rows.append(' '.join(row_tokens))
    return '[[' + ','.join(rows) + ']]'