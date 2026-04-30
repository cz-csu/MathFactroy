# filename: cipher_13_7.py
import random
import string
from typing import List, Dict, Any, Tuple

# -----------------------
# 基础随机与映射
# -----------------------
def pick_case_mode() -> str:
    """选择基础文本大小写模式：'upper' | 'lower' | 'mixed'"""
    return random.choice(['upper', 'lower', 'mixed'])

def pick_rule_count() -> int:
    """选择诱饵规则条数：扩大随机范围以提升多样性"""
    return random.choice([3, 4, 5])

def pick_stage_count() -> int:
    """选择凯撒移位段数：扩大随机范围以提升多样性"""
    return random.choice([3, 4, 5])

def pick_stage_split(stage_count: int) -> int:
    """选择阶段切分点，保证两段皆非空，范围[1, stage_count-1]"""
    if not isinstance(stage_count, int) or stage_count < 2:
        raise ValueError('stage_count must be >= 2')
    return random.randint(1, stage_count - 1)

def dir_to_cn(d: str) -> str:
    """方向到中文：R->右移, L->左移"""
    return '右移' if d == 'R' else '左移'

# -----------------------
# 基础文本与诱饵字母
# -----------------------
def gen_base_text(min_len: int = 12, max_len: int = 20, case_mode: str = 'upper') -> str:
    """
    生成基础文本，仅字母，长度在[min_len, max_len]。
    case_mode:
      - 'upper' 全大写
      - 'lower' 全小写
      - 'mixed' 随机大小写
    """
    if not isinstance(min_len, int) or not isinstance(max_len, int):
        raise ValueError('min_len and max_len must be integers')
    if min_len < 1 or max_len < min_len:
        raise ValueError('invalid length range')
    length = random.randint(min_len, max_len)
    out = []
    for _ in range(length):
        ch = random.choice(string.ascii_uppercase)
        if case_mode == 'upper':
            out.append(ch)
        elif case_mode == 'lower':
            out.append(ch.lower())
        elif case_mode == 'mixed':
            out.append(ch.lower() if random.random() < 0.5 else ch)
        else:
            raise ValueError('invalid case_mode')
    return ''.join(out)

def gen_decoy_letter_set(base_text: str, count: int = 2) -> List[str]:
    """
    从未出现在基础文本(不区分大小写)的字母中选出count个不同的大写诱饵字母。
    """
    if count < 1:
        raise ValueError('count must be >= 1')
    base_upper = set(ch.upper() for ch in base_text if ch.isalpha())
    candidates = [ch for ch in string.ascii_uppercase if ch not in base_upper]
    random.shuffle(candidates)
    if len(candidates) < count:
        needed = count - len(candidates)
        for _ in range(needed):
            for ch in string.ascii_uppercase:
                if ch not in base_upper and ch not in candidates:
                    candidates.append(ch)
                    break
    return candidates[:count]

# -----------------------
# 诱饵规则与应用（分层）
# -----------------------
def gen_insert_rules_layered(base_text: str, count: int) -> List[Dict[str, Any]]:
    """
    生成 count 条诱饵插入规则，分两层layer ∈ {1, 2}：
    每条规则包含：
      - layer: 1 或 2
      - kind: 'before' 或 'after'
      - k: 正整数间隔，随机取值[2, 5]
      - decoy: 大写诱饵字母，所有规则的诱饵彼此不同，且不出现在base_text中
    保证两层均至少包含一条规则。
    """
    if not isinstance(count, int) or count < 2:
        raise ValueError('count must be a positive integer >= 2')
    decoys = gen_decoy_letter_set(base_text, count)
    layer1_num = random.randint(1, count - 1)
    layer2_num = count - layer1_num
    layers = [1] * layer1_num + [2] * layer2_num
    random.shuffle(layers)

    rules: List[Dict[str, Any]] = []
    for i in range(count):
        kind = random.choice(['before', 'after'])
        k = random.randint(2, 5)
        rules.append({'layer': layers[i], 'kind': kind, 'k': k, 'decoy': decoys[i]})
    return rules

def get_layer_decoys(rules: List[Dict[str, Any]]) -> Tuple[List[str], List[str]]:
    """提取两层诱饵字母集合（按规则给定的decoy字母，保持去重顺序）"""
    layer1 = []
    layer2 = []
    seen1 = set()
    seen2 = set()
    for r in rules:
        d = r.get('decoy')
        lay = int(r.get('layer'))
        if lay == 1:
            if d not in seen1:
                seen1.add(d)
                layer1.append(d)
        elif lay == 2:
            if d not in seen2:
                seen2.add(d)
                layer2.append(d)
    return layer1, layer2

def decoys_to_cn(layer1: List[str], layer2: List[str]) -> str:
    """两层诱饵字母集合的中文可读描述"""
    def join_letters(lst: List[str]) -> str:
        return "、".join(lst) if lst else "无"
    return f"层1诱饵字母为{join_letters(layer1)}；层2诱饵字母为{join_letters(layer2)}"

def apply_insert_rules(base_text: str, rules: List[Dict[str, Any]]) -> str:
    """
    按规则顺序将诱饵插入到基础文本：
    - 对于每个基础字符，位置为1-based索引 idx
    - 先按顺序检查所有 kind='before' 的规则，满足 idx % k == 0 则依次插入
    - 再写入该基础字符
    - 最后按顺序检查所有 kind='after' 的规则，满足 idx % k == 0 则依次插入
    层信息不影响插入位置，仅影响剔除阶段。
    """
    out = []
    idx = 0
    for ch in base_text:
        idx += 1
        for r in rules:
            if r['kind'] == 'before' and idx % int(r['k']) == 0:
                out.append(r['decoy'])
        out.append(ch)
        for r in rules:
            if r['kind'] == 'after' and idx % int(r['k']) == 0:
                out.append(r['decoy'])
    return ''.join(out)

# -----------------------
# 多段凯撒移位（分两阶段，诱饵透明）
# -----------------------
def gen_dirs_shifts(stage_count: int) -> Dict[str, Any]:
    """
    生成多段凯撒移位参数，确保净移位非零：
    返回 {'dirs': ['R','L',...], 'shifts': [s1, s2, ...]}
    """
    if not isinstance(stage_count, int) or stage_count < 1:
        raise ValueError('stage_count must be a positive integer')
    while True:
        dirs = [random.choice(['R', 'L']) for _ in range(stage_count)]
        shifts = [random.randint(1, 25) for _ in range(stage_count)]
        net = 0
        for d, s in zip(dirs, shifts):
            net += s if d == 'R' else -s
        if net % 26 != 0:
            return {'dirs': dirs, 'shifts': shifts}

def get_stage_dirs(params: Dict[str, Any]) -> List[str]:
    """从 gen_dirs_shifts 返回的字典获取方向列表"""
    return list(params.get('dirs', []))

def get_stage_shifts(params: Dict[str, Any]) -> List[int]:
    """从 gen_dirs_shifts 返回的字典获取位移列表"""
    return list(params.get('shifts', []))

def dirs_to_cn_layered(dirs: List[str], shifts: List[int], split: int) -> str:
    """
    将方向与位移转为中文描述，按阶段拆分：
    阶段一包含split段，阶段二包含剩余段数。
    输出示例：阶段一共2段：依次右移5，左移3；阶段二共2段：依次左移10，右移2
    """
    if len(dirs) != len(shifts) or len(dirs) == 0:
        return "无移位"
    if not (1 <= split < len(dirs)):
        return "无效阶段切分"

    def piece_desc(ds: List[str], ss: List[int]) -> str:
        pieces = [f"{dir_to_cn(d)}{int(s)}" for d, s in zip(ds, ss)]
        if len(pieces) == 0:
            return ""
        if len(pieces) == 1:
            return pieces[0]
        return "依次" + "，".join(pieces)

    part1 = piece_desc(dirs[:split], shifts[:split])
    part2 = piece_desc(dirs[split:], shifts[split:])
    return f"阶段一共{split}段：{part1}；阶段二共{len(dirs) - split}段：{part2}"

def _shift_char(ch: str, shift: int) -> str:
    """对单字符执行凯撒移位，保留大小写，非字母原样返回"""
    s = shift % 26
    if 'A' <= ch <= 'Z':
        base = ord('A')
        pos = ord(ch) - base
        return chr(base + (pos + s) % 26)
    if 'a' <= ch <= 'z':
        base = ord('a')
        pos = ord(ch) - base
        return chr(base + (pos + s) % 26)
    return ch

def _stage_encrypt_skip(text: str, shifts: List[int], dirs: List[str], skip_set: set) -> str:
    """
    多段凯撒移位：对每一段，仅对不在skip_set中的字符执行移位；skip_set中的字符视为透明直接保留
    """
    if len(shifts) != len(dirs):
        raise ValueError('dirs and shifts length mismatch')
    out = text
    for d, s in zip(dirs, shifts):
        step = s if d == 'R' else -s
        buf = []
        for ch in out:
            if ch in skip_set:
                buf.append(ch)
            else:
                buf.append(_shift_char(ch, step))
        out = ''.join(buf)
    return out

# -----------------------
# 管线与验证（分层）
# -----------------------
def strip_then_encrypt_pipeline_layered(plaintext: str,
                                        rules: List[Dict[str, Any]],
                                        shifts: List[int],
                                        dirs: List[str],
                                        split: int) -> str:
    """
    两层剔除与两阶段移位的管线：
    1) 从 plaintext 中剔除层1的诱饵（诱饵均为大写，按字符精确匹配剔除）
    2) 对剩余文本执行阶段一移位（层2诱饵透明，不做移位）
    3) 从结果中剔除层2的诱饵（按字符精确匹配）
    4) 对最终文本执行阶段二移位（此时无诱饵）
    """
    if not (1 <= split < len(shifts) and len(shifts) == len(dirs)):
        raise ValueError('invalid stage split or params length')
    layer1 = [r['decoy'] for r in rules if int(r.get('layer')) == 1]
    layer2 = [r['decoy'] for r in rules if int(r.get('layer')) == 2]
    set1, set2 = set(layer1), set(layer2)

    s1 = ''.join(ch for ch in plaintext if ch not in set1)
    s2 = _stage_encrypt_skip(s1, shifts[:split], dirs[:split], set2)
    s3 = ''.join(ch for ch in s2 if ch not in set2)
    s4 = _stage_encrypt_skip(s3, shifts[split:], dirs[split:], set())
    return s4

def validate_unique_cipher_layered(plaintext: str,
                                   base_text: str,
                                   rules: List[Dict[str, Any]],
                                   shifts: List[int],
                                   dirs: List[str],
                                   split: int) -> bool:
    """
    验证实例合法且答案唯一、非平凡：
    - 规则合法：k为正整数，kind取值正确，layer取值为1或2，decoy为单个大写字母，decoy两两不同
    - 两层规则均非空
    - 诱饵不在基础文本中（大小写不敏感）
    - 应用规则生成的可见文本与给定 plaintext 一致
    - 各层诱饵字母至少在 plaintext 中出现一次；两层皆出现
    - 阶段切分有效，移位参数长度一致且净移位非零
    - 剔除层1后仍有非诱饵字母；剔除层2后文本非空
    - 管线确定性：按管线计算出的密文为一个确定字符串且不与 plaintext 完全相同
    """
    try:
        if not isinstance(base_text, str) or not isinstance(plaintext, str):
            return False
        if not isinstance(rules, list) or len(rules) < 2:
            return False

        decoys = []
        layers = set()
        for r in rules:
            if r.get('kind') not in ('before', 'after'):
                return False
            try:
                k = int(r.get('k'))
            except Exception:
                return False
            if k <= 0:
                return False
            lay = int(r.get('layer'))
            if lay not in (1, 2):
                return False
            layers.add(lay)
            d = r.get('decoy')
            if not isinstance(d, str) or len(d) != 1 or d not in string.ascii_uppercase:
                return False
            decoys.append(d)
        if len(layers) != 2:
            return False
        if len(set(decoys)) != len(decoys):
            return False

        base_upper = set(ch.upper() for ch in base_text if ch.isalpha())
        for d in decoys:
            if d in base_upper:
                return False

        generated = apply_insert_rules(base_text, rules)
        if generated != plaintext:
            return False

        layer1, layer2 = get_layer_decoys(rules)
        if len(layer1) == 0 or len(layer2) == 0:
            return False
        if not any(c in plaintext for c in layer1):
            return False
        if not any(c in plaintext for c in layer2):
            return False

        if not isinstance(shifts, list) or not isinstance(dirs, list):
            return False
        if len(shifts) != len(dirs) or len(shifts) < 2:
            return False
        if not (isinstance(split, int) and 1 <= split < len(shifts)):
            return False

        net = 0
        for d, s in zip(dirs, shifts):
            si = int(s)
            if d not in ('R', 'L'):
                return False
            net += si if d == 'R' else -si
        if net % 26 == 0:
            return False

        set1 = set(layer1)
        set2 = set(layer2)
        s1 = ''.join(ch for ch in plaintext if ch not in set1)
        if not any(ch.isalpha() and ch not in set2 for ch in s1):
            return False
        s2 = ''.join(ch for ch in s1 if ch not in set2)
        if len(s2) == 0:
            return False

        cipher = strip_then_encrypt_pipeline_layered(plaintext, rules, shifts, dirs, split)
        if not isinstance(cipher, str) or len(cipher) == 0:
            return False
        if cipher == plaintext:
            return False

        return True
    except Exception:
        return False

# -----------------------
# 答案格式化
# -----------------------
def format_to_brackets(s: str) -> str:
    """将密文格式化为[[密文]]，确保无多余的大括号或引号"""
    if not isinstance(s, str):
        s = str(s)
    return f"[[{s}]]"