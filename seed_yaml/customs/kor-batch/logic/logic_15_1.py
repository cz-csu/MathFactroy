# logic_15_18.py
import random
import time
from typing import List, Dict, Any

# -----------------------------
# Sampling and structure helpers
# -----------------------------
def pick_actions(pool: List[str], n: int) -> List[str]:
    """Pick n unique actions from pool, with coherence pairs:
    - If 'land' is included, ensure 'takeoff' is present.
    - If 'charge' is included, ensure 'return' is present.
    Keep sample size == n by replacement if necessary.
    """
    n = max(2, min(n, len(pool)))
    sample = random.sample(pool, n)
    sset = set(sample)

    def ensure_pair(a: str, b: str):
        nonlocal sample, sset
        if a in sset and b not in sset and b in pool:
            candidates = [x for x in sample if x != a and x != b]
            if candidates:
                rep = random.choice(candidates)
                idx = sample.index(rep)
                sample[idx] = b
            else:
                idx = sample.index(a)
                sample[idx] = b
            sset = set(sample)

    ensure_pair('land', 'takeoff')
    ensure_pair('charge', 'return')
    return sample

def pick_program_kind() -> str:
    """Choose among 'seq', 'choice', 'loop', 'seq_choice' with tuned weights."""
    return random.choices(['seq', 'choice', 'loop', 'seq_choice'], weights=[1, 6, 2, 7], k=1)[0]

def pick_branch_arity(action_num: int) -> int:
    """Prefer 3 branches when action_num >= 4 for depth, otherwise 2 or 3."""
    if action_num >= 4:
        return random.choices([2, 3], weights=[2, 5], k=1)[0]
    if action_num >= 3:
        return random.choices([2, 3], weights=[3, 2], k=1)[0]
    return 2

# -----------------------------
# Program AST builders
# -----------------------------
def _sorted_subsequence(xs: List[str], k: int) -> List[str]:
    """Pick k items keeping original relative order."""
    if k <= 0:
        return []
    k = min(k, len(xs))
    idxs = sorted(random.sample(range(len(xs)), k))
    return [xs[i] for i in idxs]

def _random_partition_nonempty(xs: List[str], parts: int) -> List[List[str]]:
    """Partition list into 'parts' non-empty chunks; order randomized and repaired if needed."""
    if parts <= 1 or len(xs) < parts:
        return [xs[:]] if xs else [[]]
    ys = xs[:]
    random.shuffle(ys)
    split_points = sorted(random.sample(range(1, len(ys)), parts - 1))
    chunks = []
    prev = 0
    for sp in split_points:
        chunks.append(ys[prev:sp])
        prev = sp
    chunks.append(ys[prev:])
    chunks = [c for c in chunks if c]
    if len(chunks) < parts:
        # Fallback: sequential balanced chunks
        base = max(1, len(xs) // parts)
        chunks = []
        start = 0
        for _ in range(parts - 1):
            chunks.append(xs[start:start + base])
            start += base
        chunks.append(xs[start:])
        chunks = [c for c in chunks if c]
    return chunks

def _fix_seq_order(items: List[str], actions: List[str]) -> List[str]:
    """Ensure seq satisfies:
    - if 'land' present, 'takeoff' must exist and index('takeoff') < index('land')
    - if 'charge' present, 'return' must exist and index('return') > index('charge')
    - if both 'takeoff' and 'return' present, ensure 'return' appears after 'takeoff'
    Insert missing partners if they exist in actions.
    """
    # Handle takeoff/land
    if 'land' in items:
        if 'takeoff' not in items and 'takeoff' in actions:
            li = items.index('land')
            items.insert(li, 'takeoff')
        if 'takeoff' in items:
            ti = items.index('takeoff')
            li = items.index('land')
            if ti > li:
                items.pop(ti)
                li = items.index('land')
                items.insert(li, 'takeoff')

    # Handle charge/return
    if 'charge' in items:
        if 'return' not in items and 'return' in actions:
            ci = items.index('charge')
            items.insert(ci + 1, 'return')
        if 'return' in items:
            ci = items.index('charge')
            ri = items.index('return')
            if ri <= ci:
                items.pop(ri)
                ci = items.index('charge')
                items.insert(ci + 1, 'return')

    # Ensure return after takeoff if both exist
    if 'return' in items and 'takeoff' in items:
        ti = items.index('takeoff')
        ri = items.index('return')
        if ri < ti:
            # move 'return' to after 'takeoff' (or after 'charge' if it appears after takeoff)
            items.pop(ri)
            insert_pos = ti + 1
            if 'charge' in items:
                ci = items.index('charge')
                if ci >= ti:
                    insert_pos = ci + 1
            items.insert(insert_pos, 'return')

    return items

def build_program(actions: List[str], kind: str, loop_len: int, branch_arity: int = 2) -> Dict[str, Any]:
    """
    Build AST with validity guarantees for validate_program:
    - seq:   {'kind':'seq','items': subseq length >= 2(尽量>=3)}, with ordering fixes
    - choice:{'kind':'choice','branches': [seq1, seq2, ...]} each branch ends with land/hover,
             each branch包含至少一个非终止动作，必要时覆盖'avoid'；若分支以 land 结尾，则分支内必须出现且先于 land 的 takeoff
    - loop:  {'kind':'loop','base': seq} base excludes 'land'/'takeoff'
    - seq_choice: {'kind':'seq_choice','prefix': seq_no_terminal,'branches': [seq1, seq2,...]}
             prefix 不以 'land'/'hover' 结尾；分支规则同 choice，且若任一分支以 'land' 结尾则在前缀中保证存在且先于分支的 'takeoff'
    Fallbacks: if constraints cannot be satisfied for the chosen kind, fallback to a valid 'seq'.
    """
    if not actions:
        return {'kind': 'seq', 'items': []}

    def build_valid_seq() -> Dict[str, Any]:
        pool = actions[:]
        if 'land' in pool and 'takeoff' not in pool:
            pool = [a for a in pool if a != 'land']
        if 'charge' in pool and 'return' not in pool:
            pool = [a for a in pool if a != 'charge']
        if len(pool) < 2:
            pool = actions[:]
        lower = 3 if len(pool) >= 3 else 2
        k = random.randint(lower, max(lower, len(pool)))
        items = _sorted_subsequence(pool, k)
        items = _fix_seq_order(items, actions)
        if len(items) < 2:
            base = actions[:]
            if len(base) < 2 and 'hover' in actions and 'hover' not in base:
                base = base + ['hover']
            items = _sorted_subsequence(base, min(2, len(base)))
            items = _fix_seq_order(items, actions)
        return {'kind': 'seq', 'items': items}

    def build_choice_branches() -> List[List[str]]:
        """Build choice branches with end terminal, cleaned body, and distinctness."""
        if ('land' not in actions) and ('hover' not in actions):
            return []
        need_avoid = 'avoid' in actions

        arity = max(2, branch_arity)
        branches = _random_partition_nonempty(actions, arity)
        if len(branches) < arity or any(len(b) == 0 for b in branches):
            if len(actions) >= 2:
                sp = random.randint(1, len(actions) - 1)
                branches = [actions[:sp], actions[sp:]]
            else:
                return []

        for i, b in enumerate(branches):
            # ensure non-empty
            if not b:
                b.append(random.choice(actions))

            # ensure branch ends in terminal, choose land first else hover
            terminal = None
            if b[-1] in ('land', 'hover'):
                terminal = b[-1]
            else:
                if 'land' in actions:
                    terminal = 'land'
                elif 'hover' in actions:
                    terminal = 'hover'
                else:
                    return []
                b.append(terminal)

            # clean body to remove any terminal symbols except final terminal
            body = [x for x in b[:-1] if x not in ('land', 'hover')]
            # ensure at least one non-terminal in body
            if len(body) == 0:
                non_term_candidates = [x for x in actions if x not in ('land', 'hover')]
                if non_term_candidates:
                    body = [random.choice(non_term_candidates)]
                else:
                    return []
            b = body + [terminal]

            # if branch ends with land, ensure takeoff exists before land
            if terminal == 'land' and 'takeoff' in actions and 'takeoff' not in b:
                insert_pos = max(0, len(b) - 1)
                b.insert(insert_pos, 'takeoff')

            b = _fix_seq_order(b, actions)
            branches[i] = b

        # ensure 'avoid' coverage if globally present
        if need_avoid and not any('avoid' in b for b in branches):
            if 'avoid' in actions:
                b0 = branches[0]
                insert_pos = max(0, len(b0) - 1)
                if 'avoid' not in b0:
                    b0.insert(insert_pos, 'avoid')
                branches[0] = _fix_seq_order(b0, actions)
            else:
                return []

        # distinctness
        def _branches_distinct_local(brs: List[List[str]]) -> bool:
            seen = set()
            for b in brs:
                t = tuple(b)
                if t in seen:
                    return False
                seen.add(t)
            return True

        tries = 0
        while not _branches_distinct_local(branches) and tries < 5:
            random.shuffle(branches)
            tries += 1
        if not _branches_distinct_local(branches):
            return []

        return branches

    if kind == 'seq':
        return build_valid_seq()

    if kind == 'choice':
        branches = build_choice_branches()
        if not branches:
            return build_valid_seq()
        return {'kind': 'choice', 'branches': branches}

    if kind == 'loop':
        base_pool = [a for a in actions if a not in ('land', 'takeoff')]
        if not base_pool:
            return build_valid_seq()
        base_len = max(2, min(loop_len, len(base_pool)))
        base = _sorted_subsequence(base_pool, base_len)
        if len(base) < 2 and len(base_pool) >= 2:
            base = base_pool[:2]
        return {'kind': 'loop', 'base': base}

    if kind == 'seq_choice':
        # prefix should not end with terminal
        prefix_pool = [a for a in actions if a not in ('land', 'hover')]
        if not prefix_pool:
            return build_valid_seq()
        lower = 2 if len(prefix_pool) >= 2 else 1
        k = random.randint(lower, max(lower, len(prefix_pool)))
        prefix = _sorted_subsequence(prefix_pool, k)
        prefix = _fix_seq_order(prefix, actions)
        if prefix and prefix[-1] in ('land', 'hover'):
            prefix = prefix[:-1]
        if not prefix:
            # ensure non-empty prefix
            non_term_candidates = [x for x in actions if x not in ('land', 'hover')]
            if not non_term_candidates:
                return build_valid_seq()
            prefix = [random.choice(non_term_candidates)]

        branches = build_choice_branches()
        if not branches:
            return build_valid_seq()

        # if any branch ends with 'land', ensure 'takeoff' exists in prefix and precedes branch
        if any(b[-1] == 'land' for b in branches):
            if ('takeoff' in actions) and ('takeoff' not in prefix):
                prefix.insert(0, 'takeoff')
        prefix = _fix_seq_order(prefix, actions)

        return {'kind': 'seq_choice', 'prefix': prefix, 'branches': branches}

    return build_valid_seq()

# -----------------------------
# Symbols and rendering
# -----------------------------
def get_phi_symbol() -> str:
    """Choose a Greek-like symbol for safety property."""
    return random.choice(['φ', 'ψ', 'χ', 'ω'])

def _seq_to_str(items: List[str]) -> str:
    return ';'.join(items)

def program_to_string(program: Dict[str, Any]) -> str:
    """Program string with operators ;, ∪, *, with unambiguous parentheses for loops."""
    kind = program.get('kind', 'seq')
    if kind == 'seq':
        return _seq_to_str(program.get('items', []))
    if kind == 'choice':
        branches = ['{}'.format(_seq_to_str(b)) for b in program.get('branches', [])]
        return '(' + ' ∪ '.join(branches) + ')'
    if kind == 'loop':
        base_list = program.get('base', [])
        base = _seq_to_str(base_list)
        if len(base_list) >= 2:
            return f'({base})*'
        return f'{base}*'
    if kind == 'seq_choice':
        prefix = _seq_to_str(program.get('prefix', []))
        branches = ['{}'.format(_seq_to_str(b)) for b in program.get('branches', [])]
        choice_str = '(' + ' ∪ '.join(branches) + ')'
        if prefix:
            return f'{prefix};{choice_str}'
        return choice_str
    return _seq_to_str(program.get('items', []))

# -----------------------------
# Internal metrics for validation
# -----------------------------
def compute_metrics(program: Dict[str, Any]) -> Dict[str, Any]:
    """Compute simple safety/risk metrics and structural flags."""
    safety_actions = {'avoid', 'hover', 'return', 'charge'}
    risky_actions = {'navigate', 'map', 'track', 'scan', 'takeoff'}
    def score_seq(seq: List[str]) -> Dict[str, int]:
        s = sum(1 for a in seq if a in safety_actions)
        r = sum(1 for a in seq if a in risky_actions)
        return {'s': s, 'r': r}

    kind = program.get('kind', 'seq')
    if kind == 'seq':
        items = program.get('items', [])
        return {'kind': 'seq', 'score': score_seq(items), 'items': items}
    if kind == 'choice':
        branches = program.get('branches', [])
        b_scores = [score_seq(b) for b in branches]
        total_s = sum(bs['s'] for bs in b_scores)
        total_r = sum(bs['r'] for bs in b_scores)
        return {'kind': 'choice', 'score': {'s': total_s, 'r': total_r}, 'branches': branches}
    if kind == 'loop':
        base = program.get('base', [])
        return {'kind': 'loop', 'score': score_seq(base), 'base': base}
    if kind == 'seq_choice':
        prefix = program.get('prefix', [])
        branches = program.get('branches', [])
        b_scores = [score_seq(b) for b in branches]
        total_s = sum(bs['s'] for bs in b_scores) + score_seq(prefix)['s']
        total_r = sum(bs['r'] for bs in b_scores) + score_seq(prefix)['r']
        return {'kind': 'seq_choice', 'score': {'s': total_s, 'r': total_r}, 'prefix': prefix, 'branches': branches}
    return {'kind': kind}

# -----------------------------
# Answer builders
# -----------------------------
def build_minimal_necessity(program: Dict[str, Any], phi: str) -> str:
    """Return the minimal necessity form [[P]φ]] (not necessarily canonical for choice/seq_choice)."""
    P = program_to_string(program)
    return f'[[{P}]{phi}]]'

def _extract_seq_key(part: str, phi: str) -> str:
    """
    Extract the last action sequence inside a part like '[a][b;c]φ' for sorting.
    Uses the substring between the last '[' and the immediately following ']'.
    """
    try:
        rbr = part.rfind(']')
        lbr = part.rfind('[')
        if lbr != -1 and rbr != -1 and lbr < rbr:
            return part[lbr + 1:rbr]
    except Exception:
        pass
    return part

def canonicalize_conjunction(parts: List[str], phi: str) -> List[str]:
    """Sort conjunction parts by their internal action sequence lexicographically (ASCII on lowercase)."""
    return sorted(parts, key=lambda p: _extract_seq_key(p, phi))

def build_expanded_necessity(program: Dict[str, Any], phi: str) -> str:
    """
    Expand using modal axioms:
    - [α;β]φ ≡ [α][β]φ
    - [α ∪ β]φ ≡ [α]φ ∧ [β]φ (n-ary conjunction, sorted lexicographically by internal action sequences)
    - [α*]φ ≡ φ ∧ [α][α*]φ
    - 分配律 [α;(β ∪ γ)]φ ≡ [α][β]φ ∧ [α][γ]φ
    Return wrapped [[...]] with canonical ordering for conjunctions.
    """
    kind = program.get('kind', 'seq')
    if kind == 'seq':
        items = program.get('items', [])
        chain = ''.join(f'[{a}]' for a in items) + phi
        return f'[[{chain}]]'
    if kind == 'choice':
        branches = program.get('branches', [])
        parts = [f'[{_seq_to_str(b)}]{phi}' for b in branches]
        parts = canonicalize_conjunction(parts, phi)
        inside = ' ∧ '.join(parts)
        return f'[[{inside}]]'
    if kind == 'loop':
        base_list = program.get('base', [])
        base = _seq_to_str(base_list)
        star_part = f'({base})*' if len(base_list) >= 2 else f'{base}*'
        expanded = f'{phi} ∧ [{base}][{star_part}]{phi}'
        return f'[[{expanded}]]'
    if kind == 'seq_choice':
        prefix = program.get('prefix', [])
        branches = program.get('branches', [])
        prefix_chain = ''.join(f'[{a}]' for a in prefix)
        parts = [f'{prefix_chain}[{_seq_to_str(b)}]{phi}' for b in branches]
        parts = canonicalize_conjunction(parts, phi)
        inside = ' ∧ '.join(parts)
        return f'[[{inside}]]'
    items = program.get('items', [])
    chain = ''.join(f'[{a}]' for a in items) + phi
    return f'[[{chain}]]'

def expanded_term_count(program: Dict[str, Any], phi: str) -> int:
    """
    Count the number of conjunction parts inside the expanded necessity:
    - seq:            1
    - choice:         len(branches)
    - loop:           2   (φ and [α][α*]φ)
    - seq_choice:     len(branches)
    """
    kind = program.get('kind', 'seq')
    if kind == 'seq':
        return 1
    if kind == 'choice':
        return max(1, len(program.get('branches', [])))
    if kind == 'loop':
        return 2
    if kind == 'seq_choice':
        return max(1, len(program.get('branches', [])))
    return 1

# -----------------------------
# Validation and uniqueness
# -----------------------------
def _branches_distinct(branches: List[List[str]]) -> bool:
    """Check branches are not identical action sequences."""
    seen = set()
    for b in branches:
        s = tuple(b)
        if s in seen:
            return False
        seen.add(s)
    return True

def _balanced_parens(s: str) -> bool:
    bal = 0
    for ch in s:
        if ch == '(':
            bal += 1
        elif ch == ')':
            bal -= 1
            if bal < 0:
                return False
    return bal == 0

def _balanced_brackets(s: str) -> bool:
    bal = 0
    for ch in s:
        if ch == '[':
            bal += 1
        elif ch == ']':
            bal -= 1
            if bal < 0:
                return False
    return bal == 0

def validate_program(program: Dict[str, Any]) -> bool:
    """
    Ensure program AST is non-degenerate and consistent:
    - seq:
        * length >= 2
        * if 'land' present, 'takeoff' must exist and index('takeoff') < index('land')
        * if 'charge' present, 'return' must appear after 'charge'
        * if both 'takeoff' and 'return' present, index('return') > index('takeoff')
    - choice:
        * >= 2 non-empty distinct branches
        * each branch must end with 'land' or 'hover'
        * each branch has at least one non-terminal action before terminal
        * if branch ends with 'land': it must contain 'takeoff' and index('takeoff') < index('land')
        * if both 'takeoff' and 'return' present in a branch, index('return') > index('takeoff')
    - loop:
        * base length >= 2
        * 'land' and 'takeoff' not allowed in loop base
    - seq_choice:
        * non-empty prefix, does not end with 'land' or 'hover'
        * branches satisfy choice rules
        * if any branch ends with 'land' then 'takeoff' must exist in prefix and precede branches
        * if both 'takeoff' and 'return' present in prefix, index('return') > index('takeoff')
    """
    kind = program.get('kind', 'seq')
    m = compute_metrics(program)

    if kind == 'seq':
        items = m.get('items', [])
        if len(items) < 2:
            return False
        if 'land' in items:
            if 'takeoff' not in items:
                return False
            if items.index('takeoff') > items.index('land'):
                return False
        if 'charge' in items:
            idx_c = items.index('charge')
            if 'return' not in items or items.index('return') <= idx_c:
                return False
        if 'return' in items and 'takeoff' in items and items.index('return') < items.index('takeoff'):
            return False
        return True

    if kind == 'choice':
        branches = m.get('branches', [])
        if len(branches) < 2:
            return False
        if any(len(b) == 0 for b in branches):
            return False
        if not _branches_distinct(branches):
            return False
        if any(b[-1] not in ('land', 'hover') for b in branches):
            return False
        for b in branches:
            body = b[:-1]
            if not any(x not in ('land', 'hover') for x in body):
                return False
            # land implies takeoff before it
            if b[-1] == 'land':
                if 'takeoff' not in b:
                    return False
                if b.index('takeoff') > b.index('land'):
                    return False
            # return cannot precede takeoff if both exist
            if 'return' in b and 'takeoff' in b and b.index('return') < b.index('takeoff'):
                return False
        return True

    if kind == 'loop':
        base = m.get('base', [])
        if len(base) < 2:
            return False
        if 'land' in base or 'takeoff' in base:
            return False
        return True

    if kind == 'seq_choice':
        prefix = program.get('prefix', [])
        branches = program.get('branches', [])
        if not prefix:
            return False
        if prefix[-1] in ('land', 'hover'):
            return False
        # return cannot precede takeoff in prefix if both exist
        if 'return' in prefix and 'takeoff' in prefix and prefix.index('return') < prefix.index('takeoff'):
            return False
        # validate branches as choice
        if len(branches) < 2:
            return False
        if any(len(b) == 0 for b in branches):
            return False
        if not _branches_distinct(branches):
            return False
        if any(b[-1] not in ('land', 'hover') for b in branches):
            return False
        for b in branches:
            body = b[:-1]
            if not any(x not in ('land', 'hover') for x in body):
                return False
            if b[-1] == 'land':
                if 'takeoff' not in b:
                    return False
                if b.index('takeoff') > b.index('land'):
                    return False
            if 'return' in b and 'takeoff' in b and b.index('return') < b.index('takeoff'):
                return False
        # if any branch ends with land then takeoff must be in prefix
        if any(b[-1] == 'land' for b in branches):
            if 'takeoff' not in prefix:
                return False
        return True

    return False

def is_canonical(ans: str) -> bool:
    """
    Canonical checks for the fully expanded necessity string:
    - Must be string and start with [[ and end with ]]
    - No residual '∪' allowed (must be fully expanded)
    - If '∧' appears, it must be ' ∧ ' with single spaces around
    - No consecutive double spaces; spaces only permitted around ' ∧ '
    - Parentheses '()' and brackets '[]' must be balanced inside the outer [[...]]
    """
    if not isinstance(ans, str):
        return False
    if not (ans.startswith('[[') and ans.endswith(']]')):
        return False
    inside = ans[2:-2]
    # fully expanded => no union symbol
    if '∪' in inside:
        return False
    # spacing for conjunction
    if '∧' in inside and ' ∧ ' not in inside:
        return False
    # disallow consecutive spaces
    if '  ' in inside:
        return False
    # disallow spaces except around ' ∧ '
    allowed_positions = set()
    idx = inside.find(' ∧ ')
    while idx != -1:
        allowed_positions.update([idx, idx + 2])  # the spaces around ∧
        idx = inside.find(' ∧ ', idx + 1)
    for i, ch in enumerate(inside):
        if ch == ' ' and i not in allowed_positions:
            return False
    # parentheses and brackets balance check
    if not _balanced_parens(inside):
        return False
    if not _balanced_brackets(inside):
        return False
    return True

def unique_answers_ok(program: Dict[str, Any], phi: str, timeout_sec: float = 180.0) -> bool:
    """
    Verify uniqueness of the expanded necessity under canonicalization:
    - Minimal necessity ensures wrapper [[...]] correctness.
    - Expanded necessity must be canonical (no ∪, strict spacing, parentheses/brackets balance).
    - For choice/seq_choice, all permutations of branches yield the same canonical expanded string.
    """
    start = time.time()
    min_str = build_minimal_necessity(program, phi)
    if not (isinstance(min_str, str) and min_str.startswith('[[') and min_str.endswith(']]')):
        return False

    exp_str = build_expanded_necessity(program, phi)
    if not is_canonical(exp_str):
        return False

    kind = program.get('kind', 'seq')
    if kind not in ('choice', 'seq_choice'):
        return True

    # For choice and seq_choice, test permutations of branches map to the same canonical expansion
    branches = program.get('branches', [])
    import itertools
    idxs = list(range(len(branches)))
    seen = set()
    for perm in itertools.permutations(idxs):
        if time.time() - start > timeout_sec:
            return False
        if kind == 'choice':
            parts = [f'[{_seq_to_str(branches[i])}]{phi}' for i in perm]
        else:  # seq_choice
            prefix = program.get('prefix', [])
            prefix_chain = ''.join(f'[{a}]' for a in prefix)
            parts = [f'{prefix_chain}[{_seq_to_str(branches[i])}]{phi}' for i in perm]
        parts = canonicalize_conjunction(parts, phi)
        inside = ' ∧ '.join(parts)
        s = f'[[{inside}]]'
        seen.add(s)
    return len(seen) == 1

# -----------------------------
# Text rendering and examples
# -----------------------------
def program_to_text(program: Dict[str, Any]) -> str:
    """
    Human-readable Chinese description:
    - seq: 序列执行 或 顺序依次执行：a;b;c
    - choice: 存在并列分支，逐分支列出
    - loop: 循环零次或多次执行 或 可重复若干次：基序列 a;b
    - seq_choice: 先顺序执行前缀，随后在分支中进行选择
    """
    kind = program.get('kind', 'seq')
    if kind == 'seq':
        items = program.get('items', [])
        style = random.choice(['序列执行', '顺序依次执行'])
        return f'{style}：{_seq_to_str(items)}'
    if kind == 'choice':
        branches = program.get('branches', [])
        head = '存在并列分支'
        parts = []
        for i, b in enumerate(branches, 1):
            parts.append(f'分支{i} {_seq_to_str(b)}')
        return f'{head}：' + '，'.join(parts)
    if kind == 'loop':
        base = _seq_to_str(program.get('base', []))
        head = random.choice(['循环零次或多次执行', '可重复若干次'])
        return f'{head}：基序列 {base}'
    if kind == 'seq_choice':
        prefix = _seq_to_str(program.get('prefix', []))
        branches = program.get('branches', [])
        head = '先顺序执行前缀，随后在分支中进行选择'
        parts = []
        for i, b in enumerate(branches, 1):
            parts.append(f'分支{i} {_seq_to_str(b)}')
        return f'{head}：前缀 {prefix}；' + '，'.join(parts)
    items = program.get('items', [])
    return f'序列执行：{_seq_to_str(items)}'

def format_example(actions: List[str]) -> str:
    """Build a simple minimal necessity example in [[...]] format using first two actions if available."""
    if not actions:
        return '[[φ]]'
    if len(actions) == 1:
        return f'[[[{actions[0]}]φ]]'
    return f'[[[{actions[0]}][{actions[1]}]φ]]'

def format_action_list(actions: List[str]) -> str:
    """Format action list text without using built-in in YAML formula."""
    return '、'.join(actions)

def expanded_example(phi: str) -> str:
    """Return a canonical expanded necessity example with current phi. 示例仅展示格式，与本题结构无关。"""
    templates = [
        f'[[[a]{phi} ∧ [b]{phi}]]',
        f'[[[a][b]{phi} ∧ [a][c]{phi}]]',
        f'[[{phi} ∧ [a;b][(a;b)*]{phi}]]'
    ]
    return random.choice(templates)

def format_count_example(phi: str) -> str:
    """Return a count example text for guidance."""
    return f'示例：[[[a]{phi} ∧ [b]{phi} ∧ [c]{phi}]] 的并列项个数为 3'