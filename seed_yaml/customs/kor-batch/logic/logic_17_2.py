# logic_17_22.py
import random
from typing import List, Dict, Tuple

# ----------------------------
# 名称生成
# ----------------------------
def gen_names(n: int) -> List[str]:
    pools = [
        ['x', 'y', 'z'],
        ['a', 'b', 'c'],
        ['p', 'q', 'r'],
        ['u', 'v', 'w'],
        ['m', 'n', 't']
    ]
    chosen = random.choice(pools)
    return chosen[:n]

# ----------------------------
# 解向量生成（逆向出题）
# ----------------------------
def gen_solution(n: int, min_v: int, max_v: int, distinct: bool = True) -> List[int]:
    if n != 3:
        n = 3
    attempts = 0
    while True:
        attempts += 1
        vals = [random.randint(min_v, max_v) for _ in range(n)]
        if distinct and len(set(vals)) < n:
            continue
        # 避免全零解
        if attempts < 100 and vals.count(0) == 3:
            continue
        return vals

# ----------------------------
# 线性模板定义与文本生成（增强版）
# ----------------------------
def _linear_templates() -> List[Tuple[str, List[int]]]:
    # (kind, [coef_x, coef_y, coef_z])
    return [
        # 简单模板（单位系数）
        ('sum_xy', [1, 1, 0]),
        ('sum_yz', [0, 1, 1]),
        ('sum_xz', [1, 0, 1]),
        ('diff_xy', [1, -1, 0]),
        ('diff_xz', [1, 0, -1]),
        ('diff_yz', [0, 1, -1]),
        # 稍复杂模板（含倍数或三元）
        ('lin_2x_plus_y', [2, 1, 0]),
        ('lin_x_plus_2z', [1, 0, 2]),
        ('sum_xyz', [1, 1, 1]),
        ('lin_3x_minus_2y', [3, -2, 0]),
        ('lin_2y_plus_z', [0, 2, 1]),
        ('lin_x_plus_y_minus_z', [1, 1, -1]),
        ('lin_2x_plus_3z', [2, 0, 3]),
        ('lin_3y_minus_z', [0, 3, -1]),
    ]

def _linear_text(kind: str, names: List[str], const_val: int) -> str:
    x, y, z = names
    if kind == 'sum_xy':
        return f"{x}与{y}之和等于 {const_val}"
    if kind == 'sum_yz':
        return f"{y}与{z}之和等于 {const_val}"
    if kind == 'sum_xz':
        return f"{x}与{z}之和等于 {const_val}"
    if kind == 'diff_xy':
        return f"{x}与{y}之差等于 {const_val}"
    if kind == 'diff_xz':
        return f"{x}与{z}之差等于 {const_val}"
    if kind == 'diff_yz':
        return f"{y}与{z}之差等于 {const_val}"
    if kind == 'lin_2x_plus_y':
        return f"两倍{x}加上{y}等于 {const_val}"
    if kind == 'lin_x_plus_2z':
        return f"{x}加上两倍{z}等于 {const_val}"
    if kind == 'sum_xyz':
        return f"{x} {y} {z}三者之和等于 {const_val}"
    if kind == 'lin_3x_minus_2y':
        return f"三倍{x}减去两倍{y}等于 {const_val}"
    if kind == 'lin_2y_plus_z':
        return f"两倍{y}加上{z}等于 {const_val}"
    if kind == 'lin_x_plus_y_minus_z':
        return f"{x}与{y}之和减去{z}等于 {const_val}"
    if kind == 'lin_2x_plus_3z':
        return f"两倍{x}与三倍{z}之和等于 {const_val}"
    if kind == 'lin_3y_minus_z':
        return f"三倍{y}减去{z}等于 {const_val}"
    return f"未知线性关系等于 {const_val}"

# ----------------------------
# 线性无关性与三元一次方程组求解
# ----------------------------
def _det3(m: List[List[int]]) -> int:
    return (m[0][0]*m[1][1]*m[2][2] +
            m[0][1]*m[1][2]*m[2][0] +
            m[0][2]*m[1][0]*m[2][1] -
            m[0][2]*m[1][1]*m[2][0] -
            m[0][1]*m[1][0]*m[2][2] -
            m[0][0]*m[1][2]*m[2][1])

def _full_rank3(eq_list: List[Tuple[List[int], int]]) -> bool:
    if len(eq_list) < 3:
        return False
    A = [eq_list[0][0][:], eq_list[1][0][:], eq_list[2][0][:]]
    return _det3(A) != 0

def _solve_3(A: List[List[int]], b: List[int]) -> Tuple[int, int, int]:
    detA = _det3(A)
    if detA == 0:
        raise ValueError("系统不满秩，无法唯一求解")
    A1 = [[b[0], A[0][1], A[0][2]],
          [b[1], A[1][1], A[1][2]],
          [b[2], A[2][1], A[2][2]]]
    A2 = [[A[0][0], b[0], A[0][2]],
          [A[1][0], b[1], A[1][2]],
          [A[2][0], b[2], A[2][2]]]
    A3 = [[A[0][0], A[0][1], b[0]],
          [A[1][0], A[1][1], b[1]],
          [A[2][0], A[2][1], b[2]]]
    x = _det3(A1) // detA
    y = _det3(A2) // detA
    z = _det3(A3) // detA
    return (x, y, z)

# ----------------------------
# 工具：最大公约数与比值最简化
# ----------------------------
def _gcd(a: int, b: int) -> int:
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
    return a

def _simplest_ratio(u: int, v: int) -> Tuple[int, int]:
    if u == 0 and v == 0:
        return (0, 0)
    if v == 0:
        g = _gcd(u, v if v != 0 else u)
    else:
        g = _gcd(u, v)
    u0 = u // g
    v0 = v // g
    if v0 < 0:
        u0, v0 = -u0, -v0
    return (u0, v0)

# ----------------------------
# 辅助约束模板与文本（增强版）
# ----------------------------
def _aux_templates(solution: List[int], names: List[str]) -> List[Dict]:
    x, y, z = names
    a, b, c = solution
    res: List[Dict] = []

    # 顺序比较（indices: 0,1,2）
    if a > b:
        res.append({'type': 'order', 'rel': (0, '>', 1), 'text': f"{x}大于{y}"})
    else:
        res.append({'type': 'order', 'rel': (1, '>', 0), 'text': f"{y}大于{x}"})
    if b < c:
        res.append({'type': 'order', 'rel': (1, '<', 2), 'text': f"{y}小于{z}"})
    else:
        res.append({'type': 'order', 'rel': (2, '<', 1), 'text': f"{z}小于{y}"})

    # 奇偶约束（单变量与两数之和）
    if a % 2 == 0:
        res.append({'type': 'parity', 'par': (0, 'even'), 'text': f"{x}为偶数"})
    else:
        res.append({'type': 'parity', 'par': (0, 'odd'), 'text': f"{x}为奇数"})
    if (b + c) % 2 == 1:
        res.append({'type': 'parity', 'par': ('1+2', 'odd'), 'text': f"{y}与{z}之和为奇数"})
    else:
        res.append({'type': 'parity', 'par': ('1+2', 'even'), 'text': f"{y}与{z}之和为偶数"})

    # 可被k整除或不可整除（选随机表达式）
    k = random.randint(3, 9)
    expr_choice = random.choice(['0', '1', '2', '0+1', '0+2', '1+2'])
    def eval_expr(choice: str) -> int:
        if choice == '0': return a
        if choice == '1': return b
        if choice == '2': return c
        if choice == '0+1': return a + b
        if choice == '0+2': return a + c
        if choice == '1+2': return b + c
        return 0
    val = eval_expr(expr_choice)
    mode = 'divisible' if val % k == 0 else 'not'
    def expr_text(choice: str) -> str:
        if choice == '0': return x
        if choice == '1': return y
        if choice == '2': return z
        if choice == '0+1': return f"{x}与{y}之和"
        if choice == '0+2': return f"{x}与{z}之和"
        if choice == '1+2': return f"{y}与{z}之和"
        return "表达式"
    if mode == 'divisible':
        res.append({'type': 'mod', 'expr': expr_choice, 'k': k, 'mode': 'divisible',
                    'text': f"{expr_text(expr_choice)}可被 {k} 整除"})
    else:
        res.append({'type': 'mod', 'expr': expr_choice, 'k': k, 'mode': 'not',
                    'text': f"{expr_text(expr_choice)}不可被 {k} 整除"})

    # 比值约束（最简整数比），避免不友好情形：两者均为0或分母为0
    pairs = [(0, 1, x, y), (1, 2, y, z), (0, 2, x, z)]
    random.shuffle(pairs)
    for i, j, ni, nj in pairs:
        u = solution[i]
        v = solution[j]
        # 过滤两者均为0，且过滤分母为0的情况（更友好的展示）
        if (u == 0 and v == 0) or v == 0:
            continue
        m, n = _simplest_ratio(u, v)
        res.append({'type': 'ratio', 'pair': (i, j), 'mn': (m, n),
                    'text': f"{ni}与{nj}的比为 {m}:{n}"})
        break

    # 平方和
    S = a*a + b*b + c*c
    res.append({'type': 'sumsq', 'S': S, 'text': f"{x} {y} {z}三者平方和等于 {S}"})

    # 绝对差约束（大于阈值）
    pairs2 = [(0, 1, x, y), (1, 2, y, z), (0, 2, x, z)]
    random.shuffle(pairs2)
    for i, j, ni, nj in pairs2:
        dval = abs(solution[i] - solution[j])
        if dval > 0:
            d = random.randint(0, dval - 1)
            res.append({'type': 'absdiff', 'pair': (i, j), 'op': '>', 'd': d,
                        'text': f"{ni}与{nj}的差的绝对值大于 {d}"})
            break

    return res

# ----------------------------
# 线索生成：三条线性无关 + 1~3条辅助约束（提升复杂度）
# ----------------------------
def gen_clues(solution: List[int], names: List[str]) -> List[Dict]:
    a, b, c = solution
    lin_pool = _linear_templates()
    random.shuffle(lin_pool)

    chosen_lin: List[Tuple[str, List[int]]] = []
    eqs: List[Tuple[List[int], int]] = []

    # 贪心选取线性无关的3条
    for kind, coef in lin_pool:
        const_val = coef[0]*a + coef[1]*b + coef[2]*c
        tmp_eqs = eqs + [(coef, const_val)]
        if len(tmp_eqs) < 3 or _full_rank3(tmp_eqs):
            chosen_lin.append((kind, coef))
            eqs.append((coef, const_val))
        if len(chosen_lin) == 3:
            break

    # 回退策略：若未满3条，使用恒满秩安全基套
    if len(chosen_lin) < 3:
        chosen_lin = [('sum_xy', [1, 1, 0]), ('sum_yz', [0, 1, 1]), ('sum_xyz', [1, 1, 1])]
        eqs = []
        for kind, coef in chosen_lin:
            eqs.append((coef, coef[0]*a + coef[1]*b + coef[2]*c))

    # 若三条均为简单系数（系数∈{-1,0,1}且非零项不超过2），提升复杂度：替换一条为复杂模板
    def _is_simple(coef: List[int]) -> bool:
        return all(c in (-1, 0, 1) for c in coef) and sum(1 for c in coef if c != 0) <= 2

    simple_count = sum(1 for _, coef in chosen_lin if _is_simple(coef))
    if simple_count >= 3:
        complex_pool = [tpl for tpl in _linear_templates() if not _is_simple(tpl[1])]
        random.shuffle(complex_pool)
        # 保留前两条，尝试用复杂模板替换第三条，保证满秩
        base_two = chosen_lin[:2]
        eqs_two = [(coef, coef[0]*a + coef[1]*b + coef[2]*c) for _, coef in base_two]
        replaced = False
        for kind_c, coef_c in complex_pool:
            const_c = coef_c[0]*a + coef_c[1]*b + coef_c[2]*c
            candidate_eqs = [eqs_two[0], eqs_two[1], (coef_c, const_c)]
            if _full_rank3(candidate_eqs):
                chosen_lin = base_two + [(kind_c, coef_c)]
                eqs = candidate_eqs
                replaced = True
                break
        if not replaced:
            eqs = [(coef, coef[0]*a + coef[1]*b + coef[2]*c) for _, coef in chosen_lin]

    # 线性线索字典
    lin_clues: List[Dict] = []
    for (kind, coef), (_, val) in zip(chosen_lin, eqs):
        text = _linear_text(kind, names, val)
        lin_clues.append({
            'type': 'linear',
            'kind': kind,
            'coef': coef,
            'const': val,
            'text': text
        })

    # 辅助约束池
    aux_pool = _aux_templates(solution, names)
    random.shuffle(aux_pool)
    # 随机选取1~3条
    k = random.randint(1, 3)
    extras = aux_pool[:k]

    return lin_clues + extras

# ----------------------------
# 文本格式化
# ----------------------------
def format_clue_texts(clues: List[Dict], names: List[str]) -> List[str]:
    idx_map = ["一", "二", "三", "四", "五", "六", "七", "八", "九", "十"]
    lines = []
    for i, c in enumerate(clues):
        marker = idx_map[i] if i < len(idx_map) else f"第{i+1}"
        lines.append(f"{marker} {c['text']}")
    return lines

def render_clue_block(clue_texts: List[str]) -> str:
    # 使用分号连接，增强可读性
    return "；".join(clue_texts)

# ----------------------------
# 求解：从线性线索中选取任意3条线性无关方程进行求解
# ----------------------------
def solve_from_clues(clues: List[Dict]) -> List[int]:
    lin = [(c['coef'], c['const']) for c in clues if c.get('type') == 'linear']
    if len(lin) < 3:
        raise ValueError("线性线索不足，无法唯一求解")
    from itertools import combinations
    for comb in combinations(lin, 3):
        if _full_rank3(list(comb)):
            A = [comb[0][0][:], comb[1][0][:], comb[2][0][:]]
            b = [comb[0][1], comb[1][1], comb[2][1]]
            x, y, z = _solve_3(A, b)
            return [x, y, z]
    raise ValueError("线性组不满秩，无法求解")

# ----------------------------
# 校验：区间、线索一致性、唯一性（满秩保证）且高效
# ----------------------------
def check_solution(ans: List[int], min_v: int, max_v: int, clues: List[Dict]) -> bool:
    # 结构检查
    if not isinstance(ans, (list, tuple)) or len(ans) != 3:
        return False
    if not all(isinstance(x, int) for x in ans):
        return False
    a, b, c = ans
    if not all(min_v <= x <= max_v for x in ans):
        return False

    # 线性线索验证与满秩判定（唯一性）
    lin = [(c['coef'], c['const']) for c in clues if c.get('type') == 'linear']
    if len(lin) < 3:
        return False
    from itertools import combinations
    has_full = any(_full_rank3(list(comb)) for comb in combinations(lin, 3))
    if not has_full:
        return False
    # 全部线性线索一致性
    for coef, const_val in lin:
        if coef[0]*a + coef[1]*b + coef[2]*c != const_val:
            return False

    # 工具：按索引取值
    def val_idx(i: int) -> int:
        if i == 0: return a
        if i == 1: return b
        if i == 2: return c
        return 0

    # 其他线索验证
    for cdict in clues:
        ctype = cdict.get('type')
        if ctype == 'order':
            i, op, j = cdict.get('rel')
            lv = val_idx(i)
            rv = val_idx(j)
            if op == '>':
                if not (lv > rv): return False
            elif op == '<':
                if not (lv < rv): return False
            else:
                return False
        elif ctype == 'parity':
            subject, kind = cdict.get('par')
            if isinstance(subject, int):
                val = val_idx(subject)
            elif isinstance(subject, str) and '+' in subject:
                parts = subject.split('+')
                try:
                    val = val_idx(int(parts[0])) + val_idx(int(parts[1]))
                except:
                    return False
            else:
                return False
            if kind == 'even':
                if val % 2 != 0: return False
            elif kind == 'odd':
                if val % 2 != 1: return False
            else:
                return False
        elif ctype == 'mod':
            expr = cdict.get('expr')
            k = cdict.get('k')
            mode = cdict.get('mode')
            def eval_expr(choice: str) -> int:
                if choice == '0': return a
                if choice == '1': return b
                if choice == '2': return c
                if choice == '0+1': return a + b
                if choice == '0+2': return a + c
                if choice == '1+2': return b + c
                return 0
            val = eval_expr(expr)
            if mode == 'divisible':
                if val % k != 0: return False
            elif mode == 'not':
                if val % k == 0: return False
            else:
                return False
        elif ctype == 'ratio':
            (i, j) = cdict.get('pair')
            (m, n) = cdict.get('mn')
            u, v = val_idx(i), val_idx(j)
            # 若生成阶段过滤得当，此处不应出现分母为0
            if v == 0 and not (m == 0 and n == 0):
                return False
            mm, nn = _simplest_ratio(u, v)
            if (mm, nn) != (m, n): return False
        elif ctype == 'sumsq':
            S = cdict.get('S')
            if a*a + b*b + c*c != S: return False
        elif ctype == 'absdiff':
            (i, j) = cdict.get('pair')
            op = cdict.get('op')
            d = cdict.get('d')
            diff = abs(val_idx(i) - val_idx(j))
            if op == '>':
                if not (diff > d): return False
            elif op == '<=':
                if not (diff <= d): return False
            else:
                return False
        elif ctype == 'linear':
            continue
        else:
            return False

    return True

# ----------------------------
# 难度评估
# ----------------------------
def range_span(min_v: int, max_v: int) -> int:
    return max_v - min_v

# ----------------------------
# 答案格式化（统一为[[x,y,z]]）
# ----------------------------
def format_answer(ans: List[int]) -> str:
    if not isinstance(ans, (list, tuple)) or len(ans) != 3:
        return '[[0,0,0]]'
    return f"[[{ans[0]},{ans[1]},{ans[2]}]]"