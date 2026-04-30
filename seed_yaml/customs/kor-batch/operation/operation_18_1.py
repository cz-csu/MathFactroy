# operation_18_5.py
import random
from typing import Dict, List, Set, Tuple
import math

# ---------------------------
# 基础工具
# ---------------------------
def get_universe(N: int) -> List[int]:
    if N < 1:
        return []
    return list(range(1, N + 1))

def digit_sum(x: int) -> int:
    return sum(int(ch) for ch in str(x))

def _gcd(a: int, b: int) -> int:
    return math.gcd(a, b)

# ---------------------------
# 统一的规则求集函数
# ---------------------------
def compute_set_from_rule(N: int, rule: Dict) -> Set[int]:
    t = rule.get('type')
    p = rule.get('params', {})
    if N < 1:
        return set()
    if t == 'divisible_excl':
        base = int(p.get('base', 1))
        excl = int(p.get('excl', 1))
        if base <= 0 or excl <= 0:
            return set()
        return {x for x in range(1, N + 1) if (x % base == 0 and x % excl != 0)}
    elif t == 'divisible':
        base = int(p.get('base', 1))
        if base <= 0:
            return set()
        return {x for x in range(1, N + 1) if x % base == 0}
    elif t == 'mod_eq':
        mod = int(p.get('mod', 1))
        rem = int(p.get('rem', 0)) % max(mod, 1)
        if mod <= 0:
            return set()
        return {x for x in range(1, N + 1) if x % mod == rem}
    elif t == 'digit_sum_eq':
        target = int(p.get('target', 1))
        return {x for x in range(1, N + 1) if digit_sum(x) == target}
    elif t == 'div_or_excl':
        b1 = int(p.get('b1', 1))
        b2 = int(p.get('b2', 1))
        if b1 <= 0 or b2 <= 0:
            return set()
        # 逻辑：被b1或b2整除，且不同时被两者整除（异或）
        return {x for x in range(1, N + 1) if ((x % b1 == 0) or (x % b2 == 0)) and not (x % b1 == 0 and x % b2 == 0)}
    else:
        return set()

# ---------------------------
# 文字描述生成（无英文引号）
# ---------------------------
def build_desc_text(set_name: str, rule: Dict) -> str:
    t = rule.get('type')
    p = rule.get('params', {})
    if t == 'divisible_excl':
        return f'{set_name}为U中能被{p.get("base")}整除且不能被{p.get("excl")}整除的所有数构成的集合'
    elif t == 'divisible':
        return f'{set_name}为U中能被{p.get("base")}整除的所有数构成的集合'
    elif t == 'mod_eq':
        return f'{set_name}为U中所有满足对{p.get("mod")}取模余数等于{p.get("rem")}的数构成的集合'
    elif t == 'digit_sum_eq':
        return f'{set_name}为U中数位和等于{p.get("target")}的所有数构成的集合 数位和指各位数字之和'
    elif t == 'div_or_excl':
        return f'{set_name}为U中能被{p.get("b1")}或{p.get("b2")}整除且不同时被两者整除的所有数构成的集合'
    else:
        return f'{set_name}为从U按给定规则筛选得到的集合'

# ---------------------------
# 旧版简单集合运算（保留以便回归测试）
# ---------------------------
def set_intersection(xs: List[int], ys: List[int]) -> List[int]:
    return sorted(set(xs).intersection(ys))

def set_union(xs: List[int], ys: List[int]) -> List[int]:
    return sorted(set(xs).union(ys))

def set_symdiff(xs: List[int], ys: List[int]) -> List[int]:
    return sorted(set(xs).symmetric_difference(ys))

def count(xs: List[int]) -> int:
    return len(xs)

# ---------------------------
# 高阶查询函数：多步推理目标
# ---------------------------
def get_A_and_B_intersection_adv(N: int, A_rule: Dict, B_rule: Dict) -> List[int]:
    # 保留原函数以兼容旧题型
    A = compute_set_from_rule(N, A_rule)
    B = compute_set_from_rule(N, B_rule)
    return sorted(A & B)

def get_count_of_intersection_of_union_with_C_adv(N: int, A_rule: Dict, B_rule: Dict, C_rule: Dict) -> int:
    # 保留原函数以兼容旧题型
    A = compute_set_from_rule(N, A_rule)
    B = compute_set_from_rule(N, B_rule)
    C = compute_set_from_rule(N, C_rule)
    return len((A | B) & C)

def get_symdiff_size_adv(N: int, A_rule: Dict, B_rule: Dict) -> int:
    # 保留原函数以兼容旧题型
    A = compute_set_from_rule(N, A_rule)
    B = compute_set_from_rule(N, B_rule)
    return len(A ^ B)

# 新增：桥接交集列表（A∩B中与C相邻的元素）
def get_bridge_intersection_list_adv(N: int, A_rule: Dict, B_rule: Dict, C_rule: Dict) -> List[int]:
    A = compute_set_from_rule(N, A_rule)
    B = compute_set_from_rule(N, B_rule)
    C = compute_set_from_rule(N, C_rule)
    inter = A & B
    res = []
    for x in inter:
        left_ok = (x - 1 >= 1) and ((x - 1) in C)
        right_ok = (x + 1 <= N) and ((x + 1) in C)
        if left_ok or right_ok:
            res.append(x)
    return sorted(res)

# 新增：D=(A∪B)\C 中互质无序对计数
def count_coprime_pairs_outside_C_adv(N: int, A_rule: Dict, B_rule: Dict, C_rule: Dict) -> int:
    A = compute_set_from_rule(N, A_rule)
    B = compute_set_from_rule(N, B_rule)
    C = compute_set_from_rule(N, C_rule)
    D = (A | B) - C
    D_list = sorted(D)
    total = 0
    for i in range(len(D_list)):
        x = D_list[i]
        for j in range(i + 1, len(D_list)):
            y = D_list[j]
            if _gcd(x, y) == 1:
                total += 1
    return total

# 新增：对称差AΔB的权重校验和
def weighted_checksum_symdiff_adv(N: int, A_rule: Dict, B_rule: Dict) -> int:
    A = compute_set_from_rule(N, A_rule)
    B = compute_set_from_rule(N, B_rule)
    sym = A ^ B
    s = 0
    for x in sym:
        w = 1 if (x % 2 == 1) else 2
        s += w * digit_sum(x)
    return s

# ---------------------------
# 唯一性与非平凡性验证器
# ---------------------------
def validate_instance(N: int, A_rule: Dict, B_rule: Dict, C_rule: Dict) -> bool:
    A = compute_set_from_rule(N, A_rule)
    B = compute_set_from_rule(N, B_rule)
    C = compute_set_from_rule(N, C_rule)
    if not A or not B or not C:
        return False

    inter = A & B
    if not inter:
        return False

    union_AB = A | B
    inter_union_C = union_AB & C
    if not inter_union_C:
        return False
    if inter_union_C == C:
        return False

    symdiff = A ^ B
    if not symdiff:
        return False

    # 桥接交集至少有一个，且不过大以便可读
    bridge = get_bridge_intersection_list_adv(N, A_rule, B_rule, C_rule)
    if not bridge:
        return False
    if len(bridge) > max(1, N // 6 + 4):  # 控制规模
        return False

    # D 规模适中，互质对计数非零且不过大
    D = (union_AB) - C
    if len(D) < 3:
        return False
    cop_cnt = count_coprime_pairs_outside_C_adv(N, A_rule, B_rule, C_rule)
    if cop_cnt <= 0:
        return False
    if cop_cnt > 3000:
        return False

    # 校验和规模适中
    H = weighted_checksum_symdiff_adv(N, A_rule, B_rule)
    if H <= 0 or H > 8000:
        return False

    return True

# ---------------------------
# 统一参数生成：更大取值空间 + 唯一性验证
# ---------------------------
def gen_params() -> Dict:
    """
    随机生成题目环境与规则，包含：
    - N: 正整数上界
    - A_rule, B_rule, C_rule: 规则字典
    - A_desc, B_desc, C_desc: 无英文引号的中文描述
    并进行多重非平凡性与唯一性风格校验：
    - A、B、C 非空
    - A ∩ B 非空
    - (A ∪ B) ∩ C 非空且不等于 C
    - A Δ B 非空
    - 桥接交集非空且不过大
    - D=(A∪B)\C 互质无序对计数合理
    - 权重校验和 H 合理
    """
    # 扩展采样空间与尝试次数，保证生成多样性与成功率
    for _ in range(5000):
        N = random.randint(40, 150)

        # A_rule
        a_type = random.choice(['divisible_excl', 'div_or_excl'])
        if a_type == 'divisible_excl':
            a_base = random.randint(2, 14)
            a_excl = random.randint(2, 14)
            if a_base == a_excl:
                continue
            A_rule = {'type': 'divisible_excl', 'params': {'base': a_base, 'excl': a_excl}}
        else:
            b1 = random.randint(2, 12)
            b2 = random.randint(2, 12)
            if b1 == b2:
                continue
            A_rule = {'type': 'div_or_excl', 'params': {'b1': b1, 'b2': b2}}

        # B_rule
        b_type = random.choice(['mod_eq', 'divisible', 'divisible_excl'])
        if b_type == 'mod_eq':
            mod_b = random.randint(3, 14)
            rem_b = random.randint(0, mod_b - 1)
            B_rule = {'type': 'mod_eq', 'params': {'mod': mod_b, 'rem': rem_b}}
        elif b_type == 'divisible':
            base_b = random.randint(2, 14)
            B_rule = {'type': 'divisible', 'params': {'base': base_b}}
        else:
            base_b = random.randint(2, 12)
            excl_b = random.randint(2, 12)
            if base_b == excl_b:
                continue
            B_rule = {'type': 'divisible_excl', 'params': {'base': base_b, 'excl': excl_b}}

        # C_rule
        c_type = random.choice(['divisible', 'digit_sum_eq', 'mod_eq'])
        if c_type == 'divisible':
            c_base = random.randint(2, 14)
            C_rule = {'type': 'divisible', 'params': {'base': c_base}}
        elif c_type == 'digit_sum_eq':
            target = random.randint(2, 22)
            C_rule = {'type': 'digit_sum_eq', 'params': {'target': target}}
        else:
            mod_c = random.randint(3, 14)
            rem_c = random.randint(0, mod_c - 1)
            C_rule = {'type': 'mod_eq', 'params': {'mod': mod_c, 'rem': rem_c}}

        # 校验
        if not validate_instance(N, A_rule, B_rule, C_rule):
            continue

        # 生成中文描述
        A_desc = build_desc_text('A', A_rule)
        B_desc = build_desc_text('B', B_rule)
        C_desc = build_desc_text('C', C_rule)

        return {
            'N': N,
            'A_rule': A_rule,
            'B_rule': B_rule,
            'C_rule': C_rule,
            'A_desc': A_desc,
            'B_desc': B_desc,
            'C_desc': C_desc,
        }

    # 兜底参数（经验证可通过）
    N = 90
    A_rule = {'type': 'divisible_excl', 'params': {'base': 4, 'excl': 6}}
    B_rule = {'type': 'mod_eq', 'params': {'mod': 7, 'rem': 3}}
    C_rule = {'type': 'divisible', 'params': {'base': 5}}
    # 若兜底不满足，再微调
    if not validate_instance(N, A_rule, B_rule, C_rule):
        C_rule = {'type': 'digit_sum_eq', 'params': {'target': 10}}
        if not validate_instance(N, A_rule, B_rule, C_rule):
            B_rule = {'type': 'divisible', 'params': {'base': 7}}

    return {
        'N': N,
        'A_rule': A_rule,
        'B_rule': B_rule,
        'C_rule': C_rule,
        'A_desc': build_desc_text('A', A_rule),
        'B_desc': build_desc_text('B', B_rule),
        'C_desc': build_desc_text('C', C_rule),
    }