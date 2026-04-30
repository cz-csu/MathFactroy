# logic_16_5.py
import random
from typing import List, Tuple, Dict

# ----------------------------
# 基础生成操作符
# ----------------------------

def gen_location() -> str:
    pool = ['湿地S', '湖区D', '河谷H', '沼泽Z', '水库R', '泻湖L', '湾区B', '河汊C']
    return random.choice(pool)

def pick_property() -> str:
    props = ['白色', '灰色', '淡黄色', '有斑点', '灰白色', '黯淡灰', '雪白色', '浅灰色']
    return random.choice(props)

def gen_subareas(n: int) -> List[str]:
    base = [chr(ord('A') + i) for i in range(26)]
    labels = []
    for i in range(n):
        labels.append(f'{base[i]}区')
    return labels

def gen_population(n: int) -> List[int]:
    # 每分区总体规模[4,20]，保证题目有一定挑战
    return [random.randint(4, 20) for _ in range(n)]

def gen_samples(pop_counts: List[int]) -> List[int]:
    # 以一定概率生成全覆盖，否则各分区[1, pop_i-1]之间
    p_full = 0.33
    if random.random() < p_full:
        return pop_counts[:]
    samples = []
    for pop in pop_counts:
        if pop <= 1:
            samples.append(1)
        else:
            samples.append(random.randint(1, pop - 1))
    return samples

def gen_names(sample_size: int, prefix: str = 'a') -> List[str]:
    return [f'{prefix}{i + 1}' for i in range(sample_size)]

def all_true(n: int) -> List[bool]:
    return [True for _ in range(n)]

def list_sum(lst: List[int]) -> int:
    s = 0
    for x in lst:
        s += int(x)
    return s

def format_subarea_info(labels: List[str], pop: List[int], samp: List[int], prop_name: str) -> List[str]:
    out = []
    for i in range(len(labels)):
        out.append(f'{labels[i]} 总数{pop[i]} 抽样{samp[i]} 观测均为{prop_name}')
    return out

# ----------------------------
# 规则生成与渲染（高级）
# ----------------------------

def _median(xs: List[int]) -> int:
    ys = sorted(xs[:])
    m = len(ys)
    if m % 2 == 1:
        return ys[m // 2]
    return (ys[m // 2 - 1] + ys[m // 2]) // 2

def gen_rules(subarea_num: int, population_by_area: List[int], sample_counts_by_area: List[int]) -> Dict:
    """
    随机生成多层规则：
    - type ∈ {'full','threshold','baseline','hybrid','tiered'}
    - threshold: tau_num/tau_den ∈ {(1,2),(2,3),(3,4)}
    - baseline: baseline_min ∈ [1,3]
    - hybrid: 同时要求threshold与baseline
    - tiered: pivot为总体中位数；pop<=pivot为小规模，走baseline_small；pop>pivot为大规模，走threshold
    - 关键分区 key_areas：最多2个，必须全覆盖
    - 全局覆盖 use_global ∈ {True,False}；g_num/g_den ∈ {(1,2),(3,5),(2,3)}
    - 非关键分区全覆盖配额 extra_full_nonkey ∈ {0,1}
    """
    rtype = random.choice(['full', 'threshold', 'baseline', 'hybrid', 'tiered'])
    tau_choices = [(1, 2), (2, 3), (3, 4)]
    tau_num, tau_den = random.choice(tau_choices)
    baseline_min = random.randint(1, 3)
    baseline_min_small = random.randint(1, 3)

    pivot = _median(population_by_area)

    # 关键分区数量不超过2，且不超过分区数-1
    key_count = 0 if subarea_num <= 3 else random.randint(0, min(2, subarea_num - 1))
    key_areas = sorted(random.sample(list(range(subarea_num)), key_count)) if key_count > 0 else []

    use_global = random.random() < 0.7
    g_num, g_den = random.choice([(1, 2), (3, 5), (2, 3)])

    # 非关键分区全覆盖配额：以一定概率为1，否则为0；需存在非关键分区
    nonkey_cnt = subarea_num - len(key_areas)
    extra_full_nonkey = 0
    if nonkey_cnt >= 1 and random.random() < 0.4:
        extra_full_nonkey = 1

    return {
        'type': rtype,
        'tau_num': tau_num,
        'tau_den': tau_den,
        'baseline_min': baseline_min,
        'baseline_min_small': baseline_min_small,
        'pivot': pivot,
        'key_areas': key_areas,
        'use_global': use_global,
        'g_num': g_num,
        'g_den': g_den,
        'extra_full_nonkey': extra_full_nonkey
    }

def format_rules_text(rules: Dict, labels: List[str]) -> List[str]:
    """
    以清晰中文文本解释规则（不暴露生成逻辑）：
    - 定义 覆盖率/全覆盖/基线不足处理
    - 规则1 各分区一致性判据
    - 规则2 关键分区（如有则列出名称）
    - 规则2补充 非关键分区全覆盖配额（如启用则明确配额）
    - 规则3 全局覆盖（开启与否）
    - 规则4 归纳结论成立的充要条件
    """
    lines = []
    # 定义：覆盖率、全覆盖与基线不足处理
    lines.append('定义 样本覆盖率指某分区的抽样数除以该分区的总体数')
    lines.append('定义 全覆盖指某分区的样本覆盖率为1')
    lines.append('定义 基线不足时的处理 若某分区的总体数少于某条基线要求 以抽样至该分区全部个体视为达到该基线')

    rtype = rules.get('type', 'full')
    tau_num = int(rules.get('tau_num', 1))
    tau_den = int(rules.get('tau_den', 1))
    baseline_min = int(rules.get('baseline_min', 1))
    baseline_min_small = int(rules.get('baseline_min_small', 1))
    pivot = int(rules.get('pivot', 10))
    key_areas = rules.get('key_areas', [])
    use_global = bool(rules.get('use_global', False))
    g_num = int(rules.get('g_num', 1))
    g_den = int(rules.get('g_den', 1))
    extra_full_nonkey = int(rules.get('extra_full_nonkey', 0))

    if rtype == 'full':
        lines.append('规则1 每个分区的一致性判据为全覆盖 若某分区样本覆盖率达到一百百分比且样本均观测到性质P 则判定该分区所有天鹅具有性质P')
    elif rtype == 'threshold':
        lines.append(f'规则1 每个分区的一致性判据为门槛 若某分区样本覆盖率至少为{tau_num}/{tau_den}且样本均观测到性质P 则判定该分区所有天鹅具有性质P')
    elif rtype == 'baseline':
        lines.append(f'规则1 每个分区的一致性判据为基线 若某分区至少抽样{baseline_min}只且样本均观测到性质P 则判定该分区所有天鹅具有性质P 若该分区总体数不足该基线 则以全覆盖视为满足基线')
    elif rtype == 'hybrid':
        lines.append(f'规则1 每个分区采用混合判据 同时满足至少抽样{baseline_min}只且样本覆盖率至少为{tau_num}/{tau_den}且样本均观测到性质P 才判定该分区所有天鹅具有性质P 若该分区总体数不足该基线 则以全覆盖视为满足基线')
    else:
        lines.append(f'规则1 分区按规模分层 小规模分区定义为总体不超过{pivot}只 大规模分区定义为总体超过{pivot}只 小规模分区采用基线判据 至少抽样{baseline_min_small}只且样本均观测到性质P 若该分区总体数不足该基线 则以全覆盖视为满足基线 大规模分区采用门槛判据 覆盖率至少为{tau_num}/{tau_den}且样本均观测到性质P 则判定该分区所有天鹅具有性质P')

    if key_areas:
        key_names = [labels[i] for i in key_areas]
        lines.append(f'规则2 关键分区必须全覆盖 本次关键分区为{"，".join(key_names)}')
    else:
        lines.append('规则2 本次未设关键分区')

    if extra_full_nonkey > 0:
        lines.append(f'规则2补充 非关键分区中至少有{extra_full_nonkey}个分区需要达到全覆盖')

    if use_global:
        lines.append(f'规则3 全局覆盖要求 总抽样数至少达到全体天鹅总数的{g_num}/{g_den}')
    else:
        lines.append('规则3 本次无全局覆盖要求')

    lines.append('规则4 当且仅当所有分区均满足一致性判据 且满足规则2与规则2补充（如有）以及规则3的要求时 论证类型为[[A]] 否则论证类型为[[B]]')
    return lines

# ----------------------------
# 解题操作符
# ----------------------------

def _ceil_mul_frac(pop: int, num: int, den: int) -> int:
    return (int(pop) * int(num) + int(den) - 1) // int(den)

def _need_min_by_area(i: int, pop: int, rules: Dict) -> int:
    rtype = rules.get('type', 'full')
    tau_num = int(rules.get('tau_num', 1))
    tau_den = int(rules.get('tau_den', 1))
    baseline_min = int(rules.get('baseline_min', 1))
    baseline_min_small = int(rules.get('baseline_min_small', baseline_min))
    pivot = int(rules.get('pivot', pop))
    if rtype == 'full':
        return int(pop)
    elif rtype == 'threshold':
        return _ceil_mul_frac(pop, tau_num, tau_den)
    elif rtype == 'baseline':
        return min(int(pop), baseline_min)
    elif rtype == 'hybrid':
        return min(int(pop), max(_ceil_mul_frac(pop, tau_num, tau_den), baseline_min))
    else:
        # tiered
        if int(pop) <= pivot:
            return min(int(pop), baseline_min_small)
        return _ceil_mul_frac(pop, tau_num, tau_den)

def classify_argument_dynamic(sample_counts_by_area: List[int], population_by_area: List[int], rules: Dict) -> str:
    n = len(population_by_area)
    if n != len(sample_counts_by_area) or n == 0:
        return '[[B]]'

    # 关键分区必须全覆盖
    key_areas = rules.get('key_areas', [])
    for idx in key_areas:
        if idx < 0 or idx >= n:
            return '[[B]]'
        if int(sample_counts_by_area[idx]) != int(population_by_area[idx]):
            return '[[B]]'

    # 分区一致性判据
    for i in range(n):
        s = int(sample_counts_by_area[i])
        p = int(population_by_area[i])
        need = _need_min_by_area(i, p, rules)
        if s < need:
            return '[[B]]'

    # 非关键分区全覆盖配额（如启用）
    extra_full_nonkey = int(rules.get('extra_full_nonkey', 0))
    if extra_full_nonkey > 0:
        nonkey_set = {i for i in range(n)} - set(key_areas)
        full_nonkey = sum(1 for i in nonkey_set if int(sample_counts_by_area[i]) == int(population_by_area[i]))
        if full_nonkey < extra_full_nonkey:
            return '[[B]]'

    # 全局覆盖要求
    use_global = bool(rules.get('use_global', False))
    if use_global:
        g_num = int(rules.get('g_num', 1))
        g_den = int(rules.get('g_den', 1))
        total_pop = list_sum(population_by_area)
        total_samp = list_sum(sample_counts_by_area)
        req = _ceil_mul_frac(total_pop, g_num, g_den)
        if total_samp < req:
            return '[[B]]'

    return '[[A]]'

def symbolise_argument(sample_names: List[str], location: str, property_name: str) -> str:
    # 固定格式：[premise; conclusion]
    if not sample_names:
        s_repr = '样本集为空'
    elif len(sample_names) >= 2 and sample_names[0].startswith('a') and sample_names[-1].startswith('a'):
        s_repr = f'{sample_names[0]}…{sample_names[-1]}'
    else:
        s_repr = '、'.join(sample_names)
    premise = f'∀i∈样本集{s_repr} P(i)'
    conclusion = f'∀x∈{location} P(x)'
    return f'[{premise}; {conclusion}]'

def calc_missing_count_dynamic(sample_counts_by_area: List[int], population_by_area: List[int], rules: Dict) -> int:
    n = len(population_by_area)
    if n != len(sample_counts_by_area) or n == 0:
        return 0

    # 阶段1：满足各分区一致性判据的最少补充
    deficits = []
    stage1 = 0
    s_now = [int(x) for x in sample_counts_by_area]
    p_now = [int(x) for x in population_by_area]
    for i in range(n):
        need = _need_min_by_area(i, p_now[i], rules)
        deficit = max(0, need - s_now[i])
        deficits.append(deficit)
        stage1 += deficit

    s_after = [s_now[i] + deficits[i] for i in range(n)]

    # 阶段1b：满足非关键分区全覆盖配额（如启用）
    extra_full_nonkey = int(rules.get('extra_full_nonkey', 0))
    stage1b = 0
    if extra_full_nonkey > 0:
        key_areas = set(rules.get('key_areas', []))
        nonkey_indices = [i for i in range(n) if i not in key_areas]
        current_full_nonkey = sum(1 for i in nonkey_indices if s_after[i] == p_now[i])
        need_promote = max(0, extra_full_nonkey - current_full_nonkey)
        if need_promote > 0:
            costs = []
            for i in nonkey_indices:
                if s_after[i] < p_now[i]:
                    costs.append(p_now[i] - s_after[i])
            costs.sort()
            take = min(need_promote, len(costs))
            stage1b = sum(costs[:take])
            added = 0
            for i in nonkey_indices:
                if need_promote == 0:
                    break
                if s_after[i] < p_now[i]:
                    inc = p_now[i] - s_after[i]
                    s_after[i] = p_now[i]
                    added += inc
                    need_promote -= 1
            _ = added  # 与stage1b等价

    # 阶段2：满足全局覆盖要求的最少补充
    use_global = bool(rules.get('use_global', False))
    stage2 = 0
    if use_global:
        g_num = int(rules.get('g_num', 1))
        g_den = int(rules.get('g_den', 1))
        total_pop = list_sum(p_now)
        total_samp_after = list_sum(s_after)
        req = _ceil_mul_frac(total_pop, g_num, g_den)
        stage2 = max(0, req - total_samp_after)

    return stage1 + stage1b + stage2

def coverage_ratio(sample_size: int, total_swan_num: int) -> str:
    a = int(sample_size)
    b = int(total_swan_num)
    if b <= 0:
        return '0/1'
    def gcd(x: int, y: int) -> int:
        while y:
            x, y = y, x % y
        return x
    g = gcd(abs(a), abs(b))
    return f'{a // g}/{b // g}'

def validate_unique_solution(sample_counts_by_area: List[int], population_by_area: List[int], rules: Dict) -> bool:
    """
    唯一性验证：
    - 分类与最少补充值通过两个等价策略复核
    - 若分类为[[A]] 则最少补充应为0；若为[[B]] 则应>0
    - 覆核逻辑包含：一致性判据、关键分区全覆盖、非关键分区全覆盖配额、全局覆盖
    - 覆核 coverage_ratio 的既约性一致（防范回归）
    - 全过程线性时间
    """
    # 计算方案1
    c1 = classify_argument_dynamic(sample_counts_by_area, population_by_area, rules)
    m1 = calc_missing_count_dynamic(sample_counts_by_area, population_by_area, rules)

    # 方案2：手动分阶段重算（包含阶段1b配额）
    n = len(population_by_area)
    if n == 0 or n != len(sample_counts_by_area):
        return False

    s_now = [int(x) for x in sample_counts_by_area]
    p_now = [int(x) for x in population_by_area]

    # 阶段1：逐分区补足到一致性判据
    stage1 = 0
    s_after = []
    for i in range(n):
        need = _need_min_by_area(i, p_now[i], rules)
        extra = max(0, need - s_now[i])
        stage1 += extra
        s_after.append(s_now[i] + extra)

    # 阶段1b：提升非关键分区到全覆盖以满足配额
    stage1b = 0
    extra_full_nonkey = int(rules.get('extra_full_nonkey', 0))
    if extra_full_nonkey > 0:
        key_areas = set(rules.get('key_areas', []))
        nonkey_indices = [i for i in range(n) if i not in key_areas]
        current_full_nonkey = sum(1 for i in nonkey_indices if s_after[i] == p_now[i])
        need_promote = max(0, extra_full_nonkey - current_full_nonkey)
        if need_promote > 0:
            costs = []
            for i in nonkey_indices:
                if s_after[i] < p_now[i]:
                    costs.append((p_now[i] - s_after[i], i))
            costs.sort()
            for k in range(min(need_promote, len(costs))):
                cost, idx = costs[k]
                stage1b += cost
                s_after[idx] = p_now[idx]

    # 阶段2：补足全局覆盖
    stage2 = 0
    if bool(rules.get('use_global', False)):
        g_num = int(rules.get('g_num', 1))
        g_den = int(rules.get('g_den', 1))
        total_pop = list_sum(p_now)
        req = _ceil_mul_frac(total_pop, g_num, g_den)
        current = list_sum(s_after)
        stage2 = max(0, req - current)

    m2 = stage1 + stage1b + stage2

    # 分类一致性检查
    if c1 == '[[A]]' and m1 != 0:
        return False
    if c1 == '[[B]]' and m1 <= 0:
        return False

    # 双重计算一致性
    if m1 != m2:
        return False

    # 覆盖率既约性一致（与 coverage_ratio 保持一致）
    a = list_sum(s_now)
    b = list_sum(p_now)
    if b <= 0:
        return False
    def _gcd(x: int, y: int) -> int:
        while y:
            x, y = y, x % y
        return x
    g = _gcd(abs(a), abs(b))
    expected = f'{a // g}/{b // g}'
    if coverage_ratio(a, b) != expected:
        return False

    return True