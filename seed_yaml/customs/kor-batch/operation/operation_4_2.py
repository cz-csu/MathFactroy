# operation_4_7.py
import random
from typing import List, Dict, Any, Tuple

# ---------------------------
# 规则生成与文本说明
# ---------------------------

def gen_rule() -> Dict[str, Any]:
    """
    生成对级或链级可用的基础规则：
    type ∈ {'parity','sign','mod','abs_le','range'}
    - parity: 依据奇偶(odd/even)
    - sign  : 依据符号(neg/nonneg)
    - mod   : 依据取模余数(y % k == r)
    - abs_le: 依据绝对值阈值(abs(y) <= t)
    - range : 依据区间闭合包含(lo <= y <= hi)
    """
    choices = []
    choices.append({'type': 'parity', 'add_when': random.choice(['even', 'odd'])})
    choices.append({'type': 'sign', 'add_when': random.choice(['nonneg', 'neg'])})

    k = random.randint(3, 7)
    r = random.randint(0, k - 1)
    choices.append({'type': 'mod', 'k': k, 'r': r})

    t = random.randint(6, 33)
    choices.append({'type': 'abs_le', 't': t})

    lo = random.randint(-18, 0)
    hi = lo + random.randint(5, 30)
    choices.append({'type': 'range', 'lo': lo, 'hi': hi})

    return random.choice(choices)


def gen_link_rule(base_rule: Dict[str, Any]) -> Dict[str, Any]:
    """
    生成链级规则，尽量与对级规则不同，避免完全一致（增强推理）。
    若随机出与base_rule同构的，重试若干次。
    """
    for _ in range(30):
        r = gen_rule()
        if not _same_rule(r, base_rule):
            return r
    return gen_rule()


def _same_rule(r1: Dict[str, Any], r2: Dict[str, Any]) -> bool:
    if r1.get('type') != r2.get('type'):
        return False
    t = r1.get('type')
    if t == 'parity':
        return r1.get('add_when') == r2.get('add_when')
    if t == 'sign':
        return r1.get('add_when') == r2.get('add_when')
    if t == 'mod':
        return (r1.get('k') == r2.get('k')) and (r1.get('r') == r2.get('r'))
    if t == 'abs_le':
        return r1.get('t') == r2.get('t')
    if t == 'range':
        return (r1.get('lo') == r2.get('lo')) and (r1.get('hi') == r2.get('hi'))
    return False


def gen_structure() -> str:
    """
    加权选择结构以提高逻辑复杂度的占比：
    - 'pair_chain_dual' 权重较高（多规则交互）
    - 'left_fold_bias'  权重较高（偏置与裁剪）
    - 'pair_chain'      权重较低
    - 'left_fold'       权重较低
    """
    pool = ['pair_chain_dual'] * 3 + ['left_fold_bias'] * 3 + ['pair_chain'] + ['left_fold']
    return random.choice(pool)


def gen_bias_policy() -> str:
    """
    偏置策略：
    - 'on_add'   : 每次发生加法时加上偏置值b
    - 'on_sub'   : 每次发生减法时加上偏置值b
    - 'alternate': 按小步交替使用偏置（第一步加b，第二步减b，之后依次交替）
    """
    return random.choice(['on_add', 'on_sub', 'alternate'])


def gen_bias_value() -> int:
    """
    生成非零偏置值，范围[-9, -1] U [1, 9]
    """
    neg = random.randint(-9, -1)
    pos = random.randint(1, 9)
    return random.choice([neg, pos])


def rule_to_text(rule: Dict[str, Any],
                 link_rule: Dict[str, Any],
                 structure: str,
                 bias_policy: str,
                 bias_value: int,
                 use_clip: bool,
                 clip_lo: int,
                 clip_hi: int) -> str:
    """
    根据规则、结构、偏置与裁剪说明生成题面文本片段（不含英文引号）。
    偏置与裁剪说明仅在结构为 left_fold_bias 时出现。
    明确每一步仅依据右操作数判定加减。
    """
    def _cond_text(r: Dict[str, Any]) -> str:
        t = r.get('type')
        if t == 'parity':
            cond = '右操作数为偶数' if r['add_when'] == 'even' else '右操作数为奇数'
        elif t == 'sign':
            cond = '右操作数不小于0' if r['add_when'] == 'nonneg' else '右操作数小于0'
        elif t == 'mod':
            cond = f'右操作数除以{r["k"]}的余数等于{r["r"]}'
        elif t == 'abs_le':
            cond = f'右操作数的绝对值不超过{r["t"]}'
        elif t == 'range':
            cond = f'右操作数落在区间[{r["lo"]},{r["hi"]}]内'
        else:
            cond = '右操作数为偶数'
        return f'当{cond}时执行加法否则执行减法'

    def _bias_text(policy: str, b: int) -> str:
        if policy == 'on_add':
            return f'取偏置值b={b} 若本步执行加法则在结果上额外加上b'
        elif policy == 'on_sub':
            return f'取偏置值b={b} 若本步执行减法则在结果上额外加上b'
        else:
            return f'取偏置值b={b} 无论加减每一步按正负交替对结果加上b第一步加b第二步减b之后依次交替'

    base_sentence = '每一步仅依据右操作数判定加或减 ' + _cond_text(rule)
    struct_sentence = ''
    extra_sentence = ''

    if structure == 'pair_chain':
        struct_sentence = '表达式按成对分组先算每一对再进行左结合链接即形如 (((a#b)#(c#d))#(e#f)) 的结构两阶段均使用同一条加减规则'
    elif structure == 'left_fold':
        struct_sentence = '表达式按从左到右依次结合即形如 ((((a#b)#c)#d)#e) 的结构全程使用同一条加减规则'
    elif structure == 'pair_chain_dual':
        struct_sentence = f'表达式按成对分组先算每一对再进行左结合链接即形如 (((a#b)#(c#d))#(e#f)) 的结构对级使用第一条规则链级使用第二条规则其中第二条规则为 {_cond_text(link_rule)}'
    else:
        struct_sentence = '表达式按从左到右依次结合即形如 ((((a#b)#c)#d)#e) 的结构'
        extra_sentence = _bias_text(bias_policy, bias_value)
        if use_clip:
            extra_sentence = (extra_sentence + ' ' if extra_sentence else '') + f'每次小步计算完成后将累计值裁剪到区间[{clip_lo},{clip_hi}]内'

    if extra_sentence:
        return f'{base_sentence}；{struct_sentence}；{extra_sentence}'
    return f'{base_sentence}；{struct_sentence}'


# ---------------------------
# 计算与校验
# ---------------------------

def _is_add(y: int, rule: Dict[str, Any]) -> bool:
    """
    对于给定右操作数y与规则rule，判定该步是否执行加法。
    """
    t = rule.get('type')
    if t == 'parity':
        return (y % 2 == 0) if rule['add_when'] == 'even' else (y % 2 != 0)
    elif t == 'sign':
        return (y >= 0) if rule['add_when'] == 'nonneg' else (y < 0)
    elif t == 'mod':
        return (y % rule['k'] == rule['r'])
    elif t == 'abs_le':
        return abs(y) <= rule['t']
    elif t == 'range':
        return rule['lo'] <= y <= rule['hi']
    return y % 2 == 0


def _clip_if_needed(val: int, use_clip: bool, lo: int, hi: int) -> int:
    if not use_clip:
        return val
    if lo >= hi:
        hi = lo + 50
    if val < lo:
        return lo
    if val > hi:
        return hi
    return val


def _apply_bias(acc: int,
                is_add_step: bool,
                bias_policy: str,
                bias_value: int,
                alt_sign_state: List[int]) -> int:
    """
    根据偏置策略对累计值进行调整。
    alt_sign_state: [sign]，用于记录alternate策略的符号状态（1 或 -1）
    """
    if bias_value == 0:
        return acc
    if bias_policy == 'on_add':
        if is_add_step:
            return acc + bias_value
        return acc
    elif bias_policy == 'on_sub':
        if not is_add_step:
            return acc + bias_value
        return acc
    else:
        sign = alt_sign_state[0]
        acc = acc + (bias_value * sign)
        alt_sign_state[0] = -sign
        return acc


def compute_op(x: int, y: int, rule: Dict[str, Any]) -> Tuple[int, bool]:
    """
    按规则对 x # y 进行计算，返回新值与该步是否加法。
    """
    add_flag = _is_add(y, rule)
    return (x + y, True) if add_flag else (x - y, False)


def compute_value(operands: List[int],
                  rule: Dict[str, Any],
                  link_rule: Dict[str, Any],
                  structure: str,
                  bias_policy: str,
                  bias_value: int,
                  use_clip: bool,
                  clip_lo: int,
                  clip_hi: int) -> int:
    """
    计算表达式值，支持四种结构。
    偏置与裁剪仅在结构 'left_fold_bias' 中生效；其他结构不应用偏置与裁剪。
    """
    if not operands:
        raise ValueError('empty operands')

    alt_state = [1]  # 给alternate策略使用
    use_bias = (structure == 'left_fold_bias')
    use_clip_effective = (structure == 'left_fold_bias') and use_clip

    if structure == 'pair_chain':
        if len(operands) < 6 or len(operands) % 2 != 0:
            raise ValueError('pair_chain requires even length >= 6')
        n = len(operands) // 2
        pair_vals = []
        for i in range(n):
            x, y = operands[2 * i], operands[2 * i + 1]
            res, is_add = compute_op(x, y, rule)
            if use_bias:
                res = _apply_bias(res, is_add, bias_policy, bias_value, alt_state)
            if use_clip_effective:
                res = _clip_if_needed(res, use_clip_effective, clip_lo, clip_hi)
            pair_vals.append(res)
        acc = pair_vals[0]
        for y in pair_vals[1:]:
            acc, is_add = compute_op(acc, y, rule)
            if use_bias:
                acc = _apply_bias(acc, is_add, bias_policy, bias_value, alt_state)
            if use_clip_effective:
                acc = _clip_if_needed(acc, use_clip_effective, clip_lo, clip_hi)
        return acc

    elif structure == 'pair_chain_dual':
        if len(operands) < 6 or len(operands) % 2 != 0:
            raise ValueError('pair_chain_dual requires even length >= 6')
        n = len(operands) // 2
        pair_vals = []
        for i in range(n):
            x, y = operands[2 * i], operands[2 * i + 1]
            res, is_add = compute_op(x, y, rule)
            if use_bias:
                res = _apply_bias(res, is_add, bias_policy, bias_value, alt_state)
            if use_clip_effective:
                res = _clip_if_needed(res, use_clip_effective, clip_lo, clip_hi)
            pair_vals.append(res)
        acc = pair_vals[0]
        for y in pair_vals[1:]:
            acc, is_add = compute_op(acc, y, link_rule)
            if use_bias:
                acc = _apply_bias(acc, is_add, bias_policy, bias_value, alt_state)
            if use_clip_effective:
                acc = _clip_if_needed(acc, use_clip_effective, clip_lo, clip_hi)
        return acc

    elif structure == 'left_fold':
        if len(operands) < 5:
            raise ValueError('left_fold requires length >= 5')
        acc = operands[0]
        for y in operands[1:]:
            acc, is_add = compute_op(acc, y, rule)
            if use_bias:
                acc = _apply_bias(acc, is_add, bias_policy, bias_value, alt_state)
            if use_clip_effective:
                acc = _clip_if_needed(acc, use_clip_effective, clip_lo, clip_hi)
        return acc

    elif structure == 'left_fold_bias':
        if len(operands) < 5:
            raise ValueError('left_fold_bias requires length >= 5')
        acc = operands[0]
        for y in operands[1:]:
            acc, is_add = compute_op(acc, y, rule)
            acc = _apply_bias(acc, is_add, bias_policy, bias_value, alt_state)
            acc = _clip_if_needed(acc, use_clip, clip_lo, clip_hi)
        return acc

    else:
        raise ValueError('unknown structure')


def build_expr(operands: List[int], structure: str) -> str:
    """
    构建题面表达式字符串，严格对齐计算顺序，仅展示#与括号结构。
    输出为完全括号化的形式，且与题面示例结构一致：
    - pair_chain / pair_chain_dual : (((a#b)#(c#d))#(e#f))...
    - left_fold / left_fold_bias   : ((((a#b)#c)#d)#e)...
    """
    if structure in ('pair_chain', 'pair_chain_dual'):
        if len(operands) % 2 != 0 or len(operands) < 6:
            raise ValueError('pair_chain-like requires even length >= 6')
        n = len(operands) // 2
        parts = [f'({operands[2 * i]}#{operands[2 * i + 1]})' for i in range(n)]
        expr = parts[0]
        for p in parts[1:]:
            expr = f'({expr}#{p})'
        return expr
    else:
        if len(operands) < 5:
            raise ValueError('left_fold-like requires length >= 5')
        expr = f'({operands[0]}#{operands[1]})'
        for y in operands[2:]:
            expr = f'({expr}#{y})'
        return expr


# ---------------------------
# 生成操作数与校验
# ---------------------------

def validate_nontrivial_general(operands: List[int],
                                rule: Dict[str, Any],
                                link_rule: Dict[str, Any],
                                structure: str,
                                bias_policy: str,
                                bias_value: int) -> bool:
    """
    非平凡性校验：
    - pair_chain/pair_chain_dual：对级阶段与链接阶段各至少发生一次加法与一次减法
    - left_fold/left_fold_bias   ：整体至少发生一次加法与一次减法
    校验不依赖裁剪与偏置值大小，仅依据规则判定加减。
    """
    if not operands:
        return False

    try:
        if structure in ('pair_chain', 'pair_chain_dual'):
            if len(operands) % 2 != 0 or len(operands) < 6:
                return False
            n = len(operands) // 2
            stage1_add = 0
            stage1_sub = 0
            for i in range(n):
                y = operands[2 * i + 1]
                if _is_add(y, rule):
                    stage1_add += 1
                else:
                    stage1_sub += 1
            pairs = [compute_op(operands[2 * i], operands[2 * i + 1], rule)[0] for i in range(n)]
            used_rule = rule if structure == 'pair_chain' else link_rule
            stage2_add = 0
            stage2_sub = 0
            for y in pairs[1:]:
                if _is_add(y, used_rule):
                    stage2_add += 1
                else:
                    stage2_sub += 1
            return (stage1_add >= 1 and stage1_sub >= 1 and stage2_add >= 1 and stage2_sub >= 1)
        else:
            if len(operands) < 5:
                return False
            add_cnt = 0
            sub_cnt = 0
            for y in operands[1:]:
                if _is_add(y, rule):
                    add_cnt += 1
                else:
                    sub_cnt += 1
            return add_cnt >= 1 and sub_cnt >= 1
    except Exception:
        return False


def gen_operands(pairs_num: int,
                 min_val: int,
                 max_val: int,
                 rule: Dict[str, Any],
                 link_rule: Dict[str, Any],
                 structure: str,
                 bias_policy: str,
                 bias_value: int,
                 use_clip: bool,
                 clip_lo: int,
                 clip_hi: int) -> List[int]:
    """
    生成满足长度与非平凡性要求的操作数序列，并能成功计算。
    - pair_chain / pair_chain_dual: 偶数长度且≥6；此处取长度为2*max(3, pairs_num)
    - left_fold / left_fold_bias  : 长度≥5；此处取长度为max(5, 2*max(2, pairs_num)+1)
    """
    lo, hi = (min_val, max_val) if min_val < max_val else (min_val, min_val + 30)
    if structure in ('pair_chain', 'pair_chain_dual'):
        need_len = 2 * max(3, pairs_num)
    else:
        need_len = max(5, 2 * max(2, pairs_num) + 1)

    for _ in range(5000):
        ops = [random.randint(lo, hi) for _ in range(need_len)]
        try:
            _ = compute_value(ops, rule, link_rule, structure, bias_policy, bias_value, use_clip, clip_lo, clip_hi)
        except Exception:
            continue
        if validate_nontrivial_general(ops, rule, link_rule, structure, bias_policy, bias_value):
            return ops

    # 兜底：再随机尝试直至保证可算（有限步）
    for _ in range(5000):
        ops = [random.randint(lo, hi) for _ in range(need_len)]
        try:
            _ = compute_value(ops, rule, link_rule, structure, bias_policy, bias_value, use_clip, clip_lo, clip_hi)
            return ops
        except Exception:
            continue

    # 若仍失败，则抛出异常以便上层重新生成本题
    raise ValueError('failed to generate valid operands')


# ---------------------------
# 唯一解验证（高效）
# ---------------------------

def ensure_unique_answer(operands: List[int],
                         rule: Dict[str, Any],
                         link_rule: Dict[str, Any],
                         structure: str,
                         bias_policy: str,
                         bias_value: int,
                         use_clip: bool,
                         clip_lo: int,
                         clip_hi: int) -> bool:
    """
    唯一解验证：
    - 重复计算并与替代实现比对，确保一致与可重复。
    - 不做指数级搜索，时间复杂度线性。
    """
    try:
        v1 = compute_value(operands, rule, link_rule, structure, bias_policy, bias_value, use_clip, clip_lo, clip_hi)
        v2 = compute_value(operands, rule, link_rule, structure, bias_policy, bias_value, use_clip, clip_lo, clip_hi)

        def alt_eval() -> int:
            alt_state = [1]
            use_bias = (structure == 'left_fold_bias')
            use_clip_effective = (structure == 'left_fold_bias') and use_clip
            if structure in ('pair_chain', 'pair_chain_dual'):
                n = len(operands) // 2
                pair_vals = []
                for i in range(n):
                    res, is_add = compute_op(operands[2 * i], operands[2 * i + 1], rule)
                    if use_bias:
                        res = _apply_bias(res, is_add, bias_policy, bias_value, alt_state)
                    if use_clip_effective:
                        res = _clip_if_needed(res, use_clip_effective, clip_lo, clip_hi)
                    pair_vals.append(res)
                used_rule = rule if structure == 'pair_chain' else link_rule
                acc = pair_vals[0]
                for y in pair_vals[1:]:
                    acc, is_add = compute_op(acc, y, used_rule)
                    if use_bias:
                        acc = _apply_bias(acc, is_add, bias_policy, bias_value, alt_state)
                    if use_clip_effective:
                        acc = _clip_if_needed(acc, use_clip_effective, clip_lo, clip_hi)
                return acc
            else:
                acc = operands[0]
                for y in operands[1:]:
                    acc, is_add = compute_op(acc, y, rule)
                    if use_bias:
                        acc = _apply_bias(acc, is_add, bias_policy, bias_value, alt_state)
                    if use_clip_effective:
                        acc = _clip_if_needed(acc, use_clip_effective, clip_lo, clip_hi)
                return acc

        v3 = alt_eval()
        return (v1 == v2) and (v1 == v3)
    except Exception:
        return False


# ---------------------------
# 答案格式化
# ---------------------------

def format_answer(ans: int) -> str:
    """
    将答案严格格式化为 [[整数]]，避免出现多余花括号。
    """
    return f'[[{ans}]]'