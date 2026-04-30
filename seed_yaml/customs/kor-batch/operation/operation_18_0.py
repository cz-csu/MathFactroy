# operation_18_0.py
# 自定义算子：用于构造参数化集合、过滤与映射以及答案的计算与校验（单大括号版）

from typing import List
import random

# ----------------------------
# 基础随机工具
# ----------------------------
def randint_pair_distinct(low: int, high: int) -> List[int]:
    """
    在区间[low, high]内随机返回两个不同的整数，顺序随机。
    """
    if high - low + 1 < 2:
        raise ValueError("range too small for distinct pair")
    a = random.randint(low, high)
    b = random.randint(low, high)
    while b == a:
        b = random.randint(low, high)
    if random.randint(0, 1) == 0:
        return [a, b]
    else:
        return [b, a]

def randint_k_distinct(k: int, low: int, high: int) -> List[int]:
    """
    在区间[low, high]内随机返回k个不同的整数，乱序。
    """
    if high - low + 1 < k:
        raise ValueError("range too small for distinct selection")
    pool = list(range(low, high + 1))
    random.shuffle(pool)
    res = pool[:k]
    random.shuffle(res)
    return res

def randint_inclusive(low: int, high: int) -> int:
    """
    返回区间[low, high]内的随机整数，自动兜底纠正非法范围。
    """
    if low > high:
        low, high = high, low
    return random.randint(low, high)

# ----------------------------
# 额外生成：三数互不整除的三元组
# ----------------------------
def gen_triple_nondivisible(low: int, high: int) -> List[int]:
    """
    生成三个不同的整数，且任意两个之间不存在整除关系。
    若遍历失败则回退为随机不同三数（极端情况下保证可生成）。
    """
    if high - low + 1 < 3:
        raise ValueError("range too small for triple")
    pool = list(range(low, high + 1))
    random.shuffle(pool)

    def divides(a: int, b: int) -> bool:
        if a == 0 or b == 0:
            return False
        return a % b == 0

    for i in range(len(pool)):
        for j in range(i + 1, len(pool)):
            for k in range(j + 1, len(pool)):
                a, b, c = pool[i], pool[j], pool[k]
                ok = all(not divides(x, y) for (x, y) in [(a, b), (b, a), (a, c), (c, a), (b, c), (c, b)])
                if ok:
                    res = [a, b, c]
                    random.shuffle(res)
                    return res
    return randint_k_distinct(3, low, high)

# ----------------------------
# 数学分类工具
# ----------------------------
def _is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True

def _primes_up_to(upper_bound: int) -> List[int]:
    return [x for x in range(2, upper_bound + 1) if _is_prime(x)]

def _squares_up_to(upper_bound: int) -> List[int]:
    res = []
    k = 1
    while k * k <= upper_bound:
        res.append(k * k)
        k += 1
    return res

def _cubes_up_to(upper_bound: int) -> List[int]:
    res = []
    k = 1
    while k * k * k <= upper_bound:
        res.append(k * k * k)
        k += 1
    return res

def _fibonacci_up_to(upper_bound: int) -> List[int]:
    res = []
    a, b = 1, 1
    while a <= upper_bound:
        res.append(a)
        a, b = b, a + b
    return res

def _triangulars_up_to(upper_bound: int) -> List[int]:
    res = []
    n = 1
    val = n * (n + 1) // 2
    while val <= upper_bound:
        res.append(val)
        n += 1
        val = n * (n + 1) // 2
    return res

def _multiples_up_to(upper_bound: int, k: int) -> List[int]:
    if k <= 0:
        return []
    return [x for x in range(k, upper_bound + 1, k)]

def _popcount(n: int) -> int:
    return bin(n).count('1')

def _digit_sum(n: int) -> int:
    s = 0
    while n > 0:
        s += (n % 10)
        n //= 10
    return s

# ----------------------------
# 集合A与B的构造
# ----------------------------
def compute_set_A(upper_bound: int, d1: int, d2: int, d3: int, a_template: int, m_mod: int, r_mod: int) -> List[int]:
    """
    构造集合A，四种模板：
    - a_template == 0: A = { x | x % d1 == 0 且 x % d2 != 0 }
    - a_template == 1: A = { x | (x % d1 == 0) XOR (x % d2 == 0) }
    - a_template == 2: A = { x | x ≡ r_mod (mod m_mod) 且 x % d1 != 0 }
    - a_template == 3: A = { x | 在 d1, d2, d3 中恰有一个整除 x }
    返回升序列表。
    """
    if upper_bound < 1:
        return []
    res = []
    if m_mod is None or m_mod < 2:
        m_mod = 2
    if r_mod is None:
        r_mod = 0
    r_mod = r_mod % m_mod
    for x in range(1, upper_bound + 1):
        if a_template == 0:
            ok = (x % d1 == 0) and (x % d2 != 0)
        elif a_template == 1:
            ok = (x % d1 == 0) ^ (x % d2 == 0)
        elif a_template == 2:
            ok = (x % m_mod == r_mod) and (x % d1 != 0)
        else:
            cnt = 0
            if x % d1 == 0:
                cnt += 1
            if x % d2 == 0:
                cnt += 1
            if x % d3 == 0:
                cnt += 1
            ok = (cnt == 1)
        if ok:
            res.append(x)
    return res

def compute_set_B(upper_bound: int, b_pattern: int, b_k: int) -> List[int]:
    """
    构造集合B，五种并集模式：
    - b_pattern == 0: 质数 ∪ 完全平方数
    - b_pattern == 1: 质数 ∪ 完全立方数
    - b_pattern == 2: 完全平方数 ∪ 完全立方数
    - b_pattern == 3: 斐波那契数 ∪ 三角形数
    - b_pattern == 4: b_k 的倍数 ∪ 完全平方数
    返回升序列表。
    """
    if upper_bound < 1:
        return []
    primes = _primes_up_to(upper_bound)
    squares = _squares_up_to(upper_bound)
    cubes = _cubes_up_to(upper_bound)
    fibs = _fibonacci_up_to(upper_bound)
    tris = _triangulars_up_to(upper_bound)
    mults = _multiples_up_to(upper_bound, b_k if b_k and b_k > 0 else 1)
    if b_pattern == 0:
        S = set(primes) | set(squares)
    elif b_pattern == 1:
        S = set(primes) | set(cubes)
    elif b_pattern == 2:
        S = set(squares) | set(cubes)
    elif b_pattern == 3:
        S = set(fibs) | set(tris)
    else:
        S = set(mults) | set(squares)
    return sorted(list(S))

def symmetric_diff(a: List[int], b: List[int]) -> List[int]:
    """
    返回集合A与B的对称差，升序。
    """
    A, B = set(a), set(b)
    return sorted(list((A | B) - (A & B)))

# ----------------------------
# 集合C的构造（过滤集合，多模板）
# ----------------------------
def compute_set_C(upper_bound: int, c_pattern: int, pop_base: int, digit_sum_mod: int, digit_sum_r: int, c_k: int, m_mod: int, r_mod: int) -> List[int]:
    """
    构造集合C，四种模式：
    - 0: {x | popcount(x) == pop_base} ∪ 完全平方数
    - 1: {x | digit_sum(x) mod digit_sum_mod == digit_sum_r} ∪ 斐波那契数
    - 2: c_k 的倍数 ∪ 完全立方数
    - 3: {x | x ≡ r_mod (mod m_mod)} ∩ 质数
    返回升序列表。
    """
    if upper_bound < 1:
        return []
    squares = _squares_up_to(upper_bound)
    fibs = _fibonacci_up_to(upper_bound)
    cubes = _cubes_up_to(upper_bound)
    primes = _primes_up_to(upper_bound)
    S = set()
    if c_pattern == 0:
        P = [x for x in range(1, upper_bound + 1) if _popcount(x) == pop_base]
        S = set(P) | set(squares)
    elif c_pattern == 1:
        modv = digit_sum_mod if digit_sum_mod > 0 else 1
        Q = [x for x in range(1, upper_bound + 1) if _digit_sum(x) % modv == (digit_sum_r % modv)]
        S = set(Q) | set(fibs)
    elif c_pattern == 2:
        M = set(_multiples_up_to(upper_bound, c_k if c_k and c_k > 0 else 1))
        S = M | set(cubes)
    else:
        modv = m_mod if m_mod > 0 else 1
        R = [x for x in range(1, upper_bound + 1) if (x % modv) == (r_mod % modv)]
        S = set(R) & set(primes)
    return sorted(list(S))

# ----------------------------
# 映射规则描述与应用
# ----------------------------
def build_desc_A(a_template: int, d1: int, d2: int, d3: int, m_mod: int, r_mod: int) -> str:
    """
    生成集合A的中文描述片段（不包含上界前缀）。
    """
    if a_template == 0:
        return f'可以被 {d1} 整除且不可被 {d2} 整除'
    elif a_template == 1:
        return f'恰能被 {d1} 或 {d2} 中恰好一个整除'
    elif a_template == 2:
        return f'除以 {m_mod} 的余数等于 {r_mod} 且不可被 {d1} 整除'
    else:
        return f'在 {d1} 与 {d2} 与 {d3} 中恰有一个能整除该数'

def build_desc_B(b_pattern: int, b_k: int) -> str:
    """
    生成集合B的中文描述片段（不包含上界前缀），包含必要的名词解释（统一措辞）。
    """
    explain_prime = '质数 指大于等于二且仅能被一和自身整除的正整数'
    explain_square = '完全平方数 指某个整数的平方'
    explain_cube = '完全立方数 指某个整数的立方'
    explain_fib = '斐波那契数列 以一和一为首项每一项为前两项之和'
    explain_tri = '三角形数 为形如 n 乘以 n 加一 再除以二 的数其中 n 为正整数'
    explain_mult = f'{b_k} 的倍数 指能被 {b_k} 整除的正整数'
    if b_pattern == 0:
        return f'属于质数或完全平方数 需要用到以下定义 {explain_prime} {explain_square}'
    elif b_pattern == 1:
        return f'属于质数或完全立方数 需要用到以下定义 {explain_prime} {explain_cube}'
    elif b_pattern == 2:
        return f'属于完全平方数或完全立方数 需要用到以下定义 {explain_square} {explain_cube}'
    elif b_pattern == 3:
        return f'属于斐波那契数或三角形数 需要用到以下定义 {explain_fib} {explain_tri}'
    else:
        return f'属于 {b_k} 的倍数或完全平方数 需要用到以下定义 {explain_mult} {explain_square}'

def build_desc_C(c_pattern: int, pop_base: int, digit_sum_mod: int, digit_sum_r: int, c_k: int, m_mod: int, r_mod: int) -> str:
    """
    生成集合C的中文描述片段（不包含上界前缀），并给出必要的名词解释。
    """
    explain_pop = f'二进制位数 指在二进制表示中一的个数本题取值为 {pop_base}'
    explain_digit = f'数位和 指所有十进制位的和本题对 {digit_sum_mod} 取模结果为 {digit_sum_r}'
    explain_cube = '完全立方数 指某个整数的立方'
    explain_fib = '斐波那契数列 以一和一为首项每一项为前两项之和'
    if c_pattern == 0:
        return f'二进制位数为 {pop_base} 的数或完全平方数 需要用到以下定义 {explain_pop}'
    elif c_pattern == 1:
        return f'数位和模 {digit_sum_mod} 等于 {digit_sum_r} 的数或斐波那契数 需要用到以下定义 {explain_digit} {explain_fib}'
    elif c_pattern == 2:
        return f'{c_k} 的倍数或完全立方数 需要用到以下定义 {explain_cube}'
    else:
        return f'满足对 {m_mod} 取模等于 {r_mod} 且为质数的数'

def build_desc_map(map_mode: int, map_a: int, map_b: int, map_c: int, upper_bound: int) -> str:
    """
    生成映射规则描述片段，统一说明限界与去重。
    """
    if map_mode == 0:
        return f'对剔除后的元素执行映射 加上 {map_b} 并仅保留不超过 {upper_bound} 的正整数 最终去重并升序排列'
    elif map_mode == 1:
        thr = upper_bound // map_a if map_a > 0 else upper_bound
        return f'对严格大于 {thr} 的剔除后元素执行映射 乘以 {map_a} 再减去 {map_c} 并仅保留不超过 {upper_bound} 的正整数 其余元素不保留 最终去重并升序排列'
    else:
        return f'按偶奇分支映射 偶数加上 {map_b} 奇数乘以 {map_a} 再减去 {map_c} 并仅保留不超过 {upper_bound} 的正整数 最终去重并升序排列'

def _apply_map(values: List[int], map_mode: int, map_a: int, map_b: int, map_c: int, upper_bound: int) -> List[int]:
    """
    对输入列表按映射规则进行变换并限界。输出升序、去重、正整数、<= upper_bound。
    """
    out = []
    if map_mode == 0:
        for x in values:
            y = x + map_b
            if 1 <= y <= upper_bound:
                out.append(y)
    elif map_mode == 1:
        thr = upper_bound // map_a if map_a > 0 else upper_bound
        for x in values:
            if x > thr:
                y = map_a * x - map_c
                if 1 <= y <= upper_bound:
                    out.append(y)
    else:
        for x in values:
            if x % 2 == 0:
                y = x + map_b
            else:
                y = map_a * x - map_c
            if 1 <= y <= upper_bound:
                out.append(y)
    return sorted(list(set(out)))

# ----------------------------
# 最终结果集计算与输出
# ----------------------------
def compute_final_list(upper_bound: int, d1: int, d2: int, d3: int, a_template: int, m_mod: int, r_mod: int,
                       b_pattern: int, b_k: int,
                       c_pattern: int, pop_base: int, digit_sum_mod: int, digit_sum_r: int, c_k: int,
                       map_mode: int, map_a: int, map_b: int, map_c: int) -> List[int]:
    """
    计算最终集合（映射后的去重升序列表）
    """
    A = compute_set_A(upper_bound, d1, d2, d3, a_template, m_mod, r_mod)
    B = compute_set_B(upper_bound, b_pattern, b_k)
    diff = symmetric_diff(A, B)
    C = compute_set_C(upper_bound, c_pattern, pop_base, digit_sum_mod, digit_sum_r, c_k, m_mod, r_mod)
    filtered = [x for x in diff if x not in set(C)]
    mapped = _apply_map(filtered, map_mode, map_a, map_b, map_c, upper_bound)
    return mapped

def compute_answer_text2(upper_bound: int, d1: int, d2: int, d3: int, a_template: int, m_mod: int, r_mod: int,
                         b_pattern: int, b_k: int,
                         c_pattern: int, pop_base: int, digit_sum_mod: int, digit_sum_r: int, c_k: int,
                         map_mode: int, map_a: int, map_b: int, map_c: int) -> str:
    """
    计算A、B以及A￡B，经由集合C过滤后应用映射规则，输出最终集合：
    结果用[[{...}]]格式，其中元素升序并用逗号分隔；空集输出[[{}]]
    """
    mapped = compute_final_list(upper_bound, d1, d2, d3, a_template, m_mod, r_mod,
                                b_pattern, b_k,
                                c_pattern, pop_base, digit_sum_mod, digit_sum_r, c_k,
                                map_mode, map_a, map_b, map_c)
    if len(mapped) == 0:
        return '[[{}]]'
    return '[[{' + ', '.join(str(x) for x in mapped) + '}]]'

def answer_format_ok2(ans: str, upper_bound: int, d1: int, d2: int, d3: int, a_template: int, m_mod: int, r_mod: int,
                      b_pattern: int, b_k: int,
                      c_pattern: int, pop_base: int, digit_sum_mod: int, digit_sum_r: int, c_k: int,
                      map_mode: int, map_a: int, map_b: int, map_c: int) -> bool:
    """
    校验答案：
    1) 字符串格式为[[{...}]]或[[{}]]（单大括号）
    2) 与标准答案完全一致（保证唯一性）
    3) 结果规模限制：为提高题目信息量，要求 3 <= |最终集合| <= 60
       若最终集合为空或过长则判定为不合格题目（用于生成阶段筛除）
    """
    if not isinstance(ans, str):
        return False
    if not ((ans.startswith('[[{') and ans.endswith('}]]')) or ans == '[[{}]]'):
        return False
    expected = compute_answer_text2(upper_bound, d1, d2, d3, a_template, m_mod, r_mod,
                                    b_pattern, b_k,
                                    c_pattern, pop_base, digit_sum_mod, digit_sum_r, c_k,
                                    map_mode, map_a, map_b, map_c)
    if ans != expected:
        return False
    # 规模约束：提升解题质量（不向用户暴露）
    final_list = compute_final_list(upper_bound, d1, d2, d3, a_template, m_mod, r_mod,
                                    b_pattern, b_k,
                                    c_pattern, pop_base, digit_sum_mod, digit_sum_r, c_k,
                                    map_mode, map_a, map_b, map_c)
    return 3 <= len(final_list) <= 60