# operation_3_5.py
import random
from typing import List, Tuple

# -------------------------------
# 基础数论与校验工具
# -------------------------------
def is_prime(n: int) -> bool:
    if n <= 1:
        return False
    if n <= 3:
        return True
    if n % 2 == 0:
        return False
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True

def is_composite(n: int) -> bool:
    return n > 3 and not is_prime(n)

def gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return abs(a)

# -------------------------------
# 约束检查（扩展版）
# -------------------------------
def check_constraints(a: int, b: int,
                      parity_a: int, parity_b: int,
                      ineq_code: int, diff_max: int,
                      use_mod: bool, m: int, r: int, wa: int, wb: int,
                      prime_code: int, div_a: int, div_b: int,
                      use_lin: bool, lin_wa: int, lin_wb: int, lin_L: int, lin_U: int,
                      use_lin2: bool, lin2_wa: int, lin2_wb: int, lin2_L: int, lin2_U: int,
                      use_gcd: bool, gcd_ga: int, gcd_gb: int, gcd_target: int,
                      use_sum_mod: bool, sum_mod_t: int, sum_mod_r: int,
                      use_ratio: bool, ratio_floor: int) -> bool:
    # 奇偶约束：-1 不限制，0 偶，1 奇
    if parity_a in (0, 1):
        if (a % 2) != parity_a:
            return False
    if parity_b in (0, 1):
        if (b % 2) != parity_b:
            return False

    # 不等式约束：0 无；1 a>b；2 a>=b；3 a<b；4 a<=b；5 a!=b
    if ineq_code == 1 and not (a > b):
        return False
    if ineq_code == 2 and not (a >= b):
        return False
    if ineq_code == 3 and not (a < b):
        return False
    if ineq_code == 4 and not (a <= b):
        return False
    if ineq_code == 5 and not (a != b):
        return False

    # 差值上界
    if diff_max >= 0 and abs(a - b) > diff_max:
        return False

    # 取模
    if use_mod and m >= 2:
        if ((wa * a + wb * b) % m) != r:
            return False

    # 质合性
    # prime_code: 0 无；1 要求 a 是质数；2 要求 b 是合数；3 a 是质数且 b 是合数
    if prime_code in (1, 3):
        if not is_prime(a):
            return False
    if prime_code in (2, 3):
        if not is_composite(b):
            return False

    # 整除性
    if isinstance(div_a, int) and div_a >= 2:
        if a % div_a != 0:
            return False
    if isinstance(div_b, int) and div_b >= 2:
        if b % div_b != 0:
            return False

    # 线性区间约束 1
    if use_lin:
        val = lin_wa * a + lin_wb * b
        if not (lin_L <= val <= lin_U):
            return False

    # 线性区间约束 2（扩展）
    if use_lin2:
        val2 = lin2_wa * a + lin2_wb * b
        if not (lin2_L <= val2 <= lin2_U):
            return False

    # 偏移最大公约数约束
    if use_gcd:
        if gcd(a + gcd_ga, b + gcd_gb) != gcd_target:
            return False

    # a+b 的模约束
    if use_sum_mod and sum_mod_t >= 2:
        if ((a + b) % sum_mod_t) != sum_mod_r:
            return False

    # 整数比例约束
    if use_ratio:
        if b == 0:
            return False
        if (a // b) != ratio_floor:
            return False

    return True

# -------------------------------
# 逆向生成：区间
# -------------------------------
def pick_ranges() -> List[int]:
    # 随机生成较宽区间
    a_min = random.randint(2, 8)
    a_len = random.randint(6, 12)
    a_max = a_min + a_len

    b_min = random.randint(2, 8)
    b_len = random.randint(6, 12)
    b_max = b_min + b_len
    return [a_min, a_max, b_min, b_max]

# -------------------------------
# 统计已启用约束数量（难度）
# -------------------------------
def count_active_constraints(parity_a: int, parity_b: int, ineq_code: int, diff_max: int,
                             use_mod: bool, prime_code: int, div_a: int, div_b: int,
                             use_lin: bool, use_lin2: bool = False, use_gcd: bool = False,
                             use_sum_mod: bool = False, use_ratio: bool = False) -> int:
    cnt = 0
    if parity_a in (0, 1):
        cnt += 1
    if parity_b in (0, 1):
        cnt += 1
    if ineq_code != 0:
        cnt += 1
    if isinstance(diff_max, int) and diff_max >= 0:
        cnt += 1
    if use_mod:
        cnt += 1
    if prime_code != 0:
        cnt += 1
    if isinstance(div_a, int) and div_a >= 2:
        cnt += 1
    if isinstance(div_b, int) and div_b >= 2:
        cnt += 1
    if use_lin:
        cnt += 1
    if use_lin2:
        cnt += 1
    if use_gcd:
        cnt += 1
    if use_sum_mod:
        cnt += 1
    if use_ratio:
        cnt += 1
    return cnt

# -------------------------------
# 逆向生成：随机约束组合（不含依赖 a b 的 r 与线性上下界与派生目标）
# -------------------------------
def pick_constraints(a_min: int, a_max: int, b_min: int, b_max: int) -> List[int]:
    # 多次尝试，确保启用的约束数量不少于 4 条，提升逻辑密度
    for _ in range(300):
        parity_choices = [-1, 0, 1]
        parity_a = random.choice(parity_choices)
        parity_b = random.choice(parity_choices)

        # 不等式含无约束与不等于
        ineq_code = random.choice([0, 1, 2, 3, 4, 5])

        # 差值上界：允许不启用（-1）
        max_possible = max(a_max - a_min, b_max - b_min)
        diff_max = random.choice([-1] + list(range(0, max(2, min(6, max_possible)) + 1)))

        # 取模开关与参数
        use_mod = random.choice([True, False, False])
        m = random.randint(3, 12) if use_mod else 0
        wa = random.choice([-2, -1, 0, 1, 2]) if use_mod else 0
        wb = random.choice([-2, -1, 0, 1, 2]) if use_mod else 0
        if use_mod and (wa == 0 and wb == 0):
            wa = 1  # 至少一个非零

        # 质合性
        prime_code = random.choice([0, 1, 2, 3])

        # 整除性（0 或 2..9）
        div_a = random.choice([0, 0, 0, 2, 3, 4, 5, 6, 7, 8, 9])
        div_b = random.choice([0, 0, 0, 2, 3, 4, 5, 6, 7, 8, 9])

        # 线性区间开关与权重 1
        use_lin = random.choice([True, False])
        lin_wa = random.choice([-3, -2, -1, 1, 2, 3]) if use_lin else 0
        lin_wb = random.choice([-3, -2, -1, 1, 2, 3]) if use_lin else 0
        lin_margin = random.randint(0, 3) if use_lin else 0

        # 线性区间开关与权重 2（扩展）
        use_lin2 = random.choice([True, False])
        lin2_wa = random.choice([-3, -2, -1, 1, 2, 3]) if use_lin2 else 0
        lin2_wb = random.choice([-3, -2, -1, 1, 2, 3]) if use_lin2 else 0
        lin2_margin = random.randint(0, 3) if use_lin2 else 0

        # 偏移 GCD 约束
        use_gcd = random.choice([True, False])
        gcd_ga = random.choice([-2, -1, 0, 1, 2]) if use_gcd else 0
        gcd_gb = random.choice([-2, -1, 0, 1, 2]) if use_gcd else 0
        gcd_target_place = 0  # 占位，实例阶段根据解计算

        # a+b 的模约束
        use_sum_mod = random.choice([True, False, False])
        sum_mod_t = random.randint(3, 12) if use_sum_mod else 0
        sum_mod_r_place = 0  # 占位

        # 整数比例约束
        use_ratio = random.choice([True, False])
        ratio_floor_place = 0  # 占位

        # 统计激活的约束数量
        active = count_active_constraints(parity_a, parity_b, ineq_code, diff_max,
                                          use_mod, prime_code, div_a, div_b, use_lin,
                                          use_lin2, use_gcd, use_sum_mod, use_ratio)
        if active >= 4:
            return [parity_a, parity_b, ineq_code, diff_max,
                    use_mod, m, wa, wb,
                    prime_code, div_a, div_b,
                    use_lin, lin_wa, lin_wb, lin_margin,
                    use_lin2, lin2_wa, lin2_wb, lin2_margin,
                    use_gcd, gcd_ga, gcd_gb, gcd_target_place,
                    use_sum_mod, sum_mod_t, sum_mod_r_place,
                    use_ratio, ratio_floor_place]
    # 兜底：较保守的配置
    return [-1, -1, 0, -1,
            False, 0, 0, 0,
            0, 0, 0,
            False, 0, 0, 0,
            False, 0, 0, 0,
            False, 0, 0, 0,
            False, 0, 0,
            False, 0]

# -------------------------------
# 快速唯一解验证（早停）
# -------------------------------
def unique_verify(a_min: int, a_max: int, b_min: int, b_max: int,
                  k_ab: int, p_a: int, q_b: int, c: int, d: int, total_fee: int,
                  parity_a: int, parity_b: int, ineq_code: int, diff_max: int,
                  use_mod: bool, m: int, r: int, wa: int, wb: int,
                  prime_code: int, div_a: int, div_b: int,
                  use_lin: bool, lin_wa: int, lin_wb: int, lin_L: int, lin_U: int,
                  use_lin2: bool, lin2_wa: int, lin2_wb: int, lin2_L: int, lin2_U: int,
                  use_gcd: bool, gcd_ga: int, gcd_gb: int, gcd_target: int,
                  use_sum_mod: bool, sum_mod_t: int, sum_mod_r: int,
                  use_ratio: bool, ratio_floor: int) -> bool:
    count = 0
    for a in range(a_min, a_max + 1):
        denom = k_ab * a + q_b
        numer = total_fee - (p_a * a + c - d)
        if denom == 0:
            if numer != 0:
                continue
            for b in range(b_min, b_max + 1):
                if check_constraints(a, b,
                                     parity_a, parity_b,
                                     ineq_code, diff_max,
                                     use_mod, m, r, wa, wb,
                                     prime_code, div_a, div_b,
                                     use_lin, lin_wa, lin_wb, lin_L, lin_U,
                                     use_lin2, lin2_wa, lin2_wb, lin2_L, lin2_U,
                                     use_gcd, gcd_ga, gcd_gb, gcd_target,
                                     use_sum_mod, sum_mod_t, sum_mod_r,
                                     use_ratio, ratio_floor):
                    count += 1
                    if count >= 2:
                        return False
        else:
            if numer % denom != 0:
                continue
            b = numer // denom
            if b_min <= b <= b_max:
                if check_constraints(a, b,
                                     parity_a, parity_b,
                                     ineq_code, diff_max,
                                     use_mod, m, r, wa, wb,
                                     prime_code, div_a, div_b,
                                     use_lin, lin_wa, lin_wb, lin_L, lin_U,
                                     use_lin2, lin2_wa, lin2_wb, lin2_L, lin2_U,
                                     use_gcd, gcd_ga, gcd_gb, gcd_target,
                                     use_sum_mod, sum_mod_t, sum_mod_r,
                                     use_ratio, ratio_floor):
                    count += 1
                    if count >= 2:
                        return False
    return count == 1

# -------------------------------
# 逆向生成：构造唯一解并生成全部参数（加固版）
# -------------------------------
def build_instance(a_min: int, a_max: int, b_min: int, b_max: int,
                   parity_a: int, parity_b: int, ineq_code: int, diff_max: int,
                   use_mod: bool, m: int, wa: int, wb: int,
                   prime_code: int, div_a: int, div_b: int,
                   use_lin: bool, lin_wa: int, lin_wb: int,
                   use_lin2: bool, lin2_wa: int, lin2_wb: int, lin2_margin: int,
                   use_gcd: bool, gcd_ga: int, gcd_gb: int,
                   use_sum_mod: bool, sum_mod_t: int,
                   use_ratio: bool) -> List[int]:
    MAX_TRY_MAIN = 3000
    for _ in range(MAX_TRY_MAIN):
        k_ab = random.choice([1, 2, 3])
        p_a = random.choice([-4, -3, -2, -1, 0, 1, 2, 3, 4])
        q_b = random.choice([-4, -3, -2, -1, 0, 1, 2, 3, 4])

        a = random.randint(a_min, a_max)
        b = random.randint(b_min, b_max)

        # 奇偶修正
        if parity_a in (0, 1) and (a % 2) != parity_a:
            a += 1 if a + 1 <= a_max else -1
        if parity_b in (0, 1) and (b % 2) != parity_b:
            b += 1 if b + 1 <= b_max else -1
        # 整除修正
        if isinstance(div_a, int) and div_a >= 2 and a % div_a != 0:
            delta = (div_a - (a % div_a)) % div_a
            if a + delta <= a_max:
                a += delta
            else:
                a -= (a % div_a)
                if a < a_min:
                    a = a_min
        if isinstance(div_b, int) and div_b >= 2 and b % div_b != 0:
            delta = (div_b - (b % div_b)) % div_b
            if b + delta <= b_max:
                b += delta
            else:
                b -= (b % div_b)
                if b < b_min:
                    b = b_min
        # 质合性修正
        if prime_code in (1, 3) and not is_prime(a):
            found = False
            for d in range(0, 6):
                for cand in [a + d, a - d]:
                    if a_min <= cand <= a_max and is_prime(cand):
                        a = cand
                        found = True
                        break
                if found:
                    break
        if prime_code in (2, 3) and not is_composite(b):
            found = False
            for d in range(0, 6):
                for cand in [b + d, b - d]:
                    if b_min <= cand <= b_max and is_composite(cand):
                        b = cand
                        found = True
                        break
                if found:
                    break
        # 不等式修正
        if ineq_code == 1 and not (a > b):
            a = min(a_max, max(a_min, b + 1))
        if ineq_code == 2 and not (a >= b):
            a = min(a_max, max(a_min, b))
        if ineq_code == 3 and not (a < b):
            b = min(b_max, max(b_min, a + 1))
        if ineq_code == 4 and not (a <= b):
            b = min(b_max, max(b_min, a))
        if ineq_code == 5 and not (a != b):
            if a + 1 <= a_max:
                a = a + 1
            else:
                b = max(b_min, b - 1)

        # 差值上界修正
        if diff_max >= 0 and abs(a - b) > diff_max:
            if a > b:
                a = max(a_min, min(a_max, b + diff_max))
            else:
                b = max(b_min, min(b_max, a + diff_max))

        # 线性窗口 1
        if use_lin:
            val = lin_wa * a + lin_wb * b
            spread = random.randint(0, 2)
            lin_L = val - spread
            lin_U = val + spread
        else:
            lin_L = 0
            lin_U = 0

        # 线性窗口 2（扩展）
        if use_lin2:
            val2 = lin2_wa * a + lin2_wb * b
            spread2 = random.randint(0, max(0, lin2_margin))
            lin2_L = val2 - spread2
            lin2_U = val2 + spread2
        else:
            lin2_L = 0
            lin2_U = 0

        # 偏移 GCD 目标
        if use_gcd:
            gcd_target = gcd(a + gcd_ga, b + gcd_gb)
        else:
            gcd_target = 0

        # a+b 的模余数
        if use_sum_mod and sum_mod_t >= 2:
            sum_mod_r = (a + b) % sum_mod_t
        else:
            sum_mod_r = 0

        # 整数比例
        ratio_floor = (a // b) if use_ratio else 0

        # 取模余数
        if use_mod and m >= 2:
            r = (wa * a + wb * b) % m
        else:
            r = 0

        # 避免退化：k_ab*a + q_b 为 0 容易导致退化
        if (k_ab * a + q_b) == 0:
            if q_b != 0:
                q_b += random.choice([-1, 1])
            else:
                if a + 1 <= a_max:
                    a += 1
                elif a - 1 >= a_min:
                    a -= 1

        # 随机生成常数项 c d 并确定总费用
        c = random.randint(10, 80)
        d = random.randint(5, 50)
        total_fee = k_ab * a * b + p_a * a + q_b * b + c - d

        # 唯一性校验
        if unique_verify(a_min, a_max, b_min, b_max,
                         k_ab, p_a, q_b, c, d, total_fee,
                         parity_a, parity_b, ineq_code, diff_max,
                         use_mod, m, r, wa, wb,
                         prime_code, div_a, div_b,
                         use_lin, lin_wa, lin_wb, lin_L, lin_U,
                         use_lin2, lin2_wa, lin2_wb, lin2_L, lin2_U,
                         use_gcd, gcd_ga, gcd_gb, gcd_target,
                         use_sum_mod, sum_mod_t, sum_mod_r,
                         use_ratio, ratio_floor):
            if count_pairs(a_min, a_max, b_min, b_max,
                           k_ab, p_a, q_b, c, d, total_fee,
                           parity_a, parity_b, ineq_code, diff_max,
                           use_mod, m, r, wa, wb,
                           prime_code, div_a, div_b,
                           use_lin, lin_wa, lin_wb, lin_L, lin_U,
                           use_lin2, lin2_wa, lin2_wb, lin2_L, lin2_U,
                           use_gcd, gcd_ga, gcd_gb, gcd_target,
                           use_sum_mod, sum_mod_t, sum_mod_r,
                           use_ratio, ratio_floor) == 1:
                return [k_ab, p_a, q_b, c, d, total_fee, a, b, r, lin_L, lin_U,
                        lin2_L, lin2_U, gcd_target, sum_mod_r, ratio_floor]

        # 加固：收紧线性窗口为等式
        tight_lin_L, tight_lin_U = lin_L, lin_U
        tight_lin2_L, tight_lin2_U = lin2_L, lin2_U
        if use_lin:
            val = lin_wa * a + lin_wb * b
            tight_lin_L, tight_lin_U = val, val
        if use_lin2:
            val2 = lin2_wa * a + lin2_wb * b
            tight_lin2_L, tight_lin2_U = val2, val2

        if unique_verify(a_min, a_max, b_min, b_max,
                         k_ab, p_a, q_b, c, d, total_fee,
                         parity_a, parity_b, ineq_code, diff_max,
                         use_mod, m, r, wa, wb,
                         prime_code, div_a, div_b,
                         use_lin, lin_wa, lin_wb, tight_lin_L, tight_lin_U,
                         use_lin2, lin2_wa, lin2_wb, tight_lin2_L, tight_lin2_U,
                         use_gcd, gcd_ga, gcd_gb, gcd_target,
                         use_sum_mod, sum_mod_t, sum_mod_r,
                         use_ratio, ratio_floor):
            if count_pairs(a_min, a_max, b_min, b_max,
                           k_ab, p_a, q_b, c, d, total_fee,
                           parity_a, parity_b, ineq_code, diff_max,
                           use_mod, m, r, wa, wb,
                           prime_code, div_a, div_b,
                           use_lin, lin_wa, lin_wb, tight_lin_L, tight_lin_U,
                           use_lin2, lin2_wa, lin2_wb, tight_lin2_L, tight_lin2_U,
                           use_gcd, gcd_ga, gcd_gb, gcd_target,
                           use_sum_mod, sum_mod_t, sum_mod_r,
                           use_ratio, ratio_floor) == 1:
                return [k_ab, p_a, q_b, c, d, total_fee, a, b, r, tight_lin_L, tight_lin_U,
                        tight_lin2_L, tight_lin2_U, gcd_target, sum_mod_r, ratio_floor]

    raise RuntimeError('Failed to build a unique valid instance after extensive attempts')

# -------------------------------
# 解枚举与统计（通用费率：k_ab*a*b + p_a*a + q_b*b + c - d = total_fee）
# -------------------------------
def get_pairs(a_min: int, a_max: int, b_min: int, b_max: int,
              k_ab: int, p_a: int, q_b: int, c: int, d: int, total_fee: int,
              parity_a: int, parity_b: int, ineq_code: int, diff_max: int,
              use_mod: bool, m: int, r: int, wa: int, wb: int,
              prime_code: int, div_a: int, div_b: int,
              use_lin: bool, lin_wa: int, lin_wb: int, lin_L: int, lin_U: int,
              use_lin2: bool, lin2_wa: int, lin2_wb: int, lin2_L: int, lin2_U: int,
              use_gcd: bool, gcd_ga: int, gcd_gb: int, gcd_target: int,
              use_sum_mod: bool, sum_mod_t: int, sum_mod_r: int,
              use_ratio: bool, ratio_floor: int) -> List[Tuple[int, int]]:
    pairs: List[Tuple[int, int]] = []
    for a in range(a_min, a_max + 1):
        denom = k_ab * a + q_b
        numer = total_fee - (p_a * a + c - d)
        if denom == 0:
            if numer != 0:
                continue
            for b in range(b_min, b_max + 1):
                if check_constraints(a, b,
                                     parity_a, parity_b,
                                     ineq_code, diff_max,
                                     use_mod, m, r, wa, wb,
                                     prime_code, div_a, div_b,
                                     use_lin, lin_wa, lin_wb, lin_L, lin_U,
                                     use_lin2, lin2_wa, lin2_wb, lin2_L, lin2_U,
                                     use_gcd, gcd_ga, gcd_gb, gcd_target,
                                     use_sum_mod, sum_mod_t, sum_mod_r,
                                     use_ratio, ratio_floor):
                    pairs.append((a, b))
        else:
            if numer % denom != 0:
                continue
            b = numer // denom
            if b_min <= b <= b_max:
                if check_constraints(a, b,
                                     parity_a, parity_b,
                                     ineq_code, diff_max,
                                     use_mod, m, r, wa, wb,
                                     prime_code, div_a, div_b,
                                     use_lin, lin_wa, lin_wb, lin_L, lin_U,
                                     use_lin2, lin2_wa, lin2_wb, lin2_L, lin2_U,
                                     use_gcd, gcd_ga, gcd_gb, gcd_target,
                                     use_sum_mod, sum_mod_t, sum_mod_r,
                                     use_ratio, ratio_floor):
                    pairs.append((a, b))
    pairs.sort(key=lambda t: (t[0], t[1]))
    return pairs

def count_pairs(a_min: int, a_max: int, b_min: int, b_max: int,
                k_ab: int, p_a: int, q_b: int, c: int, d: int, total_fee: int,
                parity_a: int, parity_b: int, ineq_code: int, diff_max: int,
                use_mod: bool, m: int, r: int, wa: int, wb: int,
                prime_code: int, div_a: int, div_b: int,
                use_lin: bool, lin_wa: int, lin_wb: int, lin_L: int, lin_U: int,
                use_lin2: bool, lin2_wa: int, lin2_wb: int, lin2_L: int, lin2_U: int,
                use_gcd: bool, gcd_ga: int, gcd_gb: int, gcd_target: int,
                use_sum_mod: bool, sum_mod_t: int, sum_mod_r: int,
                use_ratio: bool, ratio_floor: int) -> int:
    return len(get_pairs(a_min, a_max, b_min, b_max,
                         k_ab, p_a, q_b, c, d, total_fee,
                         parity_a, parity_b, ineq_code, diff_max,
                         use_mod, m, r, wa, wb,
                         prime_code, div_a, div_b,
                         use_lin, lin_wa, lin_wb, lin_L, lin_U,
                         use_lin2, lin2_wa, lin2_wb, lin2_L, lin2_U,
                         use_gcd, gcd_ga, gcd_gb, gcd_target,
                         use_sum_mod, sum_mod_t, sum_mod_r,
                         use_ratio, ratio_floor))

def get_product(a_min: int, a_max: int, b_min: int, b_max: int,
                k_ab: int, p_a: int, q_b: int, c: int, d: int, total_fee: int,
                parity_a: int, parity_b: int, ineq_code: int, diff_max: int,
                use_mod: bool, m: int, r: int, wa: int, wb: int,
                prime_code: int, div_a: int, div_b: int,
                use_lin: bool, lin_wa: int, lin_wb: int, lin_L: int, lin_U: int,
                use_lin2: bool, lin2_wa: int, lin2_wb: int, lin2_L: int, lin2_U: int,
                use_gcd: bool, gcd_ga: int, gcd_gb: int, gcd_target: int,
                use_sum_mod: bool, sum_mod_t: int, sum_mod_r: int,
                use_ratio: bool, ratio_floor: int) -> int:
    pairs = get_pairs(a_min, a_max, b_min, b_max,
                      k_ab, p_a, q_b, c, d, total_fee,
                      parity_a, parity_b, ineq_code, diff_max,
                      use_mod, m, r, wa, wb,
                      prime_code, div_a, div_b,
                      use_lin, lin_wa, lin_wb, lin_L, lin_U,
                      use_lin2, lin2_wa, lin2_wb, lin2_L, lin2_U,
                      use_gcd, gcd_ga, gcd_gb, gcd_target,
                      use_sum_mod, sum_mod_t, sum_mod_r,
                      use_ratio, ratio_floor)
    if len(pairs) != 1:
        return -1
    a, b = pairs[0]
    return a * b

def get_sum(a_min: int, a_max: int, b_min: int, b_max: int,
            k_ab: int, p_a: int, q_b: int, c: int, d: int, total_fee: int,
            parity_a: int, parity_b: int, ineq_code: int, diff_max: int,
            use_mod: bool, m: int, r: int, wa: int, wb: int,
            prime_code: int, div_a: int, div_b: int,
            use_lin: bool, lin_wa: int, lin_wb: int, lin_L: int, lin_U: int,
            use_lin2: bool, lin2_wa: int, lin2_wb: int, lin2_L: int, lin2_U: int,
            use_gcd: bool, gcd_ga: int, gcd_gb: int, gcd_target: int,
            use_sum_mod: bool, sum_mod_t: int, sum_mod_r: int,
            use_ratio: bool, ratio_floor: int) -> int:
    pairs = get_pairs(a_min, a_max, b_min, b_max,
                      k_ab, p_a, q_b, c, d, total_fee,
                      parity_a, parity_b, ineq_code, diff_max,
                      use_mod, m, r, wa, wb,
                      prime_code, div_a, div_b,
                      use_lin, lin_wa, lin_wb, lin_L, lin_U,
                      use_lin2, lin2_wa, lin2_wb, lin2_L, lin2_U,
                      use_gcd, gcd_ga, gcd_gb, gcd_target,
                      use_sum_mod, sum_mod_t, sum_mod_r,
                      use_ratio, ratio_floor)
    if len(pairs) != 1:
        return -1
    a, b = pairs[0]
    return a + b

def coprime_bool(a_min: int, a_max: int, b_min: int, b_max: int,
                 k_ab: int, p_a: int, q_b: int, c: int, d: int, total_fee: int,
                 parity_a: int, parity_b: int, ineq_code: int, diff_max: int,
                 use_mod: bool, m: int, r: int, wa: int, wb: int,
                 prime_code: int, div_a: int, div_b: int,
                 use_lin: bool, lin_wa: int, lin_wb: int, lin_L: int, lin_U: int,
                 use_lin2: bool, lin2_wa: int, lin2_wb: int, lin2_L: int, lin2_U: int,
                 use_gcd: bool, gcd_ga: int, gcd_gb: int, gcd_target: int,
                 use_sum_mod: bool, sum_mod_t: int, sum_mod_r: int,
                 use_ratio: bool, ratio_floor: int) -> bool:
    pairs = get_pairs(a_min, a_max, b_min, b_max,
                      k_ab, p_a, q_b, c, d, total_fee,
                      parity_a, parity_b, ineq_code, diff_max,
                      use_mod, m, r, wa, wb,
                      prime_code, div_a, div_b,
                      use_lin, lin_wa, lin_wb, lin_L, lin_U,
                      use_lin2, lin2_wa, lin2_wb, lin2_L, lin2_U,
                      use_gcd, gcd_ga, gcd_gb, gcd_target,
                      use_sum_mod, sum_mod_t, sum_mod_r,
                      use_ratio, ratio_floor)
    if len(pairs) != 1:
        return False
    a, b = pairs[0]
    return gcd(a, b) == 1

def get_single_pair_list(a_min: int, a_max: int, b_min: int, b_max: int,
                         k_ab: int, p_a: int, q_b: int, c: int, d: int, total_fee: int,
                         parity_a: int, parity_b: int, ineq_code: int, diff_max: int,
                         use_mod: bool, m: int, r: int, wa: int, wb: int,
                         prime_code: int, div_a: int, div_b: int,
                         use_lin: bool, lin_wa: int, lin_wb: int, lin_L: int, lin_U: int,
                         use_lin2: bool, lin2_wa: int, lin2_wb: int, lin2_L: int, lin2_U: int,
                         use_gcd: bool, gcd_ga: int, gcd_gb: int, gcd_target: int,
                         use_sum_mod: bool, sum_mod_t: int, sum_mod_r: int,
                         use_ratio: bool, ratio_floor: int) -> List[int]:
    pairs = get_pairs(a_min, a_max, b_min, b_max,
                      k_ab, p_a, q_b, c, d, total_fee,
                      parity_a, parity_b, ineq_code, diff_max,
                      use_mod, m, r, wa, wb,
                      prime_code, div_a, div_b,
                      use_lin, lin_wa, lin_wb, lin_L, lin_U,
                      use_lin2, lin2_wa, lin2_wb, lin2_L, lin2_U,
                      use_gcd, gcd_ga, gcd_gb, gcd_target,
                      use_sum_mod, sum_mod_t, sum_mod_r,
                      use_ratio, ratio_floor)
    if len(pairs) != 1:
        return []
    a, b = pairs[0]
    return [a, b]

# 新增：直接返回唯一解下的 a 值
def get_a_value(a_min: int, a_max: int, b_min: int, b_max: int,
                k_ab: int, p_a: int, q_b: int, c: int, d: int, total_fee: int,
                parity_a: int, parity_b: int, ineq_code: int, diff_max: int,
                use_mod: bool, m: int, r: int, wa: int, wb: int,
                prime_code: int, div_a: int, div_b: int,
                use_lin: bool, lin_wa: int, lin_wb: int, lin_L: int, lin_U: int,
                use_lin2: bool, lin2_wa: int, lin2_wb: int, lin2_L: int, lin2_U: int,
                use_gcd: bool, gcd_ga: int, gcd_gb: int, gcd_target: int,
                use_sum_mod: bool, sum_mod_t: int, sum_mod_r: int,
                use_ratio: bool, ratio_floor: int) -> int:
    pair = get_single_pair_list(a_min, a_max, b_min, b_max,
                                k_ab, p_a, q_b, c, d, total_fee,
                                parity_a, parity_b, ineq_code, diff_max,
                                use_mod, m, r, wa, wb,
                                prime_code, div_a, div_b,
                                use_lin, lin_wa, lin_wb, lin_L, lin_U,
                                use_lin2, lin2_wa, lin2_wb, lin2_L, lin2_U,
                                use_gcd, gcd_ga, gcd_gb, gcd_target,
                                use_sum_mod, sum_mod_t, sum_mod_r,
                                use_ratio, ratio_floor)
    if len(pair) != 2:
        return -1
    return pair[0]

# 新增：返回标准格式字符串 [a,b]，避免 YAML 中字符串拼接的引号问题
def get_single_pair_str(a_min: int, a_max: int, b_min: int, b_max: int,
                        k_ab: int, p_a: int, q_b: int, c: int, d: int, total_fee: int,
                        parity_a: int, parity_b: int, ineq_code: int, diff_max: int,
                        use_mod: bool, m: int, r: int, wa: int, wb: int,
                        prime_code: int, div_a: int, div_b: int,
                        use_lin: bool, lin_wa: int, lin_wb: int, lin_L: int, lin_U: int,
                        use_lin2: bool, lin2_wa: int, lin2_wb: int, lin2_L: int, lin2_U: int,
                        use_gcd: bool, gcd_ga: int, gcd_gb: int, gcd_target: int,
                        use_sum_mod: bool, sum_mod_t: int, sum_mod_r: int,
                        use_ratio: bool, ratio_floor: int) -> str:
    pair = get_single_pair_list(a_min, a_max, b_min, b_max,
                                k_ab, p_a, q_b, c, d, total_fee,
                                parity_a, parity_b, ineq_code, diff_max,
                                use_mod, m, r, wa, wb,
                                prime_code, div_a, div_b,
                                use_lin, lin_wa, lin_wb, lin_L, lin_U,
                                use_lin2, lin2_wa, lin2_wb, lin2_L, lin2_U,
                                use_gcd, gcd_ga, gcd_gb, gcd_target,
                                use_sum_mod, sum_mod_t, sum_mod_r,
                                use_ratio, ratio_floor)
    if len(pair) != 2:
        return ''
    return f'[{pair[0]},{pair[1]}]'

# -------------------------------
# 文本生成
# -------------------------------
def _term_ab(k_ab: int) -> str:
    if k_ab == 1:
        return 'a 乘以 b'
    return f'{k_ab} 乘以 a 乘以 b'

def _term_linear(coeff: int, var: str) -> str:
    if coeff == 0:
        return ''
    if coeff == 1:
        return f'加 {var}'
    if coeff == -1:
        return f'减 {var}'
    if coeff > 0:
        return f'加 {coeff} 乘以 {var}'
    return f'减 {abs(coeff)} 乘以 {var}'

def make_fee_text(k_ab: int, p_a: int, q_b: int, c: int, d: int) -> str:
    parts: List[str] = []
    parts.append(_term_ab(k_ab))
    la = _term_linear(p_a, 'a')
    lb = _term_linear(q_b, 'b')
    if la:
        parts.append(la)
    if lb:
        parts.append(lb)
    parts.append(f'加 {c}')
    parts.append(f'减 {d}')
    return ' '.join(parts)

def _expr_weights(wa: int, wb: int) -> str:
    segs: List[str] = []
    if wa != 0:
        if abs(wa) == 1:
            segs.append(('' if wa == 1 else '负 ') + 'a')
        else:
            segs.append(f'{wa} 乘以 a')
    if wb != 0:
        if abs(wb) == 1:
            piece = ('加 ' if wa != 0 and wb > 0 else '减 ' if wa != 0 and wb < 0 else '')
            piece += ('b' if abs(wb) == 1 else f'{abs(wb)} 乘以 b')
            if wb < 0 and wa == 0:
                piece = '负 ' + piece.replace('减 ', '')
            segs.append(piece)
        else:
            piece = ('加 ' if wa != 0 and wb > 0 else '')
            if wa == 0 and wb < 0:
                piece += f'负 {abs(wb)} 乘以 b'
            else:
                if wb > 0:
                    piece += f'{wb} 乘以 b'
                else:
                    piece = (piece if piece else '') + f'负 {abs(wb)} 乘以 b'
            segs.append(piece)
    if not segs:
        return '0'
    s = ' '.join(segs)
    s = s.replace('  ', ' ')
    return s

def make_constraints_text(parity_a: int, parity_b: int, ineq_code: int,
                          diff_max: int, use_mod: bool, m: int, r: int, wa: int, wb: int,
                          prime_code: int, div_a: int, div_b: int,
                          use_lin: bool, lin_wa: int, lin_wb: int, lin_L: int, lin_U: int,
                          use_lin2: bool, lin2_wa: int, lin2_wb: int, lin2_L: int, lin2_U: int,
                          use_gcd: bool, gcd_ga: int, gcd_gb: int, gcd_target: int,
                          use_sum_mod: bool, sum_mod_t: int, sum_mod_r: int,
                          use_ratio: bool, ratio_floor: int) -> str:
    parts: List[str] = []
    if parity_a == 0:
        parts.append('a 为偶数')
    elif parity_a == 1:
        parts.append('a 为奇数')
    if parity_b == 0:
        parts.append('b 为偶数')
    elif parity_b == 1:
        parts.append('b 为奇数')

    if ineq_code == 1:
        parts.append('a 大于 b')
    elif ineq_code == 2:
        parts.append('a 不小于 b')
    elif ineq_code == 3:
        parts.append('a 小于 b')
    elif ineq_code == 4:
        parts.append('a 不大于 b')
    elif ineq_code == 5:
        parts.append('a 不等于 b')

    if isinstance(diff_max, int) and diff_max >= 0:
        parts.append(f'a 与 b 的差的绝对值不超过 {diff_max}')

    if use_mod and m >= 2:
        expr = _expr_weights(wa, wb)
        parts.append(f'{expr} 除以 {m} 的余数为 {r}')

    if prime_code == 1:
        parts.append('a 是质数')
    elif prime_code == 2:
        parts.append('b 是合数')
    elif prime_code == 3:
        parts.append('a 是质数且 b 是合数')

    if isinstance(div_a, int) and div_a >= 2:
        parts.append(f'a 能被 {div_a} 整除')
    if isinstance(div_b, int) and div_b >= 2:
        parts.append(f'b 能被 {div_b} 整除')

    if use_lin:
        parts.append(f'{lin_wa} 乘以 a 加 {lin_wb} 乘以 b 的值在 {lin_L} 到 {lin_U} 之间')

    if use_lin2:
        parts.append(f'{lin2_wa} 乘以 a 加 {lin2_wb} 乘以 b 的值在 {lin2_L} 到 {lin2_U} 之间')

    if use_gcd:
        parts.append(f'a 加 {gcd_ga} 与 b 加 {gcd_gb} 的最大公约数为 {gcd_target}')

    if use_sum_mod and sum_mod_t >= 2:
        parts.append(f'a 加 b 除以 {sum_mod_t} 的余数为 {sum_mod_r}')

    if use_ratio:
        parts.append(f'a 除以 b 的整数部分为 {ratio_floor}')

    if not parts:
        return '无附加约束'
    return ' 且 '.join(parts)

# -------------------------------
# 术语解释文本（供题面使用）
# -------------------------------
def make_glossary_text() -> str:
    return ('术语说明 质数指大于 1 且仅能被 1 和自身整除的数 合数指大于等于 4 且不是质数的数 '
            '最大公约数指两个整数共有因子中的最大值 线性窗口表示某个线性组合的取值范围 '
            '模运算余数表示一个数除以给定模数后剩下的值 '
            '整数部分指向下取整的结果 本题中 b 位于正整数区间 因此 a 除以 b 的整数部分等于 a 与 b 的商向下取整且分母不为 0 '
            '区间为闭区间 即包含端点')