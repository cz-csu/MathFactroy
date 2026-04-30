# cipher_16_5.py
import random
from typing import List, Sequence, Tuple

def rand_int(a: int, b: int) -> int:
    """Return a random integer in [a, b], inclusive."""
    return random.randint(a, b)

def rand_choice(seq: Sequence):
    """Return a random element from a non-empty sequence."""
    if not seq:
        raise ValueError("rand_choice received an empty sequence")
    return random.choice(seq)

def gen_plaintext(n: int, alphabet: str = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ') -> str:
    """Generate a random uppercase plaintext of length n from the given alphabet."""
    if n <= 0:
        return ""
    return ''.join(random.choice(alphabet) for _ in range(n))

def _distribute_buckets(plaintext: str, rails: int, start_mode: str) -> List[List[str]]:
    """
    Distribute characters of plaintext into rail buckets following zigzag path.
    start_mode:
      - 'up_first': start at bottom rail, initial direction up
      - 'down_first': start at top rail, initial direction down
    """
    if rails < 2 or len(plaintext) <= 1:
        return [[ch for ch in plaintext]] + [[] for _ in range(max(0, rails - 1))]

    buckets: List[List[str]] = [[] for _ in range(rails)]
    if start_mode == 'up_first':
        rail = rails - 1
        direction = -1
    elif start_mode == 'down_first':
        rail = 0
        direction = 1
    else:
        raise ValueError(f"Unknown start_mode: {start_mode}")

    for ch in plaintext:
        buckets[rail].append(ch)
        if rail == 0:
            direction = 1
        elif rail == rails - 1:
            direction = -1
        rail += direction
    return buckets

def encrypt_rf(plaintext: str, rails: int, start_mode: str, read_order: str = 'top_down') -> str:
    """
    Rail Fence Cipher with configurable start and read order.
    - start_mode in {'up_first', 'down_first'}
    - read_order in {'top_down', 'bottom_up'}
    Distribution: zigzag between rails, bouncing at top and bottom.
    Reading: concatenate rows from top to bottom or bottom to top.
    """
    if rails < 2 or len(plaintext) <= 1:
        return plaintext
    buckets = _distribute_buckets(plaintext, rails, start_mode)
    if read_order == 'top_down':
        rows = buckets
    elif read_order == 'bottom_up':
        rows = list(reversed(buckets))
    else:
        raise ValueError(f"Unknown read_order: {read_order}")
    return ''.join(''.join(row) for row in rows)

def decrypt_rf(ciphertext: str, rails: int, start_mode: str, read_order: str = 'top_down') -> str:
    """
    Invert the rail fence with given start_mode and read_order.
    """
    L = len(ciphertext)
    if rails < 2 or L <= 1:
        return ciphertext

    # Determine bucket sizes by simulating distribution on length only.
    placeholder = 'X' * L
    buckets_sim = _distribute_buckets(placeholder, rails, start_mode)
    sizes = [len(b) for b in buckets_sim]

    # Slice ciphertext into rows according to read_order and these sizes.
    rows: List[List[str]] = []
    idx = 0
    if read_order == 'top_down':
        seq = list(range(rails))
    elif read_order == 'bottom_up':
        seq = list(reversed(range(rails)))
    else:
        raise ValueError(f"Unknown read_order: {read_order}")
    for r in seq:
        part = list(ciphertext[idx: idx + sizes[r]])
        rows.append(part)
        idx += sizes[r]

    # Map rail -> rows index
    rail_to_row = {r: i for i, r in enumerate(seq)}

    # Reconstruct plaintext by walking the zigzag path, popping from corresponding row.
    res_chars: List[str] = []
    if start_mode == 'up_first':
        rail = rails - 1
        direction = -1
    elif start_mode == 'down_first':
        rail = 0
        direction = 1
    else:
        raise ValueError(f"Unknown start_mode: {start_mode}")

    # Use counters to track pops from rows
    counters = [0] * len(rows)
    for _ in range(L):
        ridx = rail_to_row[rail]
        res_chars.append(rows[ridx][counters[ridx]])
        counters[ridx] += 1
        if rail == 0:
            direction = 1
        elif rail == rails - 1:
            direction = -1
        rail += direction

    return ''.join(res_chars)

def format_bracket_ciphertext(ciphertext: str) -> str:
    """Wrap ciphertext with double square brackets [[...]]."""
    return f'[[{ciphertext}]]'

def count_vowels(text: str, vowels: str = 'AEIOU') -> int:
    """Count vowels in text using the given vowel set."""
    vs = set(vowels)
    return sum(1 for ch in text if ch in vs)

def compute_offset_k(vowel_count: int, consonant_count: int, rails: int) -> int:
    """
    Compute offset k as (2 * vowel_count + consonant_count) % rails + 1, ensuring 1..rails.
    """
    if rails <= 0:
        return 1
    return (2 * vowel_count + consonant_count) % rails + 1

def choose_block_num(n: int, rails: int) -> int:
    """
    Choose block count between 3 and min(6, rails), and not exceeding n.
    Ensures 3 <= block_num <= rails and block_num <= n.
    """
    upper = min(6, rails)
    lower = 3
    if upper < lower:
        upper = lower
    b = rand_int(lower, upper)
    if b > n:
        b = max(lower, min(rails, n))
    return max(lower, min(rails, b))

def balanced_block_sizes(length: int, block_num: int) -> List[int]:
    """
    Balanced split: front blocks get +1 until remainder exhausted.
    """
    if block_num <= 0:
        return [length]
    base = length // block_num
    rem = length % block_num
    sizes = []
    for i in range(block_num):
        sizes.append(base + (1 if i < rem else 0))
    return sizes

def split_blocks(text: str, sizes: List[int]) -> List[str]:
    """Split text into blocks using sizes."""
    blocks = []
    idx = 0
    for s in sizes:
        blocks.append(text[idx: idx + s])
        idx += s
    return blocks

def rotate_left(s: str, k: int) -> str:
    if not s:
        return s
    k %= len(s)
    return s[k:] + s[:k]

def rotate_right(s: str, k: int) -> str:
    if not s:
        return s
    k %= len(s)
    if k == 0:
        return s
    return s[-k:] + s[:-k]

def rail_counts(plaintext: str, rails: int, start_mode: str) -> List[int]:
    """Count how many characters go to each rail based on stage-1 distribution (independent of read_order)."""
    buckets = _distribute_buckets(plaintext, rails, start_mode)
    return [len(b) for b in buckets]

def permute_blocks(blocks: List[str], style: int, counts_per_rail: List[int], k: int) -> List[str]:
    """
    Three permutation styles:
      1: 先奇后偶 按块的1基序号奇数位在前偶数位在后（实现为0基下标 0,2,4,...,1,3,5,...）
      2: 将块j与栏(j mod 栏数)关联 按该栏字符数升序对块排序 若权重相同则按块原始序号升序
      3: 块序列循环左移 k 位
    """
    B = len(blocks)
    if style == 1:
        odds = [blocks[i] for i in range(0, B, 2)]
        evens = [blocks[i] for i in range(1, B, 2)]
        return odds + evens
    elif style == 2:
        if B == 0:
            return blocks
        R = max(1, len(counts_per_rail))
        order_idx = list(range(B))
        # 显式并列打断：权重相同按原始序号升序
        order_idx.sort(key=lambda j: (counts_per_rail[j % R], j))
        return [blocks[j] for j in order_idx]
    else:
        # style 3: rotate blocks left by k positions
        if B == 0:
            return blocks
        k2 = k % B
        return blocks[k2:] + blocks[:k2]

def invert_permutation(blocks: List[str], style: int, counts_per_rail: List[int], k: int) -> List[str]:
    """Inverse of permute_blocks."""
    B = len(blocks)
    if style == 1:
        res = [None] * B
        odds_count = (B + 1) // 2
        odds = blocks[:odds_count]
        evens = blocks[odds_count:]
        oi = 0
        ei = 0
        for i in range(B):
            if i % 2 == 0:
                res[i] = odds[oi]; oi += 1
            else:
                res[i] = evens[ei]; ei += 1
        return res
    elif style == 2:
        if B == 0:
            return blocks
        R = max(1, len(counts_per_rail))
        order_idx = list(range(B))
        order_idx.sort(key=lambda j: (counts_per_rail[j % R], j))
        res = [None] * B
        for new_pos, orig_idx in enumerate(order_idx):
            res[orig_idx] = blocks[new_pos]
        return res
    else:
        if B == 0:
            return blocks
        k2 = k % B
        return blocks[-k2:] + blocks[:-k2]

def make_rule_text_plus(style: int, rails: int, mode_cn: str, read_cn: str, block_num: int, perm_style: int, k: int) -> str:
    """
    Build comprehensive Chinese rule description without quotes.
    Includes rail fence stage, block split and permutation, and final rotation.
    明确权重来源与并列打断、显示本题k数值。
    """
    base = (
        f'规则概述 第一阶段采用栅栏密码 指针在各栏之间呈折线往返 到达顶端或底端时立刻反向 '
        f'起始方向与落点由参数给出 若为先上后下则从最底栏向上移动 若为先下后上则从最顶栏向下移动 '
        f'逐字按指针所在栏依次分配字符 分配完成后按读出顺序将各栏连接 本题读出顺序为{read_cn} 共使用{rails}栏 指针初始方向为{mode_cn}'
    )
    split = (
        f'第二阶段把第一阶段得到的密文按{block_num}块进行均衡切分 若不能均分则从前到后依次多一个字符'
    )
    if perm_style == 1:
        perm = '重排规则 先取块序列中一基奇数位的块按原相对顺序排列 然后接上偶数位的各块'
    elif perm_style == 2:
        perm = (
            '重排规则 将块j与栏(j mod 栏数)对应 权重来源于第一阶段栅栏分配时各栏接收的字符数量 与读出顺序无关 '
            '以该对应栏的字符数为权重 按权重从少到多对块进行排序并重排 若权重相同则按块的原始序号从小到大排序 '
            '若块数少于栏数按此对应关系与升序权重确定的顺序选取全部块'
        )
    else:
        perm = f'重排规则 将块序列循环左移{k}位'
    rot = f'第三阶段对重排后的整段密文进行整体循环右移{k}位'
    vowels = '本题的元音为 A E I O U 辅音指除元音外的其他大写英文字母'
    kdef = f'位移参数k的计算方式为 先统计元音数量与辅音数量 然后按公式 k 等于 元音数乘以2加上辅音数 再对栏数取模 最后加一 本题计算得到的k值为 {k}'
    if style == 1:
        return f'{base} {split} {perm} {rot} {vowels} {kdef}'
    elif style == 2:
        return (
            f'执行方法 栅栏折线分配 完成后按{read_cn}拼接得到第一阶段密文 '
            f'随后均衡切分为{block_num}块 按上述重排规则进行块重排 最后整体右移{k}位 '
            f'参考信息 元音集合为 A E I O U k按公式计算见上 本题计算得到的k值为 {k}'
        )
    else:
        return (
            f'流程说明 先进行栅栏分配与读出 共{rails}栏 起始方向为{mode_cn} 读出顺序为{read_cn} '
            f'再将密文均衡切分为{block_num}块 并按指定规则重排 '
            f'最后整体循环右移{k}位 元音集合 A E I O U k由元音与辅音计数和栏数按公式计算 本题计算得到的k值为 {k}'
        )

def encrypt_pipeline(plaintext: str, rails: int, start_mode: str, read_order: str, block_num: int, perm_style: int, k: int) -> str:
    """
    Full pipeline:
      rf -> balanced split -> permute by style -> rotate right by k
    """
    rf = encrypt_rf(plaintext, rails, start_mode, read_order)
    sizes = balanced_block_sizes(len(rf), block_num)
    blocks = split_blocks(rf, sizes)
    counts = rail_counts(plaintext, rails, start_mode)
    blocks2 = permute_blocks(blocks, perm_style, counts, k)
    joined = ''.join(blocks2)
    final = rotate_right(joined, k)
    return final

def recover_pipeline(ciphertext: str, plaintext_len: int, rails: int, start_mode: str, read_order: str, block_num: int, perm_style: int, k: int) -> str:
    """
    Inverse pipeline:
      rotate left -> split by same sizes -> invert permutation -> join -> decrypt rf
    """
    rf_sim = encrypt_rf('X' * plaintext_len, rails, start_mode, read_order)
    rf_len = len(rf_sim)
    rotated_back = rotate_left(ciphertext, k)
    sizes = balanced_block_sizes(rf_len, block_num)
    blocks = split_blocks(rotated_back, sizes)
    counts = rail_counts('X' * plaintext_len, rails, start_mode)
    orig_blocks = invert_permutation(blocks, perm_style, counts, k)
    rf_recovered = ''.join(orig_blocks)
    plain = decrypt_rf(rf_recovered, rails, start_mode, read_order)
    return plain

def unique_encryption(plaintext: str, rails: int, start_mode: str, read_order: str) -> bool:
    """
    Basic uniqueness check: encryption is deterministic for given inputs.
    """
    if rails < 2:
        return False
    c1 = encrypt_rf(plaintext, rails, start_mode, read_order)
    c2 = encrypt_rf(plaintext, rails, start_mode, read_order)
    return isinstance(c1, str) and c1 == c2

def non_trivial_encryption(plaintext: str, rails: int, start_mode: str, read_order: str) -> bool:
    """
    Ensure base encryption is nontrivial (ciphertext differs from plaintext).
    """
    c = encrypt_rf(plaintext, rails, start_mode, read_order)
    return c != plaintext

def verify_unique_pipeline(plaintext: str, rails: int, start_mode: str, read_order: str, block_num: int, perm_style: int, k: int) -> bool:
    """Deterministic check for full pipeline."""
    if rails < 3 or block_num < 3 or block_num > rails or k < 1:
        return False
    c1 = encrypt_pipeline(plaintext, rails, start_mode, read_order, block_num, perm_style, k)
    c2 = encrypt_pipeline(plaintext, rails, start_mode, read_order, block_num, perm_style, k)
    return isinstance(c1, str) and c1 == c2

def verify_recoverable_pipeline(plaintext: str, rails: int, start_mode: str, read_order: str, block_num: int, perm_style: int, k: int) -> bool:
    """Inverse pipeline returns original plaintext."""
    c = encrypt_pipeline(plaintext, rails, start_mode, read_order, block_num, perm_style, k)
    recovered = recover_pipeline(c, len(plaintext), rails, start_mode, read_order, block_num, perm_style, k)
    return recovered == plaintext

def non_trivial_pipeline(plaintext: str, rails: int, start_mode: str, read_order: str, block_num: int, perm_style: int, k: int) -> bool:
    """Final ciphertext differs from plaintext."""
    c = encrypt_pipeline(plaintext, rails, start_mode, read_order, block_num, perm_style, k)
    return c != plaintext