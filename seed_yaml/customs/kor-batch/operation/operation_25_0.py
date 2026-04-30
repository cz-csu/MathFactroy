# operation_25_0.py
from typing import List, Sequence
import random

# -------------------------------
# Random helpers and symbol pool
# -------------------------------
def rand_nonzero(low: int, high: int) -> int:
    if low > high:
        raise ValueError('low must be <= high')
    candidates = [v for v in range(low, high + 1) if v != 0]
    if not candidates:
        candidates = [-1, 1]
    return random.choice(candidates)

def choose_op_count(min_k: int = 2, max_k: int = 3) -> int:
    if min_k > max_k:
        raise ValueError('min_k must be <= max_k')
    return random.randint(min_k, max_k)

def choose_symbols(k: int) -> List[str]:
    pool = ['€', '⊙', '⊕', '★', '◇', '♣', '♠']
    if k > len(pool):
        raise ValueError('k is larger than the available symbol pool.')
    return random.sample(pool, k)

def gen_int_list_nonzero(k: int, low: int, high: int) -> List[int]:
    return [rand_nonzero(low, high) for _ in range(k)]

def render_symbol_list_text(symbols: Sequence[str]) -> str:
    # Use Chinese comma to avoid English quotes in desc contexts
    return '，'.join(symbols)

# -------------------------------
# Matrix arithmetic primitives
# -------------------------------
def _check_shape(A: List[List[int]], B: List[List[int]]) -> None:
    if not isinstance(A, list) or not isinstance(B, list):
        raise ValueError('Inputs must be lists representing matrices.')
    if len(A) == 0 or len(B) == 0:
        raise ValueError('Matrices must be non-empty.')
    if len(A) != len(B) or len(A[0]) != len(B[0]):
        raise ValueError('Matrices must have the same dimensions.')
    rows = len(A)
    cols = len(A[0])
    for r in range(rows):
        if len(A[r]) != cols or len(B[r]) != cols:
            raise ValueError('All rows in A and B must have the same number of columns.')

def _scale_matrix(M: List[List[int]], k: int) -> List[List[int]]:
    return [[k * M[i][j] for j in range(len(M[0]))] for i in range(len(M))]

def _add_matrices(X: List[List[int]], Y: List[List[int]]) -> List[List[int]]:
    _check_shape(X, Y)
    return [[X[i][j] + Y[i][j] for j in range(len(X[0]))] for i in range(len(X))]

def apply_linear_ops(A: List[List[int]],
                     B: List[List[int]],
                     alphas: Sequence[int],
                     betas: Sequence[int],
                     scalars: Sequence[int]) -> List[List[int]]:
    """
    Given operations A◇_i B = alphas[i]*A + betas[i]*B with outer scalars t[i],
    compute Z = sum_i t[i] * (alphas[i]*A + betas[i]*B).
    """
    if not (len(alphas) == len(betas) == len(scalars)):
        raise ValueError('alphas, betas, scalars must have the same length.')
    _check_shape(A, B)
    coeff_A = sum(s * a for s, a in zip(scalars, alphas))
    coeff_B = sum(s * b for s, b in zip(scalars, betas))
    ZA = _scale_matrix(A, coeff_A)
    ZB = _scale_matrix(B, coeff_B)
    return _add_matrices(ZA, ZB)

def format_matrix_nested(M: List[List[int]]) -> str:
    """
    Format a 2x2 integer matrix M into the exact string form: [[((a,b),(c,d))]]
    """
    if not isinstance(M, list) or len(M) != 2 or any(len(row) != 2 for row in M):
        raise ValueError('Matrix must be 2x2 to format as [[((a,b),(c,d))]].')
    a, b = M[0][0], M[0][1]
    c, d = M[1][0], M[1][1]
    return f'[[(({a},{b}),({c},{d}))]]'

# -------------------------------
# Matrix features for clues
# -------------------------------
def get_row_sum(M: List[List[int]], r_index: int) -> int:
    if r_index < 0 or r_index >= len(M):
        raise ValueError('Row index out of range')
    return sum(M[r_index])

def get_col_sum(M: List[List[int]], c_index: int) -> int:
    cols = len(M[0])
    if c_index < 0 or c_index >= cols:
        raise ValueError('Column index out of range')
    return sum(M[i][c_index] for i in range(len(M)))

def get_trace(M: List[List[int]]) -> int:
    if len(M) != len(M[0]):
        raise ValueError('Trace requires a square matrix')
    return sum(M[i][i] for i in range(len(M)))

# -------------------------------
# Per-operation clue generators
# -------------------------------
def compute_op_row_sum_list(A: List[List[int]], B: List[List[int]],
                            alphas: Sequence[int], betas: Sequence[int],
                            row_index: int) -> List[int]:
    a_row = get_row_sum(A, row_index)
    b_row = get_row_sum(B, row_index)
    return [a * a_row + b * b_row for a, b in zip(alphas, betas)]

def compute_op_col_sum_list(A: List[List[int]], B: List[List[int]],
                            alphas: Sequence[int], betas: Sequence[int],
                            col_index: int) -> List[int]:
    a_col = get_col_sum(A, col_index)
    b_col = get_col_sum(B, col_index)
    return [a * a_col + b * b_col for a, b in zip(alphas, betas)]

# -------------------------------
# Z aggregated clue generators
# -------------------------------
def compute_z_trace(A: List[List[int]], B: List[List[int]],
                    alphas: Sequence[int], betas: Sequence[int],
                    scalars: Sequence[int]) -> int:
    trA = get_trace(A)
    trB = get_trace(B)
    return sum(t * (a * trA + b * trB) for a, b, t in zip(alphas, betas, scalars))

def compute_z_col_sum(A: List[List[int]], B: List[List[int]],
                      alphas: Sequence[int], betas: Sequence[int],
                      scalars: Sequence[int], col_index: int) -> int:
    a_col = get_col_sum(A, col_index)
    b_col = get_col_sum(B, col_index)
    return sum(t * (a * a_col + b * b_col) for a, b, t in zip(alphas, betas, scalars))

def compute_z_row_sum(A: List[List[int]], B: List[List[int]],
                      alphas: Sequence[int], betas: Sequence[int],
                      scalars: Sequence[int], row_index: int) -> int:
    a_row = get_row_sum(A, row_index)
    b_row = get_row_sum(B, row_index)
    return sum(t * (a * a_row + b * b_row) for a, b, t in zip(alphas, betas, scalars))

# -------------------------------
# Optional text renderers kept for compatibility
# -------------------------------
def _coef_pair_to_text(alpha: int, beta: int) -> str:
    return f'{alpha}A加{beta}B'

def render_ops_text(symbols: Sequence[str],
                    alphas: Sequence[int],
                    betas: Sequence[int]) -> str:
    if not (len(symbols) == len(alphas) == len(betas)):
        raise ValueError('symbols, alphas, betas must have the same length.')
    parts = []
    for sym, a, b in zip(symbols, alphas, betas):
        parts.append(f'定义自定义运算A{sym}B为 { _coef_pair_to_text(a, b) }')
    return '；'.join(parts)

def render_z_text(symbols: Sequence[str], scalars: Sequence[int]) -> str:
    if len(symbols) != len(scalars):
        raise ValueError('symbols and scalars must have the same length.')
    segs = [f'{t}乘以A{sym}B' for t, sym in zip(scalars, symbols)]
    return '记Z为 ' + '加 '.join(segs)

def render_per_op_clues_text(symbols: Sequence[str],
                             row1_clues: Sequence[int],
                             col2_clues: Sequence[int]) -> str:
    """
    Render per-operation numeric clues as multiline Chinese text.
    For each symbol s_i, print:
      对运算A{s_i}B，其第一行元素之和为 <row1_clues[i]>；
      对运算A{s_i}B，其第二列元素之和为 <col2_clues[i]>
    """
    if not (len(symbols) == len(row1_clues) == len(col2_clues)):
        raise ValueError('symbols, row1_clues, col2_clues must have the same length.')
    lines = []
    for sym, r1, c2 in zip(symbols, row1_clues, col2_clues):
        lines.append(f'对运算A{sym}B，其第一行元素之和为{r1}')
        lines.append(f'对运算A{sym}B，其第二列元素之和为{c2}')
    return '\n'.join(lines)