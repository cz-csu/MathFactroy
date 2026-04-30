# logic_11_6.py
import random
from typing import List, Dict, Any

# -----------------------------
# 抽样与描述生成
# -----------------------------
def pick_two_distinct_letters(pool: List[str] = None) -> List[str]:
    """
    从给定字母池中随机抽取两个不同的命题字母。
    """
    if pool is None:
        pool = ['p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z']
    return random.sample(pool, 2)

def pick_third_distinct_letter(exclude: List[str], pool: List[str] = None) -> str:
    """
    在给定字母池中抽取一个不在 exclude 的字母作为第三命题字母。
    """
    if pool is None:
        pool = ['p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z']
    candidates = [c for c in pool if c not in exclude]
    return random.choice(candidates)

def pick_two_distinct_actions() -> List[str]:
    """
    从气候政策动作库中随机抽取两个不同的动作短语，返回 [动作1, 动作2]。
    """
    actions = [
        '排放限制', '经济结构调整', '能源结构优化', '碳税征收', '绿色金融扶持', '淘汰高耗能产能',
        '推广清洁交通', '提高能效标准', '发展可再生能源', '建立碳交易', '严控煤电扩张', '出台环保绩效考核',
        '提高绿色研发投入', '建设智能电网', '推进低碳城市试点', '优化工业流程', '推进建筑节能改造'
    ]
    return random.sample(actions, 2)

def pick_third_distinct_action(exclude_actions: List[str]) -> str:
    """
    在动作库中抽取一个不在 exclude_actions 的动作短语作为第三动作。
    """
    actions = [
        '排放限制', '经济结构调整', '能源结构优化', '碳税征收', '绿色金融扶持', '淘汰高耗能产能',
        '推广清洁交通', '提高能效标准', '发展可再生能源', '建立碳交易', '严控煤电扩张', '出台环保绩效考核',
        '提高绿色研发投入', '建设智能电网', '推进低碳城市试点', '优化工业流程', '推进建筑节能改造'
    ]
    candidates = [a for a in actions if a not in exclude_actions]
    return random.choice(candidates)

def randomize_relation_label_map() -> Dict[str, str]:
    """
    随机生成 A B C D 与关系类型的映射。
    关系类型四类：矛盾、反对、下反对、蕴含。
    """
    letters = ['A', 'B', 'C', 'D']
    types = ['矛盾', '反对', '下反对', '蕴含']
    random.shuffle(types)
    return {letters[i]: types[i] for i in range(4)}

def mapping_text_from_map(m: Dict[str, str]) -> str:
    """
    将映射字典转为题面说明文本：A表示X B表示Y C表示Z D表示W。
    """
    parts = [f"{k}表示{m[k]}" for k in ['A', 'B', 'C', 'D']]
    return ' '.join(parts)

# -----------------------------
# 模式选择与自然语言描述
# -----------------------------
def choose_q1_pattern(level: int) -> str:
    """
    根据难度选择q1的模态蕴涵式模式：
    - level=1: basic
    - level=2: 在 basic、neg_p、nested_q 中随机
    - level=3: 在 basic、neg_p、nested_q、contrap_q、unless_p、bicond 中随机
    返回模式名：
    basic / neg_p / nested_q / contrap_q / unless_p / bicond
    """
    if level <= 1:
        return 'basic'
    elif level == 2:
        return random.choice(['basic', 'neg_p', 'nested_q'])
    else:
        return random.choice(['basic', 'neg_p', 'nested_q', 'contrap_q', 'unless_p', 'bicond'])

def build_natural_implication_text(p_meaning: str, q_meaning: str, pattern: str) -> str:
    """
    生成与pattern一致的自然语言命题描述，用于问题1的翻译任务。
    - basic: 必然地 若实施p则会实现q
    - neg_p: 必然地 若不实施p则也会实现q
    - nested_q: 必然地 若实施p则必然实现q
    - contrap_q: 必然地 若不实现q则不实施p
    - unless_p: 必然地 除非实施p否则不会实现q
    - bicond: 必然地 p与q互相蕴含
    """
    if pattern == 'basic':
        return f'必然地 若实施{p_meaning}则会实现{q_meaning}'
    elif pattern == 'neg_p':
        return f'必然地 若不实施{p_meaning}则也会实现{q_meaning}'
    elif pattern == 'nested_q':
        return f'必然地 若实施{p_meaning}则必然实现{q_meaning}'
    elif pattern == 'contrap_q':
        return f'必然地 若不实现{q_meaning}则不实施{p_meaning}'
    elif pattern == 'unless_p':
        return f'必然地 除非实施{p_meaning}否则不会实现{q_meaning}'
    elif pattern == 'bicond':
        return f'必然地 {p_meaning}与{q_meaning}互相蕴含'
    return f'必然地 若实施{p_meaning}则会实现{q_meaning}'

# -----------------------------
# 形式化表达构造
# -----------------------------
def _expr_for_pattern(p: str, q: str, pattern: str) -> str:
    """
    返回未包裹双方括号的核心表达式字符串。
    """
    if pattern == 'basic':
        return f'□({p}→{q})'
    elif pattern == 'neg_p':
        return f'□(¬{p}→{q})'
    elif pattern == 'nested_q':
        return f'□({p}→□{q})'
    elif pattern == 'contrap_q':
        return f'□(¬{q}→¬{p})'
    elif pattern == 'unless_p':
        return f'□(¬{p}→¬{q})'
    elif pattern == 'bicond':
        return f'□(({p}→{q})∧({q}→{p}))'
    return f'□({p}→{q})'

def build_implication_with_necessity(p: str, q: str, pattern: str) -> str:
    """
    按模式构造带必要算子的蕴涵式，并用双方括号包裹返回：
    - basic: □(p→q)
    - neg_p: □(¬p→q)
    - nested_q: □(p→□q)
    - contrap_q: □(¬q→¬p)
    - unless_p: □(¬p→¬q)
    - bicond: □((p→q)∧(q→p))
    """
    expr = _expr_for_pattern(p, q, pattern)
    return f'[[{expr}]]'

# -----------------------------
# 术语与规则说明文本
# -----------------------------
def build_modal_conventions_text() -> str:
    """
    术语与规则说明，补充可能算子与必要算子的互定义，以及双重性提示。
    """
    return ('术语与规则 记号说明 必然用□ 可能用◇ 不x用¬ 合取用∧ 若则用→ '
            '等价说明 不能不x等价于□x □x等价于不可能不x 可能x等价于不□¬x '
            '推理规则 K规则表示一定若p则q则一定p则一定q 必然化规则若p是定理则□p '
            '演绎规则若p以及p则q则得q 合取分配规则一定同时实施p与q可推出□p与□q '
            '链式规则若□(p→q)与□(q→r)与□p则□r')

def build_format_examples(p_sym: str, q_sym: str, r_sym: str) -> str:
    """
    统一答案格式示例文本（含并列表达与可能算子）。
    """
    return (f'统一答案格式为双方括号例如 [[□({p_sym}→{q_sym})]] [[□{q_sym}]] [[□{r_sym}]] [[A]] '
            f'以及并列示例 [[□{p_sym}∧□{q_sym}]] 以及可能示例 [[◇{p_sym}]]')

# -----------------------------
# 问题2：前提与结论（使用实际字母，包括 r）
# -----------------------------
def q2_hint_text(p_sym: str, q_sym: str, r_sym: str) -> str:
    """
    输出问题2的作答提示文本：强调格式与规则来源，并给出直接示例。
    """
    return f'按统一答案格式作答 示例 [[□{q_sym}]] [[□{p_sym}∧□{q_sym}]] [[□{r_sym}]] [[◇{p_sym}]]'

def build_q2_premises(p_sym: str, q_sym: str, r_sym: str,
                      p_meaning: str, q_meaning: str, r_meaning: str) -> Dict[str, Any]:
    """
    随机生成问题2的前提及唯一结论，返回：
    - text: 前提的自然语言文本
    - answer: 双方括号形式的标准结论式（使用实际字母）
    - scenario_id: 场景编号用于唯一性校验
    场景：
    1) K+MP：由 必然地 若实施p则实现q 与 必然实施p 推出 □q
    2) 分配律：由 必然同时实施p与q 推出 □p∧□q
    3) 去嵌套后K+MP：由 必然地 若实施p则必然实现q 与 必然实施p 推出 □q
    4) 双重性+K+MP：由 不能不实施p 与 必然地 若实施p则实现q 推出 □q（不能不实施p等价于□p）
    5) 链式K+MP：由 □(p→q) 与 □(q→r) 与 □p 推 □r
    """
    scenarios = []
    # 1 K+MP
    scenarios.append({
        'scenario_id': 1,
        'text': f'前提一 必然地 若实施{p_meaning}则实现{q_meaning} 前提二 必然实施{p_meaning}',
        'answer': f'[[□{q_sym}]]'
    })
    # 2 分配律
    scenarios.append({
        'scenario_id': 2,
        'text': f'前提 必然同时实施{p_meaning}与{q_meaning}',
        'answer': f'[[□{p_sym}∧□{q_sym}]]'
    })
    # 3 去嵌套后K+MP
    scenarios.append({
        'scenario_id': 3,
        'text': f'前提一 必然地 若实施{p_meaning}则必然实现{q_meaning} 前提二 必然实施{p_meaning}',
        'answer': f'[[□{q_sym}]]'
    })
    # 4 双重性+K+MP
    scenarios.append({
        'scenario_id': 4,
        'text': f'前提一 不能不实施{p_meaning} 前提二 必然地 若实施{p_meaning}则实现{q_meaning}',
        'answer': f'[[□{q_sym}]]'
    })
    # 5 链式K+MP：□(p→q) 与 □(q→r) 与 □p 推 □r
    scenarios.append({
        'scenario_id': 5,
        'text': f'前提一 必然地 若实施{p_meaning}则实现{q_meaning} 前提二 必然地 若实施{q_meaning}则实现{r_meaning} 前提三 必然实施{p_meaning}',
        'answer': f'[[□{r_sym}]]'
    })
    return random.choice(scenarios)

def derive_q2_conclusion(spec: Dict[str, Any]) -> str:
    """
    根据问题2的前提规范返回双方括号包裹的结论式。
    优先使用scenario_id确定答案，避免仅依赖预置answer文本。
    """
    sid = spec.get('scenario_id', None)
    ans = spec.get('answer', None)
    if sid == 1:
        return ans if ans else '[[□q]]'
    elif sid == 2:
        return ans if ans else '[[□p∧□q]]'
    elif sid == 3:
        return ans if ans else '[[□q]]'
    elif sid == 4:
        return ans if ans else '[[□q]]'
    elif sid == 5:
        return ans if ans else '[[□r]]'
    # 回退
    return ans if ans else '[[□q]]'

# -----------------------------
# 规则编号文本与选择（兼容保留，当前yaml不使用）
# -----------------------------
def label_text_for_q2_rules() -> str:
    return '1表示必然与可能的双重性 2表示必然对合取的分配 3表示去嵌套'

def pick_q2_spec(p_meaning: str, q_meaning: str) -> Dict[str, Any]:
    scenarios = []
    scenarios.append({
        'number': 1,
        'text': f'由 {p_meaning}必然导致{q_meaning} 可以推出 {p_meaning}不能不导致{q_meaning}'
    })
    scenarios.append({
        'number': 2,
        'text': f'由 必然同时实施{p_meaning}与{q_meaning} 可以推出 必然实施{p_meaning}且必然实施{q_meaning}'
    })
    scenarios.append({
        'number': 3,
        'text': f'由 必然地 若实施{p_meaning}则必然实现{q_meaning} 可以推出 必然地 若实施{p_meaning}则实现{q_meaning}'
    })
    return random.choice(scenarios)

def derive_inference_number(spec: Dict[str, Any]) -> str:
    n = spec.get('number', 1)
    return f'[[{n}]]'

# -----------------------------
# 关系类型说明与字母映射
# -----------------------------
def relation_type_explain_text() -> str:
    """
    输出四类关系的定义说明：
    - 矛盾：二者不可能同真且不可能同假
    - 反对：二者不可能同真但可以同假
    - 下反对：二者不可能同假但可以同真
    - 蕴含：一个成立则另一个必成立但反之不一定成立
    """
    return '矛盾指二者不可能同真且不可能同假 反对指二者不可能同真但可以同假 下反对指二者不可能同假但可以同真 蕴含指一个成立则另一个必成立但反之不一定成立'

def pick_q3_pair(p_sym: str, p_meaning: str) -> Dict[str, Any]:
    """
    随机选择一个关系对及其关系类型，返回：
    - left_text/right_text：用于题面展示的自然语言
    - left_form/right_form：对应的形式表达（如□p、◇p、◇¬p、□¬p）
    - relation_type：四类之一
    约定：
    - □p 与 ◇¬p 为矛盾
    - □p 与 □¬p 为反对
    - ◇p 与 ◇¬p 为下反对
    - □p 与 ◇p 为蕴含（□p→◇p）
    """
    candidates = []
    # 矛盾
    candidates.append({
        'left_text': f'{p_meaning}一定成立',
        'right_text': f'{p_meaning}可能不成立',
        'left_form': f'□{p_sym}',
        'right_form': f'◇¬{p_sym}',
        'relation_type': '矛盾'
    })
    # 反对
    candidates.append({
        'left_text': f'{p_meaning}一定成立',
        'right_text': f'{p_meaning}一定不成立',
        'left_form': f'□{p_sym}',
        'right_form': f'□¬{p_sym}',
        'relation_type': '反对'
    })
    # 下反对
    candidates.append({
        'left_text': f'{p_meaning}可能成立',
        'right_text': f'{p_meaning}可能不成立',
        'left_form': f'◇{p_sym}',
        'right_form': f'◇¬{p_sym}',
        'relation_type': '下反对'
    })
    # 蕴含
    candidates.append({
        'left_text': f'{p_meaning}一定成立',
        'right_text': f'{p_meaning}可能成立',
        'left_form': f'□{p_sym}',
        'right_form': f'◇{p_sym}',
        'relation_type': '蕴含'
    })
    # 额外：不能不 与 可能 不成立（矛盾）
    candidates.append({
        'left_text': f'{p_meaning}不能不成立',
        'right_text': f'{p_meaning}可能不成立',
        'left_form': f'□{p_sym}',
        'right_form': f'◇¬{p_sym}',
        'relation_type': '矛盾'
    })
    # 额外：不能不 与 可能 成立（蕴含）
    candidates.append({
        'left_text': f'{p_meaning}不能不成立',
        'right_text': f'{p_meaning}可能成立',
        'left_form': f'□{p_sym}',
        'right_form': f'◇{p_sym}',
        'relation_type': '蕴含'
    })
    return random.choice(candidates)

def relation_letter_for_pair(relation_label_map: Dict[str, str], pair: Dict[str, Any]) -> str:
    """
    根据pair中relation_type在映射relation_label_map中查找对应字母，并以双方括号返回。
    """
    target_type = pair.get('relation_type', '矛盾')
    for k, v in relation_label_map.items():
        if v == target_type:
            return f'[[{k}]]'
    return '[[A]]'

# 兼容旧函数（未在本yaml中使用）
def relation_letter_for_necessary_vs_possible(relation_label_map: Dict[str, str]) -> str:
    target_type = '矛盾'
    for k, v in relation_label_map.items():
        if v == target_type:
            return f'[[{k}]]'
    return '[[A]]'

# -----------------------------
# 唯一解验证模块（常数时间）
# -----------------------------
def _allowed_patterns_for_level(level: int) -> List[str]:
    if level <= 1:
        return ['basic']
    elif level == 2:
        return ['basic', 'neg_p', 'nested_q']
    else:
        return ['basic', 'neg_p', 'nested_q', 'contrap_q', 'unless_p', 'bicond']

def enumerate_possible_q1_answers(p: str, q: str, level: int) -> List[str]:
    """
    给定难度level枚举该层允许的所有q1标准答案候选（双方括号形式）。
    """
    res = []
    for pat in _allowed_patterns_for_level(level):
        res.append(f'[[{_expr_for_pattern(p, q, pat)}]]')
    # 去重
    uniq = []
    for x in res:
        if x not in uniq:
            uniq.append(x)
    return uniq

def verify_unique_q1(p: str, q: str, pattern: str, level: int) -> bool:
    """
    在候选答案集合中，确认由pattern生成的答案唯一。
    """
    target = build_implication_with_necessity(p, q, pattern)
    cands = enumerate_possible_q1_answers(p, q, level)
    return cands.count(target) == 1

def verify_unique_q2_conclusion(p: str, q: str, r: str, spec: Dict[str, Any]) -> bool:
    """
    新版q2的结论唯一性验证：答案需与场景编号对应且唯一。
    """
    sid = spec.get('scenario_id', None)
    ans = spec.get('answer', None)
    expected_map = {
        1: f'[[□{q}]]',
        2: f'[[□{p}∧□{q}]]',
        3: f'[[□{q}]]',
        4: f'[[□{q}]]',
        5: f'[[□{r}]]'
    }
    expected = expected_map.get(sid, None)
    if expected is None or ans is None:
        return False
    candidates = [f'[[□{q}]]', f'[[□{p}∧□{q}]]', f'[[□{r}]]']
    return ans == expected and candidates.count(ans) == 1

def verify_unique_q3(relation_label_map: Dict[str, str], pair: Dict[str, Any]) -> bool:
    """
    关系类型映射A-D为双射，给定pair的relation_type应唯一映射到一个字母。
    """
    rtype = pair.get('relation_type', None)
    if rtype not in ['矛盾', '反对', '下反对', '蕴含']:
        return False
    hits = [k for k, v in relation_label_map.items() if v == rtype]
    return len(hits) == 1

def verify_all_unique(p: str, q: str, r: str, pattern: str,
                      relation_label_map: Dict[str, str],
                      q3_pair: Dict[str, Any], q2_spec: Dict[str, Any], level: int) -> bool:
    """
    三问联合唯一性验证（全部为True则通过）。
    """
    return (verify_unique_q1(p, q, pattern, level)
            and verify_unique_q2_conclusion(p, q, r, q2_spec)
            and verify_unique_q3(relation_label_map, q3_pair))