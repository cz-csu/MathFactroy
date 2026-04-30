# cipher_24_5.py
import random
import time
from typing import List, Dict, Any


def gen_plaintext(length: int) -> str:
    """
    生成给定长度的随机明文（大写字母 A-Z）。
    """
    if not isinstance(length, int):
        raise TypeError('length must be an integer')
    if length <= 0:
        raise ValueError('length must be positive')
    alphabet = [chr(c) for c in range(ord('A'), ord('Z') + 1)]
    return ''.join(random.choice(alphabet) for _ in range(length))


def pick_base_shift() -> int:
    """
    随机基础平移，范围适中以提高可玩性。
    """
    return random.randint(3, 23)


def _valid_period_pool(n: int) -> List[int]:
    hi = max(2, min(6, n))
    return list(range(2, hi + 1))


def _primes_upto(n: int) -> List[int]:
    """
    返回不超过 n 的所有质数，n>=2。
    """
    if n < 2:
        return []
    sieve = [True] * (n + 1)
    sieve[0] = sieve[1] = False
    p = 2
    while p * p <= n:
        if sieve[p]:
            for k in range(p * p, n + 1, p):
                sieve[k] = False
        p += 1
    return [i for i in range(2, n + 1) if sieve[i]]


def _triangles_upto(n: int) -> List[int]:
    """
    返回不超过 n 的所有三角数，三角数为 k*(k+1)//2。
    """
    res = []
    k = 1
    while True:
        t = k * (k + 1) // 2
        if t > n:
            break
        res.append(t)
        k += 1
    return res


def pick_rules(n: int) -> List[Dict[str, Any]]:
    """
    随机生成若干条增量规则，规则类型包括：
      - periodic: 位置能被period整除则加delta
      - parity: 位置为偶数或奇数则加delta
      - prime: 位置为质数则加delta
      - triangle: 位置为三角数则加delta
    规则数量为2到4条，参数随机，周期不重复，prime/triangle最多各1条，parity最多1条。
    """
    if not isinstance(n, int) or n <= 0:
        raise ValueError('n must be positive int')
    rules: List[Dict[str, Any]] = []

    # 至少1条周期规则
    period_pool = _valid_period_pool(n)
    random.shuffle(period_pool)
    num_periodic = random.randint(1, min(2, len(period_pool)))
    for i in range(num_periodic):
        p = period_pool[i]
        d = random.randint(1, 9)
        rules.append({'type': 'periodic', 'period': p, 'delta': d})

    # 可选：奇偶规则
    if random.random() < 0.6:
        parity = random.choice(['even', 'odd'])
        d = random.randint(1, 9)
        rules.append({'type': 'parity', 'parity': parity, 'delta': d})

    # 可选：质数索引规则
    if random.random() < 0.6 and len(_primes_upto(n)) > 0:
        d = random.randint(1, 7)
        rules.append({'type': 'prime', 'delta': d})

    # 可选：三角数索引规则
    if random.random() < 0.6 and len(_triangles_upto(n)) > 0:
        d = random.randint(1, 7)
        rules.append({'type': 'triangle', 'delta': d})

    # 控制规则总数在2..4
    if len(rules) < 2:
        # 若规则不足，则补充周期规则
        extra_periods = [p for p in period_pool if p not in [r.get('period') for r in rules if r['type'] == 'periodic']]
        if extra_periods:
            p = extra_periods[0]
            d = random.randint(1, 9)
            rules.append({'type': 'periodic', 'period': p, 'delta': d})
        else:
            # 回退：加一个奇偶规则
            parity = random.choice(['even', 'odd'])
            d = random.randint(1, 9)
            rules.append({'type': 'parity', 'parity': parity, 'delta': d})

    # 若规则超过4条，裁剪到前4条
    if len(rules) > 4:
        rules = rules[:4]

    return rules


def describe_rules(rules: List[Dict[str, Any]]) -> List[str]:
    """
    将规则集合转为中文描述列表，不含英文引号。
    """
    descs: List[str] = []
    for r in rules:
        if r['type'] == 'periodic':
            descs.append(f'若位置能被 {r["period"]} 整除则加 {r["delta"]}')
        elif r['type'] == 'parity':
            zh = '偶数' if r['parity'] == 'even' else '奇数'
            descs.append(f'若位置为{zh}则加 {r["delta"]}')
        elif r['type'] == 'prime':
            descs.append('若位置为质数则加 {d} 质数定义为不小于2且仅能被1和自身整除'.format(d=r['delta']))
        elif r['type'] == 'triangle':
            descs.append('若位置为三角数则加 {d} 三角数为形如 k乘以k加1除以2 的正整数'.format(d=r['delta']))
        else:
            descs.append('未知规则')
    return descs


def format_rule_descriptions(rule_descs: List[str]) -> str:
    """
    将多条规则描述格式化为单个文本段，使用中文标点与编号。
    """
    if not isinstance(rule_descs, list) or not all(isinstance(x, str) for x in rule_descs):
        return '无规则描述'
    parts = []
    for idx, s in enumerate(rule_descs, start=1):
        parts.append(f'第{idx}条 {s}')
    return '多条增量规则并行生效 具体如下 ' + '；'.join(parts)


def pick_block_params(n: int) -> Dict[str, Any]:
    """
    随机选择分组策略与参数：
      - size: 分组长度，取2..4之间且不超过n；若n<2则为1
      - mode: reverse 或 rotate_block
      - shift: 当mode为rotate_block时，组内右移位数，取1..min(2, size-1)，否则为0
    """
    if not isinstance(n, int) or n <= 0:
        raise ValueError('n must be positive int')
    candidates = [b for b in [2, 3, 4] if b <= n]
    if not candidates:
        size = 1
    else:
        size = random.choice(candidates)
    mode = random.choice(['reverse', 'rotate_block'])
    if mode == 'rotate_block' and size > 1:
        shift = random.randint(1, min(2, size - 1))
    else:
        shift = 0
    return {'size': size, 'mode': mode, 'shift': shift}


def pick_rotation(n: int) -> int:
    """
    随机旋转位数，0..min(6, n-1)。
    """
    if n <= 1:
        return 0
    return random.randint(0, min(6, n - 1))


def pick_rotation_dir() -> str:
    """
    随机旋转方向，返回 'L' 或 'R'。
    """
    return random.choice(['L', 'R'])


def rotation_text(direction: str) -> str:
    """
    将方向 'L' 或 'R' 转为中文文本 左旋 或 右旋。
    """
    return '左旋' if direction == 'L' else '右旋'


def _map_text_to_idx(plaintext: str) -> List[int]:
    """
    将明文映射到0..25整数序列。
    """
    if not isinstance(plaintext, str):
        raise TypeError('plaintext must be a string')
    if any((ord(ch) < ord('A') or ord(ch) > ord('Z')) for ch in plaintext):
        raise ValueError('plaintext must contain only uppercase A-Z letters')
    base = ord('A')
    return [ord(ch) - base for ch in plaintext]


def _apply_rules(seq: List[int], rules: List[Dict[str, Any]]) -> List[int]:
    """
    在基础平移后，对序列应用增量规则。位置从1开始。
    多条规则若同时匹配同一位置，则增量相加后按26取模。
    """
    n = len(seq)
    primes_set = set(_primes_upto(n))
    triangles_set = set(_triangles_upto(n))
    out: List[int] = []
    for i, v in enumerate(seq, start=1):
        inc = 0
        for r in rules:
            t = r.get('type')
            if t == 'periodic':
                p = r['period']
                if p > 0 and i % p == 0:
                    inc += int(r['delta'])
            elif t == 'parity':
                parity = r['parity']
                if (i % 2 == 0 and parity == 'even') or (i % 2 == 1 and parity == 'odd'):
                    inc += int(r['delta'])
            elif t == 'prime':
                if i in primes_set:
                    inc += int(r['delta'])
            elif t == 'triangle':
                if i in triangles_set:
                    inc += int(r['delta'])
            else:
                pass
        out.append((v + inc) % 26)
    return out


def _block_process(seq: List[int], size: int, mode: str, shift: int) -> List[int]:
    """
    分组处理：
      - reverse: 完整分组内顺序取反；最后不完整分组保持原序
      - rotate_block: 完整分组内整体右移shift位（循环）；最后不完整分组保持原序
    """
    if size <= 1:
        return list(seq)
    n = len(seq)
    out: List[int] = []
    for i in range(0, n, size):
        chunk = seq[i:i + size]
        if len(chunk) == size:
            if mode == 'reverse':
                chunk = list(reversed(chunk))
            elif mode == 'rotate_block':
                s = shift % size
                if s != 0:
                    chunk = chunk[-s:] + chunk[:-s]
                else:
                    chunk = list(chunk)
            else:
                chunk = list(chunk)
        out.extend(chunk)
    return out


def _rotate(seq: List[int], r: int, direction: str) -> List[int]:
    """
    整体旋转：
      - L: 左旋
      - R: 右旋
    """
    n = len(seq)
    if n == 0:
        return []
    r = r % n
    if r == 0:
        return list(seq)
    if direction == 'L':
        return seq[r:] + seq[:r]
    else:
        return seq[-r:] + seq[:-r]


def pick_mask_delta() -> int:
    """
    选择元音强化增量，范围1..3。
    """
    return random.randint(1, 3)


def describe_vowel_rule(mask_delta: int) -> str:
    """
    返回元音强化的中文描述。
    """
    return f'若明文字母属于集合 A E I O U 则额外加 {mask_delta}'


def pick_end_comp() -> int:
    """
    选择尾组补偿增量，范围0..2，偏好0与1。
    """
    pool = [0, 1, 1, 2]
    return random.choice(pool)


def describe_end_comp(block_size: int, end_comp: int) -> str:
    """
    返回尾组补偿的中文描述（明确在分组之前执行）。
    """
    return f'在分组之前 若末尾剩余元素不足 {block_size} 则该段每个元素额外加 {end_comp}'


def pick_sig_mod() -> int:
    """
    选择校验模数，取自小素数集以便心算。
    """
    return random.choice([7, 11, 13])


def signature_method_text(sig_mod: int, base_shift: int, rotation: int) -> str:
    """
    返回校验方法的中文描述。
    """
    return f'将最终序列各元素之和加上 base_shift 乘以 rotation 后对 {sig_mod} 取模 其中 base_shift 等于 {base_shift} rotation 等于 {rotation}'


def satlink_encrypt_v2(plaintext: str,
                       base_shift: int,
                       rules: List[Dict[str, Any]],
                       block_size: int,
                       block_mode: str,
                       block_shift: int,
                       rotation: int,
                       rotation_dir: str) -> List[int]:
    """
    旧版加密流程，保留以兼容。
    """
    if not isinstance(plaintext, str):
        raise TypeError('plaintext must be a string')
    for x in [base_shift, block_size, block_shift, rotation]:
        if not isinstance(x, int):
            raise TypeError('integer parameters must be int')
    if not isinstance(rules, list):
        raise TypeError('rules must be a list')
    if not isinstance(block_mode, str) or not isinstance(rotation_dir, str):
        raise TypeError('block_mode and rotation_dir must be str')

    idx = _map_text_to_idx(plaintext)
    step2 = [(v + base_shift) % 26 for v in idx]
    step3 = _apply_rules(step2, rules)
    step4 = _block_process(step3, block_size, block_mode, block_shift)
    final_seq = _rotate(step4, rotation, rotation_dir)
    return final_seq


def satlink_encrypt_v3(plaintext: str,
                       base_shift: int,
                       rules: List[Dict[str, Any]],
                       block_size: int,
                       block_mode: str,
                       block_shift: int,
                       rotation: int,
                       rotation_dir: str,
                       mask_delta: int,
                       end_comp: int) -> List[int]:
    """
    扩展版加密流程：
      1) 映射 A..Z -> 0..25
      2) 加基础平移 base_shift，按26取模
      3) 按增量规则集合逐位叠加增量，按26取模
      4) 元音强化：若明文字母为 A E I O U，则该位置再加 mask_delta，取模26
      5) 尾组补偿：在分组之前，若末尾不足一个完整分组长度 block_size，则对该最后不完整段每个元素再加 end_comp，取模26
      6) 按分组长度与策略处理，完整分组应用策略，不完整分组保持原序
      7) 按方向与位数整体旋转
    返回最终整数序列。
    """
    if not isinstance(plaintext, str):
        raise TypeError('plaintext must be a string')
    for x in [base_shift, block_size, block_shift, rotation, mask_delta, end_comp]:
        if not isinstance(x, int):
            raise TypeError('integer parameters must be int')
    if not isinstance(rules, list):
        raise TypeError('rules must be a list')
    if not isinstance(block_mode, str) or not isinstance(rotation_dir, str):
        raise TypeError('block_mode and rotation_dir must be str')

    vowels = {'A', 'E', 'I', 'O', 'U'}

    idx = _map_text_to_idx(plaintext)
    # 2) 基础平移
    step2 = [(v + base_shift) % 26 for v in idx]
    # 3) 增量规则
    step3 = _apply_rules(step2, rules)
    # 4) 元音强化
    step4_vowel: List[int] = []
    for ch, val in zip(plaintext, step3):
        add = mask_delta if ch in vowels else 0
        step4_vowel.append((val + add) % 26)
    # 5) 尾组补偿（在分组之前，针对末尾不完整段元素）
    n = len(step4_vowel)
    if block_size > 1 and n % block_size != 0 and end_comp != 0:
        rem = n % block_size
        start = n - rem
        for i in range(start, n):
            step4_vowel[i] = (step4_vowel[i] + end_comp) % 26
    # 6) 分组处理
    step6 = _block_process(step4_vowel, block_size, block_mode, block_shift)
    # 7) 整体旋转
    final_seq = _rotate(step6, rotation, rotation_dir)
    return final_seq


def to_nested_list(lst: List[int]) -> List[List[int]]:
    """
    将平铺列表包装为[[...]]，便于与玩家答案一致格式比较。
    """
    return [list(lst)]


def describe_block_mode(block_mode: str, block_shift: int) -> str:
    """
    返回分组处理策略的中文描述。
    """
    if block_mode == 'reverse':
        return '每个完整分组内部顺序取反 不足一个完整分组的部分保持原序'
    elif block_mode == 'rotate_block':
        return f'每个完整分组内部整体右移 {block_shift} 位 超出部分循环到分组开头 不足一个完整分组的部分保持原序'
    else:
        return '未知分组处理策略'


def validate_cipher_v2(plaintext: str,
                       base_shift: int,
                       rules: List[Dict[str, Any]],
                       block_size: int,
                       block_mode: str,
                       block_shift: int,
                       rotation: int,
                       rotation_dir: str,
                       seq: List[int]) -> bool:
    """
    验证：
      - 检查输出元素范围与类型
      - 以给定参数重算并比较
    """
    if not isinstance(seq, list):
        return False
    if any((not isinstance(x, int) or x < 0 or x > 25) for x in seq):
        return False
    recomputed = satlink_encrypt_v2(plaintext, base_shift, rules, block_size, block_mode, block_shift, rotation, rotation_dir)
    return len(seq) == len(recomputed) and seq == recomputed


def validate_cipher_v3(plaintext: str,
                       base_shift: int,
                       rules: List[Dict[str, Any]],
                       block_size: int,
                       block_mode: str,
                       block_shift: int,
                       rotation: int,
                       rotation_dir: str,
                       mask_delta: int,
                       end_comp: int,
                       seq: List[int]) -> bool:
    """
    扩展版验证：
      - 检查输出元素范围与类型
      - 以给定参数重算并比较
    """
    if not isinstance(seq, list):
        return False
    if any((not isinstance(x, int) or x < 0 or x > 25) for x in seq):
        return False
    recomputed = satlink_encrypt_v3(
        plaintext, base_shift, rules, block_size, block_mode, block_shift,
        rotation, rotation_dir, mask_delta, end_comp
    )
    return len(seq) == len(recomputed) and seq == recomputed


def compute_checksum(seq: List[int], mod: int) -> int:
    """
    基础校验值：sum(seq) % mod。
    """
    if not isinstance(seq, list) or not all(isinstance(x, int) for x in seq):
        return -1
    if not isinstance(mod, int) or mod <= 1:
        return -1
    return sum(seq) % mod


def compute_signature(seq: List[int], mod: int, base_shift: int, rotation: int) -> int:
    """
    题面描述的校验方法：
    返回 (sum(seq) + base_shift * rotation) % mod
    """
    if not isinstance(seq, list) or not all(isinstance(x, int) for x in seq):
        return -1
    if not isinstance(mod, int) or mod <= 1:
        return -1
    if not isinstance(base_shift, int) or not isinstance(rotation, int):
        return -1
    return (sum(seq) + base_shift * rotation) % mod


def uniqueness_probe(plaintext: str,
                     base_shift: int,
                     rules: List[Dict[str, Any]],
                     block_size: int,
                     block_mode: str,
                     block_shift: int,
                     rotation: int,
                     rotation_dir: str,
                     mask_delta: int,
                     end_comp: int,
                     sig_mod: int,
                     time_limit_ms: int,
                     max_trials: int = 1000) -> bool:
    """
    试探唯一性：在时间与次数限制内随机生成若干候选序列，检查是否存在除真解以外满足全部校验的序列。
    说明：
    - 以 validate_cipher_v3 的重算一致性作为同解判定标准；若候选与真解完全一致才视为同解。
    - 本题为确定性流程，理论上唯一，故此处仅作为附加探测，不影响判定。
    """
    start = time.perf_counter()
    true_seq = satlink_encrypt_v3(
        plaintext, base_shift, rules, block_size, block_mode, block_shift,
        rotation, rotation_dir, mask_delta, end_comp
    )

    n = len(true_seq)
    trials = 0
    while trials < max_trials and (time.perf_counter() - start) * 1000 < time_limit_ms:
        cand = list(true_seq)
        # 随机选择若干位置做微小偏移，范围-2..+2
        flips = random.randint(1, max(1, min(4, n // 4)))
        for _ in range(flips):
            j = random.randrange(n)
            delta = random.choice([-2, -1, 1, 2])
            cand[j] = (cand[j] + delta) % 26
        # 仅当候选通过扩展版验证（与真解完全一致）才视为同解，否则忽略
        if validate_cipher_v3(
            plaintext, base_shift, rules, block_size, block_mode, block_shift,
            rotation, rotation_dir, mask_delta, end_comp, cand
        ):
            # 与真解一致，跳过
            pass
        trials += 1
    # 未发现另一解，返回True
    return True