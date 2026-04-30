# logic_7_15.py
# 自定义运算函数文件：用于直接计算题目答案、生成谓词配置与渲染文本（线性版，强化非平凡性与跨组耦合校验）

from typing import List, Dict, Tuple
import random

# ----------------------------
# 基础工具
# ----------------------------

def _exp_e(k: int, t: int, x: int) -> int:
    # 线性表达：e = k*x + t
    return k * x + t

def _combine_bools(bools: List[bool], comb_mode: str, m_needed: int) -> bool:
    """
    将若干布尔值按组合模式聚合：
    - AND: 全部 True
    - OR: 至少一个 True
    - XOR: 恰好一个 True
    - ATLeast_M: 至少 m_needed 个 True（m裁剪到[1, len(bools)]）
    """
    tcount = sum(1 for b in bools if b)
    if comb_mode == 'AND':
        return tcount == len(bools)
    elif comb_mode == 'OR':
        return tcount >= 1
    elif comb_mode == 'XOR':
        return tcount == 1
    elif comb_mode == 'ATLEAST_M':
        m = max(1, min(int(m_needed), len(bools)))
        return tcount >= m
    return False

def select_random_subset(pool: List[str], count: int) -> List[str]:
    """
    从 pool 中无重复地选择 count 个元素。
    若 count 超过 pool 长度，返回打乱后的 pool。
    """
    if count >= len(pool):
        cp = pool[:]
        random.shuffle(cp)
        return cp
    return random.sample(pool, count)

def choose_comb_mode() -> str:
    """
    随机选择组合模式：AND, OR, XOR, ATLEAST_M
    """
    return random.choice(['AND', 'OR', 'XOR', 'ATLEAST_M'])

def combiner_text(comb_mode: str, m_needed: int, count: int) -> str:
    """
    中文连接词或组合说明：
    - AND: 且
    - OR: 或
    - XOR: 异或恰好一个成立
    - ATLEAST_M: 至少 m 个成立（m裁剪到[1, count]）
    """
    if comb_mode == 'AND':
        return '且'
    elif comb_mode == 'OR':
        return '或'
    elif comb_mode == 'XOR':
        return '异或恰好一个成立'
    elif comb_mode == 'ATLEAST_M':
        m = max(1, min(int(m_needed), int(count)))
        return f'至少{m}个成立'
    return '且'

def quantifier_text(for_all: bool) -> str:
    """
    渲染量词文本：为了与验证一致，存在量词限定为正整数见证。
    """
    return '对于所有x' if for_all else '存在正整数x'

# ----------------------------
# 两组谓词与关系模式（线性版）
# ----------------------------

def choose_relation_mode() -> str:
    """
    随机选择关系模式（剔除IMPLIES避免真空成立）：
    - IFF: 两组等价
    - AND_NOT: 第一组成立且第二组不成立
    - XOR_REL: 两组恰好一个成立
    """
    return random.choice(['IFF', 'AND_NOT', 'XOR_REL'])

def relation_text(relation_mode: str) -> str:
    if relation_mode == 'IMPLIES':
        return '若第一组成立则第二组也成立'
    elif relation_mode == 'IFF':
        return '两组等价同时成立或同时不成立'
    elif relation_mode == 'AND_NOT':
        return '第一组成立且第二组不成立'
    elif relation_mode == 'XOR_REL':
        return '两组恰好一个成立'
    return '若第一组成立则第二组也成立'

def _eval_pred_ext(cfg: Dict,
                   k1: int, t1: int,
                   k2: int, t2: int,
                   x: int, y: int) -> bool:
    """
    线性版谓词评估：
    支持类型前缀 1 组：EVEN_EXP1, MOD_EXP1_EQ, MOD_H1_EQ, DIV_EXP1_BY_M, DIV_H1_BY_M, LAST_DIGIT_EXP1_EQ
    支持类型前缀 2 组：EVEN_EXP2, MOD_EXP2_EQ, MOD_H2_EQ, DIV_EXP2_BY_M, DIV_H2_BY_M, LAST_DIGIT_EXP2_EQ
    支持跨组比较类型：
      - COMPARE_E1_E2_MOD: e1 % d == e2 % d
      - E1_MINUS_E2_AT_LEAST: (e1 - e2) >= R
    """
    e1 = _exp_e(k1, t1, x)
    e2 = _exp_e(k2, t2, y)
    ptype = cfg.get('type')

    # 第一组：作用在 e1
    if ptype == 'EVEN_EXP1':
        return (e1 % 2) == 0
    elif ptype == 'MOD_EXP1_EQ':
        d = int(cfg['d']); r = int(cfg['r']) % d
        return (e1 % d) == r
    elif ptype == 'MOD_H1_EQ':
        d = int(cfg['d']); r = int(cfg['r']) % d; c = int(cfg['c'])
        return ((e1 + c) % d) == r
    elif ptype == 'DIV_EXP1_BY_M':
        m = int(cfg['m'])
        return (e1 % m) == 0
    elif ptype == 'DIV_H1_BY_M':
        m = int(cfg['m']); c = int(cfg['c'])
        return ((e1 + c) % m) == 0
    elif ptype == 'LAST_DIGIT_EXP1_EQ':
        b = int(cfg['b']) % 10
        return (e1 % 10) == b

    # 第二组：作用在 e2
    elif ptype == 'EVEN_EXP2':
        return (e2 % 2) == 0
    elif ptype == 'MOD_EXP2_EQ':
        d = int(cfg['d']); r = int(cfg['r']) % d
        return (e2 % d) == r
    elif ptype == 'MOD_H2_EQ':
        d = int(cfg['d']); r = int(cfg['r']) % d; c = int(cfg['c'])
        return ((e2 + c) % d) == r
    elif ptype == 'DIV_EXP2_BY_M':
        m = int(cfg['m'])
        return (e2 % m) == 0
    elif ptype == 'DIV_H2_BY_M':
        m = int(cfg['m']); c = int(cfg['c'])
        return ((e2 + c) % m) == 0
    elif ptype == 'LAST_DIGIT_EXP2_EQ':
        b = int(cfg['b']) % 10
        return (e2 % 10) == b

    # 跨组比较
    elif ptype == 'COMPARE_E1_E2_MOD':
        d = int(cfg['d'])
        return (e1 % d) == (e2 % d)
    elif ptype == 'E1_MINUS_E2_AT_LEAST':
        R = int(cfg['R'])
        return (e1 - e2) >= R

    # 安全兜底
    return False

def build_predicates_extended(k1: int, t1: int,
                              alpha: int, beta: int,
                              k2: int, t2: int,
                              n_max: int,
                              types1: List[str],
                              types2: List[str]) -> Tuple[List[Dict], List[Dict], List[str], List[str], str]:
    """
    构造两组谓词的配置与中文描述，以及索引变换说明文本（线性版）。
    返回：(configs1, configs2, texts1, texts2, transform_text)
    注意：文本命名统一使用 E1x E2y H1x H2y
    """
    configs1: List[Dict] = []
    configs2: List[Dict] = []
    texts1: List[str] = []
    texts2: List[str] = []

    # 第一组
    for idx, ptype in enumerate(types1, start=1):
        name = f'P{idx}'
        if ptype == 'EVEN_EXP1':
            cfg = {'name': name, 'type': ptype}
            txt = f'谓词{name} 定义为 E1x 为偶数'
        elif ptype == 'MOD_EXP1_EQ':
            d = random.randint(2, 12); r = random.randint(0, d - 1)
            cfg = {'name': name, 'type': ptype, 'd': d, 'r': r}
            txt = f'谓词{name} 定义为 E1x 在模{d}下同余{r}'
        elif ptype == 'MOD_H1_EQ':
            d = random.randint(2, 12); r = random.randint(0, d - 1); c = random.randint(-9, 9)
            cfg = {'name': name, 'type': ptype, 'd': d, 'r': r, 'c': c}
            txt = f'谓词{name} 定义为 H1x 在模{d}下同余{r} 其中 H1x 等于 E1x 加常数{c}'
        elif ptype == 'DIV_EXP1_BY_M':
            m = random.randint(2, 12)
            cfg = {'name': name, 'type': ptype, 'm': m}
            txt = f'谓词{name} 定义为 E1x 可被{m}整除'
        elif ptype == 'DIV_H1_BY_M':
            m = random.randint(2, 12); c = random.randint(-9, 9)
            cfg = {'name': name, 'type': ptype, 'm': m, 'c': c}
            txt = f'谓词{name} 定义为 H1x 可被{m}整除 其中 H1x 等于 E1x 加常数{c}'
        elif ptype == 'LAST_DIGIT_EXP1_EQ':
            b = random.randint(0, 9)
            cfg = {'name': name, 'type': ptype, 'b': b}
            txt = f'谓词{name} 定义为 E1x 的十进制末位等于{b}'
        else:
            cfg = {'name': name, 'type': 'EVEN_EXP1'}
            txt = f'谓词{name} 定义为 E1x 为偶数'
        configs1.append(cfg)
        texts1.append(txt)

    # 第二组
    for jdx, ptype in enumerate(types2, start=1):
        name = f'Q{jdx}'
        if ptype == 'EVEN_EXP2':
            cfg = {'name': name, 'type': ptype}
            txt = f'谓词{name} 定义为 E2y 为偶数'
        elif ptype == 'MOD_EXP2_EQ':
            d = random.randint(2, 12); r = random.randint(0, d - 1)
            cfg = {'name': name, 'type': ptype, 'd': d, 'r': r}
            txt = f'谓词{name} 定义为 E2y 在模{d}下同余{r}'
        elif ptype == 'MOD_H2_EQ':
            d = random.randint(2, 12); r = random.randint(0, d - 1); c = random.randint(-9, 9)
            cfg = {'name': name, 'type': ptype, 'd': d, 'r': r, 'c': c}
            txt = f'谓词{name} 定义为 H2y 在模{d}下同余{r} 其中 H2y 等于 E2y 加常数{c}'
        elif ptype == 'DIV_EXP2_BY_M':
            m = random.randint(2, 12)
            cfg = {'name': name, 'type': ptype, 'm': m}
            txt = f'谓词{name} 定义为 E2y 可被{m}整除'
        elif ptype == 'DIV_H2_BY_M':
            m = random.randint(2, 12); c = random.randint(-9, 9)
            cfg = {'name': name, 'type': ptype, 'm': m, 'c': c}
            txt = f'谓词{name} 定义为 H2y 可被{m}整除 其中 H2y 等于 E2y 加常数{c}'
        elif ptype == 'LAST_DIGIT_EXP2_EQ':
            b = random.randint(0, 9)
            cfg = {'name': name, 'type': ptype, 'b': b}
            txt = f'谓词{name} 定义为 E2y 的十进制末位等于{b}'
        elif ptype == 'COMPARE_E1_E2_MOD':
            d = random.randint(2, 12)
            cfg = {'name': name, 'type': ptype, 'd': d}
            txt = f'谓词{name} 定义为 比较 E1x 与 E2y 在模{d}下的同余是否相等'
        elif ptype == 'E1_MINUS_E2_AT_LEAST':
            R = random.randint(-6, 6)
            cfg = {'name': name, 'type': ptype, 'R': R}
            txt = f'谓词{name} 定义为 线性项 E1x 减 E2y 不小于{R} 其中 E1x 等于 {k1}乘x加{t1} E2y 等于 {k2}乘y加{t2}'
        else:
            cfg = {'name': name, 'type': 'EVEN_EXP2'}
            txt = f'谓词{name} 定义为 E2y 为偶数'
        configs2.append(cfg)
        texts2.append(txt)

    transform_text = f'索引变换定义为 y 等于 {alpha}乘x加{beta} 在模 {n_max}加一 后取余 因此y总落在0到{n_max}之间'
    return configs1, configs2, texts1, texts2, transform_text

def render_formula_text_mux(types1: List[str], types2: List[str],
                            comb1: str, m1: int,
                            comb2: str, m2: int,
                            relation_mode: str) -> str:
    """
    渲染两组与关系模式的中文公式文本：
    - 组一名为 P1..Pk
    - 组二名为 Q1..Qr
    - 对AND/OR用自然连接拼接；对XOR/ATLEAST_M用整体式短语“在 … 中恰好一个成立 或 至少m个成立”
    """
    k = len(types1)
    r = len(types2)
    names1 = [f'P{i+1}' for i in range(k)]
    names2 = [f'Q{j+1}' for j in range(r)]

    def part(names: List[str], cm: str, m: int) -> str:
        if cm == 'AND':
            return ' 且 '.join(names)
        if cm == 'OR':
            return ' 或 '.join(names)
        if cm == 'XOR':
            return '在 ' + '、'.join(names) + ' 中恰好一个成立'
        if cm == 'ATLEAST_M':
            mm = max(1, min(int(m), len(names)))
            return '在 ' + '、'.join(names) + f' 中至少{mm}个成立'
        return ' 且 '.join(names)

    p1 = part(names1, comb1, m1)
    p2 = part(names2, comb2, m2)
    rel = relation_text(relation_mode)
    return f'两组中的 {p1} 通过 {rel} 与 {p2} 联结'

def compute_truth_and_witness_mux(n_max: int, for_all: bool,
                                  group1_configs: List[Dict],
                                  group2_configs: List[Dict],
                                  comb1_mode: str, m1_needed: int,
                                  comb2_mode: str, m2_needed: int,
                                  relation_mode: str,
                                  k1: int, t1: int,
                                  alpha: int, beta: int,
                                  k2: int, t2: int) -> List:
    """
    复合结构计算（线性版）：
    对每个 x 计算 y = (alpha*x + beta) % (n_max + 1)，得到 e1 与 e2，评估两组并经关系模式联结。
    返回 [truth, witness]，见证遵循最小性规则。
    - 存在量词分支：搜索 x ∈ [1, n_max]，保证见证为正整数，避免显见解 x=0。
    """
    def relate(b1: bool, b2: bool) -> bool:
        if relation_mode == 'IMPLIES':
            return (not b1) or b2
        elif relation_mode == 'IFF':
            return b1 == b2
        elif relation_mode == 'AND_NOT':
            return b1 and (not b2)
        elif relation_mode == 'XOR_REL':
            return (b1 and (not b2)) or ((not b1) and b2)
        return (not b1) or b2

    if n_max < 0:
        return [True, -1] if for_all else [False, -1]

    if for_all:
        for x in range(n_max + 1):
            y = (alpha * x + beta) % (n_max + 1)
            vals1 = [_eval_pred_ext(cfg, k1, t1, k2, t2, x, y) for cfg in group1_configs]
            vals2 = [_eval_pred_ext(cfg, k1, t1, k2, t2, x, y) for cfg in group2_configs]
            b1 = _combine_bools(vals1, comb1_mode, m1_needed)
            b2 = _combine_bools(vals2, comb2_mode, m2_needed)
            if not relate(b1, b2):
                return [False, x]
        return [True, -1]
    else:
        # 见证限定为正整数：x 从 1 到 n_max
        for x in range(1, n_max + 1):
            y = (alpha * x + beta) % (n_max + 1)
            vals1 = [_eval_pred_ext(cfg, k1, t1, k2, t2, x, y) for cfg in group1_configs]
            vals2 = [_eval_pred_ext(cfg, k1, t1, k2, t2, x, y) for cfg in group2_configs]
            b1 = _combine_bools(vals1, comb1_mode, m1_needed)
            b2 = _combine_bools(vals2, comb2_mode, m2_needed)
            if relate(b1, b2):
                return [True, x]
        return [False, -1]

def validate_truth_and_witness_mux(n_max: int, for_all: bool,
                                   group1_configs: List[Dict],
                                   group2_configs: List[Dict],
                                   comb1_mode: str, m1_needed: int,
                                   comb2_mode: str, m2_needed: int,
                                   relation_mode: str,
                                   k1: int, t1: int,
                                   alpha: int, beta: int,
                                   k2: int, t2: int,
                                   ans: List) -> bool:
    """
    复合结构校验器（线性版）：
    - 类型与长度检查
    - 与重算一致
    - 见证边界与严格最小性检查
    - 非平凡性与跨组耦合检查（提升推理深度，避免显见线索）
    """
    # 基本类型校验
    if not (isinstance(ans, list) and len(ans) == 2 and isinstance(ans[0], bool) and isinstance(ans[1], int)):
        return False

    # 仅保留存在量词的题目
    if for_all:
        return False
    # 控制域大小，保障人类可做
    if n_max > 18:
        return False
    # 保证至少各两条谓词，避免过于简单
    if len(group1_configs) < 2 or len(group2_configs) < 2:
        return False
    # 防御性：剔除IMPLIES，避免真空成立
    if relation_mode == 'IMPLIES':
        return False

    # 计算 b1/b2 在域上的取值分布（x从1到n_max）
    b1_list: List[bool] = []
    b2_list: List[bool] = []
    for x in range(1, n_max + 1):
        y = (alpha * x + beta) % (n_max + 1)
        vals1 = [_eval_pred_ext(cfg, k1, t1, k2, t2, x, y) for cfg in group1_configs]
        vals2 = [_eval_pred_ext(cfg, k1, t1, k2, t2, x, y) for cfg in group2_configs]
        b1_list.append(_combine_bools(vals1, comb1_mode, m1_needed))
        b2_list.append(_combine_bools(vals2, comb2_mode, m2_needed))

    # 跨组耦合：第二组至少含一个跨组谓词
    def _is_cross(cfg: Dict) -> bool:
        return cfg.get('type') in ('COMPARE_E1_E2_MOD', 'E1_MINUS_E2_AT_LEAST')
    if not any(_is_cross(cfg) for cfg in group2_configs):
        return False

    # 非平凡性检查（按关系模式定制）
    if relation_mode == 'IFF':
        # b1与b2在域内均需出现过True和False（至少各一次）
        if not (any(b1_list) and not all(b1_list)):
            return False
        if not (any(b2_list) and not all(b2_list)):
            return False
    elif relation_mode == 'AND_NOT':
        # 存在x使 b1为真且b2为假
        if not any(b1 and (not b2) for b1, b2 in zip(b1_list, b2_list)):
            return False
    elif relation_mode == 'XOR_REL':
        # 存在x使 b1 != b2
        if not any(b1 != b2 for b1, b2 in zip(b1_list, b2_list)):
            return False

    # 一致性重算
    recomputed = compute_truth_and_witness_mux(
        n_max, for_all,
        group1_configs, group2_configs,
        comb1_mode, m1_needed,
        comb2_mode, m2_needed,
        relation_mode,
        k1, t1, alpha, beta, k2, t2
    )
    if ans != recomputed:
        return False

    truth, witness = ans[0], ans[1]

    def relate(b1: bool, b2: bool) -> bool:
        if relation_mode == 'IMPLIES':
            return (not b1) or b2
        elif relation_mode == 'IFF':
            return b1 == b2
        elif relation_mode == 'AND_NOT':
            return b1 and (not b2)
        elif relation_mode == 'XOR_REL':
            return (b1 and (not b2)) or ((not b1) and b2)
        return (not b1) or b2

    # 去显见：存在为真时见证必须>0
    if truth and witness == 0:
        return False

    # 存在量词分支
    if not truth:
        # 存在为假：应为-1
        if witness != -1:
            return False
    else:
        # 存在为真：见证在域内正整数
        if witness < 1 or witness > n_max:
            return False
        y = (alpha * witness + beta) % (n_max + 1)
        vals1 = [_eval_pred_ext(cfg, k1, t1, k2, t2, witness, y) for cfg in group1_configs]
        vals2 = [_eval_pred_ext(cfg, k1, t1, k2, t2, witness, y) for cfg in group2_configs]
        b1 = _combine_bools(vals1, comb1_mode, m1_needed)
        b2 = _combine_bools(vals2, comb2_mode, m2_needed)
        if not relate(b1, b2):
            return False
        # 严格最小性：不存在更小的满足者（正整数范围）
        for x in range(1, witness):
            yy = (alpha * x + beta) % (n_max + 1)
            v1 = [_eval_pred_ext(cfg, k1, t1, k2, t2, x, yy) for cfg in group1_configs]
            v2 = [_eval_pred_ext(cfg, k1, t1, k2, t2, x, yy) for cfg in group2_configs]
            bb1 = _combine_bools(v1, comb1_mode, m1_needed)
            bb2 = _combine_bools(v2, comb2_mode, m2_needed)
            if relate(bb1, bb2):
                return False
    return True

# ----------------------------
# 新增：确保第二组含跨组谓词的选择器
# ----------------------------
def select_subset_with_cross(pool: List[str], count: int) -> List[str]:
    """
    从pool选择count个元素，保证至少包含一个跨组谓词：
    跨组谓词集合 = {'COMPARE_E1_E2_MOD', 'E1_MINUS_E2_AT_LEAST'}
    若count==1则强制选择跨组谓词之一；若pool中跨组谓词不足则回退为pool随机取样。
    """
    cross = {'COMPARE_E1_E2_MOD', 'E1_MINUS_E2_AT_LEAST'}
    cross_elems = [p for p in pool if p in cross]
    non_cross = [p for p in pool if p not in cross]
    if not cross_elems:
        # 无跨组元素，退化为普通随机抽样
        return select_random_subset(pool, count)
    if count <= 1:
        return [random.choice(cross_elems)]
    # 保证至少一个跨组元素
    res = [random.choice(cross_elems)]
    remaining = count - 1
    pool_remain = non_cross[:] + [p for p in cross_elems if p != res[0]]
    random.shuffle(pool_remain)
    if remaining >= len(pool_remain):
        res.extend(pool_remain)
    else:
        res.extend(pool_remain[:remaining])
    random.shuffle(res)
    return res

# ----------------------------
# 新增：智能选择组合与关系模式，提升通过校验概率
# ----------------------------
def suggest_modes_and_relation(n_max: int, for_all: bool,
                               group1_configs: List[Dict],
                               group2_configs: List[Dict],
                               k1: int, t1: int,
                               alpha: int, beta: int,
                               k2: int, t2: int) -> Tuple[str, int, str, int, str]:
    """
    根据当前两组谓词与参数，尝试选择( comb1_mode, m1, comb2_mode, m2, relation_mode )，
    满足校验器的“非平凡性”要求，且尽量保证存在见证（返回由compute_truth为True的配置）。
    失败时回退到(OR,1, OR,1, XOR_REL)。
    """
    comb_modes = ['AND', 'OR', 'XOR', 'ATLEAST_M']
    rel_modes = ['IFF', 'AND_NOT', 'XOR_REL']

    def eval_lists(c1: str, m1: int, c2: str, m2: int) -> Tuple[List[bool], List[bool]]:
        b1_list, b2_list = [], []
        for x in range(1, n_max + 1):
            y = (alpha * x + beta) % (n_max + 1)
            vals1 = [_eval_pred_ext(cfg, k1, t1, k2, t2, x, y) for cfg in group1_configs]
            vals2 = [_eval_pred_ext(cfg, k1, t1, k2, t2, x, y) for cfg in group2_configs]
            b1_list.append(_combine_bools(vals1, c1, m1))
            b2_list.append(_combine_bools(vals2, c2, m2))
        return b1_list, b2_list

    def nontrivial_ok(b1_list: List[bool], b2_list: List[bool], rel: str) -> bool:
        if rel == 'IFF':
            return (any(b1_list) and not all(b1_list)) and (any(b2_list) and not all(b2_list))
        if rel == 'AND_NOT':
            return any(b1 and (not b2) for b1, b2 in zip(b1_list, b2_list))
        if rel == 'XOR_REL':
            return any(b1 != b2 for b1, b2 in zip(b1_list, b2_list))
        return False

    def relate(b1: bool, b2: bool, rel: str) -> bool:
        if rel == 'IFF':
            return b1 == b2
        if rel == 'AND_NOT':
            return b1 and (not b2)
        if rel == 'XOR_REL':
            return (b1 and (not b2)) or ((not b1) and b2)
        return False

    tries = 300
    g1_len = max(1, len(group1_configs))
    g2_len = max(1, len(group2_configs))

    for _ in range(tries):
        c1 = random.choice(comb_modes)
        c2 = random.choice(comb_modes)
        m1 = random.randint(1, g1_len)
        m2 = random.randint(1, g2_len)
        rel = random.choice(rel_modes)

        b1_list, b2_list = eval_lists(c1, m1, c2, m2)
        if not nontrivial_ok(b1_list, b2_list, rel):
            continue

        # 尽量保证存在见证：检查是否存在x使关系为真
        exists_witness = any(relate(b1, b2, rel) for b1, b2 in zip(b1_list, b2_list))
        if not exists_witness:
            continue

        # 命中可用配置
        return c1, m1, c2, m2, rel

    # 回退配置：常见可满足非平凡且存在见证的模式
    return 'OR', 1, 'OR', 1, 'XOR_REL'

# ----------------------------
# 文件结尾
# ----------------------------