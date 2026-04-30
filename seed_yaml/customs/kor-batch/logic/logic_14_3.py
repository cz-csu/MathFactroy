# logic_14_14.py
import random
from collections import deque
from typing import List, Tuple, Dict, Optional, Any, Set


# -----------------------------
# 基础图工具
# -----------------------------
def _build_graph(people: List[str], edges: List[Tuple[str, str]]) -> Dict[str, List[str]]:
    g: Dict[str, List[str]] = {}
    for u, v in edges:
        if u == v:
            continue
        g.setdefault(u, []).append(v)
    for p in people:
        g.setdefault(p, [])
    return g


def _build_rev_graph(people: List[str], edges: List[Tuple[str, str]]) -> Dict[str, List[str]]:
    rg: Dict[str, List[str]] = {}
    for u, v in edges:
        if u == v:
            continue
        rg.setdefault(v, []).append(u)
    for p in people:
        rg.setdefault(p, [])
    return rg


def _bfs_multi_sources(graph: Dict[str, List[str]], sources: List[str]) -> Dict[str, int]:
    """返回每个点到最近源的层数，未达则为-1"""
    dist = {p: -1 for p in graph.keys()}
    q = deque()
    for s in sources:
        dist[s] = 0
        q.append(s)
    while q:
        u = q.popleft()
        for v in graph.get(u, []):
            if dist[v] == -1:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


# -----------------------------
# 规则模拟器（原始模板）
# -----------------------------
def _simulate_h_forward_b_none(
    people: List[str],
    edges_R: List[Tuple[str, str]],
    initial_attitudes: Dict[str, str]
) -> Dict[str, Optional[str]]:
    """模板1：H沿R正向传播，B不传播；H覆盖B"""
    g = _build_graph(people, edges_R)
    attitude: Dict[str, Optional[str]] = {p: None for p in people}
    for k, v in initial_attitudes.items():
        attitude[k] = v

    q = deque([p for p, a in attitude.items() if a == 'H'])
    seen: Set[str] = set(q)
    while q:
        u = q.popleft()
        for v in g.get(u, []):
            if attitude.get(v) != 'H':
                attitude[v] = 'H'
            if v not in seen:
                seen.add(v)
                q.append(v)
    return attitude


def _simulate_h_forward_b_forward(
    people: List[str],
    edges_R: List[Tuple[str, str]],
    initial_attitudes: Dict[str, str],
    dom: str  # 'H' | 'B' | 'C'
) -> Dict[str, Optional[str]]:
    """模板2：H、B均沿R正向传播；冲突处理由dom决定"""
    g = _build_graph(people, edges_R)

    h_sources = [p for p, a in initial_attitudes.items() if a == 'H']
    b_sources = [p for p, a in initial_attitudes.items() if a == 'B']

    # H传播
    h_reach: Set[str] = set(h_sources)
    q = deque(h_sources)
    while q:
        u = q.popleft()
        for v in g.get(u, []):
            if v not in h_reach:
                h_reach.add(v)
                q.append(v)

    # B传播
    b_reach: Set[str] = set(b_sources)
    q = deque(b_sources)
    while q:
        u = q.popleft()
        for v in g.get(u, []):
            if v not in b_reach:
                b_reach.add(v)
                q.append(v)

    attitude: Dict[str, Optional[str]] = {}
    for p in people:
        in_h = p in h_reach
        in_b = p in b_reach
        if in_h and in_b:
            if dom == 'H':
                attitude[p] = 'H'
            elif dom == 'B':
                attitude[p] = 'B'
            else:
                attitude[p] = None
        elif in_h:
            attitude[p] = 'H'
        elif in_b:
            attitude[p] = 'B'
        else:
            attitude[p] = None
    return attitude


def _simulate_h_threshold(
    people: List[str],
    edges_R: List[Tuple[str, str]],
    initial_attitudes: Dict[str, str],
    k: int
) -> Dict[str, Optional[str]]:
    """模板3：阈值传播，入邻至少k个为H即可转为H；B不传播；满足阈值时H覆盖B"""
    rg = _build_rev_graph(people, edges_R)
    h_set: Set[str] = set([p for p, a in initial_attitudes.items() if a == 'H'])
    # 迭代直至收敛
    changed = True
    while changed:
        changed = False
        for v in people:
            if v in h_set:
                continue
            cnt = 0
            for u in rg.get(v, []):
                if u in h_set:
                    cnt += 1
                if cnt >= k:
                    break
            if cnt >= k:
                h_set.add(v)
                changed = True

    attitude: Dict[str, Optional[str]] = {p: None for p in people}
    for p in people:
        if p in h_set:
            attitude[p] = 'H'
        else:
            attitude[p] = initial_attitudes.get(p, None)
    return attitude


# -----------------------------
# 规则模拟器（新增模板：抑制与半径）
# -----------------------------
def _simulate_signed_with_inhibitors(
    people: List[str],
    edges_R: List[Tuple[str, str]],
    edges_I: List[Tuple[str, str]],
    initial_attitudes: Dict[str, str],
    dom: str  # 'H' | 'B' | 'C'
) -> Dict[str, Optional[str]]:
    """
    模板4：R为传播边，I为抑制边。
    - H、B均沿R传播；若存在 (u -> v) 属于I 且u在对立阵营传播可达，则对应阵营在v的采纳被阻止；
    - 初始种子不受抑制影响，保持自有态度；
    - 冲突由dom决定。
    """
    gR = _build_graph(people, edges_R)
    I_in: Dict[str, List[str]] = {}
    for u, v in edges_I:
        if u == v:
            continue
        I_in.setdefault(v, []).append(u)
    for p in people:
        I_in.setdefault(p, [])

    h_sources = [p for p, a in initial_attitudes.items() if a == 'H']
    b_sources = [p for p, a in initial_attitudes.items() if a == 'B']

    # 传播可达集
    h_reach: Set[str] = set(h_sources)
    q = deque(h_sources)
    while q:
        u = q.popleft()
        for v in gR.get(u, []):
            if v not in h_reach:
                h_reach.add(v)
                q.append(v)

    b_reach: Set[str] = set(b_sources)
    q = deque(b_sources)
    while q:
        u = q.popleft()
        for v in gR.get(u, []):
            if v not in b_reach:
                b_reach.add(v)
                q.append(v)

    attitude: Dict[str, Optional[str]] = {}
    for p in people:
        is_seed_h = initial_attitudes.get(p) == 'H'
        is_seed_b = initial_attitudes.get(p) == 'B'

        blocked_h = False
        blocked_b = False
        for u in I_in.get(p, []):
            if u in b_reach:
                blocked_h = True
            if u in h_reach:
                blocked_b = True

        in_h = (p in h_reach and not blocked_h) or is_seed_h
        in_b = (p in b_reach and not blocked_b) or is_seed_b

        if in_h and in_b:
            if dom == 'H':
                attitude[p] = 'H'
            elif dom == 'B':
                attitude[p] = 'B'
            else:
                attitude[p] = None
        elif in_h:
            attitude[p] = 'H'
        elif in_b:
            attitude[p] = 'B'
        else:
            attitude[p] = None
    return attitude


def _simulate_radius_limited(
    people: List[str],
    edges_R: List[Tuple[str, str]],
    edges_I: List[Tuple[str, str]],
    initial_attitudes: Dict[str, str],
    dom: str,
    rh: int,
    rb: int
) -> Dict[str, Optional[str]]:
    """
    模板5：半径限制传播与抑制融合。
    - H、B沿R传播但限制在各自半径内（rh、rb为步数上限，0表示仅种子）；
    - I边来自对立阵营的抑制阻止采纳（不影响种子保留自身态度）；
    - 冲突由dom裁决。
    """
    gR = _build_graph(people, edges_R)
    I_in: Dict[str, List[str]] = {}
    for u, v in edges_I:
        if u == v:
            continue
        I_in.setdefault(v, []).append(u)
    for p in people:
        I_in.setdefault(p, [])

    h_sources = [p for p, a in initial_attitudes.items() if a == 'H']
    b_sources = [p for p, a in initial_attitudes.items() if a == 'B']

    dist_h = _bfs_multi_sources(gR, h_sources)
    dist_b = _bfs_multi_sources(gR, b_sources)

    h_reach = set([p for p in people if dist_h[p] != -1 and dist_h[p] <= rh])
    b_reach = set([p for p in people if dist_b[p] != -1 and dist_b[p] <= rb])

    attitude: Dict[str, Optional[str]] = {}
    for p in people:
        is_seed_h = initial_attitudes.get(p) == 'H'
        is_seed_b = initial_attitudes.get(p) == 'B'
        blocked_h = False
        blocked_b = False
        for u in I_in.get(p, []):
            if u in b_reach:
                blocked_h = True
            if u in h_reach:
                blocked_b = True

        in_h = (p in h_reach and not blocked_h) or is_seed_h
        in_b = (p in b_reach and not blocked_b) or is_seed_b

        if in_h and in_b:
            if dom == 'H':
                attitude[p] = 'H'
            elif dom == 'B':
                attitude[p] = 'B'
            else:
                attitude[p] = None
        elif in_h:
            attitude[p] = 'H'
        elif in_b:
            attitude[p] = 'B'
        else:
            attitude[p] = None
    return attitude


def _longest_depth_from_sources(people: List[str], edges_R: List[Tuple[str, str]], sources: List[str]) -> int:
    g = _build_graph(people, edges_R)
    dist = _bfs_multi_sources(g, sources)
    md = 0
    for p in people:
        if dist[p] > md:
            md = dist[p]
    return md if md >= 0 else 0


def _pick_rule_template() -> Dict[str, Any]:
    """
    随机挑选规则模板与参数，并返回：
      {
        'id': 模板标识,
        'params': 参数字典,
        'desc': 中文描述文本（无英文引号）
      }
    """
    choices = ['T1', 'T2', 'T3', 'T4', 'T5']
    rid = random.choices(choices, weights=[3, 3, 3, 4, 4], k=1)[0]
    if rid == 'T1':
        desc = '传播规则：若主体标记为H则沿R在所有可达节点上传播为H；标记为B不传播；若节点初始为B且同时受到H传播则以H为准'
        return {'id': 'T1', 'params': {}, 'desc': desc}
    elif rid == 'T2':
        dom = random.choices(['H', 'B', 'C'], weights=[4, 3, 2], k=1)[0]
        if dom == 'H':
            desc = '传播规则：若主体标记为H则沿R在所有可达节点上传播为H；若主体标记为B则沿R在所有可达节点上传播为B；当同一节点同时可被H与B传播触达时按H优先'
        elif dom == 'B':
            desc = '传播规则：若主体标记为H则沿R在所有可达节点上传播为H；若主体标记为B则沿R在所有可达节点上传播为B；当同一节点同时可被H与B传播触达时按B优先'
        else:
            desc = '传播规则：若主体标记为H则沿R在所有可达节点上传播为H；若主体标记为B则沿R在所有可达节点上传播为B；当同一节点同时可被H与B传播触达时二者相互抵消结果记为C'
        return {'id': 'T2', 'params': {'dom': dom}, 'desc': desc}
    elif rid == 'T3':
        k = random.choice([2, 3])
        desc = f'传播规则：采用阈值机制。初始标记为H的节点作为种子；若某节点的入邻中至少有{k}个节点为H则该节点变为H；该过程迭代直至收敛；B不传播；若节点初始为B但满足阈值条件则以H为准'
        return {'id': 'T3', 'params': {'k': k}, 'desc': desc}
    elif rid == 'T4':
        dom = random.choices(['H', 'B', 'C'], weights=[4, 3, 2], k=1)[0]
        if dom == 'H':
            dom_text = '当同一节点同时满足H与B的采纳条件时按H优先'
        elif dom == 'B':
            dom_text = '当同一节点同时满足H与B的采纳条件时按B优先'
        else:
            dom_text = '当同一节点同时满足H与B的采纳条件时二者相互抵消结果记为C'
        desc = '传播规则：R为传播边I为抑制边。H与B均沿R传播；若存在来自对立阵营的抑制边指向某节点则该节点对被抑制阵营的传播不予采纳；初始种子不受抑制影响；' + dom_text
        return {'id': 'T4', 'params': {'dom': dom}, 'desc': desc}
    else:
        dom = random.choices(['H', 'B', 'C'], weights=[4, 3, 2], k=1)[0]
        rh = random.choice([1, 2, 3])
        rb = random.choice([1, 2, 3])
        if dom == 'H':
            dom_text = '当同一节点同时满足H与B的采纳条件时按H优先'
        elif dom == 'B':
            dom_text = '当同一节点同时满足H与B的采纳条件时按B优先'
        else:
            dom_text = '当同一节点同时满足H与B的采纳条件时二者相互抵消结果记为C'
        desc = f'传播规则：限制传播半径。H与B沿R传播但各自的传播半径分别为{rh}与{rb}步；存在I抑制边时来自对立阵营的抑制会阻止采纳（种子不受抑制影响）；' + dom_text
        return {'id': 'T5', 'params': {'dom': dom, 'rh': rh, 'rb': rb}, 'desc': desc}


def _simulate_by_rule(
    people: List[str],
    edges_R: List[Tuple[str, str]],
    edges_I: List[Tuple[str, str]],
    initial_attitudes: Dict[str, str],
    rule: Dict[str, Any]
) -> Dict[str, Optional[str]]:
    rid = rule['id']
    if rid == 'T1':
        return _simulate_h_forward_b_none(people, edges_R, initial_attitudes)
    elif rid == 'T2':
        dom = rule['params']['dom']
        return _simulate_h_forward_b_forward(people, edges_R, initial_attitudes, dom)
    elif rid == 'T3':
        k = rule['params']['k']
        return _simulate_h_threshold(people, edges_R, initial_attitudes, k)
    elif rid == 'T4':
        dom = rule['params']['dom']
        return _simulate_signed_with_inhibitors(people, edges_R, edges_I, initial_attitudes, dom)
    elif rid == 'T5':
        dom = rule['params']['dom']
        rh = rule['params']['rh']
        rb = rule['params']['rb']
        return _simulate_radius_limited(people, edges_R, edges_I, initial_attitudes, dom, rh, rb)
    else:
        return _simulate_h_forward_b_none(people, edges_R, initial_attitudes)


# -----------------------------
# 场景生成与答案计算
# -----------------------------
def gen_scenario(people: List[str],
                 h_seed_num: int,
                 b_seed_num: int,
                 extra_edges_max: int) -> Dict[str, Any]:
    """
    生成多样化场景（随机规则模板）：
    - 至少包含一条长度>=2的R路径，保证多步传播
    - 初始H包含路径起点；B按规则挑选
    - 仅在T4或T5生成抑制I边，其他模板下I为空
    - 目标节点优先冲突/受抑制/多步可达，且不为种子与路径末端
    - 文本渲染采用排序后的稳定输出
    """
    assert len(people) >= 5, 'people size must be at least 5'

    # 1) 生成长度>=2的简单R路径
    L_max = max(2, min(len(people) - 1, 5))
    L = random.randint(2, L_max)
    path_nodes = random.sample(people, L + 1)
    edges_R: List[Tuple[str, str]] = [(path_nodes[i], path_nodes[i + 1]) for i in range(L)]

    # 2) 初始H种子：包含路径起点，补足到h_seed_num
    h_seed_num = max(1, min(h_seed_num, len(people) - 1))
    h_sources = [path_nodes[0]]
    remain_pool = [x for x in people if x not in h_sources]
    random.shuffle(remain_pool)
    for x in remain_pool:
        if len(h_sources) >= h_seed_num:
            break
        h_sources.append(x)

    # 3) 添加额外R边
    def add_random_edge_R(current_edges: List[Tuple[str, str]]) -> Optional[Tuple[str, str]]:
        exist = set(current_edges)
        tries = 0
        while tries < 80:
            u, v = random.sample(people, 2)
            if u != v and (u, v) not in exist:
                return (u, v)
            tries += 1
        return None

    extra_cnt = max(0, min(extra_edges_max, len(people) * (len(people) - 1) - len(edges_R)))
    for _ in range(extra_cnt):
        e = add_random_edge_R(edges_R)
        if e is not None:
            edges_R.append(e)

    # 4) 随机选规则模板
    rule = _pick_rule_template()

    # 5) 抑制I边：仅在T4或T5生成，否则设为空
    edges_I: List[Tuple[str, str]] = []
    if rule['id'] in ('T4', 'T5'):
        I_target_cnt = random.choice([1, 2, 3])

        def add_random_edge_I(current_edges_R: List[Tuple[str, str]], current_edges_I: List[Tuple[str, str]]) -> Optional[Tuple[str, str]]:
            exist = set(current_edges_I)
            tries = 0
            while tries < 80:
                u, v = random.sample(people, 2)
                if u != v and (u, v) not in exist:
                    return (u, v)
                tries += 1
            return None

        for _ in range(I_target_cnt):
            e = add_random_edge_I(edges_R, edges_I)
            if e is not None:
                edges_I.append(e)

    # 6) 设定初始态度
    initial_attitudes: Dict[str, str] = {}
    for s in h_sources:
        initial_attitudes[s] = 'H'

    # 7) 根据规则挑选B种子
    gR = _build_graph(people, edges_R)
    dist_from_h = _bfs_multi_sources(gR, h_sources)
    candidates_b = [p for p in people if p not in h_sources]
    if rule['id'] in ('T1', 'T3'):
        candidates_b = [p for p in candidates_b if dist_from_h[p] == -1]
    else:
        far_candidates = [p for p in candidates_b if dist_from_h[p] >= 2]
        if len(far_candidates) > 0:
            candidates_b = far_candidates
    candidates_b = [p for p in candidates_b if p != path_nodes[-1]]
    random.shuffle(candidates_b)
    b_seed_num = max(0, min(b_seed_num, len(candidates_b)))
    for p in candidates_b[:b_seed_num]:
        initial_attitudes[p] = 'B'

    # 8) 估算深度（用于难度）
    depth = _longest_depth_from_sources(people, edges_R, h_sources)

    # 9) 选择目标节点：优先冲突或受抑制影响或多步可达，禁止末端与种子
    h_sources = [p for p, a in initial_attitudes.items() if a == 'H']
    b_sources = [p for p, a in initial_attitudes.items() if a == 'B']
    seed_set = set(initial_attitudes.keys())

    dist_h = _bfs_multi_sources(gR, h_sources)
    dist_b = _bfs_multi_sources(gR, b_sources) if len(b_sources) > 0 else {p: -1 for p in people}

    h_reach = set([p for p in people if dist_h[p] != -1])
    b_reach = set([p for p in people if dist_b[p] != -1])

    I_in: Dict[str, List[str]] = {}
    for u, v in edges_I:
        I_in.setdefault(v, []).append(u)
    for p in people:
        I_in.setdefault(p, [])

    def pre_dom_influence(p: str) -> Tuple[bool, bool]:
        is_seed_h = initial_attitudes.get(p) == 'H'
        is_seed_b = initial_attitudes.get(p) == 'B'
        blocked_h = False
        blocked_b = False
        if rule['id'] in ('T4', 'T5'):
            for u in I_in.get(p, []):
                if u in b_reach:
                    blocked_h = True
                if u in h_reach:
                    blocked_b = True
        in_h = (p in h_reach and not blocked_h) or is_seed_h
        in_b = ((p in b_reach and not blocked_b) or is_seed_b) if rule['id'] != 'T3' else False
        return in_h, in_b

    conflict_nodes = []
    for p in people:
        in_h, in_b = pre_dom_influence(p)
        if in_h and in_b:
            conflict_nodes.append(p)

    final_att = _simulate_by_rule(people, edges_R, edges_I, initial_attitudes, rule)
    group_H = [p for p in people if final_att[p] == 'H']
    group_B = [p for p in people if final_att[p] == 'B']
    group_C = [p for p in people if final_att[p] is None]
    far_H = [p for p in group_H if dist_from_h[p] >= 2]
    far_B = [p for p in group_B if dist_from_h[p] >= 2]
    far_C = [p for p in group_C if dist_from_h[p] >= 2]

    # 受抑制影响的候选：存在入I来自对立阵营可达点且最终状态受影响
    inhibited_candidates = []
    if rule['id'] in ('T4', 'T5'):
        for v in people:
            for u in I_in.get(v, []):
                if final_att.get(u) == 'B' and final_att.get(v) == 'H':
                    inhibited_candidates.append(v)
                    break
                if final_att.get(u) == 'H' and final_att.get(v) == 'B':
                    inhibited_candidates.append(v)
                    break

    # 过滤函数：剔除末端与种子
    def _flt(pool: List[str]) -> List[str]:
        return [x for x in pool if x != path_nodes[-1] and x not in seed_set]

    pools: List[List[str]] = []
    if len(conflict_nodes) > 0:
        pools.append(_flt(conflict_nodes))
    if len(inhibited_candidates) > 0:
        pools.append(_flt(inhibited_candidates))
    for lst in (far_H, far_B, far_C):
        if len(lst) > 0:
            pools.append(_flt(lst))

    # 若仍为空，则选非末端且非种子的任意结果组
    if len(pools) == 0 or all(len(x) == 0 for x in pools):
        backup = [p for p in people if p != path_nodes[-1] and p not in seed_set]
        target = random.choice(backup) if len(backup) > 0 else random.choice([p for p in people if p != path_nodes[-1]] or people)
    else:
        # 随机选某一类，再随机挑一个
        selectable = [lst for lst in pools if len(lst) > 0]
        target = random.choice(random.choice(selectable))

    # 描述文本片段（稳定排序）
    edges_R_sorted = sorted(edges_R, key=lambda e: (e[0], e[1]))
    edge_R_desc = ', '.join([f'{u} R {v}' for (u, v) in edges_R_sorted]) if len(edges_R_sorted) > 0 else '无'

    edges_I_sorted = sorted(edges_I, key=lambda e: (e[0], e[1]))
    inhibitor_desc = ', '.join([f'{u} I {v}' for (u, v) in edges_I_sorted]) if len(edges_I_sorted) > 0 else '无'

    init_items = sorted(initial_attitudes.items(), key=lambda kv: kv[0])
    initial_desc = ', '.join([k + ' 持' + v for k, v in init_items]) if len(init_items) > 0 else '无'

    return {
        'edges_R': edges_R,
        'edges_I': edges_I,
        'initial_attitudes': initial_attitudes,
        'target': target,
        'depth': depth,
        'rule': rule,
        'edge_R_desc': edge_R_desc,
        'inhibitor_desc': inhibitor_desc,
        'initial_desc': initial_desc
    }


def compute_target_option(people: List[str],
                          edges_R: List[Tuple[str, str]],
                          edges_I: List[Tuple[str, str]],
                          initial_attitudes: Dict[str, str],
                          target: str,
                          rule: Dict[str, Any]) -> str:
    """
    计算目标节点的最终态度并返回选项：
      - 返回 'A' 若目标为 H
      - 返回 'B' 若目标为 B
      - 返回 'C' 若目标为 None
    """
    final_att = _simulate_by_rule(people, edges_R, edges_I, initial_attitudes, rule)
    t = final_att.get(target)
    if t == 'H':
        return 'A'
    if t == 'B':
        return 'B'
    return 'C'


def unique_verify(people: List[str],
                  edges_R: List[Tuple[str, str]],
                  edges_I: List[Tuple[str, str]],
                  initial_attitudes: Dict[str, str],
                  target: str,
                  rule: Dict[str, Any]) -> bool:
    """
    唯一性与一致性验证：
    - 两次独立模拟目标态度结果一致，且结果为A或B或C；
    - 规则与描述一致性校验（T2/T4/T5的裁决文字必须与dom一致；I边仅在T4/T5出现）；
    - 目标不为任何种子，且目标至少满足以下一条：属于冲突节点、受抑制影响、或从H种子多步可达(dist>=2)之一。
    - 文本片段使用稳定排序（在gen_scenario中已保证），此处仅校验字段存在性与基本逻辑一致。
    """
    # 基本一致性
    ans1 = compute_target_option(people, edges_R, edges_I, initial_attitudes, target, rule)
    ans2 = compute_target_option(people, edges_R, edges_I, initial_attitudes, target, rule)
    if ans1 != ans2 or ans1 not in ('A', 'B', 'C'):
        return False

    # 规则与文本一致性
    rid = rule.get('id')
    desc = rule.get('desc', '')
    if rid in ('T2', 'T4', 'T5'):
        dom = rule.get('params', {}).get('dom', None)
        if dom not in ('H', 'B', 'C'):
            return False
        if dom == 'H' and '按H优先' not in desc:
            return False
        if dom == 'B' and '按B优先' not in desc:
            return False
        if dom == 'C' and '相互抵消结果记为C' not in desc:
            return False
    # I 边一致性
    if rid in ('T1', 'T2', 'T3') and len(edges_I) != 0:
        return False
    if rid in ('T4', 'T5') and edges_I is None:
        return False

    # 目标复杂性检查
    seed_set = set(initial_attitudes.keys())
    if target in seed_set:
        return False

    gR = _build_graph(people, edges_R)
    h_sources = [p for p, a in initial_attitudes.items() if a == 'H']
    b_sources = [p for p, a in initial_attitudes.items() if a == 'B']
    dist_h = _bfs_multi_sources(gR, h_sources)
    dist_b = _bfs_multi_sources(gR, b_sources) if len(b_sources) > 0 else {p: -1 for p in people}
    h_reach = set([p for p in people if dist_h[p] != -1])
    b_reach = set([p for p in people if dist_b[p] != -1])

    # 计算抑制与冲突
    I_in: Dict[str, List[str]] = {}
    for u, v in edges_I:
        I_in.setdefault(v, []).append(u)
    for p in people:
        I_in.setdefault(p, [])

    def pre_dom_influence(p: str) -> Tuple[bool, bool]:
        is_seed_h = initial_attitudes.get(p) == 'H'
        is_seed_b = initial_attitudes.get(p) == 'B'
        blocked_h = False
        blocked_b = False
        if rid in ('T4', 'T5'):
            for u in I_in.get(p, []):
                if u in b_reach:
                    blocked_h = True
                if u in h_reach:
                    blocked_b = True
        in_h = (p in h_reach and not blocked_h) or is_seed_h
        in_b = ((p in b_reach and not blocked_b) or is_seed_b) if rid != 'T3' else False
        return in_h, in_b

    in_h_t, in_b_t = pre_dom_influence(target)

    conflict = in_h_t and in_b_t
    inhibited = False
    if rid in ('T4', 'T5'):
        for u in I_in.get(target, []):
            # 若来自对立阵营的可达点抑制了采纳
            if u in b_reach and ans1 == 'A':
                inhibited = True
                break
            if u in h_reach and ans1 == 'B':
                inhibited = True
                break

    multi_step = dist_h.get(target, -1) >= 2  # 多步可达（以H源头为基准）
    if not (conflict or inhibited or multi_step):
        return False

    return True