# operation_1_6.py
from typing import List, Tuple, Dict, Any
import random

def xor_fold(nums: List[int]) -> int:
    """
    对整数列表执行按位异或折叠。
    """
    res = 0
    for n in nums:
        if not isinstance(n, int):
            raise TypeError('List contains non-integer.')
        if n < 0:
            raise ValueError('All numbers must be non-negative.')
        res ^= n
    return res

def compute_missing_z(knowns: List[int], target: int) -> int:
    """
    旧接口：Z = target ^ xor_fold(knowns)，Z需为正整数。
    """
    if not isinstance(target, int):
        raise TypeError('Target must be integer.')
    if target < 0:
        raise ValueError('Target must be non-negative.')
    base = xor_fold(knowns)
    z = target ^ base
    if not isinstance(z, int):
        raise TypeError('Computed Z is not an integer.')
    if z <= 0:
        raise ValueError('Computed Z is not positive.')
    return z

def compose_rhs(parts: List[int]) -> int:
    """
    将片段按位异或合成为 target。
    """
    if not isinstance(parts, list) or len(parts) < 2:
        raise ValueError('parts must be a list with length >= 2')
    return xor_fold(parts)

def compute_missing_z_from_parts(knowns: List[int], rhs_parts: List[int]) -> int:
    """
    新接口：根据 rhs_parts 先合成 target，再解出 Z。
    """
    target = compose_rhs(rhs_parts)
    return compute_missing_z(knowns, target)

def hamming_weight(n: int) -> int:
    """
    计算整数二进制表示中 1 的位数。
    """
    if n < 0:
        raise ValueError('n must be non-negative.')
    return bin(n).count('1')

def rand_mask(bits: int) -> int:
    """
    生成包含给定位宽内若干随机置位的掩码，至少一位为 1。
    bits: 位宽限制在 1~24。
    """
    if bits < 1:
        bits = 1
    if bits > 24:
        bits = 24
    mask = 0
    for i in range(bits):
        if random.random() < 0.5:
            mask |= (1 << i)
    if mask == 0:
        mask = 1 << random.randint(0, max(bits - 1, 0))
    return mask

def calc_mod(z: int, m: int) -> int:
    """
    计算 z 对 m 的余数。
    """
    if m <= 1:
        raise ValueError('mod base must be >= 2')
    return z % m

def calc_bounds(z: int) -> Tuple[int, int]:
    """
    根据 z 随机生成一个包含 z 的正整数区间 [low, high]。
    低端偏移与高端偏移随机，确保 1 <= low <= z <= high。
    为增强唯一性，默认区间宽度相对收紧（3~7）。
    """
    max_low_shift = min(z, 8)
    max_high_shift = 8
    off_low = random.randint(0, max_low_shift)
    off_high = random.randint(0, max_high_shift)
    low = max(1, z - off_low)
    high = z + off_high
    if high - low < 2:
        pad = 2 - (high - low)
        high = high + pad
    return (low, high)

def make_grouping(n: int) -> List[int]:
    """
    将 n 个已知项随机分成 2~3 组，每组至少含 1 项。返回各组大小列表，和为 n。
    """
    if n < 1:
        return [0]
    group_cnt = random.randint(2, 3) if n >= 2 else 1
    if group_cnt == 1:
        return [n]
    if group_cnt == 2:
        first = random.randint(1, n - 1)
        return [first, n - first]
    # group_cnt == 3
    remain = n - 3
    g1 = 1 + random.randint(0, remain)
    remain2 = remain - (g1 - 1)
    g2 = 1 + random.randint(0, max(remain2, 0))
    g3 = n - g1 - g2
    if g3 < 1:
        g3 = 1
        if g2 > 1:
            g2 -= 1
        else:
            g1 -= 1
    return [g1, g2, g3]

def format_lhs(knowns: List[int], grouping: List[int]) -> str:
    """
    将已知项按 grouping 分组并格式化为括号分组的异或表达式，不含 Z 与等号。
    例如 knowns=[a,b,c,d], grouping=[2,2] -> '(a※b)※(c※d)'
    """
    parts = []
    idx = 0
    for g in grouping:
        seg = knowns[idx: idx + g]
        idx += g
        seg_str = '※'.join(str(x) for x in seg)
        parts.append(f'({seg_str})')
    return '※'.join(parts)

def sum_digits(n: int) -> int:
    """
    计算十进制数位和。
    """
    if n < 0:
        raise ValueError('n must be non-negative.')
    s = 0
    while n > 0:
        s += (n % 10)
        n //= 10
    return s

def _count_satisfying(bundle: Dict[str, Any]) -> int:
    """
    统计在 bounds 区间内满足 bundle 全部约束的整数个数。
    """
    if 'bounds' not in bundle:
        return 0
    low = bundle['bounds'].get('low', 0)
    high = bundle['bounds'].get('high', -1)
    if not isinstance(low, int) or not isinstance(high, int) or low > high:
        return 0
    cnt = 0
    for x in range(low, high + 1):
        if validate_constraints_bundle(x, bundle):
            cnt += 1
            if cnt > 1:
                return cnt
    return cnt

def gen_constraints_bundle(z: int) -> Dict[str, Any]:
    """
    随机生成侧约束集合，必含 bounds，其余从池中选取 2~4 个：
    池：mod, andmask, hamming, parity, digitsum
    """
    pool = ['mod', 'andmask', 'hamming', 'parity', 'digitsum']
    choose_k = random.randint(2, 4)
    chosen = random.sample(pool, choose_k)

    bundle: Dict[str, Any] = {'types': ['bounds'] + chosen}

    low, high = calc_bounds(z)
    bundle['bounds'] = {'low': low, 'high': high}

    if 'mod' in chosen:
        base = random.randint(3, 11)
        rem = calc_mod(z, base)
        bundle['mod'] = {'base': base, 'rem': rem}
    if 'andmask' in chosen:
        bits = max(3, min(12, max(z.bit_length(), 4)))
        mask = rand_mask(bits)
        result = z & mask
        bundle['andmask'] = {'mask': mask, 'result': result}
    if 'hamming' in chosen:
        bundle['hamming'] = {'count': hamming_weight(z)}
    if 'parity' in chosen:
        bundle['parity'] = {'even': (z % 2 == 0)}
    if 'digitsum' in chosen:
        bundle['digitsum'] = {'sum': sum_digits(z)}

    return bundle

def format_constraints_text(bundle: Dict[str, Any]) -> str:
    """
    将约束集合格式化为自然语言串：一二三编号，分号分隔，整体置于中文括号内，结尾句号。
    """
    idx_cn = ['一', '二', '三', '四', '五', '六', '七', '八']
    parts: List[str] = []
    i = 0

    if 'bounds' in bundle:
        low = bundle['bounds']['low']
        high = bundle['bounds']['high']
        parts.append(f"{idx_cn[i]}X为正整数且位于闭区间[{low},{high}]")
        i += 1

    for tp in bundle.get('types', []):
        if tp == 'bounds':
            continue
        if tp == 'mod' and 'mod' in bundle:
            base = bundle['mod']['base']
            rem = bundle['mod']['rem']
            parts.append(f"{idx_cn[i]}X对{base}的余数为{rem}")
            i += 1
        elif tp == 'andmask' and 'andmask' in bundle:
            mask = bundle['andmask']['mask']
            result = bundle['andmask']['result']
            parts.append(f"{idx_cn[i]}X与掩码{mask}按位与的结果为{result}")
            i += 1
        elif tp == 'hamming' and 'hamming' in bundle:
            cnt = bundle['hamming']['count']
            parts.append(f"{idx_cn[i]}X的二进制表示中1的位数为{cnt}")
            i += 1
        elif tp == 'parity' and 'parity' in bundle:
            even = bundle['parity']['even']
            parts.append(f"{idx_cn[i]}X为{'偶数' if even else '奇数'}")
            i += 1
        elif tp == 'digitsum' and 'digitsum' in bundle:
            s = bundle['digitsum']['sum']
            parts.append(f"{idx_cn[i]}X的十进制数位和等于{s}")
            i += 1

    if not parts:
        return ""
    return '（' + '；'.join(parts) + '。）'

def validate_constraints_bundle(val: int, bundle: Dict[str, Any]) -> bool:
    """
    统一校验器：按 bundle 中已选约束逐条校验。用于任意正整数 val。
    """
    if not isinstance(val, int):
        return False
    if val <= 0:
        return False

    b = bundle.get('bounds')
    if not b:
        return False
    low = b.get('low')
    high = b.get('high')
    if not isinstance(low, int) or not isinstance(high, int):
        return False
    if low > high:
        return False
    if not (low <= val <= high):
        return False

    types = bundle.get('types', [])
    if 'mod' in types:
        m = bundle.get('mod', {})
        base = m.get('base')
        rem = m.get('rem')
        if not isinstance(base, int) or base <= 1:
            return False
        if val % base != rem:
            return False

    if 'andmask' in types:
        a = bundle.get('andmask', {})
        mask = a.get('mask')
        result = a.get('result')
        if not isinstance(mask, int) or mask < 0:
            return False
        if (val & mask) != result:
            return False

    if 'hamming' in types:
        h = bundle.get('hamming', {})
        count = h.get('count')
        if not isinstance(count, int):
            return False
        if hamming_weight(val) != count:
            return False

    if 'parity' in types:
        p = bundle.get('parity', {})
        even = p.get('even')
        if not isinstance(even, bool):
            return False
        if (val % 2 == 0) != even:
            return False

    if 'digitsum' in types:
        d = bundle.get('digitsum', {})
        s = d.get('sum')
        if not isinstance(s, int):
            return False
        if sum_digits(val) != s:
            return False

    return True

def split_rhs(target: int) -> List[int]:
    """
    将 target 拆分为 2~4 个正整数片段，其按位异或等于 target。
    片段位宽控制在 4~12 位，且与 target 位宽接近，提升可计算性。
    """
    if not isinstance(target, int) or target < 0:
        raise ValueError('target must be non-negative int')
    k = random.randint(2, 4)
    parts: List[int] = []
    bits = max(1, target.bit_length())
    acc = 0
    for _ in range(k - 1):
        # 控制在 4~12 位，且围绕 target 位宽 ±2 波动
        r_bits = bits + random.randint(-2, 2)
        r_bits = max(4, min(12, r_bits))
        r = random.getrandbits(r_bits)
        r |= 1  # 避免为 0
        parts.append(r)
        acc ^= r
    last = target ^ acc
    if last == 0:
        parts[-1] ^= 1
        last = target ^ xor_fold(parts)
        if last == 0:
            last = 1
            parts[0] ^= 1
    parts.append(last)
    for p in parts:
        if not isinstance(p, int) or p <= 0:
            raise ValueError('split result invalid')
    return parts

def format_rhs_parts_text(parts: List[int]) -> str:
    """
    将 RHS 片段格式化为中文串，如果是 2 段使用 与，3~4 段使用 顿号。
    """
    if len(parts) == 2:
        return f"{parts[0]}与{parts[1]}"
    return '、'.join(str(x) for x in parts)

def gen_rhs_constraints_bundle(x_val: int) -> Dict[str, Any]:
    """
    为未知片段 X 生成侧约束集合，结构与 gen_constraints_bundle 一致，但自适应保证在区间内唯一。
    """
    bundle = gen_constraints_bundle(x_val)

    all_types = ['mod', 'andmask', 'hamming', 'parity', 'digitsum']
    used = set(bundle.get('types', []))
    types_order = bundle['types'][:]
    add_order = [t for t in all_types if t not in used]

    for _ in range(12):
        if _count_satisfying(bundle) == 1:
            bundle['types'] = types_order
            return bundle

        if add_order:
            tp = add_order.pop(0)
            if tp == 'mod':
                base = random.randint(5, 13)
                rem = calc_mod(x_val, base)
                bundle['mod'] = {'base': base, 'rem': rem}
            elif tp == 'andmask':
                bits = max(6, min(12, max(x_val.bit_length(), 8)))
                mask = rand_mask(bits)
                result = x_val & mask
                bundle['andmask'] = {'mask': mask, 'result': result}
            elif tp == 'hamming':
                bundle['hamming'] = {'count': hamming_weight(x_val)}
            elif tp == 'parity':
                bundle['parity'] = {'even': (x_val % 2 == 0)}
            elif tp == 'digitsum':
                bundle['digitsum'] = {'sum': sum_digits(x_val)}
            types_order.append(tp)
            used.add(tp)
            continue

        b = bundle['bounds']
        low = b['low']
        high = b['high']
        width = random.choice([3, 5, 7])
        new_low = max(1, x_val - width // 2)
        new_high = max(new_low + 2, x_val + width // 2)
        bundle['bounds'] = {'low': new_low, 'high': new_high}

    bundle['bounds'] = {'low': x_val, 'high': x_val}
    if 'bounds' not in bundle['types']:
        types_order.insert(0, 'bounds')
    bundle['types'] = types_order
    return bundle

def format_rhs_parts_text_except(parts: List[int], hidden_idx: int) -> str:
    """
    返回除去索引 hidden_idx 后的片段文本。
    1 个片段：直接数值；2 个片段：用 与；3+：用 顿号。
    """
    remain = [parts[i] for i in range(len(parts)) if i != hidden_idx]
    if len(remain) == 0:
        return ''
    if len(remain) == 1:
        return f"{remain[0]}"
    if len(remain) == 2:
        return f"{remain[0]}与{remain[1]}"
    return '、'.join(str(x) for x in remain)

def verify_uniqueness_rhs(knowns: List[int], rhs_parts: List[int], hidden_idx: int, bundle: Dict[str, Any]) -> bool:
    """
    在 bounds 区间内验证未知片段 X 的唯一性：枚举区间内 x，统计满足
    validate_constraints_bundle(x, bundle)
    的 x 个数是否为 1。若超过 1 个则立即返回 False。
    """
    if 'bounds' not in bundle:
        return False
    b = bundle['bounds']
    low = b.get('low')
    high = b.get('high')
    if not isinstance(low, int) or not isinstance(high, int) or low > high:
        return False
    count = 0
    for x in range(low, high + 1):
        if not validate_constraints_bundle(x, bundle):
            continue
        count += 1
        if count > 1:
            return False
    return count == 1

def list_len(lst: List[Any]) -> int:
    """
    返回列表长度。
    """
    return len(lst)

def rand_index(lst: List[Any]) -> int:
    """
    返回列表的随机合法索引，若列表为空返回0。
    """
    if not isinstance(lst, list) or len(lst) == 0:
        return 0
    return random.randint(0, len(lst) - 1)

def wrap_brackets(z: int) -> str:
    """
    将整数 z 包装为固定格式字符串 [[z]]。
    """
    if not isinstance(z, int):
        raise TypeError('z must be integer.')
    return f'[[{z}]]'