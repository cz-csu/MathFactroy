# cipher_25_8.py
import hashlib
import random
import string
import re
from typing import List, Any, Tuple


# ----------------------------
# 基础哈希与工具
# ----------------------------
def _get_hash_fn(name: str):
    n = name.upper()
    if n == 'SHA256':
        return hashlib.sha256
    if n == 'SHA512':
        return hashlib.sha512
    raise ValueError(f'Unsupported hash function: {name}')


def _hash_bytes(name: str, data: bytes) -> bytes:
    return _get_hash_fn(name)(data).digest()


def hash_digest_size(name: str) -> int:
    """
    返回哈希函数输出的字节数（块长度）。
    例如：SHA256 -> 32，SHA512 -> 64
    """
    return len(_get_hash_fn(name)(b'').digest())


def _rotate_left8(x: int, r: int) -> int:
    r &= 7
    x &= 0xFF
    return ((x << r) & 0xFF) | (x >> (8 - r))


def _rotate_left_each_one(v: int, r: int) -> int:
    return _rotate_left8(v, r)


def _bytes_rotate_left_each(b: bytes, r: int) -> bytes:
    if r % 8 == 0:
        return bytes(b)
    return bytes(_rotate_left_each_one(v, r) for v in b)


def _generate_keystream_cfg(key_material: bytes, nbytes: int,
                            hash_name: str, counter_bits: int,
                            endian: str, start_counter: int,
                            stride: int) -> bytes:
    """
    以 H(key_material || counter_encoded) 逐块生成密钥流并截断至 nbytes。
    counter_bits ∈ {32, 64}；endian ∈ {'big','little'}；start_counter ≥ 0；stride ≥ 1。
    """
    if counter_bits not in (32, 64):
        raise ValueError('counter_bits must be 32 or 64')
    if endian not in ('big', 'little'):
        raise ValueError('endian must be "big" or "little"')
    if start_counter < 0:
        raise ValueError('start_counter must be non-negative')
    if stride < 1:
        raise ValueError('stride must be >= 1')

    out = bytearray()
    counter = start_counter
    ctr_len = counter_bits // 8
    hfn = _get_hash_fn(hash_name)
    while len(out) < nbytes:
        ctr = counter.to_bytes(ctr_len, endian)
        block = hfn(key_material + ctr).digest()
        out.extend(block)
        counter += stride
    return bytes(out[:nbytes])


# ----------------------------
# 随机生成与通用工具
# ----------------------------
def rand_upper_string(n: int) -> str:
    alphabet = string.ascii_uppercase
    return ''.join(random.choice(alphabet) for _ in range(n))


def rand_alnum_string(n: int) -> str:
    alphabet = string.ascii_uppercase + string.digits
    return ''.join(random.choice(alphabet) for _ in range(n))


def pick_one(options: List[Any]) -> Any:
    """从列表中随机选择一个元素，元素可为任意类型。"""
    if not options:
        raise ValueError("options must be non-empty")
    return random.choice(list(options))


def gen_plaintext_segment(mode: str, length: int) -> str:
    """
    生成明文片段：
    - mode='upper' 仅大写字母
    - mode='alnum' 大写字母与数字
    """
    if length <= 0:
        raise ValueError("length must be positive")
    if mode == 'upper':
        return rand_upper_string(length)
    elif mode == 'alnum':
        return rand_alnum_string(length)
    else:
        return rand_upper_string(length)


def str_len(s: str) -> int:
    return len(s)


def randint_inclusive(a: int, b: int) -> int:
    if a > b:
        raise ValueError('lower bound greater than upper bound')
    return random.randint(a, b)


def pick_ks_mode(chain_mode: str) -> str:
    """
    从链路模式派生有效的 keystream sourcing 模式：
    - contiguous: 只能 shared
    - reset: 可 shared 或 per_segment
    """
    if chain_mode == 'contiguous':
        return 'shared'
    return pick_one(['shared', 'per_segment'])


# ----------------------------
# 验证与渲染（含随机风格的规则文本）
# ----------------------------
def validate_cipher_format(s: str) -> bool:
    """
    验证答案格式：[[hex1]]====[[hex2]]
    hex 为小写十六进制且非空
    """
    pattern = r'^\[\[[0-9a-f]+]]====\[\[[0-9a-f]+]]$'
    return re.fullmatch(pattern, s) is not None


def _derive_key_material(hash_name: str, key_str: str,
                         p1: str, p2: str,
                         mixer_mode: str,
                         rotate_bits: int) -> bytes:
    """
    根密钥推导，受 mixer_mode 与 rotate_bits 影响。
    """
    base = _hash_bytes(hash_name, key_str.encode('utf-8'))
    hp1 = _hash_bytes(hash_name, p1.encode('utf-8'))
    hp2 = _hash_bytes(hash_name, p2.encode('utf-8'))

    if mixer_mode == 'base':
        return base
    if mixer_mode == 'salted':
        add = bytes([
            len(p1) & 0xFF,
            len(p2) & 0xFF,
            (len(p1) + len(p2)) & 0xFF,
            rotate_bits & 0xFF
        ])
        return _hash_bytes(hash_name, base + hp1 + hp2 + add)
    if mixer_mode == 'xor_len':
        pattern = bytes([
            len(p1) & 0xFF,
            len(p2) & 0xFF,
            (len(p1) + len(p2)) & 0xFF,
            rotate_bits & 0xFF
        ])
        rep = (len(base) + len(pattern) - 1) // len(pattern)
        pad = (pattern * rep)[:len(base)]
        return bytes(b ^ pad[i] for i, b in enumerate(base))
    if mixer_mode == 'interleave':
        mask = _hash_bytes(hash_name, hp1 + hp2)
        mask_rot = _bytes_rotate_left_each(mask, rotate_bits)
        rep = (len(base) + len(mask_rot) - 1) // len(mask_rot)
        pad = (mask_rot * rep)[:len(base)]
        return bytes(b ^ pad[i] for i, b in enumerate(base))
    # 未知模式回退到 base
    return base


def _derive_segment_key_materials(hash_name: str, key_str: str,
                                  p1: str, p2: str,
                                  mixer_mode: str,
                                  rotate_bits: int) -> Tuple[bytes, bytes]:
    """
    为每个段分别导出根密钥材料（用于 ks_mode='per_segment'）：
    - 在 base 上加入段特异性扰动（哈希(pX)与不同常量标记）
    """
    base = _derive_key_material(hash_name, key_str, p1, p2, mixer_mode, rotate_bits)
    tag1 = _hash_bytes(hash_name, b'segment-1' + p1.encode('utf-8'))
    tag2 = _hash_bytes(hash_name, b'segment-2' + p2.encode('utf-8'))
    km1 = _hash_bytes(hash_name, base + tag1)
    km2 = _hash_bytes(hash_name, base + tag2)
    return km1, km2


def _generate_segment_keystreams(key_str: str, p1: str, p2: str,
                                 hash_name: str, counter_bits: int,
                                 endian: str, chain_mode: str,
                                 start_counter: int,
                                 mixer_mode: str,
                                 rotate_bits: int,
                                 segment_order: str,
                                 counter_stride: int,
                                 ks_mode: str,
                                 tweak_mode: str,
                                 rot1: int,
                                 rot2: int) -> Tuple[bytes, bytes]:
    """
    生成经每字节左旋后的两段密钥流（长度与各自明文相同，不做异或）。
    """
    # 派生根密钥材料
    shared_km = _derive_key_material(hash_name, key_str, p1, p2, mixer_mode, rotate_bits)
    if ks_mode == 'per_segment':
        km1, km2 = _derive_segment_key_materials(hash_name, key_str, p1, p2, mixer_mode, rotate_bits)
    else:
        km1, km2 = shared_km, shared_km

    b1 = p1.encode('utf-8')
    b2 = p2.encode('utf-8')
    l1 = len(b1)
    l2 = len(b2)

    # 计算段级旋转偏移
    seg_rot1 = rotate_bits + (rot1 if tweak_mode == 'seg_rot_offsets' else 0)
    seg_rot2 = rotate_bits + (rot2 if tweak_mode == 'seg_rot_offsets' else 0)

    if chain_mode == 'contiguous':
        # contiguous 必须共享一条密钥流（即使用 shared_km）
        total = l1 + l2
        ks = _generate_keystream_cfg(shared_km, total, hash_name, counter_bits, endian, start_counter, counter_stride)

        if segment_order == 'swap':
            ks2 = _bytes_rotate_left_each(ks[:l2], seg_rot2)
            ks1 = _bytes_rotate_left_each(ks[l2:l2 + l1], seg_rot1)
        else:
            ks1 = _bytes_rotate_left_each(ks[:l1], seg_rot1)
            ks2 = _bytes_rotate_left_each(ks[l1:l1 + l2], seg_rot2)
    elif chain_mode == 'reset':
        # reset 每段独立生成，允许 ks_mode='per_segment'
        if segment_order == 'swap':
            ks2 = _generate_keystream_cfg(km2, l2, hash_name, counter_bits, endian, start_counter, counter_stride)
            ks2 = _bytes_rotate_left_each(ks2, seg_rot2)
            ks1 = _generate_keystream_cfg(km1, l1, hash_name, counter_bits, endian, start_counter, counter_stride)
            ks1 = _bytes_rotate_left_each(ks1, seg_rot1)
        else:
            ks1 = _generate_keystream_cfg(km1, l1, hash_name, counter_bits, endian, start_counter, counter_stride)
            ks1 = _bytes_rotate_left_each(ks1, seg_rot1)
            ks2 = _generate_keystream_cfg(km2, l2, hash_name, counter_bits, endian, start_counter, counter_stride)
            ks2 = _bytes_rotate_left_each(ks2, seg_rot2)
    else:
        raise ValueError('chain_mode must be "contiguous" or "reset"')

    return ks1, ks2


def encrypt_two_segments_cfg(key_str: str, p1: str, p2: str,
                             hash_name: str, counter_bits: int,
                             endian: str, chain_mode: str,
                             start_counter: int,
                             mixer_mode: str,
                             rotate_bits: int,
                             segment_order: str,
                             counter_stride: int,
                             ks_mode: str,
                             tweak_mode: str,
                             rot1: int,
                             rot2: int) -> str:
    """
    复合规则的双段加密：
    1) 根密钥 = 依据 mixer_mode 由 key_str 与两段明文导出；若 ks_mode='per_segment' 则为每段导出独立根密码材料
    2) 密钥流块 = H(根密钥 与 计数器编码)，计数器按 stride 递增
    3) 在异或前将密钥流每字节左循环移位 rotate_bits 位；若 tweak_mode='seg_rot_offsets' 则段1/段2分别额外加 rot1/rot2 位
    4) 链路模式与段顺序共同决定对两段的密钥流分配
    5) 明文按UTF8编码得到字节序列 与密钥流逐字节异或 得到密文
    返回格式：'[[hex1]]====[[hex2]]'
    """
    ks1, ks2 = _generate_segment_keystreams(
        key_str, p1, p2, hash_name, counter_bits, endian, chain_mode,
        start_counter, mixer_mode, rotate_bits, segment_order,
        counter_stride, ks_mode, tweak_mode, rot1, rot2
    )

    b1 = p1.encode('utf-8')
    b2 = p2.encode('utf-8')
    c1 = bytes(b1[i] ^ ks1[i] for i in range(len(b1)))
    c2 = bytes(b2[i] ^ ks2[i] for i in range(len(b2)))
    return f'[[{c1.hex()}]]====[[{c2.hex()}]]'


def is_consistent_answer(ans: str, key_str: str, p1: str, p2: str,
                         hash_name: str, counter_bits: int,
                         endian: str, chain_mode: str,
                         start_counter: int,
                         mixer_mode: str,
                         rotate_bits: int,
                         segment_order: str,
                         counter_stride: int,
                         ks_mode: str,
                         tweak_mode: str,
                         rot1: int,
                         rot2: int) -> bool:
    """
    检查答案格式并与真实配置加密结果一致。
    """
    if not validate_cipher_format(ans):
        return False
    expected = encrypt_two_segments_cfg(
        key_str, p1, p2, hash_name, counter_bits, endian, chain_mode,
        start_counter, mixer_mode, rotate_bits, segment_order,
        counter_stride, ks_mode, tweak_mode, rot1, rot2
    )
    return ans == expected


def _ceil_div(a: int, b: int) -> int:
    return (a + b - 1) // b


def _matching_configs_count(ans: str,
                            key_str: str, p1: str, p2: str,
                            hash_name: str, counter_bits: int,
                            endian: str, chain_mode: str,
                            start_counter: int,
                            mixer_mode: str,
                            rotate_bits: int,
                            segment_order: str,
                            counter_stride: int,
                            ks_mode: str,
                            tweak_mode: str,
                            rot1: int,
                            rot2: int) -> int:
    """
    在有界误读空间中统计与 ans 相等的配置数量（动态裁剪变体集）：
    - 仅在可能影响输出时才枚举 endian 和 stride：
      contiguous: total_blocks >= 2 时才枚举，否则固定真实值
      reset: max(b1, b2) >= 2 时才枚举，否则固定真实值
    - segment_order 在 contiguous 下均枚举，reset 下固定真实
    - ks_mode 在 reset 下枚举，在 contiguous 下固定真实
    - tweak 变体：若 rotate_bits==0 且 rot1==rot2==0，则不枚举 'none' 变体，避免重复
    目标：只有真实参数组合能产生该答案（匹配数为1）
    """
    # 文本长度与块长度统计
    l1 = len(p1.encode('utf-8'))
    l2 = len(p2.encode('utf-8'))
    block_bytes = hash_digest_size(hash_name)
    total_blocks = _ceil_div(l1 + l2, block_bytes)
    b1 = _ceil_div(l1, block_bytes)
    b2 = _ceil_div(l2, block_bytes)

    # 旋转变体是否可产生区分
    include_none_tweak = not (rotate_bits == 0 and rot1 == 0 and rot2 == 0)

    alt_chain = ['contiguous', 'reset']
    alt_mixer = ['base', 'salted', 'interleave', 'xor_len']
    alt_rot = list({rotate_bits, 0})

    count = 0
    for ch in alt_chain:
        # 针对不同链路模式的动态裁剪
        if ch == 'contiguous':
            e_candidates = ['big', 'little'] if total_blocks >= 2 else [endian]
            st_candidates = list({counter_stride, 1}) if total_blocks >= 2 else [counter_stride]
            seg_orders = ['normal', 'swap']
            alt_ks = [ks_mode]  # contiguous 仅使用真实 ks_mode（应为 shared）
        else:
            vary = (b1 >= 2 or b2 >= 2)
            e_candidates = ['big', 'little'] if vary else [endian]
            st_candidates = list({counter_stride, 1}) if vary else [counter_stride]
            seg_orders = [segment_order]
            alt_ks = ['shared', 'per_segment']

        for e in e_candidates:
            for so in seg_orders:
                for mm in alt_mixer:
                    for rr in alt_rot:
                        for st in st_candidates:
                            # tweak 变体（必要时裁剪）
                            tweak_variants = [(tweak_mode, rot1, rot2)]
                            if include_none_tweak:
                                tweak_variants.append(('none', 0, 0))
                            for tw_mode, r1v, r2v in tweak_variants:
                                for km in alt_ks:
                                    cand = encrypt_two_segments_cfg(
                                        key_str, p1, p2, hash_name, counter_bits,
                                        e, ch, start_counter, mm, rr, so,
                                        st, km, tw_mode, r1v, r2v
                                    )
                                    if cand == ans:
                                        count += 1
    return count == 1


def ensure_unique_and_consistent(ans: str,
                                 key_str: str, p1: str, p2: str,
                                 hash_name: str, counter_bits: int,
                                 endian: str, chain_mode: str,
                                 start_counter: int,
                                 mixer_mode: str,
                                 rotate_bits: int,
                                 segment_order: str,
                                 counter_stride: int,
                                 ks_mode: str,
                                 tweak_mode: str,
                                 rot1: int,
                                 rot2: int) -> bool:
    """
    唯一解验证模块（用于密文题型）：
    1) 格式正确
    2) 与真实参数一致
    3) 在动态裁剪后的有界误读组合下，仅真实参数组合能产生该答案（匹配数为1）
    """
    if not is_consistent_answer(ans, key_str, p1, p2, hash_name, counter_bits,
                                endian, chain_mode, start_counter,
                                mixer_mode, rotate_bits, segment_order,
                                counter_stride, ks_mode, tweak_mode, rot1, rot2):
        return False
    return _matching_configs_count(ans, key_str, p1, p2, hash_name, counter_bits,
                                   endian, chain_mode, start_counter,
                                   mixer_mode, rotate_bits, segment_order,
                                   counter_stride, ks_mode, tweak_mode, rot1, rot2)


def render_rule_text(hash_name: str, counter_bits: int, endian: str,
                     chain_mode: str, start_counter: int,
                     mixer_mode: str, rotate_bits: int,
                     segment_order: str, block_bytes: int,
                     counter_stride: int, ks_mode: str,
                     tweak_mode: str, rot1: int, rot2: int) -> str:
    """
    生成中文规则描述（标准风格）。
    """
    endian_cn = '大端' if endian == 'big' else '小端'
    if mixer_mode == 'base':
        mix_cn = '根密钥由哈希函数对密钥种子求哈希得到'
    elif mixer_mode == 'salted':
        mix_cn = '根密钥由哈希函数对密钥哈希与两段明文的哈希及长度信息拼接后再次求哈希得到'
    elif mixer_mode == 'xor_len':
        mix_cn = '根密钥由密钥哈希与包含两段长度与旋转位数的周期字节模式逐字节异或得到'
    else:
        mix_cn = '根密钥由密钥哈希与两段明文哈希交错构成的掩码逐字节异或得到'

    if chain_mode == 'contiguous':
        chain_cn = '采用连续密钥流两段共享一条密钥流'
        if segment_order == 'swap':
            assign_cn = '先用密钥流的前一段加密第二段明文再用后一段加密第一段明文但最终输出仍按段1与段2顺序给出'
        else:
            assign_cn = '先用密钥流的前一段加密第一段明文再用后一段加密第二段明文'
        ks_cn = '密钥流来源为共享根密钥'
    else:
        chain_cn = '采用重置模式两段各自从相同起始计数独立生成密钥流'
        if segment_order == 'swap':
            assign_cn = '在生成阶段先生成第二段的密钥流再生成第一段的密钥流但各自密钥流仍用于对应的明文段'
        else:
            assign_cn = '各自生成的密钥流分别用于对应的明文段'
        ks_cn = '密钥流来源策略为' + ('共享根密钥' if ks_mode == 'shared' else '每段独立根密钥')

    if tweak_mode == 'seg_rot_offsets':
        tweak_cn = f'段级旋转偏移：段1在基础左旋{rotate_bits}位上额外左旋{rot1}位，段2额外左旋{rot2}位'
    else:
        tweak_cn = f'段级旋转偏移：无（均为每字节左旋{rotate_bits}位）'

    return (
        f'本题使用{hash_name}生成根密钥与密钥块 计数器位宽为{counter_bits}位 端序为{endian_cn} '
        f'计数器起始值为{start_counter} 每个密钥块长度为{block_bytes}字节 计数器步进为stride={counter_stride} '
        f'计数器按stride递增 所有计数器使用区间为闭区间 '
        f'根密钥混合模式为{mixer_mode} 即{mix_cn} '
        f'密钥块按计数器编码与根密钥拼接后经{hash_name}得到 逐块拼接形成密钥流 '
        f'{tweak_cn} '
        f'{chain_cn} 段顺序策略为{segment_order} 即{assign_cn} '
        f'{ks_cn} '
        f'明文按UTF8编码得到的字节序列与密钥流按位置对齐逐字节异或 密文以小写十六进制表示'
    )


def render_rule_text_flex(hash_name: str, counter_bits: int, endian: str,
                          chain_mode: str, start_counter: int,
                          mixer_mode: str, rotate_bits: int,
                          segment_order: str, block_bytes: int,
                          style_mode: str, counter_stride: int,
                          ks_mode: str, tweak_mode: str,
                          rot1: int, rot2: int) -> str:
    """
    生成中文规则描述（随机风格），内容与 render_rule_text 等价：
    - style_mode ∈ {'formal','compact'}
    - 不影响答案，仅改变表述风格
    """
    base_text = render_rule_text(hash_name, counter_bits, endian, chain_mode,
                                 start_counter, mixer_mode, rotate_bits,
                                 segment_order, block_bytes, counter_stride,
                                 ks_mode, tweak_mode, rot1, rot2)
    if style_mode == 'compact':
        endian_cn = '大端' if endian == 'big' else '小端'
        if mixer_mode == 'base':
            mix_cn = '根密钥=哈希(密钥种子)'
        elif mixer_mode == 'salted':
            mix_cn = '根密钥=哈希(密钥哈希||两段哈希||长度信息)'
        elif mixer_mode == 'xor_len':
            mix_cn = '根密钥=密钥哈希⊕长度/旋转字节模式'
        else:
            mix_cn = '根密钥=密钥哈希⊕(两段哈希交错掩码)'
        if chain_mode == 'contiguous':
            chain_cn = '两段共享一条连续密钥流'
            assign_cn = '顺序由段顺序策略决定'
            ks_cn = '来源=共享根密钥'
        else:
            chain_cn = '两段各自独立生成密钥流'
            assign_cn = '按段顺序生成但各自使用对应密钥流'
            ks_cn = '来源=' + ('共享根密钥' if ks_mode == 'shared' else '每段独立根密钥')
        tweak_cn = (
            f'段旋转偏移=无(左旋{rotate_bits})'
            if tweak_mode != 'seg_rot_offsets'
            else f'段旋转偏移=段1(+{rot1}),段2(+{rot2}),基础左旋{rotate_bits}'
        )
        return (
            f'算法={hash_name} 计数器位宽={counter_bits} 端序={endian_cn} 起始计数={start_counter} '
            f'块长度={block_bytes}字节 stride={counter_stride} 计数器按stride递增 区间为闭区间 '
            f'{mix_cn} 密钥流按计数器编码与根密钥经{hash_name}得到 '
            f'{tweak_cn} {chain_cn} 段顺序策略={segment_order} {assign_cn} {ks_cn} '
            f'明文取UTF8与密钥流异或 输出小写十六进制'
        )
    # 默认正式风格
    return base_text


def render_rotated_keystream_hint(key_str: str, p1: str, p2: str,
                                  hash_name: str, counter_bits: int,
                                  endian: str, chain_mode: str,
                                  start_counter: int,
                                  mixer_mode: str,
                                  rotate_bits: int,
                                  segment_order: str,
                                  counter_stride: int,
                                  ks_mode: str,
                                  tweak_mode: str,
                                  rot1: int,
                                  rot2: int) -> str:
    """
    输出已按规则生成且完成旋转的两段密钥流提示：
    - seg1_keystream=<hex>;seg2_keystream=<hex>
    - hex 为小写十六进制 且长度分别等于各段明文字节数
    """
    ks1, ks2 = _generate_segment_keystreams(
        key_str, p1, p2, hash_name, counter_bits, endian, chain_mode,
        start_counter, mixer_mode, rotate_bits, segment_order,
        counter_stride, ks_mode, tweak_mode, rot1, rot2
    )
    return f'seg1_keystream={ks1.hex()};seg2_keystream={ks2.hex()}'


# ----------------------------
# 未旋转密钥流提示（包含显式长度标记）
# ----------------------------
def _generate_segment_keystreams_unrotated(key_str: str, p1: str, p2: str,
                                           hash_name: str, counter_bits: int,
                                           endian: str, chain_mode: str,
                                           start_counter: int,
                                           mixer_mode: str,
                                           rotate_bits: int,
                                           segment_order: str,
                                           counter_stride: int,
                                           ks_mode: str) -> Tuple[bytes, bytes, bytes]:
    """
    生成未旋转的密钥流：
    - contiguous: 返回 (ks_total, None, None)，长度为 len(p1)+len(p2)
    - reset: 返回 (None, ks1, ks2)，分别为段1与段2所需长度的未旋转密钥流
    注意：未旋转仅指未做每字节左旋处理；根密钥派生与真实配置一致（包括使用 rotate_bits）。
    """
    shared_km = _derive_key_material(hash_name, key_str, p1, p2, mixer_mode, rotate_bits)
    b1 = p1.encode('utf-8')
    b2 = p2.encode('utf-8')
    l1 = len(b1)
    l2 = len(b2)

    if chain_mode == 'contiguous':
        total = l1 + l2
        ks_total = _generate_keystream_cfg(shared_km, total, hash_name, counter_bits, endian, start_counter, counter_stride)
        return ks_total, None, None
    elif chain_mode == 'reset':
        if ks_mode == 'per_segment':
            km1, km2 = _derive_segment_key_materials(hash_name, key_str, p1, p2, mixer_mode, rotate_bits)
        else:
            km1 = shared_km
            km2 = shared_km
        ks1 = _generate_keystream_cfg(km1, l1, hash_name, counter_bits, endian, start_counter, counter_stride)
        ks2 = _generate_keystream_cfg(km2, l2, hash_name, counter_bits, endian, start_counter, counter_stride)
        return None, ks1, ks2
    else:
        raise ValueError('chain_mode must be "contiguous" or "reset"')


def render_unrotated_keystream_hint(key_str: str, p1: str, p2: str,
                                    hash_name: str, counter_bits: int,
                                    endian: str, chain_mode: str,
                                    start_counter: int,
                                    mixer_mode: str,
                                    rotate_bits: int,
                                    segment_order: str,
                                    counter_stride: int,
                                    ks_mode: str) -> str:
    """
    输出未旋转密钥流提示（含长度）：
    - 若链路为 contiguous：'contiguous_keystream=<hex>;total_len=<n>'
      计算密文时需按段顺序切分到段1与段2并各自按旋转规则处理
    - 若链路为 reset：'seg1_keystream=<hex>;len1=<n>;seg2_keystream=<hex>;len2=<m>'
      分别为各自段未旋转密钥流（需按旋转规则处理）
    根密钥派生完全与真实配置一致（包括 rotate_bits 的参与），仅未做每字节左旋。
    """
    ks_total, ks1, ks2 = _generate_segment_keystreams_unrotated(
        key_str, p1, p2, hash_name, counter_bits, endian, chain_mode,
        start_counter, mixer_mode, rotate_bits, segment_order, counter_stride, ks_mode
    )
    if chain_mode == 'contiguous':
        total_len = len(p1.encode('utf-8')) + len(p2.encode('utf-8'))
        return f'contiguous_keystream={ks_total.hex()};total_len={total_len}'
    else:
        l1 = len(p1.encode('utf-8'))
        l2 = len(p2.encode('utf-8'))
        return f'seg1_keystream={ks1.hex()};len1={l1};seg2_keystream={ks2.hex()};len2={l2}'


# ----------------------------
# 计数器区间与块数推导（用于题目小问1/2）
# ----------------------------
def compute_block_counts(block_bytes: int, p1: str, p2: str) -> str:
    """
    计算每段所需密钥块数量，返回格式：'b1;b2'
    """
    l1 = len(p1.encode('utf-8'))
    l2 = len(p2.encode('utf-8'))
    b1 = _ceil_div(l1, block_bytes)
    b2 = _ceil_div(l2, block_bytes)
    return f'{b1};{b2}'


def validate_block_counts(ans: str, block_bytes: int, p1: str, p2: str) -> bool:
    """
    校验块数答案与真实配置一致，格式需严格匹配 'b1;b2'
    """
    pattern = r'^\d+;\d+$'
    if re.fullmatch(pattern, ans) is None:
        return False
    expected = compute_block_counts(block_bytes, p1, p2)
    return ans == expected


def compute_counter_ranges(hash_name: str, counter_bits: int,
                           chain_mode: str, start_counter: int,
                           segment_order: str, block_bytes: int,
                           p1: str, p2: str, counter_stride: int) -> str:
    """
    计算各段加密所消耗的计数器值区间，返回格式：[begin1,end1];[begin2,end2]
    规则：
    - contiguous：按段顺序消耗块，段1与段2依次占用若干计数器值（按 stride 递增）
      normal：段1先消耗，再段2
      swap：段2先消耗，再段1（但输出区间顺序仍为段1;段2）
    - reset：两段均从起始计数 independently 生成所需块（按 stride 递增）
    """
    l1 = len(p1.encode('utf-8'))
    l2 = len(p2.encode('utf-8'))
    b1 = _ceil_div(l1, block_bytes)
    b2 = _ceil_div(l2, block_bytes)

    if chain_mode == 'contiguous':
        if segment_order == 'swap':
            seg2_begin = start_counter
            seg2_end = start_counter + (b2 - 1) * counter_stride
            seg1_begin = seg2_end + counter_stride
            seg1_end = seg1_begin + (b1 - 1) * counter_stride
        else:
            seg1_begin = start_counter
            seg1_end = start_counter + (b1 - 1) * counter_stride
            seg2_begin = seg1_end + counter_stride
            seg2_end = seg2_begin + (b2 - 1) * counter_stride
    elif chain_mode == 'reset':
        seg1_begin = start_counter
        seg1_end = start_counter + (b1 - 1) * counter_stride
        seg2_begin = start_counter
        seg2_end = start_counter + (b2 - 1) * counter_stride
    else:
        raise ValueError('chain_mode must be "contiguous" or "reset"')

    return f'[{seg1_begin},{seg1_end}];[{seg2_begin},{seg2_end}]'


def compute_counter_report(hash_name: str, counter_bits: int,
                           chain_mode: str, start_counter: int,
                           segment_order: str, block_bytes: int,
                           p1: str, p2: str, counter_stride: int) -> str:
    """
    生成报告字符串：'mode=<chain_mode>;order=<segment_order>;stride=<counter_stride>;[begin1,end1];[begin2,end2]'
    """
    ranges = compute_counter_ranges(hash_name, counter_bits, chain_mode,
                                    start_counter, segment_order, block_bytes, p1, p2, counter_stride)
    return f'mode={chain_mode};order={segment_order};stride={counter_stride};{ranges}'


def ensure_unique_ranges_report(ans: str, hash_name: str, counter_bits: int,
                                chain_mode: str, start_counter: int,
                                segment_order: str, block_bytes: int,
                                p1: str, p2: str, counter_stride: int) -> bool:
    """
    唯一性验证（用于区间报告）：
    1) 格式正确：^mode=(contiguous|reset);order=(normal|swap);stride=\d+;\[\d+,\d+\];\[\d+,\d+\]$
    2) 与真实配置的报告严格一致
    3) 枚举 chain_mode ∈ {contiguous, reset} 与 order ∈ {normal, swap}、stride ∈ {真实, 1} 生成报告，
       只有真实 (chain_mode, order, stride) 组合能产生该报告（匹配数为1）
    """
    pattern = r'^mode=(contiguous|reset);order=(normal|swap);stride=\d+;\[\d+,\d+\];\[\d+,\d+\]$'
    if re.fullmatch(pattern, ans) is None:
        return False
    expected = compute_counter_report(hash_name, counter_bits, chain_mode,
                                      start_counter, segment_order, block_bytes, p1, p2, counter_stride)
    if ans != expected:
        return False

    modes = ['contiguous', 'reset']
    orders = ['normal', 'swap']
    strides = list({counter_stride, 1})
    count = 0
    for m in modes:
        for o in orders:
            for s in strides:
                cand = compute_counter_report(hash_name, counter_bits, m,
                                              start_counter, o, block_bytes, p1, p2, s)
                if cand == ans:
                    count += 1
    return count == 1


def validate_ranges_consistent(ans: str, hash_name: str, counter_bits: int,
                               chain_mode: str, start_counter: int,
                               segment_order: str, block_bytes: int,
                               p1: str, p2: str, counter_stride: int) -> bool:
    """
    一致性校验（用于仅区间字符串）：
    1) 格式正确：^\[\d+,\d+];\[\d+,\d+]$
    2) 与 compute_counter_ranges(...) 生成的真实区间严格一致
    3) 区间数值合理（begin <= end，均为非负）
    不做唯一性判定。
    """
    pattern = r'^\[\d+,\d+\];\[\d+,\d+]$'
    if re.fullmatch(pattern, ans) is None:
        return False

    expected = compute_counter_ranges(hash_name, counter_bits, chain_mode,
                                      start_counter, segment_order, block_bytes, p1, p2, counter_stride)
    if ans != expected:
        return False

    try:
        part1, part2 = ans.split(';')
        b1, e1 = part1.strip()[1:-1].split(',')
        b2, e2 = part2.strip()[1:-1].split(',')
        b1 = int(b1)
        e1 = int(e1)
        b2 = int(b2)
        e2 = int(e2)
        if not (b1 >= 0 and b2 >= 0):
            return False
        if not (e1 >= b1 and e2 >= b2):
            return False
    except Exception:
        return False

    return True


# ----------------------------
# 基于提示的唯一性验证（q3使用，兼容带长度的提示格式）
# ----------------------------
def ensure_unique_and_consistent_hint(ans: str,
                                      expected_hint: str,
                                      key_str: str, p1: str, p2: str,
                                      hash_name: str, counter_bits: int,
                                      endian: str, chain_mode: str,
                                      start_counter: int,
                                      mixer_mode: str,
                                      rotate_bits: int,
                                      segment_order: str,
                                      counter_stride: int,
                                      ks_mode: str,
                                      tweak_mode: str,
                                      rot1: int,
                                      rot2: int) -> bool:
    """
    增强版唯一解验证：
    1) 密文格式正确且与真实参数一致；
    2) 未旋转密钥流提示也与真实参数一致（包含长度标记）；
    3) 在动态裁剪的有界误读组合上，只有真实参数组合能同时产生相同密文与相同提示（计数为1）。
    """
    # 检查密文一致
    if not is_consistent_answer(ans, key_str, p1, p2, hash_name, counter_bits,
                                endian, chain_mode, start_counter,
                                mixer_mode, rotate_bits, segment_order,
                                counter_stride, ks_mode, tweak_mode, rot1, rot2):
        return False
    # 检查提示一致（带长度）
    real_hint = render_unrotated_keystream_hint(
        key_str, p1, p2, hash_name, counter_bits, endian, chain_mode,
        start_counter, mixer_mode, rotate_bits, segment_order, counter_stride, ks_mode
    )
    if real_hint != expected_hint:
        return False

    # 文本长度与块长度统计（用于动态裁剪）
    l1 = len(p1.encode('utf-8'))
    l2 = len(p2.encode('utf-8'))
    block_bytes = hash_digest_size(hash_name)
    total_blocks = _ceil_div(l1 + l2, block_bytes)
    b1 = _ceil_div(l1, block_bytes)
    b2 = _ceil_div(l2, block_bytes)
    include_none_tweak = not (rotate_bits == 0 and rot1 == 0 and rot2 == 0)

    alt_endian_all = ['big', 'little']
    alt_chain = ['contiguous', 'reset']
    alt_mixer = ['base', 'salted', 'interleave', 'xor_len']
    alt_rot = list({rotate_bits, 0})

    count = 0
    for e in alt_endian_all:
        for ch in alt_chain:
            # 针对不同链路模式的动态裁剪
            if ch == 'contiguous':
                e_candidates = alt_endian_all if total_blocks >= 2 else [endian]
                st_candidates = list({counter_stride, 1}) if total_blocks >= 2 else [counter_stride]
                seg_orders = ['normal', 'swap']
                alt_ks = [ks_mode]  # contiguous 仅使用真实 ks_mode（应为 shared）
            else:
                vary = (b1 >= 2 or b2 >= 2)
                e_candidates = alt_endian_all if vary else [endian]
                st_candidates = list({counter_stride, 1}) if vary else [counter_stride]
                seg_orders = [segment_order]
                alt_ks = ['shared', 'per_segment']

            for so in seg_orders:
                for mm in alt_mixer:
                    for rr in alt_rot:
                        for st in st_candidates:
                            tweak_variants = [(tweak_mode, rot1, rot2)]
                            if include_none_tweak:
                                tweak_variants.append(('none', 0, 0))
                            for tw_mode, r1v, r2v in tweak_variants:
                                for km in alt_ks:
                                    cand = encrypt_two_segments_cfg(
                                        key_str, p1, p2, hash_name, counter_bits,
                                        e, ch, start_counter, mm, rr, so,
                                        st, km, tw_mode, r1v, r2v
                                    )
                                    hint = render_unrotated_keystream_hint(
                                        key_str, p1, p2, hash_name, counter_bits,
                                        e, ch, start_counter, mm, rr, so, st, km
                                    )
                                    if cand == ans and hint == expected_hint:
                                        count += 1
    return count == 1


def render_rule_text_cn_example() -> None:
    """
    占位示例函数，确保可扩展时不会影响现有接口。
    未被 YAML 引用。
    """
    return None