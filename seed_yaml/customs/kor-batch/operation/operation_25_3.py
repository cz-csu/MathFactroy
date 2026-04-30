# operation_25_7.py
import random
import itertools
from typing import List, Union, Sequence, Dict, Any, Tuple

Number = Union[int, float]


def rand_choice(items: Sequence):
    """Return a random element from a non-empty sequence."""
    if not items:
        raise ValueError("rand_choice: items must be non-empty")
    return random.choice(list(items))


def matmul(A: List[List[Number]], B: List[List[Number]]) -> List[List[Number]]:
    """Matrix multiplication A(m×n) @ B(n×p) -> C(m×p)."""
    if not A or not B:
        raise ValueError("matmul: input matrices must be non-empty")
    m, n = len(A), len(A[0])
    n2, p = len(B), len(B[0])
    if any(len(row) != n for row in A):
        raise ValueError("matmul: A has inconsistent row lengths")
    if any(len(row) != p for row in B):
        raise ValueError("matmul: B has inconsistent row lengths")
    if n != n2:
        raise ValueError("matmul: inner dimensions must match")
    C = [[0 for _ in range(p)] for _ in range(m)]
    for i in range(m):
        for k in range(p):
            s = 0
            for j in range(n):
                s += A[i][j] * B[j][k]
            C[i][k] = s
    return C


def gen_int_matrix(rows: int, cols: int, low: int, high: int) -> List[List[int]]:
    """Generate an integer matrix with shape (rows, cols), values in [low, high]."""
    if rows <= 0 or cols <= 0:
        raise ValueError("gen_int_matrix: rows and cols must be positive")
    if low > high:
        low, high = high, low
    return [[random.randint(low, high) for _ in range(cols)] for _ in range(rows)]


def _determinant(A: List[List[Number]]) -> Number:
    """Compute determinant via Laplace expansion for small n (n<=4)."""
    n = len(A)
    if any(len(row) != n for row in A):
        raise ValueError("determinant: matrix must be square")
    if n == 1:
        return A[0][0]
    if n == 2:
        return A[0][0] * A[1][1] - A[0][1] * A[1][0]
    det = 0
    for j in range(n):
        M = [[A[r][c] for c in range(n) if c != j] for r in range(1, n)]
        sign = -1 if (j % 2 == 1) else 1
        det += sign * A[0][j] * _determinant(M)
    return det


def gen_invertible_matrix(n: int, low: int, high: int) -> List[List[int]]:
    """Generate an invertible n×n integer matrix with entries in [low, high]."""
    if n <= 0:
        raise ValueError("gen_invertible_matrix: n must be positive")
    if low > high:
        low, high = high, low
    for _ in range(5000):
        M = gen_int_matrix(n, n, low, high)
        try:
            det = _determinant(M)
        except Exception:
            continue
        if det != 0:
            return M
    I = [[0 for _ in range(n)] for _ in range(n)]
    for i in range(n):
        I[i][i] = 1
    return I


def gen_singular_matrix(n: int, low: int, high: int) -> List[List[int]]:
    """Generate a singular n×n integer matrix with entries in [low, high]."""
    if n <= 1:
        return [[0]]
    M = gen_int_matrix(n, n, low, high)
    # Force two rows equal to ensure singularity
    r1, r2 = 0, 1
    M[r2] = list(M[r1])
    return M


def gen_AB_pair(n: int, low: int, high: int) -> Tuple[List[List[int]], List[List[int]]]:
    """Generate a pair (A, B) with at least one singular to avoid trivial AX=F inversion."""
    # 50% make A singular, else make B singular
    if rand_choice([True, False]):
        A = gen_singular_matrix(n, low, high)
        B = gen_int_matrix(n, n, low, high)
    else:
        A = gen_int_matrix(n, n, low, high)
        B = gen_singular_matrix(n, low, high)
    return (A, B)


def _gauss_jordan_inverse(A: List[List[Number]]) -> List[List[float]]:
    """Compute inverse using Gauss-Jordan elimination with partial pivoting (returns floats)."""
    n = len(A)
    if any(len(row) != n for row in A):
        raise ValueError("inverse: matrix must be square")
    aug = [list(map(float, A[i])) + [1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for col in range(n):
        pivot_row = max(range(col, n), key=lambda r: abs(aug[r][col]))
        if abs(aug[pivot_row][col]) < 1e-12:
            raise ValueError("inverse: matrix is singular")
        aug[col], aug[pivot_row] = aug[pivot_row], aug[col]
        pivot = aug[col][col]
        for c in range(2 * n):
            aug[col][c] /= pivot
        for r in range(n):
            if r == col:
                continue
            factor = aug[r][col]
            if abs(factor) > 1e-12:
                for c in range(2 * n):
                    aug[r][c] -= factor * aug[col][c]
    inv = [row[n:] for row in aug]
    return inv


def _matrix_almost_equal(X: List[List[Number]], Y: List[List[Number]], tol: float = 1e-9) -> bool:
    """Check matrices approximate equality."""
    if len(X) != len(Y):
        return False
    for i in range(len(X)):
        if len(X[i]) != len(Y[i]):
            return False
        for j in range(len(X[i])):
            xi, yj = X[i][j], Y[i][j]
            try:
                if abs(xi - yj) > tol:
                    return False
            except Exception:
                if xi != yj:
                    return False
    return True


def mat_solve_x(A: List[List[Number]], F: List[List[Number]]) -> List[List[Number]]:
    """Solve X from A × X = F for square A (n×n) and F (n×n)."""
    n = len(A)
    if any(len(row) != n for row in A):
        raise ValueError("mat_solve_x: A must be square")
    if len(F) != n or any(len(row) != n for row in F):
        raise ValueError("mat_solve_x: F must be the same shape as A")
    invA = _gauss_jordan_inverse(A)
    Xf = matmul(invA, F)
    X: List[List[Number]] = [[0 for _ in range(n)] for _ in range(n)]
    for i in range(n):
        for j in range(n):
            v = Xf[i][j]
            rv = round(v)
            if abs(v - rv) < 1e-9:
                X[i][j] = int(rv)
            else:
                X[i][j] = v
    return X


def gen_structured_int_matrix(n: int, structure_type: str, low: int, high: int) -> List[List[int]]:
    """Generate an integer matrix under a given structure type."""
    if structure_type not in ("general", "symmetric", "upper", "diagonal"):
        raise ValueError("Unknown structure_type: " + str(structure_type))
    if low > high:
        low, high = high, low
    if structure_type == "general":
        return gen_int_matrix(n, n, low, high)
    if structure_type == "symmetric":
        M = gen_int_matrix(n, n, low, high)
        for i in range(n):
            for j in range(i + 1, n):
                M[j][i] = M[i][j]
        return M
    if structure_type == "upper":
        M = gen_int_matrix(n, n, low, high)
        for i in range(n):
            for j in range(n):
                if i > j:
                    M[i][j] = 0
        return M
    M = [[0 for _ in range(n)] for _ in range(n)]
    for i in range(n):
        M[i][i] = random.randint(low, high)
    return M


def matrix_trace(X: List[List[Number]]) -> Number:
    """Return sum of diagonal elements of a square matrix."""
    n = len(X)
    if any(len(row) != n for row in X):
        raise ValueError("matrix_trace: matrix must be square")
    return sum(X[i][i] for i in range(n))


def matrix_total_sum(X: List[List[Number]]) -> Number:
    """Return sum of all elements."""
    return sum(sum(row) for row in X)


def matrix_row_sums(X: List[List[Number]]) -> List[Number]:
    """Return sum of each row."""
    return [sum(row) for row in X]


def matrix_col_sums(X: List[List[Number]]) -> List[Number]:
    """Return sum of each column."""
    if not X:
        return []
    n = len(X)
    m = len(X[0])
    for r in X:
        if len(r) != m:
            raise ValueError("matrix_col_sums: inconsistent row lengths")
    cols = [0 for _ in range(m)]
    for j in range(m):
        s = 0
        for i in range(n):
            s += X[i][j]
        cols[j] = s
    return cols


def matrix_anti_diag_sum(X: List[List[Number]]) -> Number:
    """Return sum of anti-diagonal elements (i, n-1-i)."""
    n = len(X)
    if any(len(row) != n for row in X):
        raise ValueError("matrix_anti_diag_sum: matrix must be square")
    return sum(X[i][n - 1 - i] for i in range(n))


def matrix_parity_mode(X: List[List[int]]) -> str:
    """
    Return parity mode of all elements:
    'even' if all elements are even,
    'odd' if all elements are odd,
    'none' otherwise.
    """
    if not X:
        return "none"
    all_even = True
    all_odd = True
    for row in X:
        for v in row:
            if v % 2 == 0:
                all_odd = False
            else:
                all_even = False
    if all_even:
        return "even"
    if all_odd:
        return "odd"
    return "none"


def verify_AXF(A: List[List[Number]], F: List[List[Number]], X: List[List[Number]]) -> bool:
    """Check A × X equals F (within tolerance)."""
    try:
        prod = matmul(A, X)
    except Exception:
        return False
    return _matrix_almost_equal(prod, F)


def verify_XBG(X: List[List[Number]], B: List[List[Number]], G: List[List[Number]]) -> bool:
    """Check X × B equals G (within tolerance)."""
    try:
        prod = matmul(X, B)
    except Exception:
        return False
    return _matrix_almost_equal(prod, G)


def verify_structure_type(X: List[List[Number]], structure_type: str) -> bool:
    """Check matrix X satisfies the declared structure_type."""
    n = len(X)
    if any(len(row) != n for row in X):
        return False
    if structure_type == "general":
        return True
    if structure_type == "symmetric":
        for i in range(n):
            for j in range(n):
                if X[i][j] != X[j][i]:
                    return False
        return True
    if structure_type == "upper":
        for i in range(n):
            for j in range(n):
                if i > j and X[i][j] != 0:
                    return False
        return True
    if structure_type == "diagonal":
        for i in range(n):
            for j in range(n):
                if i != j and X[i][j] != 0:
                    return False
        return True
    return False


def verify_trace_total(X: List[List[Number]], diag_sum: Number, total_sum: Number) -> bool:
    """Check diagonal sum and total sum match."""
    try:
        return abs(matrix_trace(X) - diag_sum) < 1e-9 and abs(matrix_total_sum(X) - total_sum) < 1e-9
    except Exception:
        return False


def build_rules(n: int,
                structure_type: str,
                diag_sum: Number,
                total_sum: Number,
                row_sums: List[Number],
                col_sums: List[Number],
                anti_diag_sum: Number,
                parity_mode: str,
                rule_style: str,
                low: int,
                high: int) -> Dict[str, Any]:
    """
    Randomly select a subset of numeric invariants and structure constraints to present.
    Returns a dict capturing selected rules and values. Now also includes low/high as visible bounds.
    """
    # choose number of rows/cols to include (favor 1或2行；0或1列)
    row_count = rand_choice([1, 2])
    col_count = rand_choice([0, 1])
    avail_rows = list(range(n))
    avail_cols = list(range(n))
    random.shuffle(avail_rows)
    random.shuffle(avail_cols)
    rows_selected_idx = avail_rows[:row_count]
    cols_selected_idx = avail_cols[:col_count]
    rows_rules = [[i, row_sums[i]] for i in rows_selected_idx]
    cols_rules = [[j, col_sums[j]] for j in cols_selected_idx]
    include_anti = rand_choice([True, False])
    anti_val = anti_diag_sum if include_anti else None
    include_parity = rand_choice([True, False]) and parity_mode in ("even", "odd")
    parity_rule = parity_mode if include_parity else "none"
    return {
        "n": n,
        "low": low,
        "high": high,
        "structure_type": structure_type,
        "diag_sum": diag_sum,
        "total_sum": total_sum,
        "rows": rows_rules,
        "cols": cols_rules,
        "anti_diag_sum": anti_val,
        "parity": parity_rule,
        "rule_style": rule_style,
    }


def _structure_explain(structure_type: str) -> str:
    if structure_type == "general":
        return "一般矩阵所有元素可自由取值"
    if structure_type == "symmetric":
        return "对称矩阵关于主对角线对称"
    if structure_type == "upper":
        return "上三角矩阵下三角部分为零"
    if structure_type == "diagonal":
        return "对角矩阵除主对角线外元素为零"
    return "未知结构"


def rules_to_text(rules: Dict[str, Any]) -> str:
    """
    Render rules dict into a single human-readable string (no quotes).
    例如：
      结构类型为 symmetric 说明 对称矩阵关于主对角线对称 主对角线之和为 5 全部元素之和为 12 第 1 行元素之和为 7 第 2 列元素之和为 4 反对角线之和为 3 所有元素为偶数 元素取值范围为 -3 到 4 的整数
    """
    parts: List[str] = []
    st = rules.get("structure_type", "general")
    parts.append("结构类型为 " + str(st))
    parts.append("说明 " + _structure_explain(st))
    parts.append("主对角线之和为 " + str(rules.get("diag_sum")))
    parts.append("全部元素之和为 " + str(rules.get("total_sum")))
    rows = rules.get("rows") or []
    cols = rules.get("cols") or []
    for i, v in rows:
        parts.append("第 " + str(i + 1) + " 行元素之和为 " + str(v))
    for j, v in cols:
        parts.append("第 " + str(j + 1) + " 列元素之和为 " + str(v))
    anti = rules.get("anti_diag_sum", None)
    if anti is not None:
        parts.append("反对角线之和为 " + str(anti))
    parity = rules.get("parity", "none")
    if parity == "even":
        parts.append("所有元素为偶数")
    elif parity == "odd":
        parts.append("所有元素为奇数")
    # bounds
    if "low" in rules and "high" in rules:
        parts.append("元素取值范围为 " + str(rules["low"]) + " 到 " + str(rules["high"]) + " 的整数")
    return " ".join(parts)


def verify_parity(X: List[List[int]], mode: str) -> bool:
    if mode == "none":
        return True
    pm = matrix_parity_mode(X)
    return pm == mode


def _check_bounds(X: List[List[int]], low: int, high: int) -> bool:
    for row in X:
        for v in row:
            if v < low or v > high:
                return False
    return True


def verify_all_dyn(A: List[List[Number]], B: List[List[Number]],
                   F: List[List[Number]], G: List[List[Number]],
                   X: List[List[int]], rules: Dict[str, Any]) -> bool:
    """Comprehensive verification for dynamic puzzle answer correctness."""
    if not (verify_AXF(A, F, X) and verify_XBG(X, B, G)):
        return False
    st = rules.get("structure_type", "general")
    if not verify_structure_type(X, st):
        return False
    # mandatory sums
    if not verify_trace_total(X, rules.get("diag_sum"), rules.get("total_sum")):
        return False
    # rows
    rows = rules.get("rows") or []
    if rows:
        rs = matrix_row_sums(X)
        for i, v in rows:
            if abs(rs[i] - v) > 1e-9:
                return False
    # cols
    cols = rules.get("cols") or []
    if cols:
        cs = matrix_col_sums(X)
        for j, v in cols:
            if abs(cs[j] - v) > 1e-9:
                return False
    # anti-diagonal
    anti = rules.get("anti_diag_sum", None)
    if anti is not None:
        if abs(matrix_anti_diag_sum(X) - anti) > 1e-9:
            return False
    # parity
    if not verify_parity(X, rules.get("parity", "none")):
        return False
    # bounds if provided
    if "low" in rules and "high" in rules:
        if not _check_bounds(X, int(rules["low"]), int(rules["high"])):
            return False
    return True


def _column_candidates_for_AX(A: List[List[int]],
                              Fcol: List[int],
                              low: int,
                              high: int) -> List[List[int]]:
    """Enumerate integer vectors x in [low, high]^n satisfying A @ x = Fcol."""
    n = len(A)
    candidates: List[List[int]] = []
    rng = range(low, high + 1)
    for x in itertools.product(rng, repeat=n):
        ok = True
        for i in range(n):
            s = 0
            for k in range(n):
                s += A[i][k] * x[k]
            if s != Fcol[i]:
                ok = False
                break
        if ok:
            candidates.append(list(x))
    return candidates


def _enumerate_solutions(A: List[List[int]],
                         B: List[List[int]],
                         F: List[List[int]],
                         G: List[List[int]],
                         rules: Dict[str, Any],
                         low: int,
                         high: int,
                         limit: int = 2) -> List[List[List[int]]]:
    """Enumerate up to 'limit' solutions X that satisfy both equations and all selected rules."""
    n = len(A)
    # Precompute candidates per column by AX=F
    Fcols = [[F[i][j] for i in range(n)] for j in range(n)]
    col_cands = []
    for j in range(n):
        col_cands.append(_column_candidates_for_AX(A, Fcols[j], low, high))

    # Targets from rules
    row_targets = [None] * n
    for item in (rules.get("rows") or []):
        row_targets[item[0]] = item[1]
    col_targets = [None] * n
    for item in (rules.get("cols") or []):
        col_targets[item[0]] = item[1]
    diag_target = rules.get("diag_sum")
    total_target = rules.get("total_sum")
    anti_target = rules.get("anti_diag_sum", None)
    parity_mode = rules.get("parity", "none")

    solutions: List[List[List[int]]] = []

    # Precompute XB pruning ranges per level and j'
    def rem_bounds(j_from: int) -> Tuple[List[int], List[int]]:
        # columns remaining: j_from..n-1 (exclusive of already placed columns)
        # For each j', min/max of sum_{k=j_from..n-1} X[i][k] * B[k][j']
        min_arr = []
        max_arr = []
        for jprime in range(n):
            mn = 0
            mx = 0
            for k in range(j_from, n):
                bkj = B[k][jprime]
                lo = low * bkj
                hi = high * bkj
                mn += min(lo, hi)
                mx += max(lo, hi)
            min_arr.append(mn)
            max_arr.append(mx)
        return min_arr, max_arr

    min_after = {}
    max_after = {}
    for pos in range(n + 1):
        min_after[pos], max_after[pos] = rem_bounds(pos)

    # Backtracking state
    partial_PS = [[0 for _ in range(n)] for _ in range(n)]  # PS[i][j'] for XB
    partial_rows = [0 for _ in range(n)]
    partial_total = 0
    partial_diag = 0
    partial_anti = 0
    X_cols: List[List[int]] = [None for _ in range(n)]  # type: ignore

    def feasible_rows_after_step(step_idx: int) -> bool:
        remaining = n - 1 - step_idx
        for i in range(n):
            tgt = row_targets[i]
            if tgt is None:
                continue
            mn = partial_rows[i] + remaining * low
            mx = partial_rows[i] + remaining * high
            if tgt < mn or tgt > mx:
                return False
        return True

    def feasible_total_after_step(step_idx: int) -> bool:
        remaining = n * (n - 1 - step_idx)
        mn = partial_total + remaining * low
        mx = partial_total + remaining * high
        return (total_target >= mn and total_target <= mx)

    def feasible_diag_after_step(step_idx: int) -> bool:
        # Only one diag element added per column: v[step_idx]
        remaining = n - 1 - step_idx
        mn = partial_diag + remaining * low
        mx = partial_diag + remaining * high
        return (diag_target >= mn and diag_target <= mx)

    def feasible_anti_after_step(step_idx: int) -> bool:
        if anti_target is None:
            return True
        remaining = n - 1 - step_idx
        mn = partial_anti + remaining * low
        mx = partial_anti + remaining * high
        return (anti_target >= mn and anti_target <= mx)

    def backtrack(col_idx: int):
        nonlocal partial_total, partial_diag, partial_anti
        if len(solutions) >= limit:
            return
        if col_idx == n:
            # all columns placed, verify XB exact and rules
            # XB exact
            for i in range(n):
                for jp in range(n):
                    if partial_PS[i][jp] != G[i][jp]:
                        return
            # rows exact
            for i in range(n):
                if row_targets[i] is not None and partial_rows[i] != row_targets[i]:
                    return
            # total, diag, anti exact
            if partial_total != total_target:
                return
            if partial_diag != diag_target:
                return
            if anti_target is not None and partial_anti != anti_target:
                return
            # assemble X
            X = [[X_cols[j][i] for j in range(n)] for i in range(n)]  # transpose columns to rows
            # parity (final)
            if not verify_parity(X, parity_mode):
                return
            solutions.append(X)
            return

        # iterate candidates for current column
        for v in col_cands[col_idx]:
            # column sum target
            if col_targets[col_idx] is not None and sum(v) != col_targets[col_idx]:
                continue
            # apply updates
            # update XB partial sums
            for i in range(n):
                for jp in range(n):
                    partial_PS[i][jp] += v[i] * B[col_idx][jp]
            # XB feasibility with remaining bounds
            min_vec, max_vec = min_after[col_idx + 1], max_after[col_idx + 1]
            feasible = True
            for i in range(n):
                for jp in range(n):
                    mn = partial_PS[i][jp] + min_vec[jp]
                    mx = partial_PS[i][jp] + max_vec[jp]
                    if G[i][jp] < mn or G[i][jp] > mx:
                        feasible = False
                        break
                if not feasible:
                    break
            if not feasible:
                # rollback XB and continue
                for i in range(n):
                    for jp in range(n):
                        partial_PS[i][jp] -= v[i] * B[col_idx][jp]
                continue

            # update row sums, total, diag, anti
            for i in range(n):
                partial_rows[i] += v[i]
            s_v = sum(v)
            partial_total += s_v
            partial_diag += v[col_idx]
            partial_anti += v[n - 1 - col_idx]
            X_cols[col_idx] = v

            # prune by row/total/diag/anti feasibility
            if feasible_rows_after_step(col_idx) and feasible_total_after_step(col_idx) and feasible_diag_after_step(col_idx) and feasible_anti_after_step(col_idx):
                backtrack(col_idx + 1)

            # rollback
            X_cols[col_idx] = None  # type: ignore
            partial_anti -= v[n - 1 - col_idx]
            partial_diag -= v[col_idx]
            partial_total -= s_v
            for i in range(n):
                partial_rows[i] -= v[i]
            for i in range(n):
                for jp in range(n):
                    partial_PS[i][jp] -= v[i] * B[col_idx][jp]

    backtrack(0)
    return solutions


def solve_x_both(A: List[List[int]],
                 B: List[List[int]],
                 F: List[List[int]],
                 G: List[List[int]],
                 rules: Dict[str, Any],
                 low: int,
                 high: int) -> List[List[int]]:
    """
    Solve X using both equations and dynamic rules within integer bounds.
    Strategy:
      1) If A invertible and candidate passes rules, return.
      2) Else if B invertible and candidate passes rules, return.
      3) Else enumerate integer solutions within [low, high] using strong pruning; expect unique.
    """
    n = len(A)
    # Try A inverse
    try:
        if _determinant(A) != 0:
            Xc = mat_solve_x(A, F)
            Xci = [[int(round(v)) for v in row] for row in Xc]
            if verify_all_dyn(A, B, F, G, Xci, rules):
                return Xci
    except Exception:
        pass
    # Try B inverse: X = G @ B^{-1}
    try:
        if _determinant(B) != 0:
            invB = _gauss_jordan_inverse(B)
            Xf = matmul(G, invB)
            Xci = [[int(round(v)) for v in row] for row in Xf]
            if verify_all_dyn(A, B, F, G, Xci, rules):
                return Xci
    except Exception:
        pass
    # Enumerate with pruning
    sols = _enumerate_solutions(A, B, F, G, rules, low, high, limit=2)
    if len(sols) == 1:
        return sols[0]
    raise ValueError("solve_x_both: cannot find a unique solution under given constraints")


def verify_unique_dyn(A: List[List[int]],
                      B: List[List[int]],
                      F: List[List[int]],
                      G: List[List[int]],
                      rules: Dict[str, Any],
                      low: int,
                      high: int) -> bool:
    """Return True iff there is exactly one integer solution X in [low, high] satisfying both equations and all rules."""
    sols = _enumerate_solutions(A, B, F, G, rules, low, high, limit=2)
    return len(sols) == 1


# Optional quick self-test
if __name__ == "__main__":
    random.seed(7)
    for _ in range(5):
        n = rand_choice([2, 3])
        low, high = -4, 5
        structure_type = rand_choice(["general", "symmetric", "upper", "diagonal"])
        A, B = gen_AB_pair(n, low, high)
        X_true = gen_structured_int_matrix(n, structure_type, low, high)
        F = matmul(A, X_true)
        G = matmul(X_true, B)
        diag_sum = matrix_trace(X_true)
        total_sum = matrix_total_sum(X_true)
        rs = matrix_row_sums(X_true)
        cs = matrix_col_sums(X_true)
        anti = matrix_anti_diag_sum(X_true)
        parity = matrix_parity_mode(X_true)
        rules = build_rules(n, structure_type, diag_sum, total_sum, rs, cs, anti, parity, rand_choice(["简洁", "详细"]), low, high)
        try:
            X_sol = solve_x_both(A, B, F, G, rules, low, high)
            unique = verify_unique_dyn(A, B, F, G, rules, low, high)
            ok = verify_all_dyn(A, B, F, G, X_sol, rules) and unique
        except Exception:
            ok = False
        print("n", n, "type", structure_type, "ok", ok)