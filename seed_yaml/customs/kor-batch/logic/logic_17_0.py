# logic_17_0.py
# 注意：此文件需与yaml中的custom_operator一致，函数名必须完全匹配

import random


def compute_answers(label_seq=None):
    """
    将标签序列格式化为标准答案字符串。
    输入: label_seq 为长度为5的列表，如 ['A','B','C','D','E']，表示第1至第5段对应的方法标签。
    输出: 例如 '[[A]]====[[B]]====[[C]]====[[D]]====[[E]]'
    """
    if label_seq is None:
        label_seq = ['A', 'B', 'C', 'D', 'E']
    assert isinstance(label_seq, list) and len(label_seq) == 5, 'label_seq must be a list of 5 labels'
    for x in label_seq:
        assert x in ['A', 'B', 'C', 'D', 'E'], 'labels must be among A,B,C,D,E'
    return '===='.join([f'[[{x}]]' for x in label_seq])


# ----------------------------
# 关键词及同义表达库（匹配更鲁棒）
# ----------------------------

AGREE_CORE = {
    'res_same': ['结果均为', '结果一致', '观测均为', '观测一致', '结局相同', '结论一致'],
    'only_all': ['只有'],
    'all_scenes': ['在所有场景中同时出现', '在全部场景都出现', '在每个场景均出现', '在各批次均出现']
}

DIFF_CORE = {
    'two_groups': ['两组对照', '设置对照', '设两组', '对照'],
    'first_add': ['第一组加入', '甲组加入', 'A组加入'],
    'second_not': ['第二组不加入', '乙组不加入', 'B组不加入'],
    'no_outcome': ['未见', '未出现', '未观察到', '没有出现']
}

JOINT_CORE = {
    # 仅保留可作前置短语的表达，保证“{iff}{X}，{Y}便出现”的句式连贯
    'if_then': ['凡出现', '只要出现', '每当出现', '一旦出现'],
    'remove': ['移除', '去掉', '拿掉', '剔除', '排除'],
    'vanish': ['消失', '不再出现', '不再观察到', '不复出现']
}

CONCOM_CORE = {
    'multi_meas': ['多次测量', '多个水平', '多个梯度', '不同剂量', '分级实验', '梯度实验', '剂量实验', '水平设置', '强度设置'],
    'together_up': ['随之', '相应地', '伴随'],
    'sync': ['同步', '同步变化', '同向变化']
}

RESID_CORE = {
    'total': ['总体效应', '总效应', '总变化'],
    'contrib': ['贡献', '解释'],
    'residual': ['扣除后剩余', '扣除后', '剩余'],
    'only_by': ['只能由', '只能归因于', '只能解释为']
}


def _match_any(s, arr):
    return any(x in s for x in arr)


def _infer_label_from_story(story_text):
    """
    根据文本特征判定故事对应的方法标签。
    要求每类方法的核心锚点同时满足，以避免交叉误判。
    """
    s = story_text

    # E 剩余法：总体效应 + 贡献 + 扣除后剩余 + 只能由
    if (_match_any(s, RESID_CORE['total']) and
        _match_any(s, RESID_CORE['contrib']) and
        _match_any(s, RESID_CORE['residual']) and
        _match_any(s, RESID_CORE['only_by'])):
        return 'E'

    # C 联合同异法：同现锚点 + 移除 + 消失
    if (_match_any(s, JOINT_CORE['if_then']) and
        _match_any(s, JOINT_CORE['remove']) and
        _match_any(s, JOINT_CORE['vanish'])):
        return 'C'

    # B 差异法：两组对照 + 第一组加入 + 第二组不加入 + 未见
    if (_match_any(s, DIFF_CORE['two_groups']) and
        _match_any(s, DIFF_CORE['first_add']) and
        _match_any(s, DIFF_CORE['second_not']) and
        _match_any(s, DIFF_CORE['no_outcome'])):
        return 'B'

    # D 共变法：多次测量/多个水平/… + 随之/相应地/伴随 + 同步/同向变化
    if (_match_any(s, CONCOM_CORE['multi_meas']) and
        _match_any(s, CONCOM_CORE['together_up']) and
        _match_any(s, CONCOM_CORE['sync'])):
        return 'D'

    # A 同现法：结果一致 + 只有 + 在所有场景同时出现
    if (_match_any(s, AGREE_CORE['res_same']) and
        _match_any(s, AGREE_CORE['only_all']) and
        _match_any(s, AGREE_CORE['all_scenes'])):
        return 'A'

    return None


def _validate_uniqueness(stories, labels):
    """
    对生成的五段叙述进行唯一性验证：
    - 每段叙述根据文本特征只能匹配唯一一种方法
    - 五个标签互不重复，且是A,B,C,D,E的一个排列
    """
    inferred = []
    for t in stories:
        lb = _infer_label_from_story(t)
        inferred.append(lb)

    # 必须全部识别成功
    if any(x is None for x in inferred):
        return False

    # 与真实标签序列保持一致
    if inferred != labels:
        return False

    # 覆盖A,B,C,D,E
    return sorted(inferred) == ['A', 'B', 'C', 'D', 'E']


def generate_scenarios(difficulty=1, use_negative=False, noise_level=0):
    """
    随机生成五段叙述并打乱顺序，返回包含:
      - stories: 五段叙述（按题干呈现顺序）
      - labels: 对应的五个标签（与stories一一对应），A 同现法，B 差异法，C 联合同异法，D 共变法，E 剩余法

    参数:
      - difficulty: 1~3，难度越高，叙述更冗长并含更多修饰/干扰信息
      - use_negative: True则主要使用负向结果词汇，False则使用正向结果词汇
      - noise_level: 0~2，添加0至2条中性干扰句到每段叙述（最高难度下会小幅上调）
    """
    rng = random.Random()

    # 词库
    factor_pool = [
        '药物M', '添加剂P', '温度', '光照时长', '营养元素K', '培训强度', '预算投入', '算法版本', '课时数', '施肥量',
        '搅拌速度', '湿度水平', '材料纯度', '数据量', '样本规模'
    ]
    outcome_pool_pos = [
        '产量增加', '反应更快', '满意度上升', '通过率提升', '错误率下降', '效率提高', '能耗降低', '稳定性增强', '生长加快', '收敛更快'
    ]
    outcome_pool_neg = [
        '产量降低', '反应变慢', '满意度下降', '通过率下降', '错误率上升', '效率降低', '能耗升高', '稳定性减弱', '生长变慢', '收敛变慢'
    ]
    change_words_up = ['增加', '上升', '提高', '增强', '加大']
    change_words_down = ['减少', '下降', '降低', '减弱', '缩小']
    co_words = ['多组观察', '在不同场景', '跨多次试验', '多批次测试', '多地采样']
    link_words = ['因此', '据此', '由此', '基于此', '可以推断']
    compare_words = ['完全相同', '控制一致', '条件一致', '仅一处不同', '除一点外相同']
    adj_words = ['显著', '明显', '稳定', '一致', '可重复']
    neutral_noise = [
        '测量过程由第三方记录并存档',
        '样本来源按预设标准抽取',
        '设备在实验前已完成校准',
        '数据清洗与录入流程遵循统一规范',
        '所有记录均通过一致性检查'
    ]
    repeat_note = ['并重复多次操作以降低偶然误差', '并在多批次中复核以确保稳健', '并在不同时段重复验证结果']

    # 差异法的分组方案（成对一致）
    diff_group_schemes = [
        {'two': '两组对照', 'g1_add': '第一组加入', 'g2_not': '第二组不加入'},
        {'two': '设置对照', 'g1_add': '甲组加入',   'g2_not': '乙组不加入'}
    ]

    # 共变法的实验名（同时保证锚点仍保留）
    experiment_nouns = ['分级实验', '梯度实验', '剂量实验', '水平设置', '强度设置']

    # 抽取基本元素
    X = rng.choice(factor_pool)
    Y_up = rng.choice(outcome_pool_pos)
    Y_down = rng.choice(outcome_pool_neg)
    Y_target = Y_down if use_negative else Y_up

    A = rng.choice([f for f in factor_pool if f != X])
    B = rng.choice([f for f in factor_pool if f not in (X, A)])

    # 剩余法数值与单位
    total_candidates = [80, 100, 120, 150, 200, 240, 300]
    if difficulty >= 2:
        total_candidates += [180, 210, 260, 320]
    total = rng.choice(total_candidates)
    a_candidates = [15, 20, 25, 30, 35, 40, 50, 60]
    b_candidates = [10, 15, 20, 25, 30, 35, 45]
    a = rng.choice(a_candidates)
    b = rng.choice(b_candidates)
    # 保证 a + b < total
    if a + b >= total:
        b = max(5, min(b - 10, total - a - 5))
        if a + b >= total:
            a = max(5, total - b - 5)
    residue = total - a - b
    unit = rng.choice(['单位', '点', '分', '百分比点'])

    # 修饰词
    co = rng.choice(co_words)
    lk = rng.choice(link_words)
    cmpw = rng.choice(compare_words)
    adj = rng.choice(adj_words)
    up = rng.choice(change_words_up)
    down = rng.choice(change_words_down)
    rep = rng.choice(repeat_note)

    # 噪声句拼装
    def add_noise(base):
        n = min(max(int(noise_level), 0), 2)
        if difficulty >= 3:
            n = min(n + 1, 2)
        noises = rng.sample(neutral_noise, k=n) if n > 0 else []
        if not noises:
            return base
        if n == 1:
            return f'{noises[0]}。{base}'
        else:
            return f'{noises[0]}。{base}{noises[1]}。'

    # A 同现法（Agreement）
    same_expr = rng.choice(AGREE_CORE['res_same'])
    all_expr = rng.choice(AGREE_CORE['all_scenes'])
    cases_desc = f'{co}中{same_expr}{Y_target}'
    # 结论短语避免“推断推断”重复
    if lk.endswith('推断'):
        concl = f'{lk}{X}与{Y_target}存在因果联系'
    else:
        concl = f'{lk}推断{X}与{Y_target}存在因果联系'
    only_clause = f'候选因素比较显示只有{X}{all_expr}'
    story_A = f'{cases_desc}，{only_clause}，{concl}。'
    story_A = add_noise(story_A)

    # B 差异法（Difference）
    scheme = rng.choice(diff_group_schemes)
    tg = scheme['two']
    fa = scheme['g1_add']
    sb = scheme['g2_not']
    noout = rng.choice(DIFF_CORE['no_outcome'])
    story_B = (
        f'{tg}{cmpw}，{fa}{X}出现{Y_target}，{sb}{X}{noout}{Y_target}，'
        f'{lk}{X}是导致{Y_target}的关键因素，{rep}。'
    )
    story_B = add_noise(story_B)

    # C 联合同异法（Joint）
    iff = rng.choice(JOINT_CORE['if_then'])
    rmv = rng.choice(JOINT_CORE['remove'])
    vsh = rng.choice(JOINT_CORE['vanish'])
    story_C = (
        f'{co}显示{iff}{X}，{Y_target}便出现；在一组对照中{rmv}{X}后，{Y_target}{adj}{vsh}，'
        f'二者共同支持{X}与{Y_target}相关。'
    )
    story_C = add_noise(story_C)

    # D 共变法（Concomitant Variations）
    levels = rng.choice([3, 4, 5, 6] if difficulty >= 2 else [3, 4, 5])
    marker = rng.choice(['多次测量', '多个水平', '多个梯度', '不同剂量', '分级实验'])
    exp_n = rng.choice(experiment_nouns)
    together = rng.choice(CONCOM_CORE['together_up'])
    syn = rng.choice(CONCOM_CORE['sync'])
    # 保证锚点词出现：若marker为“多次测量”或“多个水平”，直接保留该锚点
    if marker == '多次测量':
        lead = f'在{marker}下，分设{levels}个水平'
    elif marker == '多个水平':
        lead = f'在{marker}条件下，分设{levels}个水平的{exp_n}中'
    else:
        lead = f'在分设{levels}个水平的{marker}中'
    story_D = (
        f'{lead}，{X}{up}时{Y_target}{together}{up}，当{X}{down}时{Y_target}{syn}{down}，暗示二者存在共变关系。'
    )
    story_D = add_noise(story_D)

    # E 剩余法（Residues）
    tot = rng.choice(RESID_CORE['total'])
    cont = rng.choice(RESID_CORE['contrib'])
    resd = rng.choice(RESID_CORE['residual'])
    onlyby = rng.choice(RESID_CORE['only_by'])
    story_E = (
        f'{tot}{Y_target}{total}{unit}，其中{A}{cont}{a}{unit}，{B}{cont}{b}{unit}，'
        f'{resd}{residue}{unit}{onlyby}{X}解释。'
    )
    story_E = add_noise(story_E)

    story_by_label = {
        'A': story_A,
        'B': story_B,
        'C': story_C,
        'D': story_D,
        'E': story_E
    }

    # 随机打乱顺序并尝试保证唯一性
    base_order = ['A', 'B', 'C', 'D', 'E']
    attempts = 0
    while True:
        attempts += 1
        order = base_order[:]
        rng.shuffle(order)
        stories = [story_by_label[l] for l in order]
        labels = order[:]
        if _validate_uniqueness(stories, labels):
            break
        if attempts >= 5:
            # 回退：固定顺序、去噪声（最稳锚定）
            stories = [story_by_label[l] for l in base_order]
            labels = base_order[:]
            assert _validate_uniqueness(stories, labels), 'internal uniqueness validation failed'
            break

    return {'stories': stories, 'labels': labels}