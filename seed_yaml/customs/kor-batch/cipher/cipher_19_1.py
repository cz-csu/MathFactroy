# cipher_19_5.py
import random
from typing import List

# ----------------------------
# 基础清洗与随机生成
# ----------------------------
def sanitize_plaintext(s: str) -> str:
    if s is None:
        return ''
    return ''.join(ch for ch in s.upper() if ch.isalnum())

def str_len(s: str) -> int:
    return len(s) if s is not None else 0

def gen_bool() -> bool:
    return random.choice([True, False])

def choose_fill() -> str:
    # 返回 'row' 'col' 'snake_row' 'snake_col'
    return random.choice(['row', 'col', 'snake_row', 'snake_col'])

def fill_text(fill_by: str) -> str:
    if fill_by == 'row':
        return '行优先'
    if fill_by == 'col':
        return '列优先'
    if fill_by == 'snake_row':
        return '行蛇形'
    return '列蛇形'  # 'snake_col'

def order_text(letters_first: bool) -> str:
    return '先字母后数字' if letters_first else '先数字后字母'

def join_chars(chars: List[str]) -> str:
    return ''.join(chars)

def join_with_space(chars: List[str]) -> str:
    return ' '.join(chars)

def all_in_set(text: str, labels: List[str]) -> bool:
    if text is None:
        return False
    labset = set(labels)
    return all(c in labset for c in text)

# ----------------------------
# 标签、数字顺序、关键字
# ----------------------------
def gen_labels() -> List[str]:
    labs = ['A', 'D', 'F', 'G', 'V', 'X']
    random.shuffle(labs)
    return labs

def gen_digit_order() -> List[str]:
    digs = [str(d) for d in range(10)]
    random.shuffle(digs)
    return digs

def gen_square_key() -> str:
    base = [
        'EAGLE ONE', 'ALPHA GRID', 'VECTOR SHIFT', 'NOVA POINT', 'DELTA CODE',
        'FOXTROT BASE', 'OMEGA LINK', 'KAPPA NODE', 'VICTOR FIELD', 'BRAVO LANE',
        'RANGER POST', 'SENTRY HILL', 'ORBIT TRACK', 'STATION NORTH', 'COAST WATCH',
        'QUARTZ RIDGE', 'MATRIX GATE', 'PHOENIX NEST', 'SIERRA PASS', 'TANGO ROUTE',
        'URBAN SECTOR', 'RURAL ZONE', 'PORT AUTHORITY', 'RADAR STATION', 'BEACON SIGNAL',
        'LANDING ZONE', 'EXTRACTION POINT', 'SURGE CAPACITY', 'LOCKDOWN ORDER', 'WAYPOINT NINE',
        'MISSION BRIEF', 'MISSION UPDATE', 'MISSION STATUS', 'FORWARD BASE', 'CLEARANCE CODE',
        'RESTRICTED AREA', 'QUARANTINE ZONE', 'DRONE PATTERN', 'SEARCH PATTERN'
    ]
    s = random.choice(base)
    if random.random() < 0.6:
        s += ' ' + str(random.randint(10, 999))
    return sanitize_plaintext(s)

# ----------------------------
# 明文生成（带长度边界）
# ----------------------------
CANDIDATES = [
    'PATROL SECTOR', 'RENDEZVOUS POINT', 'EVACUATION ZONE', 'SUPPLY DROP AREA',
    'OBSERVATION POINT', 'FORWARD BASE GRID', 'CHECKPOINT ALPHA', 'CHECKPOINT BRAVO',
    'TARGET COORDINATES', 'COMMAND CENTER', 'RECON DRONE FEED', 'SEARCH AND RESCUE',
    'DEFENSE PERIMETER', 'HIGH VALUE ASSET', 'CONTACT LOST', 'HOSTILE SIGHTED',
    'SAFE CORRIDOR', 'MEDICAL STATION', 'ARTILLERY RANGE', 'FOB ECHO', 'FOB DELTA',
    'FOB CHARLIE', 'FOB BRAVO', 'FOB ALPHA', 'LANDING ZONE', 'DROP ZONE', 'STAGING AREA',
    'EXTRACTION POINT', 'SURVEILLANCE GRID', 'COMM RELAY NODE', 'SAT LINK UP',
    'NAVIGATION MARKER', 'WAYPOINT SEVEN', 'WAYPOINT NINE', 'WAYPOINT FIVE',
    'DRONE PATTERN', 'SEARCH PATTERN', 'ALERT STATUS', 'CLEARANCE CODE',
    'ENCRYPT CHANNEL', 'DECRYPT CHANNEL', 'MISSION BRIEF', 'MISSION UPDATE',
    'MISSION STATUS', 'ESCORT ROUTE', 'SENTRY TOWER', 'RADAR STATION', 'BEACON SIGNAL',
    'AIR SUPPORT', 'GROUND SUPPORT', 'FUEL DEPOT', 'AMMO DEPOT', 'SAFE HOUSE',
    'LOCKDOWN ORDER', 'SURGE CAPACITY', 'RESTRICTED AREA', 'QUARANTINE ZONE',
    'CIVILIAN ROUTE', 'BORDER CHECK', 'BRIDGE CONTROL', 'TUNNEL ENTRY', 'TUNNEL EXIT',
    'NORTH GATE', 'SOUTH GATE', 'EAST GATE', 'WEST GATE', 'VANTAGE POINT', 'SCOUT REPORT',
    'COAST WATCH', 'RIDGE WALK', 'VALLEY PASS', 'RIVER CROSSING', 'HARBOR SENTRY',
    'PORT AUTHORITY', 'MOUNTAIN BASE', 'DESERT POST', 'FOREST CAMP', 'URBAN SECTOR',
    'SUBURBAN GRID', 'RURAL FIELD'
]

def gen_plaintext_bounded(min_len: int, max_len: int) -> str:
    tries = 0
    while tries < 200:
        cand = sanitize_plaintext(random.choice(CANDIDATES))
        if min_len <= len(cand) <= max_len:
            return cand
        tries += 1
    length = random.randint(min_len, max_len)
    alphabet = [chr(x) for x in range(ord('A'), ord('Z') + 1)] + [str(d) for d in range(10)]
    return ''.join(random.choice(alphabet) for _ in range(length))

# ----------------------------
# 矩阵构造
# ----------------------------
def _dedup_keep_order(chars: List[str]) -> List[str]:
    seen = set()
    out = []
    for ch in chars:
        if ch not in seen:
            seen.add(ch)
            out.append(ch)
    return out

def gen_square_sequence(square_key: str, letters_first: bool, digit_order: List[str]) -> List[str]:
    key = sanitize_plaintext(square_key)
    letters = [c for c in key if 'A' <= c <= 'Z']
    digits = [c for c in key if c.isdigit()]
    letters = _dedup_keep_order(letters)
    digits = _dedup_keep_order(digits)
    all_letters = [chr(x) for x in range(ord('A'), ord('Z') + 1)]
    all_digits = digit_order[:]
    rest_letters = [c for c in all_letters if c not in letters]
    rest_digits = [c for c in all_digits if c not in digits]
    letters_seq = letters + rest_letters
    digits_seq = digits + rest_digits
    if letters_first:
        seq = letters_seq + digits_seq
    else:
        seq = digits_seq + letters_seq
    return seq

def build_matrix(sequence: List[str], fill_by: str) -> List[List[str]]:
    if len(sequence) != 36:
        raise ValueError('填充序列长度必须为36')
    matrix = [[None for _ in range(6)] for _ in range(6)]
    idx = 0
    if fill_by == 'row':
        for r in range(6):
            for c in range(6):
                matrix[r][c] = sequence[idx]
                idx += 1
    elif fill_by == 'col':
        for c in range(6):
            for r in range(6):
                matrix[r][c] = sequence[idx]
                idx += 1
    elif fill_by == 'snake_row':
        for r in range(6):
            if r % 2 == 0:
                for c in range(6):
                    matrix[r][c] = sequence[idx]
                    idx += 1
            else:
                for c in range(5, -1, -1):
                    matrix[r][c] = sequence[idx]
                    idx += 1
    else:  # 'snake_col'
        for c in range(6):
            if c % 2 == 0:
                for r in range(6):
                    matrix[r][c] = sequence[idx]
                    idx += 1
            else:
                for r in range(5, -1, -1):
                    matrix[r][c] = sequence[idx]
                    idx += 1
    return matrix

# ----------------------------
# 读序模式与加密
# ----------------------------
def gen_readout_mode() -> str:
    # 返回 'CR' 'RC' 'PAIR'
    return random.choice(['CR', 'RC', 'PAIR'])

def readout_text_cn(mode: str) -> str:
    if mode == 'CR':
        return '先所有列标签再所有行标签'
    if mode == 'RC':
        return '先所有行标签再所有列标签'
    return '逐字符输出列标签再行标签'

def adfgvx_encrypt_general(plaintext: str, matrix: List[List[str]], labels: List[str], mode: str) -> str:
    if len(matrix) != 6 or any(len(row) != 6 for row in matrix):
        raise ValueError('矩阵必须为6x6')
    if len(labels) != 6:
        raise ValueError('标签数量必须为6')
    pos = {}
    for r in range(6):
        for c in range(6):
            pos[matrix[r][c]] = (r, c)
    rows_seq = []
    cols_seq = []
    for ch in plaintext:
        if ch not in pos:
            raise ValueError('字符不在矩阵中')
        r, c = pos[ch]
        rows_seq.append(labels[r])
        cols_seq.append(labels[c])
    if mode == 'CR':
        return ''.join(cols_seq) + ''.join(rows_seq)
    if mode == 'RC':
        return ''.join(rows_seq) + ''.join(cols_seq)
    return ''.join([cols_seq[i] + rows_seq[i] for i in range(len(rows_seq))])

def example_answer_general(labels: List[str], mode: str) -> str:
    if len(labels) < 6:
        return ''
    return ''.join(labels[:6] + labels[:2])

# ----------------------------
# 唯一性与稳健性增强
# ----------------------------
def is_cipher_unambiguous(plaintext: str, matrix: List[List[str]], labels: List[str]) -> bool:
    try:
        c_cr = adfgvx_encrypt_general(plaintext, matrix, labels, 'CR')
        c_rc = adfgvx_encrypt_general(plaintext, matrix, labels, 'RC')
        c_p  = adfgvx_encrypt_general(plaintext, matrix, labels, 'PAIR')
    except Exception:
        return False
    return c_cr != c_rc and c_cr != c_p and c_rc != c_p

def gen_plaintext_bounded_unique(min_len: int, max_len: int, matrix: List[List[str]], labels: List[str]) -> str:
    tries = 0
    while tries < 300:
        cand = sanitize_plaintext(random.choice(CANDIDATES))
        if min_len <= len(cand) <= max_len and is_cipher_unambiguous(cand, matrix, labels):
            return cand
        tries += 1
    alphabet = [chr(x) for x in range(ord('A'), ord('Z') + 1)] + [str(d) for d in range(10)]
    tries2 = 0
    while tries2 < 500:
        length = random.randint(min_len, max_len)
        cand = ''.join(random.choice(alphabet) for _ in range(length))
        if is_cipher_unambiguous(cand, matrix, labels):
            return cand
        tries2 += 1
    length = random.randint(min_len, max_len)
    cand = ''.join(random.choice(alphabet) for _ in range(length))
    return cand

def unique_guard(plaintext: str, matrix: List[List[str]], labels: List[str], chosen_mode: str) -> bool:
    if labels is None or len(labels) != 6:
        return False
    if matrix is None or len(matrix) != 6 or any(len(row) != 6 for row in matrix):
        return False
    if not plaintext or any((not ch.isalnum()) for ch in plaintext):
        return False
    if chosen_mode not in ['CR', 'RC', 'PAIR']:
        return False
    if not is_cipher_unambiguous(plaintext, matrix, labels):
        return False
    try:
        cipher = adfgvx_encrypt_general(plaintext, matrix, labels, chosen_mode)
    except Exception:
        return False
    return len(cipher) == 2 * len(plaintext) and all_in_set(cipher, labels)