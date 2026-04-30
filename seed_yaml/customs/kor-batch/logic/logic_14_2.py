# logic_14_11.py
# 自定义运算符：用于随机生成信赖关系与可达性集合、闭包与渲染
import random

def pick_other_index(n, i):
    """从0..n-1中随机选择一个不等于i的下标"""
    if n <= 1:
        return 0
    choices = [k for k in range(n) if k != i]
    return random.choice(choices)

def pick_from_list(lst):
    """从列表中随机选择一个元素"""
    return random.choice(lst)

def all_pairs_excl_self(agents):
    """生成去除自环的有序对列表"""
    res = []
    for a in agents:
        for b in agents:
            if a != b:
                res.append((a, b))
    return res

def _path_len_le2_exists(agents, edges, seed_idx, target_idx):
    """当前边集下是否存在seed到target的路径，长度≤2（按照边a->b含义：b信赖a）"""
    a = agents[seed_idx]
    t = agents[target_idx]
    # 长度1：a->t 表示 t 信赖 a
    if (a, t) in edges:
        return True
    # 长度2：a->x & x->t
    for b in agents:
        if b != a and b != t:
            if (a, b) in edges and (b, t) in edges:
                return True
    return False

def _distance_sets_up_to2(agents, edges, seed_idx):
    """计算从seed出发的距离1与2的节点集合（按照 a->b：b信赖a 的方向）"""
    a = agents[seed_idx]
    dist1 = set([v for (u, v) in edges if u == a and v != a])
    dist2 = set()
    for b in dist1:
        for (u, v) in edges:
            if u == b and v != b and v != a:
                dist2.add(v)
    return dist1, dist2

def gen_trust_pairs_v2(agents, seed_idx, target_idx, ensure_reach, allow_two_step, noise_level):
    """
    生成信赖关系真边集合（改进版，可控噪声）：
    - 边 a->b 的语义：b 理性信赖 a。
    - allow_two_step=True: 允许存在长度≤2的 seed->任意节点 路径。若ensure_reach=True，保证存在 seed->target 的≤2路径（长度1或2随机）。
    - allow_two_step=False: 禁止从 seed 出发的二跳路径（只允许一跳传播）。若ensure_reach=True，保证存在 seed->target 的直接边。
    约束：
    - 无自环；
    - 在 ensure_reach=False 时禁止形成 seed->target 的长度≤2路径；
    - 避免从二跳集合再向外发边导致≥3跳传播；
    - 噪声边数量受 noise_level 与规模上界共同控制。
    """
    n = len(agents)
    E = set()
    seed = agents[seed_idx]
    target = agents[target_idx]

    # 构造基本边，决定是否可达
    if ensure_reach:
        if allow_two_step:
            two_step = (n >= 3) and random.choice([True, False])
            if two_step:
                inter_candidates = [x for x in agents if x not in (seed, target)]
                inter = random.choice(inter_candidates)
                # a->b（b信赖a）：inter 信赖 seed；target 信赖 inter
                E.add((seed, inter))
                E.add((inter, target))
            else:
                # target 信赖 seed
                E.add((seed, target))
        else:
            # 仅允许一跳：target 信赖 seed
            E.add((seed, target))
    else:
        # 确保当前针对target无≤2路径：E为空即可满足
        pass

    all_pairs = all_pairs_excl_self(agents)
    # 随机加入噪声边，受约束与上限
    max_extra = max(0, min(int(noise_level), n))
    random.shuffle(all_pairs)
    for (u, v) in all_pairs:
        if (u, v) in E:
            continue
        newE = set(E)
        newE.add((u, v))

        # 限制A：避免长度≥3路径（从二跳集合发出的边）
        dist1, dist2 = _distance_sets_up_to2(agents, newE, seed_idx)
        if u in dist2:
            continue

        # 限制B：仅一跳传播时，禁止产生 seed->任意节点 的二跳路径
        if not allow_two_step:
            if u in dist1:
                # 从 seed 的一跳节点再发边会形成二跳，禁止
                continue

        # 限制C：ensure_reach=False 时，不能形成 seed->target 的长度≤2路径
        if not ensure_reach and _path_len_le2_exists(agents, newE, seed_idx, target_idx):
            continue

        E = newE
        # 控制噪声数量：考虑已固定的必要边数量
        if len(E) >= max_extra + (1 if ensure_reach and not allow_two_step and (seed, target) in E else 0):
            break

    return sorted(list(E))

def false_pairs(agents, true_pairs):
    """计算假边集合（所有非自环对中，去除真边）"""
    allp = set(all_pairs_excl_self(agents))
    return sorted(list(allp.difference(set(true_pairs))))

def closure_up_toK(agents, true_pairs, seed_idx, K):
    """seed到自身与其K跳以内可达的闭包集合（K∈{1,2}）；边 a->b 表示 b 理性信赖 a"""
    E = set(true_pairs)
    dist1, dist2 = _distance_sets_up_to2(agents, E, seed_idx)
    seed = agents[seed_idx]
    if K <= 1:
        clo = [seed] + sorted(list(dist1))
    else:
        clo = [seed] + sorted(list(dist1)) + sorted(list(dist2))
    seen = set()
    res = []
    for x in clo:
        if x not in seen:
            seen.add(x)
            res.append(x)
    return res

def closure_up_toK_blocked(agents, true_pairs, seed_idx, K, blockers):
    """
    带屏蔽的闭包：
    - 一跳：与无屏蔽相同（直接信赖始终生效）
    - 二跳：仅当中间节点不在blockers时，a->b->c 才使 c 纳入闭包
    """
    E = set(true_pairs)
    seed = agents[seed_idx]
    # 一跳
    dist1 = set([v for (u, v) in E if u == seed and v != seed])
    # 二跳（受中间节点屏蔽约束）
    dist2 = set()
    if K >= 2:
        for b in dist1:
            if b in set(blockers):
                continue
            for (u, v) in E:
                if u == b and v != b and v != seed:
                    dist2.add(v)
    if K <= 1:
        clo = [seed] + sorted(list(dist1))
    else:
        clo = [seed] + sorted(list(dist1)) + sorted(list(dist2))
    seen = set()
    res = []
    for x in clo:
        if x not in seen:
            seen.add(x)
            res.append(x)
    return res

def non_reach_agents(agents, closure):
    """返回不在闭包中的代理列表"""
    return [a for a in agents if a not in set(closure)]

def edges_text(true_pairs):
    """将真边渲染为 A->B 形式，用顿号分隔（A->B 表示 B 理性信赖 A）"""
    if not true_pairs:
        return '无'
    parts = [f'{u}->{v}' for (u, v) in true_pairs]
    return '、'.join(parts)

def list_len(lst):
    """返回列表长度"""
    return len(lst)

def answer_status(b_val, bb_val):
    """
    根据目标代理的信念与元信念布尔值输出标准答案字符串：
    - [[A]]: 不相信且没有元信念
    - [[B]]: 相信并且有元信念
    - [[C]]: 不相信但自认为相信（即信念为假但元信念为真）
    保留以兼容旧版规范（当前改版未使用该函数）。
    """
    if (not b_val) and (not bb_val):
        return '[[A]]'
    if b_val and bb_val:
        return '[[B]]'
    return '[[C]]'

def pick_blockers(agents, seed_idx, allow_two_step):
    """
    在允许二跳时，从非seed代理中随机选取0或1名屏蔽代理；不允许二跳则返回空列表。
    屏蔽代理仅影响二跳传播。
    """
    if not allow_two_step:
        return []
    candidates = [a for i, a in enumerate(agents) if i != seed_idx]
    if not candidates:
        return []
    k = random.randint(0, min(1, len(candidates)))
    random.shuffle(candidates)
    return sorted(candidates[:k])