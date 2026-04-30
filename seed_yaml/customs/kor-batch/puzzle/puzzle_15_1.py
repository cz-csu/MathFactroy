# filename: puzzle_15_10.py
from typing import List, Dict, Tuple
import random

def generate_cells(n: int) -> List[str]:
    """Generate cell ids: ['r1c1', ..., 'r9c9'] for n=9."""
    return [f"r{r}c{c}" for r in range(1, n + 1) for c in range(1, n + 1)]

def rows_of_cells(n: int) -> List[List[str]]:
    """Return rows as lists of cell ids."""
    return [[f"r{r}c{c}" for c in range(1, n + 1)] for r in range(1, n + 1)]

def cols_of_cells(n: int) -> List[List[str]]:
    """Return columns as lists of cell ids."""
    return [[f"r{r}c{c}" for r in range(1, n + 1)] for c in range(1, n + 1)]

def boxes_of_cells(n: int) -> List[List[str]]:
    """Return 3x3 boxes as lists of cell ids (for n=9)."""
    if n != 9:
        raise ValueError("boxes_of_cells currently supports only n=9")
    boxes: List[List[str]] = []
    for br in range(0, 3):
        for bc in range(0, 3):
            box = []
            for dr in range(1, 4):
                for dc in range(1, 4):
                    r = br * 3 + dr
                    c = bc * 3 + dc
                    box.append(f"r{r}c{c}")
            boxes.append(box)
    return boxes

def generate_full_solution_with_row1(n: int) -> List[int]:
    """
    Generate a full valid 9x9 Sudoku solution with the first row fixed to 1..9.
    We use a standard base pattern, then permute rows in lower bands and possibly swap bands 2/3,
    keeping row1 unchanged. Returns row-major flattened list.
    """
    if n != 9:
        raise ValueError("Only n=9 is supported")
    def base_val(r: int, c: int) -> int:
        return ((r * 3 + r // 3 + c) % 9) + 1
    grid = [[base_val(r, c) for c in range(9)] for r in range(9)]
    band2 = [3, 4, 5]
    band3 = [6, 7, 8]
    random.shuffle(band2)
    random.shuffle(band3)
    new_grid = [grid[0], grid[1], grid[2]]
    new_grid += [grid[i] for i in band2]
    new_grid += [grid[i] for i in band3]
    if random.choice([True, False]):
        new_grid = new_grid[:3] + new_grid[6:9] + new_grid[3:6]
    flat = []
    for r in range(9):
        for c in range(9):
            flat.append(new_grid[r][c])
    assert flat[0:9] == list(range(1, 10))
    return flat

def jitter_plus(base: int, span: int) -> int:
    """Return base + randint(0, span)."""
    return base + random.randint(0, span)

def _neighbors(cell: str) -> List[str]:
    """Return 4-connected neighbors of a cell id rXcY."""
    r = int(cell[1:cell.index('c')])
    c = int(cell[cell.index('c')+1:])
    res = []
    if r > 1:
        res.append(f"r{r-1}c{c}")
    if r < 9:
        res.append(f"r{r+1}c{c}")
    if c > 1:
        res.append(f"r{r}c{c-1}")
    if c < 9:
        res.append(f"r{r}c{c+1}")
    return res

def _grow_connected_group(seed: str, size: int, used: set) -> List[str]:
    """
    Grow a connected group (4-neighbor) starting from seed to target size,
    avoiding already used cells. Returns the group (may be smaller if stuck).
    """
    group = [seed]
    frontier = [seed]
    visited_local = set([seed])
    while len(group) < size and frontier:
        current = frontier.pop(0)
        neighs = _neighbors(current)
        random.shuffle(neighs)
        for n in neighs:
            if n in used or n in visited_local:
                continue
            group.append(n)
            visited_local.add(n)
            frontier.append(n)
            if len(group) >= size:
                break
    return group

def generate_initial_cages(cells: List[str], min_len: int, max_len: int, cage_num: int) -> List[List[str]]:
    """
    Generate non-overlapping initial cages with lengths in [min_len, max_len].
    All cages are 4-connected (grid-adjacent) and of size >= 2.
    """
    pool = list(cells)
    random.shuffle(pool)
    used = set()
    cages: List[List[str]] = []
    idx = 0
    attempts = 0
    while len(cages) < cage_num and attempts < 2000 and idx < len(pool):
        attempts += 1
        # pick an unused seed
        while idx < len(pool) and pool[idx] in used:
            idx += 1
        if idx >= len(pool):
            break
        seed = pool[idx]
        if seed in used:
            idx += 1
            continue
        target_k = random.randint(min_len, max_len)
        grp = _grow_connected_group(seed, target_k, used)
        # ensure size >= 2
        if len(grp) < 2:
            idx += 1
            continue
        # mark used
        for c in grp:
            used.add(c)
        cages.append(grp)
        idx += 1
    return cages

def cage_sums_from_values(cells: List[str], values: List[int], cages: List[List[str]]) -> List[int]:
    """
    Compute sums for each cage given the cell values.
    cells: list of cell ids in row-major order
    values: parallel list of ints for each cell
    cages: list of list of cell ids
    """
    cell_to_val: Dict[str, int] = {cells[i]: int(values[i]) for i in range(len(cells))}
    sums: List[int] = []
    for cage in cages:
        s = 0
        for c in cage:
            s += cell_to_val[c]
        sums.append(s)
    return sums

def format_cage_text(cages: List[List[str]], sums: List[int]) -> str:
    """
    Build a compact text for initial cages and sums: "1) {r1c1,r1c2}=X 2) {..}=Y ..."
    Used only for description rendering.
    """
    parts = []
    for i, cage in enumerate(cages):
        inside = ",".join(cage)
        parts.append(f"{i+1}) {{{inside}}}={int(sums[i])}")
    return " ".join(parts)

def format_extra_cage_text(cages: List[List[str]], sums: List[int]) -> str:
    """
    Build a compact text for extra cages and sums: "E1) {r1c1,r1c2}=X E2) {..}=Y ..."
    Used for description rendering to expose extra cages publicly.
    """
    parts = []
    for i, cage in enumerate(cages):
        inside = ",".join(cage)
        parts.append(f"E{i+1}) {{{inside}}}={int(sums[i])}")
    return " ".join(parts)

def derive_extra_cages(cells: List[str], initial_cages: List[List[str]], pair_len: int = 2) -> List[List[str]]:
    """
    Derive extra cages (non-overlapping) from remaining cells not in initial cages.
    All extra cages are 4-connected; target size is pair_len (>=2).
    Merge any last remainder (size 1) into the previous cage to avoid singletons.
    """
    used = set()
    for cage in initial_cages:
        for c in cage:
            used.add(c)
    remaining = [c for c in cells if c not in used]
    random.shuffle(remaining)
    extra: List[List[str]] = []
    taken = set()
    for s in remaining:
        if s in taken:
            continue
        grp = _grow_connected_group(s, pair_len, used | taken)
        # ensure at least 2
        if len(grp) < 2:
            continue
        for g in grp:
            taken.add(g)
        extra.append(grp[:pair_len])
    leftovers = [c for c in remaining if c not in taken]
    if len(leftovers) == 1 and len(extra) > 0:
        extra[-1].append(leftovers[0])
    return extra

def format_killer_output_from_values(
    sol_values: List[int],
    size: int,
    cells: List[str],
    initial_cages: List[List[str]],
    initial_sums: List[int],
    extra_cages: List[List[str]],
    extra_sums: List[int]
) -> str:
    """
    Format final answer:
    - Full solution in row-major as 9 lines of digits separated by spaces
    - Cage sum checks for both initial and extra cages in fixed string format
    """
    cell_to_val: Dict[str, int] = {}
    for idx, cell in enumerate(cells):
        cell_to_val[cell] = int(sol_values[idx])

    lines = []
    for r in range(1, size + 1):
        row_cells = [f"r{r}c{c}" for c in range(1, size + 1)]
        row_vals = [str(cell_to_val[c]) for c in row_cells]
        lines.append(" ".join(row_vals))
    grid_str = "\n".join(lines)

    def cage_info(cage: List[str], tgt: int, idx: str) -> str:
        s = sum(cell_to_val[c] for c in cage)
        inside = ",".join(cage)
        ok = (s == tgt)
        return f"{idx}) {{{inside}}} sum={s}, target={tgt}, ok={ok}"

    initial_checks = []
    for i, cage in enumerate(initial_cages):
        initial_checks.append(cage_info(cage, int(initial_sums[i]), str(i + 1)))

    extra_checks = []
    for j, cage in enumerate(extra_cages):
        extra_checks.append(cage_info(cage, int(extra_sums[j]), f"E{j + 1}"))

    out: List[str] = []
    out.append("解：")
    out.append(grid_str)
    out.append("")
    out.append("笼子和校验：")
    out.extend(initial_checks)
    out.extend(extra_checks)
    return "\n".join(out)

def generate_parity_cells(cells: List[str], sol_values: List[int], count: int) -> List[str]:
    """Pick up to `count` cells that are even in the solution."""
    evens = [cells[i] for i, v in enumerate(sol_values) if int(v) % 2 == 0]
    random.shuffle(evens)
    k = min(count, len(evens))
    return evens[:k]

def generate_consecutive_pairs(rows_list: List[List[str]], cols_list: List[List[str]], sol_values: List[int], count: int) -> List[Tuple[str, str]]:
    """
    Pick up to `count` adjacent pairs (horizontal or vertical neighbors) that are consecutive in value.
    Returns a list of tuples: (cell_a, cell_b)
    """
    all_cells = [c for row in rows_list for c in row]
    cell_to_val: Dict[str, int] = {all_cells[i]: int(sol_values[i]) for i in range(len(all_cells))}
    candidates: List[Tuple[str, str]] = []
    for row in rows_list:
        for j in range(0, len(row) - 1):
            a, b = row[j], row[j + 1]
            if abs(cell_to_val[a] - cell_to_val[b]) == 1:
                candidates.append((a, b))
    for col in cols_list:
        for i in range(0, len(col) - 1):
            a, b = col[i], col[i + 1]
            if abs(cell_to_val[a] - cell_to_val[b]) == 1:
                candidates.append((a, b))
    random.shuffle(candidates)
    seen = set()
    picked: List[Tuple[str, str]] = []
    for p in candidates:
        key = tuple(sorted(p))
        if key in seen:
            continue
        seen.add(key)
        picked.append(p)
        if len(picked) >= count:
            break
    return picked

def generate_sum_groups(cells: List[str], sol_values: List[int], group_num: int, min_size: int, max_size: int) -> List[List[str]]:
    """
    Generate up to `group_num` disjoint groups, each of size in [min_size, max_size].
    Returns a list of groups, each group is a list of cell ids.
    """
    cell_pool = list(cells)
    random.shuffle(cell_pool)
    groups: List[List[str]] = []
    used = set()
    for _ in range(group_num):
        size = random.randint(min_size, max_size)
        seed = None
        for c in cell_pool:
            if c not in used:
                seed = c
                break
        if seed is None:
            break
        grp = _grow_connected_group(seed, size, used)
        if len(grp) >= 2:
            for g in grp:
                used.add(g)
            groups.append(grp[:size])
        if len(used) >= len(cells):
            break
    return groups

def generate_thermo_lines(cells: List[str], sol_values: List[int], count: int, min_len: int, max_len: int) -> List[List[str]]:
    """
    Generate up to `count` thermometer lines (contiguous paths) with strictly increasing values along the path.
    Each line is a list of cell ids in order from bulb to tip.
    """
    cell_to_val: Dict[str, int] = {cells[i]: int(sol_values[i]) for i in range(len(cells))}
    starts = list(cells)
    random.shuffle(starts)
    thermos: List[List[str]] = []
    used_cells = set()
    for s in starts:
        if len(thermos) >= count:
            break
        if s in used_cells:
            continue
        path = [s]
        target_len = random.randint(min_len, max_len)
        while len(path) < target_len:
            last = path[-1]
            candidates = [n for n in _neighbors(last) if n not in path and cell_to_val[n] > cell_to_val[last]]
            random.shuffle(candidates)
            picked = None
            for n in candidates:
                if n not in used_cells:
                    picked = n
                    break
            if picked is None and candidates:
                picked = candidates[0]
            if picked is None:
                break
            path.append(picked)
        if len(path) >= min_len and all(cell_to_val[path[i]] < cell_to_val[path[i+1]] for i in range(len(path)-1)):
            thermos.append(path)
            for p in path:
                used_cells.add(p)
    return thermos

def generate_arrow_groups(cells: List[str], sol_values: List[int], count: int, min_len: int, max_len: int) -> List[Tuple[str, List[str]]]:
    """
    Generate up to `count` arrow groups.
    Each group is (head_cell, path_cells_list) where sum(path_cells) == value(head_cell) in solution.
    Path is contiguous (4-neighbors) starting from a random cell, without repeating cells.
    """
    cell_to_val: Dict[str, int] = {cells[i]: int(sol_values[i]) for i in range(len(cells))}
    heads = list(cells)
    random.shuffle(heads)
    groups: List[Tuple[str, List[str]]] = []
    used = set()
    val_to_cells: Dict[int, List[str]] = {}
    for c in cells:
        v = cell_to_val[c]
        val_to_cells.setdefault(v, []).append(c)
    attempts = 0
    while len(groups) < count and attempts < 200:
        attempts += 1
        start = random.choice(cells)
        path = [start]
        target_len = random.randint(min_len, max_len)
        while len(path) < target_len:
            neighs = [n for n in _neighbors(path[-1]) if n not in path]
            if not neighs:
                break
            path.append(random.choice(neighs))
        if len(path) < 2:
            continue
        ssum = sum(cell_to_val[x] for x in path)
        if ssum in val_to_cells:
            candidates = [h for h in val_to_cells[ssum] if h not in path and h not in used]
            if candidates:
                head = random.choice(candidates)
                groups.append((head, path))
                used.add(head)
                for p in path:
                    used.add(p)
    return groups

def generate_whisper_lines(cells: List[str], sol_values: List[int], count: int, min_len: int, max_len: int) -> List[List[str]]:
    """
    Generate up to `count` whisper lines (contiguous paths) where adjacent differences are at least 5 in solution.
    Each line is a list of cell ids.
    """
    cell_to_val: Dict[str, int] = {cells[i]: int(sol_values[i]) for i in range(len(cells))}
    starts = list(cells)
    random.shuffle(starts)
    whispers: List[List[str]] = []
    used = set()
    for s in starts:
        if len(whispers) >= count:
            break
        if s in used:
            continue
        path = [s]
        target_len = random.randint(min_len, max_len)
        while len(path) < target_len:
            last = path[-1]
            neighs = [n for n in _neighbors(last) if n not in path and abs(cell_to_val[n] - cell_to_val[last]) >= 5]
            if not neighs:
                break
            non_overlap = [n for n in neighs if n not in used]
            if non_overlap:
                path.append(random.choice(non_overlap))
            else:
                path.append(random.choice(neighs))
        if len(path) >= min_len and all(abs(cell_to_val[path[i]] - cell_to_val[path[i+1]]) >= 5 for i in range(len(path)-1)):
            whispers.append(path)
            for p in path:
                used.add(p)
    return whispers

def format_additional_rules_text(
    parity_cells: List[str],
    consecutive_pairs: List[Tuple[str, str]],
    sum_groups: List[List[str]],
    sum_targets: List[int],
    thermo_lines: List[List[str]],
    arrow_groups: List[Tuple[str, List[str]]],
    whisper_lines: List[List[str]]
) -> str:
    """
    Render extra rules text in a compact, human-readable Chinese format.
    - E) 偶数单元格列表
    - C) 连续数对列表（相邻格）
    - S) 分组求和规则列表，每组给出目标和
    - T) 温度计约束（从球头到尖端严格递增）
    - A) 箭头约束（圆圈数字等于箭头路径之和）
    - W) 低语线约束（路径上任意相邻数字差值至少为5）
    """
    parts: List[str] = []
    if len(parity_cells) > 0:
        parts.append("E) 以下单元格为偶数：" + " {" + ",".join(parity_cells) + "}")
    if len(consecutive_pairs) > 0:
        cp_descs = []
        for i, (a, b) in enumerate(consecutive_pairs, start=1):
            cp_descs.append(f"{i}) {{{a},{b}}}")
        parts.append("C) 以下相邻单元格为连续数对：" + " " + " ".join(cp_descs))
    if len(sum_groups) > 0:
        sg_descs = []
        for i, grp in enumerate(sum_groups):
            inside = ",".join(grp)
            tgt = int(sum_targets[i]) if i < len(sum_targets) else 0
            sg_descs.append(f"{i+1}) {{{inside}}}={tgt}")
        parts.append("S) 以下分组的数字之和等于对应目标值：" + " " + " ".join(sg_descs))
    if len(thermo_lines) > 0:
        t_descs = []
        for i, line in enumerate(thermo_lines, start=1):
            t_descs.append(f"{i}) "+"{"+",".join(line)+"}")
        parts.append("T) 温度计约束（从球头到尖端严格递增）：" + " " + " ".join(t_descs))
    if len(arrow_groups) > 0:
        a_descs = []
        for i, (head, path) in enumerate(arrow_groups, start=1):
            a_descs.append(f"{i}) 圆圈{{{head}}} 箭头路径{{{','.join(path)}}}")
        parts.append("A) 箭头约束（圆圈数字等于箭头路径之和）：" + " " + " ".join(a_descs))
    if len(whisper_lines) > 0:
        w_descs = []
        for i, line in enumerate(whisper_lines, start=1):
            w_descs.append(f"{i}) "+"{"+",".join(line)+"}")
        parts.append("W) 低语线约束（路径上相邻数字差值至少为5）：" + " " + " ".join(w_descs))
    return "；".join(parts) if parts else "无附加规则"