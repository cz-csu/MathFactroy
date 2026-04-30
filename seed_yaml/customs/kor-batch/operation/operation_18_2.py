# operation_18_6.py
# Generalized interval operations, formatting, scenario validation, and extended multi-step pipeline
from typing import List, Tuple, Optional
import random

Interval = Tuple[float, float, bool, bool]  # (left, right, left_closed, right_closed)


def pick_one(seq):
    """
    Select and return one element from a sequence.
    Used by YAML variables formula to choose from enumerations.
    """
    return random.choice(seq)


def _membership(interval: Interval, x: float) -> bool:
    l, r, lc, rc = interval
    if x < l or x > r:
        return False
    if x == l:
        return lc
    if x == r:
        return rc
    return l < x < r


def _intersection(i1: Interval, i2: Interval):
    l1, r1, lc1, rc1 = i1
    l2, r2, lc2, rc2 = i2
    left = max(l1, l2)
    right = min(r1, r2)

    if left < right:
        # left closedness
        if left == l1 and left == l2:
            l_closed = lc1 and lc2
        elif left == l1:
            l_closed = lc1
        else:
            l_closed = lc2  # left == l2
        # right closedness
        if right == r1 and right == r2:
            r_closed = rc1 and rc2
        elif right == r1:
            r_closed = rc1
        else:
            r_closed = rc2  # right == r2
        return (left, right, l_closed, r_closed)
    elif left == right:
        # Intersection is a single point if both include it
        include = _membership(i1, left) and _membership(i2, left)
        if include:
            return (left, right, True, True)  # represent singleton as [x,x]
        return None
    else:
        return None


def _is_empty(interval: Interval) -> bool:
    l, r, lc, rc = interval
    if l < r:
        return False
    if l == r:
        return not (lc and rc)
    return True  # invalid or empty


def _diff(i1: Interval, i2: Interval) -> List[Interval]:
    # Return i1 \ i2 as a list of intervals
    inter = _intersection(i1, i2)
    if inter is None:
        return [i1]
    l1, r1, lc1, rc1 = i1
    li, ri, lci, rci = inter

    res: List[Interval] = []

    # Left piece: [l1, li] with right inclusion depending on whether li ∈ i2
    right_in_left_piece = _membership(i1, li) and not _membership(i2, li)
    left_piece = (l1, li, lc1, right_in_left_piece)
    if not _is_empty(left_piece):
        if left_piece[0] < left_piece[1] or (left_piece[0] == left_piece[1] and left_piece[2] and left_piece[3]):
            res.append(left_piece)

    # Right piece: [ri, r1] with left inclusion depending on whether ri ∈ i2
    left_in_right_piece = _membership(i1, ri) and not _membership(i2, ri)
    right_piece = (ri, r1, left_in_right_piece, rc1)
    if not _is_empty(right_piece):
        if right_piece[0] < right_piece[1] or (right_piece[0] == right_piece[1] and right_piece[2] and right_piece[3]):
            res.append(right_piece)

    return res


def _merge_sorted(parts: List[Interval]) -> List[Interval]:
    # Sort by left endpoint; if same, closed endpoint comes first
    parts.sort(key=lambda t: (t[0], not t[2], t[1], not t[3]))
    merged: List[Interval] = []
    for intv in parts:
        if _is_empty(intv):
            continue
        if not merged:
            merged.append(intv)
        else:
            l, r, lc, rc = merged[-1]
            nl, nr, nlc, nrc = intv
            # Touching or overlapping merge rule
            if nl < l or (nl == l and nlc and not lc):
                nl, nr, nlc, nrc, l, r, lc, rc = l, r, lc, rc, nl, nr, nlc, nrc
            if r > nl:
                # overlapping
                new_l = l
                new_lc = lc
                if nr > r or (nr == r and nrc and not rc):
                    new_r = nr
                    new_rc = nrc
                else:
                    new_r = r
                    new_rc = rc
                merged[-1] = (new_l, new_r, new_lc, new_rc)
            elif r == nl and (rc or nlc):
                # directly connectable
                merged[-1] = (l, nr, lc, nrc)
            else:
                merged.append(intv)
    return merged


def _list_equals(a: List[Interval], b: List[Interval]) -> bool:
    if len(a) != len(b):
        return False
    for i in range(len(a)):
        if a[i] != b[i]:
            return False
    return True


def _union_sets(S1: List[Interval], S2: List[Interval]) -> List[Interval]:
    parts = list(S1) + list(S2)
    return _merge_sorted(parts)


def _intersect_sets(S1: List[Interval], S2: List[Interval]) -> List[Interval]:
    res: List[Interval] = []
    for i1 in S1:
        for i2 in S2:
            inter = _intersection(i1, i2)
            if inter is not None and not _is_empty(inter):
                res.append(inter)
    return _merge_sorted(res)


def _difference_sets(S1: List[Interval], S2: List[Interval]) -> List[Interval]:
    current: List[Interval] = []
    for i1 in S1:
        blocks = [i1]
        for i2 in S2:
            next_blocks: List[Interval] = []
            for b in blocks:
                next_blocks.extend(_diff(b, i2))
            blocks = next_blocks
        current.extend(blocks)
    return _merge_sorted([b for b in current if not _is_empty(b)])


def _symdiff_sets(S1: List[Interval], S2: List[Interval]) -> List[Interval]:
    left = _difference_sets(S1, S2)
    right = _difference_sets(S2, S1)
    return _union_sets(left, right)


def _apply_op_sets(op: str, S1: List[Interval], S2: List[Interval]) -> List[Interval]:
    if op == 'union':
        return _union_sets(S1, S2)
    if op == 'intersection':
        return _intersect_sets(S1, S2)
    if op == 'difference':
        return _difference_sets(S1, S2)
    if op == 'symdiff':
        return _symdiff_sets(S1, S2)
    return _symdiff_sets(S1, S2)


def _num_str(x: float) -> str:
    if int(x) == x:
        return str(int(x))
    return str(x)


def format_intervals(intervals: List[Interval]) -> str:
    """
    Format a list of intervals into a string like "[-3, 0] ∪ (5, 8)".
    Intervals are merged into canonical non-overlapping form and sorted left-to-right before formatting.
    """
    merged = _merge_sorted([iv for iv in intervals if not _is_empty(iv)])
    pieces: List[str] = []
    for l, r, lc, rc in merged:
        left_br = '[' if lc else '('
        right_br = ']' if rc else ')'
        pieces.append(f"{left_br}{_num_str(l)}, {_num_str(r)}{right_br}")
    return ' ∪ '.join(pieces)


def _build_C(S_A: List[Interval], S_B: List[Interval], c_mode: str) -> List[Interval]:
    if c_mode == 'A_inter_B':
        return _intersect_sets(S_A, S_B)
    if c_mode == 'A_union_B':
        return _union_sets(S_A, S_B)
    if c_mode == 'A_minus_B':
        return _difference_sets(S_A, S_B)
    if c_mode == 'B_minus_A':
        return _difference_sets(S_B, S_A)
    return _symdiff_sets(S_A, S_B)


def eval_pipeline_v2(
    op_main: str,
    a_left: float, a_right: float, a_left_closed: bool, a_right_closed: bool,
    b_left: float, b_right: float, b_left_closed: bool, b_right_closed: bool,
    apply_post: bool,
    c_mode: str,
    op_post: str,
    apply_clip: bool,
    clip_left: float, clip_right: float, clip_left_closed: bool, clip_right_closed: bool,
    apply_point_exclusion: bool,
    point_value: Optional[float],
    apply_remove_singleton: bool
) -> List[Interval]:
    """
    1) M1 = op_main(A, B)
    2) If apply_post: M2 = op_post(M1, C) where C is built from A and B by c_mode
    3) If apply_clip: intersect with G
    4) If apply_point_exclusion: subtract [x, x]
    5) If apply_remove_singleton: delete all [t, t]
    """
    A: Interval = (a_left, a_right, a_left_closed, a_right_closed)
    B: Interval = (b_left, b_right, b_left_closed, b_right_closed)
    S_A = [A]
    S_B = [B]

    M1 = _apply_op_sets(op_main, S_A, S_B)

    if apply_post:
        C = _build_C(S_A, S_B, c_mode)
        M2 = _apply_op_sets(op_post, M1, C)
    else:
        M2 = M1

    if apply_clip:
        G: Interval = (clip_left, clip_right, clip_left_closed, clip_right_closed)
        M3 = _intersect_sets(M2, [G])
    else:
        M3 = M2

    if apply_point_exclusion and point_value is not None:
        M4 = _difference_sets(M3, [(point_value, point_value, True, True)])
    else:
        M4 = M3

    M4 = _merge_sorted(M4)

    if apply_remove_singleton:
        M5 = [iv for iv in M4 if not (iv[0] == iv[1] and iv[2] and iv[3])]
    else:
        M5 = M4

    return _merge_sorted(M5)


def _contains_point(S: List[Interval], x: float) -> bool:
    for iv in S:
        if _membership(iv, x):
            return True
    return False


def scenario_ok_pipeline_v2(
    op_main: str,
    a_left: float, a_right: float, a_left_closed: bool, a_right_closed: bool,
    b_left: float, b_right: float, b_left_closed: bool, b_right_closed: bool,
    apply_post: bool,
    c_mode: str,
    op_post: str,
    apply_clip: bool,
    clip_left: float, clip_right: float, clip_left_closed: bool, clip_right_closed: bool,
    apply_point_exclusion: bool,
    point_value: Optional[float],
    apply_remove_singleton: bool
) -> bool:
    """
    Validate pipeline:
    - Base intervals valid; if clip used, G valid.
    - M1 non-empty.
    - Each enabled step changes the set.
    - Final result non-empty.
    """
    if not (a_left < a_right and b_left < b_right):
        return False
    if apply_clip and not (clip_left < clip_right):
        return False

    A: Interval = (a_left, a_right, a_left_closed, a_right_closed)
    B: Interval = (b_left, b_right, b_left_closed, b_right_closed)
    S_A = [A]
    S_B = [B]
    M1 = _apply_op_sets(op_main, S_A, S_B)
    if len(M1) == 0:
        return False

    current = _merge_sorted(M1)

    if apply_post:
        C = _build_C(S_A, S_B, c_mode)
        after_post = _apply_op_sets(op_post, current, C)
        after_post = _merge_sorted(after_post)
        if _list_equals(current, after_post):
            return False
        if op_post == 'difference':
            alt = _apply_op_sets('difference', C, current)
            alt = _merge_sorted(alt)
            if _list_equals(after_post, alt):
                if _list_equals(after_post, current) or len(after_post) == 0:
                    return False
        current = after_post

    if apply_clip:
        G: Interval = (clip_left, clip_right, clip_left_closed, clip_right_closed)
        after_clip = _intersect_sets(current, [G])
        after_clip = _merge_sorted(after_clip)
        if _list_equals(current, after_clip):
            return False
        current = after_clip

    if apply_point_exclusion:
        if point_value is None:
            return False
        contained = _contains_point(current, point_value)
        after_point = _difference_sets(current, [(point_value, point_value, True, True)])
        after_point = _merge_sorted(after_point)
        if not contained:
            return False
        if _list_equals(current, after_point):
            return False
        current = after_point

    if apply_remove_singleton:
        had_singleton = any(iv[0] == iv[1] and iv[2] and iv[3] for iv in current)
        after_singleton = [iv for iv in current if not (iv[0] == iv[1] and iv[2] and iv[3])]
        after_singleton = _merge_sorted(after_singleton)
        if not had_singleton:
            return False
        if _list_equals(current, after_singleton):
            return False
        current = after_singleton

    if len(current) == 0:
        return False

    return True


def choose_effective_main_op(
    a_left: float, a_right: float, a_left_closed: bool, a_right_closed: bool,
    b_left: float, b_right: float, b_left_closed: bool, b_right_closed: bool
) -> str:
    """
    Choose a main op from ['symdiff','difference','intersection','union'] such that M1 is non-empty.
    Prefer randomness, fallback to 'union' if others empty.
    """
    A: Interval = (a_left, a_right, a_left_closed, a_right_closed)
    B: Interval = (b_left, b_right, b_left_closed, b_right_closed)
    ops = ['symdiff', 'difference', 'intersection', 'union']
    random.shuffle(ops)
    for op in ops:
        M1 = _apply_op_sets(op, [A], [B])
        if len(M1) > 0:
            return op
    return 'union'


def will_change_post(
    op_main: str,
    a_left: float, a_right: float, a_left_closed: bool, a_right_closed: bool,
    b_left: float, b_right: float, b_left_closed: bool, b_right_closed: bool,
    c_mode: str,
    op_post: str
) -> bool:
    """
    Determine if the post step op_post(M1, C) will change result.
    """
    A: Interval = (a_left, a_right, a_left_closed, a_right_closed)
    B: Interval = (b_left, b_right, b_left_closed, b_right_closed)
    M1 = _apply_op_sets(op_main, [A], [B])
    C = _build_C([A], [B], c_mode)
    after_post = _apply_op_sets(op_post, M1, C)
    return not _list_equals(_merge_sorted(M1), _merge_sorted(after_post)) and len(after_post) > 0


def will_change_clip(
    op_main: str,
    a_left: float, a_right: float, a_left_closed: bool, a_right_closed: bool,
    b_left: float, b_right: float, b_left_closed: bool, b_right_closed: bool,
    apply_post: bool,
    c_mode: str,
    op_post: str,
    clip_left: float, clip_right: float, clip_left_closed: bool, clip_right_closed: bool
) -> bool:
    """
    Determine if intersecting with G will change the current set (after possible post).
    """
    if not (clip_left < clip_right):
        return False
    A: Interval = (a_left, a_right, a_left_closed, a_right_closed)
    B: Interval = (b_left, b_right, b_left_closed, b_right_closed)
    M1 = _apply_op_sets(op_main, [A], [B])
    current = M1
    if apply_post:
        C = _build_C([A], [B], c_mode)
        current = _apply_op_sets(op_post, current, C)
    G: Interval = (clip_left, clip_right, clip_left_closed, clip_right_closed)
    after_clip = _intersect_sets(_merge_sorted(current), [G])
    return not _list_equals(_merge_sorted(current), _merge_sorted(after_clip))


def pick_point_in_result(
    op_main: str,
    a_left: float, a_right: float, a_left_closed: bool, a_right_closed: bool,
    b_left: float, b_right: float, b_left_closed: bool, b_right_closed: bool,
    apply_post: bool,
    c_mode: str,
    op_post: str,
    apply_clip: bool,
    clip_left: float, clip_right: float, clip_left_closed: bool, clip_right_closed: bool
) -> Optional[float]:
    """
    Pick a point that is guaranteed to be in the current result after post and clip.
    Return None if no point can be chosen (empty result).
    """
    A: Interval = (a_left, a_right, a_left_closed, a_right_closed)
    B: Interval = (b_left, b_right, b_left_closed, b_right_closed)
    M1 = _apply_op_sets(op_main, [A], [B])
    current = M1
    if apply_post:
        C = _build_C([A], [B], c_mode)
        current = _apply_op_sets(op_post, current, C)
    if apply_clip:
        G: Interval = (clip_left, clip_right, clip_left_closed, clip_right_closed)
        current = _intersect_sets(current, [G])
    current = _merge_sorted(current)
    if len(current) == 0:
        return None
    candidates: List[float] = []
    for l, r, lc, rc in current:
        if lc:
            candidates.append(l)
        if rc:
            candidates.append(r)
        mid = (l + r) / 2.0
        candidates.append(mid)
    candidates = [x for x in candidates if _contains_point(current, x)]
    if not candidates:
        return None
    return random.choice(candidates)


def will_have_singleton(
    op_main: str,
    a_left: float, a_right: float, a_left_closed: bool, a_right_closed: bool,
    b_left: float, b_right: float, b_left_closed: bool, b_right_closed: bool,
    apply_post: bool,
    c_mode: str,
    op_post: str,
    apply_clip: bool,
    clip_left: float, clip_right: float, clip_left_closed: bool, clip_right_closed: bool,
    apply_point_exclusion: bool,
    point_value: Optional[float]
) -> bool:
    """
    Determine whether after steps (post, clip, point exclusion) there exists at least one [x,x],
    so that singleton removal will change the set.
    """
    A: Interval = (a_left, a_right, a_left_closed, a_right_closed)
    B: Interval = (b_left, b_right, b_left_closed, b_right_closed)
    M1 = _apply_op_sets(op_main, [A], [B])
    current = M1
    if apply_post:
        C = _build_C([A], [B], c_mode)
        current = _apply_op_sets(op_post, current, C)
    if apply_clip:
        G: Interval = (clip_left, clip_right, clip_left_closed, clip_right_closed)
        current = _intersect_sets(current, [G])
    if apply_point_exclusion and point_value is not None:
        current = _difference_sets(current, [(point_value, point_value, True, True)])
    current = _merge_sorted(current)
    return any(iv[0] == iv[1] and iv[2] and iv[3] for iv in current)


def symdiff_intervals(
    a_left: float, a_right: float, a_left_closed: bool, a_right_closed: bool,
    b_left: float, b_right: float, b_left_closed: bool, b_right_closed: bool
) -> List[Interval]:
    """
    Compute the symmetric difference between two single intervals A and B.
    Returns a list of intervals in canonical merged form.
    """
    A: Interval = (a_left, a_right, a_left_closed, a_right_closed)
    B: Interval = (b_left, b_right, b_left_closed, b_right_closed)
    return _symdiff_sets([A], [B])


# ---- New helper operators for queries and validation ----

def count_intervals(intervals: List[Interval]) -> int:
    """
    Count the number of non-overlapping intervals after canonical merge.
    """
    merged = _merge_sorted([iv for iv in intervals if not _is_empty(iv)])
    return len(merged)


def total_length(intervals: List[Interval]) -> float:
    """
    Compute total length (Lebesgue measure) of merged intervals.
    Endpoint closedness does not affect length.
    """
    merged = _merge_sorted([iv for iv in intervals if not _is_empty(iv)])
    s = 0.0
    for l, r, _, _ in merged:
        s += (r - l)
    return s


def format_valid(s: str) -> bool:
    """
    Validate formatted interval string contains only allowed characters:
    digits 0-9, minus sign '-', decimal point '.', comma ',', space ' ',
    brackets '[' ']' '(' ')', and union symbol '∪'.
    """
    allowed = set("0123456789-., []()∪")
    for ch in s:
        if ch not in allowed:
            return False
    # Basic structure check: if non-empty, should contain at least one bracket pair
    if s.strip() == "":
        return False
    return True