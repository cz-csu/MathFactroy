# boolean_expressions_0.py
# 说明：
# - function_1：随机生成 A/B/C/D 四个逻辑表达式的文本与对应真假值，使用模块级缓存 _cache。
# - function_2：将答案列表格式化为逗号分隔字符串。
# 设计目标：Mode 1（考试模式：至少 1 真且不全真），混合中文风格，数值使用整数/分数精确比较，C 为 Level 3 复杂结构。
import random
from fractions import Fraction
import copy
import re

_cache = None

# ----------------- 基本事实池 -----------------
facts_true = [
    "人类每只手有五个手指",
    "水在标准大气压下100℃沸腾",
    "地球绕太阳转",
    "三角形内角和为180度",
    "光速约为每秒3×10^8米",
    "大多数植物能够进行光合作用",
    "鸟类属于恒温动物",
    "海平面上水的冰点是0℃",
    "月球表面没有液态水",
    "中国的首都是北京",
    "地球自转一周约24小时",
    "氧气是人类呼吸所必需的气体",
    "黄金的化学符号是Au",
    "铁在潮湿空气中容易生锈",
    "人体正常体温约为37℃",
    "企鹅生活在南极地区",
    "空气主要由氮气和氧气组成",
    "数学中的圆周率大约为3.14",
    "海水比淡水更容易导电",
    "声音在空气中的传播速度约为340米每秒",
    "鲸鱼是哺乳动物",
    "地球有一个天然卫星即月球",
    "亚洲是世界上面积最大的洲",
    "太阳是一颗恒星",
    "人体的心脏一般有四个腔室",
    "光在真空中传播速度最快",
    "地震由地壳运动引起",
    "电流的单位是安培",
    "水由氢和氧组成",
    "成都位于中国的四川省"
]
facts_false = [
    "太阳绕地球转",
    "所有偶数都是质数",
    "中国的首都是上海",
    "1等于2",
    "地球是平的",
    "企鹅生活在北极",
    "鱼类需要空气中的氧气才能呼吸",
    "水在常温下会自发沸腾",
    "月球由奶酪构成",
    "人类有三只眼睛",
    "亚洲是世界上最小的洲",
    "植物不能进行光合作用",
    "金子比羽毛轻",
    "所有的金属都能溶于水",
    "数学中的圆周率等于3",
    "空气主要由二氧化碳组成",
    "大象可以轻松跳到两米高",
    "海水比淡水更淡",
    "鸟类全部不会飞",
    "火焰在太空中呈蓝色五角形",
    "鲸鱼是鱼类",
    "地球有四个太阳",
    "太阳是一颗行星",
    "普通成年人只有两颗牙齿",
    "冰在加热后会变成石头",
    "北京位于中国的最南端",
    "珠穆朗玛峰是世界上最低的山",
    "水由碳构成",
    "声音在真空中传播速度最快",
    "所有国家的国旗都是红色"
]

# ----------------- 工具函数 -----------------
def _rand_int(low=-12, high=12):
    return random.randint(low, high)

def _rand_nonzero_int(low=-12, high=12):
    # 小概率允许为0以增加多样性，但主要倾向非零
    if random.random() < 0.08:
        return 0
    x = 0
    while x == 0:
        x = random.randint(low, high)
    return x

def _fmt_frac(fr):
    """把 Fraction 或 int 格式化为中文文本，分数写成 a/b"""
    if isinstance(fr, Fraction):
        if fr.denominator == 1:
            return str(fr.numerator)
        return f"{fr.numerator}/{fr.denominator}"
    return str(fr)

def clean_text(s: str) -> str:
    """
    清理重复标点、多余空格，以及常见的标点顺序问题，返回更自然的中文句子。
    - 将多重句号/逗号合并
    - 将 '，。' / '。,' 等修正为 '。'
    - 去除左右多余空格
    """
    if not isinstance(s, str):
        return s
    # 合并重复标点
    s = re.sub(r"[。]{2,}", "。", s)
    s = re.sub(r"[，]{2,}", "，", s)
    s = re.sub(r"[、]{2,}", "、", s)
    # 修正混合标点
    s = re.sub(r"[,，][。\.]+", "。", s)
    s = re.sub(r"[。\.]+[,，]+", "。", s)
    # 多余空格
    s = re.sub(r"\s+", " ", s)
    # 去除句子开头结尾多余空格
    s = s.strip()
    # 统一句末加句号（若模板需要句末）
    # 但不要强制加句号：保留原有句末标点
    # 修正 "。 。" 等
    s = re.sub(r"。 +", "。", s)
    # 最后再去重可能的重复句号或句点
    s = re.sub(r"[。]{2,}", "。", s)
    return s

# ----------------- 新：算术表达式生成器 -----------------
def make_arith_expr(depth=0, max_depth=3):
    """
    随机生成算术表达式文本和对应的 Fraction 值。
    - depth 控制递归深度，max_depth 设置最大嵌套深度。
    - 支持加减乘除、负号、括号、链式运算。
    返回 (text:str, value:Fraction)
    """
    # 基本数量字面量（有一定概率生成小整数量或分数）
    def make_number():
        # 产生整数或常见分数，以 Fraction 返回
        if random.random() < 0.18:
            # 生成分数 a/b（b 非零）
            a = _rand_int(-12, 12)
            b = _rand_nonzero_int(-12, 12)
            return Fraction(a, b), f"({a}/{b})" if b != 1 else str(a)
        else:
            n = _rand_int(-12, 12)
            return Fraction(n, 1), str(n)

    # 在较深层时更倾向于返回基元，避免过深递归
    if depth >= max_depth or random.random() < 0.35:
        val, txt = make_number()
        # 随机加负号（以文本形式-注意避免产生双负号语法混乱）
        if random.random() < 0.25:
            val = -val
            txt = f"(-{txt})"
        return txt, val

    # 否则随机选择构造更复杂的表达式
    op = random.choice(['+', '-', '*', '/'])
    # 对于乘法和加法，我们可能构造链式表达式（例如 -2 * -4 * 6）
    if op in ('*',):
        # 生成 2~4 个因子
        factors = []
        values = []
        for _ in range(random.randint(2, 4)):
            t, v = make_arith_expr(depth + 1, max_depth)
            factors.append(t)
            values.append(v)
        txt = " * ".join([f"({f})" if not re.fullmatch(r"-?\d+(/-?\d+)?", f.strip("()")) else f for f in factors])
        # 计算值（所有因子为 Fraction）
        prod = Fraction(1, 1)
        for vv in values:
            prod *= vv
        return txt, prod
    elif op in ('+', '-'):
        # 生成两个子表达式
        left_t, left_v = make_arith_expr(depth + 1, max_depth)
        right_t, right_v = make_arith_expr(depth + 1, max_depth)
        txt = f"({left_t} {op} {right_t})"
        if op == '+':
            val = left_v + right_v
        else:
            val = left_v - right_v
        return txt, val
    else:  # op == '/'
        # 确保除数不为零
        left_t, left_v = make_arith_expr(depth + 1, max_depth)
        # 生成非零右值
        attempts = 0
        while True:
            right_t, right_v = make_arith_expr(depth + 1, max_depth)
            # 如果右_v 为 0，重试（有上限）
            if right_v != 0:
                break
            attempts += 1
            if attempts > 6:
                # 兜底：使用 1 作为除数
                right_v = Fraction(1,1)
                right_t = "1"
                break
        txt = f"({left_t} / {right_t})"
        val = left_v / right_v
        return txt, val

# ----------------- 创建数值原子（可能为整数/分数比较或算术表达式比较），返回 (text, bool)
def make_numeric_atom():
    # 随机选比较类型
    left_kind = random.choice(['int','frac','arith'])
    right_kind = random.choice(['int','frac','arith'])
    # 左侧生成
    if left_kind == 'int':
        a = _rand_int()
        left = Fraction(a, 1)
        left_text = str(a)
    elif left_kind == 'frac':
        a = _rand_int()
        b = _rand_nonzero_int()
        left = Fraction(a, b)
        left_text = f"({a}/{b})" if b != 1 else str(a)
    else:  # arith
        left_text, left = make_arith_expr(max_depth=3)
    # 右侧生成
    if right_kind == 'int':
        c = _rand_int()
        right = Fraction(c, 1)
        right_text = str(c)
    elif right_kind == 'frac':
        c = _rand_int()
        d = _rand_nonzero_int()
        right = Fraction(c, d)
        right_text = f"({c}/{d})" if d != 1 else str(c)
    else:
        right_text, right = make_arith_expr(max_depth=3)

    op = random.choice(['==','!=','>','<','>=','<='])
    # 文本采用自然中文：
    op_map_text = {'==':'等于','!=':'不等于','>':'大于','<':'小于','>=':'大于等于','<=':'小于等于'}
    # 保证算术文本部分保留运算符样式，且用中文比较词连接
    text = f"{left_text} {op_map_text[op]} {right_text}"
    # 求值（用 Fraction 精确比较）
    if op == '==':
        val = (left == right)
    elif op == '!=':
        val = (left != right)
    elif op == '>':
        val = (left > right)
    elif op == '<':
        val = (left < right)
    elif op == '>=':
        val = (left >= right)
    elif op == '<=':
        val = (left <= right)
    else:
        val = False
    return text, bool(val)

# ----------------- 创建事实原子（来自 facts_true / facts_false）
def make_fact_atom():
    use_true = random.random() < 0.6  # 偏向真实事实以保证题目多样性与可判定性
    if use_true:
        f = random.choice(facts_true)
        return f, True
    else:
        f = random.choice(facts_false)
        return f, False

# 将原子变为中文命题或带额外“冗余逻辑”的命题
def decorate_atom_text(atom_text):
    """
    不在这里加句号（句号由外层模板负责），仅添加短尾词以增加自然度。
    例如: '（这是真的）'、'（显然成立）' 等（不带句号）。
    """
    tails = ["", "（这是真的）", "（显然成立）", "（通常成立）"]
    tail = random.choice(tails)
    # 保证间隔优雅
    if tail and not atom_text.endswith(")"):
        return atom_text + " " + tail
    return atom_text + tail

# 合并布尔值的帮助
def implies(p, q):
    return (not p) or q

def iff(p, q):
    return p == q

# 将布尔值格式化成答案字母（用于最终输出）
def ans_from_bool_map(bmap):
    res = []
    for k in ['A','B','C','D']:
        if bmap.get(k, False):
            res.append(k)
    return res

# ----------------- 模板生成器（生成自然中文 + 精确布尔值） -----------------
def build_A():
    # A 采用“若...则...”或“当...时...”等模板（确保语义为 p -> q）
    # 先生成两个原子 p (前件) 和 q (后件)
    if random.random() < 0.5:
        p_text, p_val = make_fact_atom()
    else:
        p_text, p_val = make_numeric_atom()
    if random.random() < 0.5:
        q_text, q_val = make_numeric_atom()
    else:
        q_text, q_val = make_fact_atom()

    tpl = random.choice([
        "A. 若 {p}，则 {q}。",
        "A. 当 {p} 成立时，{q} 成立。",
        "A. 如果 {p}，那么 {q}。"
        # 去掉会产生语义倒置的 "只有在 ... 才 ..." 模板
    ])
    text = tpl.format(p=decorate_atom_text(p_text), q=decorate_atom_text(q_text))

    # 语义：蕴含 p -> q
    val = implies(p_val, q_val)
    # 随机插入“非 非”变形（文本和逻辑上等价）
    if random.random() < 0.35:
        inner = text[len("A. "):].rstrip("。")
        text = "A. 非非（" + inner + "）。"
        # 逻辑不变
    text = clean_text(text)
    return text, val

def build_B():
    # B 用“当且仅当 / 当...时...或... ”等混合表达
    # 生成两个子原子 x, y
    x_text, x_val = (make_numeric_atom() if random.random() < 0.6 else make_fact_atom())
    y_text, y_val = (make_numeric_atom() if random.random() < 0.6 else make_fact_atom())

    tpl = random.choice([
        "B. {x} 当且仅当 {y}。",
         # iff
        "B. 若 {x} 则 {y}；反之亦然。",    # iff 另一种表述
        "B. ({x}) 且 ({y}) 同时成立。",
        "B. ({x}) 或 ({y}) 至少一个成立。"
    ])
    text = tpl.format(x=decorate_atom_text(x_text), y=decorate_atom_text(y_text))

    if "当且仅当" in tpl or "反之亦然" in tpl:
        val = iff(x_val, y_val)
    elif "且" in tpl:
        val = x_val and y_val
    else:
        val = x_val or y_val

    # 偶尔在 B 中加入少量冗余结构（and True / or False），注意写法为中文风格
    if random.random() < 0.4:
        extra_tpl = random.choice([" 且 (True)。", " 或 (False)。", "，并且 (not False)。"])
        text = text.rstrip("。") + extra_tpl
        # 逻辑值不改变
    text = clean_text(text)
    return text, val

def build_C():
    # Level 3 复杂结构：多层括号、冗余逻辑 (and True/or False)、多重 not 嵌套
    # 构造两个较复杂的子表达 expr1, expr2
    # expr1: (numeric comparison) or (fact) with some redundant wrappers
    e1_a_text, e1_a_val = make_numeric_atom()
    e1_b_text, e1_b_val = make_fact_atom()
    expr1_text = f"(({decorate_atom_text(e1_a_text)}) 或 ({decorate_atom_text(e1_b_text)}))"
    expr1_val = e1_a_val or e1_b_val

    # expr2: (fact) and (numeric comparison) with extra redundant 'and True'
    e2_a_text, e2_a_val = make_fact_atom()
    e2_b_text, e2_b_val = make_numeric_atom()
    expr2_text = f"(({decorate_atom_text(e2_a_text)}) 且 ({decorate_atom_text(e2_b_text)})) 且 (True)"
    expr2_val = (e2_a_val and e2_b_val) and True

    # 冗余组合：not (not ( (expr1) or (not (expr2)) )) 模式，且加入无用括号
    outer_tpls = [
        "C. not not (({e1}) or (not ({e2}))).",
        "C. not (not ((({e1})) or ((not ({e2}))))).",
        "C. 非非（({e1}) 或 非({e2})）。"
    ]
    chosen = random.choice(outer_tpls)
    if "非非" in chosen:
        text = chosen.format(e1=expr1_text, e2=expr2_text)
    else:
        # 把英文 not 保留下来，但保证中文句号为句末
        text = chosen.format(e1=expr1_text, e2=expr2_text)
        # 将末尾的 '.' 换成 '。'（中文句号）
        if text.endswith('.'):
            text = text[:-1] + "。"

    # 求值：not not ( expr1_val or (not expr2_val) )
    val = (expr1_val or (not expr2_val))
    val = bool(val)  # not not 不影响结果

    # 为了Level3的复杂性，偶尔在C中再嵌入一个冗余子句（or False / and True）
    if random.random() < 0.45:
        add = random.choice([" 或 (False)", " 且 (True)"])
        text = text.rstrip("。") + add + "。"
        # 不改变 val
    text = clean_text(text)
    return text, val

def build_D():
    # D 采用“当...时可判断...”、“如果...则可知...”等形式，或直接是简单事实
    if random.random() < 0.5:
        # 生成一个复合命题 p and (q or r)
        p_text, p_val = make_fact_atom()
        q_text, q_val = make_numeric_atom()
        r_text, r_val = make_fact_atom()
        text_tpl = random.choice([
            "D. 若 {p}，则可判断 ({q} 或 {r})。",
            "D. 当 {p} 成立时，({q} 或 {r}) 成立。",
            "D. 如果 {p}，那么 {q} 或 {r}。"
        ])
        text = text_tpl.format(p=decorate_atom_text(p_text), q=decorate_atom_text(q_text), r=decorate_atom_text(r_text))
        val = implies(p_val, (q_val or r_val))
    else:
        # 直接事实或比较
        t_text, t_val = (make_numeric_atom() if random.random() < 0.6 else make_fact_atom())
        text_tpl = random.choice([
            "D. {t}。", "D. 显然 {t} 成立。", "D. 可以判断 {t}。"
        ])
        text = text_tpl.format(t=decorate_atom_text(t_text))
        val = bool(t_val)

    # 随机加入“非(非(...))”的文本变形（不改变逻辑）
    if random.random() < 0.3:
        if text.startswith("D. "):
            inner = text[len("D. "):].rstrip("。")
            text = "D. 非非（" + inner + "）。"
        # val 不变
    text = clean_text(text)
    return text, val

# ----------------- 主函数（生成并保证 Mode 1 约束） -----------------
def function_1():
    """
    返回缓存字典，包含 A_text/B_text/C_text/D_text 与对应真值、答案列表与答案字符串。
    Mode 1（考试模式）约束：至少 1 真且不是全部为真（0 < true_count < 4）。
    """
    global _cache
    _cache = None
    
    # 为避免极端情况，尝试多次生成直到满足 Mode 1 要求或达到最大尝试次数
    max_attempts = 40
    for attempt in range(max_attempts):
        A_text, A_val = build_A()
        B_text, B_val = build_B()
        C_text, C_val = build_C()
        D_text, D_val = build_D()

        bmap = {'A': bool(A_val), 'B': bool(B_val), 'C': bool(C_val), 'D': bool(D_val)}
        true_count = sum(1 for v in bmap.values() if v)

        # Mode 1: 1 <= true_count <= 3
        if 1 <= true_count <= 3:
            ans_list = ans_from_bool_map(bmap)
            _cache = {
                'A_text': A_text, 'B_text': B_text, 'C_text': C_text, 'D_text': D_text,
                'A_val': bmap['A'], 'B_val': bmap['B'], 'C_val': bmap['C'], 'D_val': bmap['D'],
                'ans_list': ans_list, 'ans_str': ','.join(ans_list)
            }
            return _cache

        # 若不满足 Mode1，则尝试微调：优先调整 B 或 C 的内部事实，使其翻转
        # 这样通常能引导满足 1..3 的范围
        # 注意：仅在前若干尝试内做微调，否则直接重试新生成
        if attempt < 8:
            # 选择一个可以修改的选项随机改写（只修改文本与布尔值，但保持自然性）
            choice = random.choice(['B','C','A','D'])
            if choice == 'B':
                if B_val:
                    # make B false by inserting an obvious false conjunct
                    bad_fact = random.choice(facts_false)
                    B_text = B_text.rstrip("。") + f" 且（{bad_fact}）。"
                    B_val = False
                else:
                    # make B true by inserting a true disjunct
                    good_fact = random.choice(facts_true)
                    B_text = B_text.rstrip("。") + f" 或（{good_fact}）。"
                    B_val = True
            elif choice == 'C':
                if C_val:
                    # force false by appending an always-false clause "且 (1 等于 0)"
                    C_text = C_text.rstrip("。") + " 且 (1 等于 0)。"
                    C_val = False
                else:
                    # force true by appending "或 (1 等于 1)"
                    C_text = C_text.rstrip("。") + " 或 (1 等于 1)。"
                    C_val = True
            elif choice == 'A':
                if A_val:
                    A_text = A_text.rstrip("。") + " 且 (1 等于 0)。"
                    A_val = False
                else:
                    A_text = A_text.rstrip("。") + " 或（三角形内角和为180度）。"
                    A_val = True
            else:  # D
                if D_val:
                    D_text = D_text.rstrip("。") + " 且 (1 等于 0)。"
                    D_val = False
                else:
                    D_text = D_text.rstrip("。") + " 或（水在标准大气压下100℃沸腾）。"
                    D_val = True

            # 清理文本
            A_text = clean_text(A_text)
            B_text = clean_text(B_text)
            C_text = clean_text(C_text)
            D_text = clean_text(D_text)

            bmap = {'A': bool(A_val), 'B': bool(B_val), 'C': bool(C_val), 'D': bool(D_val)}
            true_count = sum(1 for v in bmap.values() if v)
            if 1 <= true_count <= 3:
                ans_list = ans_from_bool_map(bmap)
                _cache = {
                    'A_text': A_text, 'B_text': B_text, 'C_text': C_text, 'D_text': D_text,
                    'A_val': bmap['A'], 'B_val': bmap['B'], 'C_val': bmap['C'], 'D_val': bmap['D'],
                    'ans_list': ans_list, 'ans_str': ','.join(ans_list)
                }
                return _cache
            # 若仍不满足则进入下一次完整重试

    # 若达到这里，说明多次尝试后仍没满足 Mode1（极小概率）
    # 采取兜底策略：确保至少一个为真且不全真
    try:
        # 保证有真：如果全部假，则把 D 强制为真（通过加入已知真事实）
        if sum([A_val, B_val, C_val, D_val]) == 0:
            D_text = "D. 水在标准大气压下100℃沸腾。"
            D_val = True
        # 如果全部真则把 B 设为假
        if sum([A_val, B_val, C_val, D_val]) == 4:
            B_text = B_text.rstrip("。") + " 且 (1 等于 0)。"
            B_val = False
    except Exception:
        # 极端兜底：设置 D 真，B 假
        D_text = "D. 水在标准大气压下100℃沸腾。"
        D_val = True
        B_text = "B. (1 等于 0)。"
        B_val = False

    # 最终清理文本
    A_text = clean_text(A_text)
    B_text = clean_text(B_text)
    C_text = clean_text(C_text)
    D_text = clean_text(D_text)

    bmap = {'A': bool(A_val), 'B': bool(B_val), 'C': bool(C_val), 'D': bool(D_val)}
    ans_list = ans_from_bool_map(bmap)
    _cache = {
        'A_text': A_text, 'B_text': B_text, 'C_text': C_text, 'D_text': D_text,
        'A_val': bmap['A'], 'B_val': bmap['B'], 'C_val': bmap['C'], 'D_val': bmap['D'],
        'ans_list': ans_list, 'ans_str': ','.join(ans_list)
    }
    return _cache

def function_2(cache_or_none=None):
    """
    将 function_1 生成的缓存中的答案列表格式化为逗号分隔字符串。
    若传入 cache_or_none 为 dict，则使用该 dict（便于测试）。
    """
    data = cache_or_none if isinstance(cache_or_none, dict) else function_1()
    return data.get('ans_str', '')

# --- 如果你希望进行本地快速自检，可以解除下面注释并运行 ---
if __name__ == "__main__":
    for i in range(3):
        c = function_1()
        print("A:", c['A_text'])
        print("B:", c['B_text'])
        print("C:", c['C_text'])
        print("D:", c['D_text'])
        print("答案列表:", c['ans_list'])
        print("答案字符串:", function_2(c))
        print("-----")
