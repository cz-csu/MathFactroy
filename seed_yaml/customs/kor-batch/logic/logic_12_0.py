# File: logic_12_0.py
import random
from typing import List, Tuple, Dict


# ---------------------------
# 基础工具与通用选择（全部与种子绑定，确保可复现）
# ---------------------------

def gen_prop_pool(case_id: int) -> List[str]:
    """
    基于种子生成多样化命题动作池，保证可复现且覆盖广。
    """
    base_actions = [
        '在公共场所吸烟', '老人虐待', '虚假宣传', '价格欺诈', '不履行合同', '保护国家财产', '酒后驾车',
        '食品掺假', '伪造证据', '非法集资', '偷税漏税', '商业贿赂', '环境污染', '乱扔垃圾',
        '高价垄断', '欺诈消费者', '冒用资质', '侵占公款', '非法采砂', '破坏文物', '走私货物',
        '泄露隐私', '侵犯著作权', '虚报业绩', '收受回扣', '滥用职权', '非法转租', '违章施工',
        '骚扰他人', '组织传销', '编造谣言', '拒不履责', '非法占地', '无证经营', '违法排污',
        '偷盗电力', '破坏绿地', '破坏设施', '扰乱秩序', '逃票逃费', '敲诈勒索', '挪用资金',
        '散布虚假消息', '非法交易', '阻碍执法', '欺骗投标', '哄抬物价', '隐瞒缺陷', '强买强卖',
        '违规集资', '泄题作弊', '违规放贷', '违规收费', '出售假药', '瞒报疫情', '非法占用车道',
        '冒领补贴', '违规套保', '违法卸货', '非法采伐', '违规围堵', '擅自改建', '非法打捞',
        '违规排查不作为', '违规拒载', '拒绝救助', '不当竞争', '违法扣押', '强制消费', '恶意拖欠',
        '虚构许可', '违规收费停车', '侵害名誉', '恐吓威胁', '恶意跳单', '诱导误购', '诱导未成年人消费',
        '违规荐股', '违规营销', '非法储存危险品', '非法运输危险品', '非法倾倒垃圾', '破坏水源',
        '非法捕猎', '非法买卖发票', '非法买卖身份信息', '私改里程表', '隐瞒债务', '恶意逃债',
        '非法转移资产', '无证上岗', '违规操作设备', '违章停车', '阻挡消防通道', '占用无障碍设施',
        '骚扰营销', '过度营销', '泄露商业秘密', '偷录偷拍', '跟踪尾随', '恶意刷单', '刷好评差评',
        '操纵评分', '虚构资质认证', '冒用商标', '误导宣传'
    ]
    rng = random.Random(case_id)
    actions = base_actions[:]
    rng.shuffle(actions)
    suffixes = ['行为', '活动', '做法', '举动', '事项']
    expanded = []
    for i, a in enumerate(actions):
        suf = rng.choice(suffixes)
        if i % 3 == 0:
            expanded.append(a)
        else:
            expanded.append(f'{a}{suf}')
    return expanded


def pick_two_distinct(items: List[str], seed: int) -> Tuple[str, str]:
    """
    从给定列表中选择两个不同元素，受种子控制。
    """
    if len(items) < 2:
        raise ValueError('items length must be at least 2')
    rng = random.Random(seed + 404)
    a, b = rng.sample(items, 2)
    return a, b


def pick_one(items: List[str], rng: random.Random) -> str:
    if not items:
        raise ValueError('items must be non-empty')
    return rng.choice(items)


def compose_duty_text(items: List[str], seed: int) -> str:
    """
    生成义务句式：主体 + 都有 + 行为 + 的义务，受种子控制。
    """
    rng = random.Random(seed + 717)
    subject_pool = ['每个公民', '所有经营者', '国家机关工作人员', '所有学生', '每位司机', '每位医生', '每位教师']
    subject = rng.choice(subject_pool)
    act = pick_one(items, rng)
    return f'{subject}都有{act}的义务'


# ---------------------------
# 符号字典与规则集
# ---------------------------

def build_lexicon(seed: int) -> Dict[str, str]:
    """
    构建符号字典，否定与连接词随机二选一，其余固定常用记号。
    """
    rng = random.Random(seed + 137)
    neg_candidates = ['¬', '∼']
    and_candidates = ['∧', '&']
    or_candidates = ['∨', 'v']
    lex = {
        'permit': '§',
        'prohibit': '‽',
        'oblige': 'O',
        'not': rng.choice(neg_candidates),
        'and': rng.choice(and_candidates),
        'or': rng.choice(or_candidates)
    }
    return lex


def lex_to_desc(lex: Dict[str, str]) -> str:
    """
    将符号字典转成可读文本，避免使用花括号，确保题面安全渲染。
    """
    parts = [
        f'允许 用 符号 {lex["permit"]} 表示',
        f'禁止 用 符号 {lex["prohibit"]} 表示',
        f'义务 用 符号 {lex["oblige"]} 表示',
        f'否定 用 符号 {lex["not"]} 表示',
        f'合取 用 符号 {lex["and"]} 表示',
        f'析取 用 符号 {lex["or"]} 表示'
    ]
    return '；'.join(parts)


def build_mapping_notes(lex: Dict[str, str]) -> str:
    """
    语言到符号映射规则，显式区分 不A被允许 与 不允许A 等表达，确保可解性与唯一性。
    """
    lines = [
        f'A被允许 映射为 {lex["permit"]}p',
        f'A被禁止 映射为 {lex["prohibit"]}p',
        f'A是义务 映射为 {lex["oblige"]}p',
        f'不A被允许 映射为 {lex["permit"]}{lex["not"]}p',
        f'不允许A 映射为 {lex["not"]}{lex["permit"]}p',
        f'合取 使用 {lex["and"]} 析取 使用 {lex["or"]}',
        f'文本中的 非 与 不 表意相同 均对应否定符号 {lex["not"]}'
    ]
    return '\n'.join(lines)


def build_rulebook(seed: int) -> Dict[str, object]:
    """
    编号四条核心规范规则，并输出编号对照文本。
    返回:
      - rules_desc: 规则集自然语言说明
      - catalog_text: 公式编号对照表
      - id_ban_equiv: 禁止A 等价 不允许A 的编号
      - id_oblige_implies: 义务A 推出 允许A 的编号
      - id_ban_permit_exclusive: 允许A 与 禁止A 不能同时为真 的编号
      - id_oblige_ban_exclusive: 在无附加冲突信息时 同一行为的义务与禁止不可同时为真 的编号
      - entry_texts: 规则键到描述文本的映射
    """
    rng = random.Random(seed + 2718)
    entries = [
        ('ban_equiv_not_permit', '禁止A 等价 不允许A'),
        ('oblige_implies_permit', '义务A 推出 允许A'),
        ('ban_permit_exclusive', '允许A 与 禁止A 不能同时为真'),
        ('oblige_ban_exclusive', '在无附加冲突信息时 同一行为的义务与禁止不可同时为真')
    ]
    rng.shuffle(entries)
    id_map: Dict[str, int] = {}
    entry_texts: Dict[str, str] = {}
    lines = []
    for idx, (key, text) in enumerate(entries, start=1):
        id_map[key] = idx
        entry_texts[key] = text
        lines.append(f'{idx}号  {text}')
    catalog_text = '\n'.join(lines)
    rules_desc = '下列为四类规范规则 并附编号对照'
    return {
        'rules_desc': rules_desc,
        'catalog_text': catalog_text,
        'id_ban_equiv': id_map['ban_equiv_not_permit'],
        'id_oblige_implies': id_map['oblige_implies_permit'],
        'id_ban_permit_exclusive': id_map['ban_permit_exclusive'],
        'id_oblige_ban_exclusive': id_map['oblige_ban_exclusive'],
        'entry_texts': entry_texts
    }


def build_relation_legend() -> str:
    """
    提供更严格的关系字母含义判定文本，统一题面口径。
    """
    return '关系字母含义 A 矛盾 不可同真不可同假 B 相斥 不可同真可同假 C 相容 可同真可同假 D 蕴含 一真必真'


def build_format_examples(lex: Dict[str, str]) -> str:
    """
    构建格式要求示例，结合当前符号字典。
    """
    ex_q1 = f'q1 答案格式 [[符号表达]] 示例 [[{lex["permit"]}p{lex["and"]}{lex["not"]}q]]'
    ex_q2 = 'q2 答案格式 [[A/B/C/D];[A/B/C/D]] 示例 [[B];[C]]'
    ex_q3 = 'q3 答案格式 [[A/B/C/D];[number];[number]] 示例 [[B];[1];[2]]'
    ex_q4 = 'q4 答案格式 [[number]] 示例 [[3]]'
    ex_q5 = 'q5 答案格式 [[A/B/C/D]] 示例 [[C]]'
    ex_extra = f'映射提示 不A被允许 写作 [[{lex["permit"]}{lex["not"]}p]] 不允许A 写作 [[{lex["not"]}{lex["permit"]}p]]'
    return '\n'.join([ex_q1, ex_q2, ex_q3, ex_q4, ex_q5, ex_extra])


# ---------------------------
# 工具与检查
# ---------------------------

def _pair_relation_label(kind: str) -> str:
    """
    关系字母定义:
      A 矛盾 不可同真不可同假
      B 相斥 不可同真可同假
      C 相容 可同真可同假
      D 蕴含 一真必真
    """
    mapping = {
        'contradictory': 'A',
        'incompatible': 'B',
        'compatible': 'C',
        'entails': 'D'
    }
    return mapping[kind]


def _ensure(cond: bool, msg: str) -> None:
    if not cond:
        raise ValueError(msg)


# ---------------------------
# 小问生成：题干与答案成对返回（带唯一性与一致性验证）
# ---------------------------

def make_q1(seed: int, p_text: str, q_text: str, lex: Dict[str, str]) -> Dict[str, str]:
    """
    随机选择 p 与 q 的模态、连接词，并可对 p 与/或 q 取否定，生成符号化题与唯一答案。
    """
    rng = random.Random(seed + 31415)
    modalities = [
        ('允许', lex['permit']),
        ('禁止', lex['prohibit']),
        ('义务', lex['oblige'])
    ]
    m1 = rng.choice(modalities)
    m2 = rng.choice(modalities)
    conn_word, conn_sym = rng.choice([('且', lex['and']), ('或', lex['or'])])
    neg_p = rng.choice([False, True])
    neg_q = rng.choice([False, True])

    prompt = (
        f'1 将下述命题进行符号化 按 [[]] 格式输出 p 表示 {p_text} q 表示 {q_text} '
        f'命题 {m1[0]}{"非" if neg_p else ""}p {conn_word} {m2[0]}{"非" if neg_q else ""}q'
    )
    left = f'{m1[1]}{lex["not"] if neg_p else ""}p'
    right = f'{m2[1]}{lex["not"] if neg_q else ""}q'
    answer = f'[[{left}{conn_sym}{right}]]'
    _ensure(answer.startswith('[[') and answer.endswith(']]'), 'q1 answer format invalid')
    return {'prompt': prompt, 'answer': answer}


def make_q2(seed: int, prop_pool: List[str], difficulty: int) -> Dict[str, str]:
    """
    生成两组关系对与标准答案：
    - 组一：固定为 义务A 与 允许A （必须引用 义务A -> 允许A 的规则）答案为 D
    - 组二：在 B 或 C 中随机（依据难度调整权重），且与组一答案不同，避免歧义与等价关系
    """
    rng = random.Random(seed + 1618)
    act1 = rng.choice(prop_pool)
    act2 = rng.choice(prop_pool)
    while act2 == act1:
        act2 = rng.choice(prop_pool)

    # 组一固定为“义务A 与 允许A”
    g1_a = f'{act1}是义务'
    g1_b = f'{act1}被允许'
    ans1 = _pair_relation_label('entails')

    # 组二候选：仅 B（相斥）与 C（相容），避免等价与再次蕴含
    candidates_g2 = [
        (f'{act2}被禁止', f'{act2}被允许', _pair_relation_label('incompatible')),  # B
        (f'不{act2}被允许', f'{act2}被允许', _pair_relation_label('compatible'))    # C
    ]
    if difficulty <= 1:
        weights_g2 = [5, 4]  # 低难度偏向相斥
    elif difficulty == 2:
        weights_g2 = [4, 4]
    else:
        weights_g2 = [3, 5]  # 高难度偏向相容

    population_g2 = []
    for tpl, w in zip(candidates_g2, weights_g2):
        population_g2.extend([tpl] * w)
    g2_a, g2_b, ans2 = rng.choice(population_g2)

    # 保证答案不同（组一为 D，组二仅 B/C，天然不同）
    _ensure(ans1 in 'ABCD' and ans2 in 'ABCD', 'q2 answer must be in A-D')
    _ensure(ans2 != ans1, 'q2 group2 must differ from group1')

    prompt = (
        f'2 判断下列两组语句之间的关系 按 [[A/B/C/D];[A/B/C/D]] 输出 '
        f'组一 {g1_a} 与 {g1_b} 组二 {g2_a} 与 {g2_b}'
    )
    answer = f'[[{ans1}];[{ans2}]]'
    _ensure(answer.count('[') == 3 and answer.count(']') == 3, 'q2 answer format invalid')
    return {'prompt': prompt, 'answer': answer}


def make_q3(seed: int, prop_pool: List[str], rulebook: Dict[str, object]) -> Dict[str, str]:
    """
    综合推理：若某行为同时是义务与被禁止
      第一步：依据 义务A 推出 允许A 的编号，推出该行为被允许
      第二步：依据 允许A 与 禁止A 不能同时为真 的编号，判断两条不可同时为真
    输出该两条语句之间的关系字母与两步所用编号：[[A/B/C/D];[number];[number]]
    """
    rng = random.Random(seed + 271)
    act = rng.choice(prop_pool) if prop_pool else '老人虐待'
    id_oblige_implies = int(rulebook['id_oblige_implies'])
    id_ban_permit_exclusive = int(rulebook['id_ban_permit_exclusive'])
    prompt = (
        f'3 若 {act}是义务 且 {act}被禁止 先依据哪一条推理公式推出 {act}被允许 '
        f'再依据哪一条推理公式判断两条不可同时为真 并给出这两条语句之间的关系 '
        f'按 [[A/B/C/D];[number];[number]] 输出 依次填写 关系字母 第一步所用公式编号 第二步所用公式编号'
    )
    relation = _pair_relation_label('incompatible')
    answer = f'[[{relation}];[{id_oblige_implies}];[{id_ban_permit_exclusive}]]'
    _ensure(relation in 'ABCD', 'q3 relation must be in A-D')
    _ensure(1 <= id_ban_permit_exclusive <= 4 and 1 <= id_oblige_implies <= 4, 'q3 rule id out of range')
    _ensure(answer.count('[') == 4 and answer.count(']') == 4, 'q3 answer format invalid')
    return {'prompt': prompt, 'answer': answer}


def make_q4(seed: int, duty_text: str, rulebook: Dict[str, object]) -> Dict[str, str]:
    """
    编号定位题：
      参考题面给出的规则集与编号对照
      由 duty_text 可直接应用哪一条推理公式推出 允许该行为
      输出该公式编号 [[number]]
    标准答案为 义务A 推出 允许A 的编号
    """
    id_oblige_implies = int(rulebook['id_oblige_implies'])
    prompt = (
        f'4 参考规则集与编号对照 从 {duty_text} 可直接应用哪一条推理公式推出 允许该行为 按 [[number]] 输出'
    )
    answer = f'[[{id_oblige_implies}]]'
    _ensure(answer.startswith('[[') and answer.endswith(']]'), 'q4 answer format invalid')
    return {'prompt': prompt, 'answer': answer}


def make_q5(seed: int, rulebook: Dict[str, object]) -> Dict[str, str]:
    """
    规则编号与描述匹配：给出某个编号，提供四条“语义等价改写”的规则描述作为选项（不与catalog_text逐字相同）。
    解题者需理解规则语义后作答，避免显见线索；唯一正确。
    """
    rng = random.Random(seed + 999)
    keys = [
        'ban_equiv_not_permit',
        'oblige_implies_permit',
        'ban_permit_exclusive',
        'oblige_ban_exclusive'
    ]
    # 目标编号
    id_map = {
        'ban_equiv_not_permit': int(rulebook['id_ban_equiv']),
        'oblige_implies_permit': int(rulebook['id_oblige_implies']),
        'ban_permit_exclusive': int(rulebook['id_ban_permit_exclusive']),
        'oblige_ban_exclusive': int(rulebook['id_oblige_ban_exclusive'])
    }
    target_key = rng.choice(keys)
    target_id = id_map[target_key]

    # 语义改写库（与catalog_text不同措辞，保持语义一致）
    paraphrases: Dict[str, List[str]] = {
        'ban_equiv_not_permit': [
            '禁止A与不允许A在真值上等价',
            '对任意行为A 不允许A当且仅当禁止A',
            '不允许A 与 禁止A 可相互推出'
        ],
        'oblige_implies_permit': [
            '若A是义务则A一定被允许',
            '义务A蕴含被允许A',
            '将A规定为义务会保证A被允许'
        ],
        'ban_permit_exclusive': [
            '同一行为的允许与禁止不可能同时为真',
            'A被允许与A被禁止不可并真',
            '允许A 与 禁止A 互不相容'
        ],
        'oblige_ban_exclusive': [
            '在无额外冲突信息时 义务A与禁止A不可同时为真',
            '未引入其他前提时 义务A 与 禁止A 不可并真',
            '若无附加信息 规定A为义务与规定A为禁止不能同真'
        ]
    }

    # 组装四个选项：每个规则取一条改写并打乱
    letters = ['A', 'B', 'C', 'D']
    option_keys = keys[:]
    rng.shuffle(option_keys)
    opts = []
    for k in option_keys:
        variant_list = paraphrases[k]
        text = rng.choice(variant_list)
        opts.append(text)
    listing = ' '.join([f'{letters[i]} {opts[i]}' for i in range(4)])

    # 正确项位置
    correct_idx = option_keys.index(target_key)
    answer = f'[[{letters[correct_idx]}]]'

    # 唯一性与完备性检查
    _ensure(len(set(option_keys)) == 4, 'q5 options must be four distinct rules')
    _ensure(all(isinstance(x, str) and len(x) > 0 for x in opts), 'q5 option text invalid')
    _ensure(answer.startswith('[[') and answer.endswith(']]'), 'q5 answer format invalid')
    _ensure(1 <= target_id <= 4, 'q5 target id out of range')

    prompt = f'5 规则编号{target_id} 对应哪一条规则的正确表述 {listing} 按 [[A/B/C/D]] 输出'
    return {'prompt': prompt, 'answer': answer}