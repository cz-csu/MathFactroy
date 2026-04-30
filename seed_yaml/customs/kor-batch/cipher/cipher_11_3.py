# filename: cipher_11_7.py
from typing import List, Tuple, Dict, Optional
import random
import string

ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'

# ------------ 基础生成与预处理 ------------

def make_label(min_len: int, max_len: int, forbidden_letter: str) -> str:
    """
    生成原始标签：长度在[min_len, max_len]内，包含至少一个指定的禁用字母（不区分大小写），
    并随机混入大小写字母与部分非字母字符（如数字、连字符、空格），用于增加清理复杂度。
    """
    try:
        k = random.randint(int(min_len), int(max_len))
    except Exception:
        k = 18
    pool_letters = string.ascii_letters  # A-Za-z
    pool_noise = ' -_' + string.digits   # 一些非字母
    all_pool = pool_letters + pool_noise
    chars = [random.choice(all_pool) for _ in range(k)]
    # 强制至少一个禁用字母（大小写随机）
    idx = random.randrange(k)
    forbidden_upper = (forbidden_letter or 'Q').upper()
    forbidden_lower = forbidden_upper.lower()
    chars[idx] = random.choice([forbidden_upper, forbidden_lower])
    return ''.join(chars)

def choose_forbidden() -> str:
    """
    随机选择禁用字母，来自['Q', 'J', 'V', 'W']。
    """
    return random.choice(['Q', 'J', 'V', 'W'])

def choose_pad_char(forbidden_letter: str) -> str:
    """
    从 {'X', 'Z'} 中选择填充字符，避免与禁用字母相同。
    """
    candidates = ['X', 'Z']
    f = (forbidden_letter or 'Q').upper()
    options = [c for c in candidates if c != f]
    if not options:
        options = ['X']
    return random.choice(options)

def _clean_text(text: str, forbidden_letter: str) -> str:
    """
    清理文本：移除所有非字母，仅保留A-Z并统一为大写；同时移除所有指定禁用字母（不区分大小写）。
    """
    if text is None:
        return ''
    f = (forbidden_letter or 'Q').upper()
    cleaned = []
    for ch in text:
        if ch.isalpha():
            up = ch.upper()
            if up != f:
                cleaned.append(up)
    return ''.join(cleaned)

def _pad_even(text: str, pad_char: str = 'X') -> str:
    """
    若长度为奇数则在末尾补pad_char，使长度为偶数。
    """
    if not isinstance(text, str):
        text = '' if text is None else str(text)
    if len(text) % 2 == 1:
        pc = (pad_char or 'X')
        if not isinstance(pc, str) or len(pc) != 1 or not pc.isalpha():
            pc = 'X'
        text = text + pc.upper()
    return text

def precompute_meta(original_label: str, forbidden_letter: str, pad_char: str) -> Dict[str, object]:
    """
    返回用于后续决策的元信息：cleaned、padded、长度与pairs_total等。
    """
    cleaned = _clean_text(original_label, forbidden_letter)
    padded = _pad_even(cleaned, pad_char)
    pairs = _to_pairs(padded)
    return {
        'cleaned': cleaned,
        'padded': padded,
        'clean_len': len(cleaned),
        'padded_len': len(padded),
        'pairs_total': len(pairs),
    }

def meta_pairs_total(original_label: str, forbidden_letter: str, pad_char: str) -> int:
    """
    获取二元对总数，避免在YAML中做字典索引。
    """
    return int(precompute_meta(original_label, forbidden_letter, pad_char).get('pairs_total', 0))

def list_to_commas(lst: Optional[List[int]]) -> str:
    """
    将整数列表转为形如 1, 3, 5 的字符串；空列表返回空串。
    """
    if not lst:
        return ''
    return ', '.join(str(int(x)) for x in lst)

# ------------ 基础变换与工具 ------------

def _caesar_encrypt_lr(text: str, shift: int, left_shift: bool) -> str:
    """
    对A-Z字母执行Caesar移位加密；left_shift=True表示左移，False表示右移。
    """
    s = int(shift) % 26
    if left_shift:
        s = (-s) % 26
    result = []
    for ch in text:
        idx = ALPHABET.find(ch)
        if idx >= 0:
            result.append(ALPHABET[(idx + s) % 26])
        else:
            result.append(ch)
    return ''.join(result)

def rotate_text(text: str, k: int, left: bool) -> str:
    """
    整段文本旋转：左移k或右移k（对长度取模）。
    """
    if not text:
        return text
    n = len(text)
    kk = k % n if n > 0 else 0
    if kk == 0:
        return text
    if left:
        return text[kk:] + text[:kk]
    else:
        return text[-kk:] + text[:-kk]

def swap_adjacent_pairs(text: str) -> str:
    """
    将相邻的二元对交叉交换顺序：AB CD EF -> CD AB EF（逐段交换）。
    """
    pairs = _to_pairs(text)
    for i in range(0, len(pairs) - 1, 2):
        pairs[i], pairs[i + 1] = pairs[i + 1], pairs[i]
    return ''.join(a + b for (a, b) in pairs)

def reverse_pairs(text: str) -> str:
    """
    每个二元对内字符交换位置：AB CD -> BA DC。
    """
    pairs = _to_pairs(text)
    rev = [(b, a) for (a, b) in pairs]
    return ''.join(a + b for (a, b) in rev)

def mirror_text(text: str) -> str:
    """
    全串镜像反转。
    """
    return text[::-1] if isinstance(text, str) else text

def block_permute(text: str, block_size: int, perm: List[int]) -> str:
    """
    按块置换：对每个完整块应用置换 perm（0基索引），尾部不足一块的字符保持原序。
    例如 block_size=4, perm=[2,0,3,1] 表示块内第1位到新第3位，第2位到新第1位，第3位到新第4位，第4位到新第2位。
    """
    if not text or block_size <= 1:
        return text
    n = len(text)
    res_chars: List[str] = []
    for i in range(0, n - n % block_size, block_size):
        block = text[i:i + block_size]
        if len(block) == block_size:
            new_block = [''] * block_size
            for src in range(block_size):
                dst = perm[src] if 0 <= perm[src] < block_size else src
                new_block[dst] = block[src]
            res_chars.extend(new_block)
    # 追加尾部不足一块的字符
    if n % block_size != 0:
        res_chars.extend(text[n - (n % block_size):])
    return ''.join(res_chars)

def _to_pairs(text: str) -> List[Tuple[str, str]]:
    """
    将文本划分为二元对列表，每两个字符为一对。假设长度为偶数。
    """
    pairs: List[Tuple[str, str]] = []
    for i in range(0, len(text), 2):
        if i + 1 < len(text):
            pairs.append((text[i], text[i + 1]))
    return pairs

def _remove_pairs_by_indices(pairs: List[Tuple[str, str]], indices_1_based: List[int]) -> List[Tuple[str, str]]:
    """
    删除指定1基索引的二元对。越界或无效索引将被忽略。按索引从大到小处理。
    """
    if not pairs:
        return []
    idxs = indices_1_based or []
    uniq_sorted = sorted(set(i for i in idxs if isinstance(i, int) and i > 0))
    remaining = list(pairs)
    zero_based = [i - 1 for i in uniq_sorted]
    zero_based.sort(reverse=True)
    for zi in zero_based:
        if 0 <= zi < len(remaining):
            del remaining[zi]
    return remaining

def filter_pairs_mod(text: str, m: int, r: int) -> str:
    """
    按模过滤二元对：对1基索引的二元对，删除索引满足 i % m == r 的二元对。
    约束：m >= 2, 0 <= r < m；若全部被删则不执行。
    """
    if m < 2:
        return text
    pairs = _to_pairs(text)
    if not pairs:
        return text
    kept: List[Tuple[str, str]] = []
    for i, pr in enumerate(pairs, start=1):
        if i % m != r:
            kept.append(pr)
    if not kept:
        return text
    return ''.join(a + b for (a, b) in kept)

def _format_bracketed(pairs: List[Tuple[str, str]]) -> str:
    """
    将剩余对连接为连续字符串，并用双中括号包裹。
    """
    text = ''.join(a + b for (a, b) in pairs)
    return f'[[{text}]]'

# ------------ 规则集构建与执行 ------------

def choose_delete_indices(pairs_total: int, del_count: int) -> List[int]:
    """
    选择需要删除的二元对1基索引列表：
    - 确保不会删空：最多删除 pairs_total - 1 个；
    - 保证索引唯一且在[1, pairs_total]范围内；
    - 当pairs_total或del_count不合法时返回空列表。
    """
    try:
        pt = int(pairs_total)
        dc = int(del_count)
    except Exception:
        return []
    if pt <= 0 or dc <= 0:
        return []
    max_del = max(0, min(dc, pt - 1))  # 至少保留一个二元对
    if max_del == 0:
        return []
    indices = list(range(1, pt + 1))
    random.shuffle(indices)
    chosen = sorted(indices[:max_del])
    return chosen

def _estimate_remain_after_filter(pairs_total: int, m: int, r: int) -> int:
    """
    估算按模过滤后的剩余二元对数量。
    """
    removed = 0
    for i in range(1, pairs_total + 1):
        if i % m == r:
            removed += 1
    remain = pairs_total - removed
    return max(0, remain)

def build_rule_set(shift: int,
                   shift_left: bool,
                   delete_indices: Optional[List[int]] = None,
                   pairs_total: Optional[int] = None) -> List[Dict[str, object]]:
    """
    构建动态规则集（操作计划），顺序即执行顺序：
    - 必含：caesar移位
    - 随机加入2~4个不重复操作，候选：rotate、reverse_pairs、swap_adjacent_pairs、mirror、block_permute、filter_pairs_mod、delete
    - 删除与过滤步骤尽量靠后，避免影响前面步骤的语义与索引解释
    - 在存在过滤时，基于pairs_total估算过滤后的剩余对数，并裁剪删除索引，确保不会删空
    """
    ops: List[Dict[str, object]] = []
    # 固定包含Caesar
    ops.append({'type': 'caesar', 'shift': int(shift), 'left': bool(shift_left)})

    # 候选操作池（除caesar以外）
    candidates: List[Dict[str, object]] = []

    # 旋转，k在[1, 3]范围内
    candidates.append({'type': 'rotate', 'k': random.randint(1, 3), 'left': random.choice([True, False])})
    # 交换相邻二元对
    candidates.append({'type': 'swap_adjacent_pairs'})
    # 对内反转
    candidates.append({'type': 'reverse_pairs'})
    # 镜像反转
    candidates.append({'type': 'mirror'})
    # 块置换（块大小=4，给定若干非平凡置换任选一）
    perms = [
        [1, 0, 3, 2],
        [2, 0, 3, 1],
        [2, 3, 1, 0],
        [3, 1, 0, 2]
    ]
    candidates.append({'type': 'block_permute', 'block': 4, 'perm': random.choice(perms)})

    # 按模过滤（m取3~5, r取0~m-1；尽量保证保留至少两个二元对）
    filter_candidate: Optional[Dict[str, object]] = None
    if isinstance(pairs_total, int) and pairs_total >= 3:
        m = random.randint(3, 5)
        valid_rs = []
        for r in range(m):
            remain = _estimate_remain_after_filter(pairs_total, m, r)
            if remain >= 2:
                valid_rs.append(r)
        if valid_rs:
            filter_candidate = {'type': 'filter_pairs_mod', 'm': m, 'r': random.choice(valid_rs)}
            candidates.append(filter_candidate)

    # 删除（按给定索引）
    if delete_indices:
        # 初始删除候选（稍后基于过滤结果进行安全裁剪）
        candidates.append({'type': 'delete', 'indices': list(delete_indices)})

    # 随机取2~4个不重复操作
    random.shuffle(candidates)
    extra_count = random.randint(2, min(4, len(candidates))) if candidates else 0
    chosen = candidates[:extra_count]

    # 基于过滤的存在与否，对删除索引进行安全裁剪，确保不会删空
    # 先计算过滤后的估算剩余数量（仅依赖pairs_total，不受前序长度保持操作影响）
    if isinstance(pairs_total, int):
        # 获取已选中的过滤与删除
        filt = next((op for op in chosen if op.get('type') == 'filter_pairs_mod'), None)
        dele = next((op for op in chosen if op.get('type') == 'delete'), None)
        if dele is not None:
            base_indices = sorted(set(int(i) for i in (dele.get('indices') or []) if isinstance(i, int)))
            if filt is not None:
                m = int(filt.get('m', 3))
                r = int(filt.get('r', 0))
                remain = _estimate_remain_after_filter(pairs_total, m, r)
                # 裁剪：索引不超过remain，数量不超过remain - 1
                in_range = [i for i in base_indices if 1 <= i <= remain]
                max_del = max(0, min(len(in_range), max(0, remain - 1)))
                safe_indices = in_range[:max_del]
                dele['indices'] = safe_indices
            else:
                # 无过滤时，索引不超过pairs_total，数量不超过pairs_total - 1
                in_range = [i for i in base_indices if 1 <= i <= pairs_total]
                max_del = max(0, min(len(in_range), max(0, pairs_total - 1)))
                safe_indices = in_range[:max_del]
                dele['indices'] = safe_indices

    # 确保删除与过滤靠后
    tail_ops = [op for op in chosen if op.get('type') in ('delete', 'filter_pairs_mod')]
    head_ops = [op for op in chosen if op.get('type') not in ('delete', 'filter_pairs_mod')]

    ops.extend(head_ops)
    ops.extend(tail_ops)
    return ops

def compute_cipher_general(original_label: str,
                           ops: List[Dict[str, object]],
                           forbidden_letter: str = 'Q',
                           pad_char: str = 'X') -> str:
    """
    动态管线：
    1. 清理：移除非字母与禁用字母，仅保留A-Z并统一为大写
    2. 填充：若长度为奇数，用pad_char补齐为偶数
    3. 按ops顺序执行：
       - caesar：移位加密
       - rotate：整段旋转
       - reverse_pairs：对内反转
       - swap_adjacent_pairs：相邻二元对交叉
       - mirror：全串镜像
       - block_permute：按块置换
       - filter_pairs_mod：按模过滤二元对
       - delete：按1基索引删除二元对（超出范围的索引将被忽略）
    4. 输出：剩余密文用[[...]]包裹
    """
    cleaned = _clean_text(original_label, forbidden_letter)
    padded = _pad_even(cleaned, pad_char)
    cur = padded
    for op in ops or []:
        t = op.get('type')
        if t == 'caesar':
            cur = _caesar_encrypt_lr(cur, int(op.get('shift', 0)), bool(op.get('left', False)))
        elif t == 'rotate':
            cur = rotate_text(cur, int(op.get('k', 0)), bool(op.get('left', True)))
        elif t == 'reverse_pairs':
            cur = reverse_pairs(cur)
        elif t == 'swap_adjacent_pairs':
            cur = swap_adjacent_pairs(cur)
        elif t == 'mirror':
            cur = mirror_text(cur)
        elif t == 'block_permute':
            block = int(op.get('block', 4))
            perm = list(op.get('perm', [1, 0, 3, 2]))
            cur = block_permute(cur, block, perm)
        elif t == 'filter_pairs_mod':
            m = int(op.get('m', 3))
            r = int(op.get('r', 0))
            cur = filter_pairs_mod(cur, m, r)
        elif t == 'delete':
            pairs = _to_pairs(cur)
            pairs = _remove_pairs_by_indices(pairs, op.get('indices') or [])
            cur = ''.join(a + b for (a, b) in pairs)
        else:
            continue
    final_pairs = _to_pairs(cur)
    return _format_bracketed(final_pairs)

# ------------ 说明文本与辅助文本 ------------

def rules_text(ops: List[Dict[str, object]], pad_char: str) -> str:
    """
    将操作计划转为中文规则说明，不包含清理和填充的常规说明（题面单独给出），只描述动态步骤。
    对不常见规则给出简要定义。
    删除步骤特别注明：索引基于该步骤执行前的当前二元对序列（1基），若索引超出范围则忽略。
    """
    parts: List[str] = []
    step_idx = 1
    for op in ops or []:
        t = op.get('type')
        if t == 'caesar':
            shift = int(op.get('shift', 0))
            left = bool(op.get('left', False))
            parts.append(f'步骤{step_idx} 按Caesar移位加密 方向为{"左移" if left else "右移"} 移位量为 {shift}')
        elif t == 'rotate':
            k = int(op.get('k', 0))
            left = bool(op.get('left', True))
            parts.append(f'步骤{step_idx} 将整段密文{"左移" if left else "右移"} {k} 个字符')
        elif t == 'reverse_pairs':
            parts.append(f'步骤{step_idx} 将每个二元对内部两个字符交换位置')
        elif t == 'swap_adjacent_pairs':
            parts.append(f'步骤{step_idx} 将相邻的二元对交叉交换顺序')
        elif t == 'mirror':
            parts.append(f'步骤{step_idx} 将整个密文做镜像反转')
        elif t == 'block_permute':
            block = int(op.get('block', 4))
            perm = list(op.get('perm', [1, 0, 3, 2]))
            # 置换使用1基展示，描述清晰
            perm_1_based = [p + 1 for p in perm]
            parts.append(f'步骤{step_idx} 进行块置换 块大小为 {block} 仅对完整块生效 不足一块的尾部保持原顺序 置换为 {perm_1_based}')
        elif t == 'filter_pairs_mod':
            m = int(op.get('m', 3))
            r = int(op.get('r', 0))
            parts.append(f'步骤{step_idx} 按模过滤二元对 对二元对的1基索引i 删除满足 i mod {m} 等于 {r} 的二元对')
        elif t == 'delete':
            idxs = op.get('indices') or []
            if idxs:
                idx_desc = ', '.join(str(i) for i in idxs)
                parts.append(f'步骤{step_idx} 删除以下二元对索引 {idx_desc} 索引基于该步骤执行前的当前二元对序列 若索引超出范围则忽略')
            else:
                parts.append(f'步骤{step_idx} 无需删除二元对')
        step_idx += 1
    if not parts:
        parts.append(f'未配置动态步骤 本题至少包含Caesar移位 若清理后长度为奇数则在末尾补 {pad_char}')
    return '；'.join(parts)

def direction_text(left_shift: bool) -> str:
    """
    将方向布尔值转为中文描述。
    """
    return '左移' if left_shift else '右移'

# ------------ 生成期校验 ------------

def format_check(ans: str) -> bool:
    """
    格式校验：答案以[[...]]形式，内部仅大写英文字母，长度至少为2（对应至少一个二元对）。
    """
    if not isinstance(ans, str):
        return False
    if not (ans.startswith('[[') and ans.endswith(']]')):
        return False
    inner = ans[2:-2]
    if len(inner) < 2:
        return False
    for ch in inner:
        if ch not in ALPHABET:
            return False
    return True

def uniqueness_check(original_label: str,
                     ops: List[Dict[str, object]],
                     forbidden_letter: str,
                     pad_char: str) -> bool:
    """
    唯一性验证（生成期）：复核流水线的确定性与一致性。
    - 重新计算一次，要求一致；
    - 要求清理+填充后至少形成1个二元对；
    - 要求最终结果非空且满足格式。
    注：该流水线为确定性变换链，因此满足上述条件即可视为唯一。
    """
    cleaned = _clean_text(original_label, forbidden_letter)
    padded = _pad_even(cleaned, pad_char)
    if len(padded) < 2 or len(padded) % 2 == 1:
        return False
    res1 = compute_cipher_general(original_label, ops, forbidden_letter, pad_char)
    res2 = compute_cipher_general(original_label, ops, forbidden_letter, pad_char)
    if res1 != res2:
        return False
    return format_check(res1)