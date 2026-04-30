# operation_23_7.py
import math
import random
from typing import List, Tuple


def gen_base_matrix(rows: int, cols: int, low: float, high: float, decimals: int) -> List[List[float]]:
    """
    Generate a rows x cols matrix of nonnegative bases in [low, high], rounded to 'decimals'.
    """
    if rows <= 0 or cols <= 0:
        raise ValueError('rows and cols must be positive integers')
    if low < 0 or high <= low:
        raise ValueError('invalid range for bases')
    mat = []
    for _ in range(rows):
        row = [round(random.uniform(low, high), decimals) for _ in range(cols)]
        mat.append(row)
    return mat


def gen_exp_matrix(rows: int, cols: int, low: float, high: float, decimals: int) -> List[List[float]]:
    """
    Generate a rows x cols matrix of strictly positive exponents in (low, high], rounded to 'decimals'.
    """
    if rows <= 0 or cols <= 0:
        raise ValueError('rows and cols must be positive integers')
    if low <= 0 or high <= low:
        raise ValueError('invalid range for exponents')
    mat = []
    for _ in range(rows):
        row = [round(random.uniform(low, high), decimals) for _ in range(cols)]
        mat.append(row)
    return mat


def gen_row_weights(rows: int) -> List[float]:
    """
    Generate positive row weights in [0.6, 1.4], rounded to 2 decimals.
    """
    if rows <= 0:
        raise ValueError('rows must be positive')
    return [round(random.uniform(0.6, 1.4), 2) for _ in range(rows)]


def gen_col_weights(cols: int) -> List[float]:
    """
    Generate positive column weights in [0.6, 1.4], rounded to 2 decimals.
    """
    if cols <= 0:
        raise ValueError('cols must be positive')
    return [round(random.uniform(0.6, 1.4), 2) for _ in range(cols)]


def gen_clip_bounds(low_min: float, low_max: float, high_min: float, high_max: float) -> List[float]:
    """
    Generate a valid clip interval [clip_low, clip_high] with clip_low < clip_high, both within [0,1].
    """
    if not (0.0 <= low_min <= low_max <= 1.0 and 0.0 <= high_min <= high_max <= 1.0):
        raise ValueError('invalid clip bounds ranges')
    clip_low = random.uniform(low_min, low_max)
    clip_high = random.uniform(high_min, high_max)
    if clip_low >= clip_high:
        mid = (low_min + high_max) / 2.0
        if clip_low >= mid:
            clip_low = low_min
        else:
            clip_high = high_max
    return [round(clip_low, 2), round(clip_high, 2)]


def choose_mask_type() -> str:
    """
    Randomly choose mask type: 'row_gt_mean', 'col_gt_mean', or 'global_gt_mean'.
    """
    return random.choice(['row_gt_mean', 'col_gt_mean', 'global_gt_mean'])


def choose_weight_mode() -> str:
    """
    Randomly choose weight mode: 'none', 'row', 'col', or 'both'.
    """
    return random.choice(['none', 'row', 'col', 'both'])


def choose_norm_mode() -> str:
    """
    Randomly choose normalization mode: 'global', 'row', or 'col'.
    """
    return random.choice(['global', 'row', 'col'])


def choose_power_mode() -> str:
    """
    Randomly choose activation transform among 'mul' or 'add'.
    """
    return random.choice(['mul', 'add'])


def choose_post_scale_mode() -> str:
    """
    Randomly choose post-scale mode: 'none', 'square', 'sqrt', or 'invert'.
    """
    return random.choice(['none', 'square', 'sqrt', 'invert'])


def round_to(x: float, ndigits: int) -> float:
    """
    Round float x to ndigits decimals.
    """
    return round(float(x), int(ndigits))


def example_matrix_str(precision: int) -> str:
    """
    Produce a fixed 2x2 example matrix string that matches the required 'precision' decimals.
    Values are chosen for readability and do not affect the problem.
    """
    vals = [[0.5, 0.25], [0.65, 0.56]]
    return format_matrix_fixed(vals, precision)


def _compute_means(B: List[List[float]]) -> Tuple[List[float], List[float], float]:
    rows = len(B)
    cols = len(B[0]) if rows > 0 else 0
    row_means = [sum(B[i]) / cols for i in range(rows)]
    col_means = [sum(B[i][j] for i in range(rows)) / rows for j in range(cols)]
    all_mean = sum(sum(r) for r in B) / (rows * cols)
    return row_means, col_means, all_mean


def _build_mask(B: List[List[float]], mask_type: str, mask_bias: float) -> List[List[int]]:
    row_means, col_means, all_mean = _compute_means(B)
    rows = len(B)
    cols = len(B[0]) if rows > 0 else 0
    M = []
    for i in range(rows):
        row = []
        for j in range(cols):
            if mask_type == 'row_gt_mean':
                th = row_means[i] + mask_bias
            elif mask_type == 'col_gt_mean':
                th = col_means[j] + mask_bias
            else:
                th = all_mean + mask_bias
            row.append(1 if B[i][j] > th else 0)
        M.append(row)
    return M


def _minmax_normalize_global(mat: List[List[float]]) -> List[List[float]]:
    flat = [x for row in mat for x in row]
    mn = min(flat)
    mx = max(flat)
    if mx == mn:
        return [[0.0 for _ in row] for row in mat]
    scale = mx - mn
    return [[(x - mn) / scale for x in row] for row in mat]


def _minmax_normalize_row(mat: List[List[float]]) -> List[List[float]]:
    out = []
    for row in mat:
        mn = min(row)
        mx = max(row)
        if mx == mn:
            out.append([0.0 for _ in row])
        else:
            scale = mx - mn
            out.append([(x - mn) / scale for x in row])
    return out


def _minmax_normalize_col(mat: List[List[float]]) -> List[List[float]]:
    rows = len(mat)
    cols = len(mat[0]) if rows > 0 else 0
    out = [[0.0 for _ in range(cols)] for _ in range(rows)]
    for j in range(cols):
        col_vals = [mat[i][j] for i in range(rows)]
        mn = min(col_vals)
        mx = max(col_vals)
        if mx == mn:
            for i in range(rows):
                out[i][j] = 0.0
        else:
            scale = mx - mn
            for i in range(rows):
                out[i][j] = (mat[i][j] - mn) / scale
    return out


def _normalize(mat: List[List[float]], mode: str) -> List[List[float]]:
    if mode == 'global':
        return _minmax_normalize_global(mat)
    if mode == 'row':
        return _minmax_normalize_row(mat)
    if mode == 'col':
        return _minmax_normalize_col(mat)
    raise ValueError('invalid norm_mode')


def _post_scale(mat: List[List[float]], mode: str) -> List[List[float]]:
    if mode == 'none':
        return [row[:] for row in mat]
    rows = len(mat)
    cols = len(mat[0]) if rows > 0 else 0
    out = [[0.0 for _ in range(cols)] for _ in range(rows)]
    if mode == 'square':
        for i in range(rows):
            for j in range(cols):
                x = mat[i][j]
                out[i][j] = x * x
    elif mode == 'sqrt':
        for i in range(rows):
            for j in range(cols):
                x = mat[i][j]
                out[i][j] = math.sqrt(x)
    elif mode == 'invert':
        for i in range(rows):
            for j in range(cols):
                x = mat[i][j]
                out[i][j] = 1.0 - x
    else:
        raise ValueError('invalid post_scale_mode')
    return out


def compute_pipeline_general(
    A: List[List[float]],
    B: List[List[float]],
    mask_type: str,
    mask_bias: float,
    power_mode: str,
    norm_mode: str,
    weight_mode: str,
    post_scale_mode: str,
    row_weights: List[float],
    col_weights: List[float],
    clip_low: float,
    clip_high: float,
    precision: int
) -> List[List[float]]:
    """
    Deterministic pipeline with randomized internal rules:
    1) Build activation mask M using B and mask_bias with mask_type.
    2) Activation transform by power_mode:
       - 'mul': active -> A*B; inactive -> A
       - 'add': active -> A+B; inactive -> A
    3) Min-max normalize by norm_mode in {'global','row','col'}.
    4) Post-scale by post_scale_mode in {'none','square','sqrt','invert'}.
    5) Apply weights by weight_mode in {'none','row','col','both'}.
    6) Clip to [clip_low, clip_high].
    7) Round to 'precision' decimals.
    """
    rows = len(A)
    if rows <= 0:
        raise ValueError('empty matrices')
    cols = len(A[0])
    if any(len(r) != cols for r in A) or len(B) != rows or any(len(r) != cols for r in B):
        raise ValueError('A and B must be same non-empty shape')
    if any(A[i][j] < 0 for i in range(rows) for j in range(cols)):
        raise ValueError('All bases must be nonnegative')
    if any(B[i][j] <= 0 for i in range(rows) for j in range(cols)):
        raise ValueError('All exponents must be positive')
    if precision < 1 or precision > 10:
        raise ValueError('precision out of range')
    if clip_low >= clip_high or clip_low < 0 or clip_high > 1:
        raise ValueError('invalid clip interval')
    if mask_type not in ('row_gt_mean', 'col_gt_mean', 'global_gt_mean'):
        raise ValueError('invalid mask_type')
    if power_mode not in ('mul', 'add'):
        raise ValueError('invalid power_mode')
    if norm_mode not in ('global', 'row', 'col'):
        raise ValueError('invalid norm_mode')
    if post_scale_mode not in ('none', 'square', 'sqrt', 'invert'):
        raise ValueError('invalid post_scale_mode')
    if weight_mode not in ('none', 'row', 'col', 'both'):
        raise ValueError('invalid weight_mode')

    # 1) Build mask
    M = _build_mask(B, mask_type, mask_bias)

    # 2) Activation transform
    C = []
    for i in range(rows):
        row = []
        for j in range(cols):
            a = float(A[i][j])
            b = float(B[i][j])
            if M[i][j] == 1:
                if power_mode == 'mul':
                    val = a * b
                else:  # 'add'
                    val = a + b
            else:
                val = a
            row.append(val)
        C.append(row)

    # 3) Normalize
    D = _normalize(C, norm_mode)

    # 4) Post-scale
    E = _post_scale(D, post_scale_mode)

    # 5) Apply weights
    if weight_mode == 'row':
        if len(row_weights) != rows:
            raise ValueError('row_weights length mismatch')
        F = [[E[i][j] * float(row_weights[i]) for j in range(cols)] for i in range(rows)]
    elif weight_mode == 'col':
        if len(col_weights) != cols:
            raise ValueError('col_weights length mismatch')
        F = [[E[i][j] * float(col_weights[j]) for j in range(cols)] for i in range(rows)]
    elif weight_mode == 'both':
        if len(row_weights) != rows or len(col_weights) != cols:
            raise ValueError('weights length mismatch')
        F = [[E[i][j] * float(row_weights[i]) * float(col_weights[j]) for j in range(cols)] for i in range(rows)]
    else:
        F = [row[:] for row in E]

    # 6) Clip
    G = []
    for i in range(rows):
        row = []
        for j in range(cols):
            x = F[i][j]
            if x < clip_low:
                x = clip_low
            elif x > clip_high:
                x = clip_high
            row.append(x)
        G.append(row)

    # 7) Round
    H = [[round(x, precision) for x in row] for row in G]
    return H


def compute_pipeline_alternate(
    A: List[List[float]],
    B: List[List[float]],
    mask_type: str,
    mask_bias: float,
    power_mode: str,
    norm_mode: str,
    weight_mode: str,
    post_scale_mode: str,
    row_weights: List[float],
    col_weights: List[float],
    clip_low: float,
    clip_high: float,
    precision: int
) -> List[List[float]]:
    """
    An alternate implementation of the same pipeline for cross-validation, only 'mul' or 'add'.
    """
    # Mask
    M = _build_mask(B, mask_type, mask_bias)
    r = len(A)
    c = len(A[0])

    # Activation transform
    if power_mode not in ('mul', 'add'):
        raise ValueError('invalid power_mode')

    tmp = [[0.0 for _ in range(c)] for _ in range(r)]
    if power_mode == 'mul':
        for i in range(r):
            for j in range(c):
                tmp[i][j] = float(A[i][j]) * float(B[i][j]) if M[i][j] == 1 else float(A[i][j])
    else:  # 'add'
        for i in range(r):
            for j in range(c):
                tmp[i][j] = float(A[i][j]) + float(B[i][j]) if M[i][j] == 1 else float(A[i][j])

    # Normalize
    if norm_mode == 'global':
        normed = _minmax_normalize_global(tmp)
    elif norm_mode == 'row':
        normed = _minmax_normalize_row(tmp)
    elif norm_mode == 'col':
        normed = _minmax_normalize_col(tmp)
    else:
        raise ValueError('invalid norm_mode')

    # Post-scale
    post = _post_scale(normed, post_scale_mode)

    # Weights
    if weight_mode == 'none':
        weighted = [row[:] for row in post]
    elif weight_mode == 'row':
        if len(row_weights) != r:
            raise ValueError('row_weights length mismatch')
        weighted = [[post[i][j] * float(row_weights[i]) for j in range(c)] for i in range(r)]
    elif weight_mode == 'col':
        if len(col_weights) != c:
            raise ValueError('col_weights length mismatch')
        weighted = [[post[i][j] * float(col_weights[j]) for j in range(c)] for i in range(r)]
    elif weight_mode == 'both':
        if len(row_weights) != r or len(col_weights) != c:
            raise ValueError('weights length mismatch')
        weighted = [[post[i][j] * float(row_weights[i]) * float(col_weights[j]) for j in range(c)] for i in range(r)]
    else:
        raise ValueError('invalid weight_mode')

    # Clip and round
    out = []
    for i in range(r):
        new_row = []
        for j in range(c):
            val = weighted[i][j]
            if val < clip_low:
                val = clip_low
            elif val > clip_high:
                val = clip_high
            new_row.append(round(val, precision))
        out.append(new_row)
    return out


def format_matrix4(M: List[List[float]]) -> str:
    """
    Format matrix with 4 decimals.
    """
    rows = []
    for r in M:
        rows.append('[' + ', '.join(f'{x:.4f}' for x in r) + ']')
    return '[' + ', '.join(rows) + ']'


def format_matrix_fixed(M: List[List[float]], precision: int) -> str:
    """
    Format matrix with fixed 'precision' decimals.
    """
    if precision < 1 or precision > 10:
        precision = 4
    rows = []
    for r in M:
        rows.append('[' + ', '.join(f'{x:.{precision}f}' for x in r) + ']')
    return '[' + ', '.join(rows) + ']'


def _same_matrix(A: List[List[float]], B: List[List[float]]) -> bool:
    if len(A) != len(B):
        return False
    for ra, rb in zip(A, B):
        if len(ra) != len(rb):
            return False
        for x, y in zip(ra, rb):
            if x != y:
                return False
    return True


def validate_instance(
    A: List[List[float]],
    B: List[List[float]],
    mask_type: str,
    mask_bias: float,
    power_mode: str,
    norm_mode: str,
    weight_mode: str,
    post_scale_mode: str,
    row_weights: List[float],
    col_weights: List[float],
    precision: int,
    clip_low: float,
    clip_high: float
) -> bool:
    """
    Sanity checks to ensure a well-posed, deterministic instance:
    - Shapes consistent and non-empty.
    - A >= 0, B > 0.
    - precision valid; clip interval valid and non-degenerate within [0,1].
    - Allowed strings for all modes ('mul' or 'add' only).
    - Weights length checks when needed.
    - Non-degenerate check: activated matrix before normalization should have at least 2 distinct values.
    - Deterministic test run (no randomness during compute) succeeds.
    """
    try:
        rows = len(A)
        cols = len(A[0]) if rows > 0 else 0
        if rows <= 0 or cols <= 0:
            return False
        if len(B) != rows or any(len(r) != cols for r in B):
            return False
        if any(x < 0 for row in A for x in row):
            return False
        if any(y <= 0 for row in B for y in row):
            return False
        if precision < 1 or precision > 10:
            return False
        if clip_low >= clip_high or clip_low < 0 or clip_high > 1:
            return False
        if mask_type not in ('row_gt_mean', 'col_gt_mean', 'global_gt_mean'):
            return False
        if power_mode not in ('mul', 'add'):
            return False
        if norm_mode not in ('global', 'row', 'col'):
            return False
        if post_scale_mode not in ('none', 'square', 'sqrt', 'invert'):
            return False
        if weight_mode not in ('none', 'row', 'col', 'both'):
            return False
        if weight_mode in ('row', 'both') and len(row_weights) != rows:
            return False
        if weight_mode in ('col', 'both') and len(col_weights) != cols:
            return False

        # Build mask and pre-normalization activated matrix for non-degeneracy check
        M = _build_mask(B, mask_type, mask_bias)
        pre = []
        for i in range(rows):
            prow = []
            for j in range(cols):
                a = float(A[i][j])
                b = float(B[i][j])
                if M[i][j] == 1:
                    if power_mode == 'mul':
                        val = a * b
                    else:
                        val = a + b
                else:
                    val = a
                prow.append(val)
            pre.append(prow)
        flat = [v for r in pre for v in r]
        if min(flat) == max(flat):
            return False  # degenerate: all equal before normalization

        # Deterministic test run (no exception)
        _ = compute_pipeline_general(
            A, B, mask_type, mask_bias,
            power_mode, norm_mode, weight_mode, post_scale_mode,
            row_weights, col_weights, clip_low, clip_high, precision
        )
        return True
    except Exception:
        return False


def validate_unique_solution(
    A: List[List[float]],
    B: List[List[float]],
    mask_type: str,
    mask_bias: float,
    power_mode: str,
    norm_mode: str,
    weight_mode: str,
    post_scale_mode: str,
    row_weights: List[float],
    col_weights: List[float],
    precision: int,
    clip_low: float,
    clip_high: float
) -> bool:
    """
    Cross-validate that the computed result is unique and deterministic by
    comparing two independently coded computation paths ('mul'/'add' only).
    """
    try:
        out1 = compute_pipeline_general(
            A, B, mask_type, mask_bias, power_mode, norm_mode,
            weight_mode, post_scale_mode, row_weights, col_weights, clip_low, clip_high, precision
        )
        out2 = compute_pipeline_alternate(
            A, B, mask_type, mask_bias, power_mode, norm_mode,
            weight_mode, post_scale_mode, row_weights, col_weights, clip_low, clip_high, precision
        )
        return _same_matrix(out1, out2)
    except Exception:
        return False


def compute_gamma_masked(
    A: List[List[float]],
    B: List[List[float]],
    mask_type: str,
    mask_bias: float,
    precision: int
) -> List[List[float]]:
    """
    Auxiliary function required by custom_operator mapping:
    Build mask from B, then compute element-wise:
    - if M[i][j] == 1: A[i][j] ** B[i][j]
    - else: A[i][j]
    Finally round to 'precision' decimals.
    """
    if precision < 1 or precision > 10:
        precision = 4
    M = _build_mask(B, mask_type, mask_bias)
    r = len(A)
    c = len(A[0]) if r > 0 else 0
    if r == 0 or any(len(row) != c for row in A) or len(B) != r or any(len(row) != c for row in B):
        raise ValueError('A and B must have same non-empty shape')
    out = []
    for i in range(r):
        row = []
        for j in range(c):
            a = float(A[i][j])
            b = float(B[i][j])
            val = math.pow(a, b) if M[i][j] == 1 else a
            row.append(round(val, precision))
        out.append(row)
    return out


# -------- Labels for human-readable modes --------
def label_mask_type(mask_type: str) -> str:
    mapping = {
        'row_gt_mean': '行均值掩码',
        'col_gt_mean': '列均值掩码',
        'global_gt_mean': '全局均值掩码',
    }
    return mapping.get(mask_type, mask_type)


def label_weight_mode(weight_mode: str) -> str:
    mapping = {
        'none': '不加权',
        'row': '按行加权',
        'col': '按列加权',
        'both': '行列双重加权',
    }
    return mapping.get(weight_mode, weight_mode)


def label_norm_mode(norm_mode: str) -> str:
    mapping = {
        'global': '全局归一化',
        'row': '逐行归一化',
        'col': '逐列归一化',
    }
    return mapping.get(norm_mode, norm_mode)


def label_power_mode(power_mode: str) -> str:
    mapping = {
        'mul': '乘法激活',
        'add': '加法激活',
    }
    return mapping.get(power_mode, power_mode)


def label_post_scale_mode(post_scale_mode: str) -> str:
    mapping = {
        'none': '无后处理',
        'square': '平方缩放',
        'sqrt': '平方根缩放',
        'invert': '反转缩放',
    }
    return mapping.get(post_scale_mode, post_scale_mode)