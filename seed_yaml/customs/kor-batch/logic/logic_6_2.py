# logic_6_5.py
from typing import List, Any, Tuple
import random

try:
    from z3 import And, Or, Xor, Not, Implies, Sum, If
except Exception:
    # Fallback dummies for import time; platform will provide z3 at runtime
    def And(*args):
        if len(args) == 1 and isinstance(args[0], list):
            return all(args[0])
        return all(args)
    def Or(*args):
        if len(args) == 1 and isinstance(args[0], list):
            return any(args[0])
        return any(args)
    def Xor(*args):
        if len(args) == 1 and isinstance(args[0], list):
            args = args[0]
        cnt = sum(1 for a in args if a)
        return cnt % 2 == 1
    def Not(x): return not x
    def Implies(a, b): return (not a) or b
    def If(c, t, e): return t if c else e
    def Sum(xs):
        try:
            return sum(xs)
        except Exception:
            return 0

try:
    from z3 import is_true
except Exception:
    def is_true(v):
        return bool(v)

# -------------------- Formatting and base ops --------------------

def format_assignment_from_solutions(solutions: List[Any], names: List[str], symbol_dict: Any) -> str:
    """
    将唯一模型格式化输出为 [[A1=1, A2=0, ...]]，名称按字典序。
    """
    if not solutions:
        return '[[]]'
    m = solutions[0]
    pairs = []
    for nm in sorted(names):
        try:
            zsym = symbol_dict[nm]
        except Exception:
            zsym = symbol_dict.__getitem__(nm)
        try:
            val = m.evaluate(zsym, model_completion=True)
            v = 1 if is_true(val) else 0
        except Exception:
            try:
                v = 1 if is_true(zsym) else 0
            except Exception:
                v = 0
        pairs.append(f'{nm}={v}')
    return '[[' + ', '.join(pairs) + ']]'

def bool_op_pair(op: str, a: Any, b: Any):
    """
    二元布尔运算生成器：
    - xor: 异或
    - imp: 蕴含 a -> b
    - iff: 等价 a <-> b
    - nand: 非与  not(a and b)
    - and: 与
    - or: 或
    """
    op = (op or '').lower()
    if op == 'xor':
        return Xor(a, b)
    if op == 'imp':
        return Implies(a, b)
    if op == 'iff':
        return And(Implies(a, b), Implies(b, a))
    if op == 'nand':
        return Not(And(a, b))
    if op == 'and':
        return And(a, b)
    if op == 'or':
        return Or(a, b)
    return Xor(a, b)

def pair_op_desc(op: str) -> str:
    """
    将二元运算转为中文描述。
    """
    m = {
        'xor': '异或 即恰有一个为真',
        'imp': '蕴含 即若前者真则后者也真',
        'iff': '等价 即二者真假相同',
        'nand': '非与 即不能同时为真',
        'and': '与 即二者都为真',
        'or': '或 即至少一个为真',
    }
    return m.get((op or '').lower(), '异或 即恰有一个为真')

def _bsum(arr: List[Any]):
    """将布尔数组转为计数表达式"""
    return Sum([If(x, 1, 0) for x in arr])

def bool_op_triple(op: str, a: Any, b: Any, c: Any):
    """
    三元布尔运算生成器：
    - one: 恰好一个为真
    - two: 恰好两个为真
    - odd: 奇数个为真
    - all: 全真
    - none: 全假
    """
    op = (op or '').lower()
    if op == 'one':
        return _bsum([a, b, c]) == 1
    if op == 'two':
        return _bsum([a, b, c]) == 2
    if op == 'odd':
        return Xor(a, b, c)
    if op == 'all':
        return And(a, b, c)
    if op == 'none':
        return And(Not(a), Not(b), Not(c))
    return Xor(a, b, c)

def triple_op_desc(op: str) -> str:
    """
    将三元运算转为中文描述。
    """
    m = {
        'one': '恰好一个为真',
        'two': '恰好两个为真',
        'odd': '奇数个为真',
        'all': '三者全真',
        'none': '三者全假',
    }
    return m.get((op or '').lower(), '奇数个为真')

def sym_key(sym_dict: Any, sym: Any) -> str:
    """
    返回给定符号对应的人类可读键（命题名），优先用映射，失败则解析Z3符号名去前缀。
    """
    try:
        for k in sym_dict:
            try:
                v = sym_dict[k]
            except Exception:
                v = sym_dict.__getitem__(k)
            try:
                vname = None
                sname = None
                try:
                    vname = v.decl().name()
                except Exception:
                    vname = str(v)
                try:
                    sname = sym.decl().name()
                except Exception:
                    sname = str(sym)
                if vname == sname:
                    return str(k) if not isinstance(k, tuple) else ','.join(str(x) for x in k)
            except Exception:
                pass
    except Exception:
        pass
    try:
        raw = sym.decl().name()
    except Exception:
        raw = str(sym)
    for prefix in ('p_s_', 'names_s_', 'v_'):
        if raw.startswith(prefix):
            return raw[len(prefix):]
    if '_' in raw:
        return raw.split('_')[-1]
    return raw

# -------------------- Global cardinality helpers --------------------

def sample_cardinality(p_num: int) -> Tuple[str, int, int]:
    """
    随机生成全局计数约束类型与参数：
    - exact: Sum == a
    - atleast: Sum >= a
    - atmost: Sum <= a
    - range: a <= Sum <= b
    a,b 在 [1, p_num - 1] 内随机，避免平凡约束。
    """
    assert p_num >= 3
    ctype = random.choice(['exact', 'atleast', 'atmost', 'range'])
    lo = 1
    hi = max(2, p_num - 1)
    a = random.randint(lo, hi)
    b = a
    if ctype == 'range':
        a = random.randint(lo, max(lo, hi - 1))
        b = random.randint(a, hi)
        if b < a:
            a, b = b, a
    return (ctype, a, b)

def cardinality_expr(sum_expr: Any, ctype: str, a: int, b: int):
    """
    由计数类型和参数生成Z3约束表达式。
    """
    ctype = (ctype or '').lower()
    if ctype == 'exact':
        return sum_expr == a
    if ctype == 'atleast':
        return sum_expr >= a
    if ctype == 'atmost':
        return sum_expr <= a
    if ctype == 'range':
        return And(sum_expr >= a, sum_expr <= b)
    return sum_expr == a

def cardinality_text(ctype: str, a: int, b: int) -> str:
    """
    将计数约束转为中文描述。
    """
    ctype = (ctype or '').lower()
    if ctype == 'exact':
        return f'恰有 {a} 个命题为真'
    if ctype == 'atleast':
        return f'至少有 {a} 个命题为真'
    if ctype == 'atmost':
        return f'至多有 {a} 个命题为真'
    if ctype == 'range':
        return f'为真的命题个数在 {a} 到 {b} 之间'
    return f'恰有 {a} 个命题为真'

# -------------------- New advanced composite constraints --------------------

def sample_parity() -> str:
    """
    随机选择全局奇偶性约束，odd 或 even。
    """
    return random.choice(['odd', 'even'])

def sample_half_diff(p_num: int) -> int:
    """
    左右两半的为真数量差的目标值（绝对值），取 0 或 1，平衡与轻微不平衡。
    """
    return random.choice([0, 1])

def _xor_all(xs: List[Any]):
    """
    以二元折叠方式实现 n 元异或，兼容仅支持 2~3 参的 Xor。
    """
    if not xs:
        return False
    res = xs[0]
    for x in xs[1:]:
        res = Xor(res, x)
    return res

def parity_all_expr(names: List[str], symbol_dict: Any, parity: str):
    """
    基于异或的全局奇偶性约束：
    - odd: 所有命题异或结果为 True （等价于为真数量为奇数）
    - even: 所有命题异或结果为 False （等价于为真数量为偶数）
    """
    xs = []
    for nm in names:
        try:
            xs.append(symbol_dict[nm])
        except Exception:
            xs.append(symbol_dict.__getitem__(nm))
    if not xs:
        return True
    expr = _xor_all(xs)
    if (parity or '').lower() == 'odd':
        return expr
    return Not(expr)

def parity_count_desc(parity: str) -> str:
    """
    全局奇偶性中文描述。
    """
    parity = (parity or '').lower()
    if parity == 'odd':
        return '奇数'
    if parity == 'even':
        return '偶数'
    return '奇数'

def half_diff_expr(names: List[str], symbol_dict: Any, d: int):
    """
    将命题按名称字典序升序排列后均分为左右两半，左右两半中为真的数量的差的绝对值等于 d。
    实现上先对 names 做排序，然后再按排序结果切分。
    """
    n_sorted = sorted(names)
    n = len(n_sorted)
    mid = n // 2
    left_syms = []
    right_syms = []
    for i, nm in enumerate(n_sorted):
        sym = symbol_dict[nm] if hasattr(symbol_dict, '__getitem__') else symbol_dict.__getitem__(nm)
        if i < mid:
            left_syms.append(sym)
        else:
            right_syms.append(sym)
    lsum = _bsum(left_syms)
    rsum = _bsum(right_syms)
    return Or(lsum - rsum == d, rsum - lsum == d)

def block_compare_expr(op: str, a: Any, b: Any, c: Any, d: Any):
    """
    比较两组各两个命题的为真数量：
    - eq: 等于
    - gt: 前组严格多于后组
    - lt: 前组严格少于后组
    """
    left = _bsum([a, b])
    right = _bsum([c, d])
    op = (op or '').lower()
    if op == 'eq':
        return left == right
    if op == 'gt':
        return left > right
    if op == 'lt':
        return left < right
    return left == right

def block_compare_desc(op: str) -> str:
    m = {
        'eq': '前后两组为真的数量相等',
        'gt': '前组为真的数量严格多于后组',
        'lt': '前组为真的数量严格少于后组',
    }
    return m.get((op or '').lower(), '前后两组为真的数量相等')

def chain_implies_xor_expr(a: Any, b: Any, c: Any):
    """
    条件异或规则：若 a 为真，则 b 与 c 中恰有一个为真；若 a 为假，不作要求。
    """
    return Implies(a, Xor(b, c))