# logic_3_0.py
import random
from math import comb as _py_comb

# -----------------------------
# 基础工具
# -----------------------------
def _hex_upper(i: int) -> str:
    s = hex(i)[2:]
    return s.upper()

def hex_list(indices):
    """将索引列表转换为十六进制大写字符串列表"""
    return [_hex_upper(i) for i in indices]

def _bits_of_index(i: int, n: int):
    bits = []
    for k in range(n - 1, -1, -1):
        bits.append((i >> k) & 1)
    return bits

def _conj_term_from_index(i: int, var_names):
    """
    由索引 i 构造合取项：每个变量都出现一次
    位为 1 → 该变量正；位为 0 → 该变量取否
    示例：n=3, var_names=['p','q','r'], i=3(0b011) → '¬p^q^r'
    """
    n = len(var_names)
    bits = _bits_of_index(i, n)
    parts = []
    for v, b in zip(var_names, bits):
        if b == 1:
            parts.append(v)
        else:
            parts.append(f'¬{v}')
    return '^'.join(parts)

def _disj_term_from_false_index(i: int, var_names):
    """
    由唯一使析取项为假（全体文字同时为假）的赋值索引 i 构造最大项：
    位为 0 → 取 v，使 v=0 时文字 v 为假；
    位为 1 → 取 ¬v，使 v=1 时文字 ¬v 为假。
    """
    n = len(var_names)
    bits = _bits_of_index(i, n)
    parts = []
    for v, b in zip(var_names, bits):
        if b == 0:
            parts.append(v)
        else:
            parts.append(f'¬{v}')
    return '∨'.join(parts)

def denote_m(indices):
    """m 记号的析取：'mHEX∨mHEX∨...'"""
    if not indices:
        return ''
    parts = [f'm{_hex_upper(i)}' for i in indices]
    return '∨'.join(parts)

def denote_M(indices):
    """M 记号的合取：'MHEX^MHEX^...'"""
    if not indices:
        return ''
    parts = [f'M{_hex_upper(i)}' for i in indices]
    return '^'.join(parts)

def format_dnf_text(var_names, indices):
    """将索引集合格式化为 DNF 合取项的析取文本：'term1∨term2∨...'"""
    return '∨'.join([_conj_term_from_index(i, var_names) for i in indices])

def format_cnf_text(var_names, false_indices):
    """将假值索引集合格式化为 CNF 析取项的合取文本：'clause1^clause2^...'"""
    return '^'.join([_disj_term_from_false_index(i, var_names) for i in false_indices])

def popcount(i: int) -> int:
    return bin(i).count('1')

# -----------------------------
# 组合数与阈值相关工具
# -----------------------------
def comb(n: int, k: int) -> int:
    """安全的组合数函数"""
    if k < 0 or k > n:
        return 0
    return _py_comb(n, k)

def count_true_total_by_t(n: int, t: int) -> int:
    """阈值型 至少 t 个为真 时的真赋值总数 S = sum_{w=t..n} C(n, w)"""
    s = 0
    for w in range(t, n + 1):
        s += comb(n, w)
    return s

def threshold_from_total(n: int, S: int):
    """
    根据 S 唯一反解 t ∈ [1..n-1]，若唯一存在则返回该 t，否则返回 None。
    对给定 n，f(t)=sum_{w=t..n}C(n,w) 严格单调递减。
    """
    candidates = []
    for t in range(1, n):
        if count_true_total_by_t(n, t) == S:
            candidates.append(t)
    if len(candidates) == 1:
        return candidates[0]
    return None

def pick_weight_at_least(n: int, t: int) -> int:
    """随机选择一个权重 w_true 满足 w_true ∈ [t, n]"""
    return random.randint(t, n)

def pick_weight_below(n: int, t: int) -> int:
    """随机选择一个权重 w_false 满足 w_false ∈ [0, t-1]"""
    return random.randint(0, max(0, t - 1))

def truth_indices_ge_t(n: int, t: int):
    """返回所有 popcount(i) ≥ t 的索引列表，按升序"""
    return [i for i in range(1 << n) if popcount(i) >= t]

def truth_indices_eq_t(n: int, t: int):
    """返回所有 popcount(i) == t 的索引列表，按升序"""
    return [i for i in range(1 << n) if popcount(i) == t]

def all_indices(n: int):
    """返回 0..(2^n-1) 的索引列表"""
    return list(range(1 << n))

def false_indices_from_true(n: int, true_indices):
    """由真值索引集合计算假值索引集合（升序）"""
    s_all = set(all_indices(n))
    s_true = set(true_indices)
    return sorted(s_all - s_true)

# -----------------------------
# 随机生成器（供 YAML variables 调用）
# -----------------------------
def choose_var_names(n_vars: int):
    packs = [
        ['p','q','r','s','t','u','v','w','x','y','z'],
        ['x','y','z','a','b','c','d','e','f','g','h'],
        ['A','B','C','D','E','F','G','H','I','J','K']
    ]
    base = random.choice(packs)
    return base[:n_vars]

def pick_distinct_indices(n_vars: int, k: int):
    total = 1 << n_vars
    if k > total:
        k = total
    return random.sample(range(total), k)

def pick_category():
    """问题3类别仅在 E、O、TH 中选择，避免 B、T、Z 这类显见线索"""
    return random.choice(['E', 'O', 'TH'])

def build_indices_by_category(n_vars: int, category: str, t: int = None):
    total = 1 << n_vars
    if category == 'B':
        return pick_distinct_indices(n_vars, 1)
    elif category == 'T':
        return list(range(total))
    elif category == 'E':
        return [i for i in range(total) if popcount(i) % 2 == 0]
    elif category == 'O':
        return [i for i in range(total) if popcount(i) % 2 == 1]
    elif category == 'TH':
        if t is None:
            t = random.randint(1, n_vars)
        return [i for i in range(total) if popcount(i) >= t]
    else:
        k = random.randint(1, total)
        return pick_distinct_indices(n_vars, k)

def pick_truth_set(n_vars: int):
    """供q4使用，生成一个可识别的真值集合"""
    total = 1 << n_vars
    mode = random.choice(['TH', 'E', 'O', 'B'])
    if mode == 'TH':
        t = random.randint(1, n_vars)
        indices = [i for i in range(total) if popcount(i) >= t]
        return indices
    elif mode == 'E':
        return [i for i in range(total) if popcount(i) % 2 == 0]
    elif mode == 'O':
        return [i for i in range(total) if popcount(i) % 2 == 1]
    elif mode == 'B':
        return pick_distinct_indices(n_vars, 1)

def pick_threshold(n_vars: int):
    base = max(1, n_vars // 2)
    return random.randint(base, n_vars)

def pick_pdnf_or_pcnf():
    return random.choice(['pdnf', 'pcnf'])

def preview_m_equal_t(n_vars: int, t: int):
    inds = truth_indices_eq_t(n_vars, t)
    return denote_m(inds)

def pick_threshold_open(n_vars: int) -> int:
    """供 q8 使用：从 1 到 n_vars-1 随机选择隐藏阈值"""
    if n_vars <= 1:
        return 1
    return random.randint(1, n_vars - 1)

def join_list(xs, sep: str):
    """将列表以给定分隔符连接成字符串"""
    return sep.join(str(x) for x in xs)

# -----------------------------
# 类别判定（唯一代码）
# -----------------------------
def category_code(n_vars: int, true_indices):
    """
    唯一类别代码，优先级：T > Z > E > O > TH > B
    """
    total = 1 << n_vars
    s = set(true_indices)
    if len(s) == total:
        return 'T'
    if len(s) == 0:
        return 'Z'
    even_set = {i for i in range(total) if popcount(i) % 2 == 0}
    odd_set = {i for i in range(total) if popcount(i) % 2 == 1}
    if s == even_set:
        return 'E'
    if s == odd_set:
        return 'O'
    for t in range(1, n_vars + 1):
        th_set = {i for i in range(total) if popcount(i) >= t}
        if s == th_set:
            return 'TH'
    if len(s) == 1:
        return 'B'
    return 'B'

# -----------------------------
# 查询答案计算
# -----------------------------
def q1_answer(n_vars: int, var_names, q1_indices):
    terms = [_conj_term_from_index(i, var_names) for i in q1_indices]
    denoted = denote_m(q1_indices)
    return f'[[pairedconjunctiveterms:{terms[0]},{terms[1]}];[denoted:{denoted}]]'

def q2_answer(n_vars: int, var_names, q2_indices):
    clauses = [_disj_term_from_false_index(i, var_names) for i in q2_indices]
    denoted = denote_M(q2_indices)
    return f'[[paireddisjunctiveterms:{clauses[0]},{clauses[1]}];[denoted:{denoted}]]'

def q3_answer(n_vars: int, var_names, q3_indices):
    code = category_code(n_vars, q3_indices)
    return f'[[{code}]]'

def q4_answer(n_vars: int, var_names, q4_mode: str, q4_true_indices):
    false_indices = false_indices_from_true(n_vars, q4_true_indices)
    if q4_mode.lower() == 'pdnf':
        denoted = denote_m(q4_true_indices)
        return f'[[PDNF];[denoted:{denoted}]]'
    else:
        denoted = denote_M(false_indices)
        return f'[[PCNF];[denoted:{denoted}]]'

def q5_answer(n_vars: int, var_names, q5_t: int):
    indices = truth_indices_eq_t(n_vars, q5_t)
    denoted = denote_m(indices)
    return f'[[{denoted}]]'

def q6_answer(n_vars: int):
    return str(1 << (n_vars - 1))

def q7_answer(n_vars: int, var_names, q7_t: int):
    true_indices = truth_indices_ge_t(n_vars, q7_t)
    denoted = denote_m(true_indices)
    code = category_code(n_vars, true_indices)
    return f'[[denoted:{denoted}];[categories:{code}]]'

def q8_answer(n_vars: int, total_true: int, w_true: int, w_false: int):
    """
    逆向阈值识别：
    已知 n 与真赋值总数 S=total_true，且存在 w_true 使 F=1、存在 w_false 使 F=0，
    唯一确定 t，并输出 [[denoted:...];[t:t];[categories:...]]。
    """
    t = threshold_from_total(n_vars, total_true)
    if t is None:
        return '[[denoted:]]'
    # 额外一致性保障：确保见证条件与文本描述一致
    if not (0 <= w_false < t <= n_vars and t <= w_true <= n_vars):
        return '[[denoted:]]'
    true_indices = truth_indices_ge_t(n_vars, t)
    denoted = denote_m(true_indices)
    code = category_code(n_vars, true_indices)
    return f'[[denoted:{denoted}];[t:{t}];[categories:{code}]]'

# -----------------------------
# 验证函数（用于 ans_assertion）
# -----------------------------
def validate_q1(n_vars: int, var_names, q1_indices, q1_hex_list=None):
    total = 1 << n_vars
    basic_ok = (
        isinstance(q1_indices, list) and
        len(q1_indices) == 2 and
        len(set(q1_indices)) == 2 and
        all(0 <= i < total for i in q1_indices)
    )
    if not basic_ok:
        return False
    if q1_hex_list is not None:
        try:
            return hex_list(q1_indices) == list(q1_hex_list)
        except Exception:
            return False
    return True

def validate_q2(n_vars: int, var_names, q2_indices, q2_hex_list=None):
    total = 1 << n_vars
    basic_ok = (
        isinstance(q2_indices, list) and
        len(q2_indices) == 2 and
        len(set(q2_indices)) == 2 and
        all(0 <= i < total for i in q2_indices)
    )
    if not basic_ok:
        return False
    if q2_hex_list is not None:
        try:
            return hex_list(q2_indices) == list(q2_hex_list)
        except Exception:
            return False
    return True

def validate_q3(var_names, q3_indices, q3_dnf_text):
    return q3_dnf_text == format_dnf_text(var_names, q3_indices)

def validate_q4(n_vars: int, var_names, q4_mode: str, q4_true_indices, q4_expr_text: str):
    false_indices = false_indices_from_true(n_vars, q4_true_indices)
    if q4_mode.lower() == 'pdnf':
        expect = format_dnf_text(var_names, q4_true_indices)
    else:
        expect = format_cnf_text(var_names, false_indices)
    return q4_expr_text == expect

def validate_q5(n_vars: int, var_names, q5_t: int, q5_denote_preview: str):
    indices = truth_indices_eq_t(n_vars, q5_t)
    return q5_denote_preview == denote_m(indices)

def validate_q7(n_vars: int, var_names, q7_t: int, q7_preview_text: str):
    indices = truth_indices_ge_t(n_vars, q7_t)
    expect = format_dnf_text(var_names, indices)
    return q7_preview_text == expect

def validate_q8(n_vars: int, total_true: int, w_true: int, w_false: int):
    """
    唯一性验证：由 S 唯一反解 t，且 w_true ≥ t 且 w_false < t。
    """
    t = threshold_from_total(n_vars, total_true)
    if t is None:
        return False
    if not (0 <= w_false < t <= n_vars and t <= w_true <= n_vars):
        return False
    return count_true_total_by_t(n_vars, t) == total_true