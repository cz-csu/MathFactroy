# logic_10_1.py
# Custom operators used by the YAML. File name must match and functions must exist.
import random
import time

# 经典有效式样集合（含传统教材常见集合，含部分需存在前提的式样）
VALID_MOODS = {
    'I': ['AAA', 'EAE', 'AII', 'EIO'],
    'II': ['EAE', 'AEE', 'EIO', 'AOO'],
    'III': ['IAI', 'AII', 'EIO', 'OAO'],
    'IV': ['AAI', 'EAO', 'IAI', 'EIO']
}

def choose_figures(k):
    """
    从四个图式中随机选取k个不重复图式，返回列表
    """
    base = ['I', 'II', 'III', 'IV']
    if k < 1:
        k = 1
    if k > 4:
        k = 4
    return random.sample(base, k)

def format_figures(figs):
    """
    将允许图式列表格式化为中文顿号分隔的字符串，如 I、III、IV
    """
    return '、'.join(figs)

# 量词与否定性判定辅助
def is_negative(letter):
    return letter in ('E', 'O')

def is_universal(letter):
    return letter in ('A', 'E')

def is_particular(letter):
    return letter in ('I', 'O')

# 多风格中文句式渲染
def letter_to_cn(letter, subj, pred, style=0):
    """
    style:
      0: 所有/没有/有些/有些不
      1: 每个/任一不/存在一些/存在一些不
      2: 一切/无/某些/某些不
    """
    if style == 0:
        if letter == 'A':
            return f'所有{subj}都是{pred}'
        if letter == 'E':
            return f'没有{subj}是{pred}'
        if letter == 'I':
            return f'有些{subj}是{pred}'
        if letter == 'O':
            return f'有些{subj}不是{pred}'
    elif style == 1:
        if letter == 'A':
            return f'每个{subj}均为{pred}'
        if letter == 'E':
            return f'任一{subj}都不是{pred}'
        if letter == 'I':
            return f'存在一些{subj}属于{pred}'
        if letter == 'O':
            return f'存在一些{subj}不属于{pred}'
    else:
        if letter == 'A':
            return f'一切{subj}皆是{pred}'
        if letter == 'E':
            return f'无{subj}为{pred}'
        if letter == 'I':
            return f'某些{subj}是{pred}'
        if letter == 'O':
            return f'某些{subj}不是{pred}'
    # 容错
    return f'{subj}与{pred}的关系未知'

# 根据图式确定前提与结论中的术语排列
def arrangement_by_figure(figure):
    # 返回：(major_subj, major_pred, minor_subj, minor_pred, concl_subj, concl_pred)
    # 图式定义：
    # I: M-P; S-M; S-P
    # II: P-M; S-M; S-P
    # III: M-P; M-S; S-P
    # IV: P-M; M-S; S-P
    if figure == 'I':
        return ('M', 'P', 'S', 'M', 'S', 'P')
    if figure == 'II':
        return ('P', 'M', 'S', 'M', 'S', 'P')
    if figure == 'III':
        return ('M', 'P', 'M', 'S', 'S', 'P')
    if figure == 'IV':
        return ('P', 'M', 'M', 'S', 'S', 'P')
    # fallback
    return ('M', 'P', 'S', 'M', 'S', 'P')

# 生成随机术语
def generate_terms(term_pool_size):
    # 简单多类词库，保证不同类别交叉组合
    animals = ['鸟', '猫', '犬', '鱼', '昆虫', '牛', '马', '羊', '虎', '鹿', '猴', '狼', '龟', '蛇', '蝙蝠']
    professions = ['医生', '教师', '工程师', '画家', '作家', '律师', '司机', '厨师', '农民', '警察', '护士', '程序员']
    objects = ['红色物体', '金属器具', '木制家具', '塑料容器', '玻璃制品', '纸制品', '布料', '石制器物', '书籍', '乐器', '玩具']
    locations = ['海边居民', '森林住户', '山地人群', '城市居民', '乡村居民', '岛屿住民', '沙漠旅者']
    qualities = ['聪明的人', '勇敢的人', '勤奋的人', '谨慎的人', '诚实的人', '好奇的人', '耐心的人']

    pool = animals + professions + objects + locations + qualities
    random.shuffle(pool)
    if term_pool_size < 6:
        term_pool_size = 6
    if term_pool_size > len(pool):
        term_pool_size = len(pool)
    pool = pool[:term_pool_size]
    # 抽取3个互不相同的术语
    S, P, M = random.sample(pool, 3)
    return S, P, M

# 构造模板行文本
def template_lines_by_figure(figure):
    # 仅展示结构，不给字母
    if figure == 'I':
        return ['M()P', 'S()M', '∴S()P']
    if figure == 'II':
        return ['P()M', 'S()M', '∴S()P']
    if figure == 'III':
        return ['M()P', 'M()S', '∴S()P']
    if figure == 'IV':
        return ['P()M', 'M()S', '∴S()P']
    return ['M()P', 'S()M', '∴S()P']

# 根据约束筛选Mood集合
def filter_moods(moods, constraint):
    res = []
    for mood in moods:
        maj, minr, concl = mood[0], mood[1], mood[2]
        ok = True
        if 'minor_negative' in constraint:
            ok &= (is_negative(minr) == constraint['minor_negative'])
        if 'minor_universal' in constraint:
            ok &= (is_universal(minr) == constraint['minor_universal'])
        if 'minor_particular' in constraint:
            ok &= (is_particular(minr) == constraint['minor_particular'])
        if 'conclusion_negative' in constraint:
            ok &= (is_negative(concl) == constraint['conclusion_negative'])
        if 'conclusion_universal' in constraint:
            ok &= (is_universal(concl) == constraint['conclusion_universal'])
        if 'conclusion_particular' in constraint:
            ok &= (is_particular(concl) == constraint['conclusion_particular'])
        if 'major_negative' in constraint:
            ok &= (is_negative(maj) == constraint['major_negative'])
        if 'major_universal' in constraint:
            ok &= (is_universal(maj) == constraint['major_universal'])
        if 'major_particular' in constraint:
            ok &= (is_particular(maj) == constraint['major_particular'])
        if ok:
            res.append(mood)
    return res

# 生成适度非显见但可推理的中文约束文本（末尾附带一次术语对照提醒）
def constraint_to_cn(c):
    parts = []
    def one(label, field):
        if field not in c:
            return None
        v = c[field]
        if field.endswith('negative'):
            q = '否定命题' if v else '肯定命题'
            return f'{label}为{q}'
        if field.endswith('universal'):
            q = '全称' if v else '特称'
            return f'{label}为{q}'
        if field.endswith('particular'):
            q = '特称' if v else '全称'
            return f'{label}为{q}'
        return None

    for (label, key) in [('小前提', 'minor_negative'),
                         ('小前提', 'minor_universal'),
                         ('小前提', 'minor_particular'),
                         ('结论', 'conclusion_negative'),
                         ('结论', 'conclusion_universal'),
                         ('结论', 'conclusion_particular'),
                         ('大前提', 'major_negative'),
                         ('大前提', 'major_universal'),
                         ('大前提', 'major_particular')]:
        t = one(label, key)
        if t:
            parts.append(t)
    base = '；'.join(parts) if parts else '无附加约束'
    tip = ' 术语对照 全称对应A或E 特称对应I或O 肯定对应A或I 否定对应E或O'
    return base + tip

def reconstruct_text(figure, mood, S, P, M, style):
    majL, minL, conclL = mood[0], mood[1], mood[2]
    maj_subj_sym, maj_pred_sym, min_subj_sym, min_pred_sym, concl_subj_sym, concl_pred_sym = arrangement_by_figure(figure)
    sym_map = {'S': S, 'P': P, 'M': M}
    major_text = letter_to_cn(majL, sym_map[maj_subj_sym], sym_map[maj_pred_sym], style=style)
    minor_text = letter_to_cn(minL, sym_map[min_subj_sym], sym_map[min_pred_sym], style=style)
    conclusion_text = letter_to_cn(conclL, sym_map[concl_subj_sym], sym_map[concl_pred_sym], style=style)
    return major_text, minor_text, conclusion_text

def verify_uniqueness(major_text, minor_text, conclusion_text, S, P, M, allow_figures, style):
    """
    在允许的图式集合中，枚举每个图式的有效式样，重构中文三句，
    统计能与题面三句完全一致的(figure, mood)对的数量；要求唯一。
    返回(唯一图式, 唯一式样, 匹配数)。
    """
    matches = []
    for fig in allow_figures:
        for mood in VALID_MOODS[fig]:
            mj, mi, co = reconstruct_text(fig, mood, S, P, M, style)
            if mj == major_text and mi == minor_text and co == conclusion_text:
                matches.append((fig, mood))
    if len(matches) == 1:
        return matches[0][0], matches[0][1], 1
    return None, None, len(matches)

# 生成独立模板及唯一约束
def generate_unique_template(allow_figures, hint_level):
    # hint_level: 1弱提示，2中提示，3强提示（更容易唯一）
    fig = random.choice(list(allow_figures))
    moods = VALID_MOODS[fig]
    lines = template_lines_by_figure(fig)

    # 候选约束组合模板（混合多元约束，兼顾否定与量词分布）
    combo_pool = [
        ['minor_negative', 'conclusion_negative'],
        ['minor_universal', 'conclusion_particular'],
        ['minor_negative', 'conclusion_universal'],
        ['minor_negative', 'conclusion_particular', 'major_universal'],
        ['minor_particular', 'conclusion_negative', 'major_negative'],
        ['minor_universal', 'conclusion_negative', 'major_particular'],
        ['major_universal', 'conclusion_universal'],
        ['major_particular', 'minor_particular', 'conclusion_particular']
    ]

    tries = 0
    while tries < 120:
        tries += 1
        target = random.choice(moods)
        maj, minr, concl = target[0], target[1], target[2]
        fields = random.choice(combo_pool)
        if hint_level == 1 and len(fields) > 2:
            fields = fields[:2]
        if hint_level == 3 and len(fields) == 2 and random.random() < 0.6:
            fields = random.choice([f for f in combo_pool if len(f) == 3])

        c = {}
        for f in fields:
            if f == 'minor_negative':
                c[f] = is_negative(minr)
            elif f == 'minor_universal':
                c[f] = is_universal(minr)
            elif f == 'minor_particular':
                c[f] = is_particular(minr)
            elif f == 'conclusion_negative':
                c[f] = is_negative(concl)
            elif f == 'conclusion_universal':
                c[f] = is_universal(concl)
            elif f == 'conclusion_particular':
                c[f] = is_particular(concl)
            elif f == 'major_negative':
                c[f] = is_negative(maj)
            elif f == 'major_universal':
                c[f] = is_universal(maj)
            elif f == 'major_particular':
                c[f] = is_particular(maj)

        filt = filter_moods(moods, c)
        if len(filt) == 1:
            uniq = filt[0]
            return {
                'template_figure': fig,
                'template_lines': lines,
                'template_constraints': c,
                'unique_mood': uniq,
                'fill_first': uniq[0],
                'fill_third': uniq[2]
            }

    # 兜底：仍尽量给出信息量较高的约束
    fig = random.choice(list(allow_figures))
    moods = VALID_MOODS[fig]
    lines = template_lines_by_figure(fig)
    target = random.choice(moods)
    maj, minr, concl = target[0], target[1], target[2]
    c = {
        'minor_negative': is_negative(minr),
        'conclusion_negative': is_negative(concl),
        'major_universal': is_universal(maj)
    }
    filt = filter_moods(moods, c)
    if len(filt) != 1:
        c['conclusion_particular'] = is_particular(concl)
    return {
        'template_figure': fig,
        'template_lines': lines,
        'template_constraints': c,
        'unique_mood': target,
        'fill_first': target[0],
        'fill_third': target[2]
    }

# 主生成函数：返回一个字典，供YAML通过get_field拆取
def generate_syllogism_instance(difficulty_hint, allow_figures, term_pool_size, template_hint_level, phrase_style):
    """
    生成题面与独立模板，并进行全局唯一解验证：
    - 题面三句由(figure, mood, S, P, M, style)重构
    - 在allow_figures范围中枚举重构，要求唯一匹配
    - 独立模板通过约束筛选出唯一待填字母
    """
    start = time.time()
    MAX_ATTEMPTS = 200
    attempts = 0

    while attempts < MAX_ATTEMPTS:
        attempts += 1
        # 1 随机术语与图式式样
        S, P, M = generate_terms(term_pool_size)
        figure = random.choice(list(allow_figures))
        moods = VALID_MOODS[figure]

        # 难度提示影响式样权重
        weights = []
        for mood in moods:
            if difficulty_hint == 1:
                weights.append(1)
            elif difficulty_hint == 2:
                weights.append(2 if mood in ('EIO', 'AOO', 'EAO', 'OAO') else 1)
            else:
                weights.append(3 if mood in ('EIO', 'EAO', 'OAO') else 1)
        mood = random.choices(moods, weights=weights, k=1)[0]

        # 2 构造中文前提与结论（多风格）
        major_text, minor_text, conclusion_text = reconstruct_text(figure, mood, S, P, M, phrase_style)

        # 3 全局唯一解验证：在allow_figures范围中是否唯一匹配
        uf, um, count = verify_uniqueness(major_text, minor_text, conclusion_text, S, P, M, allow_figures, phrase_style)
        unique_ok = (count == 1 and uf == figure and um == mood)

        # 4 生成独立模板与唯一约束（确保模板填空唯一）
        template_pack = generate_unique_template(allow_figures, template_hint_level)
        template_lines = template_pack['template_lines']
        constraints_text = constraint_to_cn(template_pack['template_constraints'])
        template_figure = template_pack['template_figure']

        # 5 若验证通过，整合答案后返回
        if unique_ok:
            figure_mood = f'[[{figure}];[{mood}]]'
            fill_pair = f'[[{template_pack["fill_first"]}];[{template_pack["fill_third"]}]]'
            combined_answer = figure_mood + '====' + fill_pair
            elapsed = time.time() - start
            bracket_instruction_text = '括号说明：模板共有三行分别对应大前提小前提结论 本题只要求填写第一行与第三行括号中的字母 它们分别等于大前提与结论在式样中的字母'
            template_note = '模板提示：该模板仅用于确定括号中的字母 模板图式可能与题目图式不同 请分别完成两部分推断'

            return {
                'major_text': major_text,
                'minor_text': minor_text,
                'conclusion_text': conclusion_text,
                'figure': figure,
                'mood': mood,
                'S': S,
                'P': P,
                'M': M,
                'template_lines': template_lines,
                'template_text': '\n'.join(template_lines),
                'template_constraints_text': constraints_text,
                'template_figure': template_figure,
                'fill_first': template_pack['fill_first'],
                'fill_third': template_pack['fill_third'],
                'combined_answer': combined_answer,
                'ans_example': '[[I];[AAA]]====[[A];[E]]',
                'uniqueness_verified': True,
                'bracket_instruction_text': bracket_instruction_text,
                'template_note': template_note,
                'verification_attempts': attempts,
                'elapsed_ms': int(elapsed * 1000)
            }

        # 若未唯一，继续尝试
        if (time.time() - start) > 170:
            break

    # 兜底
    S, P, M = generate_terms(term_pool_size)
    figure = random.choice(list(allow_figures))
    moods = VALID_MOODS[figure]
    mood = random.choice(moods)
    major_text, minor_text, conclusion_text = reconstruct_text(figure, mood, S, P, M, phrase_style)
    template_pack = generate_unique_template(allow_figures, template_hint_level)
    figure_mood = f'[[{figure}];[{mood}]]'
    fill_pair = f'[[{template_pack["fill_first"]}];[{template_pack["fill_third"]}]]'
    combined_answer = figure_mood + '====' + fill_pair
    bracket_instruction_text = '括号说明：模板共有三行分别对应大前提小前提结论 本题只要求填写第一行与第三行括号中的字母 它们分别等于大前提与结论在式样中的字母'
    template_note = '模板提示：该模板仅用于确定括号中的字母 模板图式可能与题目图式不同 请分别完成两部分推断'
    return {
        'major_text': major_text,
        'minor_text': minor_text,
        'conclusion_text': conclusion_text,
        'figure': figure,
        'mood': mood,
        'S': S,
        'P': P,
        'M': M,
        'template_lines': template_pack['template_lines'],
        'template_text': '\n'.join(template_pack['template_lines']),
        'template_constraints_text': constraint_to_cn(template_pack['template_constraints']),
        'template_figure': template_pack['template_figure'],
        'fill_first': template_pack['fill_first'],
        'fill_third': template_pack['fill_third'],
        'combined_answer': combined_answer,
        'ans_example': '[[I];[AAA]]====[[A];[E]]',
        'uniqueness_verified': False,
        'bracket_instruction_text': bracket_instruction_text,
        'template_note': template_note,
        'verification_attempts': MAX_ATTEMPTS,
        'elapsed_ms': 0
    }

# YAML中访问字典字段的简单助手
def get_field(d, key):
    return d.get(key)

# YAML中生成答案字符串
def format_answer(d):
    return d.get('combined_answer', '')