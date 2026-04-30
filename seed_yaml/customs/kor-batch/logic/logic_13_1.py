# logic_13_17.py
# -*- coding: utf-8 -*-
import random
from itertools import combinations

# --------------------------
# 基础解析与关系判定（匹配题面语义）
# --------------------------
def _parse_GF_literal(s):
    """
    解析仅由 G 或 F 加上可选否定符号 ¬ 与单字母命题变元构成的公式。
    支持：Gp, G¬x, Fp, F¬x
    返回 (op, neg, var)，其中 op in {'G','F'}, neg 为布尔，var 为单字符变元。
    """
    if not isinstance(s, str):
        raise ValueError("formula must be a string")
    t = s.strip().replace(" ", "")
    if len(t) < 2:
        raise ValueError("bad formula: {}".format(s))
    op = t[0]
    if op not in ("G", "F"):
        raise ValueError("only G and F supported, got: {}".format(s))
    body = t[1:]
    neg = False
    if body.startswith("¬"):
        neg = True
        body = body[1:]
    if len(body) != 1 or not body.isalpha():
        raise ValueError("only single-letter propositional variables supported: {}".format(s))
    var = body
    return op, neg, var


def classify_relation(formula1, formula2):
    """
    返回四类关系编码：
    A：等价  B：矛盾  C：蕴涵  D：独立
    判定规则：
    - 文本完全一致则等价A
    - 同一变元时：
      * 若一式为G另一式为F且否定性相同则蕴涵C（Gx 对 Fx；G¬x 对 F¬x）
      * 若一式为G另一式为F且否定性相反则矛盾B（Gx 对 F¬x；G¬x 对 Fx）
      * 若两式均为G且否定性相反则矛盾B（Gx 对 G¬x）
    - 不同变元视为独立D
    - 其余未列情况均视为独立D
    """
    if formula1.strip().replace(" ", "") == formula2.strip().replace(" ", ""):
        return "A"

    op1, neg1, v1 = _parse_GF_literal(formula1)
    op2, neg2, v2 = _parse_GF_literal(formula2)

    if v1 != v2:
        return "D"

    if op1 == "G" and op2 == "G" and (neg1 != neg2):
        return "B"

    if (op1 == "G" and not neg1 and op2 == "F" and neg2) or \
       (op1 == "F" and neg1 and op2 == "G" and not neg2) or \
       (op1 == "G" and neg1 and op2 == "F" and not neg2) or \
       (op1 == "F" and not neg1 and op2 == "G" and neg2):
        return "B"

    if (op1 == "G" and op2 == "F" and neg1 == neg2) or \
       (op2 == "G" and op1 == "F" and neg1 == neg2):
        return "C"

    return "D"

# --------------------------
# 逆向构造：按目标标签生成公式对
# --------------------------
def _make_formula(op, neg, var):
    return f"{op}{'¬' if neg else ''}{var}"

def gen_var_list(n):
    """
    随机生成 n 个不同的小写字母作为命题变元名。
    """
    pool = list("abcdefghijklmnopqrstuvwxyz")
    if n > len(pool):
        n = len(pool)
    return random.sample(pool, n)

def build_pair_for_label(label, vars_list):
    """
    根据目标标签构造一对满足该标签的公式。
    返回 (f1, f2) 两个字符串。
    """
    if label not in ("A", "B", "C", "D"):
        raise ValueError("label must be one of A/B/C/D")

    def pick_var():
        return random.choice(vars_list)

    if label == "A":
        v = pick_var()
        op = random.choice(["G", "F"])
        neg = random.choice([False, True])
        f = _make_formula(op, neg, v)
        return f, f

    if label == "B":
        v = pick_var()
        pattern = random.choice([0, 1, 2])
        if pattern == 0:
            f1 = _make_formula("G", False, v)
            f2 = _make_formula("F", True, v)
        elif pattern == 1:
            f1 = _make_formula("G", True, v)
            f2 = _make_formula("F", False, v)
        else:
            f1 = _make_formula("G", False, v)
            f2 = _make_formula("G", True, v)
        if random.random() < 0.5:
            return f2, f1
        return f1, f2

    if label == "C":
        v = pick_var()
        neg = random.choice([False, True])
        g = _make_formula("G", neg, v)
        f = _make_formula("F", neg, v)
        if random.random() < 0.5:
            return g, f
        else:
            return f, g

    v1 = pick_var()
    v2_candidates = [x for x in vars_list if x != v1]
    if v2_candidates and random.random() < 0.8:
        v2 = random.choice(v2_candidates)
        f1 = _make_formula(random.choice(["G", "F"]), random.choice([False, True]), v1)
        f2 = _make_formula(random.choice(["G", "F"]), random.choice([False, True]), v2)
        return f1, f2
    else:
        v = v1
        if random.random() < 0.5:
            f1 = _make_formula("F", False, v)
            f2 = _make_formula("F", True, v)
        else:
            op = random.choice(["G", "F"])
            f1 = _make_formula(op, False, v)
            f2 = _make_formula(op, False, v)
            if f1 == f2:
                f2 = _make_formula(op, True, v)
        return f1, f2

def gen_targets(pair_count, min_types=2):
    """
    生成长度为 pair_count 的标签序列，来自 {A,B,C,D}。
    保证至少 min_types 种类型出现；当 pair_count>=4 时，强制包含至少一个 B 与一个 C。
    """
    labels = ["A", "B", "C", "D"]
    res = [random.choice(labels) for _ in range(pair_count)]
    need = max(1, min(min_types, len(labels)))

    present = set(res)
    if pair_count >= need and len(present) < need:
        missing = [x for x in labels if x not in present]
        i = len(res) - 1
        for m in missing:
            if i < 0:
                break
            res[i] = m
            i -= 1
            if len(set(res)) >= need:
                break

    if pair_count >= 2 and len(set(res)) == 1:
        alt = random.choice([x for x in labels if x != res[0]])
        res[-1] = alt

    if pair_count >= 4:
        if "B" not in res:
            res[0] = "B"
        if "C" not in res:
            res[1] = "C"

    random.shuffle(res)
    return res

def gen_pairs_from_targets(targets, vars_list):
    """
    按目标标签列表批量生成公式对，并返回列表 [(f1,f2), ...]。
    用判定器自检，保证每对的分类与目标一致。
    """
    pairs = []
    for lab in targets:
        for _ in range(50):
            f1, f2 = build_pair_for_label(lab, vars_list)
            if classify_relation(f1, f2) == lab:
                if pairs and pairs[-1] == (f1, f2):
                    continue
                pairs.append((f1, f2))
                break
        else:
            f1, f2 = build_pair_for_label(lab, vars_list)
            pairs.append((f1, f2))
    return pairs

# --------------------------
# 文本渲染与答案计算、验证
# --------------------------
def render_pairs_text(pairs, and_word="与", group_prefix="第"):
    """
    渲染为多行：<前缀><i>组: f1 <连接词> f2
    例如：第1组: Gp 与 F¬p
    """
    lines = []
    for i, (f1, f2) in enumerate(pairs, start=1):
        lines.append(f"{group_prefix}{i}组: {f1} {and_word} {f2}")
    return "\n".join(lines)

def classify_pairs_batch(pairs):
    """
    对多组公式进行关系判定，返回形如 [[X1];[X2];...;[Xk]] 的固定格式答案字符串。
    """
    marks = [classify_relation(f1, f2) for (f1, f2) in pairs]
    return f"[[{'];['.join(marks)}]]"

def validate_generation(pairs):
    """
    生成阶段一致性校验：
    - 每对公式均可被解析
    - 判定结果属于 {A,B,C,D}
    - 至少出现两类不同关系（当组数>=2）
    - 当组数>=3 至少出现两个不同变元
    - 当组数>=4 至少出现四个不同变元（保证 q2 选项更自然）
    - 公式对不重复
    返回 True 表示通过。
    """
    valid = {"A", "B", "C", "D"}
    labs = []
    seen_pairs = set()
    var_set = set()
    for f1, f2 in pairs:
        op1, n1, v1 = _parse_GF_literal(f1)
        op2, n2, v2 = _parse_GF_literal(f2)
        var_set.add(v1)
        var_set.add(v2)
        lab = classify_relation(f1, f2)
        if lab not in valid:
            return False
        labs.append(lab)
        key = (f1.strip(), f2.strip())
        if key in seen_pairs:
            return False
        seen_pairs.add(key)
    if len(pairs) >= 2 and len(set(labs)) < 2:
        return False
    if len(pairs) >= 3 and len(var_set) < 2:
        return False
    if len(pairs) >= 4 and len(var_set) < 4:
        return False
    return True

# --------------------------
# 文本风格随机化与题面导言
# --------------------------
def gen_text_pack():
    """
    随机生成一组题面用词：
    返回 (g_word, f_word, neg_word, and_word, group_prefix)
    """
    g_words = ["始终", "总是", "永远", "在所有未来时刻"]
    f_words = ["最终", "有时", "在某个时刻", "至少一次"]
    neg_words = ["否定", "非", "不是"]
    and_words = ["与", "且", "并且"]
    group_prefixes = ["第", "编号", "序号"]
    g_word = random.choice(g_words)
    f_word = random.choice(f_words)
    neg_word = random.choice(neg_words)
    and_word = random.choice(and_words)
    group_prefix = random.choice(group_prefixes)
    return (g_word, f_word, neg_word, and_word, group_prefix)

def get_text_item(pack, idx):
    """
    从文本包中取第 idx 个元素。
    """
    if not isinstance(pack, (list, tuple)) or idx < 0 or idx >= len(pack):
        raise ValueError("invalid pack or index")
    return pack[idx]

def gen_intro_text(g_word, f_word, neg_word):
    """
    生成题面导言：明确符号与四类关系判定规则，避免歧义。
    """
    return (
        f"本题采用线性时序逻辑含义 G 表示{g_word} F 表示{f_word} 符号 ¬ 表示{neg_word} "
        f"仅出现四种子公式形式 Gx G¬x Fx F¬x 其中 x 为小写字母命题变元 相同字母表示同一命题 不同字母表示不同命题 "
        f"四类标签与含义为 A等价 B矛盾 C蕴涵 D独立 "
        f"关系判定规则如下 一 若两式文本完全一致则判为等价A 二 对同一变元若一式为G另一式为F且否定性相同判为蕴涵C "
        f"三 对同一变元若出现 Gx 与 G¬x 或一式为G另一式为F且否定性相反判为矛盾B 四 不同变元或其余未列情况判为独立D"
    )

def gen_sample_format(pair_count):
    """
    生成与本题长度一致的答案格式示例字符串，形如 [[A];[B];[C];...]
    使用循环序列 A,B,C,D 重复至 pair_count。
    """
    seq = ['A', 'B', 'C', 'D']
    marks = [seq[i % 4] for i in range(max(1, int(pair_count)))]
    return f"[[{'];['.join(marks)}]]"

# --------------------------
# 高阶推理：统计与复合性质生成
# --------------------------
def _pair_labels(pairs):
    return [classify_relation(f1, f2) for (f1, f2) in pairs]

def compute_var_stats(pairs):
    """
    返回每个变元的统计信息：
    { var: {'count':次数, 'labels':该变元出现的关系标签列表} }
    若某变元未出现，则不在字典中。
    """
    stats = {}
    labels = _pair_labels(pairs)
    for idx, (f1, f2) in enumerate(pairs):
        v1 = _parse_GF_literal(f1)[2]
        v2 = _parse_GF_literal(f2)[2]
        lab = labels[idx]
        for v in (v1, v2):
            if v not in stats:
                stats[v] = {'count': 0, 'labels': []}
            stats[v]['count'] += 1
            stats[v]['labels'].append(lab)
    return stats

def _q2_property_checkers():
    """
    返回若干候选性质及其检查器：
    每项为 (prop_id, prop_text_builder, checker_fn)
    checker_fn(stats, var) -> bool
    prop_text_builder -> 性质文本
    """
    def text1():
        return "该变元在上述公式列表中的所有出现中从不为矛盾且至少一次为蕴涵"
    def chk1(stats, var):
        if var not in stats:
            return False
        labs = set(stats[var]['labels'])
        return ("B" not in labs) and ("C" in labs)

    def text2():
        return "该变元在上述公式列表中同时至少一次出现在等价与独立两种关系中"
    def chk2(stats, var):
        if var not in stats:
            return False
        labs = set(stats[var]['labels'])
        return ("A" in labs) and ("D" in labs)

    def text3():
        return "在上述公式列表中出现次数最多"
    def chk3(stats, var):
        counts = [(v, stats[v]['count']) for v in stats]
        if not counts or var not in stats:
            return False
        maxc = max(c for _, c in counts)
        winners = [v for v, c in counts if c == maxc]
        return len(winners) == 1 and var in winners

    def text4():
        return "在上述公式列表中恰好一次出现在等价关系且从不出现在独立关系"
    def chk4(stats, var):
        if var not in stats:
            return False
        labs = stats[var]['labels']
        return labs.count("A") == 1 and ("D" not in labs)

    def text5():
        return "在上述公式列表中出现次数最多并在并列时取字典序最小"
    def chk5(stats, var):
        if not stats or var is None:
            return False
        counts = [(v, stats[v]['count']) for v in stats]
        if not counts:
            return False
        maxc = max(c for _, c in counts)
        winners = [v for v, c in counts if c == maxc]
        if not winners:
            return False
        chosen = sorted(winners)[0]
        return var == chosen

    return [
        (1, text1, chk1),
        (2, text2, chk2),
        (3, text3, chk3),
        (4, text4, chk4),
        (5, text5, chk5),
    ]

def _choose_unique_var_for_property(stats, candidates, props):
    """
    在候选性质中挑选一个使得满足该性质的变元唯一。
    返回 (prop_id, prop_text, the_var) 或 (None, None, None)
    """
    order = list(range(len(props)))
    random.shuffle(order)
    for k in order:
        prop_id, text_builder, checker = props[k]
        good = [v for v in candidates if checker(stats, v)]
        if len(good) == 1:
            return prop_id, text_builder(), good[0]
    return None, None, None

def gen_q2_pack(pairs, var_names):
    """
    生成任务2包：
    返回 dict：
    {
      'options': [{'letter': 'A', 'value': 'p'}, ...],
      'answer': 'B',
      'property': '性质文本',
      'prop_id': 2
    }
    """
    stats = compute_var_stats(pairs)
    candidates = list(stats.keys()) if stats else []
    if not candidates:
        candidates = random.sample(var_names, min(4, len(var_names)))

    props = _q2_property_checkers()
    props_no_5 = [t for t in props if t[0] in (1, 2, 3, 4)]
    prop_id, prop_text, target_var = _choose_unique_var_for_property(stats, candidates, props_no_5)

    if prop_id is None:
        counts = [(v, stats.get(v, {'count': 0})['count']) for v in candidates]
        if counts:
            maxc = max(c for _, c in counts)
            winners = [v for v, c in counts if c == maxc]
            target_var = sorted(winners)[0]
        else:
            target_var = random.choice(candidates)
        prop_id = 5
        text_map = dict((pid, tb) for pid, tb, _ in props)
        prop_text = text_map[prop_id]()

    decoys = []
    used = set([target_var])

    checker = dict((pid, chk) for pid, _, chk in props).get(prop_id, None)
    appear_vars = list(stats.keys())
    random.shuffle(appear_vars)
    for v in appear_vars:
        if v != target_var and (checker is not None and not checker(stats, v)):
            decoys.append(v)
            used.add(v)
        if len(decoys) >= 3:
            break

    extra_pool = [v for v in var_names if v not in used]
    random.shuffle(extra_pool)
    for v in extra_pool:
        if len(decoys) >= 3:
            break
        if checker is None or not checker(stats, v):
            decoys.append(v)
            used.add(v)

    if len(decoys) < 3:
        for v in var_names:
            if v not in used:
                decoys.append(v)
                used.add(v)
                if len(decoys) >= 3:
                    break

    opt_values = [target_var] + decoys[:3]
    random.shuffle(opt_values)
    letters = ["A", "B", "C", "D"]
    options = [{'letter': letters[i], 'value': opt_values[i]} for i in range(4)]
    ans_letter = next(o['letter'] for o in options if o['value'] == target_var)
    return {
        'options': options,
        'answer': ans_letter,
        'property': prop_text,
        'prop_id': prop_id
    }

def render_mc_options(pack):
    """
    将 MC 选项包渲染为文本，例如：
    A:p B:q C:r D:s
    或 A:[1,3] B:[2,4] ...
    """
    opts = pack.get('options', [])
    frags = []
    for o in opts:
        val = o.get('value')
        if isinstance(val, (list, tuple)):
            frag = f"{o.get('letter')}:{'[' + ','.join(str(x) for x in val) + ']'}"
        else:
            frag = f"{o.get('letter')}:{val}"
        frags.append(frag)
    return " ".join(frags)

def get_pack_field(pack, key):
    """
    从打包结构中取字段：'options' / 'answer' / 'property' / 'prop_id'
    """
    return pack.get(key)

def gen_q3_pack(pairs):
    """
    生成任务3包（基于组索引集合的逻辑性质）：
    返回 dict：
    {
      'options': [{'letter': 'A', 'value': [1,3]}, ...],
      'answer': 'C',
      'property': '性质文本',
      'prop_id': 101 或 102
    }
    """
    labels = _pair_labels(pairs)
    n = len(labels)
    indices = list(range(1, n + 1))

    def ptext_101():
        return "从选项中选出满足 以下几组的关系只包含矛盾与蕴涵且两者都至少出现一次"
    def pcheck_101(L, idxset):
        labs = [L[i - 1] for i in idxset]
        s = set(labs)
        return ("B" in s) and ("C" in s) and (s.issubset({"B", "C"}))

    def ptext_102():
        return "从选项中选出满足 以下几组的关系只包含等价与独立且两者都至少出现一次"
    def pcheck_102(L, idxset):
        labs = [L[i - 1] for i in idxset]
        s = set(labs)
        return ("A" in s) and ("D" in s) and (s.issubset({"A", "D"}))

    props = [
        (101, ptext_101, pcheck_101),
        (102, ptext_102, pcheck_102),
    ]

    def find_correct_set(L, prop_checker):
        for k in [2, 3]:
            cand = [list(c) for c in combinations(indices, k)]
            random.shuffle(cand)
            good = [c for c in cand if prop_checker(L, c)]
            if good:
                return random.choice(good)
        return None

    chosen_prop = None
    correct_set = None
    for pid, textf, checkf in [props[0], props[1]]:
        cs = find_correct_set(labels, checkf)
        if cs is not None:
            chosen_prop = (pid, textf, checkf)
            correct_set = cs
            break

    if chosen_prop is None or correct_set is None:
        raise ValueError("Failed to construct logical q3 property with unique correct set.")

    pid, text_builder, checker = chosen_prop
    decoys = []
    cand_pool = [list(c) for k in [2, 3] for c in combinations(indices, k)]
    random.shuffle(cand_pool)
    for c in cand_pool:
        if c != correct_set and not checker(labels, c):
            decoys.append(c)
        if len(decoys) >= 3:
            break
    for c in cand_pool:
        if len(decoys) >= 3:
            break
        if c != correct_set and c not in decoys and not checker(labels, c):
            decoys.append(c)

    opt_values = [correct_set] + decoys[:3]
    random.shuffle(opt_values)
    letters = ["A", "B", "C", "D"]
    options = [{'letter': letters[i], 'value': opt_values[i]} for i in range(4)]
    ans_letter = next(o['letter'] for o in options if o['value'] == correct_set)
    return {
        'options': options,
        'answer': ans_letter,
        'property': text_builder(),
        'prop_id': pid
    }

# --------------------------
# 唯一性验证（高效）
# --------------------------
def unique_verify_all(pairs, q2_pack, q3_pack):
    """
    同时验证：
    - pairs 通过生成一致性校验
    - q2 选项中恰好唯一满足性质，且该唯一项对应 answer
    - q3 选项中恰好唯一满足性质，且该唯一项对应 answer
    """
    if not validate_generation(pairs):
        return False

    stats = compute_var_stats(pairs)
    q2_prop_id = q2_pack.get('prop_id')
    q2_options = q2_pack.get('options', [])
    q2_answer = q2_pack.get('answer')

    prop_map = dict((pid, chk) for pid, _, chk in _q2_property_checkers())
    q2_checker = prop_map.get(q2_prop_id, None)
    if q2_checker is None:
        return False
    true_letters_q2 = []
    for o in q2_options:
        var = o.get('value')
        if q2_checker(stats, var):
            true_letters_q2.append(o.get('letter'))
    if len(true_letters_q2) != 1 or true_letters_q2[0] != q2_answer:
        return False

    labels = _pair_labels(pairs)
    q3_prop_id = q3_pack.get('prop_id')
    q3_options = q3_pack.get('options', [])
    q3_answer = q3_pack.get('answer')

    def pcheck_101(L, idxset):
        labs = [L[i - 1] for i in idxset]
        s = set(labs)
        return ("B" in s) and ("C" in s) and (s.issubset({"B", "C"}))

    def pcheck_102(L, idxset):
        labs = [L[i - 1] for i in idxset]
        s = set(labs)
        return ("A" in s) and ("D" in s) and (s.issubset({"A", "D"}))

    q3_checkers = {
        101: pcheck_101,
        102: pcheck_102,
    }
    checker = q3_checkers.get(q3_prop_id, None)
    if checker is None:
        return False

    true_letters_q3 = []
    for o in q3_options:
        idxset = o.get('value')
        if checker(labels, idxset):
            true_letters_q3.append(o.get('letter'))

    if len(true_letters_q3) != 1 or true_letters_q3[0] != q3_answer:
        return False

    return True