# puzzle_19_8.py
import random
from typing import List, Dict, Any, Tuple


def random_permutation(keys: List[Any]) -> List[Any]:
    """Return a new list that is a random permutation of keys."""
    ks = list(keys)
    random.shuffle(ks)
    return ks


def relabel_grid(grid: List[List[Any]], old_keys: List[Any], new_keys: List[Any]) -> List[List[Any]]:
    """Relabel each cell of a grid by mapping old label -> new label using positions in old_keys/new_keys."""
    mapping = {o: n for o, n in zip(old_keys, new_keys)}
    return [[mapping.get(cell, cell) for cell in row] for row in grid]


def relabel_targets(targets: Dict[Any, int], old_keys: List[Any], new_keys: List[Any]) -> Dict[Any, int]:
    """
    Relabel a target dict keyed by old labels to new labels, preserving counts.
    Ensures all new_keys are present; missing ones filled with 0.
    """
    mapping = {o: n for o, n in zip(old_keys, new_keys)}
    completed_old = {ok: targets.get(ok, 0) for ok in old_keys}
    new_targets: Dict[Any, int] = {}
    for ok, cnt in completed_old.items():
        nk = mapping.get(ok, ok)
        new_targets[nk] = cnt
    for nk in new_keys:
        if nk not in new_targets:
            new_targets[nk] = 0
    return new_targets


def targets_from_layout(grid: List[List[Any]], positions: List[Tuple[int, int]]) -> Dict[Any, int]:
    """
    Count stars per region label given a star layout on the provided region grid.
    Initialize counts to 0 for all labels present in the grid, then accumulate.
    """
    labels: List[Any] = []
    seen = set()
    for row in grid:
        for cell in row:
            if cell not in seen:
                labels.append(cell)
                seen.add(cell)
    counts: Dict[Any, int] = {lab: 0 for lab in labels}
    for (r, c) in positions:
        lab = grid[r][c]
        counts[lab] = counts.get(lab, 0) + 1
    return counts


def generate_rect_grid(n: int, v_bands: int, h_bands: int, keys: List[Any]) -> List[List[Any]]:
    """
    Generate a rectangular region grid by partitioning the n x n board into
    h_bands horizontal bands and v_bands vertical bands. Each block is one region.
    The regions are labeled by the provided keys in row-major order of blocks.
    """
    if v_bands * h_bands != len(keys):
        raise ValueError("keys length must equal v_bands * h_bands")

    def choose_splits(n_size: int, bands: int) -> List[int]:
        # pick bands-1 split points from 1..n-1 strictly increasing
        if bands <= 1:
            return []
        pts = sorted(random.sample(range(1, n_size), bands - 1))
        return pts

    v_splits = choose_splits(n, v_bands)
    h_splits = choose_splits(n, h_bands)
    # Build band ranges
    v_edges = [0] + v_splits + [n]
    h_edges = [0] + h_splits + [n]
    v_ranges = [(v_edges[i], v_edges[i + 1]) for i in range(len(v_edges) - 1)]
    h_ranges = [(h_edges[i], h_edges[i + 1]) for i in range(len(h_edges) - 1)]

    grid = [[None for _ in range(n)] for _ in range(n)]
    idx = 0
    for _hi, (r0, r1) in enumerate(h_ranges):
        for _vi, (c0, c1) in enumerate(v_ranges):
            label = keys[idx]
            idx += 1
            for r in range(r0, r1):
                for c in range(c0, c1):
                    grid[r][c] = label
    return grid


def pick_k(n: int) -> int:
    """
    Select stars per line robustly:
    - if n <= 6, choose 1 to avoid unsat;
    - else randomly choose 1 or 2 with slight bias toward 2 for larger boards.
    """
    if n <= 6:
        return 1
    return 2 if random.random() < 0.6 else 1


def clues_true(n: int, k: int) -> int:
    """
    Choose a moderate number of true clues based on total stars.
    Range between total//6 and total//3, capped at max(2, total//2).
    """
    total = n * k
    lo = max(1, total // 6)
    hi = max(1, total // 3)
    if hi < lo:
        hi = lo
    val = random.randint(lo, hi)
    cap = max(2, total // 2)
    return min(val, cap)


def clues_false(n: int, k: int) -> int:
    """
    Choose a moderate number of false clues relative to total stars.
    Range between total//6 and total//3, capped at max(2, total//2).
    """
    total = n * k
    lo = max(1, total // 6)
    hi = max(1, total // 3)
    if hi < lo:
        hi = lo
    val = random.randint(lo, hi)
    cap = max(2, total // 2)
    return min(val, cap)


def choose_adjacency(n: int, k: int) -> Dict[str, bool]:
    """
    Select an adjacency rule set that is verified to be SAT for given (n, k).
    Try a randomized list of candidate patterns, test with generate_star_layout.
    Return the first feasible rule set. If none works, fall back to no adjacency ban.
    """
    candidates_base = [
        {"ortho": True, "diag": True, "knight": False},   # 8-neighborhood (king move ban)
        {"ortho": True, "diag": False, "knight": False},  # four-neighborhood only
        {"ortho": False, "diag": True, "knight": False},  # diagonal-only
        {"ortho": False, "diag": False, "knight": False}, # no adjacency ban
    ]
    # Produce variants with/without knight ban; prefer adding knight ban first on larger boards
    variants: List[Dict[str, bool]] = []
    for base in candidates_base:
        # knight-first preference when n >= 7
        if n >= 7:
            variants.append({**base, "knight": True})
            variants.append({**base, "knight": base.get("knight", False)})
        else:
            variants.append({**base, "knight": base.get("knight", False)})
            variants.append({**base, "knight": True})
    random.shuffle(variants)

    for flags in variants:
        try:
            # Test feasibility; discard result, only check sat
            _ = generate_star_layout(n, k, flags)
            return flags
        except Exception:
            continue
    # Final fallback: completely relaxed
    return {"ortho": False, "diag": False, "knight": False}


def describe_rules(flags: Dict[str, bool]) -> str:
    """
    Produce a concise Chinese description of adjacency bans based on flags.
    Avoid any English quotes in the returned string.
    """
    parts = []
    if flags.get("ortho", False) and flags.get("diag", False):
        parts.append("星之间不得在八邻域相邻")
    elif flags.get("ortho", False) and not flags.get("diag", False):
        parts.append("星之间不得在四邻域相邻")
    elif not flags.get("ortho", False) and flags.get("diag", False):
        parts.append("星之间不得在对角相邻")
    else:
        parts.append("星之间的相邻限制较弱")
    if flags.get("knight", False):
        parts.append("额外禁止马步相邻")
    return "，".join(parts)


def generate_star_layout(n: int, k: int, flags: Dict[str, bool]) -> List[Tuple[int, int]]:
    """
    Construct a star layout for an n x n board with:
    - exactly k stars per row and per column,
    - optional adjacency bans per 'flags': 'ortho', 'diag', 'knight'.
    Returns a list of (row, col) tuples, sorted in row-major order.
    Implemented via Z3 to ensure robustness.
    """
    try:
        from z3 import Solver, Bool, If, Sum, Or, Not, sat
    except Exception as e:
        raise RuntimeError("z3-solver is required for generate_star_layout") from e

    ban_ortho = bool(flags.get("ortho", False))
    ban_diag = bool(flags.get("diag", False))
    ban_knight = bool(flags.get("knight", False))

    x = [[Bool(f"s_{r}_{c}") for c in range(n)] for r in range(n)]
    s = Solver()

    # Row and column exact counts
    for r in range(n):
        s.add(Sum([If(x[r][c], 1, 0) for c in range(n)]) == k)
    for c in range(n):
        s.add(Sum([If(x[r][c], 1, 0) for r in range(n)]) == k)

    # Adjacency bans: add implications only once for each pair
    def inb(rr: int, cc: int) -> bool:
        return 0 <= rr < n and 0 <= cc < n

    if ban_ortho or ban_diag:
        for r in range(n):
            for c in range(n):
                neighbors = []
                if ban_ortho:
                    for dr, dc in [(1, 0), (0, 1)]:  # down, right only
                        r2, c2 = r + dr, c + dc
                        if inb(r2, c2):
                            neighbors.append((r2, c2))
                if ban_diag:
                    for dr, dc in [(1, 1), (1, -1)]:  # down-right, down-left
                        r2, c2 = r + dr, c + dc
                        if inb(r2, c2):
                            neighbors.append((r2, c2))
                for r2, c2 in neighbors:
                    s.add(Or(Not(x[r][c]), Not(x[r2][c2])))

    if ban_knight:
        k_moves = [(2, 1), (1, 2), (-1, 2), (-2, 1), (-2, -1), (-1, -2), (1, -2), (2, -1)]
        for r in range(n):
            for c in range(n):
                for dr, dc in k_moves:
                    r2, c2 = r + dr, c + dc
                    if inb(r2, c2) and (r2 > r or (r2 == r and c2 > c)):
                        s.add(Or(Not(x[r][c]), Not(x[r2][c2])))

    if s.check() != sat:
        raise ValueError(f"Failed to generate a valid star layout for n={n}, k={k}, flags={flags}.")
    m = s.model()

    res: List[Tuple[int, int]] = []
    for r in range(n):
        for c in range(n):
            val = m.evaluate(x[r][c], model_completion=True)
            if bool(val):
                res.append((r, c))
    res.sort()
    return res


def sample_positions(positions: List[Tuple[int, int]], num: int) -> List[Tuple[int, int]]:
    """
    Randomly sample 'num' distinct positions from the given list.
    If num exceeds list size, return the entire list shuffled.
    """
    if num <= 0:
        return []
    if num >= len(positions):
        ps = list(positions)
        random.shuffle(ps)
        return ps
    return random.sample(positions, num)