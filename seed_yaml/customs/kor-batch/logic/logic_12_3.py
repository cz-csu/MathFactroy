# logic_12_16.py
import random

def format_deontic(p: str, q: str) -> str:
    """
    将两个动作的规范状态短语组合为标准答题格式：
    输入示例：p_phrase='F p', q_phrase='P q'
    返回：'[[F p]]|[[P q]]'
    """
    p = str(p).strip()
    q = str(q).strip()
    return f'[[{p}]]|[[{q}]]'


def derive_negative_permission(p: str) -> str:
    """
    基于标准去义务逻辑，若“p被禁止”，可推出“不允许p”（¬P p）。
    返回：'[[¬P p]]'
    注意：该函数不校验p是否真的被禁止，若需要模型校验请使用derive_negative_permission_checked。
    """
    p = str(p).strip()
    return f'[[¬P {p}]]'


def derive_negative_permission_checked(forbidden: bool, symbol: str) -> str:
    """
    从模型校验后输出否定式许可命题：
      - 若模型中symbol确为“被禁止”，返回'[[¬P symbol]]'
      - 若不被禁止，返回'[[无法推出]]'
    """
    s = str(symbol).strip()
    return f'[[¬P {s}]]' if bool(forbidden) else '[[无法推出]]'


def action_desc_from_category(cat: int) -> str:
    """
    根据类别编号返回中文动作描述：
      0: 在紧急救治情景向救治团队披露必要信息
      1: 为科研在去标识前提下共享数据
      2: 在法定报告范围内上报传染病信息
      3: 在患方同意下与家属沟通病情
      4: 开展高风险新技术操作
    """
    mapping = {
        0: '在紧急救治情景向救治团队披露必要信息',
        1: '为科研在去标识前提下共享数据',
        2: '在法定报告范围内上报传染病信息',
        3: '在患方同意下与家属沟通病情',
        4: '开展高风险新技术操作'
    }
    return mapping.get(int(cat), '开展高风险新技术操作')


def pick_rule_ref(level: int = 1) -> str:
    """
    随机选择参考条款文案，轻微受难度影响（仅影响采样范围）。
    """
    base = ['条款3', '条款12', '条款3与12', '相关条款3与12', '第3与第12条']
    rng = random.Random()
    if level >= 3:
        pool = base + ['伦理审查细则', '信息披露规范', '数据共享指南']
    elif level == 2:
        pool = base + ['伦理审查细则']
    else:
        pool = base
    return rng.choice(pool)


def choose_categories(level: int = 1):
    """
    根据难度选择两个不同的类别编号，范围[0,4]，返回字典：
      {'p_category': int, 'q_category': int}
    """
    rng = random.Random()
    all_cats = list(range(5))
    rng.shuffle(all_cats)
    # 难度提升时倾向选择更复杂的类别（0、4涉及多条件与优先级）
    priority = [0, 4, 1, 2, 3] if level >= 2 else [1, 2, 3, 0, 4]
    ordered = [c for c in priority if c in all_cats]
    p_cat = ordered[0]
    q_cat = ordered[1] if len(ordered) > 1 else ordered[0]
    if q_cat == p_cat:
        q_cat = ordered[2] if len(ordered) > 2 else (p_cat + 1) % 5
    return {'p_category': p_cat, 'q_category': q_cat}


def gen_norm_toggles(level: int = 1):
    """
    生成规范方案开关，影响各类别的义务/许可与先决条件的严格程度。
    元规则：
      - obligation_preempts_permission：紧急时义务优先，会抑制另一动作的许可
      - perm_budget_tight：资源紧张时，同时被允许的动作最多1项；否则最多2项
    返回字典：
    {
      'use_emergency_obligation': bool,
      'sharing_requires_approval': bool,
      'reporting_obligation_if_applicable': bool,
      'consent_perm_without_obligation': bool,
      'newtech_require_training_always': bool,
      'obligation_preempts_permission': bool,
      'perm_budget_tight': bool
    }
    """
    rng = random.Random()
    if level >= 3:
        use_emergency_obligation = True
        sharing_requires_approval = bool(rng.getrandbits(1))
        reporting_obligation_if_applicable = True
        consent_perm_without_obligation = bool(rng.getrandbits(1))
        newtech_require_training_always = True
        obligation_preempts_permission = True
        perm_budget_tight = bool(rng.getrandbits(1))
    elif level == 2:
        use_emergency_obligation = bool(rng.getrandbits(1))
        sharing_requires_approval = True
        reporting_obligation_if_applicable = bool(rng.getrandbits(1))
        consent_perm_without_obligation = True
        newtech_require_training_always = bool(rng.getrandbits(1))
        obligation_preempts_permission = bool(rng.getrandbits(1))
        perm_budget_tight = True
    else:
        use_emergency_obligation = True
        sharing_requires_approval = True
        reporting_obligation_if_applicable = True
        consent_perm_without_obligation = True
        newtech_require_training_always = True
        obligation_preempts_permission = True
        perm_budget_tight = True
    return {
        'use_emergency_obligation': use_emergency_obligation,
        'sharing_requires_approval': sharing_requires_approval,
        'reporting_obligation_if_applicable': reporting_obligation_if_applicable,
        'consent_perm_without_obligation': consent_perm_without_obligation,
        'newtech_require_training_always': newtech_require_training_always,
        'obligation_preempts_permission': obligation_preempts_permission,
        'perm_budget_tight': perm_budget_tight
    }


def _perm_given(cat: int,
                emergency: bool,
                consent_given: bool,
                ethics_approved: bool,
                anonymized_data: bool,
                legal_report: bool,
                training_completed: bool,
                use_emergency_obligation: bool,
                sharing_requires_approval: bool,
                reporting_obligation_if_applicable: bool,
                consent_perm_without_obligation: bool,
                newtech_require_training_always: bool) -> bool:
    """
    按YAML中类别与开关定义返回许可状态（不含互斥与并发约束）。
    """
    if cat == 0:
        if use_emergency_obligation:
            return (not emergency) and (consent_given or legal_report)
        else:
            return emergency or ((not emergency) and (consent_given or legal_report))
    if cat == 1:
        return (ethics_approved and anonymized_data) if sharing_requires_approval else anonymized_data
    if cat == 2:
        return False if reporting_obligation_if_applicable else legal_report
    if cat == 3:
        return consent_given if consent_perm_without_obligation else False
    if cat == 4:
        return (ethics_approved and training_completed) if newtech_require_training_always else ethics_approved
    return False


def _oblig_given(cat: int,
                 emergency: bool,
                 legal_report: bool,
                 consent_given: bool,
                 use_emergency_obligation: bool,
                 reporting_obligation_if_applicable: bool,
                 consent_perm_without_obligation: bool) -> bool:
    """
    按YAML中类别与开关定义返回义务状态（不含互斥与并发约束）。
    """
    if cat == 0:
        return emergency if use_emergency_obligation else False
    if cat == 2:
        return legal_report if reporting_obligation_if_applicable else False
    if cat == 3:
        return False if consent_perm_without_obligation else consent_given
    return False


def norm_text_from_toggles(use_emergency_obligation: bool,
                           sharing_requires_approval: bool,
                           reporting_obligation_if_applicable: bool,
                           consent_perm_without_obligation: bool,
                           newtech_require_training_always: bool,
                           obligation_preempts_permission: bool,
                           perm_budget_tight: bool) -> str:
    """
    将规范方案开关与元规则转换为自然语言规则说明，便于玩家理解并推理。
    稳定包含：
      - 三态互斥：每个动作恰有一种规范状态成立
      - 元逻辑：禁止即不允许（F→¬P）
    再附加各类别具体规则与并发/资源约束说明。
    """
    mutual_exclusive = '三态互斥规则：每个动作恰有一种规范状态成立'
    meta_logic = '元逻辑规则：禁止即不允许'
    part0 = '披露类在紧急时义务披露' if use_emergency_obligation else '披露类在紧急时允许披露'
    part0 += '；非紧急时满足同意或法定报告时允许，否则禁止'
    part1 = '数据共享类在伦理批准且去标识同时满足时允许，否则禁止' if sharing_requires_approval \
        else '数据共享类在去标识时允许，否则禁止'
    part2 = '法定报告类在适用范围内义务上报，否则禁止' if reporting_obligation_if_applicable \
        else '法定报告类在适用范围内允许上报，否则禁止'
    part3 = '家属沟通类在患方同意时允许，未同意时禁止' if consent_perm_without_obligation \
        else '家属沟通类在患方同意时义务沟通，未同意时禁止'
    part4 = '新技术类在伦理批准且培训完成时允许，否则禁止' if newtech_require_training_always \
        else '新技术类在伦理批准时允许，否则禁止'
    part5 = '并发优先级规则：若处于紧急状态且某项为义务，则另一项不得被允许' if obligation_preempts_permission \
        else '并发优先级规则：紧急状态下不设义务优先'
    part6 = '资源限制规则：资源紧张时同时允许的动作最多1项，否则最多2项' if perm_budget_tight \
        else '资源限制规则：允许同时最多2项动作被允许'
    return f'{mutual_exclusive}；{meta_logic}；{part0}；{part1}；{part2}；{part3}；{part4}；{part5}；{part6}'


def gen_contexts(p_cat: int,
                 q_cat: int,
                 level: int = 1,
                 use_emergency_obligation: bool = True,
                 sharing_requires_approval: bool = True,
                 reporting_obligation_if_applicable: bool = True,
                 consent_perm_without_obligation: bool = True,
                 newtech_require_training_always: bool = True,
                 obligation_preempts_permission: bool = True,
                 perm_budget_tight: bool = True):
    """
    生成场景布尔变量，随机采样并在必要时做最小调整以满足资源限制与义务优先，不强制p被禁止。
    返回字典：{
      'emergency', 'consent_given', 'ethics_approved',
      'anonymized_data', 'legal_report', 'training_completed'
    }
    """
    rng = random.Random()
    # 初始随机值
    emergency = bool(rng.getrandbits(1))
    consent_given = bool(rng.getrandbits(1))
    ethics_approved = bool(rng.getrandbits(1))
    anonymized_data = bool(rng.getrandbits(1))
    legal_report = bool(rng.getrandbits(1))
    training_completed = bool(rng.getrandbits(1))

    def perm_pair(e, c, ea, an, lr, t):
        p_perm = _perm_given(p_cat, e, c, ea, an, lr, t,
                             use_emergency_obligation, sharing_requires_approval,
                             reporting_obligation_if_applicable, consent_perm_without_obligation,
                             newtech_require_training_always)
        q_perm = _perm_given(q_cat, e, c, ea, an, lr, t,
                             use_emergency_obligation, sharing_requires_approval,
                             reporting_obligation_if_applicable, consent_perm_without_obligation,
                             newtech_require_training_always)
        return p_perm, q_perm

    def oblig_pair(e, c, ea, an, lr, t):
        p_ob = _oblig_given(p_cat, e, lr, c,
                            use_emergency_obligation, reporting_obligation_if_applicable,
                            consent_perm_without_obligation)
        q_ob = _oblig_given(q_cat, e, lr, c,
                            use_emergency_obligation, reporting_obligation_if_applicable,
                            consent_perm_without_obligation)
        return p_ob, q_ob

    def disable_permission_for(cat_id: int):
        nonlocal emergency, consent_given, ethics_approved, anonymized_data, legal_report, training_completed
        if cat_id == 0:
            # 使非紧急许可条件不满足，或设置紧急（在使用义务开关下可进一步抑制许可）
            if use_emergency_obligation and rng.choice([True, False]):
                emergency = True
            else:
                consent_given = False
                legal_report = False
        elif cat_id == 1:
            anonymized_data = False
            if sharing_requires_approval and rng.choice([True, False]):
                ethics_approved = False
        elif cat_id == 2:
            if not reporting_obligation_if_applicable:
                legal_report = False
            # 若为义务模式，本类别本就不许可，无需调整
        elif cat_id == 3:
            if consent_perm_without_obligation:
                consent_given = False
            # 否则本类别本就不许可
        elif cat_id == 4:
            if newtech_require_training_always and rng.choice([True, False]):
                training_completed = False
            else:
                ethics_approved = False

    # 最多若干轮微调，避免无解同时保留多样性
    for _ in range(8):
        p_perm, q_perm = perm_pair(emergency, consent_given, ethics_approved, anonymized_data, legal_report, training_completed)
        p_obl, q_obl = oblig_pair(emergency, consent_given, ethics_approved, anonymized_data, legal_report, training_completed)

        # 义务优先：紧急且某项为义务时，另一项不得被允许
        if obligation_preempts_permission and emergency:
            if p_obl and q_perm:
                disable_permission_for(q_cat)
                continue
            if q_obl and p_perm:
                disable_permission_for(p_cat)
                continue

        # 资源限制：紧张时最多1项被允许
        if perm_budget_tight and (p_perm and q_perm):
            # 随机压低一个许可
            if rng.choice([True, False]):
                disable_permission_for(p_cat)
            else:
                disable_permission_for(q_cat)
            continue

        # 满足约束，停止调整
        break

    return {
        'emergency': emergency,
        'consent_given': consent_given,
        'ethics_approved': ethics_approved,
        'anonymized_data': anonymized_data,
        'legal_report': legal_report,
        'training_completed': training_completed
    }


def status_letter(forb: bool, perm: bool, oblig: bool, symbol: str) -> str:
    """
    将三状态布尔转换为规范字母与符号的拼接（不加双括号）：
      forb=True  -> 'F {symbol}'
      oblig=True -> 'O {symbol}'
      perm=True  -> 'P {symbol}'
    优先级：O > P > F（实际模型中确保三选一为真）
    """
    symbol = str(symbol).strip()
    if bool(oblig):
        return f'O {symbol}'
    if bool(perm):
        return f'P {symbol}'
    return f'F {symbol}'


def bool_zh(b: bool) -> str:
    """
    布尔转中文：True -> '是'，False -> '否'
    """
    return '是' if bool(b) else '否'


def pick_actions():
    """
    提供题目所用的动作符号列表，供外部脚本导入使用。
    """
    return ['p', 'q']