# file: cipher_6_5.py
from typing import List, Dict, Any, Sequence
import random
import time

# -------------------------
# Core Solitaire operations
# -------------------------
def _move_joker(deck: List[int], joker: int, steps: int) -> None:
    for _ in range(steps):
        i = deck.index(joker)
        if i == len(deck) - 1:
            card = deck.pop(i)
            deck.insert(1, card)
        else:
            deck[i], deck[i + 1] = deck[i + 1], deck[i]

def _triple_cut(deck: List[int]) -> None:
    a = deck.index(53)
    b = deck.index(54)
    first = min(a, b)
    second = max(a, b)
    top = deck[:first]
    middle = deck[first:second + 1]
    bottom = deck[second + 1:]
    deck[:] = bottom + middle + top

def _count_cut(deck: List[int]) -> None:
    bottom = deck[-1]
    cut_val = bottom if bottom < 54 else 53
    if cut_val <= 0:
        return
    top = deck[:cut_val]
    middle = deck[cut_val:-1]
    deck[:] = middle + top + [bottom]

def _output_value(deck: List[int]) -> int:
    top = deck[0]
    count = top if top < 54 else 53
    target = deck[count]
    if target >= 53:
        return -1
    return ((target - 1) % 26) + 1

def _one_full_cycle(deck: List[int]) -> int:
    _move_joker(deck, 53, 1)
    _move_joker(deck, 54, 2)
    _triple_cut(deck)
    _count_cut(deck)
    return _output_value(deck)

def solitaire_keystream(n: int, pre_rounds: int = 0) -> List[int]:
    deck = list(range(1, 55))
    for _ in range(max(0, int(pre_rounds))):
        _ = _one_full_cycle(deck)
    stream: List[int] = []
    while len(stream) < n:
        val = _one_full_cycle(deck)
        if val != -1:
            stream.append(val)
    return stream

# -------------------------
# Mapping and sanitization
# -------------------------
def _sanitize_plaintext(s: str) -> str:
    return ''.join([c for c in s.upper() if 'A' <= c <= 'Z'])

def _letter_to_num(ch: str, letters_map: List[str]) -> int:
    idx = letters_map.index(ch)
    return idx + 1

def _num_to_letter(num: int, letters_map: List[str]) -> str:
    return letters_map[(num - 1) % 26]

# -------------------------
# Encrypt / Decrypt
# -------------------------
def encrypt_with_letters(plaintext: str, letters_map: List[str], pre_rounds: int = 0) -> str:
    pt = _sanitize_plaintext(plaintext)
    if not pt:
        return ''
    ks = solitaire_keystream(len(pt), pre_rounds=pre_rounds)
    out_chars: List[str] = []
    for i, ch in enumerate(pt):
        p = _letter_to_num(ch, letters_map)
        c = ((p + ks[i] - 1) % 26) + 1
        out_chars.append(_num_to_letter(c, letters_map))
    return ''.join(out_chars)

def decrypt_with_letters(ciphertext: str, letters_map: List[str], pre_rounds: int = 0) -> str:
    ct = _sanitize_plaintext(ciphertext)
    if not ct:
        return ''
    ks = solitaire_keystream(len(ct), pre_rounds=pre_rounds)
    out_chars: List[str] = []
    for i, ch in enumerate(ct):
        c = _letter_to_num(ch, letters_map)
        p = ((c - ks[i] - 1) % 26) + 1
        out_chars.append(_num_to_letter(p, letters_map))
    return ''.join(out_chars)

# -------------------------
# Generators for diversity
# -------------------------
def gen_letters_map_perm() -> List[str]:
    letters = [chr(ord('A') + i) for i in range(26)]
    random.shuffle(letters)
    return letters

def gen_letters_map_shift(shift: int) -> List[str]:
    shift = int(shift) % 26
    letters = [chr(ord('A') + i) for i in range(26)]
    return [letters[(i + shift) % 26] for i in range(26)]

WORDS = [
    'alpha','bravo','charlie','delta','echo','foxtrot','golf','hotel','india','juliet',
    'kilo','lima','mike','november','oscar','papa','quebec','romeo','sierra','tango',
    'uniform','victor','whiskey','xray','yankee','zulu','eagle','tiger','lion','wolf',
    'falcon','phoenix','dragon','hydra','pegasus','atlas','zeus','hera','apollo','ares',
    'odin','thor','loki','freya','balder','tyr','ra','isis','osiris','anubis','horus',
    'mars','venus','terra','luna','gaia','neptune','pluto','mercury'
]

def gen_plaintext(len_min: int, len_max: int, mode: str) -> str:
    len_min = max(1, int(len_min))
    len_max = max(len_min, int(len_max))
    if mode == 'words':
        s = ''
        while len(s) < len_min:
            w = random.choice(WORDS)
            s += w
        L = random.randint(len_min, len_max)
        s = _sanitize_plaintext(s)[:L]
        if not s:
            s = 'ALPHA'
        return s
    else:
        L = random.randint(len_min, len_max)
        return ''.join(random.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ') for _ in range(L))

def pick_pt_mode() -> str:
    return random.choice(['random', 'words'])

def pick_map_mode() -> str:
    return random.choice(['perm', 'shift'])

# -------------------------
# Safe helpers for YAML formulas
# -------------------------
def get_len(s: str) -> int:
    return len(_sanitize_plaintext(s))

def join_letters_map(letters_map: List[str], sep: str) -> str:
    return sep.join(letters_map)

def gen_deck_desc() -> str:
    return ', '.join(str(i) for i in range(1, 55))

def get_algo_desc() -> str:
    return (
        '预设大小王A为五十三大小王B为五十四\n'
        '1 移动大小王A编号五十三向下移动一位若位于底部则移至首牌之后的位置\n'
        '2 移动大小王B编号五十四向下移动两次每次一步若位于底部则移至首牌之后的位置\n'
        '3 三重切割将两张大小王及其间的牌作为中段把中段保留在中间并交换其余两段顺序即底部段移到最前顶部段移到最后\n'
        '4 计数切割读取底牌数值若为五十三或五十四则按五十三计从顶端取相应数量的牌插入到倒数第二张牌与底牌之间底牌保持不动\n'
        '5 输出步骤查看顶牌数值若为五十三或五十四则按五十三计数从顶端向下计对应位置的牌若该牌是大小王则本轮不输出重新开始下一轮否则将该牌的数值按公式值先按一到五十四取值再计算一到二十六即用值减一取模二十六后加一得到一到二十六并按给定字母映射得到字母作为本轮输出'
    )

# -------------------------
# Rule pack generation and rendering
# -------------------------
def gen_rule_pack() -> Dict[str, Any]:
    modes = ['reverse_blocks', 'rotate_string', 'pair_swap', 'insert_checksum', 'interleave_halves']
    post_mode = random.choice(modes)
    block_size = random.randint(2, 4)
    rotate_r = random.randint(1, 4)

    if post_mode == 'reverse_blocks':
        rules_desc = f'本题后处理为分组反转分组大小为{block_size}每组内部字符顺序取反最后一组不足也同样处理'
    elif post_mode == 'rotate_string':
        rules_desc = f'本题后处理为整串右移循环位移为{rotate_r}当位移大于长度时按长度取模等价处理右移r位的逆操作为左移r位'
    elif post_mode == 'pair_swap':
        rules_desc = '本题后处理为相邻配对交换从左到右按两两配对对每一对交换顺序若最后一个字符落单则保持不变'
    elif post_mode == 'insert_checksum':
        rules_desc = '本题后处理为在原始密文末尾追加一个校验字符该字符由密钥流各项之和对二十六取模得到若结果为零则取二十六再按字母映射转换为字母并追加'
    else:  # interleave_halves
        rules_desc = '本题后处理为半串交错先将原始密文按向上取半分为左右两段随后按左一右一的交错顺序重排若右段提前用尽则继续输出左段剩余字符'

    return {
        'post_mode': post_mode,
        'block_size': block_size,
        'rotate_r': rotate_r,
        'rules_desc': rules_desc
    }

def get_rule_desc(rule_pack: Dict[str, Any]) -> str:
    return str(rule_pack.get('rules_desc', ''))

def _checksum_letter_by_stream_sum(n: int, pre_rounds: int, letters_map: List[str]) -> str:
    ks = solitaire_keystream(n, pre_rounds=pre_rounds)
    s = sum(ks) % 26
    s = 26 if s == 0 else s
    return _num_to_letter(s, letters_map)

def apply_postprocess(text: str, rule_pack: Dict[str, Any], letters_map: List[str], pre_rounds: int) -> str:
    mode = rule_pack.get('post_mode')
    if mode == 'reverse_blocks':
        b = int(rule_pack.get('block_size', 2))
        out = []
        for i in range(0, len(text), b):
            block = text[i:i+b]
            out.append(block[::-1])
        return ''.join(out)
    if mode == 'rotate_string':
        if len(text) == 0:
            return text
        r = int(rule_pack.get('rotate_r', 1)) % len(text)
        if r == 0:
            return text
        return text[-r:] + text[:-r]
    if mode == 'pair_swap':
        chars = list(text)
        for i in range(0, len(chars) - 1, 2):
            chars[i], chars[i+1] = chars[i+1], chars[i]
        return ''.join(chars)
    if mode == 'insert_checksum':
        ck = _checksum_letter_by_stream_sum(len(text), pre_rounds, letters_map)
        return text + ck
    if mode == 'interleave_halves':
        n = len(text)
        L = (n + 1) // 2
        left = text[:L]
        right = text[L:]
        out = []
        for i in range(L):
            out.append(left[i])
            if i < len(right):
                out.append(right[i])
        return ''.join(out)
    return text

def invert_postprocess(text: str, rule_pack: Dict[str, Any], letters_map: List[str], pre_rounds: int) -> str:
    mode = rule_pack.get('post_mode')
    if mode == 'reverse_blocks':
        b = int(rule_pack.get('block_size', 2))
        out = []
        for i in range(0, len(text), b):
            block = text[i:i+b]
            out.append(block[::-1])
        return ''.join(out)
    if mode == 'rotate_string':
        if len(text) == 0:
            return text
        r = int(rule_pack.get('rotate_r', 1)) % len(text)
        if r == 0:
            return text
        return text[r:] + text[:r]
    if mode == 'pair_swap':
        chars = list(text)
        for i in range(0, len(chars) - 1, 2):
            chars[i], chars[i+1] = chars[i+1], chars[i]
        return ''.join(chars)
    if mode == 'insert_checksum':
        if len(text) == 0:
            return text
        return text[:-1]
    if mode == 'interleave_halves':
        left = []
        right = []
        for idx, ch in enumerate(text):
            if idx % 2 == 0:
                left.append(ch)
            else:
                right.append(ch)
        return ''.join(left) + ''.join(right)
    return text

# -------------------------
# Required wrappers and validators
# -------------------------
def encrypt_raw(plaintext: str, letters_map: List[str], pre_rounds: int) -> str:
    return encrypt_with_letters(plaintext, letters_map, pre_rounds=pre_rounds)

def generate_keystream(n: int, pre_rounds: int) -> List[int]:
    return solitaire_keystream(n, pre_rounds=pre_rounds)

# Backward compatibility (not used by YAML anymore but harmless to keep)
def function_1(plaintext: str, letters_map: List[str], pre_rounds: int) -> str:
    return encrypt_raw(plaintext, letters_map, pre_rounds)

def function_2(n: int, pre_rounds: int) -> List[int]:
    return generate_keystream(n, pre_rounds)

def cipher_with_post(plaintext: str, letters_map: List[str], pre_rounds: int, rule_pack: Dict[str, Any]) -> str:
    raw = encrypt_with_letters(plaintext, letters_map, pre_rounds=pre_rounds)
    return apply_postprocess(raw, rule_pack, letters_map, pre_rounds)

def validate_answer(ans: str, plaintext: str, letters_map: List[str], pre_rounds: int) -> bool:
    if not isinstance(ans, str) or len(ans) == 0:
        return False
    dec = decrypt_with_letters(ans, letters_map, pre_rounds=pre_rounds)
    return dec == _sanitize_plaintext(plaintext)

def validate_answer_post(ans: str, plaintext: str, letters_map: List[str], pre_rounds: int, rule_pack: Dict[str, Any]) -> bool:
    if not isinstance(ans, str) or len(ans) == 0:
        return False
    raw = invert_postprocess(ans, rule_pack, letters_map, pre_rounds)
    dec = decrypt_with_letters(raw, letters_map, pre_rounds=pre_rounds)
    mode = rule_pack.get('post_mode')
    if mode == 'insert_checksum':
        if len(ans) == 0:
            return False
        expected_ck = _checksum_letter_by_stream_sum(len(raw), pre_rounds, letters_map)
        if ans[-1] != expected_ck:
            return False
    return dec == _sanitize_plaintext(plaintext)

def validate_keystream(ans: Sequence[int], n: int, pre_rounds: int) -> bool:
    if not isinstance(ans, (list, tuple)):
        return False
    if not all(isinstance(x, int) for x in ans):
        return False
    return list(ans) == solitaire_keystream(n, pre_rounds=pre_rounds)

# -------------------------
# Uniqueness and efficiency guard
# -------------------------
def ensure_unique_pipeline(plaintext: str,
                           letters_map: List[str],
                           pre_rounds: int,
                           rule_pack: Dict[str, Any],
                           timeout_ms: int = 5000) -> bool:
    start = time.time()
    try:
        pt = _sanitize_plaintext(plaintext)
        raw = encrypt_with_letters(pt, letters_map, pre_rounds=pre_rounds)
        final = apply_postprocess(raw, rule_pack, letters_map, pre_rounds)
        inv = invert_postprocess(final, rule_pack, letters_map, pre_rounds)
        if inv != raw:
            return False
        dec = decrypt_with_letters(raw, letters_map, pre_rounds=pre_rounds)
        if dec != pt:
            return False
        # Q1/Q2/Q3 recompute
        q1 = cipher_with_post(pt, letters_map, pre_rounds, rule_pack)
        q2 = encrypt_raw(pt, letters_map, pre_rounds)
        q3 = generate_keystream(len(pt), pre_rounds)
        if q1 != final or q2 != raw or q3 != solitaire_keystream(len(pt), pre_rounds=pre_rounds):
            return False
        # insert_checksum sanity
        if rule_pack.get('post_mode') == 'insert_checksum':
            if len(final) == 0:
                return False
            if final[-1] != _checksum_letter_by_stream_sum(len(raw), pre_rounds, letters_map):
                return False
        elapsed_ms = (time.time() - start) * 1000.0
        if elapsed_ms > timeout_ms:
            return False
        return True
    except Exception:
        return False