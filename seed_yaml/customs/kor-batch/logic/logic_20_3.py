# logic_20_0.py
# Custom operators: scenario generators, renderers, solvers and validators for direct computation mode
import random


def _fmt(letter: str) -> str:
    return f'[[{letter}]]'


def _legend_paradox() -> str:
    # 统一的A/B/C范畴说明文本（不包含英文引号）
    return (
        '选项含义 A 互斥收敛型 多个相互排斥的独立原因各自足以触发相同行为 且需来自不同类别 '
        'B 乌鸦类反证 全称命题 所有X具有P 等价于 所有非P都不是X 因而非X且P常被视为支持证据 '
        'C 链式与反例 由链式前提推出结论但有直接反例需修订前提或数据'
    )


def _legend_decision() -> str:
    # Q4决策选项含义
    return (
        '选项含义 A 忽略新证据 维持原推理链 '
        'B 重新评估前提与数据 '
        'C 直接采用新证据作为最终结论'
    )


# ---------------------------
# Utility pools for variation
# ---------------------------
_SUBJECTS = ['老鼠', '鸟类', '蝙蝠', '猫', '蜥蜴', '昆虫', '兔子', '仓鼠', '金鱼']
_ROOMS = ['实验室一号间', '实验室二号间', '地下室', '温控房', '暗室']

# Causal channels
_LIGHTS = ['白光灯', '红光灯', '蓝光灯', '强光灯', '闪烁灯']
_SOUNDS = ['白噪声装置', '音乐声装置', '机械嗡鸣源', '警报声发生器', '节律滴答器']
_OTHERS = ['加热器', '振动器', '气味发生器']
_OBS_BEHAVIORS = ['逃离', '迅速躲避', '退入角落', '停止取食', '蜷缩不动']
_EXCLUSIVE_NOTES = ['设备一次仅能开启一种', '控制台设置互斥', '为避免干扰制定互斥规程', '安全协议要求互斥运行']

# Universal hypothesis domain (Q2)
_CATEGORIES = ['天鹅', '乌鸦', '苹果', '金属', '花朵', '石头', '机器人', '书籍', '藤蔓', '矿石', '齿轮', '电池']
_PROPERTIES = ['白色', '黑色', '甜味', '导电', '芳香', '磁性', '防水', '可编程', '可燃', '可再生', '坚硬', '透明']

# Kinds and attributes (Q3)
_KINDS = ['鸟', '机器人', '金属器件', '动物', '昆虫', '学生', '设备', '菌株', '样本群体', '模型']
_ATTRS = ['会飞', '可联网', '导电', '温顺', '夜行', '可学习', '防水', '耐高温', '耐寒', '自校准']

# Domains (Q4)
_DOMAINS = ['生物学', '工程学', '化学', '心理学', '物理学', '生态学', '认知科学', '材料学']

# Wording templates
_T_R4 = [
    '存在证据显示部分{cat}不具有{prop}',
    '新实验提示至少有一部分{cat}缺少{prop}',
    '多组独立数据表明{cat}中有例外不具备{prop}'
]


def _channel_category(name: str) -> str:
    if name in _LIGHTS:
        return '光'
    if name in _SOUNDS:
        return '声'
    return '其他'


# ---------------------------
# Scenario Generators
# ---------------------------
def gen_q1_scenario(diff_seed: int) -> dict:
    """
    A-type scenario with category constraint:
    - Choose 3~4 channels from lights, sounds, others
    - Each channel has threshold, measured intensity, and reliability r in [0.80, 0.95]
    - Ensure至少两条来自不同类别的通道 independently 满足 强度>=阈值 且 r>=0.8
    - 运行互斥
    """
    rnd = random.Random(diff_seed * 7919 + 101)
    subject = rnd.choice(_SUBJECTS)
    room = rnd.choice(_ROOMS)
    observed = rnd.choice(_OBS_BEHAVIORS)
    setup_note = rnd.choice(_EXCLUSIVE_NOTES)

    pool = _LIGHTS + _SOUNDS + _OTHERS
    k = rnd.choice([3, 4])
    names = rnd.sample(pool, k)

    channels = []
    for name in names:
        thr = rnd.randint(5, 12)
        r = rnd.randint(80, 95) / 100.0
        inten = rnd.randint(max(1, thr - 3), thr + 4)
        channels.append({'name': name, 'cat': _channel_category(name), 'threshold': thr, 'intensity': inten, 'r': r})

    # 强化唯一性与类别约束：保证至少两类不同类别各有一条预测通道满足
    def predictive(ch):
        return ch['intensity'] >= ch['threshold'] and ch['r'] >= 0.8

    # 若不满足类别约束则调整若干通道
    for _ in range(10):
        preds_by_cat = {}
        for ch in channels:
            if predictive(ch):
                preds_by_cat.setdefault(ch['cat'], 0)
                preds_by_cat[ch['cat']] += 1
        if sum(1 for c in preds_by_cat if preds_by_cat[c] >= 1) >= 2:
            break
        # 调整：随机挑选两个不同类别的通道将其推至可预测状态
        cats_present = list({ch['cat'] for ch in channels})
        if len(cats_present) >= 2:
            cats_pick = rnd.sample(cats_present, 2)
            for cat in cats_pick:
                # 找到该类一个通道
                chs = [ch for ch in channels if ch['cat'] == cat]
                if chs:
                    ch = rnd.choice(chs)
                    ch['intensity'] = max(ch['intensity'], ch['threshold'])
                    ch['r'] = max(ch['r'], 0.85)

    return {
        'tag': 'A',
        'subject': subject,
        'room': room,
        'channels': channels,
        'exclusive': True,
        'observed_behavior': observed,
        'setup_note': setup_note
    }


def gen_q2_scenario(diff_seed: int) -> dict:
    """
    B-type (Raven-style) scenario:
    - Hypothesis: All X are P
    - Provide正例 X且P
    - Provide至少一个非X且P
    - 明确等价与消除混杂
    - 明确未观察到X且非P（使推断信息充分）
    """
    rnd = random.Random(diff_seed * 104729 + 233)
    X = rnd.choice(_CATEGORIES)
    P = rnd.choice(_PROPERTIES)

    pos_num = rnd.choice([2, 3])
    pos_instances = [f'{X}{rnd.randint(1, 9)}号' for _ in range(pos_num)]

    nonX_cat = rnd.choice([c for c in _CATEGORIES if c != X])
    nonX_num = rnd.choice([1, 2])
    nonX_instances = [f'{nonX_cat}{rnd.randint(10, 99)}号' for _ in range(nonX_num)]

    # 未观察到X且非P
    no_X_nonP = True
    x_nonP_instances: list = []

    return {
        'tag': 'B',
        'X': X,
        'P': P,
        'pos_instances': pos_instances,
        'nonX_category': nonX_cat,
        'nonX_instances': nonX_instances,
        'show_equiv': True,
        'controls_clear': True,
        'no_X_nonP': no_X_nonP,
        'x_nonP_instances': x_nonP_instances
    }


def gen_q3_scenario(diff_seed: int) -> dict:
    """
    C-type scenario:
    - H1: All kind have attr
    - H2: z_name is kind
    - Observation: z_name does not have attr
    - Measurement reliability r_meas in [0.8, 0.95]
    """
    rnd = random.Random(diff_seed * 1223 + 887)
    kind = rnd.choice(_KINDS)
    attr = rnd.choice(_ATTRS)
    z_name = f'{kind}{rnd.randint(1, 20)}样本'
    r_meas = rnd.randint(80, 95) / 100.0
    return {
        'tag': 'C',
        'kind': kind,
        'attr': attr,
        'z_name': z_name,
        'obs_not_attr': True,
        'double_check_consistent': True,
        'r_meas': r_meas
    }


def gen_q4_scenario(diff_seed: int) -> dict:
    """
    Repair decision scenario:
    - r1,r2,r3 形成支持链
    - r4 为矛盾证据 可靠度中等 样本量较小
    - 配置使合理选择为 B 或 C 取决于数值
    """
    rnd = random.Random(diff_seed * 65537 + 19)
    domain = rnd.choice(_DOMAINS)
    cat = rnd.choice(_CATEGORIES)
    prop = rnd.choice(_PROPERTIES)

    # reliability and sample sizes
    r1 = rnd.uniform(0.75, 0.9)
    r2 = rnd.uniform(0.75, 0.9)
    r3 = rnd.uniform(0.75, 0.9)
    n1 = rnd.randint(20, 60)
    n2 = rnd.randint(20, 60)
    n3 = rnd.randint(20, 60)

    # contradictory evidence r4: moderate reliability and smallish n4
    r4 = rnd.uniform(0.6, 0.85)
    n4 = rnd.randint(5, 20)

    r1_forms = [
        '所有{cat}都属于目标集合',
        '{cat}整体可以视作目标集合的成员',
        '关于{cat}的既往研究将其纳入目标集合'
    ]
    r2_forms = [
        '目标集合中的对象大多具有{prop}',
        '目标集合常见地展现出{prop}',
        '若属于目标集合通常会表现为{prop}'
    ]
    r3_forms = [
        '{cat}具有{prop}',
        '因此可以推断{cat}带有{prop}',
        '在此链条下{cat}应当具有{prop}'
    ]

    r1_txt = rnd.choice(r1_forms).format(cat=cat, prop=prop)
    r2_txt = rnd.choice(r2_forms).format(cat=cat, prop=prop)
    r3_txt = rnd.choice(r3_forms).format(cat=cat, prop=prop)
    r4_txt = rnd.choice(_T_R4).format(cat=cat, prop=prop)

    return {
        'domain': domain,
        'cat': cat,
        'prop': prop,
        'r1': r1_txt, 'r2': r2_txt, 'r3': r3_txt, 'r4': r4_txt,
        'rvals': {'r1': r1, 'r2': r2, 'r3': r3, 'r4': r4},
        'ns': {'n1': n1, 'n2': n2, 'n3': n3, 'n4': n4}
    }


# ---------------------------
# Renderers for query desc（加入明确判定规则描述与选项含义）
# ---------------------------
def render_q1_desc(s: dict) -> str:
    parts = []
    for ch in s['channels']:
        parts.append(f'{ch["name"]} 类别={ch["cat"]} 可靠度r={int(ch["r"]*100)} 阈值≥{ch["threshold"]} 测得{ch["intensity"]}')
    channels_text = ' 且 '.join(parts)
    legend = _legend_paradox()
    rule = (
        '判定规则 若至少两条来自不同类别的独立装置分别满足强度不低于各自阈值且可靠度不低于80并且装置互斥运行 归为A '
        '若题面呈现全称等价与非X且P线索可归为B 若由链式前提推出结论但存在直接反例归为C'
    )
    return (
        f'{s["room"]}进行{s["subject"]}行为研究 记录到当任一装置强度达到或超过其阈值时会引发{s["subject"]}{s["observed_behavior"]} '
        f'{channels_text} 本次实验遵循{s["setup_note"]} 即这些装置在运行时互相排斥 '
        f'{rule} '
        f'请判断该情境属于下列三类中的哪一种 '
        f'{legend}'
    )


def render_q2_desc(s: dict) -> str:
    pos_text = '、'.join(s['pos_instances'])
    nonx_text = '、'.join(s['nonX_instances'])
    legend = _legend_paradox()
    rule = (
        '判定规则 若题面给出全称命题的逻辑等价且已排除混杂因素 并且存在至少一个非X且具有P的观察 '
        '且未观察到属于X但不具有P的个体 归为B 否则按A或C的语义判断'
    )
    x_nonp_clause = '未观察到属于{X}但不具有{P}的个体'.format(X=s['X'], P=s['P'])
    return (
        f'有一个全称命题 所有{s["X"]}都具有{s["P"]} 根据逻辑等价 可表述为所有不具有{s["P"]}的对象都不是{s["X"]} '
        f'对照实验已排除混杂因素 '
        f'观察到正例 {pos_text}被判定为{s["X"]}且具有{s["P"]} 同时还观察到非{s["X"]}的对象{nonx_text}具有{s["P"]} '
        f'{x_nonp_clause} '
        f'{rule} '
        f'请判断该情境属于哪一种类型 '
        f'{legend}'
    )


def render_q3_desc(s: dict) -> str:
    legend = _legend_paradox()
    rule = (
        '判定规则 接受两条前提 H1为全称命题 H2为个体归属于该范畴 '
        '若在双重测量一致且可靠度不低于80的情况下观察到该个体不具备该属性 则与全称命题形成直接反例 归为C '
        '若题面呈现互斥收敛或乌鸦类反证线索则按A或B的语义判断'
    )
    return (
        f'接受两个前提 H1 所有{s["kind"]}都{s["attr"]} H2 {s["z_name"]}是{s["kind"]} '
        f'但现场记录显示 {s["z_name"]}不{s["attr"]} 且双重测量一致 可靠度r={int(s["r_meas"]*100)} '
        f'{rule} '
        f'请判定其类型 '
        f'{legend}'
    )


def render_q4_desc(s: dict) -> str:
    legend = _legend_decision()
    rvals = s['rvals']; ns = s['ns']
    policy = (
        '决策规则 若新证据r_4的可靠度在60到85之间且其样本量不超过前三项样本量之和的一半 '
        '并且前三项平均可靠度不低于75 则选择B 否则选择C'
    )
    return (
        f'在{s["domain"]}的背景下给定如下推理链 r_1 {s["r1"]} r_2 {s["r2"]} r_3 {s["r3"]} '
        f'现出现新证据 r_4 {s["r4"]} 与前述结论冲突 '
        f'证据强度信息 r_1可靠度={int(rvals["r1"]*100)} 样本量={ns["n1"]} '
        f'r_2可靠度={int(rvals["r2"]*100)} 样本量={ns["n2"]} '
        f'r_3可靠度={int(rvals["r3"]*100)} 样本量={ns["n3"]} '
        f'r_4可靠度={int(rvals["r4"]*100)} 样本量={ns["n4"]} '
        f'{policy} '
        f'请在以下决策中选择最合理的一项 '
        f'{legend}'
    )


# ---------------------------
# Solvers (classification or decision)，严格依题面数据
# ---------------------------
def solve_q1(s: dict) -> str:
    def predictive(ch):
        return ch['intensity'] >= ch['threshold'] and ch['r'] >= 0.8
    cats = {ch['cat'] for ch in s['channels'] if predictive(ch)}
    if s['exclusive'] and len(cats) >= 2:
        return _fmt('A')
    return _fmt('C')


def solve_q2(s: dict) -> str:
    has_nonX_with_P = len(s['nonX_instances']) >= 1
    if s['show_equiv'] and s['controls_clear'] and has_nonX_with_P and s.get('no_X_nonP', False):
        return _fmt('B')
    return _fmt('A')


def solve_q3(s: dict) -> str:
    if s['obs_not_attr'] and s['double_check_consistent'] and s['r_meas'] >= 0.8:
        return _fmt('C')
    return _fmt('A')


def solve_q4(s: dict) -> str:
    rv = s['rvals']; ns = s['ns']
    total_prev = (rv['r1'] + rv['r2'] + rv['r3']) / 3.0
    total_n_prev = ns['n1'] + ns['n2'] + ns['n3']
    if 0.6 <= rv['r4'] <= 0.85 and ns['n4'] * 2 <= total_n_prev and total_prev >= 0.75:
        return _fmt('B')
    return _fmt('C')


# ---------------------------
# Validators for uniqueness（与题面明确信息一致）
# ---------------------------
def validate_unique_q1(s: dict, ans: str) -> bool:
    def predictive(ch):
        return ch['intensity'] >= ch['threshold'] and ch['r'] >= 0.8
    cats = {ch['cat'] for ch in s['channels'] if predictive(ch)}
    is_A = s.get('tag') == 'A' and s['exclusive'] and len(cats) >= 2
    return ans == _fmt('A') and is_A


def validate_unique_q2(s: dict, ans: str) -> bool:
    ok = s.get('tag') == 'B' and s['show_equiv'] and s['controls_clear'] and len(s['nonX_instances']) >= 1 and s.get('no_X_nonP', False)
    return ans == _fmt('B') and ok


def validate_unique_q3(s: dict, ans: str) -> bool:
    ok = s.get('tag') == 'C' and s['obs_not_attr'] and s['double_check_consistent'] and s['r_meas'] >= 0.8
    return ans == _fmt('C') and ok


def validate_unique_q4(s: dict, ans: str) -> bool:
    rv = s['rvals']; ns = s['ns']
    total_prev = (rv['r1'] + rv['r2'] + rv['r3']) / 3.0
    total_n_prev = ns['n1'] + ns['n2'] + ns['n3']
    prefer_B = 0.6 <= rv['r4'] <= 0.85 and ns['n4'] * 2 <= total_n_prev and total_prev >= 0.75
    return (ans == _fmt('B') and prefer_B) or (ans == _fmt('C') and not prefer_B)