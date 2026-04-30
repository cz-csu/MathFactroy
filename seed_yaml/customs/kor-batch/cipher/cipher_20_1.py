# cipher_20_5.py
import random
from typing import List, Tuple

# ---------------------------
# 基础工具
# ---------------------------
def random_upper_text(min_len: int, max_len: int) -> str:
    """返回长度在[min_len, max_len]之间的随机大写英文字符串。"""
    if min_len <= 0 or max_len < min_len:
        raise ValueError('invalid length range')
    n = random.randint(min_len, max_len)
    alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    return ''.join(random.choice(alphabet) for _ in range(n))

def make_perm(col_num: int, policy: str = 'random', rot_k: int = 0) -> List[int]:
    """
    生成列序列排列。
    policy: 'random' | 'identity' | 'reverse' | 'rot_k'
    rot_k: 当policy为'rot_k'时的右循环位数
    """
    if col_num <= 0:
        raise ValueError('col_num must be positive')
    base = list(range(col_num))
    if policy == 'random':
        return random.sample(base, col_num)
    elif policy == 'identity':
        return base
    elif policy == 'reverse':
        return list(reversed(base))
    elif policy == 'rot_k':
        k = rot_k % col_num
        return base[-k:] + base[:-k]
    else:
        raise ValueError('unknown policy')

def rotate_perm(seq_perm: List[int], rot_k: int) -> List[int]:
    """对序列右循环rot_k位。"""
    n = len(seq_perm)
    if n == 0:
        return []
    k = rot_k % n
    return seq_perm[-k:] + seq_perm[:-k]

def inverse_perm(seq: List[int]) -> List[int]:
    """求排列的逆排列。inv[seq[i]] = i"""
    n = len(seq)
    inv = [0] * n
    for i, v in enumerate(seq):
        if v < 0 or v >= n:
            raise ValueError('invalid permutation value')
        inv[v] = i
    return inv

def pick_mode(candidates: List[str]) -> str:
    """从候选模式中随机选择一个。"""
    if not candidates:
        raise ValueError('candidates empty')
    return random.choice(candidates)

def seq_to_text(seq: List[int]) -> str:
    """将序列转为文本，如[1,4,0,6,5,2,3]。"""
    return '[' + ','.join(str(x) for x in seq) + ']'

# ---------------------------
# 栅格加密（带pad_char）
# ---------------------------
def _pad_plaintext_with_char(plaintext: str, col_num: int, pad_char: str) -> Tuple[str, int]:
    """按列数进行pad_char填充，返回填充后的字符串与填充数量。"""
    if col_num <= 0:
        raise ValueError('col_num must be positive')
    if not isinstance(pad_char, str) or len(pad_char) != 1:
        raise ValueError('pad_char must be single char')
    n = len(plaintext)
    rem = n % col_num
    pad_count = (col_num - rem) % col_num
    return plaintext + (pad_char * pad_count), pad_count

def grid_encrypt2(plaintext: str, col_num: int, seq_perm: List[int], pad_char: str) -> Tuple[str, int]:
    """
    标准列优先加密（带自定义填充字符）：
    - 先按列数填充
    - 按行填充栅格（每行col_num字符）
    - 按seq_perm的列序，逐列自上而下读取拼接
    返回 (cipher_text, pad_count)
    """
    if len(seq_perm) != col_num:
        raise ValueError('seq_perm length must equal col_num')
    if any((idx < 0 or idx >= col_num) for idx in seq_perm):
        raise ValueError('seq_perm contains invalid column indices')

    padded, pad_count = _pad_plaintext_with_char(plaintext, col_num, pad_char)
    rows = [padded[i:i + col_num] for i in range(0, len(padded), col_num)]

    out_chars = []
    for col in seq_perm:
        for row in rows:
            out_chars.append(row[col])
    return ''.join(out_chars), pad_count

def grid_encrypt_zigzag2(plaintext: str, col_num: int, seq_perm: List[int], pad_char: str) -> Tuple[str, int]:
    """
    之字形列读取（带自定义填充字符）：
    - 先按列数填充
    - 按行填充栅格
    - 按seq_perm的列序逐列读取：第0列自上而下，第1列自下而上，第2列自上而下...交替
    返回 (cipher_text, pad_count)
    """
    if len(seq_perm) != col_num:
        raise ValueError('seq_perm length must equal col_num')
    if any((idx < 0 or idx >= col_num) for idx in seq_perm):
        raise ValueError('seq_perm contains invalid column indices')

    padded, pad_count = _pad_plaintext_with_char(plaintext, col_num, pad_char)
    rows = [padded[i:i + col_num] for i in range(0, len(padded), col_num)]
    R = len(rows)

    out_chars = []
    for j, col in enumerate(seq_perm):
        if j % 2 == 0:
            # top -> bottom
            for r in range(R):
                out_chars.append(rows[r][col])
        else:
            # bottom -> top
            for r in range(R - 1, -1, -1):
                out_chars.append(rows[r][col])
    return ''.join(out_chars), pad_count

# 保留旧函数以兼容（不带pad_char）
def _pad_plaintext(plaintext: str, col_num: int) -> Tuple[str, int]:
    """按列数进行'$'填充，返回填充后的字符串与填充数量。"""
    if col_num <= 0:
        raise ValueError('col_num must be positive')
    n = len(plaintext)
    rem = n % col_num
    pad_count = (col_num - rem) % col_num
    return plaintext + ('$' * pad_count), pad_count

def grid_encrypt(plaintext: str, col_num: int, seq_perm: List[int]) -> Tuple[str, int]:
    """旧版：固定'$'填充，列优先读取。"""
    if len(seq_perm) != col_num:
        raise ValueError('seq_perm length must equal col_num')
    if any((idx < 0 or idx >= col_num) for idx in seq_perm):
        raise ValueError('seq_perm contains invalid column indices')
    padded, pad_count = _pad_plaintext(plaintext, col_num)
    rows = [padded[i:i + col_num] for i in range(0, len(padded), col_num)]
    out_chars = []
    for col in seq_perm:
        for row in rows:
            out_chars.append(row[col])
    return ''.join(out_chars), pad_count

def grid_encrypt_zigzag(plaintext: str, col_num: int, seq_perm: List[int]) -> Tuple[str, int]:
    """旧版：固定'$'填充，之字形读取。"""
    if len(seq_perm) != col_num:
        raise ValueError('seq_perm length must equal col_num')
    if any((idx < 0 or idx >= col_num) for idx in seq_perm):
        raise ValueError('seq_perm contains invalid column indices')
    padded, pad_count = _pad_plaintext(plaintext, col_num)
    rows = [padded[i:i + col_num] for i in range(0, len(padded), col_num)]
    R = len(rows)
    out_chars = []
    for j, col in enumerate(seq_perm):
        if j % 2 == 0:
            for r in range(R):
                out_chars.append(rows[r][col])
        else:
            for r in range(R - 1, -1, -1):
                out_chars.append(rows[r][col])
    return ''.join(out_chars), pad_count

# ---------------------------
# 序列派生扩展
# ---------------------------
def derive_perm(seq_perm_1: List[int], mode: str) -> List[int]:
    """
    根据模式从第一段序列派生第二段序列：
    - cols_rev: reversed(seq_perm_1)
    - cols_inverse: inverse_perm(seq_perm_1)
    - zigzag: 返回原序列（zigzag仅改变读取方式）
    """
    if mode == 'cols_rev':
        return list(reversed(seq_perm_1))
    elif mode == 'cols_inverse':
        return inverse_perm(seq_perm_1)
    elif mode == 'zigzag':
        return list(seq_perm_1)
    else:
        raise ValueError('unknown mode')

def make_ops_list(candidates: List[str], min_ops: int, max_ops: int) -> List[str]:
    """
    从候选操作中随机选择操作链，长度在[min_ops, max_ops]之间。
    操作包括：'identity' 'reverse' 'inverse' 'rotate'
    至少保证包含一个非 identity 操作，避免平凡化。
    """
    if not candidates:
        raise ValueError('candidates empty')
    if min_ops <= 0 or max_ops < min_ops:
        raise ValueError('invalid ops range')
    k = random.randint(min_ops, max_ops)
    # 初选
    ops = random.sample(candidates, k)
    # 若全为 identity，则强制替换一个为非 identity
    if all(op == 'identity' for op in ops):
        non_id = [op for op in candidates if op != 'identity']
        if not non_id:
            return ops
        ops[0] = random.choice(non_id)
    return ops

def derive_perm_chain(base_seq: List[int], ops: List[str], rot_k: int) -> List[int]:
    """
    将操作链按顺序作用于base_seq：
    - identity: 保持不变
    - reverse: 列序列取反
    - inverse: 列序列取逆
    - rotate: 右循环rot_k位
    """
    out = list(base_seq)
    for op in ops:
        if op == 'identity':
            continue
        elif op == 'reverse':
            out = list(reversed(out))
        elif op == 'inverse':
            out = inverse_perm(out)
        elif op == 'rotate':
            out = rotate_perm(out, rot_k)
        else:
            raise ValueError('unknown op in chain')
    return out

# ---------------------------
# 批量组装与答案格式
# ---------------------------
def make_plain_list(p1: str, p2: str, p3: str, seg_num: int) -> List[str]:
    """返回前seg_num段明文列表。"""
    if seg_num == 2:
        return [p1, p2]
    elif seg_num == 3:
        return [p1, p2, p3]
    else:
        raise ValueError('seg_num must be 2 or 3')

def make_seq_list(s1: List[int], s2: List[int], s3: List[int], seg_num: int) -> List[List[int]]:
    """返回前seg_num段序列列表。"""
    if seg_num == 2:
        return [s1, s2]
    elif seg_num == 3:
        return [s1, s2, s3]
    else:
        raise ValueError('seg_num must be 2 or 3')

def make_mode_list(m1: str, m2: str, m3: str, seg_num: int) -> List[str]:
    """返回前seg_num段读取模式列表。"""
    if seg_num == 2:
        return [m1, m2]
    elif seg_num == 3:
        return [m1, m2, m3]
    else:
        raise ValueError('seg_num must be 2 or 3')

def compute_multi_segment_answer(plaintexts: List[str], col_num: int, seqs: List[List[int]], modes: List[str], seg_num: int) -> str:
    """
    旧版：固定'$'填充的多段加密并按固定格式输出：
    [[cipher_1]]====[[cipher_2]]====...====[[pad_1]]====[[pad_2]]...
    """
    if seg_num not in (2, 3):
        raise ValueError('seg_num must be 2 or 3')
    if not (len(plaintexts) == len(seqs) == len(modes) == seg_num):
        raise ValueError('list length mismatch')
    results: List[Tuple[str, int]] = []
    for i in range(seg_num):
        mode = modes[i]
        seq = seqs[i]
        if mode == 'cols':
            c, p = grid_encrypt(plaintexts[i], col_num, seq)
        elif mode == 'cols_rev':
            c, p = grid_encrypt(plaintexts[i], col_num, list(reversed(seq)))
        elif mode == 'cols_inverse':
            c, p = grid_encrypt(plaintexts[i], col_num, inverse_perm(seq))
        elif mode == 'zigzag':
            c, p = grid_encrypt_zigzag(plaintexts[i], col_num, seq)
        else:
            raise ValueError('unknown read mode')
        results.append((c, p))
    return join_outputs_multi(results)

def compute_multi_segment_answer2(plaintexts: List[str], col_num: int, seqs: List[List[int]], modes: List[str], seg_num: int, pad_char: str) -> str:
    """
    新版：支持自定义填充字符的多段加密并按固定格式输出：
    [[cipher_1]]====[[cipher_2]]====...====[[pad_1]]====[[pad_2]]...
    """
    if seg_num not in (2, 3):
        raise ValueError('seg_num must be 2 or 3')
    if not (len(plaintexts) == len(seqs) == len(modes) == seg_num):
        raise ValueError('list length mismatch')
    results: List[Tuple[str, int]] = []
    for i in range(seg_num):
        mode = modes[i]
        seq = seqs[i]
        if mode == 'cols':
            c, p = grid_encrypt2(plaintexts[i], col_num, seq, pad_char)
        elif mode == 'cols_rev':
            c, p = grid_encrypt2(plaintexts[i], col_num, list(reversed(seq)), pad_char)
        elif mode == 'cols_inverse':
            c, p = grid_encrypt2(plaintexts[i], col_num, inverse_perm(seq), pad_char)
        elif mode == 'zigzag':
            c, p = grid_encrypt_zigzag2(plaintexts[i], col_num, seq, pad_char)
        else:
            raise ValueError('unknown read mode')
        results.append((c, p))
    return join_outputs_multi(results)

def join_outputs(res1: Tuple[str, int], res2: Tuple[str, int]) -> str:
    """保留旧函数（兼容），按两段格式拼接。"""
    c1, p1 = res1
    c2, p2 = res2
    return f'[[{c1}]]====[[{c2}]]====[[{p1}]]====[[{p2}]]'

def join_outputs_multi(results: List[Tuple[str, int]]) -> str:
    """
    多段拼接：
    先依次放所有密文，再依次放所有填充数。
    例如三段：[[c1]]====[[c2]]====[[c3]]====[[p1]]====[[p2]]====[[p3]]
    """
    ciphers = [f'[[{c}]]' for c, _ in results]
    pads = [f'[[{p}]]' for _, p in results]
    return '===='.join(ciphers + pads)

def validate_answer_structure(ans: str, seg_num: int) -> bool:
    """
    验证答案结构是否为：
    - 恰有 2*seg_num 个 '[[...]]' 块
    - 以 '====' 分隔
    - 每个块内容非空
    """
    try:
        parts = ans.split('====')
        if len(parts) != 2 * seg_num:
            return False
        for part in parts:
            if not (part.startswith('[[') and part.endswith(']]')):
                return False
            inner = part[2:-2]
            if len(inner) == 0:
                return False
        return True
    except Exception:
        return False

# ---------------------------
# 描述文本辅助
# ---------------------------
def mode_desc(mode: str) -> str:
    """将模式转为中文描述。"""
    if mode == 'cols':
        return '列序列不变 列优先读取'
    elif mode == 'cols_rev':
        return '列序列取反后列优先读取'
    elif mode == 'cols_inverse':
        return '列序列取逆后列优先读取'
    elif mode == 'zigzag':
        return '列序根据序列排列 逐列交替自上向下与自下向上读取'
    else:
        return '未知模式'

def ops_desc(ops: List[str], rot_k: int) -> str:
    """将操作链转为中文说明。"""
    pieces = []
    for op in ops:
        if op == 'identity':
            pieces.append('保持不变')
        elif op == 'reverse':
            pieces.append('取反')
        elif op == 'inverse':
            pieces.append('取逆')
        elif op == 'rotate':
            pieces.append(f'右循环{rot_k}位')
        else:
            pieces.append('未知操作')
    return ' -> '.join(pieces) if pieces else '无操作'

def _effective_seq_for_mode(seq: List[int], mode: str) -> List[int]:
    """根据模式得到有效列遍历序列（加密时所用顺序）。"""
    if mode == 'cols':
        return list(seq)
    elif mode == 'cols_rev':
        return list(reversed(seq))
    elif mode == 'cols_inverse':
        return inverse_perm(seq)
    elif mode == 'zigzag':
        return list(seq)
    else:
        raise ValueError('unknown mode')

def build_segment_desc(col_num: int, seqs_list: List[List[int]], modes_list: List[str], rot_k: int, seg_num: int) -> str:
    """
    旧版：生成分段规则说明。包含段1、段2（必要）、段3（当seg_num=3时）的规则描述。
    """
    if seg_num not in (2, 3):
        raise ValueError('seg_num must be 2 or 3')
    seg1 = f'第一段 加密规则：按给定列转置序列{seq_to_text(seqs_list[0])}进行列优先读取'
    seg2 = f'第二段 加密规则：在第一段基础上采用{mode_desc(modes_list[1])}（列转置序列为{seq_to_text(seqs_list[1])}）'
    if seg_num == 2:
        return f'{seg1}；{seg2}'
    seg3 = f'第三段 加密规则：将第一段列序列右循环{rot_k}位得到{seq_to_text(seqs_list[2])} 并采用{mode_desc(modes_list[2])}'
    return f'{seg1}；{seg2}；{seg3}'

def build_segment_desc2(col_num: int, seqs_list: List[List[int]], modes_list: List[str], rot_k: int, seg_num: int, ops_2: List[str], ops_3: List[str]) -> str:
    """
    新版：生成更详细的分段规则说明文本，但不直接给出第二/第三段的数值列序列：
    - 段1：给出基础列序列 与 读取模式
    - 段2：仅给出从段1通过操作链得到新列序列的说明 与 读取模式（需自行根据操作链推导列序列）
    - 段3（当存在）：同样仅给出说明 与 读取模式（需自行推导）
    """
    if seg_num not in (2, 3):
        raise ValueError('seg_num must be 2 or 3')
    seg1 = f'第一段 加密规则：基础列序列为{seq_to_text(seqs_list[0])} 采用{mode_desc("cols")}'
    seg2 = f'第二段 加密规则：在第一段列序列基础上作用操作链{ops_desc(ops_2, rot_k)} 并采用{mode_desc(modes_list[1])} 需自行根据操作链推得列序列'
    if seg_num == 2:
        return f'{seg1}；{seg2}'
    seg3 = f'第三段 加密规则：在第一段列序列基础上作用操作链{ops_desc(ops_3, rot_k)} 并采用{mode_desc(modes_list[2])} 需自行根据操作链推得列序列'
    return f'{seg1}；{seg2}；{seg3}'

def third_plaintext_desc(seg_num: int, p3: str) -> str:
    """当有第三段时返回其明文说明，否则返回空串。"""
    if seg_num == 3:
        return f' 明文3为{p3}'
    return ''

def make_format_desc(seg_num: int) -> str:
    """
    输出格式说明文本：
    - 两段：[[密文1]]====[[密文2]]====[[填充数1]]====[[填充数2]]
    - 三段：[[密文1]]====[[密文2]]====[[密文3]]====[[填充数1]]====[[填充数2]]====[[填充数3]]
    """
    if seg_num == 2:
        return '[[密文1]]====[[密文2]]====[[填充数1]]====[[填充数2]]'
    elif seg_num == 3:
        return '[[密文1]]====[[密文2]]====[[密文3]]====[[填充数1]]====[[填充数2]]====[[填充数3]]'
    else:
        raise ValueError('seg_num must be 2或3')

def format_example(seg_num: int) -> str:
    """
    生成与当前格式一致但不对应本题数据的示例：
    - 两段：[[ABCD]]====[[WXYZ]]====[[2]]====[[0]]
    - 三段：[[ABCD]]====[[WXYZ]]====[[PQRS]]====[[2]]====[[0]]====[[3]]
    """
    if seg_num == 2:
        return '[[ABCD]]====[[WXYZ]]====[[2]]====[[0]]'
    elif seg_num == 3:
        return '[[ABCD]]====[[WXYZ]]====[[PQRS]]====[[2]]====[[0]]====[[3]]'
    else:
        raise ValueError('seg_num must be 2或3')

# ---------------------------
# 唯一解与可逆性验证（用于ans_assertion）
# ---------------------------
def _parse_blocks(ans: str, seg_num: int) -> Tuple[List[str], List[int]]:
    """解析标准答案字符串，返回密文列表与填充数列表。假设 validate_answer_structure 已通过。"""
    parts = ans.split('====')
    if len(parts) != 2 * seg_num:
        raise ValueError('invalid block count')
    c_raw = parts[:seg_num]
    p_raw = parts[seg_num:]
    ciphers = [s[2:-2] for s in c_raw]  # 去掉 [[ ]]
    pads_str = [s[2:-2] for s in p_raw]
    pads = []
    for t in pads_str:
        try:
            pads.append(int(t))
        except Exception as e:
            raise ValueError('pad part not int') from e
    return ciphers, pads

def _decrypt_segment(cipher: str, col_num: int, seq: List[int], mode: str, pad_count: int, pad_char: str) -> str:
    """
    解密一段：
    - 已知加密模式与列序（seq），以及 pad_count 与 pad_char
    - 先按加密使用的有效列序 reconstruct 栅格，再按行读出填充后明文，最后去除末尾 pad_char * pad_count
    """
    if len(cipher) % col_num != 0:
        raise ValueError('cipher length not multiple of col_num')
    R = len(cipher) // col_num
    eff = _effective_seq_for_mode(seq, mode)
    grid = [[''] * col_num for _ in range(R)]
    idx = 0
    for j, col in enumerate(eff):
        block = list(cipher[idx: idx + R])
        idx += R
        if mode == 'zigzag':
            if j % 2 == 0:
                for r in range(R):
                    grid[r][col] = block[r]
            else:
                for r in range(R):
                    grid[R - 1 - r][col] = block[r]
        else:
            for r in range(R):
                grid[r][col] = block[r]
    padded_plain = ''.join(''.join(row) for row in grid)
    if pad_count < 0 or pad_count > len(padded_plain):
        raise ValueError('invalid pad_count')
    if pad_count == 0:
        return padded_plain
    tail = padded_plain[-pad_count:]
    if any(ch != pad_char for ch in tail):
        raise ValueError('pad tail mismatch')
    return padded_plain[:-pad_count]

def ensure_nontrivial(seqs: List[List[int]], modes: List[str], seg_num: int) -> bool:
    """
    非平凡性检查：要求至少存在一段（第二或第三段）在序列或读取模式上相对第一段发生有效变化。
    """
    if seg_num not in (2, 3):
        return False
    count = 0
    if modes[1] != 'cols' or seqs[1] != seqs[0]:
        count += 1
    if seg_num == 3:
        if modes[2] != 'cols' or seqs[2] != seqs[0]:
            count += 1
    return count >= 1

def answer_roundtrip_ok(ans: str, plaintexts: List[str], col_num: int, seqs: List[List[int]], modes: List[str], seg_num: int, pad_char: str) -> bool:
    """
    回溯校验：
    - 解析答案得到每段密文与对应填充数
    - 逐段解密并去除填充字符
    - 应与题面明文完全一致
    """
    try:
        if not validate_answer_structure(ans, seg_num):
            return False
        ciphers, pads = _parse_blocks(ans, seg_num)
        if not (len(ciphers) == len(pads) == len(plaintexts) == seg_num):
            return False
        for i in range(seg_num):
            dec = _decrypt_segment(ciphers[i], col_num, seqs[i], modes[i], pads[i], pad_char)
            if dec != plaintexts[i]:
                return False
        return True
    except Exception:
        return False

def ensure_pad_reasonable(ans: str, col_num: int, seg_num: int) -> bool:
    """
    填充数合理性检查：
    - 所有填充数均在 [0, col_num - 1] 区间内
    - 至少存在一段填充数 > 0（避免过于平凡）
    """
    try:
        if not validate_answer_structure(ans, seg_num):
            return False
        _, pads = _parse_blocks(ans, seg_num)
        if len(pads) != seg_num:
            return False
        if any((p < 0 or p >= col_num) for p in pads):
            return False
        return any(p > 0 for p in pads)
    except Exception:
        return False

# ---------------------------
# 规则总述文本（题面用）
# ---------------------------
def algo_desc_text() -> str:
    """
    返回中文规则总述：
    - 明文右侧补齐到总长度为列数的倍数 使用统一填充字符
    - 将填充后的字符串按行填入栅格 每行包含列数个字符
    - 读取时依照列序列逐列取列
    - 列优先读取 每一列自上到下依次读取并拼接
    - 之字形读取 从列序列的第0列开始 交替采用自上到下与自下到上的方向
    """
    return '加密流程为 先将明文右侧补齐到总长度为列数的倍数 使用统一填充字符 然后按行将字符串填入栅格 每行包含列数个字符 读取时依照列序列逐列取列 对于列优先读取 每一列自上到下读取并拼接 对于之字形读取 从列序列的第0列开始 交替使用自上到下与自下到上的方向'

def nontrivial_rule_text() -> str:
    """
    返回非平凡性规则中文描述 与内部校验一致：
    至少存在一段在列序或读取模式上相对第一段发生变化
    """
    return '非平凡性约束：至少存在一段在列序或读取模式上相对第一段发生变化'