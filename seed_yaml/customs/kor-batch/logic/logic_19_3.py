# logic_19_5.py
import random
from typing import List, Tuple

# ========== 基础计算函数 ==========
def compute_u_rate(sample_size: int, sample_success_count: int) -> int:
    if sample_size <= 0:
        raise ValueError('sample_size must be positive')
    if sample_success_count < 0 or sample_success_count > sample_size:
        raise ValueError('sample_success_count must be within [0, sample_size]')
    return int(round((sample_success_count / sample_size) * 100))

def build_symbolic_generalization(sample_size: int) -> str:
    if sample_size <= 0:
        raise ValueError('sample_size must be positive')
    return f'IfU(A,{sample_size})->∀x∈P,A(x)'

def produce_u_and_symbolic(sample_size: int, sample_success_count: int) -> str:
    percent = compute_u_rate(sample_size, sample_success_count)
    symbolic = build_symbolic_generalization(sample_size)
    return f'[{percent}%]|{symbolic}'

# ========== 生成与推理基础 ==========
def generate_share_partition(zone_num: int) -> List[int]:
    """
    生成整型份额列表，总和为100，每项至少10（保证有代表性）。
    """
    if zone_num < 3 or zone_num > 8:
        raise ValueError('zone_num out of supported range')
    base = [10] * zone_num
    remain = 100 - 10 * zone_num
    for _ in range(remain):
        base[random.randrange(zone_num)] += 1
    random.shuffle(base)
    return base

def generate_sample_sizes(shares: List[int]) -> List[int]:
    """
    根据份额生成每个分区的样本量（整数），保证每个分区样本量在[22, 60]区间内，
    并与份额正相关（高份额倾向更大样本）。
    """
    sizes = []
    for s in shares:
        low = 22 + (s // 15)
        high = 60 - max(0, (20 - s) // 10)
        low = max(22, min(low, 55))
        high = max(low + 2, min(high, 60))
        n = random.randint(low, high)
        sizes.append(n)
    return sizes

def compute_rates_list(sample_sizes: List[int], success_counts: List[int]) -> List[int]:
    return [compute_u_rate(sample_sizes[i], success_counts[i]) for i in range(len(sample_sizes))]

def weighted_region_rate(rates_list: List[int], shares: List[int]) -> int:
    """
    加权总体准时率：sum(rate_i * share_i) / 100，四舍五入为整数百分数。
    """
    if len(rates_list) != len(shares):
        raise ValueError('rates_list and shares length mismatch')
    total = sum(r * s for r, s in zip(rates_list, shares))
    return int(round(total / 100))

def compute_weighted_sum_int(rates_list: List[int], shares: List[int]) -> int:
    """
    加权分子总和（未除以100）：sum(r_i * share_i) 的整数值。
    """
    if len(rates_list) != len(shares):
        raise ValueError('rates_list and shares length mismatch')
    return sum(r * s for r, s in zip(rates_list, shares))

def get_u_zones(success_counts: List[int], sample_sizes: List[int], zones: List[str]) -> List[str]:
    return [zones[i] for i in range(len(zones)) if success_counts[i] == sample_sizes[i]]

# ========== 文本渲染与辅助 ==========
def build_symbolic_list(u_zone_names: List[str], zones: List[str], sample_sizes: List[int]) -> str:
    """
    输出满足U的分区符号化列表，固定格式：
    SYMS:Z1=IfU(A1,n1)->∀x∈P1,A1(x),Z2=IfU(A2,n2)->∀x∈P2,A2(x)
    A与P的索引按 zones 名称末尾数字映射，若无末尾数字则按出现次序补1..n。
    """
    def zone_index(name: str, default_idx: int) -> int:
        suffix = ''
        for ch in reversed(name):
            if ch.isdigit():
                suffix = ch + suffix
            else:
                break
        return int(suffix) if suffix != '' else default_idx

    name_to_idx = {}
    for i, z in enumerate(zones, start=1):
        name_to_idx[z] = zone_index(z, i)

    items = []
    for uz in u_zone_names:
        idx = name_to_idx.get(uz, 1)
        n_val = sample_sizes[zones.index(uz)]
        items.append(f'{uz}=IfU(A{idx},{n_val})->∀x∈P{idx},A{idx}(x)')
    return 'SYMS:' + ','.join(items)

def produce_answer_string(u_zone_names: List[str], zones: List[str], rates_list: List[int], region_rate: int) -> str:
    """
    生成固定格式字符串：
    U:Z1,Z2;Rates:Z1=100%,Z2=95%,Z3=90%;Region=95%
    按 zones 原始顺序输出 Rates。
    """
    u_part = 'U:' + ','.join(u_zone_names)
    rates_items = [f'{zones[i]}={rates_list[i]}%' for i in range(len(zones))]
    rates_part = 'Rates:' + ','.join(rates_items)
    region_part = f'Region={region_rate}%'
    return ';'.join([u_part, rates_part, region_part])

# ========== 规则模板随机化 ==========
def generate_rule_type() -> str:
    """
    随机选择规则类型：
    - 'exactly'：恰有K个分区U成立
    - 'at_least'：至少K个分区U成立
    """
    return random.choice(['exactly', 'at_least'])

def generate_min_u(zone_num: int) -> int:
    """
    随机生成K，范围为[1, min(3, zone_num-1)]，保证不超过分区数-1。
    """
    high = max(1, min(3, zone_num - 1))
    return random.randint(1, high)

def generate_region_target() -> int:
    """
    随机决定是否启用总体准时率下限：
    - 50%概率不启用（返回0）
    - 50%概率启用，阈值在[85, 97]
    """
    if random.random() < 0.5:
        return 0
    return random.randint(85, 97)

def render_policy_text(policy_type: str, min_u: int, threshold_percent: int, min_region_percent: int) -> str:
    """
    渲染政策文字描述，避免英文引号。
    """
    base = ''
    if policy_type == 'exactly':
        base = f'监管要求 恰有{min_u}个分区U成立 且其余分区样本准时率不低于{threshold_percent}%'
    else:
        base = f'监管要求 至少有{min_u}个分区U成立 且其余分区样本准时率不低于{threshold_percent}%'
    if min_region_percent > 0:
        base = base + f' 并且加权总体准时率不少于{min_region_percent}%'
    return base

# ========== 成功数生成与增强（修复：非U为份额最小集合） ==========
def _rate_from_count(n: int, k: int) -> int:
    return compute_u_rate(n, k)

def _find_min_k_for_rate_at_least(n: int, target_rate: int) -> int:
    """
    在k < n的条件下，找到最小k使得round(k/n*100) >= target_rate。
    若target_rate >= 100，则返回n-1。
    """
    if target_rate >= 100:
        return max(0, n - 1)
    k = 0
    while k < n and _rate_from_count(n, k) < target_rate:
        k += 1
    if k >= n:
        k = n - 1
    return k

def generate_success_counts_generalized(sample_sizes: List[int],
                                        shares: List[int],
                                        policy_type: str,
                                        min_u: int,
                                        threshold_percent: int,
                                        min_region_percent: int) -> List[int]:
    """
    生成每个分区的准时个数，满足：
    - 非U分区恰好是份额最小的那些分区（并列按名称顺序靠前者）；
    - policy_type：
      'exactly'：恰有 min_u 个分区样本全部准时；
      'at_least'：至少 min_u 个分区样本全部准时（可多1-2个），但不超过 zone_num-1。
    - 非U分区样本准时个数在 [ceil(threshold% * n), n-1] 内；
    - 非U分区的准时率在名称顺序上严格递增；
    - 若 min_region_percent > 0，则基于 shares 做加权提升，最终验证由验证函数约束。
    """
    zone_num = len(sample_sizes)
    if len(shares) != zone_num:
        raise ValueError('shares length mismatch with sample_sizes')

    # 决定U数量
    if policy_type == 'exactly':
        u_count = min_u
    else:
        u_count = random.randint(min_u, min(zone_num - 1, min_u + 2))
    non_u_count = zone_num - u_count

    # 非U索引：份额最小的 non_u_count 个，ties 按索引靠前；最后按索引升序（名称顺序）
    indexed = list(enumerate(shares))
    indexed.sort(key=lambda x: (x[1], x[0]))
    non_u_indices = [idx for idx, _ in indexed[:non_u_count]]
    non_u_indices_sorted = sorted(non_u_indices)
    u_indices = [i for i in range(zone_num) if i not in non_u_indices_sorted]

    counts = [0] * zone_num
    # U分区为满额
    for i in u_indices:
        counts[i] = sample_sizes[i]

    # 初始：非U分区在阈值到 n-1 随机，随后会强制递增
    for i in non_u_indices_sorted:
        n = sample_sizes[i]
        # 最小成功个数，保证率不低于 threshold_percent
        low_k = (threshold_percent * n + 99) // 100
        high_k = max(0, n - 1)
        if low_k > high_k:
            # 极端情况下下限超过上限，尽量回退
            low_k = max(0, min(n - 2, low_k))
        if low_k > high_k:
            low_k, high_k = 0, n - 1
        counts[i] = random.randint(low_k, high_k)

    # 若要求总体下限，则尝试提升非U以满足总体阈值：优先提升份额较大的非U（加权贡献更大）
    if min_region_percent > 0 and non_u_count > 0:
        attempts = 0
        while attempts < 2000:
            attempts += 1
            rates = compute_rates_list(sample_sizes, counts)
            cur_region_rate = weighted_region_rate(rates, shares)
            if cur_region_rate >= min_region_percent:
                break
            # 选择份额最大的非U分区提升（且尚未达到 n-1）
            # 为避免破坏递增关系，优先从“名称顺序最后”的非U开始提升
            non_u_sorted_by_share_desc = sorted(non_u_indices_sorted, key=lambda i: (shares[i], i), reverse=True)
            progressed = False
            for idx in reversed(non_u_sorted_by_share_desc):
                n = sample_sizes[idx]
                if counts[idx] < n - 1:
                    counts[idx] += 1
                    progressed = True
                    break
            if not progressed:
                break  # 已无法再提升

    # 最终强制非U在名称顺序上严格递增（通过最小增量提升），同时不低于阈值、不超过99
    prev_rate = -1
    for idx in non_u_indices_sorted:
        n = sample_sizes[idx]
        cur_rate = _rate_from_count(n, counts[idx])
        target_rate = min(99, max(cur_rate, prev_rate + 1))
        # 阈值下界
        target_threshold_rate = ((threshold_percent * n + 99) // 100)
        # 转换为率下界的整数百分数：找到满足两者的最小 k
        target_rate = max(target_rate, _rate_from_count(n, target_threshold_rate))
        new_k = _find_min_k_for_rate_at_least(n, target_rate)
        counts[idx] = min(new_k, n - 1)
        prev_rate = _rate_from_count(n, counts[idx])

    return counts

# ========== 非U相关的可见线索与答案格式 ==========
def get_non_u_zones_sorted(zones: List[str], u_zone_names: List[str]) -> List[str]:
    u_set = set(u_zone_names)
    return [z for z in zones if z not in u_set]

def get_non_u_rates_sorted(zones: List[str], rates_list: List[int], u_zone_names: List[str]) -> List[int]:
    u_set = set(u_zone_names)
    return [rates_list[i] for i, z in enumerate(zones) if z not in u_set]

def get_non_u_shares_sorted(zones: List[str], shares: List[int], u_zone_names: List[str]) -> List[int]:
    u_set = set(u_zone_names)
    return [shares[i] for i, z in enumerate(zones) if z not in u_set]

def compute_deltas(non_u_rates_sorted: List[int]) -> List[int]:
    if len(non_u_rates_sorted) <= 1:
        return []
    deltas = []
    for i in range(len(non_u_rates_sorted) - 1):
        deltas.append(non_u_rates_sorted[i + 1] - non_u_rates_sorted[i])
    return deltas

def build_deltas_text(deltas: List[int]) -> str:
    if not deltas:
        return '无'
    return ','.join(str(x) for x in deltas)

def build_non_u_answer_string(non_u_zones_sorted: List[str], non_u_rates_sorted: List[int]) -> str:
    """
    固定格式：NonU:Z2=92%,Z4=95% 按分区名称顺序输出
    """
    pairs = [f'{non_u_zones_sorted[i]}={non_u_rates_sorted[i]}%' for i in range(len(non_u_zones_sorted))]
    return 'NonU:' + ','.join(pairs)

# ========== 一致性与唯一性校验 ==========
def validate_uniqueness(u_zone_names: List[str],
                        zones: List[str],
                        sample_sizes: List[int],
                        success_counts: List[int],
                        threshold_percent: int,
                        min_u: int,
                        policy_type: str,
                        region_rate: int,
                        min_region_percent: int) -> bool:
    """
    验证生成实例是否满足所选规则并保持数据一致性：
    - U数量满足policy_type要求；
    - 非U分区不得全部准时；
    - 非U分区准时率不低于threshold_percent；
    - 若启用总体阈值，则region_rate >= min_region_percent。
    """
    u_set = set(u_zone_names)
    if policy_type == 'exactly':
        if len(u_set) != min_u:
            return False
    else:
        if len(u_set) < min_u:
            return False
        if len(u_set) >= len(zones):
            return False

    non_u_indices = [i for i, z in enumerate(zones) if z not in u_set]
    for i in non_u_indices:
        n = sample_sizes[i]
        k = success_counts[i]
        if k == n:
            return False
        rate = int(round((k / n) * 100))
        if rate < threshold_percent:
            return False

    if min_region_percent > 0 and region_rate < min_region_percent:
        return False

    return True

def _smallest_share_non_u_indices(shares: List[int], non_u_count: int) -> List[int]:
    """
    返回按照 shares 从小到大（并列按索引从小到大）的前 non_u_count 个索引。
    """
    indexed = list(enumerate(shares))
    indexed.sort(key=lambda x: (x[1], x[0]))
    return sorted([idx for idx, _ in indexed[:non_u_count]])

def validate_full_uniqueness(zones: List[str],
                             shares: List[int],
                             rates_list: List[int],
                             u_zone_names: List[str],
                             non_u_deltas: List[int],
                             weighted_sum_total: int,
                             threshold_percent: int,
                             sample_sizes: List[int]) -> bool:
    """
    公开线索的唯一性校验：
    - 非U分区数量 = len(zones) - len(u_zone_names)，且非U分区是份额最小的那些分区（并列名称靠前）；
    - 非U分区的准时率按名称顺序严格递增，相邻差值等于给出的non_u_deltas；
    - 基于 weighted_sum_total 与 U贡献可解出非U首个率r1，且唯一并为整数；
    - 解出全部非U率后，与真实rates_list一致；阈值下界满足。
    """
    zone_num = len(zones)
    u_set = set(u_zone_names)
    non_u_indices_sorted = [i for i, z in enumerate(zones) if z not in u_set]
    non_u_count = len(non_u_indices_sorted)
    expected_non_u_sorted = _smallest_share_non_u_indices(shares, non_u_count)
    if non_u_indices_sorted != expected_non_u_sorted:
        return False

    non_u_rates_sorted = [rates_list[i] for i in non_u_indices_sorted]
    deltas_calc = []
    for i in range(len(non_u_rates_sorted) - 1):
        deltas_calc.append(non_u_rates_sorted[i + 1] - non_u_rates_sorted[i])
    if deltas_calc != non_u_deltas:
        return False
    for i in range(len(non_u_rates_sorted) - 1):
        if not (non_u_rates_sorted[i + 1] > non_u_rates_sorted[i]):
            return False

    u_indices = [i for i in range(zone_num) if i not in non_u_indices_sorted]
    u_contrib = sum(shares[i] * 100 for i in u_indices)
    w_non_u = weighted_sum_total - u_contrib
    sum_shares_non_u = sum(shares[i] for i in non_u_indices_sorted)

    c = [0]
    for d in non_u_deltas:
        c.append(c[-1] + d)

    sum_w_c = sum(shares[non_u_indices_sorted[i]] * c[i] for i in range(non_u_count))
    denom = sum_shares_non_u
    if denom == 0:
        return False
    numer = w_non_u - sum_w_c
    if numer % denom != 0:
        return False
    r1 = numer // denom
    recon = [r1 + c[i] for i in range(non_u_count)]
    for j, idx in enumerate(non_u_indices_sorted):
        if recon[j] != rates_list[idx]:
            return False
        n = sample_sizes[idx]
        low_rate = int((threshold_percent * n + 99) // 100)
        if recon[j] < low_rate:
            return False
        if recon[j] >= 100:
            return False

    return True

# ========== 简单最小U校验 ==========
def check_syms_min(u_zone_names: List[str], policy_min_uzones: int) -> bool:
    """
    校验：满足U的分区数量不小于政策中要求的最小数量，且名称无重复。
    """
    if not isinstance(policy_min_uzones, int) or policy_min_uzones < 0:
        return False
    if len(u_zone_names) < policy_min_uzones:
        return False
    if len(set(u_zone_names)) != len(u_zone_names):
        return False
    return True