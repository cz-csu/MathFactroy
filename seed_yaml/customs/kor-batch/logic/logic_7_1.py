# logic_7_14.py
# 自定义操作函数文件，供yaml中的custom_operator调用
import random
import time
from typing import List, Tuple, Dict, Optional

IDENT = 'I′'

def choose_k_unique(pool: List[str], k: int) -> List[str]:
    """从给定池中无放回抽取k个元素，不足则返回去重后的全部。"""
    pool = list(dict.fromkeys(pool))  # 去重保持顺序
    if k >= len(pool):
        return pool[:]
    return random.sample(pool, k)

# ========== 结构化表达式AST ==========
# ('sym', 'A1') 矩阵符号
# ('I',) 单位
# ('add', X, Y) 加法
# ('mult', X, Y) 乘法
# ('scal', c, X) 数乘，c为正整数
# ('tr', X) 迹

def _sym(name: str):
    return ('sym', name)

def _I():
    return ('I',)

def _add(x, y):
    return ('add', x, y)

def _mult(x, y):
    return ('mult', x, y)

def _scal(c: int, x):
    return ('scal', c, x)

def _tr(x):
    return ('tr', x)

def _nest_add_nodes(nodes: List[tuple]):
    """右结合地用add节点串联若干子式。列表长度至少为1。"""
    if len(nodes) == 1:
        return nodes[0]
    cur = nodes[-1]
    for i in range(len(nodes) - 2, -1, -1):
        cur = _add(nodes[i], cur)
    return cur

def _core_by_pattern(pattern_type: int, A: str, B: str, C: str):
    """
    构造未加迹的核心表达式，pattern 取值1..6：
      1: mult(A, add(B, C))
      2: mult(add(A, B), C)
      3: mult(add(A, B), add(C, I′))
      4: mult(mult(A, B), C)
      5: mult(A, mult(B, add(C, I′)))
      6: mult(add(A, mult(B, C)), I′)
    """
    AA = _sym(A) if A != IDENT else _I()
    BB = _sym(B) if B != IDENT else _I()
    CC = _sym(C) if C != IDENT else _I()
    if pattern_type == 1:
        return _mult(AA, _add(BB, CC))
    elif pattern_type == 2:
        return _mult(_add(AA, BB), CC)
    elif pattern_type == 3:
        return _mult(_add(AA, BB), _add(CC, _I()))
    elif pattern_type == 4:
        return _mult(_mult(AA, BB), CC)
    elif pattern_type == 5:
        return _mult(AA, _mult(BB, _add(CC, _I())))
    else:
        return _mult(_add(AA, _mult(BB, CC)), _I())

def _inject_outer_identities(core, include_I_left: bool, include_I_right: bool):
    if include_I_left:
        core = _mult(_I(), core)
    if include_I_right:
        core = _mult(core, _I())
    return core

def _maybe_insert_I_inside(core, prob: float, rnd: random.Random):
    """在乘法节点中以概率prob插入单位矩阵，保持语义不变。使用给定的随机源。"""
    def walk(node):
        tag = node[0]
        if tag == 'mult':
            left = walk(node[1])
            right = walk(node[2])
            # 以一定概率在左或右再乘一个单位
            if rnd.random() < prob:
                if rnd.random() < 0.5:
                    left = _mult(_I(), left)
                else:
                    right = _mult(right, _I())
            return _mult(left, right)
        elif tag in ('add',):
            return (tag, walk(node[1]), walk(node[2]))
        elif tag == 'scal':
            return ('scal', node[1], walk(node[2]))
        return node
    return walk(core)

def build_pattern_seq(tr_count: int) -> List[int]:
    """
    生成长度为tr_count的pattern序列，元素取值1..6。
    序列具有一定的多样性，避免全相同模式。
    """
    if tr_count <= 0:
        return [1]
    base = [random.randint(1, 6) for _ in range(tr_count)]
    # 简单防同：若全相同，强制改变一个
    if len(set(base)) == 1 and tr_count >= 2:
        base[0] = 1 if base[0] != 1 else 2
    return base

def _rotate_pick(lst: List[str], i: int) -> Tuple[str, str, str]:
    """基于索引i旋转选取三个符号，不足则用单位补齐。"""
    if not lst:
        return (IDENT, IDENT, IDENT)
    a = lst[i % len(lst)]
    b = lst[(i + 1) % len(lst)] if len(lst) > 1 else IDENT
    c = lst[(i + 2) % len(lst)] if len(lst) > 2 else IDENT
    return (a, b, c)

def _lhs_ast_many(tr_count: int, pattern_seq: List[int], mats: List[str],
                  include_I_left: bool, include_I_right: bool,
                  scalar_on: int, scalar_value: int,
                  extra_I_prob: int,
                  rand_seed: int):
    """
    构造可能为若干个tr子式相加的整体AST。
    每个tr子式依据pattern_seq[i]与旋转选取的ABC构造。
    scalar_on: 0 无；1 整体；2 第一个add的左加数；3 第一个add的右加数；4 对每个tr项整体施加数乘
    extra_I_prob: 在乘法内部随机插入单位的概率百分比（0-100）
    rand_seed: 全局随机种子，保证题面与答案一致
    """
    if tr_count <= 1:
        tr_count = 1
    p = max(0.0, min(100.0, float(extra_I_prob))) / 100.0
    rnd = random.Random(int(rand_seed))
    parts = []
    for i in range(tr_count):
        pat = pattern_seq[i] if i < len(pattern_seq) else pattern_seq[-1] if pattern_seq else 1
        A, B, C = _rotate_pick(mats, i)
        core = _core_by_pattern(pat, A, B, C)
        core = _inject_outer_identities(core, include_I_left, include_I_right)
        core = _maybe_insert_I_inside(core, p, rnd)
        # 数乘插入策略
        if scalar_on == 1:
            core = _scal(scalar_value, core)
        elif scalar_on in (2, 3):
            target_right = (scalar_on == 3)
            def apply_on_first_add(node):
                tag = node[0]
                if tag == 'add':
                    left = node[1]
                    right = node[2]
                    if target_right:
                        return ('add', left, _scal(scalar_value, right))
                    else:
                        return ('add', _scal(scalar_value, left), right)
                elif tag in ('mult',):
                    return ('mult', apply_on_first_add(node[1]), apply_on_first_add(node[2]))
                elif tag in ('scal',):
                    return ('scal', node[1], apply_on_first_add(node[2]))
                else:
                    return node
            new_core = apply_on_first_add(core)
            if new_core == core:
                core = _scal(scalar_value, core)
            else:
                core = new_core
        # tr封装
        tr_node = _tr(core)
        # scalar_on==4：对每个tr项整体施加数乘
        if scalar_on == 4:
            tr_node = _scal(scalar_value, tr_node)
        parts.append(tr_node)
    if len(parts) == 1:
        return parts[0]
    return _nest_add_nodes(parts)

# ========== 展开与规范化 ==========
def _expand_to_terms(node) -> List[Tuple[int, List[str]]]:
    """
    将若干个tr子式的加和展开为若干项 (coef, factors)，其中factors为符号与单位序列。
    分配律与数乘在此阶段处理；不进入tr节点外层。
    """
    tag = node[0]
    if tag == 'tr':
        return _expand_to_terms(node[1])
    if tag == 'sym':
        return [(1, [node[1]])]
    if tag == 'I':
        return [(1, [IDENT])]
    if tag == 'add':
        L = _expand_to_terms(node[1])
        R = _expand_to_terms(node[2])
        return L + R
    if tag == 'scal':
        c = node[1]
        child = node[2]
        terms = _expand_to_terms(child)
        return [(c * coef, facs[:]) for (coef, facs) in terms]
    if tag == 'mult':
        L = _expand_to_terms(node[1])
        R = _expand_to_terms(node[2])
        out = []
        for c1, f1 in L:
            for c2, f2 in R:
                out.append((c1 * c2, f1 + f2))
        return out
    return []

def _remove_identities(factors: List[str]) -> List[str]:
    return [x for x in factors if x != IDENT]

def _cyclic_min_rotation(factors: List[str]) -> Tuple[str, ...]:
    """循环置换下的字典序最小表示；长度为1直接返回。"""
    if not factors:
        return tuple()
    if len(factors) == 1:
        return (factors[0],)
    best = None
    n = len(factors)
    for i in range(n):
        rot = tuple(factors[i:] + factors[:i])
        if best is None or rot < best:
            best = rot
    return best

def _combine_like_terms(terms: List[Tuple[int, List[str]]]) -> Dict[Tuple[str, ...], int]:
    """
    去单位、规范化循环置换并合并同类项，过滤掉因子全为空的情形。
    按题面约定：纯单位迹项的值为常数 n_dim，在标准右端表示中省略（不混入项的和）。
    """
    acc: Dict[Tuple[str, ...], int] = {}
    for coef, facs in terms:
        cleaned = _remove_identities(facs)
        if not cleaned:
            # 纯单位项在标准右端省略（题面已明确该约定）
            continue
        key = _cyclic_min_rotation(cleaned)
        acc[key] = acc.get(key, 0) + coef
    acc = {k: v for k, v in acc.items() if v != 0}
    return acc

def _has_non_identity_term(ast) -> bool:
    """至少存在一个含非单位因子的迹项。"""
    d = _combine_like_terms(_expand_to_terms(ast))
    return len(d) > 0

# ========== 渲染字符串 ==========
def _mult_str_from_factors(factors: Tuple[str, ...]) -> str:
    """从因子元组构造标准右结合的multJ字符串；单因子直接返回其名。"""
    if len(factors) == 0:
        return IDENT
    if len(factors) == 1:
        return factors[0]
    s = factors[-1]
    for i in range(len(factors) - 2, -1, -1):
        s = f"multJ({factors[i]}, {s})"
    return s

def _tr_of_factors_str(factors: Tuple[str, ...]) -> str:
    inner = _mult_str_from_factors(factors)
    return f"trJ({inner})"

def _nest_add_str(terms: List[str]) -> str:
    """将多个项按右结合的addJ嵌套；单项直接返回。"""
    if not terms:
        # 生成逻辑确保存在非单位项，这里兜底
        return "trJ(" + IDENT + ")"
    if len(terms) == 1:
        return terms[0]
    s = terms[-1]
    for i in range(len(terms) - 2, -1, -1):
        s = f"addJ({terms[i]}, {s})"
    return s

def _render(node) -> str:
    """将AST渲染为J系统字符串。"""
    tag = node[0]
    if tag == 'tr':
        return f"trJ({_render(node[1])})"
    if tag == 'sym':
        return node[1]
    if tag == 'I':
        return IDENT
    if tag == 'add':
        return f"addJ({_render(node[1])}, {_render(node[2])})"
    if tag == 'mult':
        return f"multJ({_render(node[1])}, {_render(node[2])})"
    if tag == 'scal':
        return f"scalJ({node[1]}, {_render(node[2])})"
    return ""

def _canonical_rhs_str(ast) -> str:
    """从AST计算标准化右端RHS字符串。"""
    terms = _expand_to_terms(ast)
    combined = _combine_like_terms(terms)
    # 仅按因子字典序排序，确保稳定性
    items = sorted(combined.items(), key=lambda kv: kv[0])
    rendered_terms: List[str] = []
    for facs, coef in items:
        base = _tr_of_factors_str(facs)
        if coef == 1:
            rendered_terms.append(base)
        else:
            rendered_terms.append(f"scalJ({coef}, {base})")
    rhs = _nest_add_str(rendered_terms)
    return rhs

def render_expression_desc(n_dim: int, tr_count: int, pattern_seq: List[int], mats: List[str],
                           include_I_left: bool, include_I_right: bool,
                           scalar_on: int, scalar_value: int,
                           extra_I_prob: int,
                           rand_seed: int) -> str:
    """
    返回题面中用于展示的目标表达式，可能是若干个迹的加和。使用rand_seed保证与答案左端一致。
    """
    ast = _lhs_ast_many(tr_count, pattern_seq, mats, include_I_left, include_I_right, scalar_on, scalar_value, extra_I_prob, rand_seed)
    return _render(ast)

def build_canonical_answer(n_dim: int, tr_count: int, pattern_seq: List[int], mats: List[str],
                           include_I_left: bool, include_I_right: bool,
                           scalar_on: int, scalar_value: int,
                           extra_I_prob: int,
                           rand_seed: int) -> str:
    """
    依据题目参数构造唯一标准答案字符串：
    [[EqJ(LHS_fixed, RHS_standard)]]
    其中LHS_fixed为题面原始左端表达式字符串，RHS为按循环最小表示合并后的标准形式。
    约定：纯单位迹项作为常数省略，不计入标准右端。
    使用rand_seed确保LHS与题面展示一致。
    """
    lhs_ast = _lhs_ast_many(tr_count, pattern_seq, mats, include_I_left, include_I_right, scalar_on, scalar_value, extra_I_prob, rand_seed)
    lhs_str = _render(lhs_ast)
    rhs = _canonical_rhs_str(lhs_ast)
    return f"[[EqJ({lhs_str}, {rhs})]]"

# ========== 唯一性验证（基础与强化） ==========
def _lhs_equivalent_variants(ast) -> List[tuple]:
    """构造与ast等价的若干基础变体以检测规范化唯一性。"""
    variants = [ast]

    # 变体1：对每个tr的核心在左右乘单位
    def tweak_tr(node, left: bool, right: bool):
        tag = node[0]
        if tag == 'tr':
            core = node[1]
            if left:
                core = ('mult', ('I',), core)
            if right:
                core = ('mult', core, ('I',))
            return ('tr', core)
        if tag in ('add', 'mult'):
            return (tag, tweak_tr(node[1], left, right), tweak_tr(node[2], left, right))
        if tag == 'scal':
            return ('scal', node[1], tweak_tr(node[2], left, right))
        return node

    variants.append(tweak_tr(ast, True, False))
    variants.append(tweak_tr(ast, False, True))
    variants.append(tweak_tr(ast, True, True))

    # 变体2：顶层若为add，尝试交换左右子式
    def swap_top_add(node):
        if node[0] == 'add':
            return ('add', node[2], node[1])
        return node
    variants.append(swap_top_add(ast))

    return variants

def _flatten_mult(node) -> Optional[List[tuple]]:
    """若node是仅由mult串联（允许出现sym、I、scal，且不含add）的结构，则返回扁平因子列表；否则None。"""
    def collect(n, out: List[tuple]) -> bool:
        tag = n[0]
        if tag == 'mult':
            return collect(n[1], out) and collect(n[2], out)
        elif tag == 'scal':
            # scal系数不作为因子参与循环置换，仅递归子式
            return collect(n[2], out)
        elif tag == 'sym':
            out.append(n)
            return True
        elif tag == 'I':
            out.append(n)
            return True
        else:
            # 出现add或其他节点，不能视为纯乘法链
            return False
    res: List[tuple] = []
    if collect(node, res):
        return res
    return None

def _reassociate_mult_from_list(factors: List[tuple], rnd: random.Random) -> tuple:
    """将因子列表按随机右结合或左结合重构为乘法链。"""
    if not factors:
        return _I()
    if len(factors) == 1:
        return factors[0]
    # 随机选择结合方向
    if rnd.random() < 0.5:
        # 右结合
        s = factors[-1]
        for i in range(len(factors) - 2, -1, -1):
            s = _mult(factors[i], s)
        return s
    else:
        # 左结合
        s = factors[0]
        for i in range(1, len(factors)):
            s = _mult(s, factors[i])
        return s

def _rotate_factors(factors: List[tuple], k: int) -> List[tuple]:
    n = len(factors)
    if n == 0:
        return factors
    k = k % n
    return factors[k:] + factors[:k]

def _random_rewrite(node, rnd: random.Random):
    """随机等价变换：仅在tr内部进行循环旋转与乘法重结合；允许适度的单位插入与加法重排。"""
    def rw(n):
        tag = n[0]
        if tag == 'tr':
            core = n[1]
            # 尝试循环置换与结合律
            flat = _flatten_mult(core)
            if flat and len(flat) >= 2:
                # 随机旋转
                if rnd.random() < 0.7:
                    shift = rnd.randint(0, len(flat) - 1)
                    flat = _rotate_factors(flat, shift)
                # 随机重结合
                core2 = _reassociate_mult_from_list(flat, rnd)
            else:
                core2 = core
            # 随机插入单位
            if rnd.random() < 0.3:
                if rnd.random() < 0.5:
                    core2 = _mult(_I(), core2)
                else:
                    core2 = _mult(core2, _I())
            return ('tr', core2)
        elif tag == 'add':
            L = rw(n[1])
            R = rw(n[2])
            # 加法节点随机重排（交换左右）
            if rnd.random() < 0.5:
                return ('add', R, L)
            return ('add', L, R)
        elif tag == 'scal':
            child = rw(n[2])
            # 保持等价但避免过度分配引起字符串组织差异：不过度做分配
            return ('scal', n[1], child)
        elif tag in ('mult',):
            return ('mult', rw(n[1]), rw(n[2]))
        else:
            return n
    return rw(node)

def _terms_dict_equal(ast1, ast2) -> bool:
    """比较两棵AST的标准项集合是否完全相同。"""
    d1 = _combine_like_terms(_expand_to_terms(ast1))
    d2 = _combine_like_terms(_expand_to_terms(ast2))
    return d1 == d2

def verify_unique(n_dim: int, tr_count: int, pattern_seq: List[int], mats: List[str],
                  include_I_left: bool, include_I_right: bool,
                  scalar_on: int, scalar_value: int,
                  extra_I_prob: int,
                  rand_seed: int) -> bool:
    """
    基础唯一性校验：对等价变体求解并比较标准项集合，应完全一致。
    左端统一固定为题面原始表达式。
    约定与题面一致：纯单位迹项作为常数省略。
    """
    try:
        base_ast = _lhs_ast_many(tr_count, pattern_seq, mats, include_I_left, include_I_right, scalar_on, scalar_value, extra_I_prob, rand_seed)
        if not _has_non_identity_term(base_ast):
            return False
        for v in _lhs_equivalent_variants(base_ast):
            if not _terms_dict_equal(base_ast, v):
                return False
        return True
    except Exception:
        return False

def verify_strong_unique(n_dim: int, tr_count: int, pattern_seq: List[int], mats: List[str],
                         include_I_left: bool, include_I_right: bool,
                         scalar_on: int, scalar_value: int,
                         extra_I_prob: int,
                         rand_seed: int,
                         time_limit_sec: float = 2.0, max_tries: int = 200) -> bool:
    """
    强化唯一性验证：在时间与次数上限内，对随机生成的等价变体进行标准项集合比对。
    比对仅针对RHS项集合，LHS固定为题面原始表达式字符串。
    约定与题面一致：纯单位迹项作为常数省略。
    同时要求标准右端至少含一个非单位因子的迹项（非平凡性）。
    使用rand_seed保证基础AST与题面一致。
    """
    try:
        base_ast = _lhs_ast_many(tr_count, pattern_seq, mats, include_I_left, include_I_right, scalar_on, scalar_value, extra_I_prob, rand_seed)
        if not _has_non_identity_term(base_ast):
            return False

        rnd = random.Random(int(rand_seed) ^ 0x9E3779B1)
        start = time.time()
        tries = 0
        while tries < max_tries and (time.time() - start) < time_limit_sec:
            v = _random_rewrite(base_ast, rnd)
            if not _terms_dict_equal(base_ast, v):
                return False
            tries += 1

        # 额外基础变体也检查一遍
        for v in _lhs_equivalent_variants(base_ast):
            if not _terms_dict_equal(base_ast, v):
                return False
        return True
    except Exception:
        return False

def build_rule_text(n_dim: int, alias_mode: int, rule_order_seed: int) -> str:
    """
    构造题面规则文字，顺序随机且句式有变化，但语义等价。
    返回编号规则段落（不含前置定义）。
    增补标准形式书写规范：右结合写法 排序 删除单位 因子循环最小表示 系数规范 纯单位迹项省略。
    同时明确 EqJ 的判定基准与右端不显示常数项的显示约定。
    """
    # 句式备选
    if alias_mode % 2 == 0:
        s1 = "乘法具有结合律 且单位矩阵参与乘法保持不变 multJ(I′, X) 等于 X 且 multJ(X, I′) 等于 X"
        s2 = "加法具有交换律与结合律"
        s3 = "乘法对加法满足分配律 multJ(X, addJ(Y, Z)) 等于 addJ(multJ(X, Y), multJ(X, Z)) 且 multJ(addJ(Y, Z), X) 等于 addJ(multJ(Y, X), multJ(Z, X))"
        s4 = "迹算子具有线性性 trJ(addJ(X, Y)) 等于 addJ(trJ(X), trJ(Y)) 且 trJ(scalJ(c, X)) 等于 scalJ(c, trJ(X))"
        s5 = "迹对循环置换不变 trJ(multJ(X, Y)) 等于 trJ(multJ(Y, X)) 三个及以上因子时在循环置换下保持不变"
        s6 = f"标准形式约定 只含单位矩阵的迹项的值为 {n_dim} 属常数项 在标准右端表示中不予保留"
    else:
        s1 = "存在单位矩阵 I′ 满足乘法恒等 multJ(I′, X) 等于 X 与 multJ(X, I′) 等于 X 同时乘法满足结合律"
        s2 = "加法满足交换律与结合律"
        s3 = "分配律成立 对任意 X Y Z 有 multJ(X, addJ(Y, Z)) 等于 addJ(multJ(X, Y), multJ(X, Z)) 且 multJ(addJ(Y, Z), X) 等于 addJ(multJ(Y, X), multJ(Z, X))"
        s4 = "迹的线性性成立 trJ(addJ(X, Y)) 等于 addJ(trJ(X), trJ(Y)) 且 trJ(scalJ(c, X)) 等于 scalJ(c, trJ(X))"
        s5 = "迹在循环置换下不变 对二因子与多因子情形均成立"
        s6 = f"标准形式约定 只含单位矩阵的迹项数值为 {n_dim} 视为常数 在标准右端省略 仅保留含非单位因子的迹项"

    # 统一书写规范
    s7 = "标准形式书写规范 各项之间按唯一表示的字典序从小到大排列 每一项内部先在循环置换等价类中选取字典序最小的因子序列表示 多因子乘法采用右结合的写法 例如 multJ(a, multJ(b, c)) 多项加和采用右结合的写法 例如 addJ(t1, addJ(t2, t3)) 每一项内部的单位因子 I′ 可删除 系数等于 1 时不写系数 系数大于 1 时写作 scalJ(c, trJ(...)) 只含单位的迹项作为常数在标准右端省略"

    # 新增：EqJ 比较语义与右端不显示常数项的显示约定
    s8 = "等式记号 EqJ 表示在上述规则与标准形式约定下的等价 其右端仅显示由含非单位因子的迹项组成的部分 任何只含单位矩阵的迹项所对应的常数项不显示"

    rules = [s1, s2, s3, s4, s5, s6, s7, s8]
    rng = random.Random(int(rule_order_seed))
    idxs = list(range(len(rules)))
    rng.shuffle(idxs)

    ordered = []
    for i, k in enumerate(idxs, start=1):
        ordered.append(f"{i} {rules[k]}")
    return "\n".join(ordered)