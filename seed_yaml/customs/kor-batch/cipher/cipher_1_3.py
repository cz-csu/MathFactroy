# filename: cipher_1_7.py
import random
import math
from typing import List, Dict, Any

ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'

def gen_random_shift(min_k: int = 1, max_k: int = 25) -> int:
    lo = max(1, int(min_k))
    hi = min(25, int(max_k))
    if lo > hi:
        lo, hi = 1, 25
    return random.randint(lo, hi)

def encrypt_caesar(plaintext: str, k: int) -> str:
    k = int(k) % 26
    res = []
    for ch in plaintext:
        if 'A' <= ch <= 'Z':
            idx = ord(ch) - 65
            res.append(chr((idx + k) % 26 + 65))
        elif 'a' <= ch <= 'z':
            idx = ord(ch) - 97
            res.append(chr((idx + k) % 26 + 97).upper())
        else:
            res.append(ch)
    return ''.join(res).upper()

def decrypt_caesar(ciphertext: str, k: int) -> str:
    k = int(k) % 26
    res = []
    for ch in ciphertext:
        if 'A' <= ch <= 'Z':
            idx = ord(ch) - 65
            res.append(chr((idx - k) % 26 + 65))
        elif 'a' <= ch <= 'z':
            idx = ord(ch) - 97
            res.append(chr((idx - k) % 26 + 97).upper())
        else:
            res.append(ch)
    return ''.join(res).upper()

def gen_plaintext(length: int) -> str:
    length = max(6, int(length))
    s = ''.join(random.choice(ALPHABET) for _ in range(length))
    if len(set(s)) <= 2 and length >= 6:
        s = ''.join(random.choice(ALPHABET) for _ in range(length))
    return s

def _eval_clue_on_x(clue: Dict[str, Any], x: int) -> bool:
    t = clue.get('type')
    if t == 'mod':
        m = int(clue['m'])
        r = int(clue['r'])
        return x % m == r
    if t == 'parity':
        return (x % 2 == 0) if clue.get('even', False) else (x % 2 == 1)
    if t == 'band':
        gt = int(clue['gt'])
        lt = int(clue['lt'])
        return (x > gt) and (x < lt)
    if t == 'gcd':
        tnum = int(clue['tnum'])
        g = int(clue['g'])
        return math.gcd(x, tnum) == g
    return True

def validate_k_clues(k: int, clues: List[Dict[str, Any]], lo: int = 1, hi: int = 25) -> bool:
    cand = [x for x in range(lo, hi + 1) if all(_eval_clue_on_x(c, x) for c in clues)]
    return len(cand) == 1 and cand[0] == int(k)

def _single_clue_trivial_k(clue: Dict[str, Any], lo: int = 1, hi: int = 25) -> bool:
    cand = [x for x in range(lo, hi + 1) if _eval_clue_on_x(clue, x)]
    return len(cand) == 1

def _is_trivial_by_single_clue_k(clues: List[Dict[str, Any]], lo: int = 1, hi: int = 25) -> bool:
    return any(_single_clue_trivial_k(c, lo, hi) for c in clues)

def gen_k_clues(k: int) -> List[Dict[str, Any]]:
    """
    随机生成能唯一确定 k 的线索集，线索类型包含：mod、parity、band、gcd。
    提升推理深度：强制至少三条线索，且至少包含一种非取模类型，避免显见线索。
    """
    k = int(k)
    mod_pool = [3, 4, 5, 6, 7, 8, 9]
    extra_pool = ['parity', 'band', 'gcd']
    for _ in range(300):
        random.shuffle(mod_pool)
        m1, m2 = mod_pool[0], mod_pool[1]
        base_mod = [
            {'type': 'mod', 'm': m1, 'r': k % m1},
            {'type': 'mod', 'm': m2, 'r': k % m2},
        ]
        # 尝试添加至少一条非取模线索
        random.shuffle(extra_pool)
        for extra in extra_pool:
            trial = list(base_mod)
            if extra == 'parity':
                trial.append({'type': 'parity', 'even': (k % 2 == 0)})
            elif extra == 'band':
                # 确保开区间至少包含两个整数：lt - gt >= 3
                lower = max(0, k - random.randint(2, min(5, k - 1)) if k > 2 else 0)
                upper = min(26, k + random.randint(2, min(5, 25 - k)))
                if upper - lower < 3:
                    upper = min(26, lower + 3)
                trial.append({'type': 'band', 'gt': lower, 'lt': upper})
            elif extra == 'gcd':
                t_candidates = [6, 8, 9, 10, 12, 14, 15, 16, 18, 20, 21, 22, 24]
                t = random.choice(t_candidates)
                trial.append({'type': 'gcd', 'tnum': t, 'g': math.gcd(k, t)})
            # 唯一且非显见（不存在单条线索唯一），且线索数>=3
            if len(trial) >= 3 and validate_k_clues(k, trial) and not _is_trivial_by_single_clue_k(trial):
                return trial
        # 若上面未成功，继续增加取模以凑足三条以上
        m3 = mod_pool[2]
        clues3 = base_mod + [{'type': 'mod', 'm': m3, 'r': k % m3}]
        if validate_k_clues(k, clues3) and not _is_trivial_by_single_clue_k(clues3):
            # 若仍为全取模，额外加一条非取模提升推理深度
            extra = random.choice(extra_pool)
            if extra == 'parity':
                clues3.append({'type': 'parity', 'even': (k % 2 == 0)})
            elif extra == 'band':
                lower = max(0, k - random.randint(2, min(5, k - 1)) if k > 2 else 0)
                upper = min(26, k + random.randint(2, min(5, 25 - k)))
                if upper - lower < 3:
                    upper = min(26, lower + 3)
                clues3.append({'type': 'band', 'gt': lower, 'lt': upper})
            else:
                t_candidates = [6, 8, 9, 10, 12, 14, 15, 16, 18, 20, 21, 22, 24]
                t = random.choice(t_candidates)
                clues3.append({'type': 'gcd', 'tnum': t, 'g': math.gcd(k, t)})
            if validate_k_clues(k, clues3) and not _is_trivial_by_single_clue_k(clues3):
                return clues3
        m4 = mod_pool[3]
        clues4 = clues3 + [{'type': 'mod', 'm': m4, 'r': k % m4}]
        if validate_k_clues(k, clues4) and not _is_trivial_by_single_clue_k(clues4):
            return clues4
    # 兜底：至少三条，包含非取模
    lower = max(0, k - 2)
    upper = min(26, k + 2)
    if upper - lower < 3:
        upper = min(26, lower + 3)
    final = [
        {'type': 'mod', 'm': 3, 'r': k % 3},
        {'type': 'band', 'gt': lower, 'lt': upper},
        {'type': 'parity', 'even': (k % 2 == 0)}
    ]
    return final

def format_clues(clues: List[Dict[str, Any]]) -> str:
    """
    将关于k的线索渲染为汉语字符串，不使用英文引号。
    """
    parts: List[str] = []
    for i, c in enumerate(clues, 1):
        t = c.get('type')
        if t == 'mod':
            templates = [
                "{i} k 除以 {m} 的余数为 {r}",
                "{i} k 与 {m} 取模的结果为 {r}",
                "{i} k 被 {m} 整除后的余数是 {r}"
            ]
            s = random.choice(templates).format(i=i, m=c['m'], r=c['r'])
            parts.append(s)
        elif t == 'parity':
            templates_even = [
                "{i} k 为偶数",
                "{i} k 可以被 2 整除"
            ]
            templates_odd = [
                "{i} k 为奇数",
                "{i} k 不可以被 2 整除"
            ]
            s = random.choice(templates_even if c.get('even', False) else templates_odd).format(i=i)
            parts.append(s)
        elif t == 'band':
            templates = [
                "{i} k 大于 {gt} 且小于 {lt}",
                "{i} k 位于 {gt} 和 {lt} 之间的开区间",
                "{i} k 严格在 {gt} 与 {lt} 之间"
            ]
            s = random.choice(templates).format(i=i, gt=c['gt'], lt=c['lt'])
            parts.append(s)
        elif t == 'gcd':
            templates = [
                "{i} k 与 {tn} 的最大公约数为 {g}",
                "{i} k 和 {tn} 的公因数中最大者是 {g}"
            ]
            s = random.choice(templates).format(i=i, tn=c['tnum'], g=c['g'])
            parts.append(s)
        else:
            parts.append(f"{i} 存在附加约束")
    return '；'.join(parts)

def render_rule_text(k_lo: int = 1, k_hi: int = 25, b_lo: int = 2, b_hi: int = 8) -> str:
    """
    渲染规则文本，解释两步加密流程与取值范围，明确b需整除字符串长度，长度保持不变。
    """
    k_lo = int(k_lo)
    k_hi = int(k_hi)
    b_lo = int(b_lo)
    b_hi = int(b_hi)
    templates = [
        "加密流程分两步 第一步 凯撒移位 将明文字母按字母表顺序右移k位 超过Z回绕到A k取值为{k_lo}到{k_hi}之间的整数 第二步 分组旋转 将处理后的字符串按分组大小b划分 每组进行循环右移r位 r等于k对b取模 b取值为{b_lo}到{b_hi}之间的整数且必须整除字符串长度 加密与解密均保持字符串长度不变 明文与密文长度相同 且字符串仅包含大写英文字母不含空格",
        "采用两阶段加密 先进行凯撒加密 每个字母向后移动k位 越过Z从A继续 k属于闭区间{k_lo}到{k_hi}的整数 随后按分组大小b划分 每组循环右移r位 其中r为k对b的余数 b在{b_lo}到{b_hi}之间取整并且必须整除字符串长度 整个过程不改变字符串长度 明文与密文长度一致 字符串只含大写字母不含空格",
        "使用复合加密 先执行凯撒移位 每个字母向右平移k位 Z之后重新从A计 k在{k_lo}到{k_hi}范围内取整 接着按分组大小b划分 每组右移r位 r定义为k对b取模 b在{b_lo}到{b_hi}之间取值并需整除字符串长度 加解密过程长度保持不变 明文与密文长度相等 且字符串仅由大写英文字母组成没有空格"
    ]
    return random.choice(templates).format(k_lo=k_lo, k_hi=k_hi, b_lo=b_lo, b_hi=b_hi)

def str_len(s: str) -> int:
    return len(s)

def is_upper_nospace(s: str) -> bool:
    """
    校验字符串是否全部由A到Z的大写字母组成且不含空格与其他字符
    """
    if not isinstance(s, str) or len(s) == 0:
        return False
    return all('A' <= ch <= 'Z' for ch in s)

# ===== Block rotation and b-clue system =====

def apply_block_rotate(text: str, b: int, r: int) -> str:
    """
    将text拆分为长度为b的分组 对每组循环右移r位 r可取模简化 假定b整除长度
    """
    text = text.upper()
    b = int(b)
    n = len(text)
    if b <= 1 or n == 0:
        return text
    r = int(r) % b
    blocks = [text[i:i+b] for i in range(0, n, b)]
    rotated_blocks = []
    for blk in blocks:
        if len(blk) < b:
            rotated_blocks.append(blk)
        else:
            if r == 0:
                rotated_blocks.append(blk)
            else:
                rotated_blocks.append(blk[-r:] + blk[:-r])
    return ''.join(rotated_blocks)

def encrypt_pipeline(plaintext: str, k: int, b: int) -> str:
    shifted = encrypt_caesar(plaintext, k)
    r = int(k) % int(b)
    return apply_block_rotate(shifted, int(b), r)

def decrypt_pipeline(ciphertext: str, k: int, b: int) -> str:
    r = int(k) % int(b)
    left_inverse = apply_block_rotate(ciphertext, int(b), (int(b) - r) % int(b))
    return decrypt_caesar(left_inverse, k)

def gen_block_size(length: int) -> int:
    """
    从可整除length的因子中选择b 2<=b<=min(8,length)
    """
    L = int(length)
    hi = min(8, L)
    candidates = [x for x in range(2, hi + 1) if L % x == 0]
    if not candidates:
        candidates = [x for x in range(2, hi + 1)]
    return random.choice(candidates)

def _eval_b_clue_on_y(clue: Dict[str, Any], y: int, length: int) -> bool:
    t = clue.get('type')
    if t == 'parity':
        return (y % 2 == 0) if clue.get('even', False) else (y % 2 == 1)
    if t == 'band':
        gt = int(clue['gt'])
        lt = int(clue['lt'])
        return (y > gt) and (y < lt)
    if t == 'gcd':
        tnum = int(clue['tnum'])
        g = int(clue['g'])
        return math.gcd(y, tnum) == g
    if t == 'divides_len':
        return (length % y == 0)
    if t == 'mod':
        m = int(clue['m'])
        r = int(clue['r'])
        return y % m == r
    return True

def validate_b_clues(b: int, clues: List[Dict[str, Any]], length: int) -> bool:
    L = int(length)
    hi = min(8, L)
    cand_domain = [x for x in range(2, hi + 1) if L % x == 0]
    if not cand_domain:
        cand_domain = [x for x in range(2, hi + 1)]
    cand = [x for x in cand_domain if all(_eval_b_clue_on_y(c, x, L) for c in clues)]
    return len(cand) == 1 and cand[0] == int(b)

def _single_clue_trivial_b(clue: Dict[str, Any], length: int) -> bool:
    L = int(length)
    hi = min(8, L)
    dom = [x for x in range(2, hi + 1) if L % x == 0]
    if not dom:
        dom = [x for x in range(2, hi + 1)]
    cand = [x for x in dom if _eval_b_clue_on_y(clue, x, L)]
    return len(cand) == 1

def _is_trivial_by_single_clue_b(clues: List[Dict[str, Any]], length: int) -> bool:
    return any(_single_clue_trivial_b(c, length) for c in clues)

def gen_b_clues(b: int, length: int) -> List[Dict[str, Any]]:
    """
    随机生成能唯一确定 b 的线索集 线索类型包含：parity、band、gcd、divides_len、mod
    避免显见线索：至少三条线索；band 至少覆盖两个整数；不返回任意单条线索即可唯一确定的集合。
    """
    b = int(b)
    L = int(length)
    base = [{'type': 'divides_len'}]
    for _ in range(300):
        clues = list(base)
        clues.append({'type': 'parity', 'even': (b % 2 == 0)})
        if random.random() < 0.5:
            # 确保开区间至少包含两个整数：lt - gt >= 3
            lower = max(1, b - random.randint(2, min(3, b - 1)) if b > 2 else 1)
            upper = min(9, b + random.randint(2, 3))
            if upper - lower < 3:
                upper = min(9, lower + 3)
            clues.append({'type': 'band', 'gt': lower, 'lt': upper})
        else:
            m = random.choice([3, 4, 5, 6])
            clues.append({'type': 'mod', 'm': m, 'r': b % m})
        t_candidates = [6, 8, 9, 10, 12]
        t = random.choice(t_candidates)
        clues.append({'type': 'gcd', 'tnum': t, 'g': math.gcd(b, t)})
        if len(clues) >= 3 and validate_b_clues(b, clues, L) and not _is_trivial_by_single_clue_b(clues, L):
            return clues
    # 兜底：至少三条线索
    lower = max(1, b - 2)
    upper = min(9, b + 2)
    if upper - lower < 3:
        upper = min(9, lower + 3)
    return [
        {'type': 'divides_len'},
        {'type': 'band', 'gt': lower, 'lt': upper},
        {'type': 'parity', 'even': (b % 2 == 0)}
    ]

def format_b_clues(clues: List[Dict[str, Any]]) -> str:
    """
    将关于b的线索渲染为汉语字符串，不使用英文引号。
    """
    parts: List[str] = []
    for i, c in enumerate(clues, 1):
        t = c.get('type')
        if t == 'divides_len':
            parts.append(f"{i} b 可以整除密文长度")
        elif t == 'parity':
            s = f"{i} b 为偶数" if c.get('even', False) else f"{i} b 为奇数"
            parts.append(s)
        elif t == 'band':
            gt = c['gt']
            lt = c['lt']
            templates = [
                "{i} b 大于 {gt} 且小于 {lt}",
                "{i} b 位于 {gt} 和 {lt} 之间的开区间",
                "{i} b 严格在 {gt} 与 {lt} 之间"
            ]
            s = random.choice(templates).format(i=i, gt=gt, lt=lt)
            parts.append(s)
        elif t == 'gcd':
            tn = c['tnum']
            g = c['g']
            templates = [
                "{i} b 与 {tn} 的最大公约数为 {g}",
                "{i} b 和 {tn} 的公因数中最大者是 {g}"
            ]
            s = random.choice(templates).format(i=i, tn=tn, g=g)
            parts.append(s)
        elif t == 'mod':
            m = c['m']
            r = c['r']
            templates = [
                "{i} b 除以 {m} 的余数为 {r}",
                "{i} b 与 {m} 取模的结果为 {r}"
            ]
            s = random.choice(templates).format(i=i, m=m, r=r)
            parts.append(s)
        else:
            parts.append(f"{i} 存在附加约束")
    return '；'.join(parts)

# ===== Test string generator for Q5 =====

def gen_test_str(b: int) -> str:
    """
    生成长度为b的整数倍的测试字符串，仅包含大写字母，无空格。
    优先长度为2b或3b，保证长度适中。
    """
    b = max(2, int(b))
    mul = random.choice([2, 3])
    L = b * mul
    return ''.join(random.choice(ALPHABET) for _ in range(L))

# ===== Substitution cipher helpers (for external imports compatibility) =====

def encrypt_substitution(plaintext: str, mapping: Dict[str, str]) -> str:
    """
    简单替换加密：将明文中的每个字母按映射替换
    映射为大写字母到大写字母的映射；若映射不存在则保持原字母不变。
    """
    if not isinstance(mapping, dict):
        mapping = {}
    res = []
    for ch in plaintext:
        up = ch.upper()
        if 'A' <= up <= 'Z':
            res.append(mapping.get(up, up))
        else:
            res.append(ch)
    return ''.join(res).upper()

def decrypt_substitution(ciphertext: str, mapping: Dict[str, str]) -> str:
    """
    简单替换解密：使用映射的逆映射进行解密
    映射为大写字母到大写字母；若映射不存在则保持原字母不变。
    """
    if not isinstance(mapping, dict):
        mapping = {}
    inv: Dict[str, str] = {}
    for k, v in mapping.items():
        ku = str(k).upper()
        vu = str(v).upper()
        if 'A' <= ku <= 'Z' and 'A' <= vu <= 'Z':
            inv[vu] = ku
    res = []
    for ch in ciphertext:
        up = ch.upper()
        if 'A' <= up <= 'Z':
            res.append(inv.get(up, up))
        else:
            res.append(ch)
    return ''.join(res).upper()