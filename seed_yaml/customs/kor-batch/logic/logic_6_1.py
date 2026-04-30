# logic_6_20.py
import random
from typing import List, Dict, Any

# ---------------------------
# 随机与取值工具
# ---------------------------
def pick_one(seq):
    """从给定序列中随机选择一个元素。"""
    if not seq:
        raise ValueError("pick_one received empty sequence")
    return random.choice(seq)

def gen_t(user_num: int) -> int:
    """生成恰有人数t，范围为[2, max(2, user_num - 1)]。"""
    hi = max(2, user_num - 1)
    lo = 2 if hi >= 2 else 1
    lo = min(lo, hi)
    return random.randint(lo, hi)

def gen_r(user_num: int, bound_type: str) -> int:
    """根据边界类型生成r值。
    - atmost: [0, user_num]
    - atleast: [1, user_num]
    - exact: [0, user_num]
    """
    if bound_type == 'atleast':
        return random.randint(1, user_num)
    elif bound_type == 'atmost':
        return random.randint(0, user_num)
    elif bound_type == 'exact':
        return random.randint(0, user_num)
    else:
        return random.randint(0, user_num)

def pick_two_distinct(items: List[str]) -> List[str]:
    """从列表中选出两个不同元素，若元素不足两项，则重复第一个。"""
    if not items:
        return ['', '']
    if len(items) == 1:
        return [items[0], items[0]]
    a = random.choice(items)
    rest = [x for x in items if x != a]
    b = random.choice(rest) if rest else a
    return [a, b]

def user_limit_k_from_mode(mode: str) -> int:
    """将模式映射为数值K。none->0, at_most_1->1, at_most_2->2"""
    if mode == 'at_most_1':
        return 1
    if mode == 'at_most_2':
        return 2
    return 0

def gen_s(t_exact: int) -> int:
    """为至少s位额外知情者生成s，范围为[1, min(2, t_exact)]，若t_exact=0则返回0。"""
    if t_exact <= 0:
        return 0
    hi = min(2, t_exact)
    return random.randint(1, hi)

# ---------------------------
# 文本片段生成
# ---------------------------
def uniq_text(uniq_password: bool) -> str:
    """存在唯一还是存在一个的中文描述片段。"""
    return '存在唯一一个密码' if uniq_password else '存在一个密码'

def other_bound_text_ex(bound_type: str, scope: str, r: int) -> str:
    """其他密码的计数边界中文描述，带范围scope。"""
    scope_text = '对所有其他密码' if scope == 'for_all_others' else '至少一种其他密码'
    if bound_type == 'atmost':
        return f'{scope_text}被知道的不同用户数至多为 {r}'
    if bound_type == 'atleast':
        return f'{scope_text}被知道的不同用户数至少为 {r}'
    if bound_type == 'exact':
        return f'{scope_text}被知道的不同用户数恰为 {r}'
    return f'{scope_text}被知道的不同用户数满足给定边界 {r}'

def admin_policy_text(policy: str) -> str:
    """管理员策略中文描述。"""
    if policy == 'only_admins':
        return '且知道该密码的所有用户都是管理员'
    if policy == 'at_least_one_admin':
        return '且至少有一位管理员知道该密码'
    if policy == 'no_admin':
        return '且知道该密码的用户都不是管理员'
    return ''

def user_limit_text_k(k: int) -> str:
    """用户限制中文描述。"""
    if k == 1:
        return '且每个用户至多知道一个密码'
    if k == 2:
        return '且每个用户至多知道两个密码'
    return ''

def include_text(flag: bool, u: str) -> str:
    """包含某特定用户的中文描述。"""
    if not flag:
        return ''
    if not u:
        return ''
    return f'且知道该密码的用户中包含用户 {u}'

def exclude_text(flag: bool, u: str) -> str:
    """排除某特定用户的中文描述。"""
    if not flag:
        return ''
    if not u:
        return ''
    return f'且用户 {u} 不知道该密码'

def no_shared_other_text(flag: bool) -> str:
    """无共同其他密码的中文描述。"""
    if not flag:
        return ''
    return '且任意两位知道该密码的用户不存在共同的其他密码'

def atleast_other_text(flag: bool, s: int) -> str:
    """至少s位知其他密码的中文描述。"""
    if not flag or s <= 0:
        return ''
    return f'且至少有 {s} 位知道该密码的用户另外各自知道一个不同于该密码的其他密码'

def assemble_cn_statement3(uniq_text_piece: str, t_exact: int, admin_text_piece: str,
                           other_bound_text_piece: str, user_limit_text_piece: str,
                           include_text_piece: str, exclude_text_piece: str,
                           no_shared_other_text_piece: str, atleast_other_text_piece: str) -> str:
    """完整命题描述拼接，包含高级子句。"""
    parts = []
    base = f'{uniq_text_piece}被恰有 {t_exact} 位不同用户知道'
    parts.append(base)
    if admin_text_piece:
        parts.append(admin_text_piece)
    if other_bound_text_piece:
        parts.append(other_bound_text_piece)
    if user_limit_text_piece:
        parts.append(user_limit_text_piece)
    if include_text_piece:
        parts.append(include_text_piece)
    if exclude_text_piece:
        parts.append(exclude_text_piece)
    if no_shared_other_text_piece:
        parts.append(no_shared_other_text_piece)
    if atleast_other_text_piece:
        parts.append(atleast_other_text_piece)
    return '，'.join(parts)

def notation_block() -> str:
    """一阶逻辑记号中文说明，不包含英文引号。"""
    # 解释常用逻辑符号与格式约定
    return (
        '记号说明 ∀ 表示对所有对象 ∃ 表示存在一个对象 ∃! 表示存在且唯一 ¬ 表示非 '
        '∧ 表示且 ∨ 表示或 → 表示蕴含 Eq 表示相等 双中括号包裹表示完整公式 单个括号用于分组'
    )

# ---------- 公式构造工具 ----------
def _and_join(parts: List[str]) -> str:
    return ' ∧ '.join([p for p in parts if p])

def _or_join(parts: List[str]) -> str:
    return ' ∨ '.join([p for p in parts if p])

def _pairwise_distinct(vars_: List[str]) -> str:
    """两两不等式合取。"""
    pairs = []
    n = len(vars_)
    for i in range(n):
        for j in range(i + 1, n):
            pairs.append(f'¬Eq({vars_[i]}, {vars_[j]})')
    return ' ∧ '.join(pairs) if pairs else '⊤'

def _forall(vars_: List[str], body: str) -> str:
    if not vars_:
        return body
    quant = ' '.join([f'∀{v}' for v in vars_])
    return f'{quant} ({body})'

def _exists(vars_: List[str], body: str) -> str:
    if not vars_:
        return body
    quant = ' '.join([f'∃{v}' for v in vars_])
    return f'{quant} ({body})'

def _users_conj(vars_: List[str]) -> str:
    return ' ∧ '.join([f'User({v})' for v in vars_]) if vars_ else '⊤'

def _knows_conj(users: List[str], k: str) -> str:
    return ' ∧ '.join([f'Knows({u}, {k})' for u in users]) if users else '⊤'

# ---------- 基础块 ----------
def _target_exact_t_clause(k: str, t: int) -> str:
    """目标密码k恰有t个不同用户知道。"""
    uvars = [f'u{i+1}' for i in range(t)]
    base_left = _and_join([
        _users_conj(uvars),
        _pairwise_distinct(uvars),
        _knows_conj(uvars, k)
    ])
    w = 'w'
    right_inner = _or_join([f'Eq({w}, {u})' for u in uvars]) if uvars else '⊥'
    right = _forall([w], f'((User({w}) ∧ Knows({w}, {k})) → {right_inner})')
    return _exists(uvars, f'{base_left} ∧ {right}')

def _admin_clause(policy: str, k: str) -> str:
    """管理员相关约束。"""
    if policy == 'only_admins':
        w = 'w2'
        return _forall([w], f'((User({w}) ∧ Knows({w}, {k})) → Admin({w}))')
    elif policy == 'at_least_one_admin':
        z = 'z1'
        body = f'(User({z}) ∧ Knows({z}, {k}) ∧ Admin({z}))'
        return _exists([z], body)
    elif policy == 'no_admin':
        w = 'w3'
        return _forall([w], f'((User({w}) ∧ Knows({w}, {k})) → ¬Admin({w}))')
    return '⊤'

def _other_password_bound_clause(k: str, bound_type: str, r: int, scope: str) -> str:
    """其他密码计数边界，按scope为对所有或至少一个其他密码。"""
    k2 = 'k2'
    def atmost_body(k2sym: str) -> str:
        wvars = [f'w{i}' for i in range(r + 1)]
        users_conj = _users_conj(wvars)
        distinct = _pairwise_distinct(wvars)
        premise = _and_join([users_conj, distinct])
        deny_all_know = _or_join([f'¬Knows({w}, {k2sym})' for w in wvars]) if wvars else '⊤'
        inner = _forall(wvars, f'({premise} → {deny_all_know})')
        return inner

    def atleast_body(k2sym: str) -> str:
        yvars = [f'y{i+1}' for i in range(r)]
        base = _and_join([
            _users_conj(yvars),
            _pairwise_distinct(yvars),
            _knows_conj(yvars, k2sym)
        ]) if r > 0 else '⊤'
        inner = _exists(yvars, base) if r > 0 else '⊤'
        return inner

    def exact_body(k2sym: str) -> str:
        return f'({atleast_body(k2sym)} ∧ {atmost_body(k2sym)})'

    body_selector = atmost_body if bound_type == 'atmost' else atleast_body if bound_type == 'atleast' else exact_body

    if scope == 'for_all_others':
        inner = body_selector(k2)
        return _forall([k2], f'((Pass({k2}) ∧ ¬Eq({k2}, {k})) → {inner})')
    else:  # exists_other
        inner = body_selector(k2)
        return _exists([k2], f'((Pass({k2}) ∧ ¬Eq({k2}, {k})) ∧ {inner})')

def _user_limit_clause_k(k_lim: int) -> str:
    """每个用户至多知道K个密码的约束。K=1或2，否则返回⊤。"""
    u = 'u'
    if k_lim == 1:
        k1, k2 = 'k1', 'k2'
        body = f'((User({u}) ∧ Pass({k1}) ∧ Pass({k2}) ∧ Knows({u}, {k1}) ∧ Knows({u}, {k2})) → Eq({k1}, {k2}))'
        return _forall([u, k1, k2], body)
    elif k_lim == 2:
        k1, k2, k3 = 'k1', 'k2', 'k3'
        distinct = _pairwise_distinct([k1, k2, k3])
        premise = _and_join([f'User({u})', f'Pass({k1})', f'Pass({k2})', f'Pass({k3})',
                             f'Knows({u}, {k1})', f'Knows({u}, {k2})', f'Knows({u}, {k3})', distinct])
        eq_any = _or_join([f'Eq({k1}, {k2})', f'Eq({k1}, {k3})', f'Eq({k2}, {k3})'])
        body = f'({premise} → {eq_any})'
        return _forall([u, k1, k2, k3], body)
    else:
        return '⊤'

# ---------- 高阶块 ----------
def _no_shared_other_pair_clause(k: str) -> str:
    """任意两位知道k的用户不存在共同的其他密码。"""
    u1, u2, kx = 'u1s', 'u2s', 'kx'
    premise = _and_join([
        f'User({u1})', f'User({u2})', f'Pass({kx})',
        f'Knows({u1}, {k})', f'Knows({u2}, {k})',
        f'¬Eq({u1}, {u2})', f'¬Eq({kx}, {k})'
    ])
    concl = f'¬(Knows({u1}, {kx}) ∧ Knows({u2}, {kx}))'
    return _forall([u1, u2, kx], f'({premise} → {concl})')

def _atleast_s_have_other_clause(k: str, s: int) -> str:
    """至少s位知道k的用户另外各自知道一个非k的其他密码。"""
    if s <= 0:
        return '⊤'
    yvars = [f'y{i+1}' for i in range(s)]
    base_parts = [_users_conj(yvars), _pairwise_distinct(yvars)]
    know_k_parts = [f'Knows({yi}, {k})' for yi in yvars]
    other_exist_parts = []
    for i, yi in enumerate(yvars, start=1):
        koth = f'koth{i}'
        other_exist_parts.append(_exists([koth], f'(Pass({koth}) ∧ ¬Eq({koth}, {k}) ∧ Knows({yi}, {koth}))'))
    body = _and_join(base_parts + know_k_parts + other_exist_parts)
    return _exists(yvars, body)

# ---------- 答案规范与渲染 ----------
def is_canonical_formula(s: str) -> bool:
    """答案规范性校验：必须以[[开头，]]结尾，且不包含重复空格。"""
    if not isinstance(s, str):
        return False
    if not (s.startswith('[[') and s.endswith(']]')):
        return False
    if '  ' in s:
        return False
    return True

def opts_all_canonical(bundle: Dict[str, Any]) -> bool:
    """校验bundle中四个选项均为规范公式。"""
    if not isinstance(bundle, dict):
        return False
    opts = bundle.get('opts', [])
    if not isinstance(opts, list) or len(opts) != 4:
        return False
    for s in opts:
        if not is_canonical_formula(s):
            return False
    return True

def ensure_unique_answer(users: List[str],
                         passwords: List[str],
                         t_exact: int,
                         uniq_password: bool,
                         other_bound_type: str,
                         other_bound_val: int,
                         other_scope: str,
                         admin_policy: str,
                         user_limit_k: int,
                         include_user_flag: bool,
                         include_user: str,
                         exclude_user_flag: bool,
                         exclude_user: str,
                         no_shared_other_flag: bool,
                         atleast_other_flag: bool,
                         s_atleast: int) -> bool:
    """唯一解与一致性快速校验，不做求解，仅做参数层筛选。"""
    # 基本长度与范围校验
    if not users or not passwords:
        return False
    if t_exact < 1:
        return False
    # include 与 exclude 不得指向同一用户
    if include_user_flag and exclude_user_flag and include_user and exclude_user and include_user == exclude_user:
        return False
    # s_atleast 不得超过 t_exact
    if atleast_other_flag and s_atleast > t_exact:
        return False
    # 若用户上限为1，则不能要求至少一位知其他密码
    if user_limit_k == 1 and atleast_other_flag:
        return False
    # 至少一个核心约束存在（保证命题不退化）
    core = any([
        uniq_password is True or uniq_password is False,
        other_bound_type in ('atmost', 'atleast', 'exact'),
        admin_policy in ('only_admins', 'at_least_one_admin', 'no_admin'),
        user_limit_k in (0, 1, 2),
        include_user_flag,
        exclude_user_flag,
        no_shared_other_flag,
        atleast_other_flag
    ])
    if not core:
        return False
    return True

def render_formula(users: List[str],
                   passwords: List[str],
                   t_exact: int,
                   uniq_password: bool,
                   other_bound_type: str,
                   other_bound_val: int,
                   other_scope: str,
                   admin_policy: str,
                   user_limit_k: int,
                   include_user_flag: bool,
                   include_user: str,
                   exclude_user_flag: bool,
                   exclude_user: str,
                   no_shared_other_flag: bool,
                   atleast_other_flag: bool,
                   s_atleast: int) -> str:
    """将参数映射为唯一规范的一阶逻辑公式，双中括号包裹。"""
    k = 'k'
    quant = '∃!' if uniq_password else '∃'
    exact_t_block = _target_exact_t_clause(k, t_exact)
    admin_block = _admin_clause(admin_policy, k)
    other_clause = _other_password_bound_clause(k, other_bound_type, other_bound_val, other_scope)
    user_limit_clause = _user_limit_clause_k(user_limit_k) if user_limit_k in (1, 2) else None

    # include / exclude 用户约束
    include_clause = None
    if include_user_flag and include_user:
        z = 'z_in'
        include_clause = _exists([z], f'(User({z}) ∧ Eq({z}, {include_user}) ∧ Knows({z}, {k}))')

    exclude_clause = None
    if exclude_user_flag and exclude_user:
        w = 'w_ex'
        exclude_clause = _forall([w], f'((Eq({w}, {exclude_user}) ∧ User({w})) → ¬Knows({w}, {k}))')

    no_shared_clause = _no_shared_other_pair_clause(k) if no_shared_other_flag else None
    atleast_other_clause = _atleast_s_have_other_clause(k, s_atleast) if atleast_other_flag else None

    phi_parts = [f'Pass({k})', exact_t_block, admin_block, other_clause]
    if user_limit_clause and user_limit_clause != '⊤':
        phi_parts.append(user_limit_clause)
    if include_clause:
        phi_parts.append(include_clause)
    if exclude_clause:
        phi_parts.append(exclude_clause)
    if no_shared_clause:
        phi_parts.append(no_shared_clause)
    if atleast_other_clause and atleast_other_clause != '⊤':
        phi_parts.append(atleast_other_clause)

    phi = _and_join([p for p in phi_parts if p and p != '⊤'])
    result = f'[[{quant}{k} ({phi})]]'
    return result

# ---------- 选择题辅助 ----------
def _pick_different_admin(policy: str) -> str:
    choices = ['only_admins', 'at_least_one_admin', 'no_admin']
    alts = [p for p in choices if p != policy]
    return random.choice(alts) if alts else policy

def _toggle_scope(scope: str) -> str:
    return 'exists_other' if scope == 'for_all_others' else 'for_all_others'

def _clamp_t(new_t: int, user_num: int) -> int:
    lo = 2
    hi = max(2, user_num - 1)
    return max(lo, min(hi, new_t))

def gen_mc_options(users: List[str],
                   passwords: List[str],
                   t_exact: int,
                   uniq_password: bool,
                   other_bound_type: str,
                   other_bound_val: int,
                   other_scope: str,
                   admin_policy: str,
                   user_limit_k: int,
                   include_user_flag: bool,
                   include_user: str,
                   exclude_user_flag: bool,
                   exclude_user: str,
                   no_shared_other_flag: bool,
                   atleast_other_flag: bool,
                   s_atleast: int) -> Dict[str, Any]:
    """
    生成四个选项（含唯一正确项）的bundle:
    返回 {'opts': [str,str,str,str], 'answer': int}
    """
    correct = render_formula(users, passwords, t_exact, uniq_password, other_bound_type, other_bound_val,
                             other_scope, admin_policy, user_limit_k, include_user_flag, include_user,
                             exclude_user_flag, exclude_user, no_shared_other_flag, atleast_other_flag, s_atleast)

    user_num = len(users)

    # 构造若干错误参数变体
    variants = []

    # 1) 切换唯一性
    variants.append(dict(t=t_exact, uq=not uniq_password, scope=other_scope, adm=admin_policy,
                         tl=user_limit_k, inc=include_user_flag, exc=exclude_user_flag,
                         nsh=no_shared_other_flag, atl=atleast_other_flag, sval=s_atleast))
    # 2) 切换范围量词
    variants.append(dict(t=t_exact, uq=uniq_password, scope=_toggle_scope(other_scope), adm=admin_policy,
                         tl=user_limit_k, inc=include_user_flag, exc=exclude_user_flag,
                         nsh=no_shared_other_flag, atl=atleast_other_flag, sval=s_atleast))
    # 3) 改变管理员策略
    variants.append(dict(t=t_exact, uq=uniq_password, scope=other_scope, adm=_pick_different_admin(admin_policy),
                         tl=user_limit_k, inc=include_user_flag, exc=exclude_user_flag,
                         nsh=no_shared_other_flag, atl=atleast_other_flag, sval=s_atleast))
    # 4) 改变t(±1)
    t_alt = _clamp_t(t_exact + (1 if random.choice([True, False]) else -1), user_num)
    if t_alt == t_exact:
        t_alt = _clamp_t(t_exact + 1, user_num)
    variants.append(dict(t=t_alt, uq=uniq_password, scope=other_scope, adm=admin_policy,
                         tl=user_limit_k, inc=include_user_flag, exc=exclude_user_flag,
                         nsh=no_shared_other_flag, atl=atleast_other_flag, sval=s_atleast))
    # 5) 切换 include / exclude 标志
    variants.append(dict(t=t_exact, uq=uniq_password, scope=other_scope, adm=admin_policy,
                         tl=user_limit_k, inc=(not include_user_flag), exc=exclude_user_flag,
                         nsh=no_shared_other_flag, atl=atleast_other_flag, sval=s_atleast))
    variants.append(dict(t=t_exact, uq=uniq_password, scope=other_scope, adm=admin_policy,
                         tl=user_limit_k, inc=include_user_flag, exc=(not exclude_user_flag),
                         nsh=no_shared_other_flag, atl=atleast_other_flag, sval=s_atleast))
    # 6) 切换“无共享其他密码”
    variants.append(dict(t=t_exact, uq=uniq_password, scope=other_scope, adm=admin_policy,
                         tl=user_limit_k, inc=include_user_flag, exc=exclude_user_flag,
                         nsh=(not no_shared_other_flag), atl=atleast_other_flag, sval=s_atleast))
    # 7) 切换“至少s位”标志
    variants.append(dict(t=t_exact, uq=uniq_password, scope=other_scope, adm=admin_policy,
                         tl=user_limit_k, inc=include_user_flag, exc=exclude_user_flag,
                         nsh=no_shared_other_flag, atl=(not atleast_other_flag), sval=s_atleast))

    wrong_set = []
    seen = set()
    for v in variants:
        f = render_formula(users, passwords,
                           v['t'], v['uq'], other_bound_type, other_bound_val,
                           v['scope'], v['adm'], v['tl'],
                           v['inc'], include_user,
                           v['exc'], exclude_user,
                           v['nsh'], v['atl'], v['sval'])
        if f != correct and f not in seen:
            wrong_set.append(f)
            seen.add(f)
        if len(wrong_set) >= 10:
            break

    # 若仍不足，退化为再随机扰动多个位点
    while len(wrong_set) < 3:
        t_rand = _clamp_t(max(2, t_exact + random.choice([-2, -1, 1, 2])), user_num)
        adm_rand = _pick_different_admin(admin_policy)
        scope_rand = _toggle_scope(other_scope) if random.choice([True, False]) else other_scope
        inc_rand = not include_user_flag if random.choice([True, False]) else include_user_flag
        exc_rand = not exclude_user_flag if random.choice([True, False]) else exclude_user_flag
        nsh_rand = not no_shared_other_flag if random.choice([True, False]) else no_shared_other_flag
        atl_rand = not atleast_other_flag if random.choice([True, False]) else atleast_other_flag
        f2 = render_formula(users, passwords, t_rand, uniq_password, other_bound_type, other_bound_val,
                            scope_rand, adm_rand, user_limit_k, inc_rand, include_user,
                            exc_rand, exclude_user, nsh_rand, atl_rand, s_atleast)
        if f2 != correct and f2 not in seen:
            wrong_set.append(f2)
            seen.add(f2)
        if len(seen) > 40:
            break

    # 截取三条错误项
    wrongs = wrong_set[:3]
    # 万一仍不足，兜底用切换唯一性/范围/管理员的多重组合
    while len(wrongs) < 3:
        alt = render_formula(users, passwords, _clamp_t(t_exact+1, user_num), not uniq_password,
                             other_bound_type, other_bound_val, _toggle_scope(other_scope),
                             _pick_different_admin(admin_policy), user_limit_k,
                             include_user_flag, include_user, exclude_user_flag, exclude_user,
                             no_shared_other_flag, atleast_other_flag, s_atleast)
        if alt != correct and alt not in wrongs:
            wrongs.append(alt)
        else:
            # 简单地再切换一个标志
            alt2 = render_formula(users, passwords, t_exact, uniq_password, other_bound_type, other_bound_val,
                                  _toggle_scope(other_scope), admin_policy, user_limit_k,
                                  False, include_user, False, exclude_user,
                                  no_shared_other_flag, atleast_other_flag, s_atleast)
            if alt2 != correct and alt2 not in wrongs:
                wrongs.append(alt2)
        if len(wrongs) > 10:
            break

    options = [correct] + wrongs[:3]
    random.shuffle(options)
    answer_idx = options.index(correct)
    return {'opts': options, 'answer': answer_idx}

def format_options_block(bundle_or_list: Any) -> str:
    """将选项列表格式化为A-D多行文本。"""
    if isinstance(bundle_or_list, dict):
        opts = bundle_or_list.get('opts', [])
    else:
        opts = bundle_or_list
    labels = ['A', 'B', 'C', 'D']
    lines = []
    for i, s in enumerate(opts[:4]):
        lines.append(f'{labels[i]}. {s}')
    return '\n'.join(lines)

def idx_to_letter(i: int) -> str:
    """将索引0..3映射为字母A..D。"""
    if isinstance(i, int) and 0 <= i < 4:
        return 'ABCD'[i]
    return 'A'

def is_valid_mc_answer(ans: str) -> bool:
    """校验答案字母是否合法。"""
    return isinstance(ans, str) and ans in ['A', 'B', 'C', 'D']

def mc_bundle_valid(bundle: Dict[str, Any],
                    users: List[str],
                    passwords: List[str],
                    t_exact: int,
                    uniq_password: bool,
                    other_bound_type: str,
                    other_bound_val: int,
                    other_scope: str,
                    admin_policy: str,
                    user_limit_k: int,
                    include_user_flag: bool,
                    include_user: str,
                    exclude_user_flag: bool,
                    exclude_user: str,
                    no_shared_other_flag: bool,
                    atleast_other_flag: bool,
                    s_atleast: int) -> bool:
    """校验选择题bundle：4项互异，且唯一正确项等于规范公式。"""
    if not isinstance(bundle, dict):
        return False
    opts = bundle.get('opts', [])
    ans_idx = bundle.get('answer', None)
    if not isinstance(opts, list) or len(opts) != 4:
        return False
    if not all(isinstance(x, str) for x in opts):
        return False
    if len(set(opts)) != 4:
        return False
    if not isinstance(ans_idx, int) or not (0 <= ans_idx < 4):
        return False
    # 正确公式核对
    correct = render_formula(users, passwords, t_exact, uniq_password, other_bound_type, other_bound_val,
                             other_scope, admin_policy, user_limit_k, include_user_flag, include_user,
                             exclude_user_flag, exclude_user, no_shared_other_flag, atleast_other_flag, s_atleast)
    if opts[ans_idx] != correct:
        return False
    # 其他三项都不应等于正确
    for i, s in enumerate(opts):
        if i != ans_idx and s == correct:
            return False
    return True