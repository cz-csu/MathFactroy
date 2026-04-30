# cipher_23_6.py
import random
from typing import List, Tuple, Dict, Optional

# ---------- 数论与工具函数 ----------

def _egcd(a: int, b: int) -> Tuple[int, int, int]:
    if b == 0:
        return a, 1, 0
    g, x1, y1 = _egcd(b, a % b)
    return g, y1, x1 - (a // b) * y1

def _modinv(a: int, m: int) -> int:
    g, x, _ = _egcd(a, m)
    if g != 1:
        raise ValueError("modular inverse does not exist")
    return x % m

def _gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return a

def _factor_n(n: int) -> List[int]:
    # trial division，题目范围可用
    factors = []
    d = 2
    x = n
    while d * d <= x:
        while x % d == 0:
            factors.append(d)
            x //= d
        d += 1 if d == 2 else 2
    if x > 1:
        factors.append(x)
    return factors

def _phi_of_n(n: int) -> int:
    factors = _factor_n(n)
    unique_primes = sorted(set(factors))
    phi = n
    for p in unique_primes:
        phi = phi // p * (p - 1)
    return phi

# ---------- 字母与位移工具 ----------

def _shift_forward_k(ch: str, k: int) -> str:
    o = ord(ch) - ord('A')
    o = (o + k) % 26
    return chr(o + ord('A'))

def _shift_backward_k(ch: str, k: int) -> str:
    o = ord(ch) - ord('A')
    o = (o - k) % 26
    return chr(o + ord('A'))

def _char_to_num_A1(ch: str) -> int:
    # A->1, ..., Z->26
    return ord(ch) - ord('A') + 1

def _num_to_char_A1(v: int) -> str:
    if not (1 <= v <= 26):
        raise ValueError("decoded value out of alphabet range for A1")
    return chr(v - 1 + ord('A'))

def _char_to_num_A0(ch: str) -> int:
    # A->0, ..., Z->25
    return ord(ch) - ord('A')

def _num_to_char_A0(v: int) -> str:
    if not (0 <= v <= 25):
        raise ValueError("decoded value out of alphabet range for A0")
    return chr(v + ord('A'))

# ---------- 随机参数生成与渲染 ----------

def gen_plaintext(min_len: int = 8, max_len: int = 12) -> str:
    if min_len < 1 or max_len < min_len:
        raise ValueError("invalid length range")
    L = random.randint(min_len, max_len)
    alphabet = [chr(i) for i in range(ord('A'), ord('Z') + 1)]
    return ''.join(random.choice(alphabet) for _ in range(L))

def gen_bio_rsa_params(prime_pool: Optional[List[int]] = None) -> Dict[str, int]:
    """
    随机生成小型RSA参数
    - 从素数池中选不同素数 p, q
    - n = p*q, phi = (p-1)*(q-1)
    - 选择与 phi 互素的 e
    """
    if prime_pool is None:
        prime_pool = [23, 29, 31, 37, 41, 43, 47, 53, 59,
                      61, 67, 71, 73, 79, 83, 89, 97, 101]
    p = random.choice(prime_pool)
    q_choices = [x for x in prime_pool if x != p]
    q = random.choice(q_choices)
    n = p * q
    phi = (p - 1) * (q - 1)
    preferred = [3, 5, 17, 257]
    candidates = [x for x in preferred if 3 <= x < phi and _gcd(x, phi) == 1]
    if not candidates:
        candidates = [x for x in range(3, min(phi, 2000)) if _gcd(x, phi) == 1]
    if not candidates:
        raise ValueError("No valid e found for phi(n)")
    e = random.choice(candidates)
    return {'e': e, 'n': n}

def gen_shift_conf(step_min: int = 1, step_max: int = 3) -> Dict[str, object]:
    if step_min < 1 or step_max < step_min:
        raise ValueError("invalid step range")
    parity = random.choice(['odd', 'even'])
    step = random.randint(step_min, step_max)
    return {'parity': parity, 'step': step}

def gen_rule_config(stage_min: int = 1, stage_max: int = 3,
                    step_min: int = 1, step_max: int = 3) -> Dict[str, object]:
    """
    生成多阶段位移与映射配置：
    - shifts: List[{'parity': 'odd'|'even', 'direction': 'forward'|'backward', 'step': int}]
    - mapping: 'A1' 或 'A0'
    """
    if stage_min < 1 or stage_max < stage_min:
        raise ValueError("invalid stage range")
    if step_min < 1 or step_max < step_min:
        raise ValueError("invalid step range")
    k = random.randint(stage_min, stage_max)
    shifts = []
    for _ in range(k):
        shifts.append({
            'parity': random.choice(['odd', 'even']),
            'direction': random.choice(['forward', 'backward']),
            'step': random.randint(step_min, step_max)
        })
    mapping = random.choice(['A1', 'A0'])
    return {'shifts': shifts, 'mapping': mapping}

def gen_rule_description(rule_cfg: Dict[str, object]) -> str:
    """
    生成通俗易懂的规则描述，无英文引号，方向与代码一致：
    forward -> 向前，backward -> 向后
    """
    parts = []
    shifts = rule_cfg.get('shifts', [])
    parts.append(f"位移阶段共 {len(shifts)} 次")
    for i, st in enumerate(shifts, start=1):
        dir_text = '向前' if st['direction'] == 'forward' else '向后'
        parts.append(f"第 {i} 次对 {'奇数' if st['parity']=='odd' else '偶数'}位置进行{dir_text}平移 步长为 {st['step']}")
    map_text = "使用 A到Z映射为1到26" if rule_cfg.get('mapping','A1') == 'A1' else "使用 A到Z映射为0到25"
    parts.append(map_text)
    return "；".join(parts)

def render_int_list(values: List[int]) -> str:
    return ",".join(str(x) for x in values)

def str_len(s: str) -> int:
    return len(s)

def get_prime_pool_str() -> str:
    pool = [23, 29, 31, 37, 41, 43, 47, 53, 59,
            61, 67, 71, 73, 79, 83, 89, 97, 101]
    return " ".join(str(x) for x in pool)

def gen_segment_params(pt_len: int, max_seg_len: int = 5) -> Dict[str, int]:
    if pt_len < 1:
        return {'start': 1, 'length': 1}
    start = random.randint(1, pt_len)
    max_len = min(max_seg_len, pt_len - start + 1)
    length = random.randint(1, max_len)
    return {'start': start, 'length': length}

def take_segment(ls: List[int], start: int, length: int) -> List[int]:
    if start < 1 or length < 0:
        return []
    i0 = start - 1
    return ls[i0:i0 + length]

# ---------- 加解密函数（原版） ----------

def encrypt_bio_cipher(plaintext: str, e: int, n: int,
                       shift_parity: str = 'odd', shift_step: int = 1) -> List[int]:
    if plaintext is None:
        return []
    pts = plaintext.upper()
    if shift_parity not in ('odd', 'even'):
        raise ValueError("shift_parity must be 'odd' or 'even'")
    if shift_step < 0:
        raise ValueError("shift_step must be non-negative")
    cipher_list: List[int] = []
    for idx, ch in enumerate(pts, start=1):
        if not ('A' <= ch <= 'Z'):
            raise ValueError("plaintext must contain only A..Z letters")
        shift_here = (idx % 2 == 1) if shift_parity == 'odd' else (idx % 2 == 0)
        ch2 = _shift_forward_k(ch, shift_step) if shift_here else ch
        m = _char_to_num_A1(ch2)
        c = pow(m, e, n)
        cipher_list.append(c)
    return cipher_list

def decrypt_bio_cipher(cipher_list: List[int], e: int, n: int,
                       shift_parity: str = 'odd', shift_step: int = 1) -> str:
    if cipher_list is None:
        return ""
    if shift_parity not in ('odd', 'even'):
        raise ValueError("shift_parity must be 'odd' or 'even'")
    if shift_step < 0:
        raise ValueError("shift_step must be non-negative")
    phi_n = _phi_of_n(n)
    d = _modinv(e % phi_n, phi_n)
    shifted_chars: List[str] = []
    for c in cipher_list:
        if not isinstance(c, int):
            raise ValueError("cipher list must be a list of integers")
        m = pow(c, d, n)
        ch = _num_to_char_A1(m)
        shifted_chars.append(ch)
    res = []
    for idx, ch in enumerate(shifted_chars, start=1):
        shift_here = (idx % 2 == 1) if shift_parity == 'odd' else (idx % 2 == 0)
        res.append(_shift_backward_k(ch, shift_step) if shift_here else ch)
    return "".join(res)

# ---------- 加解密函数（多阶段与映射风格版） ----------

def _apply_shifts(chars: List[str], shift_stage: Dict[str, object], base_index: int = 1) -> List[str]:
    parity = shift_stage['parity']
    direction = shift_stage['direction']
    step = int(shift_stage['step'])
    out = []
    for i, ch in enumerate(chars, start=base_index):
        shift_here = (i % 2 == 1) if parity == 'odd' else (i % 2 == 0)
        if shift_here:
            out.append(_shift_forward_k(ch, step) if direction == 'forward' else _shift_backward_k(ch, step))
        else:
            out.append(ch)
    return out

def encrypt_bio_cipher_v2(plaintext: str, e: int, n: int,
                          rule_config: Dict[str, object]) -> List[int]:
    if plaintext is None:
        return []
    pts = plaintext.upper()
    for ch in pts:
        if not ('A' <= ch <= 'Z'):
            raise ValueError("plaintext must contain only A..Z letters")
    chars = list(pts)
    shifts = rule_config.get('shifts', [])
    for st in shifts:
        chars = _apply_shifts(chars, st, base_index=1)
    mapping = rule_config.get('mapping', 'A1')
    cipher: List[int] = []
    for ch in chars:
        m = _char_to_num_A1(ch) if mapping == 'A1' else _char_to_num_A0(ch)
        cipher.append(pow(m, e, n))
    return cipher

def decrypt_bio_cipher_v2(cipher_list: List[int], e: int, n: int,
                          rule_config: Dict[str, object]) -> str:
    if cipher_list is None:
        return ""
    mapping = rule_config.get('mapping', 'A1')
    phi_n = _phi_of_n(n)
    d = _modinv(e % phi_n, phi_n)
    chars: List[str] = []
    for c in cipher_list:
        if not isinstance(c, int):
            raise ValueError("cipher list must be a list of integers")
        m = pow(c, d, n)
        ch = _num_to_char_A1(m) if mapping == 'A1' else _num_to_char_A0(m)
        chars.append(ch)
    shifts = rule_config.get('shifts', [])
    for st in reversed(shifts):
        inv_stage = {
            'parity': st['parity'],
            'direction': 'backward' if st['direction'] == 'forward' else 'forward',
            'step': st['step']
        }
        chars = _apply_shifts(chars, inv_stage, base_index=1)
    return "".join(chars)

def encrypt_bio_cipher_segment(plaintext_segment: str, e: int, n: int,
                               rule_config: Dict[str, object], start_index: int) -> List[int]:
    if plaintext_segment is None:
        return []
    pts = plaintext_segment.upper()
    for ch in pts:
        if not ('A' <= ch <= 'Z'):
            raise ValueError("plaintext segment must contain only A..Z")
    chars = list(pts)
    shifts = rule_config.get('shifts', [])
    base_idx = start_index
    for st in shifts:
        chars = _apply_shifts(chars, st, base_index=base_idx)
    mapping = rule_config.get('mapping', 'A1')
    cipher: List[int] = []
    for ch in chars:
        m = _char_to_num_A1(ch) if mapping == 'A1' else _char_to_num_A0(ch)
        cipher.append(pow(m, e, n))
    return cipher

def decrypt_bio_cipher_segment(cipher_segment: List[int], e: int, n: int,
                               rule_config: Dict[str, object], start_index: int) -> str:
    if cipher_segment is None:
        return ""
    mapping = rule_config.get('mapping', 'A1')
    phi_n = _phi_of_n(n)
    d = _modinv(e % phi_n, phi_n)
    chars: List[str] = []
    for c in cipher_segment:
        if not isinstance(c, int):
            raise ValueError("cipher segment must be a list of integers")
        m = pow(c, d, n)
        ch = _num_to_char_A1(m) if mapping == 'A1' else _num_to_char_A0(m)
        chars.append(ch)
    shifts = rule_config.get('shifts', [])
    base_idx = start_index
    for st in reversed(shifts):
        inv_stage = {
            'parity': st['parity'],
            'direction': 'backward' if st['direction'] == 'forward' else 'forward',
            'step': st['step']
        }
        chars = _apply_shifts(chars, inv_stage, base_index=base_idx)
    return "".join(chars)

# ---------- 私钥计算与校验 ----------

def compute_rsa_d(e: int, n: int) -> int:
    phi_n = _phi_of_n(n)
    return _modinv(e % phi_n, phi_n)

def verify_rsa_d(e: int, n: int, d: int) -> bool:
    phi_n = _phi_of_n(n)
    return (e % phi_n) * (d % phi_n) % phi_n == 1

# ---------- 规则空间与规范化、唯一解反推（改进） ----------

def enumerate_rule_space(stage_min: int = 1, stage_max: int = 3,
                         step_min: int = 1, step_max: int = 3) -> List[Dict[str, object]]:
    """
    穷举规则空间（原始阶段序列）：
    - mapping ∈ {'A1','A0'}
    - stages ∈ [stage_min, stage_max]
    - 每阶段 parity ∈ {'odd','even'}, direction ∈ {'forward','backward'}, step ∈ [step_min, step_max]
    """
    mappings = ['A1', 'A0']
    parities = ['odd', 'even']
    directions = ['forward', 'backward']
    steps = list(range(step_min, step_max + 1))
    all_cfgs: List[Dict[str, object]] = []
    for m in mappings:
        for k in range(stage_min, stage_max + 1):
            def build_stage(idx: int, acc: List[Dict[str, object]]):
                if idx == k:
                    all_cfgs.append({'mapping': m, 'shifts': list(acc)})
                    return
                for p in parities:
                    for d in directions:
                        for s in steps:
                            acc.append({'parity': p, 'direction': d, 'step': s})
                            build_stage(idx + 1, acc)
                            acc.pop()
            build_stage(0, [])
    return all_cfgs

def encode_rule_config(rule_cfg: Dict[str, object]) -> str:
    """
    编码格式： MAPPING;parity-direction-step,parity-direction-step,...
    例如：A1;odd-forward-2,even-backward-1
    """
    mapping = rule_cfg.get('mapping', 'A1')
    shifts = rule_cfg.get('shifts', [])
    parts = []
    for st in shifts:
        parts.append(f"{st['parity']}-{st['direction']}-{int(st['step'])}")
    return f"{mapping};{','.join(parts)}"

def decode_rule_config(code: str) -> Dict[str, object]:
    """
    从编码字符串还原规则配置，严格限制步长为1..3
    """
    if not isinstance(code, str) or ';' not in code:
        raise ValueError("invalid rule code")
    mapping, body = code.split(';', 1)
    mapping = mapping.strip()
    if mapping not in ('A1', 'A0'):
        raise ValueError("invalid mapping in rule code")
    if body.strip() == '':
        raise ValueError("empty shifts in rule code")
    shift_items = body.split(',')
    shifts = []
    for item in shift_items:
        segs = item.split('-')
        if len(segs) != 3:
            raise ValueError("invalid shift segment")
        p, d, s = segs[0].strip(), segs[1].strip(), segs[2].strip()
        if p not in ('odd', 'even'):
            raise ValueError("invalid parity")
        if d not in ('forward', 'backward'):
            raise ValueError("invalid direction")
        try:
            step = int(s)
        except Exception as _:
            raise ValueError("invalid step")
        if step < 1 or step > 3:
            raise ValueError("invalid step range")
        shifts.append({'parity': p, 'direction': d, 'step': step})
    return {'mapping': mapping, 'shifts': shifts}

def _net_shifts(rule_cfg: Dict[str, object]) -> Tuple[int, int]:
    """计算奇、偶位置净位移（forward为正，backward为负）"""
    odd_net = 0
    even_net = 0
    for st in rule_cfg.get('shifts', []):
        s = int(st['step'])
        sign = 1 if st['direction'] == 'forward' else -1
        if st['parity'] == 'odd':
            odd_net += sign * s
        else:
            even_net += sign * s
    return odd_net, even_net

def _decompose_net_to_segments(net: int, parity: str) -> List[Dict[str, object]]:
    """将净位移分解为若干步长不超过3的阶段，固定方向与顺序（3、2、1贪心），确保规范唯一"""
    segs: List[Dict[str, object]] = []
    if net == 0:
        return segs
    direction = 'forward' if net > 0 else 'backward'
    rem = abs(net)
    for step in (3, 2, 1):
        while rem >= step:
            segs.append({'parity': parity, 'direction': direction, 'step': step})
            rem -= step
    return segs

def canonicalize_rule_config(rule_cfg: Dict[str, object]) -> Dict[str, object]:
    """将规则配置规范化到唯一形式（同构规则映射到相同编码）"""
    mapping = rule_cfg.get('mapping', 'A1')
    odd_net, even_net = _net_shifts(rule_cfg)
    shifts = []
    # 奇数位优先，再偶数位，固定顺序，固定方向，固定分解步长
    shifts.extend(_decompose_net_to_segments(odd_net, 'odd'))
    shifts.extend(_decompose_net_to_segments(even_net, 'even'))
    if len(shifts) == 0:
        # 若净位移为0，规范化定义为一个最小合法空操作表示（避免空列表不合法），使用奇数位forward-1与偶数位backward-1抵消的原始情况不会出现于规范化
        # 对应生成逻辑中我们不会返回净位移为0的任务，这里仅作为保护
        shifts = [{'parity': 'odd', 'direction': 'forward', 'step': 1},
                  {'parity': 'odd', 'direction': 'backward', 'step': 1}]
    return {'mapping': mapping, 'shifts': shifts}

def canonical_code(rule_cfg: Dict[str, object]) -> str:
    """返回规则配置的规范编码字符串"""
    return encode_rule_config(canonicalize_rule_config(rule_cfg))

def _match_canonical_count(e: int, n: int,
                           probes: List[str],
                           cipher_lists: List[List[int]],
                           stage_min: int = 1, stage_max: int = 3,
                           step_min: int = 1, step_max: int = 3) -> Tuple[int, Optional[str]]:
    """
    在有界规则空间中，以规范编码为单位统计匹配数量与唯一规范编码
    """
    candidates = enumerate_rule_space(stage_min, stage_max, step_min, step_max)
    canonical_ok: Dict[str, Dict[str, object]] = {}
    for cfg in candidates:
        ok = True
        for p, c in zip(probes, cipher_lists):
            cc = encrypt_bio_cipher_v2(p, e, n, cfg)
            if cc != c:
                ok = False
                break
        if ok:
            code = canonical_code(cfg)
            # 记录符合的规范编码（同构合并）
            if code not in canonical_ok:
                canonical_ok[code] = cfg
    tally = len(canonical_ok)
    one_code = next(iter(canonical_ok)) if tally == 1 else None
    return tally, one_code

def gen_hidden_rule_task(e: int, n: int) -> Dict[str, object]:
    """
    生成用于任务5的隐藏规则与探针，确保在规范编码空间唯一
    返回字典：
    - 'probes': [p1, p2, p3]
    - 'ciphers': [c1, c2, c3]
    - 'rule_config': dict（原始）
    - 'ans_code': str（规范编码）
    """
    all_cfgs = enumerate_rule_space(1, 3, 1, 3)
    tries = 0
    while tries < 300:
        tries += 1
        true_cfg = random.choice(all_cfgs)
        # 三个探针：随机字母串、交替AZ、单一字符
        p1 = _rand_letters(5, 8)
        p2 = _alternating_AZ(4, 8)
        p3 = _single_probe_char()
        probes = [p1, p2, p3]
        ciphers = [encrypt_bio_cipher_v2(p1, e, n, true_cfg),
                   encrypt_bio_cipher_v2(p2, e, n, true_cfg),
                   encrypt_bio_cipher_v2(p3, e, n, true_cfg)]
        cnt, one_code = _match_canonical_count(e, n, probes, ciphers, 1, 3, 1, 3)
        if cnt == 1 and one_code == canonical_code(true_cfg):
            return {
                'probes': probes,
                'ciphers': ciphers,
                'rule_config': true_cfg,
                'ans_code': one_code
            }
    # 退化兜底（规范编码）
    fallback = {'mapping': 'A1', 'shifts': [{'parity': 'odd', 'direction': 'forward', 'step': 1}]}
    p1 = _rand_letters(5, 8)
    p2 = _alternating_AZ(4, 8)
    p3 = _single_probe_char()
    probes = [p1, p2, p3]
    ciphers = [encrypt_bio_cipher_v2(p1, e, n, fallback),
               encrypt_bio_cipher_v2(p2, e, n, fallback),
               encrypt_bio_cipher_v2(p3, e, n, fallback)]
    return {
        'probes': probes,
        'ciphers': ciphers,
        'rule_config': fallback,
        'ans_code': canonical_code(fallback)
    }

def verify_unique_rule_answer(e: int, n: int,
                              probes: List[str],
                              cipher_lists: List[List[int]],
                              ans_cfg: Dict[str, object]) -> bool:
    """
    验证：
    1) 提交规则能复现所有探针密文
    2) 在规范编码空间中该规则唯一
    3) 提交规则的规范编码与唯一规范编码一致
    """
    # 复现性
    for p, c in zip(probes, cipher_lists):
        if encrypt_bio_cipher_v2(p, e, n, ans_cfg) != c:
            return False
    # 规范空间唯一性
    cnt, one_code = _match_canonical_count(e, n, probes, cipher_lists, 1, 3, 1, 3)
    if cnt != 1:
        return False
    # 提交的规范编码必须与唯一编码一致
    submit_code = canonical_code(ans_cfg)
    if submit_code != one_code:
        return False
    return True

# ---------- 探针生成辅助 ----------

def _rand_letters(L_min: int, L_max: int) -> str:
    L = random.randint(L_min, L_max)
    alphabet = [chr(i) for i in range(ord('A'), ord('Z') + 1)]
    return ''.join(random.choice(alphabet) for _ in range(L))

def _alternating_AZ(L_min: int, L_max: int) -> str:
    L = random.randint(L_min, L_max)
    seq = []
    for i in range(L):
        seq.append('A' if i % 2 == 0 else 'Z')
    return ''.join(seq)

def _single_probe_char() -> str:
    return 'A'