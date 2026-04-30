# operation_24_0.py
from typing import List, Dict, Any
import random

def make_mat(lst: List[int], rows: int, cols: int) -> List[List[int]]:
    """
    Convert a flat list of length rows*cols into a rows x cols matrix, row-major.
    """
    if not isinstance(rows, int) or not isinstance(cols, int):
        raise ValueError("rows and cols must be integers")
    if len(lst) != rows * cols:
        raise ValueError("make_mat expects a list of length rows*cols")
    mat = []
    idx = 0
    for _ in range(rows):
        mat.append([int(lst[idx + j]) for j in range(cols)])
        idx += cols
    return mat

def mat_to_str_list(mat: List[List[int]]) -> str:
    """
    Format a matrix into a compact nested list string without spaces, e.g., '[[1,2],[3,4]]'.
    """
    if not isinstance(mat, list) or len(mat) == 0 or not isinstance(mat[0], list):
        raise ValueError("mat_to_str_list expects a 2D list")
    row_strs = []
    for row in mat:
        row_strs.append("[" + ",".join(str(int(x)) for x in row) + "]")
    return "[" + ",".join(row_strs) + "]"

def elementwise_max(a: List[List[int]], b: List[List[int]]) -> List[List[int]]:
    """
    Elementwise maximum of two same-shaped matrices.
    """
    if len(a) != len(b) or len(a[0]) != len(b[0]):
        raise ValueError("Matrices must have the same shape")
    rows, cols = len(a), len(a[0])
    return [[max(int(a[i][j]), int(b[i][j])) for j in range(cols)] for i in range(rows)]

def elementwise_min(a: List[List[int]], b: List[List[int]]) -> List[List[int]]:
    """
    Elementwise minimum of two same-shaped matrices.
    """
    if len(a) != len(b) or len(a[0]) != len(b[0]):
        raise ValueError("Matrices must have the same shape")
    rows, cols = len(a), len(a[0])
    return [[min(int(a[i][j]), int(b[i][j])) for j in range(cols)] for i in range(rows)]

def elementwise_sum(a: List[List[int]], b: List[List[int]]) -> List[List[int]]:
    """
    Elementwise sum of two same-shaped integer matrices.
    """
    if len(a) != len(b) or len(a[0]) != len(b[0]):
        raise ValueError("Matrices must have the same shape")
    rows, cols = len(a), len(a[0])
    return [[int(a[i][j]) + int(b[i][j]) for j in range(cols)] for i in range(rows)]

def elementwise_absdiff(a: List[List[int]], b: List[List[int]]) -> List[List[int]]:
    """
    Elementwise absolute difference of two same-shaped integer matrices.
    """
    if len(a) != len(b) or len(a[0]) != len(b[0]):
        raise ValueError("Matrices must have the same shape")
    rows, cols = len(a), len(a[0])
    return [[abs(int(a[i][j]) - int(b[i][j])) for j in range(cols)] for i in range(rows)]

def pick_ops() -> List[Dict[str, Any]]:
    """
    Randomly choose 2–4 operator specs from the candidate pool.
    Each spec: {'sym': str, 'id': str, 'name': str, 'desc': str, 'priority': int}
    """
    pool = [
        {'sym': '@', 'id': 'max',     'name': '逐元素取大',     'desc': '两个同型矩阵按对应位置取较大值', 'priority': 1},
        {'sym': '&', 'id': 'min',     'name': '逐元素取小',     'desc': '两个同型矩阵按对应位置取较小值', 'priority': 1},
        {'sym': '+', 'id': 'sum',     'name': '逐元素相加',     'desc': '两个同型矩阵按对应位置做整数加法', 'priority': 1},
        {'sym': '^', 'id': 'absdiff', 'name': '逐元素差的绝对值', 'desc': '两个同型矩阵按对应位置做差的绝对值', 'priority': 1},
    ]
    k = random.randint(2, 4)
    ops = random.sample(pool, k)
    sym_order = ['@', '&', '+', '^']
    ops.sort(key=lambda d: sym_order.index(d['sym']))
    return ops

def format_op_block(op_list: List[Dict[str, Any]]) -> str:
    """
    Produce a concise Chinese description for each chosen operator.
    """
    parts = []
    for op in op_list:
        parts.append(f"符号 {op['sym']} 表示{op['name']} 即{op['desc']}")
    return " 且 ".join(parts)

def _random_full_binary_parenthesized(operands: List[str], op_syms: List[str]) -> str:
    """
    Build a fully parenthesized infix expression from given operands using random ops.
    """
    nodes = operands[:]
    while len(nodes) > 1:
        i = random.randint(0, len(nodes) - 2)
        left = nodes[i]
        right = nodes[i + 1]
        op = random.choice(op_syms)
        expr = f"({left} {op} {right})"
        nodes = nodes[:i] + [expr] + nodes[i + 2:]
    return nodes[0]

def gen_expr_from_ops(op_list: List[Dict[str, Any]], mat_count: int) -> str:
    """
    Generate a fully parenthesized expression string using 3..mat_count distinct matrices.
    Ensures at least two operators present.
    """
    if mat_count < 3:
        raise ValueError("mat_count must be at least 3")
    mats = ['A', 'B', 'C', 'D'][:mat_count]
    k = random.randint(3, mat_count)
    operands = random.sample(mats, k)
    op_syms = [d['sym'] for d in op_list]
    return _random_full_binary_parenthesized(operands, op_syms)

def _tokenize_expr(expr: str, valid_ops: List[str]) -> List[str]:
    """
    Tokenize expression into ['(', ')', 'A'..'D', op symbols]. Assumes no invalid chars.
    """
    tokens = []
    i = 0
    while i < len(expr):
        ch = expr[i]
        if ch.isspace():
            i += 1
            continue
        if ch in '()':
            tokens.append(ch)
            i += 1
            continue
        if ch in ['A', 'B', 'C', 'D']:
            tokens.append(ch)
            i += 1
            continue
        if ch in valid_ops:
            tokens.append(ch)
            i += 1
            continue
        raise ValueError(f"Invalid character in expression: {ch}")
    return tokens

def _to_rpn(tokens: List[str], prec: Dict[str, int]) -> List[str]:
    """
    Shunting-yard to convert to Reverse Polish Notation. All ops left-associative.
    """
    output = []
    stack = []
    for t in tokens:
        if t in ['A', 'B', 'C', 'D']:
            output.append(t)
        elif t in prec:
            while stack and stack[-1] in prec and prec[stack[-1]] >= prec[t]:
                output.append(stack.pop())
            stack.append(t)
        elif t == '(':
            stack.append(t)
        elif t == ')':
            while stack and stack[-1] != '(':
                output.append(stack.pop())
            if not stack:
                raise ValueError("Mismatched parentheses")
            stack.pop()
        else:
            raise ValueError(f"Unknown token: {t}")
    while stack:
        top = stack.pop()
        if top in ('(', ')'):
            raise ValueError("Mismatched parentheses at end")
        output.append(top)
    return output

def _apply_op(op_id: str, a: List[List[int]], b: List[List[int]]) -> List[List[int]]:
    if op_id == 'max':
        return elementwise_max(a, b)
    if op_id == 'min':
        return elementwise_min(a, b)
    if op_id == 'sum':
        return elementwise_sum(a, b)
    if op_id == 'absdiff':
        return elementwise_absdiff(a, b)
    raise ValueError("Unknown op id")

def compute_expression_result_str(mats: List[List[List[int]]], expr: str, ops: List[Dict[str, Any]] = None) -> str:
    """
    Compute the result matrix string for the given expression using chosen ops.
    """
    if ops is None:
        raise ValueError("Operator list must be provided for generic expressions")
    prec = {d['sym']: int(d.get('priority', 1)) for d in ops}
    sym2id = {d['sym']: d['id'] for d in ops}
    valid_ops = list(sym2id.keys())
    tokens = _tokenize_expr(expr, valid_ops)
    rpn = _to_rpn(tokens, prec)
    matmap = {'A': mats[0], 'B': mats[1], 'C': mats[2] if len(mats) > 2 else None, 'D': mats[3] if len(mats) > 3 else None}
    stack: List[List[List[int]]] = []
    for t in rpn:
        if t in matmap:
            m = matmap[t]
            if m is None:
                raise ValueError(f"Expression references {t} but corresponding matrix is not provided")
            stack.append(m)
        elif t in valid_ops:
            if len(stack) < 2:
                raise ValueError("Invalid RPN: not enough operands")
            b = stack.pop()
            a = stack.pop()
            op_id = sym2id[t]
            stack.append(_apply_op(op_id, a, b))
        else:
            raise ValueError(f"Unknown RPN token: {t}")
    if len(stack) != 1:
        raise ValueError("Invalid RPN: leftover stack")
    return mat_to_str_list(stack[0])

def sample_matrix_str(rows: int, cols: int) -> str:
    """
    Produce a shape-consistent sample answer string without spaces.
    """
    num = 1
    mat = []
    for _ in range(rows):
        row = []
        for _ in range(cols):
            row.append(num)
            num += 1
        mat.append(row)
    return mat_to_str_list(mat)

def format_matrix_block(a_str: str, b_str: str, c_str: str, d_str: str, n: int) -> str:
    """
    Generate the text segment listing the given matrices up to n.
    """
    parts = []
    if n >= 1:
        parts.append(f"矩阵 A 为 {a_str}")
    if n >= 2:
        parts.append(f"矩阵 B 为 {b_str}")
    if n >= 3:
        parts.append(f"矩阵 C 为 {c_str}")
    if n >= 4:
        parts.append(f"矩阵 D 为 {d_str}")
    if len(parts) == 1:
        return parts[0]
    return " 且 ".join(parts)

# -----------------------
# Preprocess pipeline
# -----------------------

def _clip_mat(mat: List[List[int]], lo: int, hi: int) -> List[List[int]]:
    rows, cols = len(mat), len(mat[0])
    res = []
    for i in range(rows):
        row = []
        for j in range(cols):
            v = int(mat[i][j])
            if v < lo:
                v = lo
            if v > hi:
                v = hi
            row.append(v)
        res.append(row)
    return res

def _add_scalar_mat(mat: List[List[int]], k: int) -> List[List[int]]:
    rows, cols = len(mat), len(mat[0])
    return [[int(mat[i][j]) + int(k) for j in range(cols)] for i in range(rows)]

def _mod_scalar_mat(mat: List[List[int]], m: int) -> List[List[int]]:
    if m <= 0:
        raise ValueError("modulus must be positive")
    rows, cols = len(mat), len(mat[0])
    return [[int(mat[i][j]) % m for j in range(cols)] for i in range(rows)]

def _rev_rows(mat: List[List[int]]) -> List[List[int]]:
    rows, cols = len(mat), len(mat[0])
    return [list(reversed(mat[i])) for i in range(rows)]

def _rev_cols(mat: List[List[int]]) -> List[List[int]]:
    rows, cols = len(mat), len(mat[0])
    res = []
    for i in range(rows):
        res.append(list(mat[rows - 1 - i]))
    return res

def gen_preprocess_spec(rows: int, cols: int, max_entry: int, mat_count: int) -> List[Dict[str, Any]]:
    """
    Generate per-matrix preprocess pipelines. Each is a list of steps:
    - {'op':'add','k':int}
    - {'op':'mod','m':int}
    - {'op':'clip','lo':int,'hi':int}
    - {'op':'rev_rows'}
    - {'op':'rev_cols'}
    """
    names = ['A', 'B', 'C', 'D'][:mat_count]
    spec: List[Dict[str, Any]] = []
    for idx, nm in enumerate(names):
        steps: List[Dict[str, Any]] = []
        step_ct = random.randint(0, 3)  # allow none to three steps
        for _ in range(step_ct):
            choice = random.choice(['add', 'mod', 'clip', 'rev_rows', 'rev_cols'])
            if choice == 'add':
                k = random.randint(-max_entry // 2, max_entry // 2)
                if k == 0 and random.random() < 0.5:
                    k = random.randint(1, max(1, max_entry // 2))
                steps.append({'op': 'add', 'k': int(k)})
            elif choice == 'mod':
                m = random.randint(3, max(4, max_entry + 1))
                steps.append({'op': 'mod', 'm': int(m)})
            elif choice == 'clip':
                lo = random.randint(0, max(0, max_entry // 3))
                hi = random.randint(max(lo, lo + 1), max_entry)
                steps.append({'op': 'clip', 'lo': int(lo), 'hi': int(hi)})
            elif choice == 'rev_rows':
                steps.append({'op': 'rev_rows'})
            elif choice == 'rev_cols':
                steps.append({'op': 'rev_cols'})
        spec.append({'name': nm, 'steps': steps})
    return spec

def format_pre_block(pre_spec: List[Dict[str, Any]]) -> str:
    """
    Human-readable Chinese description of preprocess rules.
    """
    parts: List[str] = []
    for item in pre_spec:
        nm = item['name']
        steps = item['steps']
        if not steps:
            parts.append(f"矩阵 {nm} 无预处理")
            continue
        step_descs: List[str] = []
        for st in steps:
            op = st['op']
            if op == 'add':
                step_descs.append(f"每个元素加上常数 {st['k']}")
            elif op == 'mod':
                step_descs.append(f"每个元素对 {st['m']} 取模")
            elif op == 'clip':
                step_descs.append(f"逐元素裁剪到区间 [{st['lo']},{st['hi']}]")
            elif op == 'rev_rows':
                step_descs.append("将每一行倒序")
            elif op == 'rev_cols':
                step_descs.append("将整矩阵上下倒序")
        parts.append(f"矩阵 {nm} 预处理为 先" + " 再".join(step_descs))
    return " 且 ".join(parts)

def _apply_pre_steps(mat: List[List[int]], steps: List[Dict[str, Any]]) -> List[List[int]]:
    res = [row[:] for row in mat]
    for st in steps:
        op = st['op']
        if op == 'add':
            res = _add_scalar_mat(res, int(st['k']))
        elif op == 'mod':
            res = _mod_scalar_mat(res, int(st['m']))
        elif op == 'clip':
            res = _clip_mat(res, int(st['lo']), int(st['hi']))
        elif op == 'rev_rows':
            res = _rev_rows(res)
        elif op == 'rev_cols':
            res = _rev_cols(res)
        else:
            raise ValueError("Unknown preprocess op")
    return res

def compute_expression_with_pre_result_str(mats: List[List[List[int]]],
                                           expr: str,
                                           ops: List[Dict[str, Any]],
                                           pre_spec: List[Dict[str, Any]]) -> str:
    """
    Apply per-matrix preprocess pipelines, then evaluate expression.
    """
    # mats order corresponds to A,B,C,D
    name2idx = {'A': 0, 'B': 1, 'C': 2, 'D': 3}
    tmats = mats[:]
    tmats = [m if i < len(mats) else None for i, m in enumerate(mats)]
    # ensure we copy to avoid inflight mutation
    tmats2: List[List[List[int]]] = []
    for i in range(len(mats)):
        tmats2.append([row[:] for row in mats[i]])
    # apply preprocess
    for item in pre_spec:
        nm = item['name']
        steps = item['steps']
        idx = name2idx[nm]
        if idx >= len(tmats2) or tmats2[idx] is None:
            continue
        tmats2[idx] = _apply_pre_steps(tmats2[idx], steps)
    return compute_expression_result_str(tmats2, expr, ops)

def verify_unique(mats: List[List[List[int]]],
                  expr: str,
                  ops: List[Dict[str, Any]],
                  pre_spec: List[Dict[str, Any]]) -> bool:
    """
    Verify uniqueness and well-formedness quickly:
    - Ensure expression uses at least 2 operators
    - Evaluate with current ops and with randomized priorities; results must match
    - Ensure no undefined matrices are referenced
    """
    # count operators
    valid_syms = [d['sym'] for d in ops]
    op_count = sum(1 for c in expr if c in valid_syms)
    if op_count < 2:
        raise ValueError("Expression must contain at least two operators")
    res1 = compute_expression_with_pre_result_str(mats, expr, ops, pre_spec)
    # Randomize priorities but same symbols/ids
    ops2 = []
    for d in ops:
        d2 = dict(d)
        d2['priority'] = random.randint(1, 3)
        ops2.append(d2)
    res2 = compute_expression_with_pre_result_str(mats, expr, ops2, pre_spec)
    if res1 != res2:
        raise ValueError("Non-unique evaluation detected")
    return True