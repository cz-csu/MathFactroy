# logic_2_15.py
import random
from typing import List, Tuple, Union

# -----------------------------
# Helper logical primitives
# -----------------------------
def _imp(p: bool, q: bool) -> bool:
    return (not p) or q

def _equiv(p: bool, q: bool) -> bool:
    return (p and q) or ((not p) and (not q))

def _and(a: bool, b: bool) -> bool:
    return a and b

def _or(a: bool, b: bool) -> bool:
    return a or b

# -----------------------------
# Name and status generators
# -----------------------------
def gen_prop_names(n: int) -> List[str]:
    base = [chr(ord('a') + i) for i in range(26)]
    if n > len(base):
        raise ValueError('Requested proposition count exceeds 26')
    return base[:n]

def choose_three(props: List[str]) -> List[str]:
    if len(props) < 3:
        raise ValueError('Need at least 3 propositions to choose three')
    return random.sample(props, 3)

def choose_status_labels(k: int) -> List[str]:
    pool = ['延迟', '丢失', '改道', '损坏', '退回', '拒收', '待定']
    if k > len(pool):
        raise ValueError('Requested status label count exceeds pool size')
    return random.sample(pool, k)

# -----------------------------
# Unified template chooser
# -----------------------------
def choose_pattern(name: str, max_id: int) -> int:
    # Return an integer in [1, max_id]
    return random.randint(1, max_id)

# -----------------------------
# Expression text formatting (by template id) for display
# -----------------------------
def format_remove_imp(chosen_props: List[str], tid: int) -> str:
    p, q, r = chosen_props
    if tid == 1:
        return f'{p}>({q}>!{r})'
    elif tid == 2:
        return f'({p}>{q})>(!{p}>{r})'
    elif tid == 3:
        return f'({p}&!{q})>({r}|!{p})'
    else:
        raise ValueError('Unknown remove-implication template id')

def format_equiv_left(chosen_props: List[str], tid: int) -> str:
    p, q, r = chosen_props
    if tid == 1:
        return f'{p}>({q}&{r})'
    elif tid == 2:
        return f'{p}>({q}|{r})'
    else:
        raise ValueError('Unknown equivalence template id')

def format_equiv_right(chosen_props: List[str], tid: int) -> str:
    p, q, r = chosen_props
    if tid == 1:
        return f'({p}>{q})&({p}>{r})'
    elif tid == 2:
        return f'({p}>{q})|({p}>{r})'
    else:
        raise ValueError('Unknown equivalence template id')

def format_simplify1(chosen_props: List[str], tid: int) -> str:
    p, q, r = chosen_props
    if tid == 1:
        return f'!({p}&({q}|!{r}))'
    elif tid == 2:
        return f'!(({p}|{q})&{r})'
    else:
        raise ValueError('Unknown simplify1 template id')

def format_simplify2(chosen_props: List[str], tid: int) -> str:
    p, q, r = chosen_props
    if tid == 1:
        return f'({p}⇑{q})&({q}⇓{r})'
    elif tid == 2:
        return f'({p}⇑{q})⇓({q}⇑{r})'
    elif tid == 3:
        return f'({p}⇓{q})&({q}⇑{r})'
    else:
        raise ValueError('Unknown simplify2 template id')

def format_valid1(chosen_props: List[str], tid: int) -> str:
    p, q, _ = chosen_props
    if tid == 1:
        return f'({p}>{q})&({p}>!{q}) ::=:: !{p}'
    elif tid == 2:
        return f'({p}>{q})&(!{p}>{q}) ::=:: {q}'
    else:
        raise ValueError('Unknown valid1 template id')

def format_valid2(chosen_props: List[str], tid: int) -> str:
    p, q, _ = chosen_props
    if tid == 1:
        return f'{p} = !{q} ::=:: !{p} = {q}'
    elif tid == 2:
        return f'{p} = {q} ::=:: !{p} = {q}'
    else:
        raise ValueError('Unknown valid2 template id')

# -----------------------------
# Agents description by template (display)
# -----------------------------
def agents_desc(chosen_props: List[str], tid: int) -> str:
    p, q, r = chosen_props
    if tid == 1:
        # Uniqueness-friendly template
        return f'L1 为 {p} & !{q}；L2 为 !{p} & {q}；L3 为 {r} & !{p}'
    elif tid == 2:
        # New template: unique only when p is true under exactly-one-true environment
        return f'L1 为 {p} & !{q}；L2 为 !{p} & {q}；L3 为 !{r} & !{p}'
    else:
        raise ValueError('Unknown agents template id')

# -----------------------------
# Computation (answers) by template id; all expression outputs are no-space
# -----------------------------
def remove_implication_general(chosen_props: List[str], tid: int) -> str:
    p, q, r = chosen_props
    if tid == 1:
        # p>(q>!r) => !p|(!q|!r)
        return f'!{p}|(!{q}|!{r})'
    elif tid == 2:
        # (p>q)>(!p>r) => !(!p|q)|(p|r)
        return f'!(!{p}|{q})|({p}|{r})'
    elif tid == 3:
        # (p&!q)>(r|!p) => !(p&!q)|(r|!p)
        return f'!({p}&!{q})|({r}|!{p})'
    else:
        raise ValueError('Unknown remove-implication template id')

def equiv_check_general(chosen_props: List[str], tid: int) -> str:
    # Return 'A' if equivalent, 'B' otherwise
    for p in (False, True):
        for q in (False, True):
            for r in (False, True):
                if tid == 1:
                    left = _imp(p, _and(q, r))
                    right = _and(_imp(p, q), _imp(p, r))
                elif tid == 2:
                    left = _imp(p, _or(q, r))
                    right = _or(_imp(p, q), _imp(p, r))
                else:
                    raise ValueError('Unknown equivalence template id')
                if left != right:
                    return 'B'
    return 'A'

def simplify_expr1(chosen_props: List[str], tid: int) -> str:
    p, q, r = chosen_props
    if tid == 1:
        # !(p&(q|!r)) => !p|(!q&r)
        return f'!{p}|(!{q}&{r})'
    elif tid == 2:
        # !((p|q)&r) => (!p&!q)|!r
        return f'(!{p}&!{q})|!{r}'
    else:
        raise ValueError('Unknown simplify1 template id')

def simplify_expr2(chosen_props: List[str], tid: int) -> str:
    p, q, r = chosen_props
    if tid == 1:
        # (p⇑q)&(q⇓r) => !q&!r
        return f'!{q}&!{r}'
    elif tid == 2:
        # (p⇑q)⇓(q⇑r) => p&q&r
        return f'{p}&{q}&{r}'
    elif tid == 3:
        # (p⇓q)&(q⇑r) => !p&!q
        return f'!{p}&!{q}'
    else:
        raise ValueError('Unknown simplify2 template id')

def validity_check1(chosen_props: List[str], tid: int) -> str:
    # A if valid equivalence, B otherwise
    for p in (False, True):
        for q in (False, True):
            if tid == 1:
                left = _imp(p, q) and _imp(p, (not q))
                right = (not p)
            elif tid == 2:
                left = _imp(p, q) and _imp((not p), q)
                right = q
            else:
                raise ValueError('Unknown valid1 template id')
            if left != right:
                return 'B'
    return 'A'

def validity_check2(chosen_props: List[str], tid: int) -> str:
    # A if valid equivalence, B otherwise
    for p in (False, True):
        for q in (False, True):
            if tid == 1:
                left = _equiv(p, (not q))
                right = _equiv((not p), q)
            elif tid == 2:
                left = _equiv(p, q)
                right = _equiv((not p), q)
            else:
                raise ValueError('Unknown valid2 template id')
            if left != right:
                return 'B'
    return 'A'

def symbolize_agents_general(chosen_props: List[str], tid: int) -> List[str]:
    p, q, r = chosen_props
    if tid == 1:
        # Uniqueness-friendly template; no spaces
        return [f'{p}&!{q}', f'!{p}&{q}', f'{r}&!{p}']
    elif tid == 2:
        # New template; no spaces
        return [f'{p}&!{q}', f'!{p}&{q}', f'!{r}&!{p}']
    else:
        raise ValueError('Unknown agents template id')

def build_E_conclude_general(status_labels: List[str], chosen_props: List[str], tid: int) -> Tuple[str, List[str], List[str], List[str]]:
    """
    Environment: exactly one of p, q, r is true.
    Cases:
      Case 1: p True, q False, r False -> status_labels[0]
      Case 2: p False, q True, r False -> status_labels[1]
      Case 3: p False, q False, r True -> status_labels[2]
    Agent templates provide two-component conjunctive claims; we evaluate each component.
    """
    p_name, q_name, r_name = chosen_props
    cases = [
        (status_labels[0], True,  False, False),
        (status_labels[1], False, True,  False),
        (status_labels[2], False, False, True ),
    ]

    # Component literals per agent by template id
    if tid == 1:
        # L1: p & !q; L2: !p & q; L3: r & !p
        comp_specs = {
            'L1': [p_name, f'!{q_name}'],
            'L2': [f'!{p_name}', q_name],
            'L3': [r_name, f'!{p_name}'],
        }
    elif tid == 2:
        # L1: p & !q; L2: !p & q; L3: !r & !p
        comp_specs = {
            'L1': [p_name, f'!{q_name}'],
            'L2': [f'!{p_name}', q_name],
            'L3': [f'!{r_name}', f'!{p_name}'],
        }
    else:
        raise ValueError('Unknown agents template id')

    def eval_literal(lit: str, p: bool, q: bool, r: bool) -> bool:
        if lit == p_name:
            return p
        if lit == q_name:
            return q
        if lit == r_name:
            return r
        if lit == f'!{p_name}':
            return (not p)
        if lit == f'!{q_name}':
            return (not q)
        if lit == f'!{r_name}':
            return (not r)
        raise ValueError('Unknown literal')

    # Return the unique case that meets the public constraint (1,1,1)
    for status_name, pv, qv, rv in cases:
        entirely_correct = []
        partially_correct = []
        entirely_incorrect = []
        for L in ['L1', 'L2', 'L3']:
            t_count = sum(1 for spec in comp_specs[L] if eval_literal(spec, pv, qv, rv))
            if t_count == 2:
                entirely_correct.append(L)
            elif t_count == 1:
                partially_correct.append(L)
            else:
                entirely_incorrect.append(L)
        if len(entirely_correct) == 1 and len(partially_correct) == 1 and len(entirely_incorrect) == 1:
            return (status_name, entirely_correct, partially_correct, entirely_incorrect)

    # Fallback (should be rejected by uniqueness check)
    fallback = None
    best_score = -1
    for status_name, pv, qv, rv in cases:
        entirely_correct = []
        partially_correct = []
        entirely_incorrect = []
        for L in ['L1', 'L2', 'L3']:
            t_count = sum(1 for spec in comp_specs[L] if eval_literal(spec, pv, qv, rv))
            if t_count == 2:
                entirely_correct.append(L)
            elif t_count == 1:
                partially_correct.append(L)
            else:
                entirely_incorrect.append(L)
        score = len(entirely_correct)
        if score > best_score:
            best_score = score
            fallback = (status_name, entirely_correct, partially_correct, entirely_incorrect)
    return fallback

def ensure_unique_status_general(status_labels: List[str], chosen_props: List[str], tid: int) -> bool:
    """
    Check uniqueness under the public constraint:
    - Exactly one of p, q, r is true (environment).
    - The distribution of agent correctness must be:
      1 entirely correct, 1 partially correct, 1 entirely incorrect.
    Return True iff exactly one environment case satisfies the constraint.
    """
    p_name, q_name, r_name = chosen_props
    cases = [
        (status_labels[0], True,  False, False),
        (status_labels[1], False, True,  False),
        (status_labels[2], False, False, True ),
    ]

    if tid == 1:
        comp_specs = {
            'L1': [p_name, f'!{q_name}'],
            'L2': [f'!{p_name}', q_name],
            'L3': [r_name, f'!{p_name}'],
        }
    elif tid == 2:
        comp_specs = {
            'L1': [p_name, f'!{q_name}'],
            'L2': [f'!{p_name}', q_name],
            'L3': [f'!{r_name}', f'!{p_name}'],
        }
    else:
        raise ValueError('Unknown agents template id')

    def eval_literal(lit: str, p: bool, q: bool, r: bool) -> bool:
        if lit == p_name:
            return p
        if lit == q_name:
            return q
        if lit == r_name:
            return r
        if lit == f'!{p_name}':
            return (not p)
        if lit == f'!{q_name}':
            return (not q)
        if lit == f'!{r_name}':
            return (not r)
        raise ValueError('Unknown literal')

    valid_count = 0
    for _, pv, qv, rv in cases:
        entirely_correct = 0
        partially_correct = 0
        entirely_incorrect = 0
        for L in ['L1', 'L2', 'L3']:
            t_count = sum(1 for spec in comp_specs[L] if eval_literal(spec, pv, qv, rv))
            if t_count == 2:
                entirely_correct += 1
            elif t_count == 1:
                partially_correct += 1
            else:
                entirely_incorrect += 1
        if (entirely_correct == 1) and (partially_correct == 1) and (entirely_incorrect == 1):
            valid_count += 1
            if valid_count > 1:
                return False
    return valid_count == 1

# -----------------------------
# Simple format/consistency guards for direct mode
# -----------------------------
def check_no_space(s: str) -> bool:
    return isinstance(s, str) and (' ' not in s)

def is_AB(s: str) -> bool:
    return s in ('A', 'B')

def is_AB_pair(ans: Tuple[str, str]) -> bool:
    if not (isinstance(ans, tuple) and len(ans) == 2):
        return False
    return (ans[0] in ('A', 'B')) and (ans[1] in ('A', 'B'))

def check_no_space_pair(ans: Tuple[str, str]) -> bool:
    if not (isinstance(ans, tuple) and len(ans) == 2):
        return False
    return (' ' not in ans[0]) and (' ' not in ans[1])

def check_agents_format(lst: List[str], props: List[str]) -> bool:
    # Each element must be of the form: <lit>&<lit>, where lit is var or !var from props
    if not isinstance(lst, list) or len(lst) != 3:
        return False
    allowed_vars = set(props)
    allowed_neg = {f'!{p}' for p in props}
    for s in lst:
        if not isinstance(s, str) or (' ' in s) or ('&' not in s):
            return False
        parts = s.split('&')
        if len(parts) != 2:
            return False
        for lit in parts:
            if (lit not in allowed_vars) and (lit not in allowed_neg):
                return False
    return True

def check_E_conclude_ans(ans: Tuple[str, List[str], List[str], List[str]], status_labels: List[str]) -> bool:
    # ans = (status, EC_list, PC_list, EI_list)
    if not (isinstance(ans, tuple) and len(ans) == 4):
        return False
    status, EC, PC, EI = ans
    if status not in status_labels:
        return False
    for lst in (EC, PC, EI):
        if not isinstance(lst, list):
            return False
        for name in lst:
            if name not in ('L1', 'L2', 'L3'):
                return False
    # disjoint and cover exactly L1,L2,L3 (order irrelevant)
    cover = set(EC) | set(PC) | set(EI)
    if cover != {'L1', 'L2', 'L3'}:
        return False
    if (set(EC) & set(PC)) or (set(EC) & set(EI)) or (set(PC) & set(EI)):
        return False
    return True