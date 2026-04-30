# operation_22_0.py
# Custom operator functions used by the YAML spec for generating and solving the problem.

import random
from fractions import Fraction

def _rand_nonzero_int(low_abs=1, high_abs=9):
    """Return a non-zero integer with absolute value in [low_abs, high_abs]."""
    assert low_abs >= 1 and high_abs >= low_abs
    val = random.randint(low_abs, high_abs)
    return val if random.choice([True, False]) else -val

def _choose_term_types(allow_cross=True, allow_frac=True, allow_pure_y=True):
    """
    Decide a pool of term types to sample from.
    Types:
      - 'x_pow'   : a*x^p
      - 'xy_pow'  : a*x^p*y^q
      - 'frac'    : a*x^p / y^k
      - 'y_pow'   : a*y^q
    """
    base = ['x_pow']
    if allow_cross:
        base.append('xy_pow')
    if allow_frac:
        base.append('frac')
    if allow_pure_y:
        base.append('y_pow')
    pool = []
    for t in base:
        if t == 'x_pow':
            pool += [t] * 4
        elif t == 'xy_pow':
            pool += [t] * 3
        elif t == 'frac':
            pool += [t] * 3
        elif t == 'y_pow':
            pool += [t] * 2
    return pool

def _gen_term(term_type, coeff_abs_max, x_exp_max, y_exp_max, denom_exp_max):
    """Generate a single term dict with the given type and parameter ranges."""
    a = _rand_nonzero_int(1, coeff_abs_max)
    if term_type == 'x_pow':
        p = random.randint(1, x_exp_max)
        return {'type': 'x_pow', 'a': a, 'px': p}
    elif term_type == 'xy_pow':
        p = random.randint(1, x_exp_max)
        q = random.randint(1, y_exp_max)
        return {'type': 'xy_pow', 'a': a, 'px': p, 'qy': q}
    elif term_type == 'frac':
        p = random.randint(1, x_exp_max)
        k = random.randint(1, denom_exp_max)
        return {'type': 'frac', 'a': a, 'px': p, 'ky': k}
    elif term_type == 'y_pow':
        q = random.randint(1, y_exp_max)
        return {'type': 'y_pow', 'a': a, 'qy': q}
    else:
        p = random.randint(1, x_exp_max)
        return {'type': 'x_pow', 'a': a, 'px': p}

def _render_text_expr(terms):
    """
    Render expression to plain text used in the problem statement, e.g., '2x^3+x^2*y-3/y^2'.
    Terms given in original term dicts before differentiation:
      - x_pow: a*x^p
      - xy_pow: a*x^p*y^q
      - frac: a*x^p/y^k
      - y_pow: a*y^q
    """
    parts = []
    for idx, t in enumerate(terms):
        a = t['a']
        sign = '+' if a > 0 else '-'
        absv = abs(a)

        def coef_str(absv, has_symbol):
            if has_symbol:
                return '' if absv == 1 else str(absv)
            return str(absv)

        if t['type'] == 'x_pow':
            p = t['px']
            body = 'x' if p == 1 else f'x^{p}'
            token = coef_str(absv, True) + body
        elif t['type'] == 'xy_pow':
            p = t['px']
            q = t['qy']
            xpart = 'x' if p == 1 else f'x^{p}'
            ypart = 'y' if q == 1 else f'y^{q}'
            token = coef_str(absv, True) + xpart + '*' + ypart
        elif t['type'] == 'frac':
            p = t['px']
            k = t['ky']
            num = 'x' if p == 1 else f'x^{p}'
            den = 'y' if k == 1 else f'y^{k}'
            token = coef_str(absv, True) + num + '/' + den
        elif t['type'] == 'y_pow':
            q = t['qy']
            ypart = 'y' if q == 1 else f'y^{q}'
            token = coef_str(absv, True) + ypart
        else:
            continue

        if idx == 0:
            parts.append(token if a > 0 else '-' + token)
        else:
            parts.append(sign + token)
    return ''.join(parts) if parts else '0'

def _differentiate_terms_wrt_x(terms):
    """
    Compute d/dx for the generated term list (original, not combined).
    Return derivative terms in standardized dicts:
      - const : {'type':'const','a':c}
      - yt    : {'type':'yt','a':c,'qy':q}
      - plain : {'type':'plain','a':c,'px':p}
      - cross : {'type':'cross','a':c,'px':p,'qy':q}
      - frac  : {'type':'frac','a':c,'px':p,'ky':k}
    """
    deriv = []
    for t in terms:
        a = t['a']
        if t['type'] == 'x_pow':
            p = t['px']
            c = a * p
            new_p = p - 1
            if new_p == 0:
                deriv.append({'type': 'const', 'a': c})
            else:
                deriv.append({'type': 'plain', 'a': c, 'px': new_p})
        elif t['type'] == 'xy_pow':
            p = t['px']
            q = t['qy']
            c = a * p
            new_p = p - 1
            if new_p == 0:
                deriv.append({'type': 'yt', 'a': c, 'qy': q})
            else:
                deriv.append({'type': 'cross', 'a': c, 'px': new_p, 'qy': q})
        elif t['type'] == 'frac':
            p = t['px']
            k = t['ky']
            c = a * p
            new_p = p - 1
            if new_p == 0:
                deriv.append({'type': 'frac', 'a': c, 'px': 0, 'ky': k})
            else:
                deriv.append({'type': 'frac', 'a': c, 'px': new_p, 'ky': k})
        elif t['type'] == 'y_pow':
            continue
    return deriv

def _differentiate_terms_wrt_y(terms):
    """
    Compute d/dy for the generated term list (original, not combined).
    Return derivative terms in standardized dicts:
      - const : {'type':'const','a':c}
      - yt    : {'type':'yt','a':c,'qy':q}
      - plain : {'type':'plain','a':c,'px':p}
      - cross : {'type':'cross','a':c,'px':p,'qy':q}
      - frac  : {'type':'frac','a':c,'px':p,'ky':k}
    """
    deriv = []
    for t in terms:
        a = t['a']
        if t['type'] == 'x_pow':
            # d/dy of x-only = 0
            continue
        elif t['type'] == 'xy_pow':
            p = t['px']
            q = t['qy']
            c = a * q
            new_q = q - 1
            if new_q == 0:
                deriv.append({'type': 'plain', 'a': c, 'px': p})
            else:
                deriv.append({'type': 'cross', 'a': c, 'px': p, 'qy': new_q})
        elif t['type'] == 'frac':
            p = t['px']
            k = t['ky']
            # a*x^p * d/dy(y^{-k}) = a*x^p * (-k) * y^{-(k+1)}
            c = -a * k
            deriv.append({'type': 'frac', 'a': c, 'px': p, 'ky': k + 1})
        elif t['type'] == 'y_pow':
            q = t['qy']
            c = a * q
            new_q = q - 1
            if new_q == 0:
                deriv.append({'type': 'const', 'a': c})
            else:
                deriv.append({'type': 'yt', 'a': c, 'qy': new_q})
    return deriv

def _combine_like_terms(terms):
    """
    Combine like terms in a flat list of standardized derivative term dicts.
    Categories with explicit keys:
      - plain: a*x^p -> key ('plain', px)
      - cross: a*x^p*y^q -> key ('cross', px, qy)
      - frac : a*x^p / y^k -> key ('frac', px, ky)
      - yt   : a*y^q -> key ('yt', qy)
      - const: a      -> key ('const', 0)
    Return a sorted list with zero-coeff terms removed.
    """
    acc = {}
    for t in terms:
        ttype = t['type']
        if ttype == 'plain':
            key = ('plain', t['px'])
            acc[key] = acc.get(key, 0) + t['a']
        elif ttype == 'cross':
            key = ('cross', t['px'], t['qy'])
            acc[key] = acc.get(key, 0) + t['a']
        elif ttype == 'frac':
            key = ('frac', t['px'], t['ky'])
            acc[key] = acc.get(key, 0) + t['a']
        elif ttype == 'yt':
            key = ('yt', t['qy'])
            acc[key] = acc.get(key, 0) + t['a']
        elif ttype == 'const':
            key = ('const', 0)
            acc[key] = acc.get(key, 0) + t['a']

    res = []
    for key, coef in acc.items():
        if coef == 0:
            continue
        k0 = key[0]
        if k0 == 'plain':
            res.append({'type': 'plain', 'a': coef, 'px': key[1]})
        elif k0 == 'cross':
            res.append({'type': 'cross', 'a': coef, 'px': key[1], 'qy': key[2]})
        elif k0 == 'frac':
            res.append({'type': 'frac', 'a': coef, 'px': key[1], 'ky': key[2]})
        elif k0 == 'yt':
            res.append({'type': 'yt', 'a': coef, 'qy': key[1]})
        elif k0 == 'const':
            res.append({'type': 'const', 'a': coef})

    def _sort_key(t):
        if t['type'] == 'const':
            return (0, 0, 0, 0)
        if t['type'] == 'yt':
            return (1, t['qy'], 0, 0)
        if t['type'] == 'plain':
            return (2, t['px'], 0, 0)
        if t['type'] == 'cross':
            return (3, t['px'], t['qy'], 0)
        if t['type'] == 'frac':
            return (4, t['px'], t['ky'], 0)
        return (5, 0, 0, 0)
    res.sort(key=_sort_key)
    return res

def _render_latex(terms):
    """
    Render standardized LaTeX for derivative terms after combination.
    Term dict types expected:
      - const : a
      - yt    : a*y^q
      - plain : a*x^p
      - cross : a*x^p*y^q
      - frac  : a*x^p / y^k
    """
    if not terms:
        return '0'
    out = []
    for idx, t in enumerate(terms):
        a = t['a']
        sign = '+' if a > 0 else '-'
        absv = abs(a)

        def coef_token(absv, has_symbol):
            if has_symbol:
                return '' if absv == 1 else str(absv)
            else:
                return str(absv)

        if t['type'] == 'const':
            token = str(a)
            if idx == 0:
                out.append(token)
            else:
                out.append(sign + str(absv))
            continue

        if t['type'] == 'yt':
            q = t['qy']
            ytok = 'y' if q == 1 else f'y^{{{q}}}'
            token = coef_token(absv, True) + ytok
        elif t['type'] == 'plain':
            p = t['px']
            if p == 0:
                token = str(absv)
            elif p == 1:
                token = coef_token(absv, True) + 'x'
            else:
                token = coef_token(absv, True) + f'x^{{{p}}}'
        elif t['type'] == 'cross':
            p = t['px']
            q = t['qy']
            xpart = 'x' if p == 1 else f'x^{{{p}}}'
            ypart = 'y' if q == 1 else f'y^{{{q}}}'
            token = coef_token(absv, True) + xpart + ypart
        elif t['type'] == 'frac':
            p = t['px']
            k = t['ky']
            if p == 0:
                num = '1'
            elif p == 1:
                num = 'x'
            else:
                num = f'x^{{{p}}}'
            den = 'y' if k == 1 else f'y^{{{k}}}'
            num_full = coef_token(absv, True) + num
            if num_full == '':
                num_full = '1'
            token = r'\frac{' + num_full + '}{' + den + '}'
        else:
            continue

        if idx == 0:
            out.append(token if a > 0 else '-' + token)
        else:
            out.append(sign + token)
    return ''.join(out)

def _evaluate_terms_at_point(terms, x0, y0):
    """
    Evaluate combined derivative terms at (x0, y0) as a Fraction.
    terms types: const, yt, plain, cross, frac.
    """
    total = Fraction(0, 1)
    Fx = Fraction(x0, 1)
    Fy = Fraction(y0, 1)
    for t in terms:
        a = t['a']
        if t['type'] == 'const':
            total += Fraction(a, 1)
        elif t['type'] == 'yt':
            q = t['qy']
            total += Fraction(a, 1) * (Fy ** q)
        elif t['type'] == 'plain':
            p = t['px']
            total += Fraction(a, 1) * (Fx ** p)
        elif t['type'] == 'cross':
            p = t['px']
            q = t['qy']
            total += Fraction(a, 1) * (Fx ** p) * (Fy ** q)
        elif t['type'] == 'frac':
            p = t['px']
            k = t['ky']
            num = Fraction(1, 1) if p == 0 else (Fx ** p)
            den = Fy ** k
            total += Fraction(a, 1) * num / den
    return total

def _fraction_to_latex(fr: Fraction):
    """Convert Fraction to LaTeX string with positive denominator."""
    if fr == 0:
        return '0'
    num = fr.numerator
    den = fr.denominator
    if den < 0:
        num = -num
        den = -den
    if den == 1:
        return str(num)
    return r'\frac{' + str(num) + '}{' + str(den) + '}'

def _has_y_dependent_terms(pkg_f, pkg_g):
    """Check if original f or g has any y-dependent term."""
    def has_y(terms):
        for t in terms:
            if t['type'] in ('xy_pow', 'frac', 'y_pow'):
                return True
        return False
    return has_y(pkg_f['terms']) or has_y(pkg_g['terms'])

def _scale_terms(terms, k):
    """Scale coefficients of term list by integer k."""
    if k == 1:
        return [dict(t) for t in terms]
    return [{**t, 'a': t['a'] * k} for t in terms]

def _post_process(terms, post: str):
    """
    Apply post-processing on combined derivative terms list.
    post in {'none','drop_const','keep_x_only','keep_y_only'}.
    """
    if post == 'none':
        return [dict(t) for t in terms]
    if post == 'drop_const':
        return [dict(t) for t in terms if t['type'] != 'const']
    if post == 'keep_x_only':
        return [dict(t) for t in terms if t['type'] in ('plain', 'const')]
    if post == 'keep_y_only':
        return [dict(t) for t in terms if t['type'] in ('yt', 'frac', 'const')]
    return [dict(t) for t in terms]

def _derive_combo_raw(f_pkg, g_pkg, mode, ws):
    """Combine derivative terms before post-processing or evaluation."""
    df_x = _differentiate_terms_wrt_x(f_pkg['terms'])
    dg_x = _differentiate_terms_wrt_x(g_pkg['terms'])
    df_y = _differentiate_terms_wrt_y(f_pkg['terms'])
    dg_y = _differentiate_terms_wrt_y(g_pkg['terms'])

    if mode == 'dx_dx':
        combined = df_x + dg_x
    elif mode == 'dy_dy':
        combined = df_y + dg_y
    elif mode == 'dx_dy':
        combined = df_x + dg_y
    elif mode == 'weighted':
        a, b, c, d = ws
        combined = _scale_terms(df_x, a) + _scale_terms(dg_x, b) + _scale_terms(df_y, c) + _scale_terms(dg_y, d)
    else:
        combined = df_x + dg_x
    return _combine_like_terms(combined)

def choose_box_rule(f_pkg, g_pkg, allow_cross=True, allow_frac=True, allow_pure_y=True):
    """
    Choose a rule configuration dict. This version always evaluates at a point
    to enforce numeric answers only (robust equality check in downstream grading).
    {
      'mode': one of ['dx_dx','dy_dy','dx_dy','weighted'],
      'eval': True,
      'weights': [a,b,c,d] or None,
      'x0': int,
      'y0': int (non-zero),
      'post': one of ['none','drop_const','keep_x_only','keep_y_only']
    }
    Ensures y-mode requires y-dependent terms; ensures post-processing does not erase all terms;
    additionally avoids zero numeric results by resampling point or adjusting post/mode.
    """
    modes = ['dx_dx', 'dy_dy', 'dx_dy', 'weighted']
    weights_modes = [4, 2, 3, 2]  # relative chances
    mode = random.choices(modes, weights=weights_modes, k=1)[0]

    has_y = _has_y_dependent_terms(f_pkg, g_pkg)
    if mode in ('dy_dy', 'dx_dy') and not has_y:
        mode = 'dx_dx'

    # Always evaluate at a point: numeric answer only
    eval_flag = True

    def _rand_point():
        return random.choice([-3, -2, -1, 1, 2, 3]), random.choice([-3, -2, -1, 1, 2, 3])

    x0, y0 = _rand_point()

    ws = None
    if mode == 'weighted':
        def rand_w():
            return random.choice([-3, -2, -1, 1, 2, 3])
        a = rand_w()
        b = rand_w()
        if has_y:
            c = rand_w()
            d = rand_w()
            if a == 0 and b == 0 and c == 0 and d == 0:
                a = 1
        else:
            c = 0
            d = 0
            if a == 0 and b == 0:
                a = 1
        ws = [a, b, c, d]

    post_candidates = ['none', 'drop_const', 'keep_x_only', 'keep_y_only']
    post_weights = [3, 2, 2, 2]
    post = random.choices(post_candidates, weights=post_weights, k=1)[0]

    # Verify post does not erase all content
    combined = _derive_combo_raw(f_pkg, g_pkg, mode, ws)
    after_post = _post_process(combined, post)
    if len(after_post) == 0:
        post = 'none'
        after_post = _post_process(combined, post)

    # Avoid zero numeric result by resampling point or adjusting strategy
    val = _evaluate_terms_at_point(after_post, x0, y0)
    tries = 0
    while val == 0 and tries < 6:
        x0, y0 = _rand_point()
        val = _evaluate_terms_at_point(after_post, x0, y0)
        tries += 1
    if val == 0:
        # Try removing post-processing to keep more terms
        if post != 'none':
            post = 'none'
            after_post = _post_process(combined, post)
            val = _evaluate_terms_at_point(after_post, x0, y0)
        # As a last resort, switch to dx_dx (usually has x-only content)
        if val == 0 and mode != 'dx_dx':
            mode = 'dx_dx'
            combined = _derive_combo_raw(f_pkg, g_pkg, mode, ws)
            after_post = _post_process(combined, post)
            val = _evaluate_terms_at_point(after_post, x0, y0)
            # resample again a bit
            tries = 0
            while val == 0 and tries < 4:
                x0, y0 = _rand_point()
                val = _evaluate_terms_at_point(after_post, x0, y0)
                tries += 1

    return {'mode': mode, 'eval': eval_flag, 'weights': ws, 'x0': x0, 'y0': y0, 'post': post}

def render_rule_desc(rule_cfg):
    """
    Render human-readable Chinese description of the chosen rule (no quotes).
    """
    mode = rule_cfg.get('mode')
    eval_flag = rule_cfg.get('eval', False)
    ws = rule_cfg.get('weights')
    x0 = rule_cfg.get('x0')
    y0 = rule_cfg.get('y0')
    post = rule_cfg.get('post', 'none')

    if mode == 'dx_dx':
        base = '先分别对 x 求偏导再相加即 ∂f/∂x+∂g/∂x'
    elif mode == 'dy_dy':
        base = '先分别对 y 求偏导再相加即 ∂f/∂y+∂g/∂y'
    elif mode == 'dx_dy':
        base = '对 f 关于 x 求偏导与 g 关于 y 求偏导相加即 ∂f/∂x+∂g/∂y'
    elif mode == 'weighted':
        a, b, c, d = ws
        base = f'按权重线性组合即 {a}∂f/∂x+{b}∂g/∂x+{c}∂f/∂y+{d}∂g/∂y'
    else:
        base = '先分别对 x 求偏导再相加即 ∂f/∂x+∂g/∂x'

    if post == 'drop_const':
        post_desc = '之后执行后处理删除常数项'
    elif post == 'keep_x_only':
        post_desc = '之后执行后处理仅保留 x 项与常数项'
    elif post == 'keep_y_only':
        post_desc = '之后执行后处理仅保留含 y 的项与常数项'
    else:
        post_desc = '之后不进行后处理'

    if eval_flag:
        tail = f'并在点 ({x0},{y0}) 处取值'
        return base + '，' + post_desc + '，' + tail
    return base + '，' + post_desc

def _derive_combo(f_pkg, g_pkg, rule_cfg):
    """
    Compute combined derivative according to rule_cfg and render LaTeX.
    Return:
      - latex_str (symbolic LaTeX or numeric LaTeX)
      - combined_terms (after combination + post, before evaluation), or None if numeric
    """
    mode = rule_cfg.get('mode')
    ws = rule_cfg.get('weights')
    combined = _derive_combo_raw(f_pkg, g_pkg, mode, ws)
    post = rule_cfg.get('post', 'none')
    comb2 = _post_process(combined, post)

    eval_flag = rule_cfg.get('eval', False)
    if eval_flag:
        x0 = rule_cfg['x0']
        y0 = rule_cfg['y0']
        val = _evaluate_terms_at_point(comb2, x0, y0)
        latex_num = _fraction_to_latex(val)
        return latex_num, None
    else:
        latex = _render_latex(comb2)
        return latex, comb2

def _derive_combo_full(f_pkg, g_pkg, rule_cfg):
    """
    Extended derive: returns (latex, combined_terms_or_None, numeric_fraction_or_None).
    """
    mode = rule_cfg.get('mode')
    ws = rule_cfg.get('weights')
    combined = _derive_combo_raw(f_pkg, g_pkg, mode, ws)
    post = rule_cfg.get('post', 'none')
    comb2 = _post_process(combined, post)
    eval_flag = rule_cfg.get('eval', False)
    if eval_flag:
        x0 = rule_cfg['x0']
        y0 = rule_cfg['y0']
        val = _evaluate_terms_at_point(comb2, x0, y0)
        latex_num = _fraction_to_latex(val)
        return latex_num, None, val
    else:
        latex = _render_latex(comb2)
        return latex, comb2, None

def compute_box(f_pkg, g_pkg, rule_cfg):
    """
    Compute LaTeX (without [[ ]]) for the chosen box rule:
    - numeric result since eval=True in rule_cfg
    """
    latex, _ = _derive_combo(f_pkg, g_pkg, rule_cfg)
    return latex

def check_nontrivial(ans_str):
    """
    Kept for completeness; not used when we always evaluate numerically.
    """
    if not isinstance(ans_str, str):
        return False
    s = ans_str.strip()
    if not s:
        return False
    has_plus = '+' in s
    has_inner_minus = '-' in s[1:] if len(s) > 1 else False
    has_frac = r'\frac' in s
    has_pow = 'x^{' in s or 'y^{' in s
    return has_plus or has_inner_minus or has_frac or has_pow

def assert_answer_valid(ans_str, rule_cfg):
    """
    Validate the final answer string against the chosen rule.
    In this spec, eval=True so we expect numeric LaTeX:
      - integer (like '-5') or fraction '\frac{p}{q}' with q>0
      - must not contain x or y
    """
    if not isinstance(ans_str, str):
        return False
    s = ans_str.strip()
    if not s:
        return False
    eval_flag = rule_cfg.get('eval', False)
    if eval_flag:
        if ('x' in s) or ('y' in s):
            return False
        ok_int = s.lstrip('-').isdigit()
        ok_frac = (r'\frac{' in s) and ('}{' in s) and s.endswith('}')
        return ok_int or ok_frac
    else:
        return check_nontrivial(s)

def assert_unique_solution(f_pkg, g_pkg, rule_cfg, ans_str):
    """
    Ensure uniqueness by recomputing the canonical LaTeX and comparing exact match.
    Numeric case is canonical via Fraction normalization (positive denominator).
    """
    if not isinstance(ans_str, str):
        return False
    recomputed, _ = _derive_combo(f_pkg, g_pkg, rule_cfg)
    return ans_str.strip() == recomputed.strip()

def compute_meta_sum(f_pkg, g_pkg, rule_cfg):
    """
    Meta-answer for q2:
      - With eval=True: return |numerator| + |denominator| of the numeric Fraction result.
    """
    latex, comb, fr = _derive_combo_full(f_pkg, g_pkg, rule_cfg)
    if fr is not None:
        num = fr.numerator
        den = fr.denominator
        if den < 0:
            num = -num
            den = -den
        return abs(num) + abs(den)
    # Fallback (should not happen now): avoid 0
    return 1

def assert_meta_valid(meta_val, rule_cfg):
    """
    Validate q2 meta-answer: positive integer.
    """
    if not isinstance(meta_val, int):
        return False
    return meta_val >= 1

def make_f_pkg(f_term_num, coeff_abs_max, x_exp_max, y_exp_max, denom_exp_max,
               allow_cross=True, allow_frac=True, allow_pure_y=True):
    """
    Create f(x,y) package: {'terms': [...], 'text': '...'} according to ranges and toggles.
    """
    pool = _choose_term_types(allow_cross, allow_frac, allow_pure_y)
    terms = []
    must_types = ['x_pow']
    if allow_cross:
        must_types.append(random.choice(['x_pow', 'xy_pow']))
    if allow_frac:
        must_types.append('frac')
    random.shuffle(must_types)
    while len(must_types) > f_term_num:
        must_types.pop()
    for tname in must_types:
        terms.append(_gen_term(tname, coeff_abs_max, x_exp_max, y_exp_max, denom_exp_max))
    while len(terms) < f_term_num:
        tname = random.choice(pool)
        terms.append(_gen_term(tname, coeff_abs_max, x_exp_max, y_exp_max, denom_exp_max))
    text = _render_text_expr(terms)
    return {'terms': terms, 'text': text}

def make_g_pkg(g_term_num, coeff_abs_max, x_exp_max, y_exp_max, denom_exp_max,
               allow_cross=True, allow_frac=True, allow_pure_y=True):
    """
    Create g(x,y) package: {'terms': [...], 'text': '...'} according to ranges and toggles.
    """
    pool = _choose_term_types(allow_cross, allow_frac, allow_pure_y)
    terms = []
    must_types = ['x_pow']
    if allow_cross:
        must_types.append(random.choice(['x_pow', 'xy_pow']))
    if allow_frac:
        must_types.append('frac')
    random.shuffle(must_types)
    while len(must_types) > g_term_num:
        must_types.pop()
    for tname in must_types:
        terms.append(_gen_term(tname, coeff_abs_max, x_exp_max, y_exp_max, denom_exp_max))
    while len(terms) < g_term_num:
        tname = random.choice(pool)
        terms.append(_gen_term(tname, coeff_abs_max, x_exp_max, y_exp_max, denom_exp_max))
    text = _render_text_expr(terms)
    return {'terms': terms, 'text': text}

# Formatting helpers to guarantee strict output forms for answer text
def format_ans_str(ans_str):
    """
    Wrap the inner LaTeX or integer string into [[...]] with no extra spaces.
    """
    if not isinstance(ans_str, str):
        ans_str = str(ans_str)
    s = ans_str.strip()
    return '[[' + s + ']]'

def format_meta_sum_str(n):
    """
    Wrap integer meta sum into [n].
    """
    return '[' + str(n) + ']'

# Backward compatibility (not used in YAML, but kept):
def compute_f_box_g(f_pkg, g_pkg):
    """Legacy: ∂f/∂x + ∂g/∂x."""
    rule_cfg = {'mode': 'dx_dx', 'eval': True, 'weights': None, 'x0': 1, 'y0': 1, 'post': 'none'}
    latex, _ = _derive_combo(f_pkg, g_pkg, rule_cfg)
    return latex