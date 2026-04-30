# operation_23_0.py
from typing import List, Dict, Any
import random

# ------------------------------
# 工具函数：安全聚合
# ------------------------------
def _sum_int(lst: List[int]) -> int:
    s = 0
    for x in lst:
        s += int(x)
    return s

def _max_int(lst: List[int]) -> int:
    if not lst:
        return 0
    m = int(lst[0])
    for x in lst:
        ix = int(x)
        if ix > m:
            m = ix
    return m

def _min_int(lst: List[int]) -> int:
    if not lst:
        return 0
    m = int(lst[0])
    for x in lst:
        ix = int(x)
        if ix < m:
            m = ix
    return m

# ------------------------------
# 随机生成矩阵与规则包
# ------------------------------
def gen_rule_pack(nrows: int, ncols: int, difficulty_level: int) -> Dict[str, Any]:
    """
    生成包含矩阵 A、B 以及规则的包：
    - A: 正整数矩阵（避免 0**0）
    - B: 非负整数矩阵
    - rules: 元素级运算、修正层与聚合、对角线类型等
    """
    # 基于难度设置取值范围
    if difficulty_level <= 1:
        base_min, base_max = 1, 5
        exp_min, exp_max = 0, 3
    elif difficulty_level == 2:
        base_min, base_max = 1, 6
        exp_min, exp_max = 0, 4
    else:
        base_min, base_max = 1, 7
        exp_min, exp_max = 0, 4

    A: List[List[int]] = []
    B: List[List[int]] = []

    for _ in range(nrows):
        rowA = [random.randint(base_min, base_max) for _ in range(ncols)]
        rowB = [random.randint(exp_min, exp_max) for _ in range(ncols)]
        A.append(rowA)
        B.append(rowB)

    # 随机选择规则
    elementwise_choices = ["pow", "mul", "add"]
    row_mode_choices = ["sum", "sum_sq", "max"]
    col_mode_choices = ["product", "sum", "max"]
    diag_type_choices = ["main", "anti"]

    # 修正相关的规则
    adj_op_choices = ["none", "shift"]
    rkey_rule_choices = ["sumB", "oddA_count", "sumAB"]
    ckey_rule_choices = ["sumB_col", "maxA_col", "sumA_col"]
    mod_k_rule_choices = ["none", "max_rkey_plus1", "sum_ckey_plus1"]

    adj_op = random.choice(adj_op_choices)
    rkey_rule = random.choice(rkey_rule_choices)
    ckey_rule = random.choice(ckey_rule_choices)
    adj_alpha = random.choice([1, -1])
    mod_k_rule = random.choice(mod_k_rule_choices)
    row_aug = random.choice([True, False])
    col_aug = random.choice([True, False])

    rules = {
        "elementwise_op": random.choice(elementwise_choices),
        "row_mode": random.choice(row_mode_choices),
        "col_mode": random.choice(col_mode_choices),
        "diag_type": random.choice(diag_type_choices),
        "adj_op": adj_op,
        "rkey_rule": rkey_rule,
        "ckey_rule": ckey_rule,
        "adj_alpha": adj_alpha,
        "mod_k_rule": mod_k_rule,
        "row_aug": row_aug,
        "col_aug": col_aug
    }
    return {"A": A, "B": B, "rules": rules}

def get_A(pack: Dict[str, Any]) -> List[List[int]]:
    if not isinstance(pack, dict) or "A" not in pack:
        raise ValueError("Invalid pack for A")
    return pack["A"]

def get_B(pack: Dict[str, Any]) -> List[List[int]]:
    if not isinstance(pack, dict) or "B" not in pack:
        raise ValueError("Invalid pack for B")
    return pack["B"]

def get_rules(pack: Dict[str, Any]) -> Dict[str, Any]:
    if not isinstance(pack, dict) or "rules" not in pack:
        raise ValueError("Invalid pack for rules")
    return pack["rules"]

# ------------------------------
# 元素级运算
# ------------------------------
def elementwise_power(A: List[List[int]], B: List[List[int]]) -> List[List[int]]:
    if len(A) == 0 or len(B) == 0:
        raise ValueError("A and B must be non-empty")
    if len(A) != len(B) or any(len(A[i]) != len(B[i]) for i in range(len(A))):
        raise ValueError("A and B must have the same shape")
    rows = len(A)
    cols = len(A[0])
    C: List[List[int]] = []
    for i in range(rows):
        row: List[int] = []
        for j in range(cols):
            base = int(A[i][j])
            exp = int(B[i][j])
            if exp < 0:
                raise ValueError("Negative exponents are not allowed")
            row.append(pow(base, exp))
        C.append(row)
    return C

def elementwise_apply(A: List[List[int]], B: List[List[int]], op: str) -> List[List[int]]:
    """
    根据 op 执行元素级运算：
    - pow: C[i][j] = A[i][j] ** B[i][j]
    - mul: C[i][j] = A[i][j] * B[i][j]
    - add: C[i][j] = A[i][j] + B[i][j]
    """
    if op == "pow":
        return elementwise_power(A, B)
    if len(A) == 0 or len(B) == 0:
        raise ValueError("A and B must be non-empty")
    if len(A) != len(B) or any(len(A[i]) != len(B[i]) for i in range(len(A))):
        raise ValueError("A and B must have the same shape")
    rows = len(A)
    cols = len(A[0])
    C: List[List[int]] = []
    for i in range(rows):
        row: List[int] = []
        for j in range(cols):
            a = int(A[i][j]); b = int(B[i][j])
            if op == "mul":
                row.append(a * b)
            elif op == "add":
                row.append(a + b)
            else:
                raise ValueError("Unsupported elementwise op")
        C.append(row)
    return C

# ------------------------------
# 行列修正量计算
# ------------------------------
def compute_row_keys(A: List[List[int]], B: List[List[int]], rule: str) -> List[int]:
    """
    rkey_rule:
    - sumB: 该行 B 元素之和
    - oddA_count: 该行 A 中奇数元素的个数
    - sumAB: 该行 A[i][j]+B[i][j] 之和
    """
    rkeys: List[int] = []
    nrows = len(A)
    ncols = len(A[0]) if nrows > 0 else 0
    for i in range(nrows):
        if rule == "sumB":
            rkeys.append(_sum_int([B[i][j] for j in range(ncols)]))
        elif duplication_tuple_to_bool_str_trick_guard(rule, "oddA_count"):
            cnt = 0
            for j in range(ncols):
                if int(A[i][j]) % 2 != 0:
                    cnt += 1
            rkeys.append(cnt)
        elif rule == "sumAB":
            rkeys.append(_sum_int([int(A[i][j]) + int(B[i][j]) for j in range(ncols)]))
        else:
            # 默认降级为 sumB
            rkeys.append(_sum_int([B[i][j] for j in range(ncols)]))
    return rkeys

def compute_col_keys(A: List[List[int]], B: List[List[int]], rule: str) -> List[int]:
    """
    ckey_rule:
    - sumB_col: 该列 B 元素之和
    - maxA_col: 该列 A 元素的最大值
    - sumA_col: 该列 A 元素之和
    """
    ckeys: List[int] = []
    nrows = len(A)
    ncols = len(A[0]) if nrows > 0 else 0
    for j in range(ncols):
        if rule == "sumB_col":
            s = 0
            for i in range(nrows):
                s += int(B[i][j])
            ckeys.append(s)
        elif rule == "maxA_col":
            m = int(A[0][j]) if nrows > 0 else 0
            for i in range(nrows):
                ai = int(A[i][j])
                if ai > m:
                    m = ai
            ckeys.append(m)
        elif rule == "sumA_col":
            s = 0
            for i in range(nrows):
                s += int(A[i][j])
            ckeys.append(s)
        else:
            # 默认降级为 sumB_col
            s = 0
            for i in range(nrows):
                s += int(B[i][j])
            ckeys.append(s)
    return ckeys

def duplication_tuple_to_bool_str_trick_guard(a: str, b: str) -> bool:
    # 仅为保持代码结构清晰，等价于 a == b
    return a == b

def compute_mod_k(rkeys: List[int], ckeys: List[int], rule: str) -> int:
    """
    mod_k_rule:
    - none: 返回 0 表示不取模
    - max_rkey_plus1: 1 + max(rkeys)，若 rkeys 为空或全 0 则返回 0 表示不取模
    - sum_ckey_plus1: 1 + sum(ckeys)，若为 1 则返回 0 表示不取模
    """
    if rule == "none":
        return 0
    if not rkeys and not ckeys:
        return 0
    if rule == "max_rkey_plus1":
        mk = 1 + _max_int(rkeys) if rkeys else 0
        return mk if mk > 1 else 0
    if rule == "sum_ckey_plus1":
        mk = 1 + _sum_int(ckeys) if ckeys else 0
        return mk if mk > 1 else 0
    return 0

# ------------------------------
# 行列聚合与对角线
# ------------------------------
def _row_vals(M: List[List[int]], mode: str) -> List[int]:
    """
    行聚合：
    - sum: 每行元素之和
    - sum_sq: 每行元素平方后求和
    - max: 每行最大值
    """
    out: List[int] = []
    for row in M:
        if mode == "sum":
            out.append(_sum_int([int(x) for x in row]))
        elif mode == "sum_sq":
            out.append(_sum_int([int(x) * int(x) for x in row]))
        elif mode == "max":
            mv = int(row[0])
            for x in row:
                ix = int(x)
                if ix > mv:
                    mv = ix
            out.append(mv)
        else:
            raise ValueError("Unsupported row mode")
    return out

def _col_vals(M: List[List[int]], mode: str) -> List[int]:
    """
    列聚合：
    - product: 每列元素之积
    - sum: 每列元素之和
    - max: 每列最大值
    """
    if len(M) == 0:
        return []
    nrows = len(M); ncols = len(M[0])
    out: List[int] = []
    for j in range(ncols):
        if mode == "product":
            p = 1
            for i in range(nrows):
                p *= int(M[i][j])
            out.append(p)
        elif mode == "sum":
            s = 0
            for i in range(nrows):
                s += int(M[i][j])
            out.append(s)
        elif mode == "max":
            mv = int(M[0][j])
            for i in range(nrows):
                ix = int(M[i][j])
                if ix > mv:
                    mv = ix
            out.append(mv)
        else:
            raise ValueError("Unsupported col mode")
    return out

def _trace(M: List[List[int]], diag_type: str) -> int:
    nrows = len(M)
    ncols = len(M[0]) if nrows > 0 else 0
    k = min(nrows, ncols)
    t = 0
    if diag_type == "main":
        for i in range(k):
            t += int(M[i][i])
    elif diag_type == "anti":
        for i in range(k):
            t += int(M[i][ncols - 1 - i])
    else:
        raise ValueError("Unsupported diag type")
    return t

def _first_max_index(lst: List[int]) -> int:
    if not lst:
        return 0
    mv = int(lst[0]); idx = 0
    for i, v in enumerate(lst):
        iv = int(v)
        if iv > mv:
            mv = iv; idx = i
    return idx

def _first_min_index(lst: List[int]) -> int:
    if not lst:
        return 0
    mv = int(lst[0]); idx = 0
    for i, v in enumerate(lst):
        iv = int(v)
        if iv < mv:
            mv = iv; idx = i
    return idx

# ------------------------------
# 计算答案与格式化
# ------------------------------
def compute_full_answer_generic(A: List[List[int]], B: List[List[int]], rules: Dict[str, Any]) -> Dict[str, Any]:
    """
    计算流程：
    1) X = elementwise_apply(A, B, elementwise_op)
    2) 若 adj_op = shift:
         rkey 按 rkey_rule 求，ckey 按 ckey_rule 求
         C[i][j] = X[i][j] + adj_alpha * rkey[i] - ckey[j]
         若 mod_k_rule 启用，对 C[i][j] 做非负取模
       否则 C = X
    3) row_vals0、col_vals0 分别按 row_mode、col_mode 对 C 聚合
    4) 若 row_aug 为真：row_vals[i] = row_vals0[i] + rkey[i]；否则 row_vals = row_vals0
       若 col_aug 为真：col_vals[j] = col_vals0[j] - ckey[j]；否则 col_vals = col_vals0
    5) trace 从 C 依 diag_type 计算
       final_value = max(row_vals) + min(col_vals) - trace
       max_row_index、min_col_index 取并列时的最小下标
    """
    eop = rules.get("elementwise_op", "pow")
    rmode = rules.get("row_mode", "sum")
    cmode = rules.get("col_mode", "product")
    dtype = rules.get("diag_type", "main")

    adj_op = rules.get("adj_op", "none")
    rkey_rule = rules.get("rkey_rule", "sumB")
    ckey_rule = rules.get("ckey_rule", "sumB_col")
    adj_alpha = int(rules.get("adj_alpha", 1))
    mod_k_rule = rules.get("mod_k_rule", "none")
    row_aug = bool(rules.get("row_aug", False))
    col_aug = bool(rules.get("col_aug", False))

    # 1) 元素级
    X = elementwise_apply(A, B, eop)

    # 2) 修正层
    C = [row[:] for row in X]
    rkeys: List[int] = []
    ckeys: List[int] = []
    if adj_op == "shift":
        rkeys = compute_row_keys(A, B, rkey_rule)
        ckeys = compute_col_keys(A, B, ckey_rule)
        nrows = len(X)
        ncols = len(X[0]) if nrows > 0 else 0
        for i in range(nrows):
            for j in range(ncols):
                C[i][j] = int(X[i][j]) + adj_alpha * int(rkeys[i]) - int(ckeys[j])
        mk = compute_mod_k(rkeys, ckeys, mod_k_rule)
        if mk and mk > 0:
            for i in range(nrows):
                for j in range(ncols):
                    C[i][j] = int(C[i][j]) % mk

    # 3) 基础聚合
    row_vals0 = _row_vals(C, rmode)
    col_vals0 = _col_vals(C, cmode)

    # 4) 增强
    if adj_op == "shift":
        if row_aug:
            # 与 rkeys 同长度
            row_vals = [int(row_vals0[i]) + int(rkeys[i]) for i in range(len(row_vals0))]
        else:
            row_vals = [int(x) for x in row_vals0]
        if col_aug:
            col_vals = [int(col_vals0[j]) - int(ckeys[j]) for j in range(len(col_vals0))]
        else:
            col_vals = [int(x) for x in col_vals0]
    else:
        row_vals = [int(x) for x in row_vals0]
        col_vals = [int(x) for x in col_vals0]

    # 5) trace 与最终值
    tr = _trace(C, dtype)
    max_r = _max_int(row_vals) if row_vals else 0
    min_c = _min_int(col_vals) if col_vals else 0
    fv = int(max_r) + int(min_c) - int(tr)
    mri = _first_max_index(row_vals)
    mci = _first_min_index(col_vals)

    return {
        "C": C,
        "row_vals": row_vals,
        "col_vals": col_vals,
        "max_row_index": mri,
        "min_col_index": mci,
        "trace": tr,
        "final_value": fv
    }

def _format_list(lst: List[Any]) -> str:
    return "[" + ",".join(str(int(x)) if isinstance(x, (bool, int)) else str(x) for x in lst) + "]"

def _format_matrix(M: List[List[int]]) -> str:
    rows_str = ",".join("[" + ",".join(str(int(x)) for x in row) + "]" for row in M)
    return "[" + rows_str + "]"

def format_full_answer_generic(ans: Dict[str, Any]) -> str:
    """
    生成固定键顺序的无引号键字典字符串：
    {C:[[...]], row_vals:[...], col_vals:[...], max_row_index:0, min_col_index:0, trace:0, final_value:0}
    """
    keys = ["C", "row_vals", "col_vals", "max_row_index", "min_col_index", "trace", "final_value"]
    for k in keys:
        if k not in ans:
            raise ValueError(f"Missing key in answer: {k}")
    parts: List[str] = []
    parts.append(f"C:{_format_matrix(ans['C'])}")
    parts.append(f"row_vals:{_format_list(ans['row_vals'])}")
    parts.append(f"col_vals:{_format_list(ans['col_vals'])}")
    parts.append(f"max_row_index:{int(ans['max_row_index'])}")
    parts.append(f"min_col_index:{int(ans['min_col_index'])}")
    parts.append(f"trace:{int(ans['trace'])}")
    parts.append(f"final_value:{int(ans['final_value'])}")
    return "{" + ", ".join(parts) + "}"

def validate_answer_generic(A: List[List[int]], B: List[List[int]], rules: Dict[str, Any], ans: Dict[str, Any]) -> bool:
    """
    重新计算答案并结构化比较
    """
    try:
        expected = compute_full_answer_generic(A, B, rules)
        def _eq_matrix(X: List[List[int]], Y: List[List[int]]) -> bool:
            if len(X) != len(Y):
                return False
            for i in range(len(X)):
                if len(X[i]) != len(Y[i]):
                    return False
                for j in range(len(X[i])):
                    if int(X[i][j]) != int(Y[i][j]):
                        return False
            return True

        def _eq_list(X: List[int], Y: List[int]) -> bool:
            if len(X) != len(Y):
                return False
            for i in range(len(X)):
                if int(X[i]) != int(Y[i]):
                    return False
            return True

        keys = ["C", "row_vals", "col_vals", "max_row_index", "min_col_index", "trace", "final_value"]
        for k in keys:
            if k not in ans:
                return False

        if not _eq_matrix(expected["C"], ans["C"]):
            return False
        if not _eq_list(expected["row_vals"], ans["row_vals"]):
            return False
        if not _eq_list(expected["col_vals"], ans["col_vals"]):
            return False
        if int(expected["max_row_index"]) != int(ans["max_row_index"]):
            return False
        if int(expected["min_col_index"]) != int(ans["min_col_index"]):
            return False
        if int(expected["trace"]) != int(ans["trace"]):
            return False
        if int(expected["final_value"]) != int(ans["final_value"]):
            return False
        return True
    except Exception:
        return False

def validate_unique_generic(A: List[List[int]], B: List[List[int]], rules: Dict[str, Any]) -> bool:
    """
    唯一性验证：
    - 检查并列下标采用最小下标规则是否明确决定 max_row_index 与 min_col_index
    - 若使用取模，检查模数大于 1 确保定义明确
    - 所有步骤由题面完全决定，因而答案字典唯一
    """
    try:
        res = compute_full_answer_generic(A, B, rules)
        row_vals = res["row_vals"]
        col_vals = res["col_vals"]
        # 最小下标规则验证
        max_val = _max_int(row_vals) if row_vals else 0
        min_val = _min_int(col_vals) if col_vals else 0
        min_idx_for_max = None
        for i, v in enumerate(row_vals):
            if int(v) == int(max_val):
                min_idx_for_max = i
                break
        min_idx_for_min = None
        for j, v in enumerate(col_vals):
            if int(v) == int(min_val):
                min_idx_for_min = j
                break
        if min_idx_for_max is None or min_idx_for_min is None:
            return False
        if int(res["max_row_index"]) != int(min_idx_for_max):
            return False
        if int(res["min_col_index"]) != int(min_idx_for_min):
            return False

        # 模数合法性验证
        adj_op = rules.get("adj_op", "none")
        if adj_op == "shift":
            rkeys = compute_row_keys(A, B, rules.get("rkey_rule", "sumB"))
            ckeys = compute_col_keys(A, B, rules.get("ckey_rule", "sumB_col"))
            mk = compute_mod_k(rkeys, ckeys, rules.get("mod_k_rule", "none"))
            if rules.get("mod_k_rule", "none") != "none":
                if mk <= 1:
                    return False
        return True
    except Exception:
        return False

def format_rules_text(rules: Dict[str, Any]) -> str:
    """
    生成中文规则说明文本，无引号，供题面引用
    """
    eop = rules.get("elementwise_op", "pow")
    rmode = rules.get("row_mode", "sum")
    cmode = rules.get("col_mode", "product")
    dtype = rules.get("diag_type", "main")

    if eop == "pow":
        eop_text = "第一步 以元素级方式得到矩阵X 即X的每个元素为A对应元素的B对应元素次幂"
    elif eop == "mul":
        eop_text = "第一步 以元素级方式得到矩阵X 即X的每个元素为A对应元素与B对应元素的乘积"
    elif eop == "add":
        eop_text = "第一步 以元素级方式得到矩阵X 即X的每个元素为A对应元素与B对应元素之和"
    else:
        eop_text = "第一步 元素级运算定义不明"

    # 修正规则
    adj_op = rules.get("adj_op", "none")
    rkey_rule = rules.get("rkey_rule", "sumB")
    ckey_rule = rules.get("ckey_rule", "sumB_col")
    adj_alpha = int(rules.get("adj_alpha", 1))
    mod_k_rule = rules.get("mod_k_rule", "none")
    row_aug = bool(rules.get("row_aug", False))
    col_aug = bool(rules.get("col_aug", False))

    # rkey 文本
    if rkey_rule == "sumB":
        rkey_text = "行修正量rkey的第i项等于B第i行全部元素之和"
    elif rkey_rule == "oddA_count":
        rkey_text = "行修正量rkey的第i项等于A第i行中奇数元素的个数"
    else:
        rkey_text = "行修正量rkey的第i项等于A第i行与B第i行对应元素相加后再求和"

    # ckey 文本
    if ckey_rule == "sumB_col":
        ckey_text = "列修正量ckey的第j项等于B第j列全部元素之和"
    elif ckey_rule == "maxA_col":
        ckey_text = "列修正量ckey的第j项等于A第j列的最大值"
    else:
        ckey_text = "列修正量ckey的第j项等于A第j列全部元素之和"

    if adj_op == "shift":
        adj_text = f"第二步 由上述规则得到行修正量rkey与列修正量ckey 随后以系数{adj_alpha}对X进行修正 计算公式为C[i][j]=X[i][j]+{adj_alpha}*rkey[i]-ckey[j]"
        if mod_k_rule == "none":
            mod_text = "若无取模则修正到此结束"
        elif mod_k_rule == "max_rkey_plus1":
            mod_text = "若采用取模 则模数为1加上rkey中的最大值 若该值不大于1则不取模"
        else:
            mod_text = "若采用取模 则模数为1加上ckey各项之和 若该值不大于1则不取模"
    else:
        adj_text = "第二步 不启用修正层 因而C与X相同"
        mod_text = "无取模步骤"

    # 聚合文本
    if rmode == "sum":
        rmode_text = "第三步 计算row_vals为C各行元素之和组成的列表"
    elif rmode == "sum_sq":
        rmode_text = "第三步 计算row_vals为C各行各元素平方后求和组成的列表"
    else:
        rmode_text = "第三步 计算row_vals为C各行的最大值组成的列表"

    if cmode == "product":
        cmode_text = "同时计算col_vals为C各列元素之积组成的列表"
    elif cmode == "sum":
        cmode_text = "同时计算col_vals为C各列元素之和组成的列表"
    else:
        cmode_text = "同时计算col_vals为C各列的最大值组成的列表"

    aug_text_parts = []
    if adj_op == "shift":
        if row_aug:
            aug_text_parts.append("随后对row_vals进行增强 即在聚合结果的第i项上再加上rkey的第i项")
        if col_aug:
            aug_text_parts.append("同时对col_vals进行增强 即在聚合结果的第j项上再减去ckey的第j项")
    aug_text = " ".join(aug_text_parts) if aug_text_parts else "本题可能不对row_vals或col_vals做增强处理 以题面给定规则为准"

    if dtype == "main":
        d_text = "第四步 令trace为矩阵C的主对角线元素之和 若矩阵非方阵则以较小的行列数作为对角线长度"
    else:
        d_text = "第四步 令trace为矩阵C的副对角线元素之和 若矩阵非方阵则以较小的行列数作为对角线长度"

    final_text = "第五步 令max_row_index为row_vals中最大值的最小下标 若有并列取最小下标 同理min_col_index为col_vals中最小值的最小下标 最终值final_value等于max(row_vals)+min(col_vals)-trace"

    return f"{eop_text}\n{rkey_text}\n{ckey_text}\n{adj_text}\n{mod_text}\n{rmode_text}\n{cmode_text}\n{aug_text}\n{d_text}\n{final_text}"