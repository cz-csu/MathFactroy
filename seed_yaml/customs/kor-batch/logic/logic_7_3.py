# logic_7_0.py
# -*- coding: utf-8 -*-

from typing import List, Dict

def build_f_expr(template_idx: int, a: int, b: int, c: int) -> str:
    """
    Build the string expression for f(x,y) based on a template index and coefficients.
    Templates:
      0: x+y+c
      1: a*x+b*y+c
      2: x-y+c
    """
    if template_idx == 0:
        return f'x+y+{c}'
    elif template_idx == 1:
        return f'{a}*x+{b}*y+{c}'
    elif template_idx == 2:
        return f'x-y+{c}'
    return f'{a}*x+{b}*y+{c}'


def build_g_expr(template_idx: int, a: int, b: int, c: int) -> str:
    """
    Build the string expression for g(x,y) based on a template index and coefficients.
    Templates:
      0: x*y
      1: a*x+b*y+c
      2: x+y
    """
    if template_idx == 0:
        return 'x*y'
    elif template_idx == 1:
        return f'{a}*x+{b}*y+{c}'
    elif template_idx == 2:
        return 'x+y'
    return f'{a}*x+{b}*y+{c}'


def build_h_expr(template_idx: int, f_expr: str, g_expr: str) -> str:
    """
    Build the string expression for h(x,y) using f and g (composition or arithmetic).
    Templates:
      0: f(x, g(x,y))
      1: g(f(x,y), y)
      2: f(x,y) + g(x,y)
      3: f(x,y) - g(x,y)
    """
    if template_idx == 0:
        return 'f(x, g(x,y))'
    elif template_idx == 1:
        return 'g(f(x,y), y)'
    elif template_idx == 2:
        return '(f(x,y)) + (g(x,y))'
    elif template_idx == 3:
        return '(f(x,y)) - (g(x,y))'
    return 'f(x, g(x,y))'


def semantics_desc(rtype_idx: int, mod_m: int) -> str:
    """
    Return a Chinese description of the binary relation F(u,v) and clarify quantifier domain.
    For rtype_idx == 6 (u%v==0)，当 v 为 0 时按 假 处理，避免未定义。
    """
    if rtype_idx == 0:
        base = 'F 表示二元关系 等于 即 F(u,v) 断言 u=v'
    elif rtype_idx == 1:
        base = 'F 表示二元关系 小于 即 F(u,v) 断言 u<v'
    elif rtype_idx == 2:
        base = 'F 表示二元关系 大于 即 F(u,v) 断言 u>v'
    elif rtype_idx == 3:
        base = 'F 表示二元关系 不小于 即 F(u,v) 断言 u>=v'
    elif rtype_idx == 4:
        base = 'F 表示二元关系 不大于 即 F(u,v) 断言 u<=v'
    elif rtype_idx == 5:
        base = f'F 表示二元关系 模 {mod_m} 同余 即 F(u,v) 断言 (u%{mod_m})==(v%{mod_m})'
    elif rtype_idx == 6:
        base = 'F 表示二元关系 能被第二参整除 即 F(u,v) 断言 u%v==0 当 v 为 0 时判为假'
    else:
        base = 'F 的语义未定义'
    return base + ' 量词变量取值均限定在 E 中'


def relation_apply(u_expr: str, v_expr: str, rtype_idx: int, mod_m: int) -> str:
    """
    Build relation body string from u_expr and v_expr according to rtype_idx.
    The result does not include outer [[ ]] or quantifier wrappers.
    """
    if rtype_idx == 0:
        return f'({u_expr})=({v_expr})'
    if rtype_idx == 1:
        return f'({u_expr})<({v_expr})'
    if rtype_idx == 2:
        return f'({u_expr})>({v_expr})'
    if rtype_idx == 3:
        return f'({u_expr})>=({v_expr})'
    if rtype_idx == 4:
        return f'({u_expr})<=({v_expr})'
    if rtype_idx == 5:
        return f'(({u_expr})%{mod_m})==(({v_expr})%{mod_m})'
    if rtype_idx == 6:
        return f'({u_expr})%({v_expr})==0'
    return f'({u_expr})=({v_expr})'


def _q_tokens_q1(idx: int):
    # 0: forall x forall y
    # 1: exists x exists y
    # 2: forall x exists y
    # 3: exists x forall y
    if idx == 0:
        return ['forall x', 'forall y']
    if idx == 1:
        return ['exists x', 'exists y']
    if idx == 2:
        return ['forall x', 'exists y']
    if idx == 3:
        return ['exists x', 'forall y']
    return ['forall x', 'forall y']


def _q_tokens_q2(idx: int, right_idx: int):
    """
    命题二的量词生成，严格与命题体一致：
    - 当右参数为 z（right_idx==0）时，量词必须包含 exists z；
    - 当右参数不为 z 时，量词不得包含 z；
    四种模式确保多样化与可能的混合量词。
    """
    if right_idx == 0:
        patterns = [
            ['forall x', 'forall y', 'exists z'],
            ['exists x', 'forall y', 'exists z'],
            ['forall x', 'exists y', 'exists z'],
            ['exists x', 'exists y', 'exists z'],
        ]
    else:
        patterns = [
            ['forall x', 'forall y'],
            ['exists x', 'forall y'],
            ['forall x', 'exists y'],
            ['exists x', 'exists y'],
        ]
    i = idx % 4
    return patterns[i]


def _q_tokens_q3(idx: int):
    # ensure exists z always present
    # 0: forall x forall y exists z
    # 1: exists x forall y exists z
    # 2: forall x exists y exists z
    # 3: exists x exists y exists z
    if idx == 0:
        return ['forall x', 'forall y', 'exists z']
    if idx == 1:
        return ['exists x', 'forall y', 'exists z']
    if idx == 2:
        return ['forall x', 'exists y', 'exists z']
    if idx == 3:
        return ['exists x', 'exists y', 'exists z']
    return ['forall x', 'forall y', 'exists z']


def _wrap_with_quantifiers(body: str, tokens) -> str:
    prefix = ' '.join(tokens)
    return f'[[{prefix}({body})]]'


def format_function_text(name: str, expr: str) -> str:
    """
    Format a Chinese text for function definition, without quotes.
    """
    return f'{name}(x,y) 定义为 {expr}'


def _q1_arg_name(idx: int) -> str:
    return 'f(x,y)' if idx == 0 else 'g(x,y)'


def _q1_arg_expr(idx: int, f_expr: str, g_expr: str) -> str:
    return 'f(x,y)' if idx == 0 else 'g(x,y)'


def _q2_right_name(idx: int) -> str:
    return ['z', 'x', 'y', 'f(x,y)'][idx if 0 <= idx <= 3 else 0]


def _q2_right_expr(idx: int) -> str:
    if idx == 0:
        return 'z'
    if idx == 1:
        return 'x'
    if idx == 2:
        return 'y'
    if idx == 3:
        return 'f(x,y)'
    return 'z'


def build_q1_instruction(q_idx: int, u_idx: int, v_idx: int) -> str:
    """
    命题一文本：如 forall x exists y F(f(x,y), g(x,y))
    """
    qt = _q_tokens_q1(q_idx)
    u_name = _q1_arg_name(u_idx)
    v_name = _q1_arg_name(v_idx)
    body = f'F({u_name}, {v_name})'
    return f'命题一 为 {" ".join(qt)} {body}'


def build_q2_instruction(q_idx: int, right_idx: int) -> str:
    """
    命题二文本：如 forall x forall y exists z F(g(x,y), z) 或（无 z 时）exists x forall y F(g(x,y), x)
    """
    tokens = _q_tokens_q2(q_idx, right_idx)
    rname = _q2_right_name(right_idx)
    body = f'F(g(x,y), {rname})'
    return f'命题二 为 {" ".join(tokens)} {body}'


def build_q3_instruction(q_idx: int, left_idx: int) -> str:
    """
    命题三文本：如 forall x exists y exists z F(h(x,y), z)
    """
    tokens = _q_tokens_q3(q_idx)
    lname = 'f(x,y)' if left_idx == 0 else 'h(x,y)'
    body = f'F({lname}, z)'
    return f'命题三 为 {" ".join(tokens)} {body}'


def _safe_eval_arith(expr: str, env: Dict[str, int]) -> int:
    """
    Safely evaluate a simple arithmetic expression over x,y using +,-,*,%, parentheses and integers.
    expr examples: 'x+y+2', 'a*x+b*y+c' (but we only pass x,y and numbers here).
    """
    return eval(expr, {'__builtins__': None}, env)


def _eval_f(x: int, y: int, f_expr: str) -> int:
    return int(_safe_eval_arith(f_expr, {'x': x, 'y': y}))


def _eval_g(x: int, y: int, g_expr: str) -> int:
    return int(_safe_eval_arith(g_expr, {'x': x, 'y': y}))


def _eval_h(x: int, y: int, f_expr: str, g_expr: str, h_expr: str) -> int:
    if h_expr == 'f(x, g(x,y))':
        gy = _eval_g(x, y, g_expr)
        return _eval_f(x, gy, f_expr)
    elif h_expr == 'g(f(x,y), y)':
        fx = _eval_f(x, y, f_expr)
        # reuse g_expr with x replaced by fx, y unchanged
        return _safe_eval_arith('x*y', {'x': fx, 'y': y}) if g_expr == 'x*y' else _safe_eval_arith(g_expr, {'x': fx, 'y': y})
    elif h_expr == '(f(x,y)) + (g(x,y))':
        return _eval_f(x, y, f_expr) + _eval_g(x, y, g_expr)
    elif h_expr == '(f(x,y)) - (g(x,y))':
        return _eval_f(x, y, f_expr) - _eval_g(x, y, g_expr)
    gy = _eval_g(x, y, g_expr)
    return _eval_f(x, gy, f_expr)


def _term_value(name: str, x: int, y: int, z: int, f_expr: str, g_expr: str, h_expr: str) -> int:
    if name == 'x':
        return x
    if name == 'y':
        return y
    if name == 'z':
        return z
    if name == 'f(x,y)':
        return _eval_f(x, y, f_expr)
    if name == 'g(x,y)':
        return _eval_g(x, y, g_expr)
    if name == 'h(x,y)':
        return _eval_h(x, y, f_expr, g_expr, h_expr)
    return x


def _relation_holds(u: int, v: int, rtype_idx: int, mod_m: int) -> bool:
    if rtype_idx == 0:
        return u == v
    if rtype_idx == 1:
        return u < v
    if rtype_idx == 2:
        return u > v
    if rtype_idx == 3:
        return u >= v
    if rtype_idx == 4:
        return u <= v
    if rtype_idx == 5:
        return (u % mod_m) == (v % mod_m)
    if rtype_idx == 6:
        if v == 0:
            return False
        return (u % v) == 0
    return u == v


def _eval_statement(tokens: List[str], u_term: str, v_term: str,
                    L: int, U: int, rtype_idx: int, mod_m: int,
                    f_expr: str, g_expr: str, h_expr: str) -> bool:
    """
    Evaluate quantified statement: tokens is like ['forall x','exists y','exists z'] etc.
    """
    dom = list(range(L, U + 1))

    def rec(i: int, env: Dict[str, int]) -> bool:
        if i == len(tokens):
            x = env.get('x', 0)
            y = env.get('y', 0)
            z = env.get('z', 0)
            u = _term_value(u_term, x, y, z, f_expr, g_expr, h_expr)
            v = _term_value(v_term, x, y, z, f_expr, g_expr, h_expr)
            return _relation_holds(u, v, rtype_idx, mod_m)

        t = tokens[i]
        parts = t.split(' ')
        if len(parts) != 2:
            return False
        q, var = parts
        if q == 'forall':
            for val in dom:
                env[var] = val
                if not rec(i + 1, env.copy()):
                    return False
            return True
        else:
            for val in dom:
                env[var] = val
                if rec(i + 1, env.copy()):
                    return True
            return False

    return rec(0, {})


def render_q1(f_expr: str, g_expr: str, rtype_idx: int, mod_m: int,
              q_idx: int, u_idx: int, v_idx: int) -> str:
    u = _q1_arg_expr(u_idx, f_expr, g_expr)
    v = _q1_arg_expr(v_idx, f_expr, g_expr)
    body = relation_apply(u, v, rtype_idx, mod_m)
    tokens = _q_tokens_q1(q_idx)
    return _wrap_with_quantifiers(body, tokens)


def render_q2(g_expr: str, rtype_idx: int, mod_m: int,
              q_idx: int, right_idx: int) -> str:
    left = 'g(x,y)'
    right = _q2_right_expr(right_idx)
    body = relation_apply(left, right, rtype_idx, mod_m)
    tokens = _q_tokens_q2(q_idx, right_idx)
    return _wrap_with_quantifiers(body, tokens)


def render_q3(f_expr: str, h_expr: str, rtype_idx: int, mod_m: int, q_idx: int, left_idx: int) -> str:
    left = 'f(x,y)' if left_idx == 0 else 'h(x,y)'
    body = relation_apply(left, 'z', rtype_idx, mod_m)
    tokens = _q_tokens_q3(q_idx)
    return _wrap_with_quantifiers(body, tokens)


def truth_q1(L: int, U: int, f_expr: str, g_expr: str, h_expr: str,
             rtype_idx: int, mod_m: int, q_idx: int, u_idx: int, v_idx: int) -> str:
    tokens = _q_tokens_q1(q_idx)
    u = _q1_arg_expr(u_idx, f_expr, g_expr)
    v = _q1_arg_expr(v_idx, f_expr, g_expr)
    val = _eval_statement(tokens, u, v, L, U, rtype_idx, mod_m, f_expr, g_expr, h_expr)
    return '[[True]]' if val else '[[False]]'


def truth_q2(L: int, U: int, f_expr: str, g_expr: str, h_expr: str,
             rtype_idx: int, mod_m: int, q_idx: int, right_idx: int) -> str:
    tokens = _q_tokens_q2(q_idx, right_idx)
    u = 'g(x,y)'
    v = _q2_right_expr(right_idx)
    val = _eval_statement(tokens, u, v, L, U, rtype_idx, mod_m, f_expr, g_expr, h_expr)
    return '[[True]]' if val else '[[False]]'


def truth_q3(L: int, U: int, f_expr: str, g_expr: str, h_expr: str,
             rtype_idx: int, mod_m: int, q_idx: int, left_idx: int) -> str:
    tokens = _q_tokens_q3(q_idx)
    u = 'f(x,y)' if left_idx == 0 else 'h(x,y)'
    v = 'z'
    val = _eval_statement(tokens, u, v, L, U, rtype_idx, mod_m, f_expr, g_expr, h_expr)
    return '[[True]]' if val else '[[False]]'


def validate_answer_string(s: str) -> bool:
    """
    Check that the answer is a standardized string in [[...]] format.
    """
    if not isinstance(s, str):
        return False
    if not (s.startswith('[[') and s.endswith(']]')):
        return False
    inner = s[2:-2].strip()
    return len(inner) > 0


def validate_answer_boolean_string(s: str) -> bool:
    """
    Check that the answer is exactly [[True]] or [[False]].
    """
    return s in ('[[True]]', '[[False]]')


def _has_mixed_quantification(tokens: List[str]) -> bool:
    kinds = set()
    for t in tokens:
        parts = t.split(' ')
        if len(parts) == 2:
            kinds.add(parts[0])
    return ('forall' in kinds) and ('exists' in kinds)


def _extract_quant_vars(tokens: List[str]) -> set:
    vs = set()
    for t in tokens:
        parts = t.split(' ')
        if len(parts) == 2 and parts[0] in ('forall', 'exists'):
            vs.add(parts[1])
    return vs


def _vars_in_terms(u_term: str, v_term: str) -> set:
    used = set()
    for v in ('x', 'y', 'z'):
        if v in u_term or v in v_term:
            used.add(v)
    return used


def uniqueness_guard(f_expr: str, g_expr: str, h_expr: str, rtype_idx: int, mod_m: int,
                     q1_quant_idx: int, q1_u_idx: int, q1_v_idx: int,
                     q2_quant_idx: int, q2_right_idx: int,
                     q3_quant_idx: int, q3_left_idx: int,
                     L: int = 0, U: int = 1) -> bool:
    """
    Quality guard:
    - idempotence of renderers
    - three statement strings pairwise distinct
    - non-triviality: q1 must compare different terms; f and g must differ
    - depth: at least one statement uses mixed quantifiers (forall and exists coexist)
    - every quantified variable must appear in the body (no unused quantified variables)
    - at least one statement must explicitly involve h (require q3_left_idx == 1)
    - truth diversity: not all three statements share the same truth value
    - anti-tautology: disallow the divisibility relation to avoid exists z picking z=1
    """
    # quick anti-tautology filter for divisibility
    if rtype_idx == 6:
        return False

    # statement strings (for stability checks)
    s1 = render_q1(f_expr, g_expr, rtype_idx, mod_m, q1_quant_idx, q1_u_idx, q1_v_idx)
    s2 = render_q2(g_expr, rtype_idx, mod_m, q2_quant_idx, q2_right_idx)
    s3 = render_q3(f_expr, h_expr, rtype_idx, mod_m, q3_quant_idx, q3_left_idx)
    idem_ok = (s1 == render_q1(f_expr, g_expr, rtype_idx, mod_m, q1_quant_idx, q1_u_idx, q1_v_idx)) and \
              (s2 == render_q2(g_expr, rtype_idx, mod_m, q2_quant_idx, q2_right_idx)) and \
              (s3 == render_q3(f_expr, h_expr, rtype_idx, mod_m, q3_quant_idx, q3_left_idx))
    distinct_text = (s1 != s2) and (s1 != s3) and (s2 != s3)

    # non-triviality & depth
    nontrivial_q1 = (q1_u_idx != q1_v_idx)
    fg_diff = (f_expr.strip() != g_expr.strip())
    mix_ok = _has_mixed_quantification(_q_tokens_q1(q1_quant_idx)) or \
             _has_mixed_quantification(_q_tokens_q2(q2_quant_idx, q2_right_idx)) or \
             _has_mixed_quantification(_q_tokens_q3(q3_quant_idx))

    # quantified variable usage check
    # q1
    q1_tokens = _q_tokens_q1(q1_quant_idx)
    q1_quant_vars = _extract_quant_vars(q1_tokens)
    q1_used_vars = _vars_in_terms(_q1_arg_expr(q1_u_idx, f_expr, g_expr),
                                  _q1_arg_expr(q1_v_idx, f_expr, g_expr))
    q1_use_ok = q1_quant_vars.issubset(q1_used_vars)
    # q2
    q2_tokens = _q_tokens_q2(q2_quant_idx, q2_right_idx)
    q2_quant_vars = _extract_quant_vars(q2_tokens)
    q2_used_vars = _vars_in_terms('g(x,y)', _q2_right_expr(q2_right_idx))
    q2_use_ok = q2_quant_vars.issubset(q2_used_vars)
    # q3
    q3_tokens = _q_tokens_q3(q3_quant_idx)
    q3_quant_vars = _extract_quant_vars(q3_tokens)
    q3_used_vars = _vars_in_terms(('f(x,y)' if q3_left_idx == 0 else 'h(x,y)'), 'z')
    q3_use_ok = q3_quant_vars.issubset(q3_used_vars)

    use_ok = q1_use_ok and q2_use_ok and q3_use_ok

    # ensure h appears in at least one statement (here via q3 left choice)
    h_included = (q3_left_idx == 1)

    # truth diversity
    val1 = _eval_statement(q1_tokens,
                           _q1_arg_expr(q1_u_idx, f_expr, g_expr),
                           _q1_arg_expr(q1_v_idx, f_expr, g_expr),
                           L, U, rtype_idx, mod_m, f_expr, g_expr, h_expr)
    val2 = _eval_statement(q2_tokens, 'g(x,y)', _q2_right_expr(q2_right_idx),
                           L, U, rtype_idx, mod_m, f_expr, g_expr, h_expr)
    val3 = _eval_statement(q3_tokens, ('f(x,y)' if q3_left_idx == 0 else 'h(x,y)'), 'z',
                           L, U, rtype_idx, mod_m, f_expr, g_expr, h_expr)
    truth_diverse = len({val1, val2, val3}) >= 2

    return idem_ok and distinct_text and nontrivial_q1 and fg_diff and mix_ok and use_ok and h_included and truth_diverse