# file: puzzle_13_8.py
from typing import List, Dict, Tuple, Any
import random
from z3 import And, Or

# --------------------------
# Parsing and formatting
# --------------------------
def parse_grid(rows: List[str]) -> Dict[str, Any]:
    """
    Parse an n-line grid specification where each line is space-separated tokens:
    - 'X' means empty
    - 'S' means turning cell
    - integer string means a given number at that cell
    Returns:
      {
        'givens': List[Tuple[int, int, int]],  # (num, row, col)
        's_cells': List[Tuple[int, int]]       # (row, col)
      }
    """
    givens: List[Tuple[int, int, int]] = []
    s_cells: List[Tuple[int, int]] = []
    for r, line in enumerate(rows):
        parts = [p.strip() for p in line.split()]
        for c, token in enumerate(parts):
            if token.upper() == 'X':
                continue
            elif token.upper() == 'S':
                s_cells.append((r, c))
            else:
                try:
                    num = int(token)
                except Exception:
                    raise ValueError(f'Invalid token at row {r+1}, col {c+1}: {token}')
                givens.append((num, r, c))
    return {'givens': givens, 's_cells': s_cells}

def fmt_grid(rows: List[str]) -> str:
    """Format the grid rows list into a printable multi-line string."""
    return '\n'.join(rows)

def apply_transformations(base_rows: List[str], n: int, rot: int, flip: bool, rshift: int, cshift: int) -> List[str]:
    """
    Apply geometric transformations to the base grid:
    - rot: 0..3 times 90-degree clockwise rotation
    - flip: horizontal flip (left-right)
    - rshift: cyclic shift of rows (downward)
    - cshift: cyclic shift of columns (to the right)
    Returns transformed grid as a list of space-joined row strings.
    """
    grid = [[tok for tok in row.split()] for row in base_rows]
    if len(grid) != n or any(len(row) != n for row in grid):
        raise ValueError('Base grid size mismatch')

    def rotate_90(g: List[List[str]]) -> List[List[str]]:
        # clockwise rotation: new[r][c] = old[n-1-c][r]
        return [[g[n - 1 - c][r] for c in range(n)] for r in range(n)]

    g = grid
    for _ in range(rot % 4):
        g = rotate_90(g)

    if flip:
        g = [list(reversed(row)) for row in g]

    # shift rows (downward by rshift)
    if n > 0 and rshift % n != 0:
        g = [g[(r - rshift) % n] for r in range(n)]

    # shift columns (rightward by cshift)
    if n > 0 and cshift % n != 0:
        g = [[row[(c - cshift) % n] for c in range(n)] for row in g]

    return [' '.join(row) for row in g]

# --------------------------
# Model helpers
# --------------------------
def _get_int_from_model(model: Any, expr: Any) -> int:
    v = model.evaluate(expr, model_completion=True)
    try:
        return v.as_long()
    except Exception:
        return int(str(v))

def find_number_at_cell(model: Any, px: Any, row: int, col: int, n: int) -> int:
    """
    Given the Z3 model and symbol dictionary px (indexed by numbers, each having attributes 'row','col'),
    return the number k such that its (row, col) equals the given (row, col).
    """
    max_num = n * n
    for k in range(1, max_num + 1):
        rk = _get_int_from_model(model, px[k].get('row'))
        ck = _get_int_from_model(model, px[k].get('col'))
        if rk == row and ck == col:
            return k
    raise ValueError(f'No number occupies cell ({row}, {col})')

# --------------------------
# Turn-number logic (full set)
# --------------------------
def compute_turn_nums(n: int, turn_rule_type: int = 0, turn_residue: int = 1) -> List[int]:
    """
    Compute the full list of turning numbers according to rule type:
      - type 0: all multiples of n, i.e., [n, 2n, ..., n*(n-1)] (exclude n*n)
      - type 1: all k in [1..n*n-1] with k % n == turn_residue
    """
    total = n * n
    if turn_rule_type == 0:
        return [m * n for m in range(1, n)]
    else:
        r = turn_residue % n
        return [k for k in range(1, total) if k % n == r]

def compute_non_turn_nums(n: int, turn_rule_type: int = 0, turn_residue: int = 1) -> List[int]:
    """
    Return all numbers in [1..n*n] that are NOT in the turning set as computed by compute_turn_nums.
    """
    total = n * n
    turn = set(compute_turn_nums(n, turn_rule_type, turn_residue))
    return [k for k in range(1, total + 1) if k not in turn]

# --------------------------
# Serpentine path base
# --------------------------
def _gen_serpentine_solution(n: int) -> List[Tuple[int, int]]:
    """
    Generate the canonical serpentine path coordinates for numbers 1..n*n.
    Numbering starts at (0,0), moves horizontally; each row alternates direction.
    Returns a list pos where pos[k-1] = (row, col) for number k.
    """
    positions: List[Tuple[int, int]] = []
    for r in range(n):
        if r % 2 == 0:
            cols = range(0, n)
        else:
            cols = range(n - 1, -1, -1)
        for c in cols:
            positions.append((r, c))
    return positions

def _pick_givens(n: int, givens_pct: int, positions: List[Tuple[int, int]], s_set: set, anchor_mode: int) -> List[int]:
    """
    Select a set of given numbers (their numeric values).
    - Exclude S-marked turning numbers to avoid overlay.
    - Include some anchors based on anchor_mode:
      0: include number 1 and one turning multiple if possible
      1: include one mid-range anchor and one turning multiple if possible
      2: include two non-turn anchors far apart
    - Target count derived from givens_pct (clamped).
    """
    total = n * n
    target = max(n, min(total - 1, int(round(total * givens_pct / 100.0))))
    allowed = [k for k in range(1, total + 1) if k not in s_set]
    given_set: set = set()

    multiples = [m * n for m in range(1, n)]  # exclude n*n
    non_turns = [k for k in allowed if k % n != 0]
    rng = random.Random()
    if anchor_mode == 0:
        given_set.add(1)
        if multiples:
            given_set.add(rng.choice([m for m in multiples if m not in s_set and m != 1] or non_turns))
    elif anchor_mode == 1:
        mid = max(2, (total // 2))
        given_set.add(mid if mid in allowed else rng.choice(non_turns))
        if multiples:
            cand = [m for m in multiples if m not in s_set and m != mid]
            given_set.add(rng.choice(cand or non_turns))
    else:
        if len(non_turns) >= 2:
            a = rng.choice(non_turns)
            b_choices = [x for x in non_turns if abs(x - a) >= max(3, n)]
            if b_choices:
                b = rng.choice(b_choices)
            else:
                b = rng.choice(non_turns)
            given_set.update([a, b])
        else:
            given_set.update(non_turns[:1])

    pool = [k for k in allowed if k not in given_set]
    rng.shuffle(pool)
    for k in pool:
        if len(given_set) >= target:
            break
        if (k - 1 in given_set) or (k + 1 in given_set):
            if rng.random() < 0.6:
                continue
        given_set.add(k)

    if len(given_set) > target:
        given_list = list(given_set)
        rng.shuffle(given_list)
        given_set = set(given_list[:target])

    return sorted(given_set)

def _render_rows(n: int, positions: List[Tuple[int, int]], s_nums: List[int], givens: List[int]) -> List[str]:
    """
    Render tokens grid with 'S' for S cells, integer strings for givens, 'X' otherwise.
    Ensure givens do not overlap S.
    """
    grid = [['X' for _ in range(n)] for _ in range(n)]
    for t in s_nums:
        r, c = positions[t - 1]
        grid[r][c] = 'S'
    for g in givens:
        r, c = positions[g - 1]
        if grid[r][c] != 'S':
            grid[r][c] = str(g)
    return [' '.join(row) for row in grid]

def make_grid_rows(n: int, givens_pct: int, rot: int, flip: bool, rshift: int, cshift: int, anchor_mode: int, turn_rule_type: int, turn_residue: int) -> List[str]:
    """
    High-level generator:
    1) Build canonical serpentine solution.
    2) Compute full set S-number set according to turning rule type.
    3) Pick givens according to givens_pct and anchor_mode, excluding S.
    4) Render base grid and apply transformations.
    """
    if n < 3:
        raise ValueError('n must be >= 3')
    pos = _gen_serpentine_solution(n)
    s_nums = compute_turn_nums(n, turn_rule_type, turn_residue)
    s_set = set(s_nums)
    givens = _pick_givens(n, givens_pct, pos, s_set, anchor_mode)
    base_rows = _render_rows(n, pos, s_nums, givens)
    return apply_transformations(base_rows, n, rot, flip, rshift, cshift)

# --------------------------
# Z3 constraints constructors
# --------------------------
def adjacency_chain(px: Any, n: int, wrap_rule_type: int) -> Any:
    """
    Build the Z3 constraint that for every k and k+1, they are 4-adjacent (rook adjacency),
    with wrapping controlled by wrap_rule_type.
    """
    cons = []
    for k in range(1, n * n):
        r1 = px[k].get('row'); c1 = px[k].get('col')
        r2 = px[k + 1].get('row'); c2 = px[k + 1].get('col')
        if wrap_rule_type in (1, 3):
            horiz = And(r1 == r2, Or(c1 + 1 == c2, c1 - 1 == c2,
                                     And(c1 == 0, c2 == n - 1),
                                     And(c1 == n - 1, c2 == 0)))
        else:
            horiz = And(r1 == r2, Or(c1 + 1 == c2, c1 - 1 == c2))
        if wrap_rule_type in (2, 3):
            vert = And(c1 == c2, Or(r1 + 1 == r2, r1 - 1 == r2,
                                     And(r1 == 0, r2 == n - 1),
                                     And(r1 == n - 1, r2 == 0)))
        else:
            vert = And(c1 == c2, Or(r1 + 1 == r2, r1 - 1 == r2))
        cons.append(Or(horiz, vert))
    return And(cons)

def turning_on_set(px: Any, n: int, turn_nums: List[int]) -> Any:
    """
    Ensure a direction change at each t in turn_nums (where valid 2 <= t <= n*n-1).
    Change means (horizontal then vertical) OR (vertical then horizontal).
    """
    cons = []
    for t in turn_nums:
        if t < 2 or t > n * n - 1:
            continue
        r_prev = px[t - 1].get('row'); c_prev = px[t - 1].get('col')
        r_t = px[t].get('row'); c_t = px[t].get('col')
        r_next = px[t + 1].get('row'); c_next = px[t + 1].get('col')
        horiz_prev = r_prev == r_t
        vert_prev = c_prev == c_t
        horiz_next = r_t == r_next
        vert_next = c_t == c_next
        cons.append(Or(And(horiz_prev, vert_next), And(vert_prev, horiz_next)))
    return And(cons)

def no_turning_on_non_set(px: Any, n: int, non_turn_nums: List[int]) -> Any:
    """
    Forbid direction changes at every index in non_turn_nums (valid 2 <= t <= n*n-1).
    Enforce straight continuation: (horizontal then horizontal) OR (vertical then vertical).
    Note: This function is kept for potential future variants, but not used in the current YAML to avoid unsatisfiable constraints.
    """
    cons = []
    valid = [t for t in non_turn_nums if 2 <= t <= n * n - 1]
    for t in valid:
        r_prev = px[t - 1].get('row'); c_prev = px[t - 1].get('col')
        r_t = px[t].get('row'); c_t = px[t].get('col')
        r_next = px[t + 1].get('row'); c_next = px[t + 1].get('col')
        horiz_prev = r_prev == r_t
        vert_prev = c_prev == c_t
        horiz_next = r_t == r_next
        vert_next = c_t == c_next
        cons.append(Or(And(horiz_prev, horiz_next), And(vert_prev, vert_next)))
    return And(cons) if cons else And([])

# --------------------------
# Descriptions
# --------------------------
def wrap_desc(wrap_rule_type: int) -> str:
    """
    Chinese text describing wrap rule. Must match adjacency_chain behavior.
    """
    if wrap_rule_type == 0:
        return '不允许环绕相邻，即序列不能跨越边界相邻。'
    elif wrap_rule_type == 1:
        return '仅允许同一行两端相邻，行方向可环绕，列方向不环绕。'
    elif wrap_rule_type == 2:
        return '仅允许同一列两端相邻，列方向可环绕，行方向不环绕。'
    else:
        return '同一行与同一列的两端均相邻，行与列方向都允许环绕。'

def turn_rule_desc(n: int, turn_rule_type: int, turn_residue: int) -> str:
    """
    Chinese text describing turning requirement on designated indices.
    """
    if turn_rule_type == 0:
        return f'在每逢{n}的倍数编号处要求发生一次转向，未明确指定的编号处不作限制。'
    else:
        return f'在所有满足编号对{n}取模等于{turn_residue}的编号处要求发生一次转向，未明确指定的编号处不作限制。'

def make_query_desc(ask_type: int, ask_r: int, ask_c: int, ask_turn: int) -> str:
    """
    Chinese text for the question with explicit answer format and example.
    Coordinates are 1-based in display.
    """
    rr = ask_r + 1
    cc = ask_c + 1
    if ask_type == 0:
        return f'已知随机选取一个S格，其行列坐标为{rr}行{cc}列，请给出该格上的数字。答案格式为阿拉伯数字，示例7。'
    elif ask_type == 1:
        return f'请给出编号为{ask_turn}所在格子的行列坐标。答案格式为行,列，示例3,4。坐标从1开始计数。'
    else:
        return f'已知随机选取一个S格，其行列坐标为{rr}行{cc}列，请给出该格上的数字的下一编号。答案格式为阿拉伯数字，示例8。'

# --------------------------
# Unified answer computation
# --------------------------
def compute_answer(model: Any, px: Any, n: int, ask_type: int, ask_r: int, ask_c: int, ask_turn: int) -> Any:
    """
    Return the correct answer depending on ask_type:
      - 0: number at (ask_r, ask_c)
      - 1: row,col of number ask_turn (1-based) as 'r,c' string
      - 2: next number after the one at (ask_r, ask_c)
    """
    if ask_type == 0:
        return find_number_at_cell(model, px, ask_r, ask_c, n)
    elif ask_type == 1:
        r = _get_int_from_model(model, px[ask_turn].get('row')) + 1
        c = _get_int_from_model(model, px[ask_turn].get('col')) + 1
        return f'{r},{c}'
    else:
        k = find_number_at_cell(model, px, ask_r, ask_c, n)
        return k + 1