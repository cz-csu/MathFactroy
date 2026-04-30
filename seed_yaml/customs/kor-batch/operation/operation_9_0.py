# operation_9_0.py
import random
from typing import List, Tuple

# 全局规模上限控制
MAX_CHAIN_RESULT = 10 ** 9
MAX_TARGET = 10 ** 12
MAX_TRIES = 2000

def _check_pos_int(x: int):
    if not isinstance(x, int):
        raise TypeError('Inputs must be integers.')
    if x <= 0:
        raise ValueError('Inputs must be positive integers.')

def _sample_int(low: int, high: int) -> int:
    if low > high:
        low, high = high, low
    return random.randint(low, high)

def gcd_int(a: int, b: int) -> int:
    _check_pos_int(a)
    _check_pos_int(b)
    while b:
        a, b = b, a % b
    return a

def is_small(x: int) -> bool:
    _check_pos_int(x)
    return x <= MAX_CHAIN_RESULT

def digit_sum(n: int) -> int:
    _check_pos_int(n)
    return sum(int(ch) for ch in str(n))

def compute_checksum(nums: List[int]) -> int:
    if not isinstance(nums, (list, tuple)) or len(nums) < 2:
        raise ValueError('Provide at least two numbers in a list or tuple.')
    s = 0
    for v in nums:
        _check_pos_int(v)
        s += digit_sum(v)
    return s

def next_prime(n: int) -> int:
    if n < 2:
        n = 2
    def is_prime(x: int) -> bool:
        if x < 2:
            return False
        if x % 2 == 0:
            return x == 2
        d = 3
        while d * d <= x:
            if x % d == 0:
                return False
            d += 2
        return True
    x = n
    while not is_prime(x):
        x += 1
    return x

def compute_modulus(chain_len: int, max_base: int, shift_c: int) -> int:
    if not isinstance(chain_len, int) or chain_len < 2:
        raise ValueError('chain_len must be >= 2')
    _check_pos_int(max_base)
    if not isinstance(shift_c, int) or shift_c < 0:
        raise ValueError('shift_c must be nonnegative integer.')
    lower = max(2, chain_len * max_base)
    return next_prime(lower) + shift_c

def compute_modulus2(chain_len: int, max_base: int, shift_c: int, checksum: int) -> int:
    if not isinstance(chain_len, int) or chain_len < 2:
        raise ValueError('chain_len must be >= 2')
    _check_pos_int(max_base)
    if not isinstance(shift_c, int) or shift_c < 0:
        raise ValueError('shift_c must be nonnegative integer.')
    _check_pos_int(checksum)
    last = checksum % 10
    lower = max(2, chain_len * max_base + last)
    return next_prime(lower) + shift_c

def apply_op(a: int, b: int, op_code: int, shift_c: int) -> int:
    _check_pos_int(a)
    _check_pos_int(b)
    if not isinstance(op_code, int):
        raise TypeError('op_code must be int.')
    if not isinstance(shift_c, int) or shift_c < 0:
        raise ValueError('shift_c must be nonnegative integer.')
    if op_code == 0:
        return a ** b
    elif op_code == 1:
        return a * b
    elif op_code == 2:
        return (a + shift_c) ** b
    else:
        raise ValueError('Unsupported op_code.')

def compute_chain(nums: List[int], op_code: int, shift_c: int, assoc_left: bool) -> int:
    if not isinstance(nums, (list, tuple)) or len(nums) < 2:
        raise ValueError('Provide at least two numbers in a list or tuple.')
    for v in nums:
        _check_pos_int(v)
    if assoc_left:
        res = nums[0]
        for i in range(1, len(nums)):
            res = apply_op(res, nums[i], op_code, shift_c)
        return res
    else:
        res = nums[-1]
        for i in range(len(nums) - 2, -1, -1):
            res = apply_op(nums[i], res, op_code, shift_c)
        return res

def compute_both_chains(nums: List[int], op_code: int, shift_c: int) -> Tuple[int, int]:
    l = compute_chain(nums, op_code, shift_c, True)
    r = compute_chain(nums, op_code, shift_c, False)
    return (l, r)

def diff_mod_of_chains(nums: List[int], op_code: int, shift_c: int, m: int) -> int:
    _check_pos_int(m)
    l, r = compute_both_chains(nums, op_code, shift_c)
    diff = l - r if l >= r else r - l
    return diff % m

def mod_of_chain(nums: List[int], op_code: int, shift_c: int, assoc_left: bool, m: int) -> int:
    _check_pos_int(m)
    res = compute_chain(nums, op_code, shift_c, assoc_left)
    return res % m

def chain_to_str(nums: List[int]) -> str:
    if not isinstance(nums, (list, tuple)) or len(nums) < 2:
        raise ValueError('Provide at least two numbers in a list or tuple.')
    for x in nums:
        _check_pos_int(x)
    return '◇'.join(str(x) for x in nums)

def _gen_safe_nums_pow_left(chain_len: int, min_b: int, max_b: int, shift_c: int, op_code: int) -> List[int]:
    for _ in range(1000):
        nums = [_sample_int(min_b, max_b) for _ in range(chain_len)]
        if all(v == 2 for v in nums):
            nums[random.randrange(chain_len)] = min(max_b, 3)
        try:
            val = compute_chain(nums, 0 if op_code == 0 else 2, shift_c, True)
            if val <= MAX_CHAIN_RESULT:
                return nums
        except OverflowError:
            continue
    if op_code == 0:
        nums = [2] * chain_len
        if chain_len >= 2:
            nums[1] = 3
    else:
        nums = [2] * chain_len
        if chain_len >= 2:
            nums[1] = 3
    return nums

def _gen_safe_nums_pow_right(chain_len: int, min_b: int, max_b: int, shift_c: int, op_code: int) -> List[int]:
    for _ in range(1000):
        nums = []
        for i in range(chain_len):
            if i >= chain_len - 2:
                nums.append(_sample_int(2, min(max_b, 3)))
            else:
                nums.append(_sample_int(min_b, min(max_b, 3)))
        if chain_len >= 2 and nums[-1] == 2 and nums[-2] == 2:
            nums[-1] = 3 if max_b >= 3 else 2
        if all(v == 2 for v in nums):
            nums[random.randrange(chain_len)] = min(max_b, 3)
        try:
            val = compute_chain(nums, op_code, shift_c, False)
            if val <= MAX_CHAIN_RESULT:
                return nums
        except OverflowError:
            continue
    nums = [2] * chain_len
    if chain_len >= 2:
        nums[-1] = 3
    return nums

def _gen_safe_nums_mul(chain_len: int, min_b: int, max_b: int, assoc_left: bool) -> List[int]:
    for _ in range(1000):
        nums = [_sample_int(min_b, max_b) for _ in range(chain_len)]
        val = compute_chain(nums, 1, 0, assoc_left)
        if val <= MAX_CHAIN_RESULT:
            return nums
    nums = [2] * chain_len
    if chain_len >= 2:
        nums[1] = 3
    return nums

def gen_chain_nums_generic(chain_len: int, min_base: int, max_base: int,
                           op_code: int, shift_c: int, assoc_left: bool) -> List[int]:
    if not isinstance(chain_len, int) or chain_len < 2:
        raise ValueError('chain_len must be >= 2')
    min_b = max(2, int(min_base))
    max_b = max(min_b, int(max_base))
    if op_code == 1:
        return _gen_safe_nums_mul(chain_len, min_b, max_b, assoc_left)
    else:
        if assoc_left:
            return _gen_safe_nums_pow_left(chain_len, min_b, max_b, shift_c, op_code)
        else:
            return _gen_safe_nums_pow_right(chain_len, min_b, max_b, shift_c, op_code)

def gen_chain_nums_with_gcd(chain_len: int, min_base: int, max_base: int,
                            op_code: int, shift_c: int, assoc_left: bool) -> List[int]:
    for _ in range(MAX_TRIES):
        nums = gen_chain_nums_generic(chain_len, min_base, max_base, op_code, shift_c, assoc_left)
        if len(nums) >= 3 and all(v == 2 for v in nums):
            nums = list(nums)
            nums[random.randrange(len(nums))] = max(3, min_base)
        try:
            left_res = compute_chain(nums, op_code, shift_c, True)
            right_res = compute_chain(nums, op_code, shift_c, False)
        except Exception:
            continue
        if (left_res <= MAX_CHAIN_RESULT and right_res <= MAX_CHAIN_RESULT
            and gcd_int(left_res, right_res) == 1 and left_res != right_res):
            return nums

    candidates: List[List[int]] = []
    min_b = max(2, int(min_base))
    max_b = max(min_b, int(max_base))
    if chain_len == 3:
        for a in range(min_b, max_b + 1):
            candidates.append([a, 2, 3])
            candidates.append([a, 3, 2])
            candidates.append([a, 3, 3])
    elif chain_len >= 4:
        for a in range(min_b, max_base + 1):
            candidates.append([a, 2, 2, 3])
            candidates.append([a, 3, 2, 2])
            candidates.append([a, 3, 2, 3])

    for cand in candidates:
        if len(cand) >= 3 and all(v == 2 for v in cand):
            continue
        try:
            l = compute_chain(cand, op_code, shift_c, True)
            r = compute_chain(cand, op_code, shift_c, False)
            if l <= MAX_CHAIN_RESULT and r <= MAX_CHAIN_RESULT and gcd_int(l, r) == 1 and l != r:
                return cand
        except Exception:
            continue

    nums = gen_chain_nums_generic(chain_len, min_base, max_base, op_code, shift_c, assoc_left)
    if chain_len >= 3 and nums[-1] == 2 and nums[-2] == 2:
        nums[-1] = 3
    return nums

def gen_inverse_tuple_generic(op_code: int, shift_c: int):
    if op_code == 1:
        for _ in range(1000):
            a = _sample_int(2, 200)
            b = _sample_int(2, 200)
            ab = apply_op(a, b, 1, shift_c)
            if ab > 0:
                x = _sample_int(2, max(2, min(500, MAX_TARGET // max(1, ab))))
                target = apply_op(ab, x, 1, shift_c)
                if target <= MAX_TARGET:
                    return a, b, x, target
        a, b, x = 2, 3, 5
        target = apply_op(apply_op(a, b, 1, shift_c), x, 1, shift_c)
        return a, b, x, target

    elif op_code == 0:
        for _ in range(1000):
            a = _sample_int(2, 6)
            b = _sample_int(2, 4)
            base1 = apply_op(a, b, 0, shift_c)
            x = _sample_int(2, 5)
            try:
                target = apply_op(base1, x, 0, shift_c)
            except OverflowError:
                continue
            if target <= MAX_TARGET:
                return a, b, x, target
        a, b, x = 2, 3, 2
        target = apply_op(apply_op(a, b, 0, shift_c), x, 0, shift_c)
        return a, b, x, target

    elif op_code == 2:
        for _ in range(1000):
            a = _sample_int(2, 6)
            b = _sample_int(2, 4)
            base1 = apply_op(a, b, 2, shift_c)
            x = _sample_int(2, 4)
            try:
                target = apply_op(base1, x, 2, shift_c)
            except OverflowError:
                continue
            if target <= MAX_TARGET:
                return a, b, x, target
        a, b, x = 2, 2, 2
        target = apply_op(apply_op(a, b, 2, shift_c), x, 2, shift_c)
        return a, b, x, target
    else:
        raise ValueError('Unsupported op_code.')

def gen_inverse_tuple_with_coprime(op_code: int, shift_c: int, checksum: int):
    _check_pos_int(checksum)

    for _ in range(MAX_TRIES):
        a, b, x, target = gen_inverse_tuple_generic(op_code, shift_c)
        if gcd_int(x, checksum) == 1:
            return a, b, x, target

    def try_small_space(a_low, a_high, b_low, b_high, x_low, x_high):
        for a in range(a_low, a_high + 1):
            for b in range(b_low, b_high + 1):
                base1 = apply_op(a, b, op_code, shift_c)
                for x in range(x_low, x_high + 1):
                    if gcd_int(x, checksum) != 1:
                        continue
                    try:
                        target = apply_op(base1, x, op_code, shift_c)
                    except OverflowError:
                        continue
                    if target <= MAX_TARGET:
                        return a, b, x, target
        return 0, 0, 0, 0

    a, b, x, target = try_small_space(2, 6, 2, 4, 2, 8)
    if a != 0:
        return a, b, x, target

    a, b, x, target = try_small_space(2, 12, 2, 6, 2, 20)
    if a != 0:
        return a, b, x, target

    if op_code == 1:
        a0, b0 = 2, 3
    elif op_code == 0:
        a0, b0 = 2, 3
    else:
        a0, b0 = 2, 2

    base1 = apply_op(a0, b0, op_code, shift_c)
    for x_candidate in range(2, 100):
        if gcd_int(x_candidate, checksum) != 1:
            continue
        try:
            target_candidate = apply_op(base1, x_candidate, op_code, shift_c)
        except OverflowError:
            continue
        if target_candidate <= MAX_TARGET:
            return a0, b0, x_candidate, target_candidate

    x_fallback = 3 if gcd_int(3, checksum) == 1 else 5
    target_fallback = apply_op(base1, x_fallback, op_code, shift_c)
    return a0, b0, x_fallback, target_fallback

def solve_x_for_op(a: int, b: int, target: int, op_code: int, shift_c: int) -> int:
    _check_pos_int(a)
    _check_pos_int(b)
    _check_pos_int(target)
    base1 = apply_op(a, b, op_code, shift_c)
    if op_code == 1:
        if target % base1 != 0:
            raise ValueError('No integer solution X for the given inputs.')
        x = target // base1
        if x <= 0:
            raise ValueError('No integer solution X for the given inputs.')
        return x
    elif op_code == 0:
        x = 0
        acc = 1
        while acc < target:
            acc *= base1
            x += 1
            if acc > target:
                break
        if acc != target or x <= 0:
            raise ValueError('No integer solution X for the given inputs.')
        return x
    elif op_code == 2:
        base2 = base1 + shift_c
        x = 0
        acc = 1
        while acc < target:
            acc *= base2
            x += 1
            if acc > target:
                break
        if acc != target or x <= 0:
            raise ValueError('No integer solution X for the given inputs.')
        return x
    else:
        raise ValueError('Unsupported op_code.')

def solve_x_with_coprime(a: int, b: int, target: int, op_code: int, shift_c: int, checksum: int) -> int:
    x = solve_x_for_op(a, b, target, op_code, shift_c)
    if gcd_int(x, checksum) != 1:
        raise ValueError('Solution X is not coprime with checksum.')
    return x

def render_rule_text(op_code: int, shift_c: int) -> str:
    if op_code == 0:
        return '自定义二元运算 a◇b 定义为 a 的 b 次幂'
    elif op_code == 1:
        return '自定义二元运算 a◇b 定义为 a 乘以 b'
    elif op_code == 2:
        return f'自定义二元运算 a◇b 定义为 (a+{shift_c}) 的 b 次幂'
    else:
        return '自定义二元运算定义有误'

def render_assoc_text(assoc_left: bool) -> str:
    return '按从左到右的结合顺序' if assoc_left else '按从右到左的结合顺序'

def pick_op_code_nonmul() -> int:
    return random.choice([0, 2])

def pick_op_code_shiftedpow() -> int:
    return 2

def gen_chain_nums_strict(chain_len: int, min_base: int, max_base: int,
                          op_code: int, shift_c: int, assoc_left: bool) -> List[int]:
    for _ in range(MAX_TRIES):
        nums = gen_chain_nums_with_gcd(chain_len, min_base, max_base, op_code, shift_c, assoc_left)
        l, r = compute_both_chains(nums, op_code, shift_c)
        if is_small(l) and is_small(r) and gcd_int(l, r) == 1 and l != r:
            return nums

    candidates: List[List[int]] = []
    min_b = max(2, int(min_base))
    max_b = max(min_b, int(max_base))
    if chain_len == 3:
        for a in range(min_b, min(max_b, 3) + 1):
            for b in [2, 3]:
                for c in [2, 3]:
                    nums = [a, b, c]
                    l, r = compute_both_chains(nums, op_code, shift_c)
                    if is_small(l) and is_small(r) and gcd_int(l, r) == 1 and l != r:
                        candidates.append(nums)
        if candidates:
            return random.choice(candidates)
        for nums in ([2, 3, 2], [2, 2, 3], [3, 2, 2]):
            l, r = compute_both_chains(nums, op_code, shift_c)
            if is_small(l) and is_small(r) and gcd_int(l, r) == 1 and l != r:
                return nums
        return [2, 3, 2]
    else:
        nums = gen_chain_nums_generic(chain_len, min_base, max_base, op_code, shift_c, assoc_left)
        l, r = compute_both_chains(nums, op_code, shift_c)
        if is_small(l) and is_small(r) and gcd_int(l, r) == 1 and l != r:
            return nums
        base = [2] * chain_len
        if chain_len >= 3:
            base[-2] = 3
        return base

# 新增：去除幂类运算的互素强制，保证快速生成
def gen_chain_nums_strict2(chain_len: int, min_base: int, max_base: int,
                           op_code: int, shift_c: int, assoc_left: bool) -> List[int]:
    """
    对幂/偏移幂运算，左右结合结果天然共享质因子，不强制互素，仅确保：
    - 两个结果均不超过 MAX_CHAIN_RESULT
    - 左右结合结果不同
    若多次尝试失败，使用预校验候选集回退，保证生成稳定高效。
    """
    # 优先用通用生成器尝试若干次
    for _ in range(200):
        nums = gen_chain_nums_generic(chain_len, min_base, max_base, op_code, shift_c, assoc_left)
        try:
            l, r = compute_both_chains(nums, op_code, shift_c)
        except Exception:
            continue
        if is_small(l) and is_small(r) and l != r:
            return nums

    # 回退候选集（链长固定为3的常用小数集）
    if chain_len == 3:
        candidates = [
            [2, 3, 2],
            [2, 2, 3],
            [3, 2, 3],
            [3, 3, 2],
            [2, 3, 3],
            [3, 2, 2],
        ]
        random.shuffle(candidates)
        for nums in candidates:
            try:
                l, r = compute_both_chains(nums, op_code, shift_c)
            except Exception:
                continue
            if is_small(l) and is_small(r) and l != r:
                return nums
        # 兜底保证返回
        return [2, 3, 2]

    # 若链长非3（本题未用到），退回到通用生成器的安全输出
    return gen_chain_nums_generic(chain_len, min_base, max_base, op_code, shift_c, assoc_left)