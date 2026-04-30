# logic_20_17.py
import random
from typing import Any, Dict, List, Sequence


def pick_one(lst: List[Any]) -> Any:
    """Return a random element from a non-empty list."""
    if not isinstance(lst, list) or len(lst) == 0:
        raise ValueError('pick_one expects a non-empty list')
    return random.choice(lst)


def pick_k(lst: Sequence[Any], k: int) -> List[Any]:
    """Pick k distinct elements from lst if possible; if k > len(lst), sample all."""
    if not isinstance(lst, (list, tuple)):
        raise ValueError('pick_k expects a list or tuple')
    k = int(k)
    if k <= 0:
        return []
    base = list(lst)
    if k >= len(base):
        return base
    return random.sample(base, k)


def pick_two_distinct(lst: Sequence[Any]) -> List[Any]:
    """Pick two distinct elements from lst."""
    if not isinstance(lst, (list, tuple)) or len(lst) < 2:
        raise ValueError('pick_two_distinct expects a list or tuple with length >= 2')
    a, b = random.sample(list(lst), 2)
    return [a, b]


def _labels(n: int) -> List[str]:
    """Internal: q labels q1, q2, q3..."""
    return [f'q{i+1}' for i in range(n)]


def choose_case(hyp_num: int) -> Dict[str, Any]:
    """
    Randomly choose a logical pattern for hyp_num hypotheses.

    Returns:
      {
        'p_true': True,
        'implies_flags': List[bool],  # length hyp_num
        'mex': bool  # True: two-by-two mutual exclusivity among hypotheses; False: not exclusive
      }

    Patterns (probabilities tuned for diversity):
      - BC-like (~40%):
          hyp_num=2: implies=[True, True], mex=True
          hyp_num=3: exactly two implies True, mex=True
      - LS-like (~30%):
          exactly one implies True, mex randomly True/False
      - GB fallback (~30%):
          either none implies True, or >=2 imply True with mex=False
    """
    hyp_num = int(hyp_num)
    if hyp_num < 2:
        raise ValueError('hyp_num must be >= 2')

    r = random.random()
    if r < 0.4:
        # BC-like
        mex = True
        flags = [False] * hyp_num
        if hyp_num == 2:
            flags = [True, True]
        else:
            # pick exactly two implies True
            idx = random.sample(range(hyp_num), 2)
            for i in idx:
                flags[i] = True
        return {'p_true': True, 'implies_flags': flags, 'mex': mex}

    elif r < 0.7:
        # LS-like: exactly one implies True, mex random
        flags = [False] * hyp_num
        one = random.randrange(hyp_num)
        flags[one] = True
        mex = random.choice([True, False])
        return {'p_true': True, 'implies_flags': flags, 'mex': mex}

    else:
        # GB fallback
        mode = random.choice(['none', 'multi_non_mex'])
        if mode == 'none':
            flags = [False] * hyp_num
            mex = random.choice([True, False])
        else:
            # at least two imply True but not exclusive
            k = random.choice([2, 3]) if hyp_num >= 3 else 2
            idx = random.sample(range(hyp_num), k)
            flags = [False] * hyp_num
            for i in idx:
                flags[i] = True
            mex = False
        return {'p_true': True, 'implies_flags': flags, 'mex': mex}


def gen_implies(q1_flag: bool, q2_flag: bool) -> List[str]:
    """
    Backward-compatible helper: build implies list for two flags.
    """
    lst: List[str] = []
    if bool(q1_flag):
        lst.append('q1->p')
    if bool(q2_flag):
        lst.append('q2->p')
    return lst


def gen_implies_from_flags(flags: List[bool]) -> List[str]:
    """Build implication list like ['q1->p', 'q2->p', ...] for True flags."""
    labels = _labels(len(flags))
    out: List[str] = []
    for lab, f in zip(labels, flags):
        if bool(f):
            out.append(f'{lab}->p')
    return out


def classify_paradox(*args: Any) -> int:
    """
    Classify the paradox and return a numeric code.

    Supported call patterns:
    - classify_paradox(struct_dict)
        struct_dict keys:
          - 'p_true': bool
          - 'implies': list of strings, e.g., ['q1->p', 'q2->p']
          - 'mutual_exclusive': bool
    - classify_paradox(p_true: bool, implies: List[str], mutual_exclusive: bool)

    Returns:
      2 for the BC Paradox pattern:
        p_true is True, at least two hypotheses imply p, and mutual_exclusive is True.
      3 for the LS Paradox pattern:
        p_true is True and exactly one hypothesis implies p.
      1 for the GB Paradox fallback pattern.
    """
    if len(args) == 1 and isinstance(args[0], dict):
        struct: Dict[str, Any] = args[0]
        p_true = bool(struct.get('p_true', False))
        implies = struct.get('implies', [])
        mex = bool(struct.get('mutual_exclusive', False))
    elif len(args) == 3:
        p_true = bool(args[0])
        implies = args[1]
        mex = bool(args[2])
    else:
        raise ValueError('classify_paradox expects either a dict or (p_true, implies, mutual_exclusive)')

    if not isinstance(implies, list):
        implies = []

    cnt = 0
    for s in implies:
        if isinstance(s, str) and s.endswith('->p'):
            cnt += 1

    # BC: at least two imply p and mutual exclusivity holds
    if p_true and (cnt >= 2) and mex:
        return 2
    # LS: exactly one implies p
    if p_true and (cnt == 1):
        return 3
    # GB fallback
    return 1


def render_implies_text(flags: List[bool]) -> str:
    """
    Produce a concise Chinese text of established implications.
    If none are established, return '无直接蕴含'.
    """
    labs = _labels(len(flags))
    pos = [f'{lab} 蕴含 p' for lab, f in zip(labs, flags) if bool(f)]
    if len(pos) == 0:
        return '无直接蕴含'
    return '，'.join(pos)


def render_mex_text(hyp_num: int, mex: bool) -> str:
    """
    Render mutual exclusivity text.
    """
    hyp_num = int(hyp_num)
    if bool(mex):
        if hyp_num == 2:
            return '两者互斥'
        else:
            return '三者两两互斥'
    else:
        return '不互斥'


def count_implies(implies: List[str]) -> int:
    """Count items like 'qk->p'."""
    if not isinstance(implies, list):
        return 0
    return sum(1 for s in implies if isinstance(s, str) and s.endswith('->p'))


def _bounds_and_parity_clues(n: int, c: int) -> List[str]:
    """
    Internal: produce two bound clues and one parity clue so that c is uniquely deducible.
    """
    clues: List[str] = []
    if c == 0:
        # <=1 and even -> 0
        clues.append('直接蕴含数量不小于0且不大于1')
        clues.append('该数量为偶数')
    elif c == 1:
        # >=1 and <=2 and odd -> 1
        clues.append('直接蕴含数量不小于1且不大于2')
        clues.append('该数量为奇数')
    elif c == 2:
        # >=1 and <=2 and even -> 2
        clues.append('直接蕴含数量不小于1且不大于2')
        clues.append('该数量为偶数')
    else:
        # c == 3 only when n == 3 in our generator
        clues.append('直接蕴含数量不小于2且不大于3')
        clues.append('该数量为奇数')
    return clues


def build_clues(hyp_num: int, flags: List[bool], mex: bool) -> str:
    """
    Build multi-step clues:
      - bounds for the number of direct implications
      - parity of that number
      - mutual exclusivity statement
    The combination uniquely determines the count.
    """
    hyp_num = int(hyp_num)
    implies = gen_implies_from_flags(flags)
    c = count_implies(implies)

    parts: List[str] = []
    # Definition is given in the story; here we provide deductive clues only.
    parts.extend(_bounds_and_parity_clues(hyp_num, c))
    if bool(mex):
        parts.append('假设之间两两互斥 不能同时为真')
    else:
        parts.append('假设之间不互斥 可同时为真')

    # Join as a compact clause sequence
    return '；'.join(parts) + '。'


def render_story(region: str, sector: str, vol_label: str, event_type: str, timeframe: str,
                 hyp_num: int, hyp_titles: List[str], implies_text: str, mex_text: str,
                 noise_text: str) -> str:
    """
    Original renderer kept for backward compatibility.
    """
    hyp_num = int(hyp_num)
    titles_str = '、'.join(hyp_titles) if isinstance(hyp_titles, list) else ''
    header = f'在{region} {sector} 市场中 {vol_label} 在 {event_type} 的 {timeframe} 窗口内被观测为明显上行 记命题 p 表示该波动将触发显著交易活跃度'
    middle = f'现给出 {hyp_num} 条候选假设 分别为 {titles_str} 关于它们与命题 p 的关系 已知成立的蕴含为 {implies_text} 此外 {mex_text}'
    tail = f'同时存在若干背景因素 {noise_text} 会对市场造成扰动但不直接决定分类 请基于以上信息完成下列问题'
    return f'{header} {middle} {tail}'


def render_story_v2(region: str, sector: str, vol_label: str, event_type: str, timeframe: str,
                    hyp_num: int, hyp_titles: List[str], clues_text: str, noise_text: str) -> str:
    """
    Enhanced narrative with implicit multi-step clues.
    """
    hyp_num = int(hyp_num)
    # List the hypotheses with indices
    titles_lines = []
    for i, t in enumerate(hyp_titles, start=1):
        titles_lines.append(f'假设{i}为 {t}')
    titles_str = '；'.join(titles_lines)

    header = f'在{region} {sector} 市场中 {vol_label} 在 {event_type} 的 {timeframe} 窗口内被观测为明显上行 记命题 p 表示该波动将触发显著交易活跃度'
    defs = '直接蕴含定义 若单独一条假设即可推出命题 p 则称该假设对 p 构成直接蕴含 互斥定义 若任意两条假设不能同时为真 则称两两互斥'
    clue_block = f'线索 {clues_text}'
    tail = f'同时存在若干背景因素 {noise_text} 会对市场造成扰动但不直接决定分类 请基于定义与线索完成后续问题'

    return f'{header} 现有 {hyp_num} 条候选假设 {titles_str} {defs} {clue_block} {tail}'


def uniqueness_guard(p_true: bool, implies: List[str], mex: bool) -> bool:
    """
    Ensure the generated structure yields a unique classification and consistent counts.
    Quickly checks:
      - count is in a plausible range
      - cannot satisfy two classes simultaneously
    """
    cnt = count_implies(implies)
    if cnt < 0 or cnt > 3:
        return False
    # Evaluate class conditions
    bc = p_true and (cnt >= 2) and bool(mex)
    ls = p_true and (cnt == 1)
    # GB is the residual class
    # Uniqueness: not both BC and LS
    if bc and ls:
        return False
    # At least one class holds (bc or ls or gb)
    gb = True
    # If bc or ls holds, ok; otherwise gb must be the fallback
    if not (bc or ls):
        gb = True
    return True


def structure_fingerprint(p_true: bool, implies: List[str], mex: bool) -> str:
    """
    Produce a compact fingerprint string: '<code>-<count>-<mex_flag>'
    where:
      code in {1,2,3} for GB, BC, LS respectively
      count is the number of direct implications
      mex_flag is 1 if mutual exclusivity holds else 0
    """
    code = classify_paradox(p_true, implies, mex)
    cnt = count_implies(implies)
    mex_flag = 1 if bool(mex) else 0
    return f'{code}-{cnt}-{mex_flag}'