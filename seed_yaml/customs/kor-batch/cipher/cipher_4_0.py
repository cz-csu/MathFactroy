# cipher_4_0.py
import random
from typing import List, Dict, Any, Tuple

# -------------------- Core Polybius helpers --------------------

def _build_maps(square: List[List[str]]) -> Dict[str, Tuple[int, int]]:
    """Build forward map from the Polybius square: letter -> (row, col), both 1-based."""
    char_to_pos = {}
    for r in range(5):
        for c in range(5):
            ch = square[r][c]
            char_to_pos[ch] = (r + 1, c + 1)
    return char_to_pos

def gen_excluded_letter() -> str:
    """
    Randomly choose an excluded letter for the 5x5 Polybius square.
    Common variants are J or O. We choose from ['J', 'O'].
    """
    return random.choice(['J', 'O'])

def gen_polybius_square(excluded_letter: str = 'O') -> List[List[str]]:
    """
    Generate a random 5x5 Polybius square with 25 letters excluding `excluded_letter`.
    """
    excluded = excluded_letter.upper()
    letters = [chr(c) for c in range(ord('A'), ord('Z') + 1) if chr(c) != excluded]
    random.shuffle(letters)
    square = [letters[i*5:(i+1)*5] for i in range(5)]
    return square

def gen_coord_perm() -> List[int]:
    """
    Generate a permutation of [1,2,3,4,5] used to remap row/col digits.
    为增加复杂度，80%概率生成非恒等置换；若未命中则可能为恒等。
    """
    base = [1, 2, 3, 4, 5]
    if random.random() < 0.8:
        while True:
            p = base[:]
            random.shuffle(p)
            if p != base:
                return p
    # 20%概率可返回恒等以保持变化多样性
    return base[:]

def _inv_perm(perm: List[int]) -> Dict[int, int]:
    """Return inverse mapping dict of permutation perm for values in 1..5."""
    inv = {}
    for i, v in enumerate(perm, start=1):
        inv[v] = i
    return inv

def encrypt_polybius(plaintext: str,
                     square: List[List[str]],
                     excluded_letter: str = 'O',
                     excluded_pair: str = '66',
                     coord_perm: List[int] = None) -> str:
    """
    Encrypt plaintext using the provided Polybius square with support for one excluded letter
    and an optional coordinate remapping permutation over digits 1..5.
    Rules:
      - For letters in the square: take (row, col) with 1-based indexing,
        then output f(row)f(col) where f is defined by coord_perm, identity if None.
      - For excluded_letter: output excluded_pair (default '66').
    """
    if not isinstance(plaintext, str):
        raise ValueError("plaintext must be a string")
    p = plaintext.upper()
    char_to_pos = _build_maps(square)
    excl = excluded_letter.upper()
    perm = coord_perm if coord_perm is not None else [1, 2, 3, 4, 5]
    ex_pair = str(excluded_pair)

    res = []
    for ch in p:
        if ch == excl:
            res.append(ex_pair)
        else:
            if ch not in char_to_pos:
                raise ValueError(f"Character {ch} not in Polybius square and not excluded")
            r, c = char_to_pos[ch]
            if not (1 <= r <= 5 and 1 <= c <= 5):
                raise ValueError("row/col out of range")
            out_r = perm[r - 1]
            out_c = perm[c - 1]
            res.append(f"{out_r}{out_c}")
    return ''.join(res)

def decrypt_polybius(ciphertext: str,
                     square: List[List[str]],
                     excluded_letter: str = 'O',
                     excluded_pair: str = '66',
                     coord_perm: List[int] = None) -> str:
    """
    Decrypt ciphertext using the provided Polybius square with support for one excluded letter
    and an optional coordinate remapping permutation over digits 1..5.
    Rules:
      - Read digits in pairs CrCc.
      - If pair is excluded_pair, letter is excluded_letter.
      - Else map (Cr, Cc) via inverse permutation to (row, col), then take square[row-1][col-1].
    """
    if not isinstance(ciphertext, str):
        raise ValueError("ciphertext must be a string")
    if len(ciphertext) % 2 != 0:
        raise ValueError("ciphertext length must be even")
    excl = excluded_letter.upper()
    perm = coord_perm if coord_perm is not None else [1, 2, 3, 4, 5]
    inv = _inv_perm(perm)
    ex_pair = str(excluded_pair)

    chars = []
    for i in range(0, len(ciphertext), 2):
        pair = ciphertext[i:i+2]
        if pair == ex_pair:
            chars.append(excl)
            continue
        try:
            cr = int(pair[0])
            cc = int(pair[1])
        except Exception as e:
            raise ValueError(f"Invalid digit pair {pair}") from e
        if cr not in inv or cc not in inv:
            raise ValueError(f"Digit out of 1..5 for pair {pair}")
        r = inv[cr]
        c = inv[cc]
        if not (1 <= r <= 5 and 1 <= c <= 5):
            raise ValueError(f"Row/col out of range for pair {pair} after inverse perm")
        chars.append(square[r - 1][c - 1])
    return ''.join(chars)

def gen_plaintext(length: int,
                  square: List[List[str]],
                  excluded_letter: str = 'O') -> str:
    """
    Generate a random uppercase plaintext composed only of:
      - letters present in the square, and
      - the excluded letter (mapped to excluded_pair).
    """
    if not isinstance(length, int) or length <= 0:
        raise ValueError("length must be a positive integer")
    pool = set()
    for r in range(5):
        for c in range(5):
            pool.add(square[r][c])
    pool = list(pool)
    pool.append(excluded_letter.upper())
    return ''.join(random.choice(pool) for _ in range(length))

def gen_plaintext_force_contains(length: int,
                                 square: List[List[str]],
                                 excluded_letter: str = 'O') -> str:
    """
    Generate plaintext of given length ensuring it contains at least one excluded_letter.
    """
    s = gen_plaintext(length, square, excluded_letter)
    ex = excluded_letter.upper()
    if ex not in s:
        idx = random.randint(0, length - 1)
        lst = list(s)
        lst[idx] = ex
        s = ''.join(lst)
    return s

def format_square(square: List[List[str]]) -> str:
    """
    Format the square as a human-friendly grid string without quotes.
    Example: 'R T X F S; W C M V H; ...'
    """
    rows = []
    for r in range(5):
        rows.append(' '.join(square[r]))
    return '; '.join(rows)

def str_len(s: str) -> int:
    """Return the length of a string."""
    return len(s)

def cipher_pair_count(ciphertext: str) -> int:
    """Return the number of letter pairs in ciphertext (len // 2), verifying even length."""
    if len(ciphertext) % 2 != 0:
        raise ValueError("ciphertext length must be even")
    return len(ciphertext) // 2

def format_example(square: List[List[str]],
                   excluded_letter: str = 'O',
                   excluded_pair: str = '66',
                   coord_perm: List[int] = None) -> str:
    """
    Pick two random letters from the square and show their mappings as examples,
    and also mention how the excluded letter is coded. Include the coord_perm effect.
    """
    perm = coord_perm if coord_perm is not None else [1,2,3,4,5]
    r1, c1 = random.randint(0, 4), random.randint(0, 4)
    r2, c2 = random.randint(0, 4), random.randint(0, 4)
    ch1 = square[r1][c1]
    ch2 = square[r2][c2]
    out11 = f"{perm[r1]}{perm[c1]}"
    out22 = f"{perm[r2]}{perm[c2]}"
    note = f"若出现 {excluded_letter.upper()} 则按 {str(excluded_pair)} 编码"
    return f"示例 {ch1} 映射为 {out11} 与 {ch2} 映射为 {out22} {note}"

def format_perm(coord_perm: List[int]) -> str:
    """
    Return a concise text for the permutation mapping.
    """
    p = coord_perm if coord_perm is not None else [1,2,3,4,5]
    return f"数字重编号表 原数字1 2 3 4 5 分别映射为 {p[0]} {p[1]} {p[2]} {p[3]} {p[4]}"

def format_rule_text(excluded_letter: str = 'O',
                     excluded_pair: str = '66',
                     coord_perm: List[int] = None) -> str:
    """
    Construct a concise rule sentence for the puzzle text with coordinate remapping info.
    """
    p = coord_perm if coord_perm is not None else [1,2,3,4,5]
    perm_text = f"原行列数字1到5在输出前进行重编号 重编号为 {p[0]} {p[1]} {p[2]} {p[3]} {p[4]} 即原1映射为{p[0]} 原2映射为{p[1]} 原3映射为{p[2]} 原4映射为{p[3]} 原5映射为{p[4]}"
    return f"方格行列编号均为1到5 每个字母映射为其在方格中的行列坐标 经数字重编号后输出 字母{excluded_letter.upper()}不在方格中但在加密与解密时固定映射为{str(excluded_pair)} {perm_text}"

# -------------------- Transform pipeline (randomized, invertible) --------------------

def _pairs_from_ciphertext(ct: str) -> List[str]:
    """Split ciphertext into pairs."""
    if len(ct) % 2 != 0:
        raise ValueError("ciphertext length must be even to split into pairs")
    return [ct[i:i+2] for i in range(0, len(ct), 2)]

def _right_rotate(lst: List[str], k: int) -> List[str]:
    """Right rotate a list by k positions."""
    n = len(lst)
    if n == 0:
        return lst
    k = k % n
    return lst[-k:] + lst[:-k] if k != 0 else lst[:]

def _left_rotate(lst: List[str], k: int) -> List[str]:
    """Left rotate a list by k positions (inverse of right rotate)."""
    n = len(lst)
    if n == 0:
        return lst
    k = k % n
    return lst[k:] + lst[:k] if k != 0 else lst[:]

def gen_transformation_pipeline(pair_count: int) -> List[Dict[str, Any]]:
    """
    Generate a randomized, invertible pipeline of 1–3 operations among:
      - swap_parity: {'op': 'swap_parity', 'parity': 'even' or 'odd'}
      - rotate: {'op': 'rotate', 'dir': 'left' or 'right', 'k': int}
      - reverse_all: {'op': 'reverse_all'}
    Ensures at least one effective operation given pair_count.
    Enforce complexity: if pair_count >= 3, ensure at least 2 operations.
    """
    ops_pool = ['swap_parity', 'rotate', 'reverse_all']
    min_ops = 2 if pair_count >= 3 else 1
    num_ops = random.randint(min_ops, 3)
    pipeline: List[Dict[str, Any]] = []

    # Helper to add swap_parity with random parity
    def add_swap():
        pipeline.append({'op': 'swap_parity', 'parity': random.choice(['even', 'odd'])})

    # Helper to add rotate with valid k
    def add_rotate():
        if pair_count <= 1:
            pipeline.append({'op': 'rotate', 'dir': random.choice(['left', 'right']), 'k': 0})
        else:
            k = random.randint(1, max(1, pair_count - 1))
            pipeline.append({'op': 'rotate', 'dir': random.choice(['left', 'right']), 'k': k})

    # Helper to add reverse_all
    def add_reverse():
        pipeline.append({'op': 'reverse_all'})

    # Build initial pipeline randomly
    for _ in range(num_ops):
        choice = random.choice(ops_pool)
        if choice == 'swap_parity':
            add_swap()
        elif choice == 'rotate':
            add_rotate()
        else:
            add_reverse()

    # Guarantee effectiveness:
    if pair_count == 1:
        # Ensure there is a swap on even index 0 to have potential effect
        has_effect = any(op['op'] == 'swap_parity' and op.get('parity') == 'even' for op in pipeline)
        if not has_effect:
            pipeline.insert(0, {'op': 'swap_parity', 'parity': 'even'})
    else:
        has_rotate = any(op['op'] == 'rotate' and int(op.get('k', 0)) % max(1, pair_count) != 0 for op in pipeline)
        has_reverse = any(op['op'] == 'reverse_all' for op in pipeline)
        if not (has_rotate or has_reverse):
            k = random.randint(1, max(1, pair_count - 1))
            pipeline.insert(0, {'op': 'rotate', 'dir': random.choice(['left', 'right']), 'k': k})

    return pipeline

def apply_pipeline(ciphertext: str, pipeline: List[Dict[str, Any]]) -> str:
    """
    Apply the transformation pipeline to the ciphertext.
    """
    pairs = _pairs_from_ciphertext(ciphertext)
    for step in pipeline:
        op = step['op']
        if op == 'swap_parity':
            parity = step['parity']  # 'even' or 'odd'
            new_pairs = []
            for idx, p in enumerate(pairs):
                if parity == 'even' and idx % 2 == 0:
                    new_pairs.append(p[1] + p[0])
                elif parity == 'odd' and idx % 2 == 1:
                    new_pairs.append(p[1] + p[0])
                else:
                    new_pairs.append(p)
            pairs = new_pairs
        elif op == 'rotate':
            direction = step['dir']
            k = int(step.get('k', 0))
            if direction == 'right':
                pairs = _right_rotate(pairs, k)
            else:
                pairs = _left_rotate(pairs, k)
        elif op == 'reverse_all':
            pairs = list(reversed(pairs))
        else:
            raise ValueError(f"Unknown op {op}")
    return ''.join(pairs)

def undo_pipeline(ciphertext: str, pipeline: List[Dict[str, Any]]) -> str:
    """
    Undo the transformation pipeline by applying inverse steps in reverse order.
    """
    pairs = _pairs_from_ciphertext(ciphertext)
    for step in reversed(pipeline):
        op = step['op']
        if op == 'swap_parity':
            # self-inverse
            parity = step['parity']
            new_pairs = []
            for idx, p in enumerate(pairs):
                if parity == 'even' and idx % 2 == 0:
                    new_pairs.append(p[1] + p[0])
                elif parity == 'odd' and idx % 2 == 1:
                    new_pairs.append(p[1] + p[0])
                else:
                    new_pairs.append(p)
            pairs = new_pairs
        elif op == 'rotate':
            # inverse direction
            direction = step['dir']
            k = int(step.get('k', 0))
            inv_dir = 'left' if direction == 'right' else 'right'
            if inv_dir == 'right':
                pairs = _right_rotate(pairs, k)
            else:
                pairs = _left_rotate(pairs, k)
        elif op == 'reverse_all':
            # self-inverse
            pairs = list(reversed(pairs))
        else:
            raise ValueError(f"Unknown op {op}")
    return ''.join(pairs)

def solve_pipeline_ciphertext(ciphertext: str,
                              square: List[List[str]],
                              excluded_letter: str,
                              excluded_pair: str,
                              coord_perm: List[int],
                              pipeline: List[Dict[str, Any]]) -> str:
    """
    Invert the pipeline then decrypt with the Polybius square and coordinate permutation.
    """
    original_cipher = undo_pipeline(ciphertext, pipeline)
    return decrypt_polybius(original_cipher, square, excluded_letter, excluded_pair, coord_perm)

def format_pipeline_desc(pipeline: List[Dict[str, Any]]) -> str:
    """
    Return a human-friendly Chinese description of the pipeline with parameters.
    Each step is labeled and described clearly.
    """
    parts = []
    for i, step in enumerate(pipeline, start=1):
        op = step['op']
        if op == 'swap_parity':
            parity = step['parity']
            if parity == 'even':
                parts.append(f"步骤{i} 将密文按两位分组 从0开始编号 偶数组将两位交换 奇数组保持不变")
            else:
                parts.append(f"步骤{i} 将密文按两位分组 从0开始编号 奇数组将两位交换 偶数组保持不变")
        elif op == 'rotate':
            direction = step['dir']
            k = int(step.get('k', 0))
            if direction == 'right':
                parts.append(f"步骤{i} 将所有分组整体向右轮转 {k} 位 超出部分循环到开头")
            else:
                parts.append(f"步骤{i} 将所有分组整体向左轮转 {k} 位 超出部分循环到开头")
        elif op == 'reverse_all':
            parts.append(f"步骤{i} 将所有分组的顺序整体反转")
        else:
            parts.append(f"步骤{i} 未知操作 跳过")
    return '；'.join(parts)

# -------------------- Instance guard / validity & uniqueness --------------------

def guard_instance(plaintext: str,
                   ciphertext: str,
                   plaintext2: str,
                   ciphertext2: str,
                   plaintext3: str,
                   ciphertext3: str,
                   challenge_ciphertext: str,
                   square: List[List[str]],
                   excluded_letter: str,
                   excluded_pair: str,
                   coord_perm: List[int],
                   pipeline: List[Dict[str, Any]]) -> bool:
    """
    Validate that the instance is consistent, non-trivial, and yields unique deterministic answers:
      - enc/dec consistency for Q1 and Q2 using coord_perm
      - pipeline invertible and effective for Q3
      - at least one plaintext among Q1/Q3 contains the excluded letter to exercise 66编码
      - pipeline non-triviality: for pair_count>=3, at least 2 operations; and transformed != original
    """
    # Q1 enc/dec round trip
    enc1 = encrypt_polybius(plaintext, square, excluded_letter, excluded_pair, coord_perm)
    if enc1 != ciphertext:
        return False
    dec1 = decrypt_polybius(ciphertext, square, excluded_letter, excluded_pair, coord_perm)
    if dec1 != plaintext:
        return False

    # Q2 round trip
    dec2 = decrypt_polybius(ciphertext2, square, excluded_letter, excluded_pair, coord_perm)
    if dec2 != plaintext2:
        return False
    enc2 = encrypt_polybius(plaintext2, square, excluded_letter, excluded_pair, coord_perm)
    if enc2 != ciphertext2:
        return False

    # Q3 pipeline and invertibility
    applied = apply_pipeline(ciphertext3, pipeline)
    if applied != challenge_ciphertext:
        return False
    undone = undo_pipeline(challenge_ciphertext, pipeline)
    if undone != ciphertext3:
        return False
    dec3 = decrypt_polybius(undone, square, excluded_letter, excluded_pair, coord_perm)
    if dec3 != plaintext3:
        return False

    # Effectiveness checks
    pc3 = cipher_pair_count(ciphertext3)
    # transformed != original
    if challenge_ciphertext == ciphertext3:
        return False
    # pipeline complexity for longer texts
    if pc3 >= 3 and len(pipeline) < 2:
        return False

    # Ensure at least one plaintext uses the excluded letter
    ex = excluded_letter.upper()
    if ex not in plaintext and ex not in plaintext3:
        return False

    return True

# -------------------- Prompt text variations --------------------

def gen_query_prompts() -> Tuple[str, str, str]:
    """
    Generate varied Chinese prompts for the three questions.
    """
    q1_candidates = [
        "给定如下明文 请依据规则完成加密",
        "下面给出一段明文 请按题目规则将其编码",
        "请按照加密规则将以下明文转为数字对"
    ]
    q2_candidates = [
        "给定如下密文 请依据规则完成解密",
        "现在给出一段密文 请按题目规则还原明文",
        "请按照解密规则将以下密文还原为字母序列"
    ]
    q3_candidates = [
        "下面是一段经过多步变换后的密文",
        "现有一段密文经过若干步骤处理",
        "考虑如下经多步处理得到的密文"
    ]
    return random.choice(q1_candidates), random.choice(q2_candidates), random.choice(q3_candidates)