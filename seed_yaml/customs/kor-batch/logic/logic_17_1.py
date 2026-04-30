# logic_17_21.py
import random

def pick_method_key():
    """
    随机选择一种设计类型，对应答案字母：
    A: 控制变量法；B: 随机分组对照；C: 交叉对照法；D: 差分中的差分；E: 匹配法
    """
    return random.choice(['A', 'B', 'C', 'D', 'E'])

def gen_year_start():
    """随机起始年份，确保下一季为相邻年份。"""
    return random.randint(2012, 2023)

def gen_year_next(prev_year):
    """下一季年份为前一季加一。"""
    return int(prev_year) + 1

def gen_greenhouses(n=2):
    """
    随机选择n个温室标识，来自一组常用汉字编号，保证不重复。
    """
    pool = ['甲', '乙', '丙', '丁', '戊', '己', '庚', '辛']
    random.shuffle(pool)
    return pool[:n]

def gen_co2_pair():
    """
    生成一组低高CO2水平（ppm），高值显著高于低值。
    低值范围约[400, 800]，间隔约[200, 600]。
    """
    low = random.randint(400, 800)
    gap = random.randint(200, 600)
    high = low + gap
    return [low, high]

def build_options():
    """
    固定映射的选项文本，避免隐性映射导致的不可解问题。
    不含英文引号与花括号。
    """
    return 'A. 控制变量法 B. 随机分组对照 C. 交叉对照法 D. 差分中的差分 E. 匹配法'

def _rand_pct(a, b):
    """在[a, b]之间取一个整数百分比。"""
    return random.randint(a, b)

def _rand_nonzero(a, b):
    """在[a, b]之间取一个非零整数百分比。"""
    vals = list(range(a, b + 1))
    if 0 in vals:
        vals.remove(0)
    return random.choice(vals)

def _fmt_num(x):
    """将数字格式化为字符串，不带英文引号。"""
    if isinstance(x, float):
        return f'{x:.1f}'
    return str(x)

def _apply_effect(y, pct):
    """y 在百分比 pct 作用后的整数值。"""
    return int(round(y * (1 + pct / 100.0)))

def _choose_style(candidates):
    """随机选择一种句式风格。"""
    return random.choice(candidates)

def assemble_scenario(method_key, greenhouses, year1, year2, co2_low, co2_high, plot_num):
    """
    根据方法类型构造带数值的场景描述与元数据，不包含英文引号与花括号。
    返回 {'text': 文本, 'meta': 特征字典}。
    统一包含均值信息供多步推导，但避免直接暴露方法名称。
    """
    g1, g2 = greenhouses[0], greenhouses[1]
    base = random.randint(90, 140)              # 基线产量
    effect_pct = _rand_pct(10, 30)              # 高CO2相对低CO2的提升百分比
    shock_pct = _rand_nonzero(-10, 10)          # 第二季共同天气冲击百分比（非零）
    baseline_gap_pct = _rand_pct(5, 20)         # 两温室在低CO2下的基线差异百分比

    text = ''
    meta = {
        'units': 2,
        'greenhouses': greenhouses,
        'co2_low': co2_low,
        'co2_high': co2_high,
        'plot_num': plot_num,
        'year1': year1,
        'year2': year2,
        'method_key': method_key,
        'effect_pct': effect_pct,
        'shock_pct': shock_pct,
        'baseline_gap_pct': baseline_gap_pct
    }

    if method_key == 'A':
        # 控制变量法：单季、非随机、温室层面对比，其他条件一致
        y_high = _apply_effect(base, effect_pct)
        y_low = base
        styles = [
            f'在{year1}季，温室{g1}设置{co2_high} ppm，温室{g2}设置{co2_low} ppm。两温室在光照时程、基质、灌溉与病虫害防控等参数保持一致，不对样本进行抽签分组。各温室各记录{plot_num}个样本，{g1}均值约{_fmt_num(y_high)}，{g2}均值约{_fmt_num(y_low)}。',
            f'安排于{year1}季开展对比，{g1}高水平CO2约{co2_high} ppm，{g2}低水平约{co2_low} ppm。除CO2外其余条件一致，未作抽签分组。每个温室采集{plot_num}个样本，观察到{g1}平均{_fmt_num(y_high)}，{g2}平均{_fmt_num(y_low)}。',
            f'在{year1}季，以温室为单位进行现场操控：{g1}设为{co2_high} ppm，{g2}设为{co2_low} ppm。其余条件尽量相同，不进行抽签分组。每个温室记{plot_num}个样本，{g1}均值约{_fmt_num(y_high)}，{g2}均值约{_fmt_num(y_low)}。'
        ]
        text = _choose_style(styles)
        meta.update({
            'seasons': 1,
            'random_assign': False,
            'crossover': False,
            'common_shock': False,
            'baseline_gap': 0,
            'assignment_unit': 'greenhouse',
            'intervention': 'manipulated',
            'means': {'y_high': y_high, 'y_low': y_low}
        })

    elif method_key == 'B':
        # 随机分组对照：单季、同设施内随机分组，高低CO2两组
        y_high = _apply_effect(base, effect_pct)
        y_low = base
        styles = [
            f'在{year1}季，于同一设施同一时段内选取{plot_num}株同一品种样本，以抽签方式分至高CO2约{co2_high} ppm与低CO2约{co2_low} ppm两组。除CO2外条件一致。观测到高CO2组样本均值约{_fmt_num(y_high)}，低CO2组样本均值约{_fmt_num(y_low)}。',
            f'{year1}季内，于同一环境同一时间对{plot_num}株进行处理，通过抽签分到高CO2组与低CO2组，水平约为{co2_high}与{co2_low} ppm。其余条件相同。得到高组均值约{_fmt_num(y_high)}，低组均值约{_fmt_num(y_low)}。',
            f'在{year1}季，以样本为单位分组：{plot_num}株通过抽签分配至高CO2组与低CO2组，各组水平约{co2_high}与{co2_low} ppm。其他条件相近。两组均值分别约{_fmt_num(y_high)}与{_fmt_num(y_low)}。'
        ]
        text = _choose_style(styles)
        meta.update({
            'seasons': 1,
            'random_assign': True,
            'crossover': False,
            'common_shock': False,
            'baseline_gap': 0,
            'assignment_unit': 'sample',
            'intervention': 'manipulated',
            'means': {'y_high': y_high, 'y_low': y_low}
        })

    elif method_key == 'C':
        # 交叉对照法：两季交换处理，无共同冲击与基线差
        y1_g1 = _apply_effect(base, effect_pct)     # 第一季 g1 高
        y1_g2 = base                                # 第一季 g2 低
        y2_g1 = base                                # 第二季交换后 g1 低
        y2_g2 = _apply_effect(base, effect_pct)     # 第二季 g2 高
        styles = [
            f'在{year1}季，{g1}设为{co2_high} ppm，{g2}设为{co2_low} ppm；于{year2}季交换处理，{g1}改为{co2_low} ppm，{g2}改为{co2_high} ppm。两季之间留出间隔以弱化携带效应，各季内其他条件一致，未见整体水平的系统性变化。记录到{year1}季{g1}平均{_fmt_num(y1_g1)}、{g2}平均{_fmt_num(y1_g2)}；{year2}季{g1}平均{_fmt_num(y2_g1)}、{g2}平均{_fmt_num(y2_g2)}。',
            f'首季{year1}{g1}置于高CO2约{co2_high} ppm，{g2}维持低水平约{co2_low} ppm。次季{year2}交换两者处理，保持间隔以降低残留影响，各季其他条件相近，未出现整体性的共同变化。观测首季均值{g1}{_fmt_num(y1_g1)}、{g2}{_fmt_num(y1_g2)}；次季{g1}{_fmt_num(y2_g1)}、{g2}{_fmt_num(y2_g2)}。',
            f'在{year1}季与{year2}季进行两轮对照，第一季{g1}为高水平{co2_high} ppm、{g2}为低水平{co2_low} ppm；第二季对换。各季条件一致并设置间隔，未见基线差异与共同冲击。均值记录为首季{g1}{_fmt_num(y1_g1)}、{g2}{_fmt_num(y1_g2)}；次季{g1}{_fmt_num(y2_g1)}、{g2}{_fmt_num(y2_g2)}。'
        ]
        text = _choose_style(styles)
        meta.update({
            'seasons': 2,
            'random_assign': False,
            'crossover': True,
            'common_shock': False,
            'baseline_gap': 0,
            'assignment_unit': 'greenhouse',
            'intervention': 'manipulated',
            'means': {'y1_g1': y1_g1, 'y1_g2': y1_g2, 'y2_g1': y2_g1, 'y2_g2': y2_g2}
        })

    elif method_key == 'D':
        # 差分中的差分：两季交换处理，存在基线差与共同冲击（非零）
        base_g1_low = _apply_effect(base, baseline_gap_pct)   # g1在低CO2下基线
        base_g2_low = base                                    # g2在低CO2下基线
        # 第一季：g1高、g2低
        y1_g1 = _apply_effect(base_g1_low, effect_pct)
        y1_g2 = base_g2_low
        # 第二季：共同冲击叠加后交换处理
        base_g1_low_shock = _apply_effect(base_g1_low, shock_pct)
        base_g2_low_shock = _apply_effect(base_g2_low, shock_pct)
        y2_g1 = base_g1_low_shock                            # 第二季 g1 低
        y2_g2 = _apply_effect(base_g2_low_shock, effect_pct) # 第二季 g2 高
        styles = [
            f'在低CO2基线评估中，{g1}相较{g2}高约{baseline_gap_pct}% 。正式实验分两季进行，{year1}季令{g1}{co2_high} ppm、{g2}{co2_low} ppm；{year2}季交换处理。两季之间遭遇共同天气变化，第二季总体水平相较第一季变化约{shock_pct}% 。记录到{year1}季{g1}均值{_fmt_num(y1_g1)}、{g2}均值{_fmt_num(y1_g2)}；{year2}季{g1}均值{_fmt_num(y2_g1)}、{g2}均值{_fmt_num(y2_g2)}。',
            f'预先在低CO2情形下发现{g1}比{g2}高约{baseline_gap_pct}% 。随后于{year1}季设置{g1}为高水平{co2_high} ppm，{g2}为低水平{co2_low} ppm；并在{year2}季对换处理。第二季整体受共同天气影响，水平相较第一季变动约{shock_pct}% 。观测到首季{g1}{_fmt_num(y1_g1)}、{g2}{_fmt_num(y1_g2)}；次季{g1}{_fmt_num(y2_g1)}、{g2}{_fmt_num(y2_g2)}。',
            f'先在低CO2下评估基线，{g1}较{g2}约高{baseline_gap_pct}% 。实验两季交叉处理：{year1}季{g1}为高{co2_high} ppm、{g2}为低{co2_low} ppm；{year2}季反之。第二季受到共同气候影响，整体相较第一季变化约{shock_pct}% 。均值记录为首季{g1}{_fmt_num(y1_g1)}、{g2}{_fmt_num(y1_g2)}；次季{g1}{_fmt_num(y2_g1)}、{g2}{_fmt_num(y2_g2)}。'
        ]
        text = _choose_style(styles)
        meta.update({
            'seasons': 2,
            'random_assign': False,
            'crossover': True,
            'common_shock': True,
            'baseline_gap': baseline_gap_pct,
            'assignment_unit': 'greenhouse',
            'intervention': 'manipulated',
            'means': {'y1_g1': y1_g1, 'y1_g2': y1_g2, 'y2_g1': y2_g1, 'y2_g2': y2_g2}
        })

    elif method_key == 'E':
        # 匹配法：观察性数据匹配，无操控
        treated_mean = _apply_effect(base, effect_pct)
        control_mean = base
        k = max(4, plot_num // 2)  # 成对数量
        styles = [
            f'研究者未直接操控CO2，而是从历史记录中选取两批次进行比较：处理批次平均CO2约{co2_high} ppm，对照批次约{co2_low} ppm。基于光照、温度、品种、管理时序等协变量进行配对或倾向得分匹配，筛得{_fmt_num(k)}对可比样本。比较所得处理批次平均产量约{_fmt_num(treated_mean)}，对照批次约{_fmt_num(control_mean)}。',
            f'不进行现场干预，研究者检索历史数据并以协变量进行匹配形成可比对。处理批次平均CO2约{co2_high} ppm，对照批次约{co2_low} ppm，共得到{_fmt_num(k)}对样本用于比较。观测处理批次均值{_fmt_num(treated_mean)}，对照批次均值{_fmt_num(control_mean)}。',
            f'采用观察性数据，基于协变量匹配形成对照对。处理批次CO2约{co2_high} ppm，对照批次约{co2_low} ppm，获得{_fmt_num(k)}对有效匹配。记录处理均值{_fmt_num(treated_mean)}，对照均值{_fmt_num(control_mean)}。'
        ]
        text = _choose_style(styles)
        meta.update({
            'seasons': 1,
            'random_assign': False,
            'crossover': False,
            'common_shock': False,
            'baseline_gap': 0,
            'assignment_unit': 'observational',
            'intervention': 'observational',
            'means': {'treated_mean': treated_mean, 'control_mean': control_mean, 'pairs': k}
        })

    else:
        text = '场景生成失败'
        meta.update({
            'seasons': 1,
            'random_assign': False,
            'crossover': False,
            'common_shock': False,
            'baseline_gap': 0,
            'assignment_unit': 'unknown',
            'intervention': 'manipulated'
        })

    return {'text': text, 'meta': meta}

def make_intro_text(meta):
    """
    根据季数动态生成首句介绍文本，避免单季场景出现两季描述。
    """
    g1, g2 = meta.get('greenhouses', ['甲', '乙'])
    year1 = meta.get('year1')
    year2 = meta.get('year2')
    seasons = meta.get('seasons', 1)
    if seasons == 1:
        return f'在{year1}季期间研究者围绕两座温室{g1}与{g2}开展CO2处理与产量记录'
    else:
        return f'在{year1}与{year2}两季期间研究者围绕两座温室{g1}与{g2}开展CO2处理与产量记录'

def infer_method(meta):
    """
    依据元数据独立推断方法字母，并与生成时的method_key进行一致性校验。
    规则：
      - observational -> E
      - random_assign -> B
      - seasons == 1 且 manipulated 且 无随机 -> A
      - seasons == 2 且 crossover 且 无共同冲击 且 baseline_gap == 0 -> C
      - seasons == 2 且 crossover 且 有共同冲击 且 baseline_gap > 0 -> D
    不匹配则抛出异常保障唯一性。
    """
    intervention = meta.get('intervention')
    seasons = meta.get('seasons')
    rand = meta.get('random_assign')
    cross = meta.get('crossover')
    shock = meta.get('common_shock')
    gap = meta.get('baseline_gap', 0)

    if intervention == 'observational':
        deduced = 'E'
    elif rand:
        deduced = 'B'
    elif seasons == 1 and intervention == 'manipulated' and not rand:
        deduced = 'A'
    elif seasons == 2 and cross and not shock and gap == 0:
        deduced = 'C'
    elif seasons == 2 and cross and shock and gap > 0:
        deduced = 'D'
    else:
        deduced = meta.get('method_key')

    mk = meta.get('method_key')
    if mk not in ['A', 'B', 'C', 'D', 'E']:
        raise ValueError('非法的方法标识')
    if deduced != mk:
        raise ValueError(f'方法判定不一致，生成值为{mk}，推断为{deduced}')
    return deduced

def _high_assign_list(meta):
    """
    返回每一季高CO2所在温室标签列表；若非以温室为单位实施处理，则用 无 占位。
    """
    g1, g2 = meta.get('greenhouses', ['甲', '乙'])
    mk = meta.get('method_key')
    seasons = meta.get('seasons')
    if seasons == 1:
        if mk == 'A':
            return [g1]   # 文本设定第一季g1为高
        else:
            return ['无'] # B与E并非按温室设定处理
    else:
        # 两季交换处理，第一季g1高，第二季g2高
        return [g1, g2]

def _did_estimate(meta):
    """
    若为两季数据：返回第二季组差减去第一季组差的差分中的差分值；
    其中每季组差定义为该季温室叙述顺序中前述温室均值减后述温室均值；
    若为单季：返回0（按题面定义）。
    """
    seasons = meta.get('seasons')
    if seasons != 2:
        return 0
    means = meta.get('means', {})
    y1_g1 = means.get('y1_g1')
    y1_g2 = means.get('y1_g2')
    y2_g1 = means.get('y2_g1')
    y2_g2 = means.get('y2_g2')
    if None in [y1_g1, y1_g2, y2_g1, y2_g2]:
        return 0
    diff1 = y1_g1 - y1_g2
    diff2 = y2_g1 - y2_g2
    return diff2 - diff1

def compute_answers(meta):
    """
    汇总各小问标准答案：
    - method: 字母
    - traits: [seasons, manipulated(1 0), random(1 0), crossover(1 0)]
    - did: 差分中的差分估计值（单季定义为0）
    - high_assign: 每季高CO2所在温室标签或 无
    """
    method = infer_method(meta)
    seasons = meta.get('seasons')
    manipulated = 1 if meta.get('intervention') == 'manipulated' else 0
    rand = 1 if meta.get('random_assign') else 0
    cross = 1 if meta.get('crossover') else 0
    did = _did_estimate(meta)
    high_assign = _high_assign_list(meta)
    return {
        'method': method,
        'traits': [seasons, manipulated, rand, cross],
        'did': did,
        'high_assign': high_assign
    }

def format_list(lst):
    """
    将元素列表格式化为 [[a, b, c]] 字符串；元素可为中文或数字。
    """
    parts = []
    for x in lst:
        parts.append(str(x))
    return '[[' + ', '.join(parts) + ']]'

def format_numbers(nums):
    """
    将数字列表格式化为 [[n1, n2, ...]] 字符串。
    """
    parts = [str(int(x)) for x in nums]
    return '[[' + ', '.join(parts) + ']]'

def format_number(n):
    """将单个数字格式化为 [[n]] 字符串。"""
    return '[[' + str(int(n)) + ']]'

def _check_means_complete(meta):
    """两季设计必须具备完整均值字段；单季设计具备组均值或配对统计。"""
    mk = meta.get('method_key')
    means = meta.get('means', {})
    if mk in ['C', 'D']:
        for k in ['y1_g1', 'y1_g2', 'y2_g1', 'y2_g2']:
            if k not in means:
                return False
        return True
    elif mk == 'A':
        return all(k in means for k in ['y_high', 'y_low'])
    elif mk == 'B':
        return all(k in means for k in ['y_high', 'y_low'])
    elif mk == 'E':
        return all(k in means for k in ['treated_mean', 'control_mean', 'pairs'])
    return True

def validate_uniqueness(meta):
    """
    唯一性与一致性校验（常数时间，保证高效）：
    - infer_method 与 method_key 一致
    - C与D需要crossover为真且季数为2；B需要随机为真且操控；E需要观察性；A需要单季且非随机且操控
    - 两季场景下均值字段齐全；单季场景下相应均值字段齐全
    - 关键参数的数值足以区分与支撑文本（例如D的baseline_gap>0且存在共同冲击且非零；C的两季均值符合交换模式；A/B的高组均值大于低组；E的处理均值大于对照）
    """
    try:
        im = infer_method(meta)
    except Exception:
        return False

    mk = meta.get('method_key')
    if mk != im:
        return False

    seasons = meta.get('seasons')
    rand = meta.get('random_assign')
    cross = meta.get('crossover')
    inter = meta.get('intervention')
    gap = meta.get('baseline_gap', 0)
    shock = meta.get('common_shock', False)
    shock_pct = meta.get('shock_pct', 0)
    means = meta.get('means', {})

    # 结构一致性
    if mk == 'A':
        if not (seasons == 1 and inter == 'manipulated' and not rand and meta.get('assignment_unit') == 'greenhouse'):
            return False
    elif mk == 'B':
        if not (seasons == 1 and inter == 'manipulated' and rand and meta.get('assignment_unit') == 'sample'):
            return False
    elif mk == 'C':
        if not (seasons == 2 and cross and inter == 'manipulated' and not shock and gap == 0 and meta.get('assignment_unit') == 'greenhouse'):
            return False
    elif mk == 'D':
        if not (seasons == 2 and cross and inter == 'manipulated' and shock and gap > 0 and meta.get('assignment_unit') == 'greenhouse'):
            return False
    elif mk == 'E':
        if not (seasons == 1 and inter == 'observational' and not rand and meta.get('assignment_unit') == 'observational'):
            return False

    # 均值字段完备性
    if not _check_means_complete(meta):
        return False

    # 数值一致性
    if mk == 'A':
        if not (means.get('y_high') is not None and means.get('y_low') is not None and means['y_high'] > means['y_low']):
            return False
    elif mk == 'B':
        if not (means.get('y_high') is not None and means.get('y_low') is not None and means['y_high'] > means['y_low']):
            return False
    elif mk == 'C':
        y1_g1 = means.get('y1_g1'); y1_g2 = means.get('y1_g2'); y2_g1 = means.get('y2_g1'); y2_g2 = means.get('y2_g2')
        if not (y1_g1 is not None and y1_g2 is not None and y2_g1 is not None and y2_g2 is not None):
            return False
        if not (y1_g1 > y1_g2 and y2_g2 > y2_g1):
            return False
    elif mk == 'D':
        y1_g1 = means.get('y1_g1'); y1_g2 = means.get('y1_g2'); y2_g1 = means.get('y2_g1'); y2_g2 = means.get('y2_g2')
        if shock_pct == 0:
            return False
        if not (y1_g1 is not None and y1_g2 is not None and y2_g1 is not None and y2_g2 is not None):
            return False
        if not (y1_g1 > y1_g2 and y2_g2 > y2_g1):
            return False
    elif mk == 'E':
        if not (means.get('treated_mean') is not None and means.get('control_mean') is not None and means['treated_mean'] > means['control_mean']):
            return False

    return True