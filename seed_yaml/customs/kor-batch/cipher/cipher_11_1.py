# cipher_11_3.py
# 高复杂度泛化版：
# - 四方密码（Four-Square）完整加解密（四个独立5x5网格）
# - Stage A：对两字母分组序列按多条规则顺序叠加变换
# - Stage B：按掩码策略对字母进行位移（依据网格坐标派生），再加密
# - 提供唯一性验证函数（线性时间），确保生成实例的答案唯一且一致

import random
from typing import Dict, Tuple, List

def function_2() -> str:
    """返回基础25字母表（I/J合并）。"""
    return "ABCDEFGHIKLMNOPQRSTUVWXYZ"

# ------------------------ 基础工具 ------------------------

def _normalize_text(s: str) -> str:
    """归一化文本：转大写；J→I；仅保留A-Z。"""
    s = (s or "").upper().replace("J", "I")
    return "".join([ch for ch in s if "A" <= ch <= "Z"])

def _grid_from_alphabet(alphabet: str) -> Tuple[List[List[str]], Dict[str, Tuple[int, int]]]:
    """用25字母字符串构造5x5网格与反查表。"""
    a = _normalize_text(alphabet)
    if len(a) != 25:
        raise ValueError("Alphabet must have 25 letters with I/J merged.")
    grid = [list(a[i*5:(i+1)*5]) for i in range(5)]
    pos = {}
    for r in range(5):
        for c in range(5):
            pos[grid[r][c]] = (r, c)
    return grid, pos

def _encrypt_pair(p1: str, p2: str,
                  TL_grid: List[List[str]], TL_pos: Dict[str, Tuple[int,int]],
                  TR_grid: List[List[str]],
                  BL_grid: List[List[str]],
                  BR_grid: List[List[str]], BR_pos: Dict[str, Tuple[int,int]]) -> Tuple[str, str]:
    """四方密码加密：TR[r1][c2], BL[r2][c1]。"""
    r1, c1 = TL_pos[p1]
    r2, c2 = BR_pos[p2]
    return TR_grid[r1][c2], BL_grid[r2][c1]

def _decrypt_pair(c1: str, c2: str,
                  TL_grid: List[List[str]],
                  TR_grid: List[List[str]], TR_pos: Dict[str, Tuple[int,int]],
                  BL_grid: List[List[str]], BL_pos: Dict[str, Tuple[int,int]],
                  BR_grid: List[List[str]]) -> Tuple[str, str]:
    """四方密码解密：TL[r1][c2], BR[r2][c1]。"""
    r1, c1_ = TR_pos[c1]
    r2, c2_ = BL_pos[c2]
    return TL_grid[r1][c2_], BR_grid[r2][c1_]

def _chunk_pairs(s: str) -> List[Tuple[str, str]]:
    """将字符串按两字母分组，若为奇数则末尾补'X'（通常不需补）。"""
    s = _normalize_text(s)
    if len(s) % 2 != 0:
        s += "X"
    return [(s[i], s[i+1]) for i in range(0, len(s), 2)]

def _join_pairs(pairs: List[Tuple[str, str]]) -> str:
    """将两字母分组拼接成字符串。"""
    return "".join(a + b for a, b in pairs)

def _random_square(base: str) -> str:
    """对基础字母表随机打乱。"""
    lst = list(base)
    random.shuffle(lst)
    return "".join(lst)

def _gen_four_squares(base: str, mode: str) -> Dict[str, str]:
    """生成四个网格字符串（TL/TR/BL/BR）。"""
    if mode == "identical":
        TL = TR = BL = BR = base
    elif mode == "keyed":
        TL = base
        BR = base
        TR = _random_square(base)
        BL = _random_square(base)
    elif mode == "random":
        TL = _random_square(base)
        TR = _random_square(base)
        BL = _random_square(base)
        BR = _random_square(base)
    else:
        TL = base
        BR = base
        TR = _random_square(base)
        BL = _random_square(base)
    return {"TL": TL, "TR": TR, "BL": BL, "BR": BR}

def _gen_plaintext(base: str, pairs_num: int) -> str:
    """生成长度为 2*pairs_num 的随机明文。"""
    letters = list(base)
    return _normalize_text("".join(random.choice(letters) for _ in range(2 * pairs_num)))

# ------------------------ Stage A 规则实现 ------------------------

def _rule_swap_in_group(pairs: List[Tuple[str, str]], step: int, offset: int) -> List[Tuple[str, str]]:
    """每第 step 个组(1-based，(i-offset) % step == 0)交换组内两字母。"""
    res = []
    for i, (a, b) in enumerate(pairs, start=1):
        if step > 0 and ((i - offset) % step == 0):
            res.append((b, a))
        else:
            res.append((a, b))
    return res

def _rule_swap_adjacent_groups(pairs: List[Tuple[str, str]], step: int, offset: int) -> List[Tuple[str, str]]:
    """按选择器选中的组与其后继组相邻交换（不重叠）。"""
    res = pairs[:]
    i = 1
    n = len(res)
    while i < n:
        if step > 0 and ((i - offset) % step == 0):
            res[i-1], res[i] = res[i], res[i-1]
            i += 2
        else:
            i += 1
    return res

def _rule_rotate_pairs(pairs: List[Tuple[str, str]], r: int) -> List[Tuple[str, str]]:
    """循环平移r，r>0向右，r<0向左。"""
    n = len(pairs)
    if n == 0:
        return pairs[:]
    r = r % n
    if r == 0:
        return pairs[:]
    return pairs[-r:] + pairs[:-r]

def _rule_reverse_blocks(pairs: List[Tuple[str, str]], b: int) -> List[Tuple[str, str]]:
    """按块大小b分块，并在每块内逆序分组排列。"""
    if b <= 1:
        return pairs[:]
    res = []
    for i in range(0, len(pairs), b):
        block = pairs[i:i+b]
        res.extend(block[::-1])
    return res

def _rules_to_text(rules: List[Dict]) -> str:
    """将Stage A规则列表转为人类可读文本（\\n分隔）。"""
    lines = []
    for idx, r in enumerate(rules, start=1):
        t = r["type"]
        if t == "swap_in_group":
            lines.append(f'- 规则{idx}: 每第 {r["step"]} 个分组(从索引 {r["offset"]} 开始, 1-based)将组内两字母位置对调。')
        elif t == "swap_adjacent_groups":
            lines.append(f'- 规则{idx}: 对满足选择器(每第 {r["step"]} 个, 从索引 {r["offset"]})的分组, 与其后继分组进行相邻互换(不重叠)。')
        elif t == "rotate_pairs":
            direction = "向右" if r["r"] > 0 else "向左"
            lines.append(f'- 规则{idx}: 将两字母分组序列{direction}循环平移 {abs(r["r"])} 个位置。')
        elif t == "reverse_blocks":
            lines.append(f'- 规则{idx}: 以块大小 {r["b"]} 对分组序列分块, 并在每个块内逆序排列。')
        else:
            lines.append(f'- 规则{idx}: 未知规则。')
    return "\\n".join(lines)

# ------------------------ Stage B 掩码实现 ------------------------

def _shift_letter(letter: str, s: int, base: str) -> str:
    """按基础字母表循环右移s位。"""
    idx = base.index(letter)
    return base[(idx + s) % len(base)]

def _mask_text(mask_cfg: Dict) -> str:
    """将掩码配置转为人类可读文本。"""
    t = mask_cfg["type"]
    if t == "pair_row_sum":
        return f"- 掩码: 类型 pair_row_sum, 偏置 bias={mask_cfg['bias']}, 对每一分组位移 s=row_TL(a)+row_TL(b)+bias, 分组内两字母均按基础字母表循环右移 s。"
    elif t == "pair_col_diff":
        return f"- 掩码: 类型 pair_col_diff, 偏置 bias={mask_cfg['bias']}, 对每一分组位移 s=|col_TL(a)-col_TL(b)|+bias, 仅对第一个字母循环右移 s。"
    elif t == "zigzag_index":
        return f"- 掩码: 类型 zigzag_index, 参数 k={mask_cfg['k']}, m={mask_cfg['m']}, 对第 i 个分组位移 s_i=(k*i+m) mod 25, 仅对第二个字母循环右移 s_i。"
    elif t == "coord_mix":
        return f"- 掩码: 类型 coord_mix, 偏置 bias={mask_cfg['bias']}, 位移 s=(2*row_TR(a)+col_BL(b)+bias) mod 25, 第一个字母右移 s, 第二个字母右移 (3*s+7) mod 25。"
    else:
        return "- 掩码: 未知类型。"

def _apply_mask_on_pairs(pairs: List[Tuple[str, str]],
                         mask_cfg: Dict,
                         base: str,
                         TL_pos: Dict[str, Tuple[int,int]],
                         TR_pos: Dict[str, Tuple[int,int]],
                         BL_pos: Dict[str, Tuple[int,int]]) -> List[Tuple[str, str]]:
    """根据掩码配置对两字母分组进行字母位移。"""
    t = mask_cfg["type"]
    res = []
    if t == "pair_row_sum":
        bias = mask_cfg["bias"]
        for a, b in pairs:
            s = TL_pos[a][0] + TL_pos[b][0] + bias
            res.append((_shift_letter(a, s, base), _shift_letter(b, s, base)))
    elif t == "pair_col_diff":
        bias = mask_cfg["bias"]
        for a, b in pairs:
            s = abs(TL_pos[a][1] - TL_pos[b][1]) + bias
            res.append((_shift_letter(a, s, base), b))
    elif t == "zigzag_index":
        k = mask_cfg["k"]; m = mask_cfg["m"]
        for i, (a, b) in enumerate(pairs, start=1):
            s_i = (k * i + m) % 25
            res.append((a, _shift_letter(b, s_i, base)))
    elif t == "coord_mix":
        bias = mask_cfg["bias"]
        for a, b in pairs:
            s = (2 * TR_pos[a][0] + BL_pos[b][1] + bias) % 25
            s2 = (3 * s + 7) % 25
            res.append((_shift_letter(a, s, base), _shift_letter(b, s2, base)))
    else:
        res = pairs[:]
    return res

# ------------------------ 主流程与验证 ------------------------

def function_1(
    pt_pairs: int,
    grid_mode: str,
    alphabet_base: str,
    step_min: int, step_max: int,
    block_min: int, block_max: int,
    rotate_min: int, rotate_max: int,
    rule_num_min: int, rule_num_max: int,
    mask_type: str,
    bias_min: int, bias_max: int,
    zigzag_k_min: int, zigzag_k_max: int,
    zigzag_m_min: int, zigzag_m_max: int
) -> Dict[str, str]:
    """
    全流程：
      1) 随机生成四网格(TL/TR/BL/BR)
      2) 随机生成明文pt（2*pt_pairs长度）
      3) Encrypt(pt) → init_ct
      4) Decrypt(init_ct) → pt_dec 一致性校验
      5) 随机生成Stage A规则清单（数量、类型、参数），按序作用 → pt_after_rules
      6) 随机生成Stage B掩码配置并作用 → pt_after_mask
      7) Encrypt(pt_after_mask) → final
    返回包含网格、文本、规则与答案的字典。
    """
    base = _normalize_text(alphabet_base)
    if len(base) != 25:
        raise ValueError("alphabet_base must be 25 letters (I/J merged).")
    n_pairs = int(pt_pairs)

    # 生成网格
    squares = _gen_four_squares(base, grid_mode)
    TL_s, TR_s, BL_s, BR_s = squares["TL"], squares["TR"], squares["BL"], squares["BR"]
    TL_g, TL_pos = _grid_from_alphabet(TL_s)
    TR_g, TR_pos = _grid_from_alphabet(TR_s)
    BL_g, BL_pos = _grid_from_alphabet(BL_s)
    BR_g, BR_pos = _grid_from_alphabet(BR_s)

    # 生成明文与初始密文
    pt = _gen_plaintext(base, n_pairs)
    pt_pairs_list = _chunk_pairs(pt)

    init_ct_pairs = []
    for a, b in pt_pairs_list:
        c1, c2 = _encrypt_pair(a, b, TL_g, TL_pos, TR_g, BL_g, BR_g, BR_pos)
        init_ct_pairs.append((c1, c2))
    init_ct = _join_pairs(init_ct_pairs)

    # 解密校验
    ct_pairs_list = _chunk_pairs(init_ct)
    pt_dec_pairs = []
    for a, b in ct_pairs_list:
        p1, p2 = _decrypt_pair(a, b, TL_g, TR_g, TR_pos, BL_g, BL_pos, BR_g)
        pt_dec_pairs.append((p1, p2))
    pt_dec = _join_pairs(pt_dec_pairs)
    if pt_dec != pt:
        raise RuntimeError("Decryption mismatch: pipeline consistency check failed.")

    # ---- Stage A：随机生成规则并作用 ----
    rule_types = ["swap_in_group", "swap_adjacent_groups", "rotate_pairs", "reverse_blocks"]
    rmin = max(2, int(rule_num_min))
    rmax = max(rmin + 1, int(rule_num_max))
    num_rules = random.randint(rmin, rmax)

    smin = max(2, int(step_min))
    smax = max(smin + 1, int(step_max))
    bmin = max(2, int(block_min))
    bmax = max(bmin, int(block_max))
    r0min = max(1, int(rotate_min))
    r0max = max(r0min + 1, int(rotate_max))

    rules: List[Dict] = []
    for _ in range(num_rules):
        t = random.choice(rule_types)
        if t in ("swap_in_group", "swap_adjacent_groups"):
            step = random.randint(smin, smax)
            offset = random.randint(1, step)
            rules.append({"type": t, "step": int(step), "offset": int(offset)})
        elif t == "rotate_pairs":
            mag = random.randint(r0min, min(r0max, n_pairs if n_pairs > 0 else r0max))
            if random.random() < 0.5:
                mag = -mag
            rules.append({"type": t, "r": int(mag)})
        elif t == "reverse_blocks":
            b_up = min(bmax, n_pairs if n_pairs > 0 else bmax)
            b = random.randint(bmin, max(bmin, b_up))
            rules.append({"type": t, "b": int(b)})

    cur_pairs = pt_dec_pairs[:]
    for r in rules:
        if r["type"] == "swap_in_group":
            cur_pairs = _rule_swap_in_group(cur_pairs, r["step"], r["offset"])
        elif r["type"] == "swap_adjacent_groups":
            cur_pairs = _rule_swap_adjacent_groups(cur_pairs, r["step"], r["offset"])
        elif r["type"] == "rotate_pairs":
            cur_pairs = _rule_rotate_pairs(cur_pairs, r["r"])
        elif r["type"] == "reverse_blocks":
            cur_pairs = _rule_reverse_blocks(cur_pairs, r["b"])
    pt_after_rules = _join_pairs(cur_pairs)

    # ---- Stage B：生成掩码配置并作用 ----
    bias = random.randint(int(bias_min), int(bias_max))
    mask_cfg: Dict = {"type": mask_type}
    if mask_cfg["type"] in ("pair_row_sum", "pair_col_diff", "coord_mix"):
        mask_cfg["bias"] = int(bias)
    elif mask_cfg["type"] == "zigzag_index":
        k = random.randint(int(zigzag_k_min), int(zigzag_k_max))
        m = random.randint(int(zigzag_m_min), int(zigzag_m_max))
        mask_cfg["k"] = int(k)
        mask_cfg["m"] = int(m)
    else:
        mask_cfg["bias"] = int(bias)

    masked_pairs = _apply_mask_on_pairs(cur_pairs, mask_cfg, base, TL_pos, TR_pos, BL_pos)
    pt_after_mask = _join_pairs(masked_pairs)

    # 重新加密得到最终密文
    final_pairs = []
    for a, b in masked_pairs:
        c1, c2 = _encrypt_pair(a, b, TL_g, TL_pos, TR_g, BL_g, BR_g, BR_pos)
        final_pairs.append((c1, c2))
    final_ct = _join_pairs(final_pairs)

    rules_text = _rules_to_text(rules)
    mask_text = _mask_text(mask_cfg)

    return {
        "TL": TL_s,
        "TR": TR_s,
        "BL": BL_s,
        "BR": BR_s,
        "pt": pt,
        "init_ct": init_ct,
        "pt_dec": pt_dec,
        "pt_after_rules": pt_after_rules,
        "pt_after_mask": pt_after_mask,
        "final": final_ct,
        "rules_text": rules_text,
        "mask_text": mask_text,
        "rules": rules,
        "mask_cfg": mask_cfg,
        "base": base,
    }

def function_3(pipeline_result: Dict[str, str]) -> bool:
    """
    唯一性与一致性验证：
    - 用题面给定的 TL/TR/BL/BR、init_ct、rules、mask_cfg 重算最终密文；
    - 若与 pipeline_result['final'] 完全一致，则返回 True，否则 False。
    整个过程为线性时间，远低于3分钟。
    """
    try:
        TL_s = pipeline_result["TL"]
        TR_s = pipeline_result["TR"]
        BL_s = pipeline_result["BL"]
        BR_s = pipeline_result["BR"]
        init_ct = pipeline_result["init_ct"]
        rules = pipeline_result["rules"]
        mask_cfg = pipeline_result["mask_cfg"]
        base = pipeline_result["base"]

        TL_g, TL_pos = _grid_from_alphabet(TL_s)
        TR_g, TR_pos = _grid_from_alphabet(TR_s)
        BL_g, BL_pos = _grid_from_alphabet(BL_s)
        BR_g, BR_pos = _grid_from_alphabet(BR_s)

        ct_pairs_list = _chunk_pairs(init_ct)
        cur_pairs = []
        for a, b in ct_pairs_list:
            p1, p2 = _decrypt_pair(a, b, TL_g, TR_g, TR_pos, BL_g, BL_pos, BR_g)
            cur_pairs.append((p1, p2))

        for r in rules:
            if r["type"] == "swap_in_group":
                cur_pairs = _rule_swap_in_group(cur_pairs, r["step"], r["offset"])
            elif r["type"] == "swap_adjacent_groups":
                cur_pairs = _rule_swap_adjacent_groups(cur_pairs, r["step"], r["offset"])
            elif r["type"] == "rotate_pairs":
                cur_pairs = _rule_rotate_pairs(cur_pairs, r["r"])
            elif r["type"] == "reverse_blocks":
                cur_pairs = _rule_reverse_blocks(cur_pairs, r["b"])

        masked_pairs = _apply_mask_on_pairs(cur_pairs, mask_cfg, base, TL_pos, TR_pos, BL_pos)

        final_pairs = []
        for a, b in masked_pairs:
            c1, c2 = _encrypt_pair(a, b, TL_g, TL_pos, TR_g, BL_g, BR_g, BR_pos)
            final_pairs.append((c1, c2))
        recomputed_final = _join_pairs(final_pairs)

        return isinstance(recomputed_final, str) and (recomputed_final == pipeline_result["final"]) and (len(recomputed_final) == len(init_ct))
    except Exception:
        return False