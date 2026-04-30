# filename: puzzle_19_7.py
import random
from collections import OrderedDict
from itertools import combinations

# -----------------------------
# Region utilities
# -----------------------------
def list_regions(grid):
    seen = OrderedDict()
    for r in range(len(grid)):
        for c in range(len(grid[r])):
            seen[grid[r][c]] = True
    return list(seen.keys())

def build_region_map(grid):
    region_map = {}
    n = len(grid)
    for r in range(n):
        for c in range(n):
            reg = grid[r][c]
            region_map.setdefault(reg, []).append((r, c))
    return region_map

def _neighbors4(n, r, c):
    if r > 0:
        yield (r - 1, c)
    if r < n - 1:
        yield (r + 1, c)
    if c > 0:
        yield (r, c - 1)
    if c < n - 1:
        yield (r, c + 1)

def _label_names(k):
    labels = []
    alphabet = [chr(ord('A') + i) for i in range(26)]
    labels.extend(alphabet)
    if k > len(labels):
        for a in alphabet:
            for b in alphabet:
                labels.append(a + b)
                if len(labels) >= k:
                    break
            if len(labels) >= k:
                break
    return labels[:k]

def generate_region_grid(n):
    """
    生成一个n×n网格的连通分区方案（恰好n个分区），每个分区4连通，尽量均衡。
    多源生长+平衡策略。
    返回值：二维列表，元素为分区标签字符串。
    """
    region_count = n
    grid = [[None for _ in range(n)] for _ in range(n)]
    labels = _label_names(region_count)

    all_cells = [(r, c) for r in range(n) for c in range(n)]
    random.shuffle(all_cells)
    seeds = all_cells[:region_count]

    frontiers = [set() for _ in range(region_count)]
    sizes = [0 for _ in range(region_count)]

    for i, (sr, sc) in enumerate(seeds):
        grid[sr][sc] = labels[i]
        sizes[i] = 1
        for nr, nc in _neighbors4(n, sr, sc):
            if grid[nr][nc] is None:
                frontiers[i].add((nr, nc))

    assigned = region_count

    while assigned < n * n:
        candidates = [i for i in range(region_count) if frontiers[i]]
        if not candidates:
            found = False
            for r in range(n):
                for c in range(n):
                    if grid[r][c] is None:
                        neigh_labels = set(grid[nr][nc] for (nr, nc) in _neighbors4(n, r, c) if grid[nr][nc] is not None)
                        if neigh_labels:
                            neigh_idxs = [labels.index(lbl) for lbl in neigh_labels]
                            best = min(neigh_idxs, key=lambda idx: sizes[idx] + random.random() * 0.1)
                            grid[r][c] = labels[best]
                            sizes[best] += 1
                            assigned += 1
                            for nr, nc in _neighbors4(n, r, c):
                                if grid[nr][nc] is None:
                                    frontiers[best].add((nr, nc))
                            found = True
                            break
                if found:
                    break
            if not found:
                idx = random.randrange(region_count)
                for r in range(n):
                    for c in range(n):
                        if grid[r][c] is None:
                            grid[r][c] = labels[idx]
                            sizes[idx] += 1
                            assigned += 1
                break
            else:
                continue

        idx = min(candidates, key=lambda i: (sizes[i], random.random()))
        r, c = random.choice(tuple(frontiers[idx]))
        if grid[r][c] is None:
            grid[r][c] = labels[idx]
            sizes[idx] += 1
            assigned += 1
            frontiers[idx].discard((r, c))
            for nr, nc in _neighbors4(n, r, c):
                if grid[nr][nc] is None:
                    frontiers[idx].add((nr, nc))
        else:
            frontiers[idx].discard((r, c))

    return grid

# -----------------------------
# Grid helpers and adjacency
# -----------------------------
def grid_to_string(grid):
    lines = []
    for row in grid:
        lines.append(" ".join(str(x) for x in row))
    return "\n".join(lines)

def index_strings(n):
    return [str(i) for i in range(n)]

def pick_adj_flag():
    return random.random() < 0.7

def gen_adjacency_pairs_mode(n, include_diagonals):
    pairs = []
    if include_diagonals:
        for r in range(n):
            for c in range(n):
                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        if dr == 0 and dc == 0:
                            continue
                        rr = r + dr
                        cc = c + dc
                        if 0 <= rr < n and 0 <= cc < n:
                            if (r, c) < (rr, cc):
                                pairs.append(((r, c), (rr, cc)))
    else:
        for r in range(n):
            for c in range(n):
                for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    rr = r + dr
                    cc = c + dc
                    if 0 <= rr < n and 0 <= cc < n:
                        if (r, c) < (rr, cc):
                            pairs.append(((r, c), (rr, cc)))
    return pairs

def permute_regions(grid):
    labels = list_regions(grid)
    shuffled = labels[:]
    random.shuffle(shuffled)
    mapping = {old: new for old, new in zip(labels, shuffled)}
    n = len(grid)
    new_grid = []
    for r in range(n):
        row = []
        for c in range(len(grid[r])):
            row.append(mapping[grid[r][c]])
        new_grid.append(row)
    return new_grid

# -----------------------------
# Helpers for layout & quotas
# -----------------------------
def _adjacent_cells(n, r, c, include_diagonals=True):
    if include_diagonals:
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                rr = r + dr
                cc = c + dc
                if 0 <= rr < n and 0 <= cc < n:
                    yield (rr, cc)
    else:
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            rr = r + dr
            cc = c + dc
            if 0 <= rr < n and 0 <= cc < n:
                yield (rr, cc)

def _build_blocked_map(n, include_diagonals):
    blocked = {}
    for r in range(n):
        for c in range(n):
            s = set(_adjacent_cells(n, r, c, include_diagonals))
            s.add((r, c))
            blocked[(r, c)] = s
    return blocked

def find_star_layout(region_grid, n, k, include_diagonals=True):
    region_map = build_region_map(region_grid)
    regions = list(region_map.keys())
    blocked_map = _build_blocked_map(n, include_diagonals)
    rng = random.Random()

    if k == 1:
        placed = set()
        forbidden = set()

        tmp_regions = regions[:]
        rng.shuffle(tmp_regions)
        unassigned = set(tmp_regions)

        def avail_cells(reg):
            return [cell for cell in region_map[reg] if cell not in forbidden]

        def backtrack():
            if not unassigned:
                return True
            reg = min(unassigned, key=lambda rname: len(avail_cells(rname)))
            candidates = avail_cells(reg)
            if not candidates:
                return False
            rng.shuffle(candidates)
            for cell in candidates:
                unassigned.remove(reg)
                placed.add(cell)
                old_forbidden = set(forbidden)
                forbidden.update(blocked_map[cell])

                dead = any(len(avail_cells(rn)) == 0 for rn in unassigned)
                if not dead and backtrack():
                    return True

                placed.remove(cell)
                forbidden.clear()
                forbidden.update(old_forbidden)
                unassigned.add(reg)
            return False

        if backtrack():
            return sorted(list(placed))
        else:
            raise ValueError("No feasible star layout found (k=1).")
    else:
        regions.sort(key=lambda reg: len(region_map[reg]))
        rng.shuffle(regions)

        placed = set()
        forbidden = set()

        def candidates_for_region(reg):
            cells = region_map[reg][:]
            rng.shuffle(cells)
            cells = [cell for cell in cells if cell not in forbidden]
            valid_sets = []
            if k == 1:
                for cell in cells:
                    valid_sets.append((cell,))
                return valid_sets
            else:
                for comb in combinations(cells, k):
                    ok = True
                    for (r1, c1) in comb:
                        for (r2, c2) in comb:
                            if (r1, c1) == (r2, c2):
                                continue
                            if (r2, c2) in blocked_map[(r1, c1)]:
                                ok = False
                                break
                        if not ok:
                            break
                    if not ok:
                        continue
                    if any(cell in forbidden for cell in comb):
                        continue
                    valid_sets.append(comb)
                rng.shuffle(valid_sets)
                return valid_sets

        def backtrack(idx):
            if idx == len(regions):
                return True
            reg = regions[idx]
            cands = candidates_for_region(reg)
            for cand in cands:
                added_forbidden = set()
                for cell in cand:
                    placed.add(cell)
                    added_forbidden |= blocked_map[cell]
                old_forbidden = set(forbidden)
                forbidden.update(added_forbidden)
                if backtrack(idx + 1):
                    return True
                for cell in cand:
                    placed.remove(cell)
                forbidden.clear()
                forbidden.update(old_forbidden)
            return False

        if backtrack(0):
            return list(sorted(placed))
        else:
            raise ValueError("No feasible star layout found (k>1).")

def quotas_from_layout(star_layout, n):
    row_quota = [0] * n
    col_quota = [0] * n
    for (r, c) in star_layout:
        row_quota[r] += 1
        col_quota[c] += 1
    return row_quota, col_quota

def diag_quota(star_layout, n, which):
    sset = set(star_layout)
    if which == 'main':
        return sum(1 for r in range(n) if (r, r) in sset)
    else:
        return sum(1 for r in range(n) if (r, n - 1 - r) in sset)

def ring_layers(n):
    layers = []
    max_i = (n - 1) // 2
    for i in range(max_i + 1):
        ring = []
        for r in range(n):
            for c in range(n):
                if min(r, c, n - 1 - r, n - 1 - c) == i:
                    ring.append((r, c))
        layers.append(ring)
    return layers

def ring_quotas(star_layout, n):
    layers = ring_layers(n)
    sset = set(star_layout)
    quotas = []
    for ring in layers:
        quotas.append(sum(1 for (r, c) in ring if (r, c) in sset))
    return quotas

# -----------------------------
# Givens selectors
# -----------------------------
def select_givens(star_layout, count):
    m = min(count, len(star_layout))
    if m <= 0:
        return []
    star_sorted = sorted(star_layout)
    anchor = star_sorted[0]
    if m == 1:
        return [anchor]
    rest = star_sorted[1:]
    pick = random.sample(rest, m - 1) if len(rest) >= (m - 1) else rest[:]
    pick.append(anchor)
    pick.sort()
    return pick

def select_no_givens(star_layout, n, count, givens=None, region_grid=None):
    star_set = set(star_layout)
    chosen = set()

    if region_grid is not None:
        region_map = build_region_map(region_grid)
        per_region_cap = random.choice([2, 2, 3])
        for reg, cells in region_map.items():
            non_star_cells = [xy for xy in cells if xy not in star_set]
            if len(non_star_cells) > per_region_cap:
                keep = set(random.sample(non_star_cells, per_region_cap))
                for xy in non_star_cells:
                    if xy not in keep:
                        chosen.add(xy)

    if givens:
        for (gr, gc) in givens:
            for rc in _adjacent_cells(n, gr, gc, include_diagonals=True):
                if rc not in star_set:
                    chosen.add(rc)

    chosen_list = sorted(list(chosen))
    if len(chosen_list) > count:
        return chosen_list[:count]

    empties_pool = [(r, c) for r in range(n) for c in range(n) if (r, c) not in star_set and (r, c) not in chosen]
    remaining = count - len(chosen_list)
    if remaining > 0 and empties_pool:
        extra = random.sample(empties_pool, min(remaining, len(empties_pool)))
        chosen_list.extend(extra)

    chosen_list.sort()
    return chosen_list

# -----------------------------
# Rule type and hint toggles
# -----------------------------
def pick_region_rule_type():
    r = random.random()
    if r < 0.7:
        return 'exact'
    elif r < 0.85:
        return 'at_least'
    else:
        return 'at_most'

def pick_show_row_flag(n, k):
    return random.random() < 0.8

def pick_show_col_flag(n, k, show_row):
    if not show_row:
        return True
    return random.random() < 0.7

def pick_use_diag_main(n, k):
    return random.random() < 0.35

def pick_use_diag_anti(n, k):
    return random.random() < 0.25

def pick_use_ring_quota(n, k, show_row, show_col):
    if show_row and show_col:
        return random.random() < 0.5
    return True

def pick_use_band_quota(n, k, show_row, show_col):
    if show_row and show_col:
        return random.random() < 0.5
    return True

def pick_use_checker_quota(n, k, show_row, show_col, ring_flag):
    base = 0.5
    if not (show_row or show_col):
        base = 0.8
    if ring_flag:
        base -= 0.1
    base = max(0.2, min(0.85, base))
    return random.random() < base

def pick_use_border_quota(n, k):
    return random.random() < 0.6

def pick_row_diff_pairs(n, row_quota, show_row):
    if show_row:
        return []
    idxs = list(range(n))
    random.shuffle(idxs)
    pairs = []
    m = 1 if n <= 9 else 2
    used = set()
    for i in range(len(idxs)):
        if len(pairs) >= m:
            break
        for j in range(i + 1, len(idxs)):
            r1, r2 = idxs[i], idxs[j]
            if (r1 in used) or (r2 in used):
                continue
            d = row_quota[r1] - row_quota[r2]
            pairs.append((r1, r2, d))
            used.add(r1)
            used.add(r2)
            break
    return pairs

# -----------------------------
# Complex quotas: bands, checkerboard, border
# -----------------------------
def partition_bands(n):
    """
    将行按连续分段切分为2-4个带，每带至少包含2行。
    返回：bands，列表，每个元素为该带的单元格坐标列表[(r,c),...]
    """
    min_band = 2
    max_bands = 4
    candidates = [b for b in range(2, max_bands + 1) if n >= b * min_band]
    if not candidates:
        bands_num = 2
    else:
        bands_num = random.choice(candidates)
    def gen_cuts():
        interior = list(range(min_band, n - min_band + 1))
        for _ in range(200):
            cuts = sorted(random.sample(interior, bands_num - 1))
            parts = [cuts[0]] + [cuts[i] - cuts[i-1] for i in range(1, len(cuts))] + [n - cuts[-1]]
            if all(x >= min_band for x in parts):
                return cuts
        step = n // bands_num
        cuts = [step * i for i in range(1, bands_num)]
        return cuts
    cuts = gen_cuts()
    ranges = []
    prev = 0
    for cut in cuts:
        ranges.append((prev, cut - 1))
        prev = cut
    ranges.append((prev, n - 1))
    bands = []
    for (a, b) in ranges:
        cells = []
        for r in range(a, b + 1):
            for c in range(n):
                cells.append((r, c))
        bands.append(cells)
    return bands

def band_quotas(star_layout, n, bands):
    sset = set(star_layout)
    quotas = []
    for band in bands:
        quotas.append(sum(1 for (r, c) in band if (r, c) in sset))
    return quotas

def checkerboard_cells(n):
    blacks = []
    whites = []
    for r in range(n):
        for c in range(n):
            if (r + c) % 2 == 0:
                blacks.append((r, c))
            else:
                whites.append((r, c))
    return blacks, whites

def checkerboard_quota(star_layout, n):
    blacks, whites = checkerboard_cells(n)
    sset = set(star_layout)
    bq = sum(1 for (r, c) in blacks if (r, c) in sset)
    wq = sum(1 for (r, c) in whites if (r, c) in sset)
    return bq, wq

def border_cells(n):
    cells = []
    for c in range(n):
        cells.append((0, c))
        cells.append((n - 1, c))
    for r in range(1, n - 1):
        cells.append((r, 0))
        cells.append((r, n - 1))
    cells = sorted(list(set(cells)))
    return cells

def border_quota(star_layout, n):
    sset = set(star_layout)
    b = border_cells(n)
    return sum(1 for (r, c) in b if (r, c) in sset)

# -----------------------------
# New: pick counts for givens
# -----------------------------
def pick_given_count(n, k):
    """
    返回需给出的星的已知数量。k=1时总星数为n。
    取一个较小的数以保留推理空间，同时保证多样性。
    """
    total = n * k
    if total <= 0:
        return 0
    if k == 1:
        choices = [0, 1, 2, 3]
        weights = [0.15, 0.45, 0.3, 0.1]
        m = random.choices(choices, weights)[0]
        if total >= 2:
            m = min(m, total - 1)
        else:
            m = min(m, total)
        return max(0, m)
    return max(0, min(3, total // 4))

def pick_no_given_count(n, k):
    """
    返回需给出的必无星提示数量。基于n的规模给出约O(n)数量级的无星提示。
    """
    total_stars_est = n * k
    empties_est = n * n - total_stars_est
    if empties_est <= 0:
        return 0
    low = max(0, int(0.6 * n))
    high = max(low, int(1.4 * n))
    m = random.randint(low, high)
    return min(m, max(0, empties_est - 1))

# -----------------------------
# Text helpers (Chinese, no quotes)
# -----------------------------
def adjacency_desc(adj8_flag):
    if adj8_flag:
        return '任何两颗星不能相邻相邻包括上下左右及四个对角方向'
    else:
        return '任何两颗星不能相邻相邻仅指上下左右不包含对角方向'

def region_rule_desc(rule_type, k):
    if rule_type == 'exact':
        return f'每个分区恰有{k}颗星'
    elif rule_type == 'at_least':
        return f'每个分区至少有{k}颗星'
    else:
        return f'每个分区至多有{k}颗星'

def row_quota_desc(row_quota, show_row):
    return f'行配额为{row_quota}' if show_row else ''

def col_quota_desc(col_quota, show_col):
    return f'列配额为{col_quota}' if show_col else ''

def diag_main_desc(flag, quota):
    return f'主对角线的星数为{quota}' if flag else ''

def diag_anti_desc(flag, quota):
    return f'副对角线的星数为{quota}' if flag else ''

def ring_quota_desc(flag, quotas):
    if not flag:
        return ''
    return f'从外向内各环的星数分别为{quotas}'

def band_quota_desc(flag, bands, quotas):
    if not flag:
        return ''
    ranges = []
    for band in bands:
        if band:
            rs = sorted(set(r for (r, _) in band))
            if rs:
                a = rs[0] + 1
                b = rs[-1] + 1
                ranges.append((a, b))
    segs = '[' + ', '.join([f'({a}-{b})' for (a, b) in ranges]) + ']'
    return f'按行分为若干连续带其行段为{segs}对应的星数为{quotas}'

def checker_desc(flag, b, w):
    if not flag:
        return ''
    return f'将网格按棋盘染色行列之和为偶数者为黑格其余为白格黑白格中的星数分别为{b}和{w}'

def border_quota_desc(flag, q):
    if not flag:
        return ''
    return f'外边框上的星数为{q}'

def row_diff_desc(pairs):
    if not pairs:
        return ''
    texts = []
    for (r1, r2, d) in pairs:
        a = r1 + 1
        b = r2 + 1
        texts.append(f'第{a}行与第{b}行的星数差为{d}')
    return '；'.join(texts)