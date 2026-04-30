# logic_19_5.py
import random

def split_population(n, group_num):
    """
    将 n 切分为 group_num 组的容量列表，所有容量为正整数且总和为 n。
    随机性保证题目多样性。
    """
    if group_num <= 0 or n < group_num:
        group_num = max(1, min(n, group_num))
    remaining = n - group_num
    parts = [1] * group_num
    for _ in range(remaining):
        idx = random.randrange(group_num)
        parts[idx] += 1
    random.shuffle(parts)
    return parts

def gen_group_names(group_num):
    """生成组名列表 ['G1', 'G2', ...]"""
    return [f'G{i+1}' for i in range(group_num)]

def gen_A_counts(group_sizes):
    """
    为每组生成 A 的计数：
    - 以一定概率（约 50%）令所有组 A 为全员具备（即 U 前提成立）。
    - 其余情况随机令部分组出现非全员具备（避免显见线索），且不少于 60% 的覆盖。
    """
    if not group_sizes:
        return []
    make_all = random.random() < 0.5
    if make_all:
        return list(group_sizes)
    res = []
    for size in group_sizes:
        hi = max(0, size - 1)
        lo = max(0, int(size * 0.6))  # 不少于 60% 的覆盖
        if lo > hi:
            lo = hi
        val = random.randint(lo, hi)
        res.append(val)
    # 避免所有组恰好等于容量导致显见线索
    if all(res[i] == group_sizes[i] for i in range(len(group_sizes))):
        j = random.randrange(len(group_sizes))
        res[j] = max(0, res[j] - 1)
    return res

def gen_B_counts(group_sizes, min_B_ratio):
    """
    为每组生成 B 的计数（无明显不良反应），满足整体比例约束：
    - min_B_ratio 为百分数阈值（60~95），保证整体 B_count >= floor(n * min_B_ratio / 100)
    - 单组 B_count 在 [ceil(size * min_B_ratio/100), size] 范围内随机
    """
    if not group_sizes:
        return []
    res = []
    for size in group_sizes:
        lower = (size * min_B_ratio + 99) // 100  # 向上取整
        upper = size
        if lower > upper:
            lower = upper
        val = random.randint(lower, upper)
        res.append(val)
    return res

def sum_list(lst):
    """列表求和，避免在 YAML 中直接使用内置 sum。"""
    s = 0
    for v in lst:
        s += int(v)
    return s

def pick_u_target():
    """随机选择 U Generalization 的目标：'A' 或 'B'"""
    return random.choice(['A', 'B'])

def pick_p_target(u_target_label):
    """
    随机选择 P Generalization 的目标：'A' 或 'B'
    有一定概率与 U 相同，也有概率不同，增强题型多样性。
    """
    if random.random() < 0.5:
        return u_target_label
    return 'A' if u_target_label == 'B' else 'B'

def _ensure_counts(A_count, B_count, target_label):
    """工具：根据目标标签返回计数"""
    if target_label == 'A':
        return A_count
    elif target_label == 'B':
        return B_count
    else:
        raise ValueError('target_label must be A or B')

def compute_u_percent_target(A_count, B_count, n, target_label):
    """
    U-Generalization 针对 A 或 B：
    - 若样本全员具备（对应计数 == n），输出 100；
    - 否则输出 floor(计数 * 100 / n)。
    """
    if n <= 0:
        return 0
    c = _ensure_counts(A_count, B_count, target_label)
    if c == n:
        return 100
    return (c * 100) // n

def compute_p_percent_target(A_count, B_count, n, alpha, target_label):
    """
    P-Generalization（平滑估计）针对 A 或 B：
    floor((C + a) * 100 / (n + 2a))，其中 C 为目标计数。
    """
    if n < 0 or alpha < 0:
        return 0
    c = _ensure_counts(A_count, B_count, target_label)
    denom = n + 2 * alpha
    if denom <= 0:
        return 0
    return ((c + alpha) * 100) // denom

def fmt_percent_bracket(x):
    """格式化为 [[number%]]"""
    return f'[[{int(x)}%]]'

def fmt_list_bracket(lst):
    """格式化列表为 [[x1,x2,...]]（无空格）"""
    vals = ','.join(str(int(v)) for v in lst)
    return f'[[{vals}]]'

def build_symbolic_repr_mixed(n, A_count, B_count, alpha, u_target_label, p_target_label):
    """
    符号化表示：
    左半：[[IfU(U_target,n),then forall x in P,U_target(x)]]
    右半：[[IfP(P_target,P_count,n,a等于alpha),then Pr(P_target) approx (P_count+alpha)/(n+2alpha)]]
    """
    left = f'[[IfU({u_target_label},{n}),then forall x in P,{u_target_label}(x)]]'
    p_count = _ensure_counts(A_count, B_count, p_target_label)
    num = p_count + alpha
    den = n + 2 * alpha
    right = f'[[IfP({p_target_label},{p_count},{n},a等于{alpha}),then Pr({p_target_label}) approx {num}/{den}]]'
    return f'{left}===={right}'

# ---------- 线索文本构造：A 与 B ----------
def _clues_for_counts(groups, sizes, counts, label_char):
    """
    构造线索文本（不含花括号），依据组数选择不同线索集。
    返回多行字符串，供题干直接展示。
    在不改变可逆不变量的前提下，引入多模板表述以提升题型多样性：
    - 3组：提供相邻两组的合计与三组合计（等价唯一解）。
    - 4组：提供两两相邻合计、相邻差额与另一对相邻合计（等价唯一解）。
    """
    g = len(groups)
    lines = []
    # 标题行
    lines.append(f'关于性质{label_char}的线索如下')

    if g == 3:
        s12 = counts[0] + counts[1]
        s23 = counts[1] + counts[2]
        S = sum_list(counts)
        lines.append(f'{groups[0]}与{groups[1]}合计具备{label_char}的人数为 {s12} 人')
        lines.append(f'{groups[1]}与{groups[2]}合计具备{label_char}的人数为 {s23} 人')
        style = random.choice([0, 1])
        if style == 0:
            lines.append(f'{groups[0]}到{groups[2]}三组合计具备{label_char}的人数为 {S} 人')
        else:
            lines.append(f'{groups[0]}、{groups[1]}、{groups[2]}三组合计共有 {S} 人具备{label_char}')

    elif g == 4:
        s12 = counts[0] + counts[1]
        s23 = counts[1] + counts[2]
        d32 = counts[2] - counts[1]
        s34 = counts[2] + counts[3]
        lines.append(f'{groups[0]}与{groups[1]}合计具备{label_char}的人数为 {s12} 人')
        lines.append(f'{groups[1]}与{groups[2]}合计具备{label_char}的人数为 {s23} 人')
        style = random.choice([0, 1, 2])
        if d32 >= 0:
            if style == 0:
                lines.append(f'{groups[2]}比{groups[1]}多 {d32} 人具备{label_char}')
            elif style == 1:
                lines.append(f'在{groups[1]}与{groups[2]}之间，{groups[2]}较多 {d32} 人具备{label_char}')
            else:
                lines.append(f'{groups[1]}较{groups[2]}少 {d32} 人具备{label_char}')
        else:
            ad = abs(d32)
            if style == 0:
                lines.append(f'{groups[1]}比{groups[2]}多 {ad} 人具备{label_char}')
            elif style == 1:
                lines.append(f'在{groups[1]}与{groups[2]}之间，{groups[1]}较多 {ad} 人具备{label_char}')
            else:
                lines.append(f'{groups[2]}较{groups[1]}少 {ad} 人具备{label_char}')
        lines.append(f'{groups[2]}与{groups[3]}合计具备{label_char}的人数为 {s34} 人')

    else:
        # 理论上不会走到（题面限制在 3 或 4 组）
        lines.append('线索生成异常')

    return '\n'.join(lines)

def build_A_clues_text(groups, group_sizes, A_counts_by_group):
    """包装A的线索文本"""
    return _clues_for_counts(groups, group_sizes, A_counts_by_group, 'A')

def build_B_clues_text(groups, group_sizes, B_counts_by_group):
    """包装B的线索文本"""
    return _clues_for_counts(groups, group_sizes, B_counts_by_group, 'B')

# ---------- 唯一性验证 ----------
def _solve_from_clues(sizes, groups, label_char, counts_true):
    """
    根据题面线索的等式集（由真值计数生成）求解计数，
    返回解（列表）以及是否所有值均在边界内的布尔值。
    注意：此处以不变量（合计、差额、相邻合计）为基，以O(1)构造逆解。
    """
    g = len(groups)
    c = counts_true
    sol = [None] * g

    if g == 3:
        s12 = c[0] + c[1]
        s23 = c[1] + c[2]
        S = c[0] + c[1] + c[2]
        c2 = s12 + s23 - S
        c1 = s12 - c2
        c3 = S - c1 - c2
        sol = [c1, c2, c3]

    elif g == 4:
        s12 = c[0] + c[1]
        s23 = c[1] + c[2]
        d32 = c[2] - c[1]
        s34 = c[2] + c[3]
        # c3 = (s23 + d32)/2, c2 = (s23 - d32)/2, c1 = s12 - c2, c4 = s34 - c3
        if ((s23 + d32) % 2 != 0) or ((s23 - d32) % 2 != 0):
            return None, False
        c3 = (s23 + d32) // 2
        c2 = (s23 - d32) // 2
        c1 = s12 - c2
        c4 = s34 - c3
        sol = [c1, c2, c3, c4]

    else:
        # 非 3 或 4 组不在当前题型范围
        return None, False

    # 范围校验
    in_range = all(0 <= sol[i] <= sizes[i] for i in range(g))
    return sol, in_range

def validate_uniqueness(n, group_sizes, A_counts_by_group, B_counts_by_group, alpha, min_B_ratio=None):
    """
    一致性与唯一性校验：
    - 类型与范围：0<=A_i,B_i<=size_i，alpha>=0，n>0
    - B 的整体阈值：sum(B_i) >= floor(n * min_B_ratio / 100)
    - 由题面线索可唯一恢复每组A与B计数（线性方程组，O(1)求解）
    """
    # 基础校验
    if not isinstance(n, int) or n <= 0:
        return False
    if not isinstance(alpha, int) or alpha < 0:
        return False
    if not isinstance(group_sizes, list) or not isinstance(A_counts_by_group, list) or not isinstance(B_counts_by_group, list):
        return False
    if len(group_sizes) not in (3, 4):
        return False
    g = len(group_sizes)
    if len(A_counts_by_group) != g or len(B_counts_by_group) != g:
        return False
    if any(not isinstance(x, int) for x in A_counts_by_group + B_counts_by_group):
        return False
    if any(not isinstance(s, int) or s <= 0 for s in group_sizes):
        return False
    if any(A_counts_by_group[i] < 0 or A_counts_by_group[i] > group_sizes[i] for i in range(g)):
        return False
    if any(B_counts_by_group[i] < 0 or B_counts_by_group[i] > group_sizes[i] for i in range(g)):
        return False

    # B 全局阈值
    if isinstance(min_B_ratio, int):
        threshold = (n * min_B_ratio) // 100
        if sum_list(B_counts_by_group) < threshold:
            return False

    # 唯一性（由线索反推：只要不变量集合给定，逆解唯一）
    groups = [f'G{i+1}' for i in range(g)]
    A_sol, A_ok = _solve_from_clues(group_sizes, groups, 'A', A_counts_by_group)
    B_sol, B_ok = _solve_from_clues(group_sizes, groups, 'B', B_counts_by_group)
    if not A_ok or not B_ok:
        return False
    if A_sol != A_counts_by_group:
        return False
    if B_sol != B_counts_by_group:
        return False

    return True