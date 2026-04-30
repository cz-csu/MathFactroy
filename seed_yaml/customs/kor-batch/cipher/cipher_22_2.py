# File: cipher_22_6.py
from typing import List, Tuple
import random
import string

# =========================
# S-Box 定义
# =========================
AES_SBOX = [
    0x63,0x7C,0x77,0x7B,0xF2,0x6B,0x6F,0xC5,0x30,0x01,0x67,0x2B,0xFE,0xD7,0xAB,0x76,
    0xCA,0x82,0xC9,0x7D,0xFA,0x59,0x47,0xF0,0xAD,0xD4,0xA2,0xAF,0x9C,0xA4,0x72,0xC0,
    0xB7,0xFD,0x93,0x26,0x36,0x3F,0xF7,0xCC,0x34,0xA5,0xE5,0xF1,0x71,0xD8,0x31,0x15,
    0x04,0xC7,0x23,0xC3,0x18,0x96,0x05,0x9A,0x07,0x12,0x80,0xE2,0xEB,0x27,0xB2,0x75,
    0x09,0x83,0x2C,0x1A,0x1B,0x6E,0x5A,0xA0,0x52,0x3B,0xD6,0xB3,0x29,0xE3,0x2F,0x84,
    0x53,0xD1,0x00,0xED,0x20,0xFC,0xB1,0x5B,0x6A,0xCB,0xBE,0x39,0x4A,0x4C,0x58,0xCF,
    0xD0,0xEF,0xAA,0xFB,0x43,0x4D,0x33,0x85,0x45,0xF9,0x02,0x7F,0x50,0x3C,0x9F,0xA8,
    0x51,0xA3,0x40,0x8F,0x92,0x9D,0x38,0xF5,0xBC,0xB6,0xDA,0x21,0x10,0xFF,0xF3,0xD2,
    0xCD,0x0C,0x13,0xEC,0x5F,0x97,0x44,0x17,0xC4,0xA7,0x7E,0x3D,0x64,0x5D,0x19,0x73,
    0x60,0x81,0x4F,0xDC,0x22,0x2A,0x90,0x88,0x46,0xEE,0xB8,0x14,0xDE,0x5E,0x0B,0xDB,
    0xE0,0x32,0x3A,0x0A,0x49,0x06,0x24,0x5C,0xC2,0xD3,0xAC,0x62,0x91,0x95,0xE4,0x79,
    0xE7,0xC8,0x37,0x6D,0x8D,0xD5,0x4E,0xA9,0x6C,0x56,0xF4,0xEA,0x65,0x7A,0xAE,0x08,
    0xBA,0x78,0x25,0x2E,0x1C,0xA6,0xB4,0xC6,0xE8,0xDD,0x74,0x1F,0x4B,0xBD,0x8B,0x8A,
    0x70,0x3E,0xB5,0x66,0x48,0x03,0xF6,0x0E,0x61,0x35,0x57,0xB9,0x86,0xC1,0x1D,0x9E,
    0xE1,0xF8,0x98,0x11,0x69,0xD9,0x8E,0x94,0x9B,0x1E,0x87,0xE9,0xCE,0x55,0x28,0xDF,
    0x8C,0xA1,0x89,0x0D,0xBF,0xE6,0x42,0x68,0x41,0x99,0x2D,0x0F,0xB0,0x54,0xBB,0x16,
]
def _invert_sbox(sbox: List[int]) -> List[int]:
    inv = [0] * 256
    for i, v in enumerate(sbox):
        inv[v] = i
    return inv
AES_INV_SBOX = _invert_sbox(AES_SBOX)

# =========================
# 工具函数（供 YAML 使用）
# =========================
def bytes_to_spaced_hex(b: List[int]) -> str:
    return ' '.join(f'{x:02X}' for x in b)

def map_codes_to_labels_text(codes: List[int], labels: List[str]) -> str:
    return '、'.join(labels[c] for c in codes)

def int_list_to_text(lst: List[int]) -> str:
    return '、'.join(str(x) for x in lst)

def map_selectors_to_labels_text(selectors: List[int], labels: List[str]) -> str:
    return '、'.join(labels[i] for i in selectors)

def get_sbox_text(kind: str) -> str:
    """
    返回指定 SBOX 的 256 个值文本，两位十六进制、空格分隔。
    kind 可为 'AES' 或 'AES_INV'
    """
    if kind == 'AES':
        return ' '.join(f'{x:02X}' for x in AES_SBOX)
    elif kind == 'AES_INV':
        return ' '.join(f'{x:02X}' for x in AES_INV_SBOX)
    else:
        raise ValueError('kind must be AES or AES_INV')

def round_key_plan_rules_text(round_key_plan_code: int) -> str:
    """
    生成两种轮密钥演化方案的中文正式定义文本：
    - 方案0：current = SBOX_r( rotl(prev, r) XOR const_r ), 其中 SBOX_r 为本轮所选替换箱
    - 方案1：current = rotl( AES_SBOX(prev) 与 (seed_r*3 + j*5) 的逐字节加法扰动 后的结果, r )
    所有字节级运算均按 0 到 255 的无符号取模
    """
    if round_key_plan_code == 0:
        return '方案0 每轮第 r 轮将上一轮密钥按字节左移 r 位得到 rotated 随后将 rotated 与当轮常量字节 const_r 逐字节异或得到 mixed 然后按当轮选择的替换箱进行逐字节替换得到 current 记为 current 等于 SBOX_r 作用于 rotated XOR const_r 的结果'
    elif round_key_plan_code == 1:
        return '方案1 每轮先对上一轮密钥逐字节应用 AES SBOX 得到 after_sbox 然后对其第 j 个字节做加法扰动 值为 after_sbox[j] 加上 seed_r 乘以 3 加上 j 乘以 5 再取 256 的余数 得到 tweaked 随后将 tweaked 按字节左移 r 位得到 current'
    else:
        raise ValueError('round_key_plan_code must be 0 or 1')

def mix_plan_rules_text(mix_plan_code: int) -> str:
    """
    跨分组混合方案的正式定义文本：
    - 方案0：不混合
    - 方案1：邻接异或 混合后第 i 个分组为 原第 i 个分组与原第 i-1 个分组逐字节异或 其中 i-1 按分组数取模
    - 方案2：交错轮移 先将分组整体按轮次索引 r 左移 即分组序列做循环左移 r 位 再将每个分组内部字节按 r 对 block_size 取模的值进行循环左移
    """
    if mix_plan_code == 0:
        return '方案0 不进行跨分组混合'
    elif mix_plan_code == 1:
        return '方案1 邻接块异或混合 混合后第 i 个分组等于原第 i 个分组与原第 i 减一取分组数的循环索引对应分组逐字节异或'
    elif mix_plan_code == 2:
        return '方案2 交错轮移混合 先将分组序列整体按第 r 轮索引进行循环左移 r 位 随后将每个分组内部的字节按 r 对分组大小取模得到的值进行循环左移'
    else:
        raise ValueError('mix_plan_code must be 0, 1 or 2')

# =========================
# 字节变换与常量生成
# =========================
def _bytes_to_hex(b: List[int]) -> str:
    return ''.join(f'{x:02X}' for x in b)

def _apply_sbox(b: List[int], sbox: List[int]) -> List[int]:
    return [sbox[x] for x in b]

def _rotl_bytes(b: List[int], r: int) -> List[int]:
    n = len(b)
    if n == 0:
        return []
    r = r % n
    if r == 0:
        return b[:]
    return b[r:] + b[:r]

def _xor_bytes(a: List[int], b: List[int]) -> List[int]:
    return [x ^ y for x, y in zip(a, b)]

def _const_bytes_from_seed(seed: int, block_size: int) -> List[int]:
    # const[j] = (seed * 17 + j * 31) % 256
    return [((seed * 17) + (j * 31)) % 256 for j in range(block_size)]

# =========================
# 明文生成
# =========================
def gen_plaintext_by_blocks(block_count: int, block_size: int) -> str:
    """
    生成 ASCII 明文（A-Z 和空格），长度为 block_count * block_size，保证至少有一个非空格字符。
    """
    if not isinstance(block_count, int) or block_count < 1:
        raise ValueError('block_count must be positive int')
    if not isinstance(block_size, int) or block_size < 1:
        raise ValueError('block_size must be positive int')
    n = block_count * block_size
    alphabet = string.ascii_uppercase + ' '
    while True:
        s = ''.join(random.choice(alphabet) for _ in range(n))
        if any(c != ' ' for c in s):
            return s

# =========================
# 轮密钥演化方案
# =========================
def derive_round_keys(key_bytes: List[int],
                      block_size: int,
                      rounds_count: int,
                      round_key_plan_code: int,
                      const_seeds: List[int],
                      sbox_selectors: List[int]) -> List[List[int]]:
    """
    根据 round_key_plan_code 生成每轮密钥：
      - 方案0：prev_key 经 r 次左轮移、XOR 常量、SBOX/INV 替换
      - 方案1：prev_key 先经 AES SBOX 替换，再与 (seed_r*3 + j*5) 加法扰动，最后左轮移 r
    返回长度为 rounds_count 的轮密钥列表，每个轮密钥为长度 block_size 的字节数组。
    所有字节级运算均按 0..255 取模。
    """
    if round_key_plan_code not in (0, 1):
        raise ValueError('round_key_plan_code must be 0 or 1')
    rk: List[List[int]] = []
    prev = key_bytes[:]
    for r in range(rounds_count):
        seed_r = const_seeds[r]
        if round_key_plan_code == 0:
            rotated = _rotl_bytes(prev, r)
            const_b = _const_bytes_from_seed(seed_r, block_size)
            mixed = _xor_bytes(rotated, const_b)
            sbox = AES_SBOX if sbox_selectors[r] == 0 else AES_INV_SBOX
            current = _apply_sbox(mixed, sbox)
        else:
            after_sbox = _apply_sbox(prev, AES_SBOX)
            tweaked = [ (after_sbox[j] + (seed_r * 3 + j * 5)) % 256 for j in range(block_size) ]
            current = _rotl_bytes(tweaked, r)
        rk.append(current)
        prev = current[:]
    return rk

# =========================
# 轮后跨分组混合方案
# =========================
def mix_blocks(blocks: List[List[int]],
               round_index: int,
               mix_plan_code: int,
               block_size: int) -> List[List[int]]:
    """
    在每轮完成后执行跨分组混合：
      - 方案0：不混合
      - 方案1：邻接块异或：b[i] = b[i] XOR b[i-1]，索引 i-1 按分组数取模
      - 方案2：交错轮移：整体分组按 round_index 轮移；每分组字节再按 round_index % block_size 左移
    """
    if mix_plan_code == 0:
        return [b[:] for b in blocks]
    n = len(blocks)
    if n == 0:
        return []
    if mix_plan_code == 1:
        res = []
        for i in range(n):
            left = blocks[(i - 1) % n]
            res.append(_xor_bytes(blocks[i], left))
        return res
    elif mix_plan_code == 2:
        shift = round_index % n
        reordered = blocks[shift:] + blocks[:shift]
        byte_shift = round_index % block_size
        res = [ _rotl_bytes(b, byte_shift) for b in reordered ]
        return res
    else:
        raise ValueError('mix_plan_code must be 0, 1 or 2')

# =========================
# 主加密流程与中间态捕获
# =========================
def encrypt_and_mid_k(plaintext_str: str,
                      key_bytes: List[int],
                      block_size: int,
                      mid_block_index: int,
                      rounds_count: int,
                      op_sequence_codes: List[int],
                      sbox_selectors: List[int],
                      rot_amounts: List[int],
                      const_seeds: List[int],
                      mid_round_index: int,
                      mid_stage_index: int,
                      mix_plan_code: int,
                      round_key_plan_code: int) -> Tuple[str, str]:
    """
    通用多轮分组处理（扩展版），所有字节级运算按 0..255 取模：
      - 每分组 block_size 字节（KEY 长度必须等于 block_size）
      - 共 rounds_count 轮
      - 每轮步骤按 op_sequence_codes 顺序执行，编码：
          0 = 与轮密钥逐字节异或
          1 = 按每轮选择的 SBOX 或 INV SBOX 逐字节替换
          2 = 循环左移 rot_amounts[r] 个字节
          3 = 与每轮常量字节（由 const_seeds[r] 生成）逐字节异或
      - 每轮全部步骤完成后，执行一次跨分组混合 mix_blocks
      - 中间态输出：指定分组在指定轮次完成指定步骤后的十六进制字符串
      - 返回：(最终密文十六进制字符串, 指定中间态十六进制字符串)
    """
    if not isinstance(plaintext_str, str):
        raise ValueError('plaintext_str must be str')
    if not isinstance(block_size, int) or block_size <= 0:
        raise ValueError('block_size must be positive int')
    if not isinstance(key_bytes, list) or len(key_bytes) != block_size or any((not isinstance(x, int) or x < 0 or x > 255) for x in key_bytes):
        raise ValueError('key_bytes must be a list of block_size integers in 0..255')
    data = plaintext_str.encode('ascii')
    if len(data) % block_size != 0:
        raise ValueError('plaintext length must be a multiple of block_size')
    blocks = [list(data[i:i+block_size]) for i in range(0, len(data), block_size)]

    if not isinstance(mid_block_index, int) or mid_block_index < 1 or mid_block_index > len(blocks):
        raise ValueError('mid_block_index out of range')
    if not isinstance(rounds_count, int) or rounds_count < 1:
        raise ValueError('rounds_count must be positive int')
    if not isinstance(op_sequence_codes, list) or len(op_sequence_codes) < 1:
        raise ValueError('op_sequence_codes must be non-empty list')
    if not isinstance(mid_round_index, int) or mid_round_index < 1 or mid_round_index > rounds_count:
        raise ValueError('mid_round_index out of range')
    if not isinstance(mid_stage_index, int) or mid_stage_index < 1 or mid_stage_index > len(op_sequence_codes):
        raise ValueError('mid_stage_index out of range')
    if not isinstance(sbox_selectors, list) or len(sbox_selectors) != rounds_count or any(s not in (0, 1) for s in sbox_selectors):
        raise ValueError('sbox_selectors must be length rounds_count with values 0 or 1')
    if not isinstance(rot_amounts, list) or len(rot_amounts) != rounds_count or any((not isinstance(r, int) or r < 0) for r in rot_amounts):
        raise ValueError('rot_amounts must be non-negative ints of length rounds_count')
    if not isinstance(const_seeds, list) or len(const_seeds) != rounds_count or any((not isinstance(c, int) or c < 0 or c > 255) for c in const_seeds):
        raise ValueError('const_seeds must be ints in 0..255 of length rounds_count')
    if not isinstance(mix_plan_code, int) or mix_plan_code not in (0, 1, 2):
        raise ValueError('mix_plan_code must be 0, 1 or 2')
    if not isinstance(round_key_plan_code, int) or round_key_plan_code not in (0, 1):
        raise ValueError('round_key_plan_code must be 0 or 1')

    round_keys = derive_round_keys(key_bytes, block_size, rounds_count, round_key_plan_code, const_seeds, sbox_selectors)

    mid_hex_selected = ''
    current_blocks = [blk[:] for blk in blocks]

    for r in range(rounds_count):
        sbox = AES_SBOX if sbox_selectors[r] == 0 else AES_INV_SBOX
        rot = rot_amounts[r]
        const_bytes = _const_bytes_from_seed(const_seeds[r], block_size)
        rk = round_keys[r]

        for b_idx in range(len(current_blocks)):
            state = current_blocks[b_idx][:]
            for s_idx, code in enumerate(op_sequence_codes, start=1):
                if code == 0:
                    state = _xor_bytes(state, rk)
                elif code == 1:
                    state = _apply_sbox(state, sbox)
                elif code == 2:
                    state = _rotl_bytes(state, rot)
                elif code == 3:
                    state = _xor_bytes(state, const_bytes)
                else:
                    raise ValueError('invalid op code in op_sequence_codes')

                if (b_idx + 1) == mid_block_index and (r + 1) == mid_round_index and s_idx == mid_stage_index:
                    mid_hex_selected = _bytes_to_hex(state)
            current_blocks[b_idx] = state

        current_blocks = mix_blocks(current_blocks, r + 1, mix_plan_code, block_size)

    cipher_all: List[int] = []
    for blk in current_blocks:
        cipher_all.extend(blk)
    cipher_hex = _bytes_to_hex(cipher_all)
    return cipher_hex, mid_hex_selected

# =========================
# 唯一性验证模块（直接计算模式）
# =========================
def ensure_unique_answer(plaintext_str: str,
                         key_bytes: List[int],
                         block_size: int,
                         mid_block_index: int,
                         rounds_count: int,
                         op_sequence_codes: List[int],
                         sbox_selectors: List[int],
                         rot_amounts: List[int],
                         const_seeds: List[int],
                         mid_round_index: int,
                         mid_stage_index: int,
                         mix_plan_code: int,
                         round_key_plan_code: int) -> bool:
    """
    直接计算模式的唯一性验证：
      - 使用相同参数进行两次计算，检查输出一致
      - 验证长度、索引范围与类型一致性
      - 由于题目参数完全确定，答案为确定性单值，故可判断为唯一
    """
    try:
        final_hex, mid_hex = encrypt_and_mid_k(
            plaintext_str, key_bytes, block_size, mid_block_index, rounds_count,
            op_sequence_codes, sbox_selectors, rot_amounts, const_seeds,
            mid_round_index, mid_stage_index, mix_plan_code, round_key_plan_code
        )
        if not isinstance(final_hex, str) or not isinstance(mid_hex, str):
            return False
        if len(final_hex) != len(plaintext_str) * 2:
            return False
        if len(mid_hex) != block_size * 2:
            return False
        if mid_hex == '':
            return False
        final_hex2, mid_hex2 = encrypt_and_mid_k(
            plaintext_str, key_bytes, block_size, mid_block_index, rounds_count,
            op_sequence_codes, sbox_selectors, rot_amounts, const_seeds,
            mid_round_index, mid_stage_index, mix_plan_code, round_key_plan_code
        )
        return (final_hex == final_hex2) and (mid_hex == mid_hex2)
    except Exception:
        return False

# =========================
# 答案格式化
# =========================
def format_output(result: Tuple[str, str]) -> str:
    """
    格式：[[final_cipher_hex]]====[[selected_mid_hex]]
    """
    cipher_hex, mid_hex = result
    return f'[[{cipher_hex}]]====[[{mid_hex}]]'