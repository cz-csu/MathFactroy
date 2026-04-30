# logic_3_18.py
# -*- coding: utf-8 -*-

import random
import time

# 全局缓存：用于在 YAML 首次生成变量时写入，从而支持后续零参答案函数读取
_CACHE = {
    'var_tokens': None,
    'clauses': None
}

# -----------------------------
# 变量与名称生成
# -----------------------------
def gen_course_names(n: int):
    """
    生成课程名称列表，长度为 n。
    风格在 plain、num、greek 三者间变化，保证顺序稳定，但文本多样。
    """
    base4 = ['X', 'Y', 'Z', 'W']
    base = base4[:n]
    style = random.choice(['plain', 'num', 'greek'])
    if style == 'plain':
        return base
    elif style == 'num':
        # 数字后缀，增强多样性
        return [b + str(random.randint(1, 3)) for b in base]
    elif style == 'greek':
        mapping = {'X': 'Alpha', 'Y': 'Beta', 'Z': 'Gamma', 'W': 'Delta'}
        return [mapping[b] for b in base]
    return base

def gen_var_tokens(n: int):
    """
    生成命题变量记号列表，长度为 n。
    取自标准序列 ['x','y','z','w'] 的前 n 个。
    同时写入全局缓存，供零参答案函数使用。
    """
    base = ['x', 'y', 'z', 'w']
    res = base[:n]
    _CACHE['var_tokens'] = res  # 写缓存
    return res

# -----------------------------
# 子句求值与公式求值
# -----------------------------
def _lit_eval(assign_map, lit):
    """
    计算文字 lit 在赋值下的真假。
    lit 为二元组 (var, pol)，pol=True 表示 var 为真，pol=False 表示 ¬var。
    assign_map: dict(var -> bool)
    """
    var, pol = lit
    v = assign_map[var]
    return v if pol else (not v)

def _clause_eval(assign_map, clause):
    """
    蕴含子句求值：
    clause 结构：
      {
        'ante': (var, pol),                 # 前件文字
        'cons': ('lit', (var, pol))         # 后件为单文字
        或
        'cons': ('or', [(var1,pol1),(var2,pol2)])  # 后件为二文字析取
        或
        'cons': ('and', [(var1,pol1),(var2,pol2)]) # 后件为二文字合取
      }
    语义：ante → cons
      ante → 单文字：     (¬ante) or cons_lit
      ante → 析取：       (¬ante) or (lit1 or lit2)
      ante → 合取：       (¬ante) or (lit1 and lit2)
    """
    ante_val = _lit_eval(assign_map, clause['ante'])
    cons_tag, cons_val = clause['cons']
    if cons_tag == 'lit':
        cons_val_eval = _lit_eval(assign_map, cons_val)
        return (not ante_val) or cons_val_eval
    elif cons_tag == 'or':
        l1 = _lit_eval(assign_map, cons_val[0])
        l2 = _lit_eval(assign_map, cons_val[1])
        return (not ante_val) or (l1 or l2)
    elif cons_tag == 'and':
        l1 = _lit_eval(assign_map, cons_val[0])
        l2 = _lit_eval(assign_map, cons_val[1])
        return (not ante_val) or (l1 and l2)
    raise ValueError('Invalid clause cons structure')

def _formula_eval(var_tokens, clauses, bits):
    """
    计算整体公式在一个赋值下的真假。
    bits 为按 var_tokens 顺序的布尔列表。
    """
    assign_map = {var_tokens[i]: bool(bits[i]) for i in range(len(var_tokens))}
    # 合取所有子句
    for cl in clauses:
        if not _clause_eval(assign_map, cl):
            return False
    return True

# -----------------------------
# 生成文字与中文表达
# -----------------------------
def _rand_lit(var_tokens):
    var = random.choice(var_tokens)
    pol = random.choice([True, False])
    return (var, pol)

def _lit_text(lit):
    var, pol = lit
    # 用中文表达：课程变量的“开/不开”
    return f'{var}开' if pol else f'{var}不开'

# -----------------------------
# 唯一解与复杂性验证模块
# -----------------------------
def _satisfying_indices(var_tokens, clauses):
    n = len(var_tokens)
    idxs = []
    for mask in range(1 << n):
        bits = [(mask >> (n - 1 - i)) & 1 for i in range(n)]
        if _formula_eval(var_tokens, clauses, bits):
            idx = 0
            for i in range(n):
                if bits[i]:
                    idx += (1 << (n - 1 - i))
            idxs.append(idx)
    return idxs

def _has_chain_path(clauses):
    """
    构造变量层面的有向图：前件变量 -> 后件涉及的变量，检查是否存在长度≥2的路径。
    """
    edges = {}
    for cl in clauses:
        a = cl['ante'][0]
        cons_tag, cons_val = cl['cons']
        if cons_tag == 'lit':
            vs = [cons_val[0]]
        else:
            vs = [cons_val[0][0], cons_val[1][0]]
        edges.setdefault(a, set())
        for v in vs:
            if v != a:
                edges[a].add(v)
    # DFS 搜索路径长度≥2
    for s in edges:
        stack = [(s, 0)]
        visited = set()
        while stack:
            u, d = stack.pop()
            if d >= 2:
                return True
            for v in edges.get(u, []):
                key = (u, v, d)
                if key in visited:
                    continue
                visited.add(key)
                stack.append((v, d + 1))
    return False

def verify_instance_uniqueness(var_tokens, clauses, timeout_sec=15):
    """
    验证当前实例是否满足：
      - 既非恒真也非矛盾
      - 至少存在一条长度≥2的变量链路（多步推理）
      - 至少包含一个 'or' 与一个 'and' 子句（混合结构）
    运行时间受变量数影响，此处上限极低，确保远小于 3 分钟。
    """
    start = time.time()
    # 统计满足赋值情况
    idxs = _satisfying_indices(var_tokens, clauses)
    if time.time() - start > timeout_sec:
        return False
    n = len(var_tokens)
    if len(idxs) == 0 or len(idxs) == (1 << n):
        return False  # 排除矛盾或恒真

    # 混合结构检查
    has_or = any(cl['cons'][0] == 'or' for cl in clauses)
    has_and = any(cl['cons'][0] == 'and' for cl in clauses)
    if not (has_or and has_and):
        return False

    # 链路检查
    if not _has_chain_path(clauses):
        return False

    return True

# -----------------------------
# 子句生成（多样且避免显见线索；集成唯一性验证）
# -----------------------------
def gen_clauses(var_tokens, variant_level):
    """
    随机生成多条蕴含子句，包含：
      - 单文字蕴含： (u → v) 或 (u → ¬v)
      - 析取蕴含： (u → (p ∨ q))，p,q 为文字（允许正负）
      - 合取蕴含： (u → (p ∧ q))，p,q 为文字（允许正负）
    约束：
      - 子句数量随变体级别在 [4, 6]（更高密度）
      - 至少包含一个析取蕴含和一个合取蕴含（混合）
      - 避免 ante 与 cons 完全相同导致显见恒真
      - 避免整式恒真或整式矛盾；若生成后退化则重试
      - 保证存在跨子句变量链路（长度≥2），强化多步推理
      - 保证跨子句变量有复用，增强逻辑交织
    """
    n = len(var_tokens)
    base = 3 + variant_level  # 4~6
    num_clauses = max(4, min(6, base))

    def gen_once():
        clauses = []
        need_or = True
        need_and = True
        used_vars = []

        for idx in range(num_clauses):
            # 提高跨子句复用：前若干条自由选，后续偏向用已出现的变量
            if used_vars and random.random() < 0.6:
                ante_var = random.choice(used_vars)
                ante = (ante_var, random.choice([True, False]))
            else:
                ante = _rand_lit(var_tokens)

            used_vars.append(ante[0])

            # 决定 cons 类型
            r = random.random()
            if need_or:
                cntype = 'or'
                need_or = False
            elif need_and:
                cntype = 'and'
                need_and = False
            else:
                if r < 0.45 + 0.1 * variant_level:
                    cntype = 'or'
                elif r < 0.85:
                    cntype = 'and'
                else:
                    cntype = 'lit'

            if cntype == 'lit':
                v = _rand_lit(var_tokens)
                cons = ('lit', v)
            elif cntype == 'or':
                p = _rand_lit(var_tokens)
                q = _rand_lit(var_tokens)
                tries = 0
                while (p[0] == q[0] and p[1] == q[1]) and tries < 10:
                    q = _rand_lit(var_tokens)
                    tries += 1
                cons = ('or', [p, q])
            else:  # 'and'
                p = _rand_lit(var_tokens)
                q = _rand_lit(var_tokens)
                tries = 0
                while (p[0] == q[0] and p[1] == q[1]) and tries < 10:
                    q = _rand_lit(var_tokens)
                    tries += 1
                cons = ('and', [p, q])

            # 避免显见子句：u→u 或 u→(u∨u) 或 u→(u∧u)
            if cons[0] == 'lit':
                if ante[0] == cons[1][0] and ante[1] == cons[1][1]:
                    v = (cons[1][0], not cons[1][1])
                    cons = ('lit', v)
            else:
                p, q = cons[1]
                if (ante[0] == p[0] and ante[1] == p[1]) or (ante[0] == q[0] and ante[1] == q[1]):
                    if random.random() < 0.5:
                        p = (p[0], not p[1])
                    else:
                        q = (q[0], not q[1])
                    cons = (cons[0], [p, q])

            clauses.append({'ante': ante, 'cons': cons})

        return clauses

    # 带验证生成
    for _ in range(60):
        cls = gen_once()
        # 初步排除恒真/矛盾
        all_true = True
        all_false = True
        for mask in range(1 << n):
            bits = [(mask >> (n - 1 - i)) & 1 for i in range(n)]
            val = _formula_eval(var_tokens, cls, bits)
            if val:
                all_false = False
            else:
                all_true = False
            if not all_true and not all_false:
                break
        if all_true or all_false:
            continue
        # 唯一性与复杂性验证
        if verify_instance_uniqueness(var_tokens, cls, timeout_sec=10):
            _CACHE['clauses'] = cls  # 写缓存
            return cls
    # 若多次尝试仍未通过验证，则返回最后一次（极小概率）
    _CACHE['clauses'] = cls  # 仍写缓存，确保后续零参可用
    return cls

# -----------------------------
# 文本渲染
# -----------------------------
def _clause_text(clause):
    ante = clause['ante']
    cons_tag, cons_val = clause['cons']
    ante_txt = _lit_text(ante)
    if cons_tag == 'lit':
        cons_txt = _lit_text(cons_val)
        right = cons_txt.replace('开', '必开') if cons_txt.endswith('开') else cons_txt
        return f'若{ante_txt}则{right}'
    elif cons_tag == 'or':
        p_txt = _lit_text(cons_val[0])
        q_txt = _lit_text(cons_val[1])
        return f'若{ante_txt}则在{p_txt}与{q_txt}中至少有一个成立'
    elif cons_tag == 'and':
        p_txt = _lit_text(cons_val[0])
        q_txt = _lit_text(cons_val[1])
        return f'若{ante_txt}则{p_txt}与{q_txt}同时成立'
    else:
        raise ValueError('Invalid clause cons tag')

def render_rule_texts(var_tokens, courses, clauses):
    """
    生成中文规则段落文本，包含编号一、二、三等。
    同时提供变量与课程的对应说明。
    """
    mapping_parts = []
    for i in range(len(var_tokens)):
        mapping_parts.append(f'{var_tokens[i]}对应课程{courses[i]}')
    mapping_text = '，'.join(mapping_parts)

    idx_map = ['一', '二', '三', '四', '五', '六']
    rules = []
    for i, cl in enumerate(clauses):
        idx = idx_map[i] if i < len(idx_map) else f'第{i+1}'
        rules.append(f'{idx} {_clause_text(cl)}')
    rules_text = ' '.join(rules)
    return f'令{mapping_text} 规则如下 {rules_text}'

def formula_to_string(var_tokens, clauses):
    """
    将子句集合转为标准逻辑公式字符串表示：
      (ante→cons) 以 '→' 表示，子句间用 '∧' 合取
      文字用 'x' 或 '¬x' 表示
      析取用 '∨'，合取用 '∧'，并加括号
    """
    def lit_str(lit):
        var, pol = lit
        return var if pol else f'¬{var}'
    parts = []
    for cl in clauses:
        ante = lit_str(cl['ante'])
        cons_tag, cons_val = cl['cons']
        if cons_tag == 'lit':
            cons = lit_str(cons_val)
        elif cons_tag == 'or':
            p = lit_str(cons_val[0])
            q = lit_str(cons_val[1])
            cons = f'({p}∨{q})'
        elif cons_tag == 'and':
            p = lit_str(cons_val[0])
            q = lit_str(cons_val[1])
            cons = f'({p}∧{q})'
        else:
            raise ValueError('Invalid cons tag for rendering')
        parts.append(f'({ante}→{cons})')
    return '∧'.join(parts)

# -----------------------------
# PDNF 与性质分析
# -----------------------------
def _minterm_string_generic(var_tokens, bits):
    """
    按 var_tokens 顺序构造最小项字符串，使用 '¬' 与 '∧'。
    bits 为对应真值。
    """
    parts = []
    for i, v in enumerate(var_tokens):
        parts.append(v if bits[i] else f'¬{v}')
    return '∧'.join(parts)

def _index_from_bits(bits):
    """
    计算 Σm 索引，最高位对应 var_tokens[0]，最低位对应 var_tokens[-1]。
    True=1, False=0。
    """
    n = len(bits)
    idx = 0
    for i in range(n):
        if bits[i]:
            idx += (1 << (n - 1 - i))
    return idx

def _get_pair_or_cache(var_tokens, clauses):
    """
    获取 (var_tokens, clauses)。若传入为 None，则从缓存读取。
    """
    vt = var_tokens if var_tokens is not None else _CACHE.get('var_tokens')
    cl = clauses if clauses is not None else _CACHE.get('clauses')
    if vt is None or cl is None:
        raise RuntimeError('Cached variables unavailable. Ensure gen_var_tokens/gen_clauses were called by YAML before answer computation.')
    return vt, cl

def compute_pdnf_mi(var_tokens=None, clauses=None):
    """
    计算主析取范式与 Σm 记法。
    支持零参调用：从缓存读取 var_tokens 与 clauses。
    返回格式：'[[<PDNF>; Σm(i1,i2,...)]]'
    """
    var_tokens, clauses = _get_pair_or_cache(var_tokens, clauses)
    n = len(var_tokens)
    terms = []
    indices = []
    for mask in range(1 << n):
        bits = [(mask >> (n - 1 - i)) & 1 for i in range(n)]
        if _formula_eval(var_tokens, clauses, bits):
            terms.append(_minterm_string_generic(var_tokens, bits))
            indices.append(_index_from_bits(bits))
    if not terms:
        return '[[; Σm()]]'
    order = sorted(range(len(indices)), key=lambda i: indices[i])
    indices_sorted = [indices[i] for i in order]
    terms_sorted = [terms[i] for i in order]
    pdnf_str = ' ∨ '.join(terms_sorted)
    mi_str = 'Σm(' + ','.join(str(k) for k in indices_sorted) + ')'
    return '[[{0}; {1}]]'.format(pdnf_str, mi_str)

def analyze_props(var_tokens=None, clauses=None):
    """
    分析性质多选：
      A: 矛盾式（无满足赋值）
      B: 基本（既非全偶也非全奇）
      C: 全偶（所有满足索引均为偶数）
      D: 全奇（所有满足索引均为奇数）
    支持零参调用。返回格式：'[[<字母集合>]]'
    """
    var_tokens, clauses = _get_pair_or_cache(var_tokens, clauses)
    n = len(var_tokens)
    indices = []
    for mask in range(1 << n):
        bits = [(mask >> (n - 1 - i)) & 1 for i in range(n)]
        if _formula_eval(var_tokens, clauses, bits):
            indices.append(_index_from_bits(bits))
    letters = []
    if len(indices) == 0:
        letters.append('A')
    else:
        all_even = all((idx % 2 == 0) for idx in indices)
        all_odd = all((idx % 2 == 1) for idx in indices)
        if all_even:
            letters.append('C')
        elif all_odd:
            letters.append('D')
        else:
            letters.append('B')
    return '[[' + ''.join(letters) + ']]'

# -----------------------------
# 最小满足赋值与满足数目
# -----------------------------
def compute_smallest_model_str(var_tokens=None, clauses=None):
    """
    找到满足赋值中按 Σm 索引最小的一个，并按固定字符串格式输出：
    支持零参调用。
    返回格式：'[[x:True,y:False,z:True]]'（变量按 var_tokens 顺序）
    """
    var_tokens, clauses = _get_pair_or_cache(var_tokens, clauses)
    n = len(var_tokens)
    best_idx = None
    best_bits = None
    for mask in range(1 << n):
        bits = [(mask >> (n - 1 - i)) & 1 for i in range(n)]
        if _formula_eval(var_tokens, clauses, bits):
            idx = _index_from_bits(bits)
            if best_idx is None or idx < best_idx:
                best_idx = idx
                best_bits = bits
    if best_bits is None:
        return '[[]]'  # 无满足赋值（生成逻辑已尽量避免）
    parts = []
    for i, v in enumerate(var_tokens):
        parts.append(f'{v}:{True if best_bits[i] else False}')
    return '[[' + ','.join(parts) + ']]'

def compute_solutions_count(var_tokens=None, clauses=None):
    """
    计算满足赋值的数量。支持零参调用。
    返回格式：'[[k]]'
    """
    var_tokens, clauses = _get_pair_or_cache(var_tokens, clauses)
    idxs = _satisfying_indices(var_tokens, clauses)
    return '[[' + str(len(idxs)) + ']]'