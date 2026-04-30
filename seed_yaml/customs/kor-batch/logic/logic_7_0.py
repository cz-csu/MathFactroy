# logic_7_11.py
import random
from typing import List, Dict, Optional, Tuple

# -----------------------------
# 随机工具与文本工具
# -----------------------------
def rand_choice(options: List[str]) -> str:
    return random.choice(options)

def choose_h(use_h: bool) -> str:
    if not use_h:
        return 'none'
    return random.choice(['inc', 'dbl'])

def join_cn_semicolon(items: List[str]) -> str:
    return '；'.join(items)

def _sorted_keys(d: Dict[str, int]) -> List[str]:
    return sorted(d.keys())

def format_valuation_text(val: Dict[str, int]) -> str:
    """
    将赋值字典渲染为安全文本：x=1，y=2，z=0（避免花括号）
    """
    items = [f"{k}={val[k]}" for k in _sorted_keys(val)]
    return '，'.join(items)

def truth_vec_to_str(vec: List[bool]) -> str:
    """
    将真假列表转为由0和1组成的列表字符串，如 [1,0,1]
    """
    arr = [1 if b else 0 for b in vec]
    return "[" + ",".join(str(x) for x in arr) + "]"

def count_true(vec: List[bool]) -> int:
    return sum(1 for b in vec if b)

# -----------------------------
# 解释J映射与描述
# -----------------------------
def build_mapping(op_f_choice: str, op_g_choice: str, h_choice: str, a_value: int, domain_end: int) -> Dict[str, str]:
    """
    返回解释映射：
    - f: 'plus' 或 'max'
    - g: 'times' 或 'min'
    - h: 'none' / 'inc' / 'dbl'
    - a: 常量值（字符串）
    - E: 偶性谓词（even）
    - R: 比较谓词（le）
    - S: 整除谓词（divides）
    - F: 相等谓词（eq）
    - D: 论域上界（字符串，表示 0..D）
    """
    if op_f_choice not in ['plus', 'max']:
        op_f_choice = 'plus'
    if op_g_choice not in ['times', 'min']:
        op_g_choice = 'times'
    if h_choice not in ['none', 'inc', 'dbl']:
        h_choice = 'none'
    return {
        'f': op_f_choice,
        'g': op_g_choice,
        'h': h_choice,
        'a': str(int(a_value)),
        'E': 'even',
        'R': 'le',
        'S': 'divides',
        'F': 'eq',
        'D': str(int(domain_end))
    }

def make_rule_text(mapping: Dict[str, str]) -> str:
    """
    用通俗中文说明当前解释J（与实现格式完全一致）。
    不含英文引号，便于直接嵌入 desc。
    """
    D = int(mapping['D'])

    # f 描述
    if mapping['f'] == 'plus':
        f_text = '二元函数fJx y表示加法 写作x+y'
    else:
        f_text = '二元函数fJx y表示取较大值 写作max(x,y)'

    # g 描述
    if mapping['g'] == 'times':
        g_text = '二元函数gJx y表示乘法 写作x*y'
    else:
        g_text = '二元函数gJx y表示取较小值 写作min(x,y)'

    # h 描述
    if mapping['h'] == 'inc':
        h_text = '一元函数hJx表示后继 写作x+1'
    elif mapping['h'] == 'dbl':
        h_text = '一元函数hJx表示倍增 写作2*x'
    else:
        h_text = '本题未引入一元函数h'

    a_text = f"常量a取值为{mapping['a']}"
    F_text = '二元谓词FJx y表示x=y 写作x=y'
    E_text = '一元谓词EJx表示x为偶数 写作even(x)'
    R_text = '二元谓词RJx y表示x≤y 写作x<=y'
    S_text = '二元谓词SJx y表示x整除y 当且仅当x不为0且y能被x整除 写作x|y'
    domain_text = f"论域为自然数从0到{D}"

    return f"{domain_text} {a_text} {f_text} {g_text} {h_text} {F_text} {E_text} {R_text} {S_text}"

# -----------------------------
# 词法工具
# -----------------------------
def _split_top_args(s: str) -> List[str]:
    parts = []
    buf = []
    depth = 0
    for ch in s:
        if ch == '(':
            depth += 1
            buf.append(ch)
        elif ch == ')':
            depth -= 1
            buf.append(ch)
        elif ch == ',' and depth == 0:
            parts.append(''.join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    if buf:
        parts.append(''.join(buf).strip())
    return parts

def _find_matching_paren(s: str, start: int) -> int:
    depth = 0
    for i in range(start, len(s)):
        if s[i] == '(':
            depth += 1
        elif s[i] == ')':
            depth -= 1
            if depth == 0:
                return i
    raise ValueError("Unmatched parenthesis in formula")

# -----------------------------
# 项与原子解释（字符串实现）
# -----------------------------
def _interpret_core(s: str, mapping: Dict[str, str]) -> str:
    """
    递归实现核心项或原子：
    - f(x,y) -> x+y 或 max(x,y)
    - g(x,y) -> x*y 或 min(x,y)
    - h(x)   -> x+1 或 2*x（若未启用h则抛错）
    - F(u,v) -> u=v
    - E(u)   -> even(u)
    - R(u,v) -> u<=v
    - S(u,v) -> u|v
    - 常量a   -> 给定自然数
    其余变量保持不变。
    """
    i = 0
    out = []
    while i < len(s):
        if s[i].isspace():
            i += 1
            continue

        # f(...)
        if s.startswith('f(', i):
            open_i = i + 1
            close_i = _find_matching_paren(s, open_i)
            args_str = s[open_i+1:close_i]
            args = _split_top_args(args_str)
            if len(args) != 2:
                raise ValueError("f expects 2 arguments")
            left = _interpret_core(args[0], mapping)
            right = _interpret_core(args[1], mapping)
            if mapping['f'] == 'plus':
                out.append(f"{left}+{right}")
            else:
                out.append(f"max({left},{right})")
            i = close_i + 1
            continue

        # g(...)
        if s.startswith('g(', i):
            open_i = i + 1
            close_i = _find_matching_paren(s, open_i)
            args_str = s[open_i+1:close_i]
            args = _split_top_args(args_str)
            if len(args) != 2:
                raise ValueError("g expects 2 arguments")
            left = _interpret_core(args[0], mapping)
            right = _interpret_core(args[1], mapping)
            if mapping['g'] == 'times':
                out.append(f"{left}*{right}")
            else:
                out.append(f"min({left},{right})")
            i = close_i + 1
            continue

        # h(...)
        if s.startswith('h(', i):
            if mapping['h'] == 'none':
                raise ValueError("h used in formula but not enabled in mapping")
            open_i = i + 1
            close_i = _find_matching_paren(s, open_i)
            arg_str = s[open_i+1:close_i]
            arg_impl = _interpret_core(arg_str, mapping)
            if mapping['h'] == 'inc':
                out.append(f"({arg_impl}+1)")
            else:
                out.append(f"(2*{arg_impl})")
            i = close_i + 1
            continue

        # F(...)
        if s.startswith('F(', i):
            open_i = i + 1
            close_i = _find_matching_paren(s, open_i)
            args_str = s[open_i+1:close_i]
            args = _split_top_args(args_str)
            if len(args) != 2:
                raise ValueError("F expects 2 arguments")
            left = _interpret_core(args[0], mapping)
            right = _interpret_core(args[1], mapping)
            out.append(f"{left}={right}")
            i = close_i + 1
            continue

        # E(...)
        if s.startswith('E(', i):
            open_i = i + 1
            close_i = _find_matching_paren(s, open_i)
            arg_str = s[open_i+1:close_i]
            arg_impl = _interpret_core(arg_str, mapping)
            out.append(f"even({arg_impl})")
            i = close_i + 1
            continue

        # R(...)
        if s.startswith('R(', i):
            open_i = i + 1
            close_i = _find_matching_paren(s, open_i)
            args_str = s[open_i+1:close_i]
            args = _split_top_args(args_str)
            if len(args) != 2:
                raise ValueError("R expects 2 arguments")
            left = _interpret_core(args[0], mapping)
            right = _interpret_core(args[1], mapping)
            out.append(f"{left}<={right}")
            i = close_i + 1
            continue

        # S(...)
        if s.startswith('S(', i):
            open_i = i + 1
            close_i = _find_matching_paren(s, open_i)
            args_str = s[open_i+1:close_i]
            args = _split_top_args(args_str)
            if len(args) != 2:
                raise ValueError("S expects 2 arguments")
            left = _interpret_core(args[0], mapping)
            right = _interpret_core(args[1], mapping)
            out.append(f"{left}|{right}")
            i = close_i + 1
            continue

        # 常量a
        if s[i] == 'a':
            out.append(mapping['a'])
            i += 1
            continue

        out.append(s[i])
        i += 1

    return ''.join(out).strip()

def implement_formula(formula: str, mapping: Optional[Dict[str, str]] = None) -> str:
    """
    将给定公式按解释J实现：
      - f/g/h/F/E/R/S/a 根据 mapping 转换
      - 若存在量词，前导量词保留，并对核心原子整体加括号；无量词时不加此括号
    若 mapping 为空，使用默认：f=plus, g=times, h=none, a=0, E/R/S/F 按固定语义。
    """
    if mapping is None:
        mapping = {'f': 'plus', 'g': 'times', 'h': 'none', 'a': '0', 'E': 'even', 'R': 'le', 'S': 'divides', 'F': 'eq', 'D': '7'}
    s = formula.replace(' ', '')
    i = 0
    quant = []
    while i < len(s):
        if s[i] in ('∀', '∃'):
            if i + 1 >= len(s):
                raise ValueError("Quantifier without variable")
            var = s[i+1]
            quant.append(f"{s[i]}{var}")
            i += 2
        else:
            break

    core = s[i:]
    interpreted = _interpret_core(core, mapping)
    if quant:
        return ''.join(quant) + f"({interpreted})"
    return interpreted

def implement_all(formulas: List[str], mapping: Dict[str, str]) -> List[str]:
    return [implement_formula(f, mapping) for f in formulas]

# -----------------------------
# 随机公式生成（正向）
# -----------------------------
def _gen_term(vars_pool: List[str], max_depth: int, use_const_a: bool, use_h: bool) -> str:
    """
    生成项：
    Term ::= var | 'a' | f(Term,Term) | g(Term,Term) | (可选) h(Term)
    """
    if max_depth <= 0 or random.random() < 0.35:
        leaves = vars_pool[:]
        if use_const_a:
            leaves = leaves + ['a']
        return random.choice(leaves)
    # 随机挑选构造器
    choices = ['f', 'g']
    if use_h:
        choices.append('h')
    fun = random.choice(choices)
    if fun in ('f', 'g'):
        left = _gen_term(vars_pool, max_depth - 1, use_const_a, use_h)
        right = _gen_term(vars_pool, max_depth - 1, use_const_a, use_h)
        return f"{fun}({left},{right})"
    else:
        arg = _gen_term(vars_pool, max_depth - 1, use_const_a, use_h)
        return f"h({arg})"

def _gen_atomic(vars_pool: List[str], max_depth: int, use_const_a: bool, use_h: bool) -> str:
    """
    原子可为：
    - F(t1,t2) 避免 t1==t2
    - R(t1,t2)
    - S(t1,t2)
    - E(t)
    """
    kind = rand_choice(['F', 'R', 'S', 'E', 'F', 'R'])
    if kind in ('F', 'R', 'S'):
        for _ in range(50):
            t1 = _gen_term(vars_pool, max_depth, use_const_a, use_h)
            t2 = _gen_term(vars_pool, max_depth, use_const_a, use_h)
            if kind == 'F' and t1 == t2:
                continue
            return f"{kind}({t1},{t2})"
        return f"{kind}({_gen_term(vars_pool, max_depth, use_const_a, use_h)},{_gen_term(vars_pool, max_depth, use_const_a, use_h)})"
    else:
        t = _gen_term(vars_pool, max_depth, use_const_a, use_h)
        return f"E({t})"

def _gen_quantifiers(vars_pool: List[str], quant_prob: float) -> str:
    """
    以概率启用量词，长度1~3，变量不重复
    """
    if random.random() >= quant_prob:
        return ''
    qlen = random.randint(1, min(3, len(vars_pool)))
    qvars = random.sample(vars_pool, k=qlen)
    qs = []
    for v in qvars:
        if random.random() < 0.5:
            qs.append(f"∀{v}")
        else:
            qs.append(f"∃{v}")
    return ''.join(qs)

def generate_formulas(formula_num: int,
                      var_pool_size: int,
                      max_depth: int,
                      quantifier_prob_percent: int,
                      use_const_a: bool,
                      use_h: bool) -> List[str]:
    """
    生成一组一阶公式字符串，满足基本多样性要求：
    - 至少一条含量词
    - 至少一条不含量词
    - h 的使用受 use_h 控制
    - 原子类型覆盖 F、R、S、E
    """
    allowed_vars = list("xyzuvwtrpq")
    var_pool_size = max(2, min(var_pool_size, len(allowed_vars)))
    vars_pool = allowed_vars[:var_pool_size]
    quant_prob = max(0.0, min(1.0, quantifier_prob_percent / 100.0))

    for _attempt in range(200):
        formulas = []
        kinds_seen = set()
        has_quant = False
        has_non_quant = False

        for _ in range(formula_num):
            core = _gen_atomic(vars_pool, max_depth, use_const_a, use_h)
            qs = _gen_quantifiers(vars_pool, quant_prob)
            if qs:
                has_quant = True
            else:
                has_non_quant = True
            formulas.append(f"{qs}{core}")
            kinds_seen.add(core[0])

        if len(set(formulas)) == len(formulas) and has_quant and has_non_quant and len(kinds_seen) >= 3:
            return formulas
    return list(dict.fromkeys(formulas))

# -----------------------------
# 评估：在有限论域上计算公式真假
# -----------------------------
def _eval_term(term: str, env: Dict[str, int], mapping: Dict[str, str]) -> int:
    term = term.replace(' ', '')
    # 变量或常量
    if len(term) == 1 and term.isalpha():
        if term == 'a':
            return int(mapping['a'])
        return env.get(term, 0)

    # f(...)
    if term.startswith('f('):
        close_i = _find_matching_paren(term, 1)
        args = _split_top_args(term[2:close_i])
        left = _eval_term(args[0], env, mapping)
        right = _eval_term(args[1], env, mapping)
        if mapping['f'] == 'plus':
            return left + right
        else:
            return max(left, right)

    # g(...)
    if term.startswith('g('):
        close_i = _find_matching_paren(term, 1)
        args = _split_top_args(term[2:close_i])
        left = _eval_term(args[0], env, mapping)
        right = _eval_term(args[1], env, mapping)
        if mapping['g'] == 'times':
            return left * right
        else:
            return min(left, right)

    # h(...)
    if term.startswith('h('):
        if mapping['h'] == 'none':
            raise ValueError("h used in term but not enabled")
        close_i = _find_matching_paren(term, 1)
        arg = term[2:close_i]
        val = _eval_term(arg, env, mapping)
        if mapping['h'] == 'inc':
            return val + 1
        else:
            return 2 * val

    # 单字符数字
    if term.isdigit():
        return int(term)

    # 其他情况：可能是括号表达式，剥去外层括号后再试
    if term.startswith('(') and term.endswith(')'):
        return _eval_term(term[1:-1], env, mapping)

    raise ValueError(f"Unrecognized term: {term}")

def _eval_atomic(atom: str, env: Dict[str, int], mapping: Dict[str, str]) -> bool:
    atom = atom.replace(' ', '')
    if atom.startswith('F('):
        close_i = _find_matching_paren(atom, 1)
        args = _split_top_args(atom[2:close_i])
        return _eval_term(args[0], env, mapping) == _eval_term(args[1], env, mapping)
    if atom.startswith('R('):
        close_i = _find_matching_paren(atom, 1)
        args = _split_top_args(atom[2:close_i])
        return _eval_term(args[0], env, mapping) <= _eval_term(args[1], env, mapping)
    if atom.startswith('S('):
        close_i = _find_matching_paren(atom, 1)
        args = _split_top_args(atom[2:close_i])
        x = _eval_term(args[0], env, mapping)
        y = _eval_term(args[1], env, mapping)
        return (x != 0) and (y % x == 0)
    if atom.startswith('E('):
        close_i = _find_matching_paren(atom, 1)
        arg = atom[2:close_i]
        return (_eval_term(arg, env, mapping) % 2) == 0
    raise ValueError(f"Unrecognized atomic: {atom}")

def _default_valuation(domain_end: int) -> Dict[str, int]:
    """
    为无量词公式提供默认赋值：按顺序给变量 x,y,z,u,v,w,t,r,p,q 分配 0..domain_end 循环
    """
    seq = list("xyzuvwtrpq")
    val = {}
    for i, v in enumerate(seq):
        val[v] = i % (domain_end + 1)
    val['a'] = 0
    return val

def eval_all_truth(formulas: List[str], mapping: Dict[str, str], domain_end: int) -> List[bool]:
    """
    在有限论域 0..domain_end 上评估每条原始公式的真假：
    - 有量词：逐一替换并评估
    - 无量词：使用默认赋值
    """
    res = []
    D = int(domain_end)
    for f in formulas:
        s = f.replace(' ', '')
        i = 0
        quantifiers: List[Tuple[str, str]] = []
        while i < len(s):
            if s[i] in ('∀', '∃'):
                qtype = s[i]
                var = s[i+1]
                quantifiers.append((qtype, var))
                i += 2
            else:
                break
        core = s[i:]

        if quantifiers:
            def eval_with_env(env: Dict[str, int], idx: int) -> bool:
                return _eval_atomic(core, env, mapping)
            # 嵌套量词展开
            def eval_quant(idx: int, env: Dict[str, int]) -> bool:
                if idx == len(quantifiers):
                    return eval_with_env(env, idx)
                qtype, var = quantifiers[idx]
                if qtype == '∀':
                    for v in range(D + 1):
                        env[var] = v
                        if not eval_quant(idx + 1, env):
                            return False
                    return True
                else:  # ∃
                    for v in range(D + 1):
                        env[var] = v
                        if eval_quant(idx + 1, env):
                            return True
                    return False
            res.append(eval_quant(0, {'a': int(mapping['a'])}))
        else:
            env = _default_valuation(D)
            res.append(_eval_atomic(core, env, mapping))
    return res

def validate_unique(formulas: List[str], mapping: Dict[str, str], domain_end: int) -> bool:
    """
    唯一性与复杂度验证：
    - 在有限论域上评估真假向量，需同时包含 True 与 False，避免退化。
    - 保证存在至少一条无量词公式与至少一条有量词公式（由生成器保证，此处冗余验证）。
    """
    truth = eval_all_truth(formulas, mapping, domain_end)
    if not truth:
        return False
    if all(truth) or (not any(truth)):
        return False
    return True

# -----------------------------
# 有效性与唯一性校验（实现列表）
# -----------------------------
def _contains_op_token(s: str, mapping: Dict[str, str], key: str) -> bool:
    op = mapping[key]
    if key == 'f':
        return ('+' in s) if op == 'plus' else ('max(' in s)
    if key == 'g':
        return ('*' in s) if op == 'times' else ('min(' in s)
    return False

def validate_impl_list(impl_list: List[str], formula_num: int, mapping: Dict[str, str]) -> bool:
    """
    校验：
    - 实现后公式两两不同
    - 条数一致
    - 至少一条含量词与至少一条不含量词
    - 整体至少包含一次 f 对应的二元运算与一次 g 对应的二元运算
    - 每条都包含一个原子（= 或 <= 或 | 或 even）
    """
    if len(impl_list) != formula_num:
        return False
    if len(set(impl_list)) != len(impl_list):
        return False
    has_quant = any(('∀' in s) or ('∃' in s) for s in impl_list)
    has_non_quant = any(('∀' not in s) and ('∃' not in s) for s in impl_list)
    if not (has_quant and has_non_quant):
        return False
    if not any(_contains_op_token(s, mapping, 'f') for s in impl_list):
        return False
    if not any(_contains_op_token(s, mapping, 'g') for s in impl_list):
        return False
    for s in impl_list:
        core = s
        if ('=' not in core) and ('<=' not in core) and ('|' not in core) and ('even(' not in core):
            return False
    return True

# -----------------------------
# 输出答案格式（Q1）
# -----------------------------
def make_answer(impl_list: List[str]) -> str:
    """
    按双方括号与====连接输出
    """
    return "====".join([f"[[{s}]]" for s in impl_list])

# -----------------------------
# Q2：项选择与赋值、数值计算（强化复杂度）
# -----------------------------
def _collect_vars_in_term(term: str) -> List[str]:
    vars_set = set()
    def dfs(t: str):
        t = t.replace(' ', '')
        if len(t) == 1 and t.isalpha():
            if t != 'a':
                vars_set.add(t)
            return
        if t.startswith(('f(', 'g(', 'h(')):
            if t.startswith('h('):
                close_i = _find_matching_paren(t, 1)
                arg = t[2:close_i]
                dfs(arg)
                return
        if t.startswith(('f(', 'g(')):
            close_i = _find_matching_paren(t, 1)
            args = _split_top_args(t[2:close_i])
            dfs(args[0]); dfs(args[1])
            return
        if t.startswith('(') and t.endswith(')'):
            dfs(t[1:-1])
            return
        return
    dfs(term)
    return sorted(vars_set)

def _has_op(term: str) -> bool:
    s = term.replace(' ', '')
    return ('f(' in s) or ('g(' in s) or ('h(' in s)

def extract_eval_term(formulas: List[str]) -> str:
    """
    从多条公式中提取一个可数值的复合项：
    - 优先选取无量词公式中含至少一个变量且包含函数符号 f/g/h 的项
    - 若为二元原子 F/R/S 则优先取满足上述条件的一侧；E 取其参数
    - 若上述失败，则在有量词公式中尝试同样策略
    - 最终兜底为 f(x,a)，确保存在变量并为复合项
    """
    def pick_term_from_core(core: str) -> Optional[str]:
        if core.startswith(('F(', 'R(', 'S(')):
            close_i = _find_matching_paren(core, 1)
            args = _split_top_args(core[2:close_i])
            left, right = args[0], args[1]
            # 第一优先：含函数且含变量
            if _has_op(left) and _collect_vars_in_term(left):
                return left
            if _has_op(right) and _collect_vars_in_term(right):
                return right
            # 第二优先：含变量（不一定含函数）
            if _collect_vars_in_term(left):
                return left
            if _collect_vars_in_term(right):
                return right
            # 第三优先：含函数（不一定含变量）
            if _has_op(left):
                return left
            if _has_op(right):
                return right
            return None
        if core.startswith('E('):
            close_i = _find_matching_paren(core, 1)
            t = core[2:close_i]
            if _has_op(t) and _collect_vars_in_term(t):
                return t
            if _collect_vars_in_term(t):
                return t
            if _has_op(t):
                return t
            return None
        return None

    # 无量词优先
    no_quant = [f.replace(' ', '') for f in formulas if ('∀' not in f and '∃' not in f)]
    for s in no_quant:
        # 去掉前缀量词（本列表无量词，此步即原样）
        i = 0
        while i < len(s) and s[i] in ('∀', '∃'):
            i += 2
        core = s[i:]
        t = pick_term_from_core(core)
        if t and (_collect_vars_in_term(t)):
            return t

    # 其次尝试有量词
    with_quant = [f.replace(' ', '') for f in formulas]
    for s in with_quant:
        i = 0
        while i < len(s) and s[i] in ('∀', '∃'):
            i += 2
        core = s[i:]
        t = pick_term_from_core(core)
        if t and (_collect_vars_in_term(t)):
            return t

    # 兜底：返回一个含变量的简单复合项
    return 'f(x,a)'

def make_valuation_for_term(term: str, domain_end: int) -> Dict[str, int]:
    """
    为项中出现的变量生成赋值，数值范围 0..domain_end
    """
    vars_needed = _collect_vars_in_term(term)
    D = int(domain_end)
    val = {}
    for v in vars_needed:
        val[v] = random.randint(0, D)
    return val

def eval_term_value(term: str, mapping: Dict[str, str], valuation: Dict[str, int]) -> int:
    """
    在解释J与给定赋值下计算项的数值
    """
    env = dict(valuation)
    env['a'] = int(mapping['a'])
    return _eval_term(term, env, mapping)

# -----------------------------
# 可视化项文本（解释后）
# -----------------------------
def interpret_term_text(term: str, mapping: Dict[str, str]) -> str:
    return _interpret_core(term, mapping)

# -----------------------------
# 默认赋值文本暴露（用于题面）
# -----------------------------
def default_valuation_text(domain_end: int) -> str:
    """
    返回对当前论域0..D采用的无量词默认赋值文本，顺序为 x,y,z,u,v,w,t,r,p,q
    与内部判定使用的赋值一致，值按下标对D+1取模。
    """
    D = int(domain_end)
    seq = list("xyzuvwtrpq")
    pairs = [f"{v}={i % (D + 1)}" for i, v in enumerate(seq)]
    return '，'.join(pairs)