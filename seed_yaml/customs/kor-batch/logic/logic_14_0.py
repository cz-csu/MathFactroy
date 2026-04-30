# File: logic_14_0.py
# 场景生成与答题逻辑（增强版：加入命题蕴含与专家条件，内置唯一性与非平庸校验）

import random
import math
from typing import List, Dict, Tuple, Set, Optional

# -------------- 基础工具 --------------

NAME_POOL = [
    'Alice','Bob','Carol','Dave','Eve','Frank','Grace','Heidi','Ivan','Judy',
    'Mallory','Niaj','Olivia','Peggy','Sybil','Trent','Victor','Walter','Yvonne','Zara'
]
PROP_POOL = ['p','q','r','s','t']

def _format_list(items: List[str]) -> str:
    if not items:
        return '[[empty]]'
    unique_sorted = sorted(set(items))
    return '[[{}]]'.format(';'.join(unique_sorted))

# -------------- 闭包计算（支持规则参数、专家与蕴含） --------------

def _compute_social_closure(scn: Dict) -> Dict[str, Set[str]]:
    """
    先按社交图传播每个命题的坚信者集合，弱识别受专家条件约束。
    scn keys 见 gen_scenario 的返回。
    返回：per-prop 的 set(agent)
    """
    agents = scn['agents']
    props = scn['propositions']
    edges = scn['edges']  # (u,v,'strong'|'weak')
    init = scn['initial_beliefs']  # prop -> set(agents)
    rule = scn.get('rule', {})
    strong_depth = rule.get('strong_depth', None)
    weak_step_limit = rule.get('weak_step_limit', 0)
    expertise: Dict[str, Set[str]] = scn.get('expertise', {})  # prop -> set(agents)

    # 构建邻接表，保留强弱标签
    adj: Dict[str, List[Tuple[str,str]]] = {a: [] for a in agents}
    for a, b, st in edges:
        if a != b:
            adj[a].append((b, st))

    closure: Dict[str, Set[str]] = {p: set(init.get(p, set())) for p in props}

    # BFS：状态携带是否允许继续转发 relay_ok 以及剩余强深度
    for p in props:
        start = list(closure[p])
        seen: Set[str] = set(closure[p])
        # 强深度：None 视为很大数
        INF = 10 ** 9
        init_strong_rem = INF if strong_depth is None else max(0, int(strong_depth))
        # 队列元素：(node, strong_remain, relay_ok)
        queue: List[Tuple[str, int, bool]] = [(a, init_strong_rem, True) for a in start]

        while queue:
            cur, srem, relay_ok = queue.pop(0)
            if not relay_ok:
                continue
            for nxt, st in adj.get(cur, []):
                if st == 'strong':
                    if srem <= 0:
                        continue
                    if nxt not in seen:
                        seen.add(nxt)
                        queue.append((nxt, srem - 1, True))
                else:
                    # weak 边：需要 weak_step_limit >= 1 且 cur 是该命题 p 的专家；接收后不再转发
                    if weak_step_limit >= 1 and cur in expertise.get(p, set()):
                        if nxt not in seen:
                            seen.add(nxt)
                            # 接收但不转发
                            queue.append((nxt, 0 if strong_depth is not None else INF, False))
        closure[p] = seen
    return closure

def _apply_implication_closure(closure: Dict[str, Set[str]], scn: Dict) -> Dict[str, Set[str]]:
    """
    对命题蕴含进行闭包：若 p -> q，则 closure[q] |= closure[p]，迭代至稳定。
    """
    imp: List[Tuple[str,str]] = scn.get('prop_implications', [])
    if not imp:
        return closure
    # 迭代直至收敛
    changed = True
    while changed:
        changed = False
        for p, q in imp:
            before = len(closure.get(q, set()))
            closure[q] = closure.get(q, set()) | closure.get(p, set())
            if len(closure[q]) != before:
                changed = True
    return closure

def _compute_closure(scn: Dict) -> Dict[str, Set[str]]:
    """
    综合传播闭包：先社交传播，再命题蕴含闭包。
    """
    base = _compute_social_closure(scn)
    final = _apply_implication_closure(base, scn)
    return final

def _ensure_nontrivial_graph(scn: Dict) -> None:
    """
    确保至少存在一条两步路径 a->b->c，便于 Q4 出题。
    若不存在则追加强边以构造一条两步链，不改初始坚信。
    """
    agents = scn['agents']
    edges = scn['edges'][:]  # (a,b,strength)
    by_from: Dict[str, List[Tuple[str, str]]] = {}
    for a, b, st in edges:
        by_from.setdefault(a, []).append((b, st))
    found_chain = False
    for a, out1 in by_from.items():
        for (b, st1) in out1:
            if b in by_from:
                for (c, st2) in by_from[b]:
                    if a != b and b != c and a != c:
                        found_chain = True
                        break
            if found_chain:
                break
        if found_chain:
            break
    if not found_chain and len(agents) >= 3:
        a, b, c = random.sample(agents, 3)
        scn['edges'].append((a, b, 'strong'))
        scn['edges'].append((b, c, 'strong'))
        scn['strong_edges'].append((a, b))
        scn['strong_edges'].append((b, c))

# -------------- 场景生成与文本 --------------

def _random_dag_edges(nodes: List[str], prob: float = 0.35) -> List[Tuple[str,str]]:
    """
    在给定节点上生成一个有向无环图的边集合。先随机一个拓扑顺序，再按概率连接前->后。
    确保无自环，可为空。
    """
    order = nodes[:]
    random.shuffle(order)
    edges: List[Tuple[str,str]] = []
    for i in range(len(order)):
        for j in range(i+1, len(order)):
            if random.random() < prob:
                edges.append((order[i], order[j]))
    return edges

def gen_scenario() -> Dict:
    """
    随机生成一个场景并进行唯一性与非平庸性校验：
      - agents: 3-6 个
      - propositions: 2-4 个
      - edges: 强弱混合
      - rule: 随机选择强深度、弱传播、共识阈值
      - initial_beliefs: 每个命题至少 1 个初始坚信者
      - expertise: 每个命题若干专家（非空）
      - prop_implications: 命题之间的蕴含 DAG（至少一条）
    """
    MAX_TRIES = 300
    for _ in range(MAX_TRIES):
        agent_cnt = random.randint(3, 6)
        prop_cnt = random.randint(2, 4)
        agents = random.sample(NAME_POOL, agent_cnt)
        props = random.sample(PROP_POOL, prop_cnt)

        # 随机有向边
        max_pairs = agent_cnt * (agent_cnt - 1)
        edge_cnt = random.randint(agent_cnt, min(max_pairs, agent_cnt + 5))
        all_pairs = [(a, b) for a in agents for b in agents if a != b]
        random.shuffle(all_pairs)
        chosen_pairs = all_pairs[:edge_cnt]
        edges = []
        strong_edges = []
        weak_edges = []
        for a, b in chosen_pairs:
            st = 'strong' if random.random() < 0.6 else 'weak'
            edges.append((a, b, st))
            if st == 'strong':
                strong_edges.append((a, b))
            else:
                weak_edges.append((a, b))

        # 规则配置
        strong_depth = random.choice([None, 2, 3, None])
        weak_step_limit = random.choice([0, 1])
        n = agent_cnt
        low = max(2, math.ceil(2 * n / 3))
        candidates_k = list(range(low, n + 1))
        consensus_k = random.choice([n] * 2 + candidates_k)

        # 初始坚信：每个命题至少一人
        initial_beliefs: Dict[str, Set[str]] = {}
        for p in props:
            k = random.randint(1, max(1, min(n, n - 1)))
            initial_beliefs[p] = set(random.sample(agents, k))

        # 专家配置：每个命题 1..ceil(n/2) 名专家
        expertise: Dict[str, Set[str]] = {}
        for p in props:
            e_num = random.randint(1, max(1, math.ceil(n / 2)))
            expertise[p] = set(random.sample(agents, e_num))

        # 命题蕴含 DAG：至少 1 条
        prop_implications = _random_dag_edges(props, prob=0.4)
        # 若为空，强制添加一条简单边
        if not prop_implications and len(props) >= 2:
            p, q = random.sample(props, 2)
            if p == q:
                prop_implications = []
            else:
                prop_implications = [(p, q)]

        scn = {
            'agents': agents,
            'propositions': props,
            'edges': edges,
            'strong_edges': [(u, v) for (u, v, t) in edges if t == 'strong'],
            'weak_edges': [(u, v) for (u, v, t) in edges if t == 'weak'],
            'initial_beliefs': initial_beliefs,
            'expertise': expertise,  # prop -> set(agents)
            'rule': {
                'strong_depth': strong_depth,
                'weak_step_limit': weak_step_limit,
                'consensus_k': consensus_k
            },
            'prop_implications': prop_implications  # list of (p,q)
        }

        _ensure_nontrivial_graph(scn)

        # 验证唯一性与非平庸性
        if _verify_scenario(scn):
            return scn

    # 退而求其次：若多次失败，返回最后一个（极少发生）
    return scn

def _rule_text(rule: Dict, n: int) -> str:
    sd = rule.get('strong_depth', None)
    wl = rule.get('weak_step_limit', 0)
    k = rule.get('consensus_k', n)
    sd_text = '无上限' if sd is None else f'至多{sd}跳'
    wl_text = '不传播' if wl <= 0 else '单步可达且需发送者为专家'
    con_text = f'至少{k}人坚信视为共识'
    return f'传播规则 强识别{sd_text} 弱识别{wl_text} 共识阈值为 {con_text}'

def scenario_text(scn: Dict) -> str:
    """
    将场景描述成自然语言文本（包含命题蕴含与专家清单）。
    """
    agents = scn['agents']
    props = scn['propositions']
    strong_edges = scn['strong_edges']
    weak_edges = scn['weak_edges']
    init = scn['initial_beliefs']
    rule = scn['rule']
    expertise: Dict[str, Set[str]] = scn.get('expertise', {})
    prop_imp: List[Tuple[str,str]] = scn.get('prop_implications', [])

    lines = []
    lines.append('参与者：' + '，'.join(agents))
    lines.append('命题：' + '，'.join(props))
    lines.append('规则：1 坚信命题则命题为真 2 强识别可层层转发受深度限制 弱识别仅在发送者是该命题专家时才会被接收且不再转发 3 群体共识按阈值定义 4 怀疑定义 未在传播与命题蕴含闭包中坚信该命题者视为怀疑 5 存在命题蕴含 若坚信 p 则自动坚信其直接或间接后继')
    lines.append(_rule_text(rule, len(agents)))

    # 初始坚信按个体汇总展示
    by_agent = {a: [] for a in agents}
    for p, believers in init.items():
        for a in believers:
            by_agent[a].append(p)
    belief_lines = []
    for a in agents:
        if by_agent[a]:
            belief_lines.append(f'{a} 坚信 ' + '；'.join(sorted(by_agent[a])))
        else:
            belief_lines.append(f'{a} 暂无坚信')
    lines.append('初始坚信：' + '；'.join(belief_lines))

    # 强弱识别关系
    se_text = '；'.join([f'{u}->{v}' for (u, v) in strong_edges]) if strong_edges else '无'
    we_text = '；'.join([f'{u}->{v}' for (u, v) in weak_edges]) if weak_edges else '无'
    lines.append('识别关系 强：' + se_text)
    lines.append('识别关系 弱：' + we_text)

    # 专家清单
    if expertise:
        exp_lines = []
        for p in sorted(expertise.keys()):
            exp_list = sorted(expertise[p]) if expertise[p] else ['无']
            exp_lines.append(f'{p} 的专家：' + '；'.join(exp_list))
        lines.append('专家设定：' + '；'.join(exp_lines))
    else:
        lines.append('专家设定：无')

    # 命题蕴含
    if prop_imp:
        imp_text = '；'.join([f'{a}->{b}' for (a, b) in prop_imp])
    else:
        imp_text = '无'
    lines.append('命题蕴含：' + imp_text)

    return '\n'.join(lines)

# -------------- 目标选择 --------------

def pick_q1_prop(scn: Dict) -> str:
    # 选择一个有初始坚信者的命题
    candidates = [p for p, S in scn['initial_beliefs'].items() if len(S) > 0]
    if not candidates:
        candidates = scn['propositions'][:]
    return random.choice(candidates)

def pick_q2_prop(scn: Dict) -> str:
    return random.choice(scn['propositions'])

def pick_q3_agent(scn: Dict) -> str:
    closure = _compute_closure(scn)
    for a in scn['agents']:
        doubtful = [p for p in scn['propositions'] if a not in closure[p]]
        if doubtful:
            return a
    return random.choice(scn['agents'])

def pick_q4_chain(scn: Dict) -> Dict:
    """
    寻找一条两步链 a->b->c。尽量选择 a 对某个命题有初始坚信，以增强可推理性。
    若无，仍返回任意两步链，并任选一个命题。
    """
    edges = scn['edges']
    by_from: Dict[str, List[Tuple[str, str]]] = {}
    for a, b, st in edges:
        by_from.setdefault(a, []).append((b, st))
    chains = []
    for a, outs in by_from.items():
        for b, st1 in outs:
            for c, st2 in by_from.get(b, []):
                if a != b and b != c and a != c:
                    chains.append((a, b, c, st1, st2))
    if not chains:
        a, b, c = random.sample(scn['agents'], 3)
        st1 = 'strong'
        st2 = 'strong'
    else:
        a, b, c, st1, st2 = random.choice(chains)

    prefs = [p for p, S in scn['initial_beliefs'].items() if a in S]
    prop = random.choice(prefs) if prefs else random.choice(scn['propositions'])

    return {'a': a, 'b': b, 'c': c, 'prop': prop}

# -------------- 答案计算与校验 --------------

def get_q1_answer(scn: Dict, prop: str) -> str:
    closure = _compute_closure(scn)
    believers = list(closure.get(prop, set()))
    return _format_list(believers)

def get_q2_answer(scn: Dict, prop: str) -> str:
    closure = _compute_closure(scn)
    cnt = len(closure.get(prop, set()))
    k = scn['rule'].get('consensus_k', len(scn['agents']))
    if cnt >= k:
        return '[[A]]'  # 达到共识阈值
    elif cnt >= 1:
        return '[[B]]'  # 未达共识但至少一人坚信
    else:
        return '[[C]]'  # 无人坚信

def get_q3_answer(scn: Dict, agent: str) -> str:
    closure = _compute_closure(scn)
    doubtful_props = [p for p in scn['propositions'] if agent not in closure[p]]
    return _format_list(doubtful_props)

def get_q4_answer(scn: Dict, a: str, b: str, c: str, prop: str) -> str:
    closure = _compute_closure(scn)
    # Q4 为确定性判断，仅可能为必然坚信或必然不坚信
    if c in closure.get(prop, set()):
        return '[[A]]'
    else:
        return '[[C]]'

def get_q5_answer(scn: Dict) -> str:
    closure = _compute_closure(scn)
    k = scn['rule'].get('consensus_k', len(scn['agents']))
    consensus = [p for p, S in closure.items() if len(S) >= k]
    return _format_list(consensus)

def validate_answer(qid: str, ans: str, scn: Dict, *args) -> bool:
    """
    内部唯一性与一致性校验：
      - 重新计算标准答案并比较
      - 对选择题检查类别互斥性（Q4 仅允许 A 或 C）
    """
    try:
        if qid == 'q1':
            (prop,) = args
            expect = get_q1_answer(scn, prop)
            return ans == expect
        elif qid == 'q2':
            (prop,) = args
            expect = get_q2_answer(scn, prop)
            # 恰有一个条件成立
            closure = _compute_closure(scn)
            cnt = len(closure.get(prop, set()))
            k = scn['rule'].get('consensus_k', len(scn['agents']))
            condA = (cnt >= k)
            condB = (cnt >= 1 and cnt < k)
            condC = (cnt == 0)
            unique = sum([condA, condB, condC]) == 1
            return ans == expect and unique
        elif qid == 'q3':
            (agent,) = args
            expect = get_q3_answer(scn, agent)
            return ans == expect
        elif qid == 'q4':
            (a, b, c, prop) = args
            expect = get_q4_answer(scn, a, b, c, prop)
            # 仅允许 [[A]] 或 [[C]]
            return ans == expect and ans in ('[[A]]', '[[C]]')
        elif qid == 'q5':
            expect = get_q5_answer(scn)
            return ans == expect
        else:
            return False
    except Exception:
        return False

# -------------- 唯一性与非平庸性验证（场景级） --------------

def _verify_scenario(scn: Dict) -> bool:
    """
    校验标准：
      - 命题蕴含非空，专家每个命题非空
      - Q2 的三类 A/B/C 至少出现两类（跨所有命题）
      - Q3 可找到一个个体其怀疑列表非空
      - 存在两步链（由 _ensure_nontrivial_graph 保证）
      - 五问答案在该场景下都唯一且一致（通过 validate_answer 检查）
    """
    # 基本结构检查
    if not scn.get('prop_implications'):
        return False
    exp = scn.get('expertise', {})
    if not exp or any(len(v) == 0 for v in exp.values()):
        return False

    # 计算闭包
    closure = _compute_closure(scn)
    agents = scn['agents']
    props = scn['propositions']
    k = scn['rule'].get('consensus_k', len(agents))

    # Q2 三类统计
    cls = set()
    for p in props:
        cnt = len(closure.get(p, set()))
        if cnt >= k:
            cls.add('A')
        elif cnt >= 1:
            cls.add('B')
        else:
            cls.add('C')
    if len(cls) < 2:
        return False

    # Q3 有非空怀疑者
    has_doubt = False
    for a in agents:
        doubtful = [p for p in props if a not in closure[p]]
        if len(doubtful) >= 1:
            has_doubt = True
            break
    if not has_doubt:
        return False

    # 五问抽样并核验唯一性（使用同样的选取策略）
    p1 = pick_q1_prop(scn)
    a1 = get_q1_answer(scn, p1)
    if not validate_answer('q1', a1, scn, p1):
        return False

    p2 = pick_q2_prop(scn)
    a2 = get_q2_answer(scn, p2)
    if not validate_answer('q2', a2, scn, p2):
        return False

    who = pick_q3_agent(scn)
    a3 = get_q3_answer(scn, who)
    if not validate_answer('q3', a3, scn, who):
        return False

    chain = pick_q4_chain(scn)
    a4 = get_q4_answer(scn, chain['a'], chain['b'], chain['c'], chain['prop'])
    if not validate_answer('q4', a4, scn, chain['a'], chain['b'], chain['c'], chain['prop']):
        return False

    a5 = get_q5_answer(scn)
    if not validate_answer('q5', a5, scn):
        return False

    return True

# -------------- 无引号包装的校验函数（供 YAML 调用，避免嵌套引号） --------------

def validate_q1(ans: str, scn: Dict, prop: str) -> bool:
    return validate_answer('q1', ans, scn, prop)

def validate_q2(ans: str, scn: Dict, prop: str) -> bool:
    return validate_answer('q2', ans, scn, prop)

def validate_q3(ans: str, scn: Dict, agent: str) -> bool:
    return validate_answer('q3', ans, scn, agent)

def validate_q4(ans: str, scn: Dict, a: str, b: str, c: str, prop: str) -> bool:
    return validate_answer('q4', ans, scn, a, b, c, prop)

def validate_q5(ans: str, scn: Dict) -> bool:
    return validate_answer('q5', ans, scn)