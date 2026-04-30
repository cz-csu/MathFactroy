# logic_16_19.py
# 自定义操作符文件，供 YAML 使用

from typing import List
import random

def biased_bool(p_true: float) -> bool:
    """
    以给定概率返回 True，用于控制覆盖标志概率，提升包含外推路径的题目比例。
    """
    p = 0.0 if p_true is None else float(p_true)
    if p < 0.0:
        p = 0.0
    if p > 1.0:
        p = 1.0
    return random.random() < p

def gen_sample_num(total_customers: int, coverage_flag: bool) -> int:
    """
    根据总体规模与覆盖标志生成样本规模：
    - 若覆盖标志为 True，则样本规模等于总体规模（表示分层抽样完全覆盖总体）。
    - 若覆盖标志为 False，则样本规模在总体的 10%~70% 之间随机（向下取整），且至少为 1。
    """
    if coverage_flag:
        return total_customers
    low = max(1, int(total_customers * 0.1))
    high = max(low, int(total_customers * 0.7))
    return random.randint(low, high)

def gen_strata_sizes(total_customers: int, strata_num: int) -> List[int]:
    """
    将总体规模拆分为 strata_num 个正整数分层规模，且求和等于 total_customers。
    使用随机切分法，保证每层至少 1。
    """
    if strata_num <= 0:
        return []
    if strata_num == 1:
        return [total_customers]
    cuts = sorted(random.sample(range(1, total_customers), strata_num - 1))
    parts = []
    prev = 0
    for c in cuts:
        parts.append(c - prev)
        prev = c
    parts.append(total_customers - prev)
    return parts

def gen_strata_sample_sizes(sample_num: int, strata_num: int, coverage_flag: bool, strata_sizes: List[int]) -> List[int]:
    """
    生成分层的样本规模列表：
    - 若覆盖标志为 True，则每层样本规模等于每层总体规模（即完全覆盖）。
    - 若覆盖标志为 False，则按随机权重分配样本规模到各层，保证：
        1) 求和为 sample_num；
        2) 每层样本规模不超过对应层总体规模。
    """
    if strata_num <= 0:
        return []
    if coverage_flag:
        return strata_sizes[:]

    weights = [random.random() for _ in range(strata_num)]
    s = sum(weights) or float(strata_num)
    alloc = [max(0, int(sample_num * w / s)) for w in weights]
    alloc = [min(alloc[i], strata_sizes[i]) for i in range(strata_num)]

    current = sum(alloc)
    while current > sample_num:
        candidates = [i for i in range(strata_num) if alloc[i] > 0]
        if not candidates:
            break
        i = random.choice(candidates)
        alloc[i] -= 1
        current -= 1
    while current < sample_num:
        candidates = [i for i in range(strata_num) if alloc[i] < strata_sizes[i]]
        if not candidates:
            break
        i = max(candidates, key=lambda k: (strata_sizes[k] - alloc[k], random.random()))
        alloc[i] += 1
        current += 1

    return alloc

def choose_set_letter() -> str:
    """
    随机选择集合符号字母。
    候选：S U V W M N
    """
    candidates = ['S', 'U', 'V', 'W', 'M', 'N']
    return random.choice(candidates)

def choose_pred_letter(exclude: str) -> str:
    """
    随机选择谓词符号字母，且与 exclude 不同。
    候选：P Q R K L T
    """
    candidates = ['P', 'Q', 'R', 'K', 'L', 'T']
    choices = [c for c in candidates if c != exclude]
    return random.choice(choices) if choices else random.choice(candidates)

def format_strata_list(strata_sizes: List[int]) -> str:
    """
    将分层总体规模格式化为可读字符串，不含英文引号。
    示例：第1层120名，第2层80名，第3层100名
    """
    parts = [f'第{i+1}层{v}名' for i, v in enumerate(strata_sizes)]
    return '，'.join(parts)

def format_sample_list(strata_sample_sizes: List[int]) -> str:
    """
    将分层样本规模格式化为可读字符串，不含英文引号。
    示例：第1层40名，第2层20名，第3层30名
    """
    parts = [f'第{i+1}层{v}名' for i, v in enumerate(strata_sample_sizes)]
    return '，'.join(parts)

def gen_audit_flag(strata_sample_sizes: List[int], strata_sizes: List[int], coverage_flag: bool) -> bool:
    """
    生成审核状态：
    - 基于平均样本比例与覆盖情况设定通过概率，避免显见线索但题面给出最终状态以便推理。
    - 平均比例>=0.60 且覆盖为真，审核通过概率较高；否则较低。
    """
    ratios = []
    for a, b in zip(strata_sample_sizes, strata_sizes):
        ratios.append(0.0 if b <= 0 else a / b)
    avg = sum(ratios) / len(ratios) if ratios else 0.0
    if coverage_flag and avg >= 0.60:
        return random.random() < 0.8
    if avg >= 0.60:
        return random.random() < 0.6
    return random.random() < 0.35

def format_audit_text(audit_pass: bool) -> str:
    """
    审核状态文本。
    """
    return '审核通过' if audit_pass else '审核未通过'

def format_audit_sentence(active_rules: List[str], audit_pass: bool) -> str:
    """
    仅在 R6 激活时输出审核句子，否则返回空串。
    """
    if 'R6' in active_rules:
        return '，当前审核状态为' + format_audit_text(audit_pass)
    return ''

def gen_counterexample_flag(strata_sample_sizes: List[int],
                            strata_sizes: List[int],
                            sample_num: int,
                            total_customers: int,
                            coverage_flag: bool) -> bool:
    """
    生成反例存在标志：
    - 若样本覆盖总体（sample_num==total_customers）或分层完全覆盖（逐层样本等于逐层总体），则不可能存在反例，返回 False。
    - 否则以一定概率返回 True（随机构造事实），概率随覆盖与比例水平调整，保持题面多样性。
    """
    if sample_num == total_customers:
        return False
    if len(strata_sample_sizes) == len(strata_sizes) and len(strata_sizes) > 0:
        if all(a == b for a, b in zip(strata_sample_sizes, strata_sizes)):
            return False

    ratios = [0.0 if b <= 0 else a / b for a, b in zip(strata_sample_sizes, strata_sizes)]
    avg = sum(ratios) / len(ratios) if ratios else 0.0

    base_p = 0.25
    if coverage_flag:
        base_p *= 0.5
    if avg < 0.4:
        base_p = min(0.6, base_p + 0.2)
    elif avg > 0.7:
        base_p = max(0.1, base_p - 0.1)
    return random.random() < base_p

def format_counterexample_text(counterexample_flag: bool) -> str:
    """
    反例事实文本（有/无）。
    """
    return '有' if counterexample_flag else '无'

def format_counterexample_sentence(active_rules: List[str], counterexample_flag: bool, P_symbol: str) -> str:
    """
    仅在 R4 激活时输出反例句子，否则返回空串。
    """
    if 'R4' in active_rules:
        return '，反例信息已知是否存在不具备性质' + P_symbol + '的客户' + ('有' if counterexample_flag else '无')
    return ''

def gen_rules(coverage_flag: bool,
              strata_num: int,
              strata_sizes: List[int],
              strata_sample_sizes: List[int],
              prop_threshold: int,
              rep_threshold: int,
              audit_pass: bool,
              counterexample_flag: bool) -> List[str]:
    """
    生成规则集，增强推理深度并避免显见线索：
    - 选择且仅选择一条外推路径规则：在 R1 与 R2 中随机选取一条（唯一外推路径）。
    - 必选引入 R5 与 R7 两条门槛/限制规则，确保至少两条阻断或门槛共用以加深推理。
    - R8 在 {True, False} 中随机选择是否加入（0.5 概率），制造比例一致性约束的对比。
    - R3 以 0.5 概率加入，制造比例阈值下的额外限制。
    - R6 的启用概率与审核状态耦合：audit_pass=True 时 0.6；audit_pass=False 时 0.25。
    - 若选择了 R1 且尚未加入 R6，则以 0.4 概率补入 R6（外推+审核交叉判断）。
    - R4 仅在 counterexample_flag 为 False 时以 0.2 概率加入，避免显见线索。
    """
    chosen = set()

    # 唯一路径（外推）
    chosen.add(random.choice(['R1', 'R2']))

    # 必选门槛/限制：R5 与 R7
    chosen.add('R5')
    chosen.add('R7')

    # R8 可选加入（0.5 概率）
    if random.random() < 0.5:
        chosen.add('R8')

    # R3 以 0.5 概率加入
    if random.random() < 0.5:
        chosen.add('R3')

    # R6 按审核状态加权概率加入
    p_r6 = 0.6 if audit_pass else 0.25
    if random.random() < p_r6:
        chosen.add('R6')

    # 若选择了 R1 且尚未加入 R6，则以 0.4 概率补入 R6
    if 'R1' in chosen and 'R6' not in chosen:
        if random.random() < 0.4:
            chosen.add('R6')

    # R4 仅在反例标志为 False 时考虑加入
    if not counterexample_flag and random.random() < 0.2:
        chosen.add('R4')

    return list(chosen)

def format_rules_text(active_rules: List[str], prop_threshold: int, rep_threshold: int, P_symbol: str) -> str:
    """
    将规则集转为题面可读字符串，按编号列出，不含英文引号。
    使用动态谓词字母 P_symbol 保持题面一致性。
    """
    name_map = {
        'R1': f'规则一全覆盖外推若样本等于总体且样本中每位客户都具有性质{P_symbol}则可推出总体所有客户具有性质{P_symbol}',
        'R2': f'规则二分层全覆盖外推若每一层样本规模等于该层总体规模则可推出总体所有客户具有性质{P_symbol}',
        'R3': f'规则三比例下界当且仅当各层抽样比例均不低于{prop_threshold}%时不允许作出全称推广仅允许推出至少该比例的总体客户具有性质{P_symbol}',
        'R4': f'规则四反例存在一旦已知存在某位客户不具备性质{P_symbol}则结论不成立',
        'R5': '规则五外推限制任意一层样本比例低于50%不允许作出对总体性质的全称推广',
        'R6': '规则六一致性审核只有审核通过才允许全称推广',
        'R7': f'规则七层内代表性仅当每一层样本比例至少为{rep_threshold}%时才允许全称推广',
        'R8': '规则八分层比例一致性限制当最大层比例与最小层比例的差值超过20个百分点时不允许全称推广'
    }
    order = ['R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'R7', 'R8']
    parts = [name_map[r] for r in order if r in active_rules]
    return '；'.join(parts)

def compute_ratios(strata_sample_sizes: List[int], strata_sizes: List[int]) -> List[float]:
    """
    计算各层抽样比例，保留两位小数。
    返回 Python 列表对象，例如 [0.40, 0.20, 0.30]
    """
    ratios = []
    for a, b in zip(strata_sample_sizes, strata_sizes):
        if b <= 0:
            ratios.append(0.0)
        else:
            ratios.append(round(a / b, 2))
    return ratios

def compute_ratios_text(strata_sample_sizes: List[int], strata_sizes: List[int]) -> str:
    """
    以字符串形式返回各层比例，严格保留两位小数，形如 [0.40, 0.20, 0.30]
    """
    rs = compute_ratios(strata_sample_sizes, strata_sizes)
    return '[' + ', '.join([f'{x:.2f}' for x in rs]) + ']'

def classify_argument(sample_num: int,
                      total_customers: int,
                      strata_num: int,
                      strata_sizes: List[int],
                      strata_sample_sizes: List[int],
                      coverage_flag: bool,
                      active_rules: List[str],
                      prop_threshold: int,
                      rep_threshold: int,
                      audit_pass: bool,
                      has_counterexample: bool) -> str:
    """
    判断论证的演绎有效性（A 为演绎有效，B 为非演绎）：
    外推路径（可使全称推广成立的路径）：
      - R1 被激活且样本覆盖总体（sample_num == total_customers）
      - R2 被激活且分层完全覆盖（对所有层 i，strata_sample_sizes[i] == strata_sizes[i]）
    阻断与门槛（优先级高于外推路径）：
      - R4 被激活且 has_counterexample 为真：直接 B
      - R5 被激活：若存在某层比例 < 0.50，则阻断
      - R7 被激活：若存在某层比例 < rep_threshold/100，则阻断
      - R6 被激活：审核未通过时阻断
      - R8 被激活：若最大层比例与最小层比例差值 > 0.20，则阻断
      - R3 被激活：若各层比例均不低于 prop_threshold/100，则阻断（仅允许推出至少该比例，不允许全称）
    唯一性：
      - 外推路径仅二选一（R1 或 R2），避免多因致果。
    """
    ratios = [0.0 if b <= 0 else (a / b) for a, b in zip(strata_sample_sizes, strata_sizes)]
    max_r = max(ratios) if ratios else 0.0
    min_r = min(ratios) if ratios else 0.0

    if 'R4' in active_rules and has_counterexample:
        return 'B'
    if 'R5' in active_rules and any(r < 0.50 for r in ratios):
        return 'B'
    if 'R7' in active_rules:
        min_req = rep_threshold / 100.0
        if any(r < min_req for r in ratios):
            return 'B'
    if 'R6' in active_rules and not audit_pass:
        return 'B'
    if 'R8' in active_rules and (max_r - min_r) > 0.20:
        return 'B'
    if 'R3' in active_rules:
        thr = prop_threshold / 100.0
        if all(r >= thr for r in ratios) and len(ratios) > 0:
            return 'B'

    en_count = 0
    if 'R1' in active_rules and sample_num == total_customers:
        en_count += 1
    if 'R2' in active_rules:
        if len(strata_sizes) == strata_num and len(strata_sample_sizes) == strata_num:
            if all(strata_sample_sizes[i] == strata_sizes[i] for i in range(strata_num)):
                en_count += 1

    return 'A' if en_count == 1 else 'B'

def validate_unique(active_rules: List[str],
                    sample_num: int,
                    total_customers: int,
                    strata_num: int,
                    strata_sizes: List[int],
                    strata_sample_sizes: List[int],
                    coverage_flag: bool,
                    prop_threshold: int,
                    rep_threshold: int,
                    audit_pass: bool,
                    has_counterexample: bool) -> bool:
    """
    唯一性验证（保持兼容的参数列表）：
    - 若存在阻断（R4 且 has_counterexample 为真 或 R5/R7/R6/R8/R3 满足其前提），则唯一答案应为 B；
    - 若无阻断且恰好有一个外推路径（R1 或 R2）成立，则唯一答案应为 A；
    - 否则判定为非唯一（返回 False）。
    """
    ratios = []
    for a, b in zip(strata_sample_sizes, strata_sizes):
        ratios.append(0.0 if b <= 0 else (a / b))
    max_r = max(ratios) if ratios else 0.0
    min_r = min(ratios) if ratios else 0.0

    blocked = False
    if 'R4' in active_rules and has_counterexample:
        blocked = True
    if 'R5' in active_rules and any(r < 0.50 for r in ratios):
        blocked = True
    if 'R7' in active_rules:
        min_req = rep_threshold / 100.0
        if any(r < min_req for r in ratios):
            blocked = True
    if 'R6' in active_rules and not audit_pass:
        blocked = True
    if 'R8' in active_rules and (max_r - min_r) > 0.20:
        blocked = True
    if 'R3' in active_rules:
        thr = prop_threshold / 100.0
        if all(r >= thr for r in ratios) and len(ratios) > 0:
            blocked = True

    en_count = 0
    if 'R1' in active_rules and sample_num == total_customers:
        en_count += 1
    if 'R2' in active_rules:
        if len(strata_sizes) == strata_num and len(strata_sample_sizes) == strata_num:
            if all(strata_sample_sizes[i] == strata_sizes[i] for i in range(strata_num)):
                en_count += 1

    if blocked:
        return True
    if en_count == 1:
        return True
    return False

def symbolize_pair(sample_ids: List[str], S_symbol: str, P_symbol: str) -> str:
    """
    返回 [[premise symbolisation;conclusion symbolisation]] 固定格式字符串：
    - premise: {S_symbol}为总体，A为从{S_symbol}分层抽样得到的样本，且对所有a∈A有{P_symbol}(a)
    - conclusion: 对所有x∈{S_symbol}有{P_symbol}(x)
    说明：sample_ids 在此用于与 YAML 保持一致的参数传递，不参与文本生成。
    """
    premise = f'{S_symbol}为总体，A为从{S_symbol}分层抽样得到的样本，且对所有a∈A有{P_symbol}(a)'
    conclusion = f'对所有x∈{S_symbol}有{P_symbol}(x)'
    return f'[[{premise};{conclusion}]]'

def validate_symbolization_format(ans_text: str, S_symbol: str, P_symbol: str) -> bool:
    """
    验证 q2 的固定格式字符串是否与 symbolization 规范一致。
    """
    expected = symbolize_pair([], S_symbol, P_symbol)
    return isinstance(ans_text, str) and ans_text == expected

def validate_ratios_text(strata_sample_sizes: List[int], strata_sizes: List[int], ans_text: str) -> bool:
    """
    验证 q3 的文本答案是否严格等于由题面数据计算得到的比例文本。
    """
    expected = compute_ratios_text(strata_sample_sizes, strata_sizes)
    return isinstance(ans_text, str) and ans_text == expected