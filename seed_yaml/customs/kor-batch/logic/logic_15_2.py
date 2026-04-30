# logic_15_19.py
# Custom operator functions to generate and validate a modal dynamic logic pipeline puzzle
# Forward generation with randomized internal rules, goal schema, notation style.
# Ensures unique minimal subsequence via enumeration in direct calculation mode.
# Expanded with: blocking states, action costs, start states, and budget constraints.
# Revised to avoid trivial single-step solutions and to remove user-facing uniqueness hints.
# Debugged: avoid start-state permanent blocking, avoid earlier-blocks for goal producers, strengthen budget selection.

import random
from typing import List, Dict, Set, Tuple, Any
from itertools import combinations

# ---------- Name pools ----------
_ACTION_NAME_POOL = [
    'authenticate', 'authorize', 'access', 'verify', 'encrypt', 'audit',
    'log', 'sign', 'handover', 'validate', 'bind', 'check', 'issue',
    'open', 'prepare', 'confirm', 'sync', 'attach', 'compile', 'seal'
]
_STATE_NAME_POOL = [
    'id_verified', 'role_bound', 'policy_checked', 'session_open', 'token_signed',
    'audit_ready', 'encryption_ready', 'handover_done', 'validation_passed',
    'authorization_granted', 'logging_enabled', 'sync_complete', 'channel_secure',
    'preparation_finished', 'signature_confirmed'
]
_CONDITION_NAME_POOL = [
    'ok', 'granted', 'ready', 'accepted', 'safe', 'unlocked',
    'available', 'permitted', 'confirmed'
]

# ---------- Generators ----------
def gen_actions_pool(n: int) -> List[str]:
    if not isinstance(n, int) or n < 4:
        raise ValueError('action_pool_size must be an integer >= 4')
    k = min(n, len(_ACTION_NAME_POOL))
    return random.sample(_ACTION_NAME_POOL, k)

def gen_states_pool(n: int) -> List[str]:
    if not isinstance(n, int) or n < 5:
        raise ValueError('state_pool_size must be an integer >= 5')
    k = min(n, len(_STATE_NAME_POOL))
    return random.sample(_STATE_NAME_POOL, k)

def gen_condition_name() -> str:
    return random.choice(_CONDITION_NAME_POOL)

def gen_goal_schema(states_pool: List[str], goal_size: int) -> Dict[str, Any]:
    """
    Randomly choose a goal schema:
    - mode 'all': require all selected states
    - mode 'threshold': require at least k of selected states (2 <= k <= goal_size)
    Returns dict: {'mode': str, 'states': List[str], 'k': int or None}
    """
    if not isinstance(goal_size, int) or goal_size < 2:
        raise ValueError('goal_size must be an integer >= 2')
    if goal_size > len(states_pool):
        raise ValueError('goal_size cannot exceed number of states')
    chosen = random.sample(states_pool, goal_size)
    mode = random.choice(['all', 'threshold'])
    k = None
    if mode == 'threshold':
        k = random.randint(2, goal_size)
    return {'mode': mode, 'states': chosen, 'k': k}

def _assign_unique_producers(actions: List[str], states: List[str]) -> Dict[str, str]:
    """
    Assign exactly one producer action for each state.
    Returns dict: state -> producer_action
    """
    if len(actions) < 3:
        raise ValueError('Need at least 3 actions to form meaningful rules')
    producers = {}
    shuffled_actions = actions[:]
    random.shuffle(shuffled_actions)
    for i, st in enumerate(states):
        a = shuffled_actions[i % len(shuffled_actions)]
        producers[st] = a
    return producers

def gen_rules(actions_pool: List[str],
              states_pool: List[str],
              goal_requirements: List[str],
              complexity_level: int) -> Dict[str, Dict[str, Any]]:
    """
    Generate requires/ensures/blocks/cost for each action with acyclic prerequisites and
    unique producers per state. Ensures the goal states can be produced.
    Enforces: any action that produces a goal state has at least one prerequisite
    produced by an earlier action (to avoid trivial single-step solutions).
    Blocks assignment debugged to avoid permanent earlier-blocks for goal producers.
    Returns: rules[action] = {'requires': [...], 'ensures': [...], 'blocks': [...], 'cost': int}
    """
    if complexity_level not in (2, 3):
        raise ValueError('complexity_level must be 2 or 3')

    producers = _assign_unique_producers(actions_pool, states_pool)

    # Define a topological order on actions to prevent prerequisite cycles
    topo_actions = actions_pool[:]
    random.shuffle(topo_actions)

    # Ensure goal producers are not the very first in the topo order
    goal_producers = set()
    for st, pa in producers.items():
        if st in goal_requirements:
            goal_producers.add(pa)
    if topo_actions and topo_actions[0] in goal_producers and len(topo_actions) > 1:
        # swap first with a later non-goal-producer if possible
        for i in range(1, len(topo_actions)):
            if topo_actions[i] not in goal_producers:
                topo_actions[0], topo_actions[i] = topo_actions[i], topo_actions[0]
                break
        else:
            topo_actions = topo_actions[1:] + topo_actions[:1]

    index_of = {a: i for i, a in enumerate(topo_actions)}

    # Base dict
    rules: Dict[str, Dict[str, Any]] = {
        a: {'requires': [], 'ensures': [], 'blocks': [], 'cost': 1} for a in actions_pool
    }

    # Every state is ensured by its unique producer
    for st, prod_a in producers.items():
        rules[prod_a]['ensures'].append(st)

    # Optional extra ensures
    extras_candidates = [st for st in states_pool if st not in goal_requirements]
    for a in actions_pool:
        add_cnt = random.randint(0, 1)
        extra_states = random.sample(extras_candidates, min(add_cnt, len(extras_candidates))) if extras_candidates else []
        for st in extra_states:
            if st not in rules[a]['ensures']:
                rules[a]['ensures'].append(st)

    # Requires based on complexity level; only states ensured by earlier actions serve as requires
    for a in actions_pool:
        earlier_states = [st for st, pa in producers.items() if index_of[pa] < index_of[a]]
        rcnt = random.randint(0, complexity_level)  # 0..complexity_level prerequisites
        reqs = random.sample(earlier_states, min(rcnt, len(earlier_states)))
        # Enforce at least one require for goal producers (if possible)
        if (any(st in goal_requirements for st in rules[a]['ensures'])) and not reqs and earlier_states:
            reqs = [random.choice(earlier_states)]
        rules[a]['requires'] = list(dict.fromkeys(reqs))

    # Build producer map for states
    prod_of: Dict[str, str] = {}
    for st in set(sum([v['ensures'] for v in rules.values()], [])):
        for a, spec in rules.items():
            if st in spec['ensures']:
                prod_of[st] = a
                break

    # Blocking states: choose a small portion of actions to be blocked by some states (not too restrictive)
    candidate_block_states = list(set(sum([v['ensures'] for v in rules.values()], [])))
    random.shuffle(candidate_block_states)
    for a in actions_pool:
        # Reduce blocking probability for goal producers
        is_goal_prod = any(st in goal_requirements for st in rules[a]['ensures'])
        prob = 0.3 if is_goal_prod else 0.5
        if random.random() < prob and candidate_block_states:
            bcnt = random.randint(0, 1)
            # Only allow blocks by states produced at or after action 'a' (avoid earlier permanent blocks)
            allowed_blocks = [b for b in candidate_block_states
                              if (b not in rules[a]['requires'])
                              and (prod_of.get(b) is None or index_of[prod_of[b]] >= index_of[a])]
            if allowed_blocks:
                blks = random.sample(allowed_blocks, min(bcnt, len(allowed_blocks)))
                rules[a]['blocks'] = list(dict.fromkeys(blks))
            else:
                rules[a]['blocks'] = []

    # Costs: 1..3 with a bias to diversify; slight bonus for goal producers to reduce ties
    for a in actions_pool:
        base = random.choice([1, 2, 2, 3])  # slight skew to 2
        bonus = 1 if any(st in goal_requirements for st in rules[a]['ensures']) and random.random() < 0.5 else 0
        rules[a]['cost'] = min(4, base + bonus)

    return rules

def gen_pipeline_seq(actions_pool: List[str],
                     pipeline_len: int,
                     rules: Dict[str, Dict[str, Any]],
                     goal_requirements: List[str]) -> List[str]:
    """
    Generate an ordered pipeline of length pipeline_len. Include all
    producers of goal states and place prerequisite producers before dependent actions.
    """
    if not isinstance(pipeline_len, int) or pipeline_len < 3:
        raise ValueError('pipeline_len must be an integer >= 3')
    if pipeline_len > len(actions_pool):
        pipeline_len = len(actions_pool)

    # Identify required producer actions for goal requirements
    producers = {st: None for st in goal_requirements}
    for a, spec in rules.items():
        for st in spec['ensures']:
            if st in producers and producers[st] is None:
                producers[st] = a
    if any(v is None for v in producers.values()):
        raise ValueError('Goal requirements not producible under rules')

    required_actions = set(producers.values())

    # Build dependency graph on actions via state prerequisites
    edges: Set[Tuple[str, str]] = set()  # (B -> A)
    prod_of: Dict[str, str] = {}
    for st in set(sum([v['ensures'] for v in rules.values()], [])):
        for a, spec in rules.items():
            if st in spec['ensures']:
                prod_of[st] = a
                break
    for a, spec in rules.items():
        for st in spec['requires']:
            b = prod_of.get(st)
            if b and b != a:
                edges.add((b, a))

    # Kahn-like ordering, prefer required actions first
    indeg = {a: 0 for a in actions_pool}
    adj: Dict[str, List[str]] = {a: [] for a in actions_pool}
    for u, v in edges:
        adj[u].append(v)
        indeg[v] += 1
    q_req = [a for a in actions_pool if indeg[a] == 0 and a in required_actions]
    q_other = [a for a in actions_pool if indeg[a] == 0 and a not in required_actions]
    random.shuffle(q_req); random.shuffle(q_other)
    topo = []
    while q_req or q_other:
        a = q_req.pop() if q_req else q_other.pop()
        topo.append(a)
        for v in adj[a]:
            indeg[v] -= 1
            if indeg[v] == 0:
                if v in required_actions:
                    q_req.append(v)
                else:
                    q_other.append(v)
    for a in actions_pool:
        if a not in topo:
            topo.append(a)

    pipeline = topo[:]
    if len(pipeline) > pipeline_len:
        keep = [a for a in pipeline if a in required_actions]
        rest = [a for a in pipeline if a not in required_actions]
        slots = max(pipeline_len - len(keep), 0)
        fill = rest[:slots]
        pipeline = keep + fill
    if len(pipeline) < pipeline_len:
        extras = [a for a in actions_pool if a not in pipeline]
        random.shuffle(extras)
        pipeline.extend(extras[:(pipeline_len - len(pipeline))])
    topo_index = {a: i for i, a in enumerate(topo)}
    pipeline.sort(key=lambda x: topo_index.get(x, len(topo)))
    return pipeline[:pipeline_len]

# ---------- Start states & budget ----------
def choose_start_states(states_pool: List[str],
                        rules: Dict[str, Dict[str, Any]],
                        goal_schema: Dict[str, Any]) -> List[str]:
    """
    Pick a small set of initial states that are already true.
    To avoid trivialization, exclude any goal-related states and keep size <= 2.
    Debug: also exclude any state that would block a goal producer (permanent blocking).
    """
    goal_set = set(goal_schema.get('states', []))
    # collect all ensured states
    all_ens = set()
    for a in rules:
        all_ens.update(rules[a]['ensures'])
    # compute goal producers
    goal_producers = set()
    for a, spec in rules.items():
        if any(st in goal_set for st in spec['ensures']):
            goal_producers.add(a)
    # states that block any goal producer
    block_goal_states = set()
    for a in goal_producers:
        block_goal_states.update(rules[a].get('blocks', []))
    # candidate start states: ensured states excluding goal states and excluding those blocking goal producers
    candidates = list(((set(states_pool) & all_ens) - goal_set) - block_goal_states)
    random.shuffle(candidates)
    k = random.choice([0, 1, 2])
    return candidates[:min(k, len(candidates))]

def _simulate(states_start: Set[str],
              subseq: List[str],
              rules: Dict[str, Dict[str, Any]]) -> Set[str]:
    """
    Deterministic, monotonic execution:
    - If requires are met and no blocked state present, execute and add ensures.
    - Otherwise, action is a no-op.
    """
    states = set(states_start)
    for a in subseq:
        req = set(rules[a]['requires'])
        blks = set(rules[a].get('blocks', []))
        if blks and states.intersection(blks):
            continue
        if req.issubset(states):
            for st in rules[a]['ensures']:
                states.add(st)
    return states

def _goal_satisfied(achieved: Set[str], goal_schema: Dict[str, Any]) -> bool:
    mode = goal_schema.get('mode')
    targets = set(goal_schema.get('states', []))
    if not targets:
        return False
    if mode == 'all':
        return targets.issubset(achieved)
    elif mode == 'threshold':
        k = int(goal_schema.get('k') or 0)
        return len(achieved.intersection(targets)) >= k
    else:
        return False

def _enumerate_minimal_subseq_with_budget(pipeline_seq: List[str],
                                          rules: Dict[str, Dict[str, Any]],
                                          goal_schema: Dict[str, Any],
                                          start_states: List[str],
                                          budget: int) -> List[List[str]]:
    """
    Enumerate minimal-length subsequences satisfying goal and cost<=budget under blocking rules.
    """
    n = len(pipeline_seq)
    solutions: List[List[str]] = []
    start = set(start_states or [])
    for L in range(1, n + 1):
        candidates: List[List[str]] = []
        for idxs in combinations(range(n), L):
            subseq = [pipeline_seq[i] for i in idxs]
            total_cost = sum(rules[a]['cost'] for a in subseq)
            if total_cost > budget:
                continue
            final_states = _simulate(start, subseq, rules)
            if _goal_satisfied(final_states, goal_schema):
                candidates.append(subseq)
        if candidates:
            solutions = candidates
            break
    return solutions

def choose_budget(pipeline_seq: List[str],
                  rules: Dict[str, Dict[str, Any]],
                  goal_schema: Dict[str, Any],
                  start_states: List[str]) -> int:
    """
    Choose a budget to promote uniqueness of minimal sequence.
    Strategy (debugged for feasibility):
      - Find all minimal-length solutions (ignoring budget), compute their costs.
      - Try budgets from min_cost to min_cost+3 looking for exactly one feasible minimal solution.
      - If none yields uniqueness, choose the smallest budget that yields at least one feasible minimal solution.
      - If still none (rare), return the full pipeline total cost as a fallback.
    """
    n = len(pipeline_seq)
    start = set(start_states or [])
    # enumerate minimal length ignoring budget
    all_min_solutions: List[List[str]] = []
    for L in range(1, n + 1):
        cand = []
        for idxs in combinations(range(n), L):
            subseq = [pipeline_seq[i] for i in idxs]
            final_states = _simulate(start, subseq, rules)
            if _goal_satisfied(final_states, goal_schema):
                cand.append(subseq)
        if cand:
            all_min_solutions = cand
            break

    # No minimal solution at all -> fallback large budget; downstream will reject by ans_assertion
    if not all_min_solutions:
        return max(1, sum(rules[a]['cost'] for a in pipeline_seq))

    costs = [sum(rules[a]['cost'] for a in sol) for sol in all_min_solutions]
    min_cost = min(costs)

    # First try for uniqueness in a small window
    for b in range(min_cost, min_cost + 4):
        sols = _enumerate_minimal_subseq_with_budget(pipeline_seq, rules, goal_schema, start_states, b)
        if len(sols) == 1:
            return b

    # Then ensure feasibility: pick the smallest budget that yields at least one minimal solution
    pipeline_full_cost = sum(rules[a]['cost'] for a in pipeline_seq)
    for b in range(min_cost, pipeline_full_cost + 1):
        sols = _enumerate_minimal_subseq_with_budget(pipeline_seq, rules, goal_schema, start_states, b)
        if len(sols) >= 1:
            return b

    # Ultimate fallback (extremely rare)
    return pipeline_full_cost

# ---------- Notation style ----------
def choose_notation_style() -> Dict[str, Any]:
    """
    Choose bracket style and action separator:
    - box style: [[ seq ] cond ]
    - diamond style: << seq > cond >
    Also choose a readable separator for actions.
    """
    style = random.choice(['box', 'diamond'])
    if style == 'box':
        open2, inner, outer = '[[', ']', ']'
    else:
        open2, inner, outer = '<<', '>', '>'
    seps = [
        ('; ', '分号'),
        (', ', '逗号'),
        (' -> ', '箭头'),
        (' 、', '顿号'),
        (' 然后 ', '中文连接词然后'),
        (' 接着 ', '中文连接词接着')
    ]
    sep, sep_name = random.choice(seps)
    return {'kind': style, 'open2': open2, 'inner': inner, 'outer': outer, 'sep': sep, 'sep_name': sep_name}

# ---------- Answer and validation ----------
def compute_minimal_expression(pipeline_seq: List[str],
                               rules: Dict[str, Dict[str, Any]],
                               goal_schema: Dict[str, Any],
                               condition_name: str,
                               notation_style: Dict[str, Any],
                               start_states: List[str],
                               budget: int) -> str:
    """
    Enumerate minimal subsequences satisfying goal with budget and blocking, pick canonical one by lexicographic indices,
    and render with the chosen notation style:
    [[a1; a2] cond]   or   <<a1, a2> cond>
    """
    sols = _enumerate_minimal_subseq_with_budget(pipeline_seq, rules, goal_schema, start_states, budget)
    if not sols:
        raise ValueError('No feasible subsequence under budget; regenerate.')
    # Canonical: choose the one with smallest index tuple in the pipeline
    index = {a: i for i, a in enumerate(pipeline_seq)}
    sols_sorted = sorted(sols, key=lambda sub: [index[x] for x in sub])
    best = sols_sorted[0]
    seq = notation_style.get('sep', '; ').join(best)
    open2 = notation_style.get('open2', '[[')
    inner = notation_style.get('inner', ']')
    outer = notation_style.get('outer', ']')
    cond = str(condition_name).strip()
    return f'{open2}{seq}{inner} {cond}{outer}'

def check_unique_solution(pipeline_seq: List[str],
                          rules: Dict[str, Dict[str, Any]],
                          goal_schema: Dict[str, Any],
                          start_states: List[str],
                          budget: int) -> bool:
    """
    Return True iff there exists exactly one minimal-length subsequence that satisfies the goal under budget.
    """
    sols = _enumerate_minimal_subseq_with_budget(pipeline_seq, rules, goal_schema, start_states, budget)
    if not sols:
        return False
    return len(sols) == 1

# ---------- Formatting helpers ----------
def format_actions_text(pipeline_seq: List[str], notation_style: Dict[str, Any]) -> str:
    connectors = [
        ' -> ', ' → ', ' - ', ' — ', ' · ', ' ⟶ ', ' 接着 ', ' 然后 ', ' 依次 '
    ]
    conn = random.choice(connectors)
    return conn.join(pipeline_seq)

def _fmt_list(xs: List[str]) -> str:
    return '、'.join(xs)

def format_rules_text(actions: List[str],
                      rules: Dict[str, Dict[str, Any]]) -> str:
    """
    Render constraints only for the provided actions list (typically the pipeline),
    in the same order as they appear in the list. Use natural language for empty lists.
    """
    lines = []
    for a in actions:
        req_list = rules[a]['requires']
        ens_list = rules[a]['ensures']
        blk_list = rules[a].get('blocks', [])
        c = rules[a]['cost']

        if req_list:
            req_seg = '前置需求：' + _fmt_list(req_list)
        else:
            req_seg = '无前置需求'

        if blk_list:
            blk_seg = '被以下状态阻断：' + _fmt_list(blk_list)
        else:
            blk_seg = '无阻断状态'

        if ens_list:
            ens_seg = '执行后新增状态：' + _fmt_list(ens_list)
        else:
            ens_seg = '执行后新增状态为无'

        line = f'- {a} ：{req_seg}；{blk_seg}；{ens_seg}；成本 {c}'
        lines.append(line)
    return '\n'.join(lines)

def format_goal_text(condition_name: str, goal_schema: Dict[str, Any]) -> str:
    mode = goal_schema.get('mode')
    sts = goal_schema.get('states', [])
    sts_str = '、'.join(sts) if sts else '无'
    if mode == 'all':
        rule = f'条件 {condition_name} 为真当且仅当以下所有状态均已达成：{sts_str}'
    elif mode == 'threshold':
        k = int(goal_schema.get('k') or 0)
        rule = f'条件 {condition_name} 为真当且仅当以下状态中至少 {k} 个已达成：{sts_str}'
    else:
        rule = f'条件 {condition_name} 的判定包含若干状态约束：{sts_str}'
    return rule + '。动作不会移除已达成状态。'

def format_notation_text(notation_style: Dict[str, Any], condition_name: str) -> str:
    open2 = notation_style.get('open2', '[[')
    inner = notation_style.get('inner', ']')
    outer = notation_style.get('outer', ']')
    sep = notation_style.get('sep', '; ')
    sep_name = notation_style.get('sep_name', '分隔符')
    note = (
        f'答案表达式格式为 {open2}动作1{sep}动作2{inner} 条件名{outer} ，其中开括号为 {open2} ，外层闭括号为 {outer} ，序列内部闭合符为 {inner} ，动作之间用 {sep_name} 连接。'
        f'动作名称必须与题干管线中的动作名称完全一致。题目条件名为 {condition_name}。'
    )
    return note

def example_format(notation_style: Dict[str, Any]) -> str:
    # small deterministic example using a,b,c and condition z
    open2 = notation_style.get('open2', '[[')
    inner = notation_style.get('inner', ']')
    outer = notation_style.get('outer', ']')
    sep = notation_style.get('sep', '; ')
    return f'{open2}a{sep}b{sep}c{inner} z{outer}'

def format_start_text(start_states: List[str]) -> str:
    if not start_states:
        return '初始已达成状态为空集'
    return '初始已达成状态为：' + '、'.join(start_states)

def format_budget_text(budget: int) -> str:
    return f'本题设置动作成本预算为 {budget} ，你选择的动作子序列的总成本不得超过该预算。'