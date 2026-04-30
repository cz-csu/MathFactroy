# operation_14_6.py
from typing import List, Optional, Tuple
import random

def sum_int_list(lst: List[int]) -> int:
    """
    Sum a list of integers. Keep logic here to avoid YAML using Python built-ins.
    """
    s = 0
    for v in lst:
        s += int(v)
    return s

def format_list_cn(lst: List[int]) -> str:
    """
    Format an integer list as a Chinese-separated string without brackets or quotes, e.g., 2、3、5。
    """
    return '、'.join(str(int(v)) for v in lst)

def choose_modes(obs_num: int, need_two_real: bool) -> List[int]:
    """
    Choose visible modes for each observation:
      0: show real only
      1: show imag only
    Constraints:
      - When obs_num == 2: ensure at least one real and at least one imag among first 2, with randomized order
      - When obs_num == 3:
          * If need_two_real is True: ensure at least two reals and at least one imag among first 3, with randomized order
          * Else: ensure at least one real and at least one imag among first 3
    Returns a list of length 3 (use first obs_num entries).
    """
    if obs_num not in (2, 3):
        obs_num = 2

    modes = [random.choice([0, 1]) for _ in range(3)]

    def count_real(arr): return sum(1 for x in arr if x == 0)
    def count_imag(arr): return sum(1 for x in arr if x == 1)

    if obs_num == 2:
        # ensure one real and one imag, randomize positions
        first_two = modes[:2]
        if first_two[0] == first_two[1]:
            first_two[1] = 1 - first_two[0]
        if count_real(first_two) == 0:
            first_two[0] = 0
        if count_imag(first_two) == 0:
            first_two[1] = 1
        # shuffle first two to avoid fixed order
        random.shuffle(first_two)
        modes[0], modes[1] = first_two[0], first_two[1]
        return modes

    # obs_num == 3
    if need_two_real:
        # build exactly two real and one imag, then shuffle the first three positions effectively
        triple = [0, 0, 1]
        random.shuffle(triple)  # this mutates the list
        modes[0], modes[1], modes[2] = triple[0], triple[1], triple[2]
    else:
        # ensure at least one real and one imag among first 3
        triple = modes[:3]
        if count_real(triple) == 0:
            triple[0] = 0
        if count_imag(triple) == 0:
            triple[1] = 1
        random.shuffle(triple)
        modes[0], modes[1], modes[2] = triple[0], triple[1], triple[2]
    return modes

def choose_affine_params(t_list: List[int]) -> Tuple[int, int]:
    """
    Choose safe (a, b) for affine calibration t' = a*t + b, with a in {1,2}, b in {-1,0,1}.
    Ensure S_eff = a*sum(t_list) + b*len(t_list) != 0, prefer non-degenerate magnitudes.
    """
    S = sum_int_list(t_list)
    n = len(t_list)
    candidates_a = [1, 2]
    candidates_b = [-1, 0, 1]
    random.shuffle(candidates_a)
    random.shuffle(candidates_b)
    for a in candidates_a:
        for b in candidates_b:
            S_eff = a * S + b * n
            if S_eff != 0:
                return a, b
    # Fallback (should be extremely rare)
    return 1, 0

def build_observation_affine(X: float,
                             Y: float,
                             t_list: List[int],
                             alpha: int,
                             gamma: int,
                             a: int,
                             b: int,
                             mode: int,
                             idx: int) -> List[Optional[float]]:
    """
    Build one observation package with affine calibration under base operator per term:
      real part: t'*X + gamma
      imag part: i * alpha * t' * Y
      where t' = a*t + b

    Let:
      S  = sum(t_list)
      n  = len(t_list)
      S_eff = a*S + b*n
      real_total = S_eff * X + n * gamma
      imag_total = alpha * S_eff * Y

    Visibility mode:
      0 -> show real_total only
      1 -> show imag_total only

    Returns: [S, n, S_eff, real_total, imag_total, shown_real, shown_imag, text]
    """
    S = sum_int_list(t_list)
    n = len(t_list)
    S_eff = a * S + b * n
    real_total = S_eff * X + n * gamma
    imag_total = alpha * S_eff * Y
    shown_real = real_total if mode == 0 else None
    shown_imag = imag_total if mode == 1 else None

    # Use integer text when very close to integers for nicer display
    def _fmt(v):
        try:
            iv = int(round(v))
            if abs(iv - v) < 1e-9:
                return str(iv)
        except Exception:
            pass
        return str(v)

    if mode == 0:
        text = f'第{idx}组按校准求和得到 实部和 {_fmt(real_total)}'
    else:
        text = f'第{idx}组按校准求和得到 虚部和 {_fmt(imag_total)}'
    return [S, n, S_eff, real_total, imag_total, shown_real, shown_imag, text]

def solve_x_general_affine(S_eff_list: List[int],
                           n_list: List[int],
                           shown_real_list: List[Optional[float]],
                           alpha: int,
                           gamma: int):
    """
    Solve X using all available real observations under affine calibration with base:
      real_total = S_eff * X + n * gamma
      => X = (real_total - n*gamma) / S_eff for each shown_real.

    Normalize to integer if within tiny tolerance to ensure robust answer formatting.
    """
    xs = []
    for S_eff, n, r in zip(S_eff_list, n_list, shown_real_list):
        if S_eff == 0:
            raise ValueError('Encountered zero effective sum S_eff; invalid observation')
        if r is None:
            continue
        x = (r - n * gamma) / S_eff
        xs.append(x)
    if not xs:
        raise ValueError('No real observation provided; X indeterminate')
    base = xs[0]
    for x in xs[1:]:
        if abs(x - base) > 1e-9:
            base = (base + x) / 2.0
    if abs(round(base) - base) < 1e-9:
        return int(round(base))
    return base

def solve_xy_general_affine(S_eff_list: List[int],
                            n_list: List[int],
                            shown_real_list: List[Optional[float]],
                            shown_imag_list: List[Optional[float]],
                            alpha: int,
                            gamma: int) -> List[float]:
    """
    Solve [X, Y] using available real and imag observations under:
      real_total = S_eff * X + n * gamma
      imag_total = alpha * S_eff * Y

    Returns [X, Y] with integer normalization when very close to integers.
    """
    # Solve X
    xs = []
    for S_eff, n, r in zip(S_eff_list, n_list, shown_real_list):
        if S_eff == 0:
            raise ValueError('Encountered zero effective sum S_eff; invalid observation')
        if r is None:
            continue
        xs.append((r - n * gamma) / S_eff)
    if not xs:
        raise ValueError('No real observation provided; X indeterminate')
    X = xs[0]
    for x in xs[1:]:
        if abs(x - X) > 1e-9:
            X = (X + x) / 2.0

    # Solve Y
    if alpha == 0:
        raise ValueError('Alpha must be nonzero for Y determination')
    ys = []
    for S_eff, im in zip(S_eff_list, shown_imag_list):
        if S_eff == 0:
            raise ValueError('Encountered zero effective sum S_eff; invalid observation')
        if im is None:
            continue
        ys.append(im / (alpha * S_eff))
    if not ys:
        raise ValueError('No imag observation provided; Y indeterminate')
    Y = ys[0]
    for y in ys[1:]:
        if abs(y - Y) > 1e-9:
            Y = (Y + y) / 2.0

    # Normalize to integers when very close
    if abs(round(X) - X) < 1e-9:
        X = int(round(X))
    if abs(round(Y) - Y) < 1e-9:
        Y = int(round(Y))
    return [X, Y]

def validate_unique_general_affine(S_eff_list: List[int],
                                   n_list: List[int],
                                   shown_real_list: List[Optional[float]],
                                   shown_imag_list: List[Optional[float]],
                                   alpha: int,
                                   gamma: int,
                                   need_two_real: bool) -> bool:
    """
    Validate global uniqueness and consistency with affine calibration:
      - alpha != 0
      - At least required number of real observations: 2 if need_two_real else 1
      - At least one imag observation
      - All S_eff != 0
      - X consistent across all real observations for the given gamma
      - Y consistent across all imag observations
      - If need_two_real is True: existence of two real observations with non-zero determinant
        and pairwise-elimination solution (X, gamma) fits all real observations (human-solvable check)
    """
    tol = 1e-9
    if alpha == 0:
        return False
    if any(S_eff == 0 for S_eff in S_eff_list):
        return False

    real_vals = [(S_eff, n, r) for S_eff, n, r in zip(S_eff_list, n_list, shown_real_list) if r is not None]
    imag_vals = [(S_eff, im) for S_eff, im in zip(S_eff_list, shown_imag_list) if im is not None]

    min_real_needed = 2 if need_two_real else 1
    if len(real_vals) < min_real_needed:
        return False
    if not imag_vals:
        return False

    # X consistency given gamma (machine viewpoint, robustness check)
    xs = [ (r - n * gamma) / S_eff for S_eff, n, r in real_vals ]
    for i in range(1, len(xs)):
        if abs(xs[i] - xs[0]) > tol:
            return False

    # Y consistency
    ys = [ im / (alpha * S_eff) for S_eff, im in imag_vals ]
    for i in range(1, len(ys)):
        if abs(ys[i] - ys[0]) > tol:
            return False

    # Human-solvable check when gamma is not revealed: require non-degenerate pair and global fit
    if need_two_real:
        independent_ok = False
        consistent_ok = False
        L = real_vals
        for i in range(len(L)):
            for j in range(i + 1, len(L)):
                S1, n1, r1 = L[i]
                S2, n2, r2 = L[j]
                det = S1 * n2 - S2 * n1
                if abs(det) > tol:
                    independent_ok = True
                    Xp = (r1 * n2 - r2 * n1) / det
                    # avoid division by zero for gamma derivation (n1 could be 0 in theory, but here n is count >=1)
                    if abs(n1) < tol:
                        gp = (r2 - S2 * Xp) / n2 if abs(n2) > tol else None
                    else:
                        gp = (r1 - S1 * Xp) / n1
                    if gp is None:
                        continue
                    # check all real observations fit (Xp, gp)
                    fits = True
                    for S, n, r in L:
                        if abs(r - (S * Xp + n * gp)) > tol:
                            fits = False
                            break
                    if fits:
                        consistent_ok = True
                        break
            if independent_ok and consistent_ok:
                break
        if not independent_ok or not consistent_ok:
            return False

    return True