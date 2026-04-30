# filename: cipher_4_6.py
from typing import List, Tuple
import random

# I/J 合并的 25 字母表
ALPHABET_25 = "ABCDEFGHIKLMNOPQRSTUVWXYZ"  # 无字母 J

def parse_pairs(ciphertext: str) -> List[str]:
    """将密文按两位切分为数字对。长度必须为偶数。"""
    if len(ciphertext) % 2 != 0:
        raise ValueError("Ciphertext length must be even.")
    return [ciphertext[i:i+2] for i in range(0, len(ciphertext), 2)]

def count_pairs(ciphertext: str) -> int:
    """统计两位数字对数量。"""
    return len(parse_pairs(ciphertext))

def generate_keyword() -> str:
    """随机生成 4..8 长度的关键字（I/J 合并字母表），去重后保序。"""
    length = random.randint(4, 8)
    raw = [random.choice(ALPHABET_25) for _ in range(length)]
    seen = set()
    kw_chars = []
    for ch in raw:
        if ch not in seen:
            seen.add(ch)
            kw_chars.append(ch)
    return "".join(kw_chars)

def build_polybius_table(keyword: str) -> str:
    """
    基于关键字构造 Playfair 式 5x5 方阵（I/J 合并）。
    1) 先放入关键字去重序列（保留首次出现次序）
    2) 再按 ALPHABET_25 补齐剩余字母（不含 J）
    返回 25 字母表字符串，行优先。
    """
    seen = set()
    seq = []
    for ch in keyword:
        if ch in ALPHABET_25 and ch not in seen:
            seen.add(ch)
            seq.append(ch)
    for ch in ALPHABET_25:
        if ch not in seen:
            seen.add(ch)
            seq.append(ch)
    return "".join(seq)

def _pos_in_table(table: str, ch: str) -> Tuple[int, int]:
    """
    返回字母在表中的 (row, col)，取值 1..5。
    I/J 合并：若输入为 'J'，视为 'I'。
    """
    if ch == 'J':
        ch = 'I'
    idx = table.find(ch)
    if idx == -1:
        raise ValueError(f"Character {ch} not in table.")
    r = idx // 5 + 1
    c = idx % 5 + 1
    return r, c

def _letter_at(table: str, r: int, c: int) -> str:
    """给定 1..5 的 (r,c)，返回对应字母。"""
    if not (1 <= r <= 5 and 1 <= c <= 5):
        raise ValueError(f"Invalid coordinate ({r},{c}) for 5x5 table.")
    idx = (r - 1) * 5 + (c - 1)
    return table[idx]

def random_marker() -> str:
    """在可识别的分隔符集合中随机选取一个分隔符对。"""
    return random.choice(["66", "77", "88", "99"])

def random_cond_set() -> List[int]:
    """
    随机选取主轴条件集合，决定是否应用次轴位移：
    候选集合：
    - [1,3,5]  奇数
    - [2,4]    偶数
    - [1,2,5]  三元素
    - [2,3]    两元素
    - [3,5]    两元素
    """
    candidates = [
        [1, 3, 5],
        [2, 4],
        [1, 2, 5],
        [2, 3],
        [3, 5],
    ]
    return random.choice(candidates)

def random_edge_cond_set() -> List[int]:
    """
    边界额外触发集合（基于主轴原值 P）：
    候选集合：
    - [1,5]    边缘值
    - [2,3]    中间值
    - [4]      单点
    - [1,2,3]  三元素
    - [3,4,5]  三元素
    """
    candidates = [
        [1, 5],
        [2, 3],
        [4],
        [1, 2, 3],
        [3, 4, 5],
    ]
    return random.choice(candidates)

def format_cond_desc(cond_set: List[int], primary_axis: str, trigger_timing: str) -> str:
    """
    生成主触发条件说明：轴与时机。
    例：行在变换后其值属于 1,3,5
    """
    axis_cn = "行" if primary_axis == "row" else "列"
    timing_cn = "变换后" if trigger_timing == "after" else "变换前"
    return f"{axis_cn}在{timing_cn}其值属于 {','.join(str(x) for x in cond_set)}"

def format_edge_cond_desc(edge_cond_set: List[int]) -> str:
    """生成边界额外触发条件说明：基于主轴原值 P。"""
    return ",".join(str(x) for x in edge_cond_set)

def _shift_mod5(x: int, delta: int) -> int:
    """将 1..5 的数值加 delta 后回到 1..5 范围（模 5）。"""
    return ((x - 1 + delta) % 5) + 1

def _unshift_mod5(x: int, delta: int) -> int:
    """模 5 的逆变换：减 delta 后回到 1..5。"""
    return ((x - 1 - delta) % 5) + 1

def choose_primary_axis() -> str:
    """随机选择主轴 'row' 或 'col'。"""
    return random.choice(["row", "col"])

def choose_trigger_timing() -> str:
    """随机选择触发时机 'before' 或 'after'。"""
    return random.choice(["before", "after"])

def choose_edge_mode() -> str:
    """随机选择边界模式 'head' 或 'tail'。"""
    return random.choice(["head", "tail"])

def edge_mode_label(edge_mode: str) -> str:
    """边界模式中文名。"""
    return "首字母" if edge_mode == "head" else "尾字母"

def get_primary_shift(primary_axis: str, row_shift: int, col_shift: int) -> int:
    """返回主轴所用位移步长。"""
    return row_shift if primary_axis == "row" else col_shift

def get_secondary_shift(primary_axis: str, row_shift: int, col_shift: int) -> int:
    """返回次轴所用位移步长。"""
    return col_shift if primary_axis == "row" else row_shift

def axis_label(primary_axis: str) -> str:
    """主轴中文名。"""
    return "行" if primary_axis == "row" else "列"

def axis_other_label(primary_axis: str) -> str:
    """次轴中文名。"""
    return "列" if primary_axis == "row" else "行"

def generate_chunks(chunk_num: int, table: str) -> List[str]:
    """
    生成若干明文块（全部大写）。为满足 I/J 合并，词库不含 J。
    也可能生成随机字母串以增加多样性。
    """
    word_bank = [
        "SAT", "DATA", "CODE", "SIGNAL", "VECTOR", "MATRIX", "ALPHA", "BETA", "GAMMA",
        "DELTA", "OMEGA", "KAPPA", "EPSILON", "THETA", "LAMBDA", "PHI", "RHO", "SIGMA",
        "TAU", "ZETA", "XI", "MU", "NU", "ETA", "PI", "PSI", "ION", "ATOM", "CORE",
        "FRAME", "BLOCK", "CIPHER", "DECODE", "ENCODE", "LOGIC", "MODEL", "SYSTEM",
        "NETWORK", "REMOTE", "CONTROL", "LEVEL", "POWER", "STATUS", "EVENT", "ERROR",
        "ALERT", "NORMAL", "ACTIVE", "PASSIVE", "SOURCE", "TARGET", "CHECK", "VALID",
        "ROBUST", "SECURE", "SAFE", "NEURAL", "BINARY", "NUMBER", "VECTORIZE", "SCALAR",
    ]
    chunks: List[str] = []
    for _ in range(chunk_num):
        if random.random() < 0.7:
            w = random.choice(word_bank)
        else:
            L = random.randint(3, 8)
            w = "".join(random.choice(ALPHABET_25) for _ in range(L))
        filtered = "".join(ch for ch in w if ch in ALPHABET_25 or ch == 'J')
        chunks.append(filtered)
    return chunks

def encode_message(plaintext_chunks: List[str], table: str,
                   row_shift: int, col_shift: int, marker_pair: str,
                   cond_set: List[int], primary_axis: str, trigger_timing: str,
                   edge_shift: int, edge_cond_set: List[int], edge_mode: str) -> str:
    """
    通用编码：
    - 每字母 -> (r,c)
    - 定义主轴 P 与次轴 S：
      * primary_axis == 'row' -> P=r, S=c
      * primary_axis == 'col' -> P=c, S=r
    - 步骤 1：主轴平移 P' = P + primary_shift (mod 5)
    - 步骤 2：主触发（基于 'before' 使用 P 或 'after' 使用 P'）：
         条件满足则 S' = S + secondary_shift (mod 5)，否则 S' = S
    - 步骤 3：边界额外触发（仅块首或块尾；基于主轴原值 P）：
         若满足 edge_cond_set，则 S'' = S' + edge_shift (mod 5)，否则 S'' = S'
    - 输出最终 (r2,c2) 的两位数字，块间插入 marker_pair
    """
    primary_shift_val = get_primary_shift(primary_axis, row_shift, col_shift)
    secondary_shift_val = get_secondary_shift(primary_axis, row_shift, col_shift)

    parts: List[str] = []
    for i, chunk in enumerate(plaintext_chunks):
        n = len(chunk)
        for j, ch in enumerate(chunk):
            r, c = _pos_in_table(table, ch)
            if primary_axis == "row":
                P, S = r, c
            else:
                P, S = c, r
            # 步骤1：主轴平移
            P_after = _shift_mod5(P, primary_shift_val)
            # 步骤2：主触发条件
            cond_base = P if trigger_timing == "before" else P_after
            if cond_base in cond_set:
                S_after = _shift_mod5(S, secondary_shift_val)
            else:
                S_after = S
            # 步骤3：边界额外触发（首或尾，基于 P）
            is_edge = (edge_mode == "head" and j == 0) or (edge_mode == "tail" and j == n - 1)
            if is_edge and (P in edge_cond_set):
                S_final = _shift_mod5(S_after, edge_shift)
            else:
                S_final = S_after
            if primary_axis == "row":
                r2, c2 = P_after, S_final
            else:
                r2, c2 = S_final, P_after
            parts.append(f"{r2}{c2}")
        if i < len(plaintext_chunks) - 1:
            parts.append(marker_pair)
    return "".join(parts)

def decode_message(ciphertext: str, table: str,
                   row_shift: int, col_shift: int, marker_pair: str,
                   cond_set: List[int], primary_axis: str, trigger_timing: str,
                   edge_shift: int, edge_cond_set: List[int], edge_mode: str) -> str:
    """
    通用解码（逆向）：
    - 扫描两位数对，遇到分隔符切块
    - 已知最终 (rf, cf)
    - 定义主轴最终值 Pf 与次轴最终值 Sf：
      * primary_axis == 'row' -> Pf=rf, Sf=cf
      * primary_axis == 'col' -> Pf=cf, Sf=rf
    - 逆序还原：
      1) 还原主轴原值 P = Pf - primary_shift (mod 5)
      2) 边界额外触发逆向（仅块首或块尾；基于 P）：
         若满足 edge_cond_set 且该位置为边界，则先 S_temp = Sf - edge_shift，否则 S_temp = Sf
      3) 主触发逆向（基于 'before' 使用 P 或 'after' 使用 Pf）：
         若条件成立，则 S = S_temp - secondary_shift，否则 S = S_temp
      4) 恢复原 (r,c)，按表取字母
    - 尾模式需要对块末位回溯修正
    - 输出 [[...], [...]]
    """
    primary_shift_val = get_primary_shift(primary_axis, row_shift, col_shift)
    secondary_shift_val = get_secondary_shift(primary_axis, row_shift, col_shift)

    pairs = parse_pairs(ciphertext)
    chunks_letters: List[str] = []
    cur_letters: List[str] = []
    # 存储末位回溯所需信息
    cur_records: List[Tuple[int, int, int, int]] = []  # (Pf, Sf, P, cond_base)

    def decode_one(Pf: int, Sf: int, is_edge_pos: bool) -> Tuple[str, int, int]:
        # 1) 还原主轴原值
        P = _unshift_mod5(Pf, primary_shift_val)
        cond_base = P if trigger_timing == "before" else Pf
        # 2) 边界额外触发逆向（仅在 is_edge_pos 为 True 且满足 edge 条件）
        if is_edge_pos and (P in edge_cond_set):
            S_temp = _unshift_mod5(Sf, edge_shift)
        else:
            S_temp = Sf
        # 3) 主触发逆向
        if cond_base in cond_set:
            S = _unshift_mod5(S_temp, secondary_shift_val)
        else:
            S = S_temp
        # 4) 恢复原行列
        r_orig, c_orig = (P, S) if primary_axis == "row" else (S, P)
        letter = _letter_at(table, r_orig, c_orig)
        return letter, P, cond_base

    idx = 0
    while idx < len(pairs):
        p = pairs[idx]
        if p == marker_pair:
            # 收束当前块：若为尾模式，需要修正末位
            if cur_letters:
                if edge_mode == "tail":
                    # 回溯修正末位
                    Pf, Sf, P_last, cond_last = cur_records[-1]
                    # 边界逆向
                    if P_last in edge_cond_set:
                        S_temp = _unshift_mod5(Sf, edge_shift)
                    else:
                        S_temp = Sf
                    # 主触发逆向
                    if cond_last in cond_set:
                        S = _unshift_mod5(S_temp, secondary_shift_val)
                    else:
                        S = S_temp
                    r_orig, c_orig = (P_last, S) if primary_axis == "row" else (S, P_last)
                    cur_letters[-1] = _letter_at(table, r_orig, c_orig)
                chunks_letters.append("".join(cur_letters))
                cur_letters = []
                cur_records = []
            idx += 1
            continue

        rf = int(p[0])
        cf = int(p[1])
        Pf, Sf = (rf, cf) if primary_axis == "row" else (cf, rf)

        if edge_mode == "head":
            # 当块首字母：is_edge_pos=True，否则 False
            is_edge_pos = (len(cur_letters) == 0)
            letter, P_val, cond_base = decode_one(Pf, Sf, is_edge_pos)
            cur_letters.append(letter)
            cur_records.append((Pf, Sf, P_val, cond_base))
        else:
            # 尾模式：暂不应用边界逆向，记录以便回溯
            letter, P_val, cond_base = decode_one(Pf, Sf, False)
            cur_letters.append(letter)
            cur_records.append((Pf, Sf, P_val, cond_base))

        idx += 1

    # 处理最后一个块未遇到分隔符的情况
    if cur_letters:
        if edge_mode == "tail":
            Pf, Sf, P_last, cond_last = cur_records[-1]
            if P_last in edge_cond_set:
                S_temp = _unshift_mod5(Sf, edge_shift)
            else:
                S_temp = Sf
            if cond_last in cond_set:
                S = _unshift_mod5(S_temp, secondary_shift_val)
            else:
                S = S_temp
            r_orig, c_orig = (P_last, S) if primary_axis == "row" else (S, P_last)
            cur_letters[-1] = _letter_at(table, r_orig, c_orig)
        chunks_letters.append("".join(cur_letters))

    inner = ", ".join([f"[{s}]" for s in chunks_letters])
    return f"[{inner}]"

def uniqueness_check(ciphertext: str, table: str,
                     row_shift: int, col_shift: int, marker_pair: str,
                     cond_set: List[int], primary_axis: str, trigger_timing: str,
                     edge_shift: int, edge_cond_set: List[int], edge_mode: str) -> bool:
    """
    唯一性与一致性验证：
    1) 解码得到块列表字符串 -> 解析块内容
    2) 将块内容重新编码并与原密文比对
    3) 额外检查：密文包含至少一个分隔符且可解出非空块
    全流程线性扫描，确保高效。
    """
    decoded = decode_message(ciphertext, table, row_shift, col_shift, marker_pair,
                             cond_set, primary_axis, trigger_timing,
                             edge_shift, edge_cond_set, edge_mode)
    # 解析 [[ABC], [DEF]] 为块列表（简单提取中括号内连续大写字母段）
    items: List[str] = []
    buf = ""
    in_bracket = False
    for ch in decoded:
        if ch == '[':
            if in_bracket:
                buf = ""
            in_bracket = True
        elif ch == ']':
            if buf != "":
                items.append(buf)
                buf = ""
            in_bracket = False
        else:
            if in_bracket:
                buf += ch
    if not items:
        return False
    re_ct = encode_message(items, table, row_shift, col_shift, marker_pair,
                           cond_set, primary_axis, trigger_timing,
                           edge_shift, edge_cond_set, edge_mode)
    has_sep = marker_pair in parse_pairs(ciphertext)
    return (ciphertext == re_ct) and has_sep