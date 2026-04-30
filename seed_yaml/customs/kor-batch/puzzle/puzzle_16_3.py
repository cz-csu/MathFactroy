# puzzle_16_7.py
import random
from typing import List, Tuple
from functools import reduce
from operator import mul
from z3 import And, Or, Sum, Distinct

Coord = Tuple[int, int]
Pair = Tuple[Coord, Coord]

def _cell(cells, r: int, c: int):
    """
    Helper to access cells with string keys while keeping integer coordinates API.
    """
    return cells[(str(r), str(c))]

def cell_at(cells, r: int, c: int):
    """
    Custom operator wrapper to fetch a cell symbol by integer coordinates.
    """
    return _cell(cells, r, c)

def build_knight_pairs(n: int) -> List[Pair]:
    """
    Generate all unique anti-knight pairs for an n x n grid (1-based indices).
    A pair ((r, c), (r2, c2)) is included once with the lexicographically smaller first.
    """
    deltas = [(2, 1), (2, -1), (-2, 1), (-2, -1),
              (1, 2), (1, -2), (-1, 2), (-1, -2)]
    pairs = set()
    for r in range(1, n + 1):
        for c in range(1, n + 1):
            for dr, dc in deltas:
                r2, c2 = r + dr, c + dc
                if 1 <= r2 <= n and 1 <= c2 <= n:
                    a = (r, c)
                    b = (r2, c2)
                    pair = (a, b) if a <= b else (b, a)
                    pairs.add(pair)
    return sorted(list(pairs))

def cage_formula_add(cells, coords: List[Coord], target: int):
    """
    Sum cage: Sum of cells at coords equals target.
    """
    terms = [_cell(cells, r, c) for (r, c) in coords]
    return Sum(terms) == target

def cage_formula_sub(cells, coords: List[Coord], target: int):
    """
    Subtraction cage for exactly 2 coords: absolute difference equals target.
    Implemented by Or(a - b == target, b - a == target).
    """
    if len(coords) != 2:
        raise ValueError("Subtraction cage must have exactly 2 cells.")
    (r1, c1), (r2, c2) = coords
    a = _cell(cells, r1, c1)
    b = _cell(cells, r2, c2)
    return Or(a - b == target, b - a == target)

def cage_formula_mul(cells, coords: List[Coord], target: int):
    """
    Multiplication cage: product of cells equals target.
    """
    if not coords:
        raise ValueError("Multiplication cage must have at least 1 cell.")
    factors = [_cell(cells, r, c) for (r, c) in coords]
    prod = reduce(lambda x, y: x * y, factors)
    return prod == target

def format_coord_list(coords: List[Coord]) -> str:
    """
    Format a list of coordinates as '(r,c)(r,c)...' for description text.
    """
    return ''.join([f'({r},{c})' for (r, c) in coords])

def op_to_symbol(op: str) -> str:
    """
    Map operation keyword to human-readable symbol.
    """
    if op == 'add':
        return '+'
    if op == 'sub':
        return '-'
    if op == 'mul':
        return '*'
    return '?'

def _neighbors_8(n: int, r: int, c: int) -> List[Coord]:
    """
    8-direction neighbors inside n x n grid (king moves).
    """
    coords = []
    for dr in [-1, 0, 1]:
        for dc in [-1, 0, 1]:
            if dr == 0 and dc == 0:
                continue
            rr, cc = r + dr, c + dc
            if 1 <= rr <= n and 1 <= cc <= n:
                coords.append((rr, cc))
    return coords

def build_anti_king_pairs(n: int) -> List[Pair]:
    """
    Build all unordered adjacency pairs within king-move distance 1.
    """
    pairs = set()
    for r in range(1, n + 1):
        for c in range(1, n + 1):
            for rr, cc in _neighbors_8(n, r, c):
                a = (r, c)
                b = (rr, cc)
                pair = (a, b) if a <= b else (b, a)
                pairs.add(pair)
    return sorted(list(pairs))

def generate_cages(n: int, cage_num: int) -> List[List[Coord]]:
    """
    Generate a list of non-overlapping, 4-connected cages (each 2 or 3 cells).
    Try to cover different regions to induce strong constraints.
    """
    def neighbors_4(n: int, r: int, c: int) -> List[Coord]:
        cand = [(r-1, c), (r+1, c), (r, c-1), (r, c+1)]
        return [(rr, cc) for (rr, cc) in cand if 1 <= rr <= n and 1 <= cc <= n]

    cells_list = [(r, c) for r in range(1, n+1) for c in range(1, n+1)]
    random.shuffle(cells_list)
    used = set()
    cages: List[List[Coord]] = []

    def try_make_cage(start: Coord) -> List[Coord]:
        r, c = start
        if (r, c) in used:
            return []
        size = 2 if random.random() < 0.65 else 3
        cage = [(r, c)]
        used.add((r, c))
        for _ in range(size - 1):
            nbrs = [p for p in neighbors_4(n, cage[-1][0], cage[-1][1]) if p not in used]
            random.shuffle(nbrs)
            if not nbrs:
                used.remove((r, c))
                return []
            pick = nbrs[0]
            cage.append(pick)
            used.add(pick)
        return cage

    idx = 0
    attempts = 0
    while idx < len(cells_list) and len(cages) < cage_num and attempts < n*n*4:
        attempts += 1
        start = cells_list[idx]
        idx += 1
        cage = try_make_cage(start)
        if cage:
            cages.append(cage)

    while len(cages) < cage_num:
        candidates = [(r, c) for r in range(1, n+1) for c in range(1, n+1) if (r, c) not in used]
        if not candidates:
            break
        random.shuffle(candidates)
        picked = candidates[0]
        cage = try_make_cage(picked)
        if cage:
            cages.append(cage)
        else:
            used.add(picked)

    if not cages:
        cages = [[(1, 1), (1, 2)]]
    return cages

def assign_ops(cages: List[List[Coord]]) -> List[str]:
    """
    Assign an operation type to each cage.
    - size 2: add/sub/mul
    - size 3: add/mul
    Bias towards add/mul for diversity and solvability.
    """
    ops: List[str] = []
    for cage in cages:
        if len(cage) == 2:
            ops.append(random.choice(['add', 'sub', 'mul', 'add', 'mul']))
        else:
            ops.append(random.choice(['add', 'mul', 'add']))
    return ops

def build_cage_constraints(cells, cages: List[List[Coord]], ops: List[str], targets: List[int]):
    """
    Build a single z3 formula that is the conjunction of all cage constraints.
    Each constraint is selected based on ops[i].
    """
    formulas = []
    for i, cage in enumerate(cages):
        op = ops[i]
        target = targets[i]
        if op == 'add':
            formulas.append(cage_formula_add(cells, cage, target))
        elif op == 'sub':
            if len(cage) != 2:
                raise ValueError("Subtraction op must be on 2-cell cages.")
            formulas.append(cage_formula_sub(cells, cage, target))
        elif op == 'mul':
            formulas.append(cage_formula_mul(cells, cage, target))
        else:
            raise ValueError(f"Unknown op: {op}")
    return And(formulas)

def build_rule_formula(rule_name: str, cells, idx: List[int], knight_pairs: List[Pair], n: int):
    """
    Map a textual rule to a Z3 constraint formula on cells.
    Supported rule_name:
    - 'anti_knight': cells at knight distance must differ
    - 'diagonal_main': main diagonal cells all distinct
    - 'diagonal_anti': anti-diagonal cells all distinct
    - 'anti_king': king-neighboring cells must differ
    """
    if rule_name == 'anti_knight':
        return And([_cell(cells, r1, c1) != _cell(cells, r2, c2) for ((r1, c1), (r2, c2)) in knight_pairs])
    elif rule_name == 'diagonal_main':
        return Distinct([_cell(cells, i, i) for i in idx])
    elif rule_name == 'diagonal_anti':
        return Distinct([_cell(cells, i, n + 1 - i) for i in idx])
    elif rule_name == 'anti_king':
        pairs = build_anti_king_pairs(n)
        return And([_cell(cells, r1, c1) != _cell(cells, r2, c2) for ((r1, c1), (r2, c2)) in pairs])
    else:
        raise ValueError(f"Unsupported rule_name: {rule_name}")

def rule_desc(rule_name: str) -> str:
    """
    Human-readable description for a rule without quotes.
    """
    if rule_name == 'anti_knight':
        return '反马步约束 任意马步距离的两格不能相同'
    if rule_name == 'diagonal_main':
        return '主对角线数字不重复'
    if rule_name == 'diagonal_anti':
        return '副对角线数字不重复'
    if rule_name == 'anti_king':
        return '反王相邻约束 任意八方向相邻的两格不能相同'
    return '未知规则'

def select_parity_coords(n: int) -> List[Coord]:
    """
    Select 2 to 4 random distinct coordinates for parity marks.
    """
    k = random.choice([2, 3, 4])
    all_cells = [(r, c) for r in range(1, n+1) for c in range(1, n+1)]
    random.shuffle(all_cells)
    return all_cells[:k]

def build_parity_constraints(cells, marks: List[Tuple[int, int, int]]):
    """
    Given marks as (r, c, parity), impose Mod(cell, 2) == parity via % operator.
    """
    cons = [(_cell(cells, r, c) % 2) == parity for (r, c, parity) in marks]
    return And(cons) if cons else And([])

def format_parity_marks(marks: List[Tuple[int, int, int]]) -> str:
    """
    Format parity marks for description, e.g., (r,c)为奇数 或 (r,c)为偶数.
    """
    parts = []
    for (r, c, parity) in marks:
        parts.append(f'({r},{c})为{"奇数" if parity == 1 else "偶数"}')
    return '，'.join(parts)

def generate_mirror_pairs(n: int) -> List[Pair]:
    """
    Generate 1 to 3 random main-diagonal mirror pairs:
    ((i, j), (j, i)) with i != j.
    """
    pairs_all: List[Pair] = []
    for i in range(1, n+1):
        for j in range(1, n+1):
            if i < j:
                pairs_all.append(((i, j), (j, i)))
    random.shuffle(pairs_all)
    k = random.choice([1, 2, 3]) if pairs_all else 0
    return pairs_all[:k]

def build_mirror_sum_constraints(cells, pairs: List[Pair], targets: List[int]):
    """
    For each pair ((r1,c1),(r2,c2)), enforce cell(r1,c1) + cell(r2,c2) == target.
    """
    cons = []
    for ((r1, c1), (r2, c2)), t in zip(pairs, targets):
        cons.append(_cell(cells, r1, c1) + _cell(cells, r2, c2) == t)
    return And(cons) if cons else And([])

def format_pair_sums(pairs: List[Pair], targets: List[int]) -> str:
    """
    Format mirror pair sum hints as '(r1,c1)+(r2,c2)=t' joined by comma.
    """
    parts = []
    for ((r1, c1), (r2, c2)), t in zip(pairs, targets):
        parts.append(f'({r1},{c1})+({r2},{c2})={t}')
    return '，'.join(parts)

def compute_cage_target(cells, cage: List[Coord], op: str, sol: dict) -> int:
    """
    Compute the cage target from a solution using get_value-like access pattern.
    """
    vals = []
    for (r, c) in cage:
        v = sol[(str(r), str(c))]
        vals.append(v)
    if op == 'add':
        return sum(vals)
    elif op == 'sub':
        if len(vals) != 2:
            raise ValueError("Subtraction cage must have exactly 2 cells.")
        return abs(vals[0] - vals[1])
    elif op == 'mul':
        return reduce(mul, vals, 1)
    else:
        raise ValueError(f'Unknown op: {op}')

def compute_pair_sum(cells, pair: Pair, sol: dict) -> int:
    """
    Compute sum target for a mirror pair from solution dict.
    """
    (r1, c1), (r2, c2) = pair
    v1 = sol[(str(r1), str(c1))]
    v2 = sol[(str(r2), str(c2))]
    return v1 + v2