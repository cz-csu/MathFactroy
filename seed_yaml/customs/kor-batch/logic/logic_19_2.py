# logic_19_1.py
# 自定义操作函数文件，供YAML中的custom_operator调用
import random
import re
import math

# ---------- 通用数值工具：常规四舍五入到整数百分比（半入） ----------
def _round_half_up_percentage(numer, denom):
    """
    以常规四舍五入（半入）方式将 numer/denom 转为 0..100 的整数百分比。
    denom <= 0 时返回 0。
    """
    try:
        n = float(numer)
        d = float(denom)
    except Exception:
        return 0
    if d <= 0:
        return 0
    val = 100.0 * n / d
    # 常规四舍五入（半入）：floor(x + 0.5)
    res = int(math.floor(val + 0.5 + 1e-12))
    if res < 0:
        res = 0
    if res > 100:
        res = 100
    return res

# ---------- U / P / C / S 计算核心 ----------
def u_proportion_percent(sample_n, class_size):
    """
    U泛化：观测样本中所有个体均具备属性A，则对同一总体做出全称断言。
    在题面前提完全满足的情况下，估计全体比例恒为100%。
    返回：形如 [[100%]]
    """
    return '[[100%]]'

def u_symbolization(attribute_label, population_symbol, n):
    """
    U泛化的符号化表达：
    IfU(A, n), then ∀x∈P, A(x)
    返回：形如 [[IfU(A,50),then∀x∈P,A(x)]]
    """
    return f'[[IfU({attribute_label},{int(n)}),then∀x∈{population_symbol},{attribute_label}(x)]]'

def u_partition_percent(group_sizes, total):
    """
    针对分组全覆盖且每个被核查的学生都具备属性A的情境，
    当所有分组覆盖的人数之和等于总体人数时，U泛化到全体，比例为100%。
    返回：形如 [[100%]]
    """
    if not isinstance(group_sizes, (list, tuple)):
        return '[[100%]]'
    try:
        s = sum(int(x) for x in group_sizes)
    except Exception:
        s = 0
    if s != int(total):
        # 题面设定为全覆盖，此处为保护，仍返回标准格式
        return '[[100%]]'
    return '[[100%]]'

def p_estimate_percent(success_k, sample_n):
    """
    P泛化：样本中成功数success_k，总样本量sample_n。
    估计总体比例 = 常规四舍五入（半入）的百分比。
    返回：形如 [[78%]]
    """
    p_int = _round_half_up_percentage(success_k, sample_n)
    return f'[[{p_int}%]]'

def pc_summary(success_k, sample_n, threshold_percent):
    """
    先用P泛化得到整数百分比，再依据阈值做C类推的倾向判断。
    输出统一格式：[[{P:xx%,C:likely}]] 或 [[{P:xx%,C:unlikely}]]
    """
    p_int = _round_half_up_percentage(success_k, sample_n)
    tag = 'likely' if p_int >= int(threshold_percent) else 'unlikely'
    return f'[[{{P:{p_int}%,C:{tag}}}]]'

def partition_sizes(total, groups):
    """
    将正整数 total 随机划分为 groups 个正整数之和。
    为了保证抽样步骤的可执行性，这里设定每一部分的最小值为 3。
    保证每一部分 >= 3 且总和为 total。
    """
    total = int(total)
    groups = int(groups)
    if groups <= 1:
        return [max(0, total)]
    # 保证总量足够分成每组至少3人
    min_each = 3
    base = min_each * groups
    if total < base:
        # 在本题参数范围内不会触发，但仍做保护：若不足，尽量均匀分配并将剩余置零
        parts = [1] * groups
        remain = total - groups
        i = 0
        while remain > 0:
            parts[i % groups] += 1
            remain -= 1
            i += 1
        return parts
    # 先为每组分配最小值，再随机分配剩余 total - base
    remain = total - base
    parts = [min_each] * groups
    if remain == 0:
        return parts
    # 随机把剩余量分配到各组
    for _ in range(remain):
        idx = random.randint(0, groups - 1)
        parts[idx] += 1
    random.shuffle(parts)
    return parts

# ---------- U+P融合的分组混合估计 ----------
def u_partition_mixed_percent(group_sizes, sample_partial, success_partial, total):
    """
    分组混合情境：
    - 前 g-1 个分组为全覆盖且每位学生都具备属性A；
    - 最后一组仅抽样 sample_partial 人，其中 success_partial 人具备该属性；
    估计最后一组具备属性人数 = round_half_up( last_size * (success_partial / sample_partial) )
    总估计具备属性人数 = sum(first g-1 groups) + 该估计值
    最终百分比 = round_half_up( 总估计具备属性人数 / total )，返回 [[xx%]]
    """
    try:
        sizes = [int(x) for x in group_sizes]
        if len(sizes) < 2:
            # 不足两组则退化为全覆盖
            return u_partition_percent(group_sizes, total)
        last = sizes[-1]
        full_sum = sum(sizes[:-1])  # 前面全覆盖分组的人数之和
        sp = int(sample_partial)
        sk = int(success_partial)
        if sp <= 0 or last <= 0:
            est_last = 0
        else:
            # 对最后一组进行比例估计并四舍五入到整数
            est_last_float = last * (sk / float(sp))
            est_last = int(math.floor(est_last_float + 0.5 + 1e-12))
            if est_last < 0:
                est_last = 0
            if est_last > last:
                est_last = last
        positive = full_sum + est_last
        p_int = _round_half_up_percentage(positive, int(total))
        return f'[[{p_int}%]]'
    except Exception:
        return '[[0%]]'

def u_partition_mixed_count(group_sizes, sample_partial, success_partial):
    """
    分组混合情境下输出具备属性人数的估计值（整数）：
    返回：形如 [[number]]
    """
    try:
        sizes = [int(x) for x in group_sizes]
        if len(sizes) < 2:
            return f'[[{sum(sizes)}]]'
        last = sizes[-1]
        full_sum = sum(sizes[:-1])
        sp = int(sample_partial)
        sk = int(success_partial)
        if sp <= 0 or last <= 0:
            est_last = 0
        else:
            est_last_float = last * (sk / float(sp))
            est_last = int(math.floor(est_last_float + 0.5 + 1e-12))
            if est_last < 0:
                est_last = 0
            if est_last > last:
                est_last = last
        positive = full_sum + est_last
        return f'[[{positive}]]'
    except Exception:
        return '[[0]]'

# ---------- 答案格式校验器 ----------
def format_validator_percent(ans):
    """
    检查百分比答案格式：形如 [[100%]] 且 0<=值<=100
    """
    if not isinstance(ans, str):
        return False
    m = re.fullmatch(r'\[\[\d{1,3}%\]\]', ans)
    if not m:
        return False
    try:
        val = int(ans[2:-3])
    except Exception:
        return False
    return 0 <= val <= 100

def format_validator_symbol(ans, attribute_label, population_symbol, n):
    """
    检查U泛化符号化表达的格式与关键片段是否一致。
    目标格式：[[IfU(A,50),then∀x∈P,A(x)]]
    """
    if not isinstance(ans, str):
        return False
    if not ans.startswith('[[IfU(') or not ans.endswith(')]]'):
        return False
    core = f'IfU({attribute_label},{int(n)}),then∀x∈{population_symbol},{attribute_label}(x)'
    return ans == f'[[{core}]]'

def format_validator_pc(ans):
    """
    检查组合答案格式：[[{P:xx%,C:likely}]] 或 [[{P:xx%,C:unlikely}]]
    """
    if not isinstance(ans, str):
        return False
    m = re.fullmatch(r'\[\[\{P:\d{1,3}%,C:(likely|unlikely)\}\]\]', ans)
    if not m:
        return False
    nums = re.findall(r'\d{1,3}', ans)
    if not nums:
        return False
    num = int(nums[0])
    return 0 <= num <= 100

def format_validator_score(ans):
    """
    检查综合评分输出格式：[[{S:xx%,C:(accept|review|reject)}]]
    """
    if not isinstance(ans, str):
        return False
    m = re.fullmatch(r'\[\[\{S:\d{1,3}%,C:(accept|review|reject)\}\]\]', ans)
    if not m:
        return False
    nums = re.findall(r'\d{1,3}', ans)
    if not nums:
        return False
    num = int(nums[0])
    return 0 <= num <= 100

def format_validator_int(ans):
    """
    检查整数答案格式：形如 [[123]]
    """
    if not isinstance(ans, str):
        return False
    m = re.fullmatch(r'\[\[\d+\]\]', ans)
    return m is not None

# ---------- 扩展随机化辅助函数 ----------
def rand_label():
    """
    随机生成单个大写字母标签 A-Z
    """
    return chr(random.randint(65, 90))

def rand_population_symbol():
    """
    在 P Q R 中随机选取总体符号
    """
    return random.choice(['P', 'Q', 'R'])

def rand_success_k(sample_n_P):
    """
    成功数在 [ceil(0.4*n), n-1] 范围内随机，避免极端0或100%
    """
    n = int(sample_n_P)
    lo = int(math.ceil(0.4 * n))
    hi = n - 1
    if hi < lo:
        lo = max(0, hi)
    return random.randint(lo, hi) if hi >= lo else hi

def rand_sample_n_for_group(group_size):
    """
    针对分组的最后一组大小，随机生成抽样样本量：
    范围约为 [max(3, ceil(0.3*size)), min(size-1, max(3, ceil(0.7*size)))]
    """
    g = int(group_size)
    if g <= 3:
        return max(1, g - 1)
    lo = max(3, int(math.ceil(0.3 * g)))
    hi = min(g - 1, max(3, int(math.ceil(0.7 * g))))
    if hi < lo:
        lo = max(1, min(lo, g - 1))
        hi = max(1, min(hi, g - 1))
    return random.randint(lo, hi) if hi >= lo else max(1, min(hi, g - 1))

def join_int_list(lst):
    """
    将整数列表转为逗号分隔的纯文本
    """
    try:
        return ', '.join([str(int(x)) for x in lst])
    except Exception:
        return ', '.join([str(x) for x in lst])

def compose_explain_text():
    """
    构造题目规则说明文本，避免使用英文引号与花括号。
    """
    u_variants = [
        'U泛化指当已核查的样本全部具备某属性时将该属性推广到同一总体的每个个体',
        'U泛化表示样本中所有个体都满足属性时可以对总体做全称断言'
    ]
    p_variants = [
        'P泛化指依据样本比例对总体比例进行估计并以整数百分比输出',
        'P泛化表示用样本中的占比近似作为总体占比的估计值按整数百分比呈现'
    ]
    c_variants = [
        'C类推指设定一个阈值当估计比例不低于该阈值则判断为 likely 否则为 unlikely',
        'C类推表示以阈值为界估计比例达到或超过该阈值为 likely 未达到为 unlikely'
    ]
    s_variants = [
        '综合评分将U与P两类信息按给定权重线性合成并以双阈值进行分段决策',
        '综合评分通过权重融合U的强度与P的估计值再依据双阈值给出分类'
    ]
    u_text = random.choice(u_variants)
    p_text = random.choice(p_variants)
    c_text = random.choice(c_variants)
    s_text = random.choice(s_variants)
    return f'{u_text} {p_text} {c_text} {s_text}'

# ---------- 综合评分与唯一性保障 ----------
def composite_score(success_k, sample_n, weight_u_percent, band_low, band_high):
    """
    计算综合评分：
    U强度设为100，P比例为常规四舍五入（半入）到整数百分比。
    S = round_half_up((weight_u_percent*100 + (100 - weight_u_percent)*P_int) / 100)
    分类：
      - S >= band_high => accept
      - band_low <= S < band_high => review
      - S < band_low => reject
    返回：[[{S:xx%,C:accept|review|reject}]]
    """
    w_u = int(weight_u_percent)
    p_int = _round_half_up_percentage(success_k, sample_n)
    s_val = (w_u * 100 + (100 - w_u) * p_int) / 100.0
    S = int(math.floor(s_val + 0.5 + 1e-12))
    if S < 0:
        S = 0
    if S > 100:
        S = 100
    bl = int(band_low)
    bh = int(band_high)
    if S >= bh:
        tag = 'accept'
    elif S >= bl:
        tag = 'review'
    else:
        tag = 'reject'
    return f'[[{{S:{S}%,C:{tag}}}]]'

def min_success_for_accept(sample_n, weight_u_percent, band_high):
    """
    在综合评分规则下，为达到 accept 结论的最少成功人数（整数）。
    采用穷举扫描 0..sample_n，使用四舍五入（半入）与权重规则。
    返回：形如 [[k]]
    """
    n = int(sample_n)
    w_u = int(weight_u_percent)
    bh = int(band_high)
    best = n  # 最大成功人数
    for k in range(0, n + 1):
        p_int = _round_half_up_percentage(k, n)
        s_val = (w_u * 100 + (100 - w_u) * p_int) / 100.0
        S = int(math.floor(s_val + 0.5 + 1e-12))
        if S >= bh:
            best = k
            break
    return f'[[{best}]]'

def uniqueness_guard_params(sample_n, class_size, hs_class_size, group_sizes,
                            sample_n_P, success_k, threshold_percent,
                            weight_u_percent, band_low, band_high,
                            partial_sample_n, partial_success_k, group_num):
    """
    常数时间的唯一性与一致性检查：
    - 分组和为总体，且 len(group_sizes) == group_num 且 group_num >= 2
    - 样本量与总体量关系合理
    - 成功数范围合理
    - 权重与双阈值在合理边界内且 band_high > band_low
    - 阈值在 0..100
    - 混合情境参数：0 < partial_sample_n < last_group_size 且 0 <= partial_success_k <= partial_sample_n
    返回 True/False
    """
    try:
        if not isinstance(group_sizes, (list, tuple)):
            return False
        if sum(int(x) for x in group_sizes) != int(hs_class_size):
            return False
        if int(group_num) < 2:
            return False
        if len(group_sizes) != int(group_num):
            return False
    except Exception:
        return False

    if int(sample_n) >= int(class_size):
        return False

    if int(success_k) < 0 or int(success_k) > int(sample_n_P):
        return False

    w_u = int(weight_u_percent)
    bl = int(band_low)
    bh = int(band_high)
    if not (0 <= w_u <= 100):
        return False
    if not (0 <= bl <= 100 and 0 <= bh <= 100):
        return False
    if not (bh > bl):
        return False

    t = int(threshold_percent)
    if not (0 <= t <= 100):
        return False

    try:
        last_size = int(group_sizes[-1])
    except Exception:
        return False
    ps = int(partial_sample_n)
    pk = int(partial_success_k)
    if not (ps > 0 and ps < last_size):
        return False
    if not (0 <= pk <= ps):
        return False

    return True