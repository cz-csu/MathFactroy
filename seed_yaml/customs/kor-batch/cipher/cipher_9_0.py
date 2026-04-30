# cipher_9_0.py
import random
from typing import List, Dict, Any

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
VOWELS = set("AEIOU")
CONSONANTS = set(ch for ch in ALPHABET if ch not in VOWELS)

def rand_int(a: int, b: int) -> int:
    """Return a random integer in [a, b]."""
    return random.randint(a, b)

def gen_alpha_perm() -> str:
    """Generate a random permutation of 26 uppercase letters."""
    return "".join(random.sample(ALPHABET, len(ALPHABET)))

def gen_plaintext_from_alphabet(n: int, alphabet: str) -> str:
    """Generate a random uppercase string of length n using the given alphabet."""
    if not isinstance(alphabet, str) or len(alphabet) != 26:
        raise ValueError("alphabet must be a 26-character string")
    return "".join(random.choice(alphabet) for _ in range(n))

def _rotate_right(s: str, k: int) -> str:
    """Right-rotate a string s by k positions (cyclic)."""
    if not s:
        return s
    n = len(s)
    k %= n
    if k == 0:
        return s
    return s[-k:] + s[:-k]

def _rotate_left(s: str, k: int) -> str:
    """Left-rotate a string s by k positions (cyclic)."""
    if not s:
        return s
    n = len(s)
    k %= n
    if k == 0:
        return s
    return s[k:] + s[:k]

def _rotate(s: str, k: int, direction: str) -> str:
    """Rotate string s by k positions in given direction ('right' or 'left')."""
    if direction == "right":
        return _rotate_right(s, k)
    elif direction == "left":
        return _rotate_left(s, k)
    else:
        raise ValueError("direction must be 'right' or 'left'")

def _validate_disks(outer_disk: str, inner_disk: str) -> None:
    """Validate both disks are permutations of A-Z without repetition."""
    if not isinstance(outer_disk, str) or not isinstance(inner_disk, str):
        raise ValueError("Disks must be strings")
    if len(outer_disk) != 26 or len(inner_disk) != 26:
        raise ValueError("Disks must be length 26")
    if set(outer_disk) != set(ALPHABET) or len(set(outer_disk)) != 26:
        raise ValueError("outer_disk must be a permutation of A-Z")
    if set(inner_disk) != set(ALPHABET) or len(set(inner_disk)) != 26:
        raise ValueError("inner_disk must be a permutation of A-Z")

# --- Original fixed-period right-rotation functions (compatibility) ---
def encrypt_cipher(plaintext: str, period: int, increment: int, outer_disk: str, inner_disk: str) -> str:
    """
    Encrypt plaintext using the rotating double-disk rule (fixed period, right rotation).
    """
    _validate_disks(outer_disk, inner_disk)
    if period <= 0:
        raise ValueError("period must be >= 1")
    if increment <= 0:
        raise ValueError("increment must be >= 1")
    if not isinstance(plaintext, str):
        plaintext = str(plaintext)
    text = "".join(ch for ch in plaintext if ch.isalpha()).upper()
    result_chars: List[str] = []
    count = 0
    cur_inner = inner_disk
    for ch in text:
        idx = outer_disk.find(ch)
        if idx == -1:
            raise ValueError(f"Character {ch} not found in outer_disk")
        result_chars.append(cur_inner[idx])
        count += 1
        if count % period == 0:
            cur_inner = _rotate_right(cur_inner, increment)
    return "".join(result_chars)

def decrypt_cipher(ciphertext: str, period: int, increment: int, outer_disk: str, inner_disk: str) -> str:
    """
    Decrypt ciphertext using the rotating double-disk rule (inverse of encryption).
    """
    _validate_disks(outer_disk, inner_disk)
    if period <= 0:
        raise ValueError("period must be >= 1")
    if increment <= 0:
        raise ValueError("increment must be >= 1")
    if not isinstance(ciphertext, str):
        ciphertext = str(ciphertext)
    text = "".join(ch for ch in ciphertext if ch.isalpha()).upper()
    result_chars: List[str] = []
    count = 0
    cur_inner = inner_disk
    for ch in text:
        idx = cur_inner.find(ch)
        if idx == -1:
            raise ValueError(f"Character {ch} not found in inner_disk")
        result_chars.append(outer_disk[idx])
        count += 1
        if count % period == 0:
            cur_inner = _rotate_right(cur_inner, increment)
    return "".join(result_chars)

# --- Generalized rule generation and encryption/decryption ---
def gen_rule_config() -> Dict[str, Any]:
    """
    Randomly generate a rule configuration dict for the generalized double-disk cipher.
    The dict contains:
    - type: 'fixed' | 'cycle' | 'trigger'
    - direction: 'right' | 'left'
    - initial_offset: int in [0, 25]
    For 'fixed':
      - period: int in [1, 8]
      - increment: int in [1, 25]
    For 'cycle':
      - period_list: list of ints in [1, 8], length in [2, 4]
      - increment_list: list of ints in [1, 25], same length as period_list
    For 'trigger':
      - trigger_kind: 'vowel' | 'consonant' | 'custom'
      - trigger_set: str of uppercase letters
      - increment: int in [1, 25]
    """
    rule_type = random.choice(["fixed", "cycle", "trigger"])
    direction = random.choice(["right", "left"])
    initial_offset = rand_int(0, 25)

    if rule_type == "fixed":
        period = rand_int(1, 8)
        increment = rand_int(1, 25)
        return {
            "type": "fixed",
            "direction": direction,
            "initial_offset": initial_offset,
            "period": period,
            "increment": increment,
        }
    elif rule_type == "cycle":
        m = rand_int(2, 4)
        period_list = [rand_int(1, 8) for _ in range(m)]
        increment_list = [rand_int(1, 25) for _ in range(m)]
        return {
            "type": "cycle",
            "direction": direction,
            "initial_offset": initial_offset,
            "period_list": period_list,
            "increment_list": increment_list,
        }
    else:
        # trigger
        trigger_kind = random.choice(["vowel", "consonant", "custom"])
        if trigger_kind == "vowel":
            trigger_set = "".join(sorted(VOWELS))
        elif trigger_kind == "consonant":
            trigger_set = "".join(sorted(CONSONANTS))
        else:
            # custom: choose 3~8 distinct letters
            k = rand_int(3, 8)
            trigger_set = "".join(sorted(random.sample(list(ALPHABET), k)))
        increment = rand_int(1, 25)
        return {
            "type": "trigger",
            "direction": direction,
            "initial_offset": initial_offset,
            "trigger_kind": trigger_kind,
            "trigger_set": trigger_set,
            "increment": increment,
        }

def format_rule_desc(rule: Dict[str, Any]) -> str:
    """
    Convert a rule config into a Chinese one-line description（不含英文引号与花括号）.
    """
    dir_word = "向右" if rule.get("direction", "right") == "right" else "向左"
    init = int(rule.get("initial_offset", 0))
    base = f"开始前将内环整体{dir_word}旋转{init}位作为初始位置"
    t = rule.get("type", "fixed")
    if t == "fixed":
        period = int(rule["period"])
        inc = int(rule["increment"])
        return f"{base} 随后每处理{period}个字符后将内环{dir_word}再旋转{inc}位"
    elif t == "cycle":
        plist = rule["period_list"]
        ilist = rule["increment_list"]
        ptxt = "、".join(str(x) for x in plist)
        itxt = "、".join(str(x) for x in ilist)
        return f"{base} 然后按周期列表依次处理 周期列表为{ptxt} 旋转位数列表为{itxt} 两个列表按相同顺序循环使用 每完成一个周期就{dir_word}旋转对应的位数"
    else:
        inc = int(rule["increment"])
        ts = str(rule["trigger_set"])
        return f"{base} 处理过程中当明文字母属于集合时立即{dir_word}旋转{inc}位 集合为{ts}"

def encrypt_general(plaintext: str, rule: Dict[str, Any], outer_disk: str, inner_disk: str) -> str:
    """
    Generalized encryption under a rule config.
    执行顺序：先在外环定位明文字母索引并输出当前内环同索引字母，然后依据规则判定是否旋转内环。
    """
    _validate_disks(outer_disk, inner_disk)
    if not isinstance(plaintext, str):
        plaintext = str(plaintext)
    text = "".join(ch for ch in plaintext if ch.isalpha()).upper()
    direction = rule.get("direction", "right")
    cur_inner = _rotate(inner_disk, int(rule.get("initial_offset", 0)), direction)
    result_chars: List[str] = []

    t = rule.get("type", "fixed")
    if t == "fixed":
        period = int(rule["period"])
        increment = int(rule["increment"])
        count = 0
        for ch in text:
            idx = outer_disk.find(ch)
            if idx == -1:
                raise ValueError(f"Character {ch} not found in outer_disk")
            result_chars.append(cur_inner[idx])
            count += 1
            if count % period == 0:
                cur_inner = _rotate(cur_inner, increment, direction)

    elif t == "cycle":
        plist = [int(x) for x in rule["period_list"]]
        ilist = [int(x) for x in rule["increment_list"]]
        i = 0  # current block index
        remain = plist[i]
        for ch in text:
            idx = outer_disk.find(ch)
            if idx == -1:
                raise ValueError(f"Character {ch} not found in outer_disk")
            result_chars.append(cur_inner[idx])
            remain -= 1
            if remain == 0:
                cur_inner = _rotate(cur_inner, ilist[i], direction)
                i = (i + 1) % len(plist)
                remain = plist[i]

    else:
        # trigger
        inc = int(rule["increment"])
        trigger_set = set(rule["trigger_set"])
        for ch in text:
            idx = outer_disk.find(ch)
            if idx == -1:
                raise ValueError(f"Character {ch} not found in outer_disk")
            ciph = cur_inner[idx]
            result_chars.append(ciph)
            if ch in trigger_set:
                cur_inner = _rotate(cur_inner, inc, direction)

    return "".join(result_chars)

def decrypt_general(ciphertext: str, rule: Dict[str, Any], outer_disk: str, inner_disk: str) -> str:
    """
    Generalized decryption under a rule config.
    执行顺序：先在当前内环定位密文字母索引并输出外环同索引字母为明文，然后依据规则判定是否旋转内环。
    """
    _validate_disks(outer_disk, inner_disk)
    if not isinstance(ciphertext, str):
        ciphertext = str(ciphertext)
    text = "".join(ch for ch in ciphertext if ch.isalpha()).upper()
    direction = rule.get("direction", "right")
    cur_inner = _rotate(inner_disk, int(rule.get("initial_offset", 0)), direction)
    result_chars: List[str] = []

    t = rule.get("type", "fixed")
    if t == "fixed":
        period = int(rule["period"])
        increment = int(rule["increment"])
        count = 0
        for ch in text:
            idx = cur_inner.find(ch)
            if idx == -1:
                raise ValueError(f"Character {ch} not found in inner_disk")
            plain = outer_disk[idx]
            result_chars.append(plain)
            count += 1
            if count % period == 0:
                cur_inner = _rotate(cur_inner, increment, direction)

    elif t == "cycle":
        plist = [int(x) for x in rule["period_list"]]
        ilist = [int(x) for x in rule["increment_list"]]
        i = 0
        remain = plist[i]
        for ch in text:
            idx = cur_inner.find(ch)
            if idx == -1:
                raise ValueError(f"Character {ch} not found in inner_disk")
            plain = outer_disk[idx]
            result_chars.append(plain)
            remain -= 1
            if remain == 0:
                cur_inner = _rotate(cur_inner, ilist[i], direction)
                i = (i + 1) % len(plist)
                remain = plist[i]

    else:
        # trigger
        inc = int(rule["increment"])
        trigger_set = set(rule["trigger_set"])
        for ch in text:
            idx = cur_inner.find(ch)
            if idx == -1:
                raise ValueError(f"Character {ch} not found in inner_disk")
            plain = outer_disk[idx]
            result_chars.append(plain)
            if plain in trigger_set:
                cur_inner = _rotate(cur_inner, inc, direction)

    return "".join(result_chars)

# ------------------ Advanced verification and difficulty helpers ------------------

def count_rotations(rule: Dict[str, Any], text: str) -> int:
    """
    Count the number of inner-disk rotations that occur during ENCRYPTION of 'text'
    under the given 'rule'. This is independent of actual disk content.
    """
    t = rule.get("type", "fixed")
    if t == "fixed":
        period = max(1, int(rule["period"]))
        # every 'period' chars causes one rotation
        return len(text) // period
    elif t == "cycle":
        plist = [max(1, int(x)) for x in rule["period_list"]]
        total = 0
        i = 0
        remain = plist[i]
        for _ in text:
            remain -= 1
            if remain == 0:
                total += 1
                i = (i + 1) % len(plist)
                remain = plist[i]
        return total
    else:
        trigger_set = set(rule["trigger_set"])
        # rotation triggers when plaintext char ∈ trigger_set
        return sum(1 for ch in text if ch in trigger_set)

def difference_rate(a: str, b: str) -> float:
    """Return fraction of differing positions between two equal-length strings."""
    if len(a) != len(b) or len(a) == 0:
        return 0.0
    diff = sum(1 for x, y in zip(a, b) if x != y)
    return diff / len(a)

def rule_complexity_score(rule: Dict[str, Any]) -> int:
    """
    Heuristic complexity score for a rule.
    Larger values imply higher reasoning/deduction burden.
    """
    base = 0
    direction = rule.get("direction", "right")
    if direction == "left":
        base += 2
    init = int(rule.get("initial_offset", 0))
    if init != 0:
        base += 2

    t = rule.get("type", "fixed")
    if t == "fixed":
        period = int(rule["period"])
        inc = int(rule["increment"])
        base += 4
        if period not in (1, 2):
            base += 2
        if inc not in (1, 13):
            base += 2
    elif t == "cycle":
        plist = [int(x) for x in rule["period_list"]]
        ilist = [int(x) for x in rule["increment_list"]]
        base += 6 + len(plist)
        base += len(set(plist)) + len(set(ilist))
    else:
        inc = int(rule["increment"])
        tsize = len(set(rule["trigger_set"]))
        base += 6 + max(0, (tsize - 3))
        if inc not in (1, 13):
            base += 2
    return base

def suggest_len(rule: Dict[str, Any]) -> int:
    """
    Suggest a length that likely ensures at least 2 rotations given the rule type.
    Adds randomness for diversity while respecting a safe minimum.
    """
    base_min = 16
    base_max = 24
    t = rule.get("type", "fixed")
    min_len = base_min
    if t == "fixed":
        period = max(1, int(rule["period"]))
        min_len = max(base_min, 2 * period)
    elif t == "cycle":
        plist = [max(1, int(x)) for x in rule["period_list"]]
        if len(plist) >= 2:
            min_len = max(base_min, plist[0] + plist[1])
        else:
            min_len = max(base_min, 2 * plist[0])
    else:
        tsize = max(1, len(set(rule["trigger_set"])))
        est_needed = (3 * 26 + tsize - 1) // tsize
        min_len = max(base_min, est_needed)
    hi = max(min_len + 8, base_max)
    return rand_int(min_len, hi)

def gen_plaintext_for_rule(n: int, outer_disk: str, rule: Dict[str, Any]) -> str:
    """
    Generate plaintext tailored for rule:
    - For trigger rules, ensure at least a few characters from trigger_set appear.
    - Otherwise, generate uniformly from the given outer_disk alphabet.
    """
    if not isinstance(outer_disk, str) or len(outer_disk) != 26:
        raise ValueError("outer_disk must be a 26-character string")
    t = rule.get("type", "fixed")
    if t != "trigger":
        return "".join(random.choice(outer_disk) for _ in range(n))
    trigger_set = list(set(rule["trigger_set"]))
    if not trigger_set:
        return "".join(random.choice(outer_disk) for _ in range(n))
    tsize = len(trigger_set)
    k_target = max(3, min(n // 2, (n * tsize + 12) // 13))
    k_target = min(k_target, n)
    res: List[str] = []
    for _ in range(k_target):
        res.append(random.choice(trigger_set))
    for _ in range(n - k_target):
        res.append(random.choice(outer_disk))
    random.shuffle(res)
    return "".join(res)

def verify_instance(rule1: Dict[str, Any],
                    rule2: Dict[str, Any],
                    outer_disk: str,
                    inner_disk: str,
                    plaintext1: str,
                    plaintext2: str,
                    ciphertext2: str) -> bool:
    """
    Verify that the generated instance is uniquely solvable, non-trivial, and consistent.
    """
    try:
        _validate_disks(outer_disk, inner_disk)
    except Exception:
        return False

    if rule1 == rule2:
        return False

    # Q1 checks
    try:
        enc1 = encrypt_general(plaintext1, rule1, outer_disk, inner_disk)
        dec1 = decrypt_general(enc1, rule1, outer_disk, inner_disk)
    except Exception:
        return False
    if dec1 != plaintext1:
        return False

    # Q2 checks
    try:
        exp_c2 = encrypt_general(plaintext2, rule2, outer_disk, inner_disk)
        if exp_c2 != ciphertext2:
            return False
        dec2 = decrypt_general(ciphertext2, rule2, outer_disk, inner_disk)
    except Exception:
        return False
    if dec2 != plaintext2:
        return False

    rot1 = count_rotations(rule1, plaintext1)
    rot2 = count_rotations(rule2, plaintext2)
    if rot1 < 2 or rot2 < 2:
        return False

    dr1 = difference_rate(plaintext1, enc1)
    dr2 = difference_rate(plaintext2, ciphertext2)
    if dr1 < 0.25 or dr2 < 0.25:
        return False

    if len(plaintext1) < 8 or len(plaintext2) < 8:
        return False

    # Q3 checks
    try:
        enc12 = encrypt_general(enc1, rule2, outer_disk, inner_disk)
        back = decrypt_general(decrypt_general(enc12, rule2, outer_disk, inner_disk), rule1, outer_disk, inner_disk)
    except Exception:
        return False
    if back != plaintext1:
        return False
    rot2_on_enc1 = count_rotations(rule2, enc1)
    if rot2_on_enc1 < 2:
        return False
    dr12 = difference_rate(plaintext1, enc12)
    if dr12 < 0.25:
        return False

    return True