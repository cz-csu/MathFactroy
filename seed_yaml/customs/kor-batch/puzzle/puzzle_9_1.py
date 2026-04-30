# puzzle_9_5.py
# 自定义算子：用于生成乘积提示窗口、差值提示、规则开关与文本描述

import random

def prod_hint(min_val: int, max_val: int):
    """
    生成乘积提示窗口(low, high)，基于 A, B ∈ [min_val, max_val], 且 A < B：
    - 优先截取低端连续片段，避免把 A、B 推向过大数值导致与其他强约束冲突。
    - 覆盖比例在 75% ~ 90% 之间随机，增强挑战性与多样性。
    """
    if max_val < min_val + 1:
        # 至少需要两个不同值才能形成乘积
        base = max(2, min_val * (min_val + 1))
        return (base, base)
    products = sorted(set(a * b for a in range(min_val, max_val + 1) for b in range(a + 1, max_val + 1)))
    if not products:
        base = max(2, min_val * (min_val + 1))
        return (base, base)
    # 覆盖长度在 75%~90%间随机
    cover_ratio = random.uniform(0.75, 0.9)
    min_cover = max(int(len(products) * cover_ratio), min(6, len(products)))
    max_cover = len(products)
    if max_cover < min_cover:
        return (products[0], products[-1])
    cover = random.randint(min_cover, max_cover)
    start_idx = 0  # 锚定低端，降低无解概率
    low = products[start_idx]
    high = products[min(len(products) - 1, start_idx + cover - 1)]
    if low > high:
        low, high = products[0], products[-1]
    return (low, high)

def pick_diff(max_val: int):
    """
    自适应生成 |C - D| 的差值提示：
    - 上界限定在更易兼容的范围（不超过4），避免与整除、递增链条冲突。
    """
    upper = max(1, min(4, max_val - 8))
    return random.randint(1, upper)

def choose_parity():
    """
    旧版接口：返回 'even' 或 'odd'，保留以兼容。
    """
    return random.choice(['even', 'odd'])

def choose_parity_bool(prob_odd: float = 0.5):
    """
    以给定概率选择 F 是否为奇数。
    默认 50% 概率为奇数，提升可解性；题面会同步呈现所选奇偶。
    """
    return random.random() < prob_odd

def choose_even_policy():
    """
    加权选择A、B的偶性策略之一：
    - 'at_least_one': 至少一个为偶数（0.5）
    - 'exactly_one': 恰好一个为偶数（0.3）
    - 'A_only': 仅A为偶数且B为奇数（0.1）
    - 'B_only': 仅B为偶数且A为奇数（0.1）
    """
    r = random.random()
    if r < 0.5:
        return 'at_least_one'
    elif r < 0.8:
        return 'exactly_one'
    elif r < 0.9:
        return 'A_only'
    else:
        return 'B_only'

def choose_flag(p: float = 0.8):
    """
    以概率p返回True，用于控制某些可选规则的启用与否。
    """
    return random.random() < p

def q_high_calc(max_val: int):
    """
    计算整除乘子q的上界：至少为8，且与max_val相关，最大不超过42。
    """
    return max(8, min(42, 2 * max_val + 6))

def choose_title():
    """
    随机选择题目标题。
    """
    titles = [
        '航天器推力标定变体',
        '推进系统算式校准挑战',
        '飞行器推力参数求解任务',
        '推进模型等式约束解算',
        '结构载荷参数联立求解',
        '测试设备计量算式推断'
    ]
    return random.choice(titles)

def random_kB():
    """
    随机选择加权系数kB，取2或3以增强变体多样性。
    """
    return random.choice([2, 3])

def build_rules_text(min_val, max_val, q_low, q_high,
                     enable_prod_hint, prod_low, prod_high,
                     even_policy, f_is_odd, cd_diff, enable_factor_order,
                     enable_q_parity_link, kB):
    """
    生成题面中显示的规则文本，严格与启用的约束一致。
    """
    items = []
    # 基本范围与不重复
    items.append(f'取值范围 六个数字均属于从{min_val}到{max_val}的闭区间并且彼此不同')
    # 分母与整除
    items.append(f'分母条件 E不小于2且C加D等于E乘以q其中q为整数并位于从{q_low}到{q_high}')
    # A,B偶性策略
    if even_policy == 'at_least_one':
        items.append('偶性策略 A与B中至少有一个是偶数')
    elif even_policy == 'exactly_one':
        items.append('偶性策略 A与B中恰好有一个是偶数')
    elif even_policy == 'A_only':
        items.append('偶性策略 仅A为偶数且B为奇数')
    else:
        items.append('偶性策略 仅B为偶数且A为奇数')
    # F奇偶
    if f_is_odd:
        items.append('奇偶提示 F为奇数')
    else:
        items.append('奇偶提示 F为偶数')
    # 乘积提示
    if enable_prod_hint:
        items.append(f'乘法提示 A乘以B的乘积介于{prod_low}与{prod_high}')
    # 全局顺序去同构
    if enable_factor_order:
        items.append('去同构 全局顺序 A小于B小于E小于C小于D小于F')
    # C与D差值
    if cd_diff is not None and cd_diff >= 1:
        items.append(f'差值提示 C与D的差等于{cd_diff}')
    # q与F奇偶关联
    if enable_q_parity_link:
        items.append('关联提示 当F为奇数时q为奇数否则q为偶数')
    # 加权结构提示（具体数值在题目后续加密提示中给出）
    items.append(f'加权结构 我们会给出A加上{kB}倍的B减去C的固定值作为加密提示')
    # 编号并合并
    return '\n'.join([f'{i+1} ' + t for i, t in enumerate(items)])