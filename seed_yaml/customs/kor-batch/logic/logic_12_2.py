# logic_12_15.py
import random
import time
import inspect
import re
from itertools import product

# ---------- Vocabulary generator ----------

def gen_vocab() -> dict:
    """
    生成同义词词汇表，保证题干与候选文本一致使用。
    返回:
      {
        'forb': '禁止' 等,
        'perm': '允许' 等,
        'ought': '应当' 等,
        'notperm': '不允许' 等,
        'notforb': '不禁止' 等
      }
    """
    forb_words = ['禁止', '不准', '禁行']
    perm_words = ['允许', '许可', '准许']
    ought_words = ['应当', '应该', '应予']
    notperm_words = ['不允许', '不准许', '不许可']
    notforb_words = ['不禁止', '未禁止', '不加禁止']
    vocab = {
        'forb': random.choice(forb_words),
        'perm': random.choice(perm_words),
        'ought': random.choice(ought_words),
        'notperm': random.choice(notperm_words),
        'notforb': random.choice(notforb_words),
    }
    return vocab

def _fetch_from_caller(var_names):
    """
    从调用栈上一层抓取需要的变量（优先 locals，其次 globals）。
    返回字典 {name: value}
    """
    data = {}
    frame = inspect.currentframe()
    try:
        caller = frame.f_back if frame is not None else None
        for n in var_names:
            if caller is None:
                continue
            if n in caller.f_locals:
                data[n] = caller.f_locals[n]
            elif n in caller.f_globals:
                data[n] = caller.f_globals[n]
    finally:
        del frame
    return data

# ---------- Core generators ----------

def gen_p_name() -> str:
    """
    生成命题p的自然语言短语，例如 比赛中故意犯规 考场内作弊 城市道路上闯红灯 等。
    返回中文字符串。
    """
    domains = [
        ('体育竞赛', '比赛中', ['故意犯规', '干扰对手', '使用违禁药物', '消极比赛']),
        ('考试管理', '考场内', ['作弊', '携带电子设备', '替考']),
        ('交通规则', '城市道路上', ['闯红灯', '逆行', '超速']),
        ('实验室安全', '实验室内', ['未经许可操作高压设备', '未佩戴防护装备', '擅自带出试剂']),
        ('公司制度', '工作中', ['擅自泄露机密', '旷工', '私自篡改数据']),
        ('公共场所', '公共场所内', ['吸烟', '破坏公共设施', '随地吐痰']),
        ('网络行为', '网络平台上', ['恶意攻击他人', '散布谣言', '泄露他人隐私'])
    ]
    dom, place, acts = random.choice(domains)
    act = random.choice(acts)
    return f'{place}{act}'

def build_env_desc(include_perm_def: bool,
                   include_ought_to_perm: bool,
                   include_forb_eq_ought_not: bool,
                   vocab: dict) -> str:
    """
    构造环境与语义映射的中文描述，使用同义词与分号分隔。
    公开以下约束：
      - 记号约定：非p 表示 p 的否定
      - 规范一致性：不可同时应当p与应当非p
      - 基础冲突约束：不可同时允许p与禁止p
      - 依开关展示：F(p)↔O(¬p), O(x)→P(x), P(x)↔¬F(x) 与 F(x)↔¬P(x) 的开启或关闭状态
    """
    parts = []
    parts.append('记号约定 非p表示对p的否定')
    parts.append(f'规范一致性 不存在同时{vocab["ought"]}p与{vocab["ought"]}非p')
    parts.append(f'基础冲突约束 不存在同时{vocab["perm"]}p与{vocab["forb"]}p')
    if include_forb_eq_ought_not:
        parts.append(f'{vocab["forb"]}p等价于{vocab["ought"]}非p')
    else:
        parts.append(f'{vocab["forb"]}p与{vocab["ought"]}非p可能不同步')
    if include_ought_to_perm:
        parts.append(f'{vocab["ought"]}蕴含{vocab["perm"]}')
    else:
        parts.append(f'{vocab["ought"]}不必然蕴含{vocab["perm"]}')
    if include_perm_def:
        # 同时公开两对等价关系，保证与代码一致
        parts.append(f'{vocab["perm"]}p等价于{vocab["notforb"]}p 且 {vocab["forb"]}p等价于{vocab["notperm"]}p')
    else:
        parts.append(f'{vocab["perm"]}与{vocab["notforb"]}不必然等价 且 {vocab["forb"]}与{vocab["notperm"]}不必然等价')
    return '；'.join(parts)

def build_rel_def_text(rel_symbols: dict) -> str:
    """
    关系编码定义文本：A 矛盾、B 相容、C 蕴含、D 等价。
    用于题面解释，减少歧义。
    """
    syms = rel_symbols.get('symbols', {'A': 'A', 'B': 'B', 'C': 'C', 'D': 'D'})
    a = f'A.{syms["A"]}表示矛盾 指在题目环境下二者不可能同时为真'
    b = f'B.{syms["B"]}表示相容 指存在一致赋值使二者可以同时为真'
    c = f'C.{syms["C"]}表示蕴含 指在任意一致赋值下若左式为真则右式必为真'
    d = f'D.{syms["D"]}表示等价 指在任意一致赋值下两式真假完全一致'
    return '；'.join([a, b, c, d])

def _derive_closure(premise_kind: str,
                    include_perm_def: bool,
                    include_ought_to_perm: bool,
                    include_forb_eq_ought_not: bool) -> dict:
    """
    在给定环境公理下，从前提出发闭包推演各陈述的可得性。
    跟踪以下布尔状态：
      F_p, O_not_p, P_p, not_P_p, P_not_p, F_not_p, O_p, not_F_p
    """
    st = {
        'F_p': False,
        'O_not_p': False,
        'P_p': False,
        'not_P_p': False,
        'P_not_p': False,
        'F_not_p': False,
        'O_p': False,
        'not_F_p': False
    }

    if premise_kind == 'F':
        st['F_p'] = True
    elif premise_kind == 'Onot':
        st['O_not_p'] = True
    elif premise_kind == 'notP':
        st['not_P_p'] = True
    elif premise_kind == 'P':
        st['P_p'] = True
    elif premise_kind == 'O':
        st['O_p'] = True
    elif premise_kind == 'notF':
        st['not_F_p'] = True

    changed = True
    while changed:
        changed = False
        before = st.copy()

        # F(p) <-> O(~p)
        if include_forb_eq_ought_not:
            if st['F_p'] and not st['O_not_p']:
                st['O_not_p'] = True
            if st['O_not_p'] and not st['F_p']:
                st['F_p'] = True

        # O(x) -> P(x)
        if include_ought_to_perm:
            if st['O_p'] and not st['P_p']:
                st['P_p'] = True
            if st['O_not_p'] and not st['P_not_p']:
                st['P_not_p'] = True

        # P(x) <-> ¬F(x) 及 F(x) <-> ¬P(x)
        if include_perm_def:
            if st['P_p'] and not st['not_F_p']:
                st['not_F_p'] = True
            if st['not_F_p'] and not st['P_p']:
                st['P_p'] = True
            if st['F_p'] and not st['not_P_p']:
                st['not_P_p'] = True
            if st['not_P_p'] and not st['F_p']:
                st['F_p'] = True

        if st != before:
            changed = True

    return st

def _derive_steps(premise_kind: str,
                  include_perm_def: bool,
                  include_ought_to_perm: bool,
                  include_forb_eq_ought_not: bool):
    """
    计算各结论的最小推导步数（从前提出发），未可推出记为 None。
    """
    tags = ['F_p', 'O_not_p', 'P_p', 'not_P_p', 'P_not_p', 'F_not_p', 'O_p', 'not_F_p']
    st = {t: False for t in tags}
    steps = {t: None for t in tags}

    seed_map = {
        'F': 'F_p',
        'Onot': 'O_not_p',
        'notP': 'not_P_p',
        'P': 'P_p',
        'O': 'O_p',
        'notF': 'not_F_p'
    }
    if premise_kind in seed_map:
        st[seed_map[premise_kind]] = True
        steps[seed_map[premise_kind]] = 0

    def add(tag_from, tag_to):
        if not st[tag_from]:
            return False
        new_step = (steps[tag_from] + 1) if steps[tag_from] is not None else None
        if new_step is None:
            return False
        updated = False
        if not st[tag_to]:
            st[tag_to] = True
            steps[tag_to] = new_step
            updated = True
        else:
            if steps[tag_to] is None or new_step < steps[tag_to]:
                steps[tag_to] = new_step
                updated = True
        return updated

    changed = True
    while changed:
        changed = False

        # F(p) <-> O(~p)
        if include_forb_eq_ought_not:
            if add('F_p', 'O_not_p'):
                changed = True
            if add('O_not_p', 'F_p'):
                changed = True

        # O(x) -> P(x)
        if include_ought_to_perm:
            if add('O_p', 'P_p'):
                changed = True
            if add('O_not_p', 'P_not_p'):
                changed = True

        # P(x) <-> ¬F(x)，以及 F(p) <-> ¬P(p)
        if include_perm_def:
            if add('P_p', 'not_F_p'):
                changed = True
            if add('not_F_p', 'P_p'):
                changed = True
            if add('F_p', 'not_P_p'):
                changed = True
            if add('not_P_p', 'F_p'):
                changed = True

    return st, steps

def choose_env_flags() -> dict:
    """
    强化版环境开关选择：
      - 至少两个为 True
      - 必须包含 include_perm_def == True
      - 至少包含 include_ought_to_perm 或 include_forb_eq_ought_not 为 True
      - 在上述前提下，需保证存在某前提可推出步数≥2的正确结论
    """
    kinds = ['F', 'Onot', 'notP', 'P', 'O', 'notF']
    id2tag = {1: 'not_P_p', 2: 'P_not_p', 3: 'O_not_p', 4: 'F_p', 5: 'P_p', 6: 'O_p', 7: 'not_F_p'}
    while True:
        flags = {
            'include_perm_def': random.choice([True, False]),
            'include_ought_to_perm': random.choice([True, False]),
            'include_forb_eq_ought_not': random.choice([True, False])
        }
        # 至少两个为真，且必须包含 perm_def，并至少包含另外两个之一
        if sum(1 for v in flags.values() if v) < 2:
            continue
        if not flags['include_perm_def']:
            continue
        if not (flags['include_ought_to_perm'] or flags['include_forb_eq_ought_not']):
            continue
        # 预检是否存在多步必然结论
        ok_multi = False
        for pk in kinds:
            st, steps = _derive_steps(pk, flags['include_perm_def'], flags['include_ought_to_perm'], flags['include_forb_eq_ought_not'])
            for t in id2tag.values():
                if st.get(t, False) and (steps.get(t) is not None) and (steps[t] >= 2):
                    ok_multi = True
                    break
            if ok_multi:
                break
        if ok_multi:
            return flags

def pick_premise_kind() -> str:
    """
    自适应选择前提种类，优先保证在当前环境下存在至少一条两步及以上的必然推出结论。
    若无法保证，则退回随机选择，维持题型多样性。
    """
    env = _fetch_from_caller(['include_perm_def', 'include_ought_to_perm', 'include_forb_eq_ought_not'])
    include_perm_def = env.get('include_perm_def', False)
    include_ought_to_perm = env.get('include_ought_to_perm', False)
    include_forb_eq_ought_not = env.get('include_forb_eq_ought_not', False)

    kinds = ['F', 'Onot', 'notP', 'P', 'O', 'notF']
    seed_map = {'F': 'F_p', 'Onot': 'O_not_p', 'notP': 'not_P_p', 'P': 'P_p', 'O': 'O_p', 'notF': 'not_F_p'}
    id2tag = {1: 'not_P_p', 2: 'P_not_p', 3: 'O_not_p', 4: 'F_p', 5: 'P_p', 6: 'O_p', 7: 'not_F_p'}

    candidates = []
    for pk in kinds:
        st, steps = _derive_steps(pk, include_perm_def, include_ought_to_perm, include_forb_eq_ought_not)
        seed_tag = seed_map.get(pk)
        ok = False
        for tag in id2tag.values():
            if tag == seed_tag:
                continue
            if st.get(tag, False) and steps.get(tag, None) is not None and steps[tag] >= 2:
                ok = True
                break
        if ok:
            candidates.append(pk)
    if candidates:
        return random.choice(candidates)
    return random.choice(kinds)

def premise_to_text(premise_kind: str, p_name: str, vocab: dict) -> str:
    """
    将前提种类转为中文文本，使用同义词。
    """
    if premise_kind == 'F':
        return f'{vocab["forb"]}{p_name}'
    if premise_kind == 'Onot':
        return f'{vocab["ought"]}非{p_name}'
    if premise_kind == 'notP':
        return f'{vocab["notperm"]}{p_name}'
    if premise_kind == 'P':
        return f'{vocab["perm"]}{p_name}'
    if premise_kind == 'O':
        return f'{vocab["ought"]}{p_name}'
    if premise_kind == 'notF':
        return f'{vocab["notforb"]}{p_name}'
    return f'{vocab["forb"]}{p_name}'

# ---------- Q1 bank generation and solving ----------

def gen_q1_bank(premise_kind: str,
                p_name: str,
                include_perm_def: bool,
                include_ought_to_perm: bool,
                include_forb_eq_ought_not: bool,
                vocab: dict) -> dict:
    """
    生成Q1的候选公式库，并保证：
      - 正确项非空且不等于全集
      - 至少包含一条两步及以上的必然推出
    固定编号模板：
      1: 前提蕴含不允许p           -> not_P_p
      2: 前提蕴含允许非p           -> P_not_p
      3: 前提蕴含应当非p           -> O_not_p
      4: 前提蕴含禁止p             -> F_p
      5: 前提蕴含允许p             -> P_p
      6: 前提蕴含应当p             -> O_p
      7: 前提蕴含不禁止p           -> not_F_p
    """
    st = _derive_closure(premise_kind, include_perm_def, include_ought_to_perm, include_forb_eq_ought_not)
    st2, steps = _derive_steps(premise_kind, include_perm_def, include_ought_to_perm, include_forb_eq_ought_not)

    id2tag = {1: 'not_P_p', 2: 'P_not_p', 3: 'O_not_p', 4: 'F_p', 5: 'P_p', 6: 'O_p', 7: 'not_F_p'}
    def get_step(i):
        tag = id2tag.get(i, None)
        if tag is None:
            return None
        return steps.get(tag, None)

    full_items = [
        (1, f'前提蕴含{vocab["notperm"]}{p_name}', st['not_P_p']),
        (2, f'前提蕴含{vocab["perm"]}非{p_name}', st['P_not_p']),
        (3, f'前提蕴含{vocab["ought"]}非{p_name}', st['O_not_p']),
        (4, f'前提蕴含{vocab["forb"]}{p_name}', st['F_p']),
        (5, f'前提蕴含{vocab["perm"]}{p_name}', st['P_p']),
        (6, f'前提蕴含{vocab["ought"]}{p_name}', st['O_p']),
        (7, f'前提蕴含{vocab["notforb"]}{p_name}', st['not_F_p'])
    ]

    premise2id = {'notP': 1, 'P': 5, 'Onot': 3, 'F': 4, 'O': 6, 'notF': 7}
    exclude_id = premise2id.get(premise_kind, None)
    filtered = [item for item in full_items if item[0] != exclude_id]

    def try_build(pool):
        for _ in range(200):
            k = random.choice([4, 5, 6]) if len(pool) >= 6 else min(len(pool), random.choice([4, 5]))
            if k < 4:
                k = len(pool)
            chosen = random.sample(pool, k)
            chosen.sort(key=lambda x: x[0])
            ids = [i for i, _, _ in chosen]
            correct_ids = [i for i, _, truth in chosen if truth]
            multi_step_ok = any((get_step(i) is not None and get_step(i) >= 2) for i in correct_ids)
            if 0 < len(correct_ids) < len(ids) and multi_step_ok:
                text = '；'.join([f'{i}. {desc}' for i, desc, _ in chosen])
                return {'text': text, 'ids': ids, 'correct_ids': sorted(correct_ids)}
        return None

    # 强制构造包含多步正确项的候选集
    def build_force_with_ms(force_pool, fallback_pool):
        # 在给定池中找多步且为真的候选
        ms_candidates = [item for item in force_pool if item[2] and (get_step(item[0]) is not None and get_step(item[0]) >= 2)]
        if not ms_candidates:
            # 回退到全集
            ms_candidates = [item for item in fallback_pool if item[2] and (get_step(item[0]) is not None and get_step(item[0]) >= 2)]
            force_pool = fallback_pool[:]
        if not ms_candidates:
            # 理论上不应发生（因为前面选择了具备多步潜力的前提与环境），若发生则退化为尽量非平凡
            chosen = sorted(force_pool, key=lambda x: x[0])
            ids = [i for i, _, _ in chosen]
            correct_ids = [i for i, _, truth in chosen if truth]
            text = '；'.join([f'{i}. {desc}' for i, desc, _ in chosen])
            return {'text': text, 'ids': ids, 'correct_ids': sorted(correct_ids)}
        base = random.choice(ms_candidates)
        rest_pool = [x for x in force_pool if x != base]
        # 目标长度 4-6
        max_len = 6 if len(force_pool) >= 6 else min(5, len(force_pool))
        target_len = random.choice([4, 5, 6]) if max_len >= 6 else max(4, max_len)
        # 保证至少一个错误项
        wrong_rest = [x for x in rest_pool if not x[2]]
        chosen = [base]
        if wrong_rest:
            chosen.append(random.choice(wrong_rest))
        # 补齐其余项
        remain_pool = [x for x in rest_pool if x not in chosen]
        if len(chosen) < target_len and remain_pool:
            add_num = min(target_len - len(chosen), len(remain_pool))
            chosen += random.sample(remain_pool, add_num)
        # 若最终仍不足 4 项（极小池），则并不强求数量下限，但保持非平凡
        chosen = sorted(chosen, key=lambda x: x[0])
        ids = [i for i, _, _ in chosen]
        correct_ids = [i for i, _, truth in chosen if truth]
        # 若仍然出现平凡（全部正确或全部错误），则强行替换一个元素以打破平凡
        if len(correct_ids) == 0 or len(correct_ids) == len(ids):
            # 从全集中找与当前集合差异较大的元素替换
            universe = [x for x in fallback_pool if x not in chosen]
            adjust_pool = [x for x in universe if x[2] != (len(correct_ids) == len(ids))]
            if adjust_pool:
                # 替换最后一项
                chosen = chosen[:-1] + [random.choice(adjust_pool)]
                chosen = sorted(chosen, key=lambda x: x[0])
                ids = [i for i, _, _ in chosen]
                correct_ids = [i for i, _, truth in chosen if truth]
        text = '；'.join([f'{i}. {desc}' for i, desc, _ in chosen])
        return {'text': text, 'ids': ids, 'correct_ids': sorted(correct_ids)}

    bank = None
    has_true_excluding_premise = any(truth for i, _, truth in filtered)
    if has_true_excluding_premise:
        bank = try_build(filtered)
    if bank is None:
        bank = try_build(full_items)

    # 兜底一次：强制包含多步正确项
    if (bank is None) or (not any((get_step(i) is not None and get_step(i) >= 2) for i in bank.get('correct_ids', []))):
        bank = build_force_with_ms(filtered, full_items)

    return bank

def infer_formulas(*args):
    """
    兼容两种调用方式：
    1) infer_formulas(premise_kind, include_perm_def, include_ought_to_perm, include_forb_eq_ought_not, q1_bank)
    2) infer_formulas(p_name)  # 退化调用，需从调用环境抓取其余变量；若缺少 q1_bank 则重建
    返回：'[[id1,id2,...]]'
    """
    if len(args) == 5:
        premise_kind, include_perm_def, include_ought_to_perm, include_forb_eq_ought_not, q1_bank = args
        st = _derive_closure(premise_kind, include_perm_def, include_ought_to_perm, include_forb_eq_ought_not)
        truth_map = {
            1: st['not_P_p'],
            2: st['P_not_p'],
            3: st['O_not_p'],
            4: st['F_p'],
            5: st['P_p'],
            6: st['O_p'],
            7: st['not_F_p']
        }
        ids = q1_bank.get('ids', [])
        correct = [i for i in ids if truth_map.get(i, False)]
        correct.sort()
        return '[[' + ','.join(str(i) for i in correct) + ']]'

    if len(args) == 1:
        p_name = args[0]
        needed = ['premise_kind', 'include_perm_def', 'include_ought_to_perm', 'include_forb_eq_ought_not', 'q1_bank', 'vocab']
        env = _fetch_from_caller(needed)
        if 'q1_bank' not in env:
            missing = [x for x in ['premise_kind', 'include_perm_def', 'include_ought_to_perm', 'include_forb_eq_ought_not'] if x not in env]
            if missing:
                raise ValueError(f'infer_formulas 缺少必要环境变量: {missing}')
            vocab = env.get('vocab', gen_vocab())
            env['q1_bank'] = gen_q1_bank(env['premise_kind'], p_name, env['include_perm_def'],
                                         env['include_ought_to_perm'], env['include_forb_eq_ought_not'], vocab)
        st = _derive_closure(env['premise_kind'], env['include_perm_def'], env['include_ought_to_perm'], env['include_forb_eq_ought_not'])
        truth_map = {
            1: st['not_P_p'],
            2: st['P_not_p'],
            3: st['O_not_p'],
            4: st['F_p'],
            5: st['P_p'],
            6: st['O_p'],
            7: st['not_F_p']
        }
        ids = env['q1_bank'].get('ids', [])
        correct = [i for i in ids if truth_map.get(i, False)]
        correct.sort()
        return '[[' + ','.join(str(i) for i in correct) + ']]'

    raise TypeError('infer_formulas 参数不匹配，需 5 个参数或 1 个参数')

# ---------- Relation symbols ----------

def gen_relation_symbols() -> dict:
    """
    随机生成关系编码符号集，并返回文本解释。
    关系编码始终为 A/B/C/D，但符号形态可变。
    """
    symbol_sets = [
        {'A': '*', 'B': 'x', 'C': '@', 'D': '%'},
        {'A': '×', 'B': '○', 'C': '→', 'D': '≡'},
        {'A': '●', 'B': '◇', 'C': '⇒', 'D': '↔'},
        {'A': '✖', 'B': '✔', 'C': '⇒', 'D': '≡'},
        {'A': '⊗', 'B': '△', 'C': '→', 'D': '↔'}
    ]
    syms = random.choice(symbol_sets)
    text = f"A.{syms['A']}表示矛盾 B.{syms['B']}表示相容 C.{syms['C']}表示蕴含 D.{syms['D']}表示等价"
    return {'symbols': syms, 'text': text}

# ---------- Consistent assignment enumeration and classification ----------

def _iter_consistent_assignments(include_perm_def: bool,
                                 include_ought_to_perm: bool,
                                 include_forb_eq_ought_not: bool,
                                 time_limit_sec: float = 180.0):
    """
    显式枚举满足环境公理的一致赋值，限时保护。
    返回生成器，元素为状态字典。
    """
    start = time.time()
    keys = ['F_p', 'O_not_p', 'P_p', 'not_P_p', 'P_not_p', 'F_not_p', 'O_p', 'not_F_p']
    for bits in product([False, True], repeat=len(keys)):
        if time.time() - start > time_limit_sec:
            break
        st = dict(zip(keys, bits))

        # 一致性：不可同时 O(p) 与 O(¬p)
        if st['O_p'] and st['O_not_p']:
            continue

        # F(p) <-> O(¬p)
        if include_forb_eq_ought_not and (st['F_p'] != st['O_not_p']):
            continue

        # O(x) -> P(x)
        if include_ought_to_perm and ((st['O_p'] and not st['P_p']) or (st['O_not_p'] and not st['P_not_p'])):
            continue

        # P(x) <-> ¬F(x)
        if include_perm_def:
            if st['P_p'] != st['not_F_p']:
                continue
            if st['not_P_p'] != st['F_p']:
                continue

        # 基础冲突约束：若 P_p 与 F_p 同真则排除
        if st['P_p'] and st['F_p']:
            continue

        yield st

def _expr_eval(tag: str, st: dict) -> bool:
    """
    将内部标签映射为状态取值。
    """
    return bool(st.get(tag, False))

def classify_relation_case(l_tag: str,
                           r_tag: str,
                           include_perm_def: bool,
                           include_ought_to_perm: bool,
                           include_forb_eq_ought_not: bool) -> str:
    """
    对给定左右表达式标签进行关系分类，返回 'A'/'B'/'C'/'D'。
    """
    models = list(_iter_consistent_assignments(include_perm_def, include_ought_to_perm, include_forb_eq_ought_not))
    if not models:
        return 'A'

    eq_all = True
    implies_all = True
    can_both_true = False

    for st in models:
        lv = _expr_eval(l_tag, st)
        rv = _expr_eval(r_tag, st)
        if lv != rv:
            eq_all = False
        if lv and not rv:
            implies_all = False
        if lv and rv:
            can_both_true = True

    if eq_all:
        return 'D'
    if implies_all:
        return 'C'
    if not can_both_true:
        return 'A'
    return 'B'

# ---------- Q2 relation case generation and solving ----------

def gen_relation_case(p_name: str,
                      include_perm_def: bool,
                      include_ought_to_perm: bool,
                      include_forb_eq_ought_not: bool,
                      vocab: dict,
                      rel_symbols: dict) -> dict:
    """
    依据当前环境优先生成需要多步链条的命题对；若不可行再降级到单步或一致性冲突对。
    返回:
      {
        'left': '...文本...',
        'right': '...文本...',
        'code': 'A'/'B'/'C'/'D',
        'l_tag': '标签',
        'r_tag': '标签'
      }
    """
    builders = []

    if include_forb_eq_ought_not and include_ought_to_perm:
        builders.append(('C',
                         lambda: (f'{vocab["forb"]}{p_name}', f'{vocab["perm"]}非{p_name}', 'F_p', 'P_not_p')))

    if include_perm_def:
        builders.append(('D',
                         lambda: (f'{vocab["perm"]}{p_name}', f'{vocab["notforb"]}{p_name}', 'P_p', 'not_F_p')))

    if include_ought_to_perm:
        builders.append(('C',
                         lambda: (f'{vocab["ought"]}{p_name}', f'{vocab["perm"]}{p_name}', 'O_p', 'P_p')))

    if include_forb_eq_ought_not:
        builders.append(('D',
                         lambda: (f'{vocab["ought"]}非{p_name}', f'{vocab["forb"]}{p_name}', 'O_not_p', 'F_p')))

    if include_perm_def:
        builders.append(('A',
                         lambda: (f'{vocab["forb"]}{p_name}', f'{vocab["perm"]}{p_name}', 'F_p', 'P_p')))

    builders.append(('A',
                     lambda: (f'{vocab["ought"]}{p_name}', f'{vocab["ought"]}非{p_name}', 'O_p', 'O_not_p')))

    for code_hint, builder in builders:
        l_txt, r_txt, l_tag, r_tag = builder()
        cls = classify_relation_case(l_tag, r_tag, include_perm_def, include_ought_to_perm, include_forb_eq_ought_not)
        if cls == code_hint:
            return {'left': l_txt, 'right': r_txt, 'code': cls, 'l_tag': l_tag, 'r_tag': r_tag}

    l_txt = f'{vocab["ought"]}{p_name}'
    r_txt = f'{vocab["ought"]}非{p_name}'
    return {'left': l_txt, 'right': r_txt, 'code': 'A', 'l_tag': 'O_p', 'r_tag': 'O_not_p'}

def relation_between_forbidden_and_permitted(*args):
    """
    兼容两种调用方式：
    1) relation_between_forbidden_and_permitted(rel_case, include_perm_def, include_ought_to_perm, include_forb_eq_ought_not)
    2) relation_between_forbidden_and_permitted(rel_case)
    返回：'[[A]]' 或 '[[B]]' 或 '[[C]]' 或 '[[D]]'
    """
    if len(args) == 4:
        rel_case, include_perm_def, include_ought_to_perm, include_forb_eq_ought_not = args
    elif len(args) == 1:
        rel_case = args[0]
        env = _fetch_from_caller(['include_perm_def', 'include_ought_to_perm', 'include_forb_eq_ought_not'])
        missing = [x for x in ['include_perm_def', 'include_ought_to_perm', 'include_forb_eq_ought_not'] if x not in env]
        if missing:
            raise ValueError(f'relation_between_forbidden_and_permitted 缺少必要环境变量: {missing}')
        include_perm_def = env['include_perm_def']
        include_ought_to_perm = env['include_ought_to_perm']
        include_forb_eq_ought_not = env['include_forb_eq_ought_not']
    else:
        raise TypeError('relation_between_forbidden_and_permitted 参数不匹配，需 4 个参数或 1 个参数')

    l_tag = rel_case.get('l_tag', None)
    r_tag = rel_case.get('r_tag', None)
    code = rel_case.get('code', 'A')
    if l_tag and r_tag:
        cls = classify_relation_case(l_tag, r_tag, include_perm_def, include_ought_to_perm, include_forb_eq_ought_not)
        code = cls
    return f'[[{code}]]'

# ---------- Validation utilities (format and instance) ----------

def is_valid_bracket_list(s: str) -> bool:
    """
    校验形如 [[1,2,3]] 或 [[1]]；不允许空列表；必须严格升序且无空格。
    """
    if not isinstance(s, str):
        return False
    if not re.fullmatch(r'\[\[(\d+(,\d+)*)\]\]', s):
        return False
    nums = list(map(int, s[2:-2].split(',')))
    return all(nums[i] < nums[i+1] for i in range(len(nums)-1))

def is_valid_bracket_list_over_ids(s: str, ids) -> bool:
    """
    加强版校验：在 is_valid_bracket_list 基础上，要求所有编号均来自给定候选集 ids。
    """
    if not is_valid_bracket_list(s):
        return False
    try:
        nums = list(map(int, s[2:-2].split(',')))
    except Exception:
        return False
    id_set = set(ids) if isinstance(ids, (list, tuple, set)) else set()
    return all(n in id_set for n in nums)

def is_valid_rel_code(s: str) -> bool:
    """
    校验关系答案格式 [[A]]/[[B]]/[[C]]/[[D]]
    """
    return isinstance(s, str) and s in ('[[A]]', '[[B]]', '[[C]]', '[[D]]')

def validate_instance(q1_bank: dict,
                      rel_case: dict,
                      include_perm_def: bool = None,
                      include_ought_to_perm: bool = None,
                      include_forb_eq_ought_not: bool = None,
                      premise_kind: str = None) -> bool:
    """
    内部实例校验（不抛异常，返回布尔）：
      - Q1 候选集非平凡：ids 非空，正确集合（基于当前环境实时计算）非空且非全集
      - 至少两个环境开关为 True
      - 正确选项中至少存在一项需要两步及以上推理（步数≥2）
      - Q2 关系对可判且分类结果属于 A/B/C/D
    支持显式传入环境标志与 premise_kind；若未传入则尝试从调用环境抓取。
    """
    try:
        if not isinstance(q1_bank, dict) or not isinstance(rel_case, dict):
            return False

        ids = q1_bank.get('ids', [])
        if not ids:
            return False

        if include_perm_def is None or include_ought_to_perm is None or include_forb_eq_ought_not is None:
            env = _fetch_from_caller(['include_perm_def', 'include_ought_to_perm', 'include_forb_eq_ought_not'])
            for k in ['include_perm_def', 'include_ought_to_perm', 'include_forb_eq_ought_not']:
                if k not in env:
                    return False
            include_perm_def = env['include_perm_def']
            include_ought_to_perm = env['include_ought_to_perm']
            include_forb_eq_ought_not = env['include_forb_eq_ought_not']

        if premise_kind is None:
            env2 = _fetch_from_caller(['premise_kind'])
            if 'premise_kind' not in env2:
                return False
            premise_kind = env2['premise_kind']

        # 基于当前环境实时计算正确集合与步数
        st, steps = _derive_steps(premise_kind, include_perm_def, include_ought_to_perm, include_forb_eq_ought_not)
        cl = _derive_closure(premise_kind, include_perm_def, include_ought_to_perm, include_forb_eq_ought_not)
        id2tag = {1: 'not_P_p', 2: 'P_not_p', 3: 'O_not_p', 4: 'F_p', 5: 'P_p', 6: 'O_p', 7: 'not_F_p'}
        correct = [i for i in ids if cl.get(id2tag.get(i, ''), False)]
        if not correct or len(correct) >= len(ids):
            return False

        multi_step_ok = False
        for cid in correct:
            tag = id2tag.get(cid, None)
            if tag and steps.get(tag, None) is not None and steps[tag] >= 2:
                multi_step_ok = True
                break
        if not multi_step_ok:
            return False

        # 环境开关至少两项为 True
        on_cnt = sum([1 if include_perm_def else 0,
                      1 if include_ought_to_perm else 0,
                      1 if include_forb_eq_ought_not else 0])
        if on_cnt < 2:
            return False

        # Q2 关系对可判且结果在 A/B/C/D
        l_tag = rel_case.get('l_tag')
        r_tag = rel_case.get('r_tag')
        if not l_tag or not r_tag:
            return False
        calc = classify_relation_case(l_tag, r_tag, include_perm_def, include_ought_to_perm, include_forb_eq_ought_not)
        if calc not in ('A', 'B', 'C', 'D'):
            return False
        return True
    except Exception:
        return False