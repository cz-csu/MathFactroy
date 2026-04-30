# filename: cipher_1_6.py
import random
import string
from typing import List, Tuple

# ----------------------------
# Random helpers
# ----------------------------
def random_choice(seq: List[str]):
    """Return a random element from a sequence."""
    if not seq:
        raise ValueError("Sequence must be non-empty")
    return random.choice(seq)

def gen_keyword(min_len: int, max_len: int) -> str:
    """
    Generate a random uppercase keyword of length in [min_len, max_len].
    May contain repeated letters; deduplication is handled by the keyed alphabet builder.
    """
    if not (isinstance(min_len, int) and isinstance(max_len, int)):
        raise TypeError("min_len and max_len must be integers")
    if min_len <= 0 or max_len < min_len:
        raise ValueError("Invalid length range")
    L = random.randint(min_len, max_len)
    return ''.join(random.choice(string.ascii_uppercase) for _ in range(L))

def gen_trans_key(min_len: int, max_len: int) -> str:
    """
    Generate a columnar transposition key with at least 2 distinct letters.
    """
    if not (isinstance(min_len, int) and isinstance(max_len, int)):
        raise TypeError("min_len and max_len must be integers")
    if min_len < 2 or max_len < min_len:
        raise ValueError("Invalid length range")
    for _ in range(1000):
        k = gen_keyword(min_len, max_len)
        if len(set(k)) >= 2:
            return k
    # Fallback: force two distinct letters at random positions
    L = max(2, min_len)
    k_list = [random.choice(string.ascii_uppercase) for _ in range(L)]
    # ensure at least two distinct letters
    k_list[0] = 'A'
    k_list[1] = 'B'
    return ''.join(k_list)

def gen_plaintext(min_len: int, max_len: int) -> str:
    """
    Generate a random uppercase plaintext consisting only of A-Z letters.
    Length is uniformly chosen between min_len and max_len (inclusive).
    """
    if not (isinstance(min_len, int) and isinstance(max_len, int)):
        raise TypeError("min_len and max_len must be integers")
    if min_len <= 0 or max_len < min_len:
        raise ValueError("Invalid length range")
    L = random.randint(min_len, max_len)
    return ''.join(random.choice(string.ascii_uppercase) for _ in range(L))

def string_length(s: str) -> int:
    """Safe length operator for YAML formulas."""
    if not isinstance(s, str):
        raise TypeError("s must be a string")
    return len(s)

def random_rail_depth(text_len: int) -> int:
    """
    Choose a rail-fence depth in [2, min(5, text_len - 1)].
    Assumes text_len >= 2.
    """
    if not isinstance(text_len, int) or text_len < 2:
        return 2
    hi = max(2, min(5, text_len - 1))
    lo = 2
    return random.randint(lo, hi) if hi >= lo else 2

# ----------------------------
# Alphabet and substitution helpers
# ----------------------------
def build_keyed_alphabet(keyword: str, base_alphabet: str) -> str:
    """
    Build a keyed alphabet by deduplicating the keyword (preserving order),
    then appending remaining letters from base_alphabet in order.
    """
    if not isinstance(keyword, str) or not isinstance(base_alphabet, str):
        raise TypeError("Inputs must be strings")
    base = ''.join([c for c in base_alphabet if c in string.ascii_uppercase])
    if len(base) != 26 or len(set(base)) != 26:
        raise ValueError("base_alphabet must be 26 unique uppercase letters")
    # Deduplicate keyword preserving order, keep only A-Z
    seen = set()
    dedup_key = []
    for ch in keyword:
        if ch in string.ascii_uppercase and ch not in seen:
            seen.add(ch)
            dedup_key.append(ch)
    # Append remaining letters
    remaining = [c for c in base if c not in seen]
    keyed = ''.join(dedup_key + remaining)
    if len(keyed) != 26 or len(set(keyed)) != 26:
        raise ValueError("Failed to construct a valid keyed alphabet")
    return keyed

def shift_alphabet(alphabet: str, shift: int, direction: str = 'right') -> str:
    """
    Shift the alphabet to the right or left by 'shift' positions (mod 26).
    direction: 'right' or 'left'
    """
    if not isinstance(alphabet, str) or len(alphabet) != 26:
        raise ValueError("alphabet must be 26 letters")
    s = shift % 26
    if s == 0:
        return alphabet
    if direction == 'right':
        return alphabet[-s:] + alphabet[:-s]
    elif direction == 'left':
        return alphabet[s:] + alphabet[:s]
    else:
        raise ValueError("direction must be 'right' or 'left'")

def atbash(alphabet: str) -> str:
    """
    Reverse the alphabet string (Atbash base).
    """
    if not isinstance(alphabet, str) or len(alphabet) != 26:
        raise ValueError("alphabet must be 26 letters")
    return alphabet[::-1]

def build_substitution_alphabet(sub_rule: str,
                                standard_alphabet: str,
                                keyword: str,
                                shift: int) -> str:
    """
    Build the final substitution alphabet according to sub_rule.
    - 'keyed_right_shift': keyed alphabet over standard_alphabet, then right shift by 'shift'
    - 'keyed_left_shift': keyed alphabet over standard_alphabet, then left shift by 'shift'
    - 'reverse_keyed': reverse standard_alphabet first, then keyed alphabet over the reversed base (no shift)
    """
    base_std = ''.join([c for c in standard_alphabet if c in string.ascii_uppercase])
    if len(base_std) != 26 or len(set(base_std)) != 26:
        raise ValueError("standard_alphabet must be 26 unique uppercase letters")
    if sub_rule == 'keyed_right_shift':
        keyed = build_keyed_alphabet(keyword, base_std)
        return shift_alphabet(keyed, shift, 'right')
    elif sub_rule == 'keyed_left_shift':
        keyed = build_keyed_alphabet(keyword, base_std)
        return shift_alphabet(keyed, shift, 'left')
    elif sub_rule == 'reverse_keyed':
        rev = atbash(base_std)
        keyed = build_keyed_alphabet(keyword, rev)
        return keyed
    else:
        raise ValueError("Unknown sub_rule")

def substitute_text(text: str, standard_alphabet: str, substitution_alphabet: str) -> str:
    """
    Substitute characters A-Z in 'text' according to the mapping
    standard_alphabet[i] -> substitution_alphabet[i]. Non A-Z characters are kept.
    """
    if not (len(standard_alphabet) == 26 and len(substitution_alphabet) == 26):
        raise ValueError("Alphabets must be 26 characters long")
    mapping = {standard_alphabet[i]: substitution_alphabet[i] for i in range(26)}
    res = []
    for ch in text:
        res.append(mapping.get(ch, ch))
    return ''.join(res)

# ----------------------------
# Plugboard stage (enhancement)
# ----------------------------
def gen_plug_pairs(alphabet: str, count: int) -> List[Tuple[str, str]]:
    """
    Generate 'count' disjoint letter pairs (A-Z) to swap in the substitution alphabet.
    Pairs are tuples like ('A','Z'). No repeated letters across pairs.
    """
    if not isinstance(alphabet, str) or len(alphabet) != 26:
        raise ValueError("alphabet must be a 26-letter string")
    if not isinstance(count, int) or count < 0:
        raise ValueError("count must be a non-negative integer")
    letters = list(string.ascii_uppercase)
    random.shuffle(letters)
    pairs = []
    used = set()
    i = 0
    while len(pairs) < count and i < len(letters) - 1:
        a = letters[i]
        b = letters[i + 1]
        i += 2
        if a == b or a in used or b in used:
            continue
        pairs.append((a, b))
        used.add(a)
        used.add(b)
    return pairs

def apply_plug_pairs(substitution_alphabet: str, pairs: List[Tuple[str, str]]) -> str:
    """
    Swap substitution alphabet letters according to pairs.
    For each pair (a, b), find their positions in substitution_alphabet and swap the letters.
    """
    if not isinstance(substitution_alphabet, str) or len(substitution_alphabet) != 26:
        raise ValueError("substitution_alphabet must be a 26-letter string")
    arr = list(substitution_alphabet)
    for a, b in pairs:
        if a not in string.ascii_uppercase or b not in string.ascii_uppercase:
            continue
        try:
            ia = arr.index(a)
            ib = arr.index(b)
            arr[ia], arr[ib] = arr[ib], arr[ia]
        except ValueError:
            continue
    return ''.join(arr)

def make_plug_desc(pairs: List[Tuple[str, str]]) -> str:
    """
    Build a human-readable Chinese description (no quotes) for the plugboard swaps.
    """
    if not pairs:
        return "随后不进行字母互换"
    parts = [f"{a} 与 {b}" for a, b in pairs]
    return "随后将最终替换表中的以下字母对互换：" + "，".join(parts)

# ----------------------------
# Columnar transposition helpers
# ----------------------------
def _col_order_from_key(key: str) -> List[int]:
    """
    Compute the order of columns for reading in columnar transposition.
    Columns are ordered by key letters ascending; for ties, earlier index comes first.
    Returns a list of column indices in read order.
    """
    if not isinstance(key, str) or len(key) < 2:
        raise ValueError("key must be a string of length >= 2")
    if any(ch not in string.ascii_uppercase for ch in key):
        raise ValueError("key must contain only uppercase A-Z")
    return [i for i, _ in sorted(enumerate(key), key=lambda t: (t[1], t[0]))]

def columnar_trans_encrypt(text: str, key: str) -> str:
    """
    Columnar transposition encryption:
    - Write text row-wise in a matrix with width = len(key), padding with 'X' if needed.
    - Read out columns in the order defined by the increasing key letters, stable for duplicates.
    """
    n = len(key)
    if n < 2:
        return text
    order = _col_order_from_key(key)
    pad_char = 'X'
    r = len(text) % n
    if r != 0:
        text = text + pad_char * (n - r)
    rows = len(text) // n
    matrix = [list(text[i*n:(i+1)*n]) for i in range(rows)]
    out = []
    for col in order:
        for row in range(rows):
            out.append(matrix[row][col])
    return ''.join(out)

# ----------------------------
# Rail-fence transposition helpers
# ----------------------------
def rail_fence_encrypt(text: str, depth: int) -> str:
    """
    Classic rail-fence cipher encryption with given depth.
    Characters are written in a zigzag pattern and read row by row.
    """
    if depth <= 1 or depth >= len(text):
        return text
    rails = ['' for _ in range(depth)]
    row = 0
    direction = 1  # 1 downwards, -1 upwards
    for ch in text:
        rails[row] += ch
        if row == 0:
            direction = 1
        elif row == depth - 1:
            direction = -1
        row += direction
    return ''.join(rails)

# ----------------------------
# Descriptions
# ----------------------------
def make_sub_desc(sub_rule: str, keyword: str, shift: int, standard_alphabet: str) -> str:
    """
    Build a human-readable Chinese description (no quotes) for the substitution method.
    """
    if sub_rule == 'keyed_right_shift':
        return f"第一步以关键字 {keyword} 去重保序置于字母表最前并按字母表顺序补全其余字母得到关键字字母表。第二步将该字母表整体右移 {shift} 位形成最终替换表"
    elif sub_rule == 'keyed_left_shift':
        return f"第一步以关键字 {keyword} 去重保序置于字母表最前并按字母表顺序补全其余字母得到关键字字母表。第二步将该字母表整体左移 {shift} 位形成最终替换表"
    elif sub_rule == 'reverse_keyed':
        return f"第一步先将标准字母表反转为 Z 到 A。第二步以关键字 {keyword} 去重保序置于反转后的字母表最前并按反转字母表顺序补全其余字母得到最终替换表"
    else:
        raise ValueError("Unknown sub_rule")

def make_trans_desc_general(trans_rule: str,
                            trans_key: str,
                            trans_key2: str,
                            rail_depth: int) -> str:
    """
    Build a human-readable Chinese description (no quotes) for the transposition pipeline.
    """
    if trans_rule == 'columnar':
        return f"第三步进行列移位换位，密钥为 {trans_key}，将替换后的文本按行写入表格，每行长度等于密钥长度，不足一行在尾部用 X 补齐，然后按密钥字母从小到大排序的列序逐列读取，遇到相同字母保持其在密钥中的先后顺序"
    elif trans_rule == 'rail':
        return f"第三步进行栅栏换位，深度为 {rail_depth}，将替换后的文本按该深度以锯齿形写入，再逐行读取得到结果"
    elif trans_rule == 'double_columnar':
        return f"第三步先用密钥 {trans_key} 进行一次列移位换位，表格写入与读出规则同上并在需要时用 X 填充到完整行；第四步再用密钥 {trans_key2} 进行第二次列移位换位，规则同上"
    elif trans_rule == 'rail_then_columnar':
        return f"第三步先以深度 {rail_depth} 进行栅栏换位；第四步再用密钥 {trans_key} 进行列移位换位，表格写入与读出规则同上并在需要时用 X 填充到完整行"
    else:
        raise ValueError("Unknown trans_rule")

# ----------------------------
# Pipeline and validation
# ----------------------------
def encrypt_pipeline_general(plaintext: str,
                             standard_alphabet: str,
                             substitution_alphabet: str,
                             trans_rule: str,
                             trans_key: str,
                             trans_key2: str,
                             rail_depth: int) -> str:
    """
    Full encryption pipeline:
    1) Substitute using standard_alphabet -> substitution_alphabet
    2) Apply transposition according to trans_rule
    """
    # Step 1: substitution
    sub_text = substitute_text(plaintext, standard_alphabet, substitution_alphabet)
    # Step 2: transposition pipeline
    if trans_rule == 'columnar':
        return columnar_trans_encrypt(sub_text, trans_key)
    elif trans_rule == 'rail':
        return rail_fence_encrypt(sub_text, rail_depth)
    elif trans_rule == 'double_columnar':
        c1 = columnar_trans_encrypt(sub_text, trans_key)
        c2 = columnar_trans_encrypt(c1, trans_key2)
        return c2
    elif trans_rule == 'rail_then_columnar':
        r = rail_fence_encrypt(sub_text, rail_depth)
        return columnar_trans_encrypt(r, trans_key)
    else:
        raise ValueError("Unknown trans_rule")

def _padded_len(length: int, width: int) -> int:
    if width <= 1:
        return length
    r = length % width
    if r == 0:
        return length
    return length + (width - r)

def validate_instance_general(plaintext: str,
                              standard_alphabet: str,
                              substitution_alphabet: str,
                              trans_rule: str,
                              trans_key: str,
                              trans_key2: str,
                              rail_depth: int,
                              ans: str) -> bool:
    """
    Validate the instance:
    - substitution_alphabet must be 26 unique uppercase letters
    - recomputed pipeline equals provided ans
    - length checks on output for the chosen transposition pipeline
    - extra guards: rail depth within (1, len(sub_text)); trans keys have >=2 distinct letters
    """
    # Check substitution table integrity
    if (not isinstance(substitution_alphabet, str)
        or len(substitution_alphabet) != 26
        or len(set(substitution_alphabet)) != 26
        or any(ch not in string.ascii_uppercase for ch in substitution_alphabet)):
        return False

    # Compute pipeline
    recomputed = encrypt_pipeline_general(
        plaintext, standard_alphabet, substitution_alphabet, trans_rule, trans_key, trans_key2, rail_depth
    )
    if recomputed != ans:
        return False

    sub_text = substitute_text(plaintext, standard_alphabet, substitution_alphabet)
    Lsub = len(sub_text)

    # Additional sanity checks
    if trans_rule in ('rail', 'rail_then_columnar'):
        if not isinstance(rail_depth, int) or rail_depth < 2 or rail_depth >= Lsub:
            return False
    if trans_rule in ('columnar', 'double_columnar', 'rail_then_columnar'):
        # enforce at least two distinct letters in used columnar keys
        def key_ok(k: str) -> bool:
            return isinstance(k, str) and len(k) >= 2 and all(ch in string.ascii_uppercase for ch in k) and len(set(k)) >= 2
        if trans_rule == 'columnar':
            if not key_ok(trans_key):
                return False
        elif trans_rule == 'double_columnar':
            if not key_ok(trans_key) or not key_ok(trans_key2):
                return False
        elif trans_rule == 'rail_then_columnar':
            if not key_ok(trans_key):
                return False

    # Length expectations
    if trans_rule == 'columnar':
        n1 = len(trans_key)
        expected_len = _padded_len(Lsub, n1)
    elif trans_rule == 'rail':
        expected_len = Lsub
    elif trans_rule == 'double_columnar':
        n1 = len(trans_key)
        n2 = len(trans_key2)
        L1 = _padded_len(Lsub, n1)
        expected_len = _padded_len(L1, n2)
    elif trans_rule == 'rail_then_columnar':
        n1 = len(trans_key)
        expected_len = _padded_len(Lsub, n1)
    else:
        return False

    if len(ans) != expected_len:
        return False

    return True

# ----------------------------
# Substitution-only helper and validation
# ----------------------------
def substitute_only(plaintext: str,
                    standard_alphabet: str,
                    substitution_alphabet: str) -> str:
    """Return the text after substitution only."""
    return substitute_text(plaintext, standard_alphabet, substitution_alphabet)

def validate_sub_only(plaintext: str,
                      standard_alphabet: str,
                      substitution_alphabet: str,
                      ans: str) -> bool:
    """
    Validate the substitution-only answer:
    - substitution_alphabet must be valid
    - ans equals substitution result
    - ans contains only A-Z and has the same length as plaintext
    """
    if (not isinstance(substitution_alphabet, str)
        or len(substitution_alphabet) != 26
        or len(set(substitution_alphabet)) != 26
        or any(ch not in string.ascii_uppercase for ch in substitution_alphabet)):
        return False
    sub = substitute_only(plaintext, standard_alphabet, substitution_alphabet)
    if sub != ans:
        return False
    if len(ans) != len(plaintext):
        return False
    if any(ch not in string.ascii_uppercase for ch in ans):
        return False
    return True

# ----------------------------
# Uniqueness checker (efficient)
# ----------------------------
def ensure_unique_instance_advanced(plaintext: str,
                                    standard_alphabet: str,
                                    substitution_alphabet: str,
                                    trans_rule: str,
                                    trans_key: str,
                                    trans_key2: str,
                                    rail_depth: int,
                                    ans: str) -> bool:
    """
    Ensure uniqueness efficiently:
    - Recompute and compare with ans
    - Ensure substitution is non-identity
    - Check length/padding and parameter sanity via validate_instance_general
    - Sample a few alternative transposition rules and rail depths to ensure no collision
      with the same substitution alphabet
    """
    # Basic validation
    if not validate_instance_general(plaintext, standard_alphabet, substitution_alphabet,
                                     trans_rule, trans_key, trans_key2, rail_depth, ans):
        return False

    # Non-identity substitution check
    sub = substitute_text(plaintext, standard_alphabet, substitution_alphabet)
    if sub == plaintext:
        return False

    # Alternative transposition sampling
    allowed_rules = ['columnar', 'rail', 'double_columnar', 'rail_then_columnar']
    alt_rules = [r for r in allowed_rules if r != trans_rule]
    for r in alt_rules:
        try:
            if r == 'columnar':
                alt = columnar_trans_encrypt(sub, trans_key)
            elif r == 'rail':
                # Try rail_depth-1, rail_depth, rail_depth+1 within safe bounds
                cand_depths = set([
                    max(2, rail_depth - 1),
                    rail_depth,
                    max(2, min(len(sub) - 1, rail_depth + 1))
                ])
                for d in cand_depths:
                    if d >= 2 and d < len(sub):
                        alt = rail_fence_encrypt(sub, d)
                        if alt == ans and (r != trans_rule or d != rail_depth):
                            return False
                continue
            elif r == 'double_columnar':
                c1 = columnar_trans_encrypt(sub, trans_key)
                alt = columnar_trans_encrypt(c1, trans_key2)
            elif r == 'rail_then_columnar':
                r1 = rail_fence_encrypt(sub, rail_depth if rail_depth < len(sub) else max(2, len(sub) - 1))
                alt = columnar_trans_encrypt(r1, trans_key)
            else:
                continue
            if alt == ans and r != trans_rule:
                return False
        except Exception:
            continue

    return True