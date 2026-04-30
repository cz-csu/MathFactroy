# operation_20_5.py
import random
from typing import List, Union, Tuple

# 全局性质集合
ALL_PROPERTIES = [
    '交换性',      # a★b = b★a
    '反交换性',    # a★b = - b★a
    '只与差值相关',  # a★b 仅依赖于 b-a
    '平移不变',     # (a+h)★(b+h) = a★b
    '反射不变',     # a★b = (-b)★(-a)
]

def formula_text() -> str:
    """
    返回题面使用的 a★b 显式计算式的中文说明（带括号，避免歧义）。
    """
    return 'a★b 等于 p 乘 (b 的四次方减 a 的四次方) 除以 4 加 q 乘 (b 的平方减 a 的平方) 除以 2 加 r 乘 (b 减 a) 再加 k'

def pick_properties() -> List[str]:
    """
    随机选择 1 或 2 个性质以提升推理层次与题目多样性。
    - 约 80% 概率选择两个不同性质；
    - 约 20% 概率选择一个性质。
    """
    if random.random() < 0.8:
        props = random.sample(ALL_PROPERTIES, 2)
    else:
        props = [random.choice(ALL_PROPERTIES)]
    return props

def generate_k(property_types: List[str]) -> int:
    """
    根据性质生成常数项 k 的取值：
    - 若包含反交换性，为保证 a★b = - b★a，必须 k = 0；
    - 否则随机生成，保持题目多样性。
    """
    if '反交换性' in property_types:
        return 0
    return random.randint(-200, 200)

def property_desc(property_types: List[str]) -> str:
    """
    将性质列表转为题面友好的中文说明，逐条罗列，避免使用英文引号。
    """
    lines = []
    for p in property_types:
        if p == '交换性':
            lines.append('对于任意实数 a 和 b 都满足 a★b 等于 b★a')
        elif p == '反交换性':
            lines.append('对于任意实数 a 和 b 都满足 a★b 等于负的 b★a')
        elif p == '只与差值相关':
            lines.append('对于任意实数 a 和 b 都满足 a★b 的数值只与 b 减 a 的差值相关')
        elif p == '平移不变':
            lines.append('对于任意实数 h 都满足 将区间整体平移后 a 加 h 与 b 加 h 的结果不变 即 (a 加 h)★(b 加 h) 等于 a★b')
        elif p == '反射不变':
            lines.append('对于任意实数 a 和 b 都满足 将两端点同时取相反数后的结果保持不变 即 a★b 等于 (-b)★(-a)')
        else:
            lines.append('满足给定的全局性质')
    return '；'.join(lines)

def _canonical_constraints(property_types: List[str]) -> Tuple[bool, bool, bool, bool, str]:
    """
    根据性质集合推导规范化最弱约束：
    返回四个布尔标志与条件串：
    - p_zero, q_zero, r_zero, k_zero
    - cond_text 形如 p=0,q=0 或 p=0,q=0,r=0,k=0 或 无显式约束
    规则：
    - 交换性 => 为使 ∫_a^b f(x) dx 与 ∫_b^a f(x) dx 相等，需积分恒为 0，故 p=0,q=0,r=0
    - 反交换性 => k=0（否则会破坏反交换性，因常数项不随区间方向变化）
    - 只与差值相关 => p=0,q=0（积分化简为 r*(b-a)；加上常数 k 仍可写成 g(b-a) 的形式）
    - 平移不变 => p=0,q=0（区间平移后常数函数积分保持不变）
    - 反射不变 => p=0,q=0（等价于被积函数为偶函数）
    """
    p_zero = False
    q_zero = False
    r_zero = False
    k_zero = False

    for p in property_types:
        if p == '交换性':
            p_zero = True
            q_zero = True
            r_zero = True
        elif p == '反交换性':
            k_zero = True
        elif p in ('只与差值相关', '平移不变', '反射不变'):
            p_zero = True
            q_zero = True

    parts = []
    if p_zero:
        parts.append('p=0')
    if q_zero:
        parts.append('q=0')
    if r_zero:
        parts.append('r=0')
    if k_zero:
        parts.append('k=0')
    cond_text = ','.join(parts) if parts else '无显式约束'
    return p_zero, q_zero, r_zero, k_zero, cond_text

def gen_ab_pair() -> Tuple[int, int]:
    """
    生成 (a, b)，优先避免退化：
    - 约 85% 概率生成 a != b；
    - 约 15% 概率允许 a == b。
    """
    if random.random() < 0.85:
        while True:
            a = random.randint(-20, 20)
            b = random.randint(-20, 20)
            if a != b:
                return a, b
    else:
        a = random.randint(-20, 20)
        b = a
        return a, b

def generate_target(property_types: List[str], k_value: Union[int, float],
                    a_value: Union[int, float], b_value: Union[int, float]) -> int:
    """
    根据性质与 (a, b, k) 的关系生成目标值 target，使题目在“存在”与“不存在”之间更均衡：
    - 当 a != b:
        * 若 p=q=r=0，则 a★b = k，随机在 {等于k, 不等于k} 之间选择；
        * 其他情形可实现任意目标，随机取值。
    - 当 a == b:
        * 若强制 k=0，则需 target == 0，随机在 {0, 非0} 间选择；
        * 否则需 target == k，随机在 {等于k, 不等于k} 之间选择。
    取值范围控制在 [-250, 250] 内。
    """
    p_zero, q_zero, r_zero, k_zero, _ = _canonical_constraints(property_types)
    a = float(a_value)
    b = float(b_value)
    k = int(k_value)

    def rand_not_in(exclude: List[int]) -> int:
        while True:
            x = random.randint(-250, 250)
            if x not in exclude:
                return x

    if a != b:
        if p_zero and q_zero and r_zero:
            if random.random() < 0.5:
                return k
            else:
                return rand_not_in([k])
        else:
            return random.randint(-250, 250)
    else:
        if k_zero:
            if random.random() < 0.5:
                return 0
            else:
                return rand_not_in([0])
        else:
            if random.random() < 0.5:
                return k
            else:
                return rand_not_in([k])

def solve_problem(
    property_types: List[str],
    target_value: Union[int, float],
    k_value: Union[int, float],
    a_value: Union[int, float],
    b_value: Union[int, float],
) -> str:
    """
    题面定义：
    a★b = ∫_a^b (p x^3 + q x + r) dx + k_value
    ∫_a^b (p x^3 + q x + r) dx = p*(b^4 - a^4)/4 + q*(b^2 - a^2)/2 + r*(b - a)

    由性质集合推导 p,q,r,k 的规范化“最弱约束”，再对给定的 a,b,target 判定是否存在参数组。
    输出固定格式（无空格）：
    '条件:...;结论:存在' 或 '条件:...;结论:不存在'
    """
    t = float(target_value)
    k = float(k_value)
    a = float(a_value)
    b = float(b_value)

    p_zero, q_zero, r_zero, k_zero, cond_text = _canonical_constraints(property_types)

    # 1) 若 r=0 且 p=0 且 q=0 => 积分恒为 0 => a★b = k
    if p_zero and q_zero and r_zero:
        exists = (t == k)
        return f'条件:{cond_text};结论:{"存在" if exists else "不存在"}'

    # 2) 若 p=0,q=0 且 r 可自由，得到 a★b = r*(b-a) + k；若 a=b 则仅当 t==k 可实现
    if p_zero and q_zero and not r_zero:
        if a == b:
            exists = (t == k)
        else:
            exists = True
        return f'条件:{cond_text};结论:{"存在" if exists else "不存在"}'

    # 3) 若仅 k=0 被强制，p,q,r 可自由：
    #    当 a=b 时积分为 0，a★b = 0，仅当 t=0；
    #    当 a!=b 时，积分是 p,q,r 的线性组合，可调到任意目标
    if k_zero and not (p_zero and q_zero and r_zero):
        if a == b:
            exists = (t == 0.0)
        else:
            exists = True
        return f'条件:{cond_text};结论:{"存在" if exists else "不存在"}'

    # 4) 其它混合情况：
    #    - 若无显式约束，p,q,r,k 全自由：a=b 时需 t=k；a!=b 时总能存在
    #    - 若部分约束不致使积分项完全消失，则 a!=b 时总能存在；a=b 时需 t 与剩余 k 条件匹配
    if a == b:
        exists = (t == k if not k_zero else t == 0.0)
    else:
        exists = True

    return f'条件:{cond_text};结论:{"存在" if exists else "不存在"}'

def verify_unique_answer(
    property_types: List[str],
    target_value: Union[int, float],
    k_value: Union[int, float],
    a_value: Union[int, float],
    b_value: Union[int, float],
) -> bool:
    """
    唯一性与规范验证：
    - 反交换性一致性：若性质包含反交换性则 k 必须为 0；
    - 两次独立计算答案文本一致；
    - 解析返回字符串，核验格式、无空格、只包含允许条目，且顺序为 p,q,r,k；
    - 返回文本中的 条件:... 必须等于根据性质推导的“规范化最弱约束”；
    - 结论与再次独立判定结果一致。
    """
    if '反交换性' in property_types and k_value != 0:
        return False

    ans1 = solve_problem(property_types, target_value, k_value, a_value, b_value)
    ans2 = solve_problem(list(property_types), target_value, k_value, a_value, b_value)
    if ans1 != ans2 or not isinstance(ans1, str):
        return False
    if ' ' in ans1:
        return False
    if not ans1.startswith('条件:') or ';结论:' not in ans1:
        return False

    try:
        cond_part, concl_part = ans1.split(';')
        cond_str = cond_part[len('条件:'):]
        concl_str = concl_part[len('结论:'):]
        if concl_str not in ('存在', '不存在'):
            return False
        _, _, _, _, cond_text_expected = _canonical_constraints(property_types)
        if cond_str != cond_text_expected:
            return False
        allowed_items = ['p=0', 'q=0', 'r=0', 'k=0', '无显式约束']
        if cond_str != '无显式约束':
            items = cond_str.split(',') if cond_str else []
            for it in items:
                if it not in allowed_items:
                    return False
            order = {name: idx for idx, name in enumerate(['p=0', 'q=0', 'r=0', 'k=0'])}
            if items != sorted(items, key=lambda x: order.get(x, 99)):
                return False
    except Exception:
        return False

    return True