# logic_18_19.py
import random

# -----------------------------
# Generation helpers
# -----------------------------
def gen_methods():
    pool = ['甲法', '乙法', '丙法', '丁法', '戊法', '己法', '庚法', '辛法', '壬法', '癸法']
    return random.sample(pool, 2)

def gen_core_attrs():
    pool = ['设备指纹', '行为异常检测', '速度规则', '地理位置一致性', '多因子鉴权', 'IP信誉']
    return random.sample(pool, 3)

def pick_outcome_label():
    pool = ['减少争议交易', '降低拒付率', '降低欺诈率']
    return random.choice(pool)

def pick_compensator(core_attrs, outcome_attr):
    pool = ['商户黑白名单', '跨商户图谱', '机器学习模型', '人工审核优化', '账户画像', '风控规则编排']
    candidates = [x for x in pool if x not in core_attrs and x != outcome_attr]
    return random.choice(candidates)

def assemble_attr(c1, c2, c3, comp_attr, outcome_attr):
    # 固定五项，保证约束覆盖完全，避免未约束自由度导致多解
    return [c1, c2, c3, comp_attr, outcome_attr]

def choose_b_lack_count(assumption_strength):
    # 为确保q2可由题面规则唯一推出，固定为二缺
    return 2

def choose_b_missing(core_attrs, b_lack_count):
    # b_lack_count恒为2
    return random.sample(core_attrs, 2)

def compute_b_present_core(core_attrs, b_missing_core):
    # 返回未缺失的那一项核心能力名（恒存在）
    remaining = [x for x in core_attrs if x not in b_missing_core]
    return remaining[0] if remaining else core_attrs[0]

def choose_bool():
    return random.choice([True, False])

def choose_b_has_comp(b_lack_count):
    # 为保证q2结论唯一：二缺且初始不具备增强项
    return False

def gen_rule_set(b_lack_count):
    """
    生成规则集合（面向二缺场景）：
    - 始终包含R_EXCLUSIVE（互斥）
    - 始终包含R_TWO_EQ_COMP（二缺下outcome当且仅当comp）
    - 随机加入1个可选规则以增强变化但不影响q2唯一性：
      可选规则池：R_ONE_PLUS_COMP_IMPLIES、R_TWO_PLUS_COMP_IMPLIES、R_COMP_ALONE_INVALID
    """
    base = ['R_EXCLUSIVE', 'R_TWO_EQ_COMP']
    optional_pool = ['R_ONE_PLUS_COMP_IMPLIES', 'R_TWO_PLUS_COMP_IMPLIES', 'R_COMP_ALONE_INVALID']
    base += random.sample(optional_pool, k=1)
    return base

def list_len(x):
    return len(x)

# -----------------------------
# Text helpers
# -----------------------------
def rule_desc_text(rule_id, c1, c2, c3, comp_attr, outcome_attr):
    if rule_id == 'R_NONE':
        return f'规则 若同时缺少{c1}、{c2}与{c3}则不具备{outcome_attr}\n'
    if rule_id == 'R_TWO_EQ_COMP':
        return f'规则 若恰好缺失两项核心能力则是否具备{outcome_attr}当且仅当具备{comp_attr}\n'
    if rule_id == 'R_ONE_PLUS_COMP_IMPLIES':
        return f'规则 若仅具备一项核心能力且具备{comp_attr}则具备{outcome_attr}\n'
    if rule_id == 'R_TWO_PLUS_COMP_IMPLIES':
        return f'规则 若恰好具备两项核心能力且具备{comp_attr}则具备{outcome_attr}\n'
    if rule_id == 'R_COMP_ALONE_INVALID':
        return f'规则 在完全无核心能力时单独具备{comp_attr}也无法触发{outcome_attr}\n'
    if rule_id == 'R_EXCLUSIVE':
        return f'规则 两种方法中恰有一种具备{outcome_attr}\n'
    return '规则 未知规则\n'

def join_text(items):
    # 用中文顿号连接
    return '、'.join(items)

def bool_to_has_text(flag):
    return '具备' if flag else '不具备'

# -----------------------------
# Answer helpers
# -----------------------------
def answer_q1_bool(a_outcome, b_outcome):
    # 题库逻辑保证不会出现两者相同的情况
    return 'A' if (a_outcome and (not b_outcome)) else 'B'

def answer_q2_bool(b_lack_count, b_has_comp):
    # 二缺且不具备增强项时，添加增强项即可立即触发目标属性 => A
    # 其他分支在当前生成逻辑中不会出现
    if b_lack_count == 2 and (not b_has_comp):
        return 'A'
    return 'B'