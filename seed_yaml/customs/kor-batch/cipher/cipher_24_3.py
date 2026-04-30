# filename: cipher_24_7.py
import random
import re
from typing import List, Dict, Any

VOWELS = set("AEIOU")
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
PUNCTS = [",", ".", "!", "?", ":"]

def generate_plaintext(length: int, space_pct: int, punct_pct: int) -> str:
    """
    生成原始明文：
    - 先生成给定长度的纯字母串（大写），确保至少含一个元音；
    - 再按给定概率插入空格与标点，形成带空格/标点的明文。
    参数：
      length: 字母长度（不含空格与标点）
      space_pct: 0..100 的整数，表示在每个插入点插入空格的百分比概率
      punct_pct: 0..100 的整数，表示在每个插入点插入标点的百分比概率
    返回：
      可能包含空格与标点的字符串
    """
    if length < 1:
        length = 1
    chars = [random.choice(LETTERS) for _ in range(length)]
    # 确保至少一个元音
    if not any(c in VOWELS for c in chars):
        chars[random.randrange(length)] = random.choice(list(VOWELS))

    base = "".join(chars)
    # 在字符之间随机插入空格/标点
    pieces = []
    for i, ch in enumerate(base):
        pieces.append(ch)
        if i != len(base) - 1:
            r = random.randint(1, 100)
            if r <= space_pct:
                pieces.append(" ")
            else:
                r2 = random.randint(1, 100)
                if r2 <= punct_pct:
                    pieces.append(random.choice(PUNCTS))
    return "".join(pieces)

def preprocess_plaintext(plaintext: str) -> str:
    """
    预处理：移除非字母字符，仅保留A-Z，并转为大写。
    """
    if plaintext is None:
        return ""
    s = re.sub(r"[^A-Za-z]", "", plaintext)
    return s.upper()

def _is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True

def str_len(s: str) -> int:
    return len(s) if s is not None else 0

def check_answer_shape(ans: Any, n: int) -> bool:
    """
    校验答案结构：[[...]] 且内部列表长度与清洗文本长度一致 且元素为1..26的整数
    """
    if not isinstance(ans, list):
        return False
    if len(ans) != 1:
        return False
    inner = ans[0]
    if not isinstance(inner, list):
        return False
    if len(inner) != int(n):
        return False
    for x in inner:
        if not isinstance(x, int):
            return False
        if x < 1 or x > 26:
            return False
    return True

# -------------------------------
# 规则系统：构建、描述、执行
# -------------------------------

def build_rules(cleaned: str, base_k0: int) -> Dict[str, Any]:
    """
    随机构建一组规则与参数，并给出可执行所需的全部信息。
    返回 dict：包含
      - base_k0, D, V
      - k_rule: {type, a, include_vowel_bonus, use_half_v, b}（按模板填充）
      - pos_rule: {type, params...}
      - char_rule: {type, params...}
      - neighbor_rule: {type, params...}
      - transform_rule: {type, params...}
      - k_value: 计算得到的整数
    """
    D = len(set(cleaned)) if cleaned else 0
    V = sum(1 for ch in cleaned if ch in VOWELS) if cleaned else 0

    # 1) k规则模板随机
    k_templates = ["DV_bonus", "2D_bonus", "D_plus_halfV"]
    kt = random.choice(k_templates)
    k_rule: Dict[str, Any] = {"type": kt}

    if kt == "DV_bonus":
        # k = base + 1*D + bonus*V
        include_vowel_bonus = random.choice([True, False])
        k_rule.update({"a": 1, "include_vowel_bonus": include_vowel_bonus, "use_half_v": False, "b": 1 if include_vowel_bonus else 0})
        k_val = int(base_k0) + 1 * D + (V if include_vowel_bonus else 0)
    elif kt == "2D_bonus":
        # k = base + 2*D + bonus*V
        include_vowel_bonus = random.choice([True, False])
        k_rule.update({"a": 2, "include_vowel_bonus": include_vowel_bonus, "use_half_v": False, "b": 1 if include_vowel_bonus else 0})
        k_val = int(base_k0) + 2 * D + (V if include_vowel_bonus else 0)
    else:
        # k = base + 1*D + (V // 2)
        k_rule.update({"a": 1, "include_vowel_bonus": False, "use_half_v": True, "b": 0})
        k_val = int(base_k0) + 1 * D + (V // 2)

    # 2) 位置加成模板随机
    pos_types = ["prime", "even_odd", "mod3"]
    pt = random.choice(pos_types)
    pos_rule: Dict[str, Any] = {"type": pt}
    if pt == "prime":
        p_prime = random.randint(0, 4)
        p_nonprime = random.randint(0, 4)
        pos_rule.update({"p_prime": p_prime, "p_nonprime": p_nonprime})
    elif pt == "even_odd":
        e_bonus = random.randint(0, 4)
        o_bonus = random.randint(0, 4)
        pos_rule.update({"e_bonus": e_bonus, "o_bonus": o_bonus})
    else:
        c0 = random.randint(0, 3)
        c1 = random.randint(0, 3)
        c2 = random.randint(0, 3)
        pos_rule.update({"c0": c0, "c1": c1, "c2": c2})

    # 3) 字符加成模板随机
    char_types = ["none", "vowel_consonant"]
    ct = random.choice(char_types)
    char_rule: Dict[str, Any] = {"type": ct}
    if ct == "vowel_consonant":
        c_vowel = random.randint(0, 3)
        c_cons = random.randint(0, 3)
        char_rule.update({"c_vowel": c_vowel, "c_cons": c_cons})

    # 4) 邻接加成模板随机
    neighbor_types = ["prev_vowel_bonus", "prev_parity_match", "none"]
    nt = random.choice(neighbor_types)
    neighbor_rule: Dict[str, Any] = {"type": nt}
    if nt == "prev_vowel_bonus":
        n_vowel = random.randint(0, 3)
        n_cons = random.randint(0, 3)
        neighbor_rule.update({"n_vowel": n_vowel, "n_cons": n_cons})
    elif nt == "prev_parity_match":
        n_same = random.randint(0, 3)
        n_diff = random.randint(0, 2)
        neighbor_rule.update({"n_same": n_same, "n_diff": n_diff})

    # 5) 序列整体变换模板随机
    transform_types = ["rotate_by_checksum", "block_reverse", "none"]
    tt = random.choice(transform_types)
    transform_rule: Dict[str, Any] = {"type": tt}
    if tt == "block_reverse":
        bsize = random.randint(2, 4)
        transform_rule.update({"block_size": bsize})

    return {
        "base_k0": int(base_k0),
        "D": int(D),
        "V": int(V),
        "k_rule": k_rule,
        "pos_rule": pos_rule,
        "char_rule": char_rule,
        "neighbor_rule": neighbor_rule,
        "transform_rule": transform_rule,
        "k_value": int(k_val),
    }

def get_pack_value(pack: Dict[str, Any], key: str) -> Any:
    return pack.get(key)

def _pos_delta(i: int, pos_rule: Dict[str, Any]) -> int:
    t = pos_rule.get("type")
    if t == "prime":
        return int(pos_rule.get("p_prime", 0)) if _is_prime(i) else int(pos_rule.get("p_nonprime", 0))
    if t == "even_odd":
        return int(pos_rule.get("e_bonus", 0)) if (i % 2 == 0) else int(pos_rule.get("o_bonus", 0))
    if t == "mod3":
        r = i % 3
        if r == 0:
            return int(pos_rule.get("c0", 0))
        if r == 1:
            return int(pos_rule.get("c1", 0))
        return int(pos_rule.get("c2", 0))
    return 0

def _char_delta(ch: str, char_rule: Dict[str, Any]) -> int:
    t = char_rule.get("type")
    if t == "vowel_consonant":
        if ch in VOWELS:
            return int(char_rule.get("c_vowel", 0))
        return int(char_rule.get("c_cons", 0))
    return 0

def _neighbor_delta(i: int, cleaned: str, neighbor_rule: Dict[str, Any]) -> int:
    """
    i 从1计数。i==1时邻接加成为0
    """
    if i <= 1 or not cleaned:
        return 0
    t = neighbor_rule.get("type")
    if t == "prev_vowel_bonus":
        prev_ch = cleaned[i - 2]
        if prev_ch in VOWELS:
            return int(neighbor_rule.get("n_vowel", 0))
        return int(neighbor_rule.get("n_cons", 0))
    if t == "prev_parity_match":
        cur_v = ord(cleaned[i - 1]) - 64
        prev_v = ord(cleaned[i - 2]) - 64
        same = (cur_v % 2) == (prev_v % 2)
        if same:
            return int(neighbor_rule.get("n_same", 0))
        return int(neighbor_rule.get("n_diff", 0))
    return 0

def _apply_transform(seq: List[int], cleaned: str, pack: Dict[str, Any]) -> List[int]:
    tr = pack.get("transform_rule", {}) or {}
    t = tr.get("type")
    if t == "rotate_by_checksum":
        # r = (sum(v) + D + V) % 3
        s = sum((ord(ch) - 64) for ch in cleaned)
        r = (s + int(pack.get("D", 0)) + int(pack.get("V", 0))) % 3
        if r == 0 or len(seq) == 0:
            return list(seq)
        r = r % len(seq)
        # 右移 r 位
        return list(seq[-r:] + seq[:-r])
    if t == "block_reverse":
        b = int(tr.get("block_size", 2))
        if b <= 1:
            return list(seq)
        res = []
        n = len(seq)
        for i in range(0, n, b):
            block = seq[i:i + b]
            res.extend(reversed(block))
        return res
    # none
    return list(seq)

def encrypt_with_pack(cleaned: str, pack: Dict[str, Any]) -> List[List[int]]:
    """
    统一加密流程：
      y0 = v + k + pos + char + nb
      y = ((y0 - 1) % 26) + 1
      然后按 transform_rule 对完整序列进行一次整体变换
    返回 [[y1, y2, ..., yn]]
    """
    k_val = int(pack.get("k_value", 0))
    pos_rule = pack.get("pos_rule", {})
    char_rule = pack.get("char_rule", {})
    neighbor_rule = pack.get("neighbor_rule", {})
    res: List[int] = []
    for i, ch in enumerate(cleaned, start=1):
        v = ord(ch) - 64  # A->1..Z->26
        pos = _pos_delta(i, pos_rule)
        char = _char_delta(ch, char_rule)
        nb = _neighbor_delta(i, cleaned, neighbor_rule)
        y0 = v + k_val + pos + char + nb
        y = ((y0 - 1) % 26) + 1
        res.append(int(y))
    res = _apply_transform(res, cleaned, pack)
    return [res]

def describe_rules(pack: Dict[str, Any]) -> str:
    """
    输出清晰的中文规则说明文本：
    - k 规则及 base 与系数
    - 位置加成规则与参数
    - 字符加成规则与参数
    - 邻接加成规则与参数
    - 序列整体变换规则与参数
    文本不包含英文引号与花括号，便于注入到 YAML desc。
    """
    base_k0 = int(pack.get("base_k0", 0))
    k_rule = pack.get("k_rule", {})
    pos_rule = pack.get("pos_rule", {})
    char_rule = pack.get("char_rule", {})
    neighbor_rule = pack.get("neighbor_rule", {})
    transform_rule = pack.get("transform_rule", {})
    D = int(pack.get("D", 0))
    V = int(pack.get("V", 0))

    # k 规则描述
    kt = k_rule.get("type")
    if kt == "DV_bonus":
        a = int(k_rule.get("a", 1))
        include_vowel_bonus = bool(k_rule.get("include_vowel_bonus", False))
        k_line = f"k 计算 设基础偏移 base 为 {base_k0} 设 D 为不同字母个数 设 V 为元音总数 计算 k 等于 base 加 {a} 乘 D"
        if include_vowel_bonus:
            k_line += " 再加 V"
        else:
            k_line += " 不加 V"
    elif kt == "2D_bonus":
        a = int(k_rule.get("a", 2))
        include_vowel_bonus = bool(k_rule.get("include_vowel_bonus", False))
        k_line = f"k 计算 设基础偏移 base 为 {base_k0} 设 D 为不同字母个数 设 V 为元音总数 计算 k 等于 base 加 {a} 乘 D"
        if include_vowel_bonus:
            k_line += " 再加 V"
        else:
            k_line += " 不加 V"
    else:
        k_line = f"k 计算 设基础偏移 base 为 {base_k0} 设 D 为不同字母个数 设 V 为元音总数 计算 k 等于 base 加 1 乘 D 再加 V 整除 2 的值"

    # 位置加成描述
    pt = pos_rule.get("type")
    if pt == "prime":
        p_prime = int(pos_rule.get("p_prime", 0))
        p_nonprime = int(pos_rule.get("p_nonprime", 0))
        pos_line = f"位置加成 若位置编号为素数则加 {p_prime} 否则加 {p_nonprime}"
    elif pt == "even_odd":
        e_bonus = int(pos_rule.get("e_bonus", 0))
        o_bonus = int(pos_rule.get("o_bonus", 0))
        pos_line = f"位置加成 若位置编号为偶数则加 {e_bonus} 若为奇数则加 {o_bonus}"
    else:
        c0 = int(pos_rule.get("c0", 0))
        c1 = int(pos_rule.get("c1", 0))
        c2 = int(pos_rule.get("c2", 0))
        pos_line = f"位置加成 按编号对 3 取模 若余数为 0 加 {c0} 若余数为 1 加 {c1} 若余数为 2 加 {c2}"

    # 字符加成描述
    ct = char_rule.get("type")
    if ct == "vowel_consonant":
        c_vowel = int(char_rule.get("c_vowel", 0))
        c_cons = int(char_rule.get("c_cons", 0))
        char_line = f"字符加成 若该字母为元音则加 {c_vowel} 否则加 {c_cons} 元音集合为 A E I O U"
    else:
        char_line = "字符加成 不启用"

    # 邻接加成描述
    nt = neighbor_rule.get("type")
    if nt == "prev_vowel_bonus":
        n_vowel = int(neighbor_rule.get("n_vowel", 0))
        n_cons = int(neighbor_rule.get("n_cons", 0))
        neighbor_line = f"邻接加成 若前一位置的字母为元音则加 {n_vowel} 若为辅音则加 {n_cons} 第一位置不加"
    elif nt == "prev_parity_match":
        n_same = int(neighbor_rule.get("n_same", 0))
        n_diff = int(neighbor_rule.get("n_diff", 0))
        neighbor_line = f"邻接加成 若当前位置与前一位置的字母数值奇偶性相同则加 {n_same} 否则加 {n_diff} 第一位置不加"
    else:
        neighbor_line = "邻接加成 不启用"

    # 序列整体变换描述
    tt = transform_rule.get("type")
    if tt == "rotate_by_checksum":
        transform_line = "序列变换 先计算所有原始字母数值求和与 D 与 V 之和对 3 取模得到 r 若 r 等于 0 则不移动 否则将完整结果序列整体向右循环移动 r 位 移出右端的元素从左端依次补回"
    elif tt == "block_reverse":
        b = int(transform_rule.get("block_size", 2))
        transform_line = f"序列变换 按大小为 {b} 的连续分组将序列分段 并在每个分组内将顺序翻转 最后一组长度不足也翻转"
    else:
        transform_line = "序列变换 不启用"

    # 合成文本，使用换行符
    return k_line + "\n" + pos_line + "\n" + char_line + "\n" + neighbor_line + "\n" + transform_line + "\n"

def verify_unique(pack: Dict[str, Any], cleaned: str, ans: Any) -> bool:
    """
    唯一解验证：在直接计算模式下，答案由确定性函数生成。
    该函数重新计算并与提交的答案逐元素比对，以此保证唯一解与正确性。
    """
    try:
        std = encrypt_with_pack(cleaned, pack)
        if not isinstance(ans, list) or len(ans) != 1 or not isinstance(ans[0], list):
            return False
        cand = ans[0]
        std_inner = std[0]
        if len(cand) != len(std_inner):
            return False
        for a, b in zip(cand, std_inner):
            if int(a) != int(b):
                return False
        return True
    except Exception:
        return False

def format_list_nospace(ans: Any) -> str:
    """
    将嵌套列表 [[...]] 格式化为不含空格的字符串，如 [[3,7,20]]
    """
    def _fmt_elem(e: Any) -> str:
        if isinstance(e, list):
            return "[" + ",".join(_fmt_elem(x) for x in e) + "]"
        if isinstance(e, int):
            return str(e)
        # 尝试数字化处理，兼容意外类型
        try:
            return str(int(e))
        except Exception:
            # 退化处理：移除空格
            return str(e).replace(" ", "")
    if not isinstance(ans, list):
        return "[]"
    return "[" + ",".join(_fmt_elem(x) for x in ans) + "]"

# 兼容保留（若后续扩展需要旧接口）
def count_distinct(cleaned: str) -> int:
    return len(set(cleaned)) if cleaned else 0

def count_vowels(cleaned: str) -> int:
    return sum(1 for ch in cleaned if ch in VOWELS) if cleaned else 0

def compute_k(base_k0: int, distinct_cnt: int, vowel_cnt: int, include_vowel_bonus: bool) -> int:
    return int(base_k0) + int(distinct_cnt) + (int(vowel_cnt) if include_vowel_bonus else 0)

def encrypt_to_numbers_adv(cleaned: str, k_value: int, p_prime: int, p_nonprime: int) -> List[List[int]]:
    res: List[int] = []
    for i, ch in enumerate(cleaned, start=1):
        v = ord(ch) - 64
        delta = p_prime if _is_prime(i) else p_nonprime
        y = ((v + int(k_value) + int(delta) - 1) % 26) + 1
        res.append(y)
    return [res]