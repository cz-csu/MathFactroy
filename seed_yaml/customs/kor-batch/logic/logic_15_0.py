# logic_15_0.py
# -*- coding: utf-8 -*-
# 说明：
# - 为 YAML 中的 custom_operator 提供实现函数
# - 本题为直接计算模式（calc_solution: false），不依赖 Z3
# - 题面与校验保持一致：选择与并发均按字典序规范化，选择还需去重

import random
import string
import itertools

# -----------------------------
# 随机构造输入元素
# -----------------------------
def make_commands(n):
    """
    生成 n 个命令名，格式为 cA, cB, cC, ...
    当 n>26 时做简单扩展 cA0, cB0 ... 保持可读性
    """
    letters = list(string.ascii_uppercase)
    cmds = []
    for i in range(n):
        if i < 26:
            cmds.append('c' + letters[i])
        else:
            cmds.append('c' + letters[i % 26] + str(i // 26))
    return cmds

def pick_single_index(n):
    """从 [0, n-1] 中选择一个索引"""
    return random.randrange(n)

def pick_k_distinct(n, k):
    """从 [0, n-1] 中选择 k 个两两不同的索引（列表）"""
    return random.sample(range(n), k)

def pick_k_with_dup(n, k):
    """从 [0, n-1] 中选择 k 个索引，允许重复（多重集）"""
    return [random.randrange(n) for _ in range(k)]

def pick_len_range(a, b):
    """返回区间 [a, b] 之间的随机整数"""
    return random.randint(a, b)

def pick_phi():
    """随机选择 φ 的符号（四选一）"""
    return random.choice(['φ', 'ψ', 'χ', 'θ'])

def pick_choice_sort(difficulty_hint):
    """
    固化选择表达式采用字典序规范化与去重（返回 True）
    """
    return True

# -----------------------------
# 规则字母选项库与映射
# -----------------------------
def build_rule_bank():
    """
    构建规则字母选项库：
    - letters: 一组字母列表，长度在 8 到 12 之间
    - exception_letter: 唯一标注为 异常 e 规则 的字母
    - resource_letter: 唯一标注为 资源 R 规则 的字母（与异常字母不同）
    - mapping: 字母到规则名称的映射，包含两类真项与若干干扰项
    """
    L = random.randint(8, 12)
    base = [chr(ord('A') + i) for i in range(26)]
    letters = base[:L]
    exception_letter = random.choice(letters)
    remain = [x for x in letters if x != exception_letter]
    resource_letter = random.choice(remain)

    # 干扰项名称备选
    distract_pool = [
        '单调性', '分配律', '交换律', '幂等律', '序列结合', '可达性', '安全性', '全称化', '存在化', '吸收律'
    ]
    random.shuffle(distract_pool)

    mapping = {}
    # 先填充干扰项
    di = 0
    for ch in letters:
        mapping[ch] = distract_pool[di % len(distract_pool)]
        di += 1
    # 强制覆盖两类真项
    mapping[exception_letter] = '异常 e 规则'
    mapping[resource_letter] = '资源 R 规则'

    return {
        'letters': letters,
        'exception_letter': exception_letter,
        'resource_letter': resource_letter,
        'mapping': mapping
    }

def format_rule_options(rule_bank):
    """
    将规则字母与名称映射渲染为文本：A 名称/B 名称/...
    避免英文引号与花括号
    """
    parts = [f'{ch} {rule_bank["mapping"][ch]}' for ch in rule_bank['letters']]
    return '/'.join(parts)

# -----------------------------
# 表达式生成与规范化（基础）
# -----------------------------
def expr_seq_general(cmds, idx_list, phi):
    """
    序列：执行若干命令后命题必真 → [[ [c1;c2;...;ck]φ ]]
    规范：保持给定顺序
    """
    chain = ';'.join(cmds[i] for i in idx_list)
    return f'[[[{chain}]{phi}]]'

def expr_poss(cmd, phi):
    """可能：执行 cmd 后命题可能真 → [[ ⟨cmd⟩φ ]]"""
    return f'[[⟨{cmd}⟩{phi}]]'

def _ordered_for_choice(cmds, idx_list, choice_sort):
    names = [cmds[i] for i in idx_list]
    if choice_sort:
        # 幂等与交换律规范：去重、按字典序
        names = sorted(set(names))
    return names

def expr_choice_general(cmds, idx_list, phi, choice_sort=True):
    """选择：执行若干命令之一，命题必真 → [[ [c1+c2+...+ck]φ ]]
       当 choice_sort=True 时：内部按命令名去重并字典序规范化
    """
    names = _ordered_for_choice(cmds, idx_list, choice_sort)
    chain = '+'.join(names)
    return f'[[[{chain}]{phi}]]'

def expr_loop(cmd, phi):
    """循环：循环 cmd* 直到命题为真（必真）→ [[ [cmd*]φ ]]"""
    return f'[[[{cmd}*]{phi}]]'

def expr_subst(d_equiv, phi):
    """替换：若 c ≡ d，则 [c]φ ≡ [d]φ → 输出规范式 [[ [d]φ ]]"""
    return f'[[[{d_equiv}]{phi}]]'

def expr_concurrent(cmd1, cmd2, phi, use_diamond):
    """
    并发：cmd1 和 cmd2 可同时执行
    规范：按字典序对命令名排序，体现交换律
    - use_diamond=True  → 可能式：[[⟨c1||c2⟩φ]]
    - use_diamond=False → 必然式：[[[c1||c2]φ]]
    """
    a, b = sorted([cmd1, cmd2])
    if use_diamond:
        return f'[[⟨{a}||{b}⟩{phi}]]'
    return f'[[[{a}||{b}]{phi}]]'

# -----------------------------
# 表达式生成与规范化（组合）
# -----------------------------
def expr_choice_then_seq(cmds, choice_idxs, seq_indices, phi, choice_sort=True):
    """
    组合一：先选择后序列 → [[ [ (cA+cB+...) ; (d1;d2;...) ] φ ]]
    - 选择部分按幂等与交换规律规范化（去重并字典序）
    - 序列部分保持题干给定顺序
    """
    choice_names = _ordered_for_choice(cmds, choice_idxs, choice_sort)
    choice_chain = '+'.join(choice_names)
    seq_chain = ';'.join(cmds[i] for i in seq_indices)
    program = f'{choice_chain};{seq_chain}'
    return f'[[[{program}]{phi}]]'

def expr_conc_then_choice(cmds, concurrent_pair, choice_idxs, phi, use_diamond, choice_sort=True):
    """
    组合二：并发后选择
    - 并发部分按字典序规范化为 a||b
    - 再接选择部分，选择按幂等与交换规律规范化
    - 根据 use_diamond 决定菱形或方框语义
    """
    a, b = sorted([cmds[concurrent_pair[0]], cmds[concurrent_pair[1]]])
    choice_names = _ordered_for_choice(cmds, choice_idxs, choice_sort)
    choice_chain = '+'.join(choice_names)
    program = f'{a}||{b};{choice_chain}'
    if use_diamond:
        return f'[[⟨{program}⟩{phi}]]'
    return f'[[[{program}]{phi}]]'

# -----------------------------
# 规范表达式（唯一解）重建，用于断言检查
# kind:
#   0 序列, 1 可能, 2 选择, 3 循环, 4 替换, 5 并发, 6 异常字母, 7 资源字母,
#   8 选择后接序列, 9 并发后接选择
# -----------------------------
def check_canonical(ans, kind, *args):
    """
    比较 _ans 与根据当前上下文唯一确定的规范表达式是否一致。
    返回 True/False
    """
    try:
        if kind == 0:
            idx_list, cmds, phi = args
            expect = expr_seq_general(cmds, idx_list, phi)
        elif kind == 1:
            cmd, phi = args
            expect = expr_poss(cmd, phi)
        elif kind == 2:
            if len(args) == 3:
                idx_list, cmds, phi = args
                choice_sort = True
            else:
                idx_list, cmds, phi, choice_sort = args
            expect = expr_choice_general(cmds, idx_list, phi, bool(choice_sort))
        elif kind == 3:
            cmd, phi = args
            expect = expr_loop(cmd, phi)
        elif kind == 4:
            d_equiv, phi = args
            expect = expr_subst(d_equiv, phi)
        elif kind == 5:
            cmd1, cmd2, phi, use_diamond = args
            expect = expr_concurrent(cmd1, cmd2, phi, bool(use_diamond))
        elif kind == 6:
            (rule_bank,) = args
            expect = pick_exception_letter(rule_bank)
        elif kind == 7:
            (rule_bank,) = args
            expect = pick_resource_letter(rule_bank)
        elif kind == 8:
            choice_idxs, seq_indices, cmds, phi, choice_sort = args
            expect = expr_choice_then_seq(cmds, choice_idxs, seq_indices, phi, bool(choice_sort))
        elif kind == 9:
            concurrent_pair, choice_idxs, cmds, phi, use_diamond, choice_sort = args
            expect = expr_conc_then_choice(cmds, concurrent_pair, choice_idxs, phi, bool(use_diamond), bool(choice_sort))
        else:
            return False
        return ans == expect
    except Exception:
        return False

def verify_unique_form(ans, kind, *args):
    """
    验证唯一性：
    - 序列：保持给定顺序，唯一规范式
    - 选择：对长度≤3的小集合进行全排列，choice_sort=True 时所有排列去重排序后应收敛到同一规范式
    - 并发：交换顺序前后应得到相同规范式
    - 替换、可能、循环：规范式唯一
    - 异常与资源：字母唯一且类别不同
    - 选择后接序列：选择部分全排列归约一致，序列部分保持给定顺序不变
    - 并发后接选择：并发交换保持不变，选择部分全排列归约一致
    返回 True/False
    """
    try:
        if kind == 0:
            idx_list, cmds, phi = args
            expected = expr_seq_general(cmds, idx_list, phi)
            return ans == expected
        elif kind == 1:
            cmd, phi = args
            expected = expr_poss(cmd, phi)
            return ans == expected
        elif kind == 2:
            if len(args) == 3:
                idx_list, cmds, phi = args
                choice_sort = True
            else:
                idx_list, cmds, phi, choice_sort = args
            perms = list(itertools.permutations(idx_list))
            forms = set(expr_choice_general(cmds, list(p), phi, bool(choice_sort)) for p in perms)
            expected = expr_choice_general(cmds, idx_list, phi, bool(choice_sort))
            return (ans == expected) and (len(forms) == 1)
        elif kind == 3:
            cmd, phi = args
            expected = expr_loop(cmd, phi)
            return ans == expected
        elif kind == 4:
            d_equiv, phi = args
            expected = expr_subst(d_equiv, phi)
            return ans == expected
        elif kind == 5:
            cmd1, cmd2, phi, use_diamond = args
            expected1 = expr_concurrent(cmd1, cmd2, phi, bool(use_diamond))
            expected2 = expr_concurrent(cmd2, cmd1, phi, bool(use_diamond))
            return (ans == expected1) and (expected1 == expected2)
        elif kind == 6:
            (rule_bank,) = args
            expected = pick_exception_letter(rule_bank)
            unique = (rule_bank['exception_letter'] != rule_bank['resource_letter']) and \
                     (rule_bank['exception_letter'] in rule_bank['letters'])
            return (ans == expected) and unique
        elif kind == 7:
            (rule_bank,) = args
            expected = pick_resource_letter(rule_bank)
            unique = (rule_bank['exception_letter'] != rule_bank['resource_letter']) and \
                     (rule_bank['resource_letter'] in rule_bank['letters'])
            return (ans == expected) and unique
        elif kind == 8:
            choice_idxs, seq_indices, cmds, phi, choice_sort = args
            perms = list(itertools.permutations(choice_idxs))
            forms = set(expr_choice_then_seq(cmds, list(p), seq_indices, phi, bool(choice_sort)) for p in perms)
            expected = expr_choice_then_seq(cmds, choice_idxs, seq_indices, phi, bool(choice_sort))
            return (ans == expected) and (len(forms) == 1)
        elif kind == 9:
            concurrent_pair, choice_idxs, cmds, phi, use_diamond, choice_sort = args
            a_idx, b_idx = concurrent_pair
            expected1 = expr_conc_then_choice(cmds, [a_idx, b_idx], choice_idxs, phi, bool(use_diamond), bool(choice_sort))
            expected2 = expr_conc_then_choice(cmds, [b_idx, a_idx], choice_idxs, phi, bool(use_diamond), bool(choice_sort))
            perms = list(itertools.permutations(choice_idxs))
            forms = set(expr_conc_then_choice(cmds, [a_idx, b_idx], list(p), phi, bool(use_diamond), bool(choice_sort)) for p in perms)
            return (ans == expected1) and (expected1 == expected2) and (len(forms) == 1)
        else:
            return False
    except Exception:
        return False

# -----------------------------
# 规则字母选项选择函数
# -----------------------------
def pick_exception_letter(rule_bank):
    """返回异常规则对应的字母（带规范双层方括号）"""
    return f'[[{rule_bank["exception_letter"]}]]'

def pick_resource_letter(rule_bank):
    """返回资源限制规则对应的字母（带规范双层方括号）"""
    return f'[[{rule_bank["resource_letter"]}]]'

# -----------------------------
# 文案构造：多模板、无英文引号
# -----------------------------
def _join_cmds(cmds, idx_list, sep):
    return sep.join(cmds[i] for i in idx_list)

def make_q1_desc_mix(cmds, seq_indices, choice_multiset, phi):
    chain_seq = _join_cmds(cmds, seq_indices, ';')
    chain_choice = _join_cmds(cmds, choice_multiset, '+')
    example = f'示例 [[[{cmds[0]}+{cmds[0]}+{cmds[1]};{cmds[1]}]{phi}]] 需规范化为 [[[{cmds[0]}+{cmds[1]};{cmds[1]}]{phi}]]'
    tpls = [
        f'1 组合规范化 选择后接序列：先在可选命令集合 {chain_choice} 中任选一条命令执行，再依次执行序列 {chain_seq}，命题 {phi} 必然成立。请依据选择的幂等与交换规律进行去重并按字典序排列，同时保持序列给定顺序，输出最简表达式，答案格式为双层方括号。{example}',
        f'1 组合规则应用：对选择 {chain_choice} 与序列 {chain_seq} 的组合进行规范化，选择部分去重并字典序排序，序列部分保持原顺序，使命题 {phi} 成立，输出规范化最简式，答案采用双层方括号。{example}',
        f'1 选择加序列：给定 {chain_choice} 与 {chain_seq}，在必然语义下写出选择后接序列的规范化最简表达式，选择需去重并字典序排列，序列保持题干顺序，答案用双层方括号。{example}'
    ]
    return random.choice(tpls)

def make_q2_desc(cmds, mono_idx, phi):
    example = f'示例 [[⟨{cmds[0]}⟩{phi}]]'
    tpls = [
        f'2 可能真：针对命令 {cmds[mono_idx]}，写出命题 {phi} 可能为真的逻辑表达式，并等价化简至最简形式，答案格式为双层方括号。{example}',
        f'2 可能语义：考虑单一命令 {cmds[mono_idx]}，给出使 {phi} 成立的可能语义表达式的最简形式，答案用双层方括号。{example}',
        f'2 可能性规则：对 {cmds[mono_idx]} 应用可能语义以刻画 {phi} 的可达性，输出规范化最简表达式，答案使用双层方括号。{example}'
    ]
    return random.choice(tpls)

def make_q3_desc(cmds, choice_idxs, phi):
    chain = _join_cmds(cmds, choice_idxs, '+')
    example = f'示例 [[[{cmds[0]}+{cmds[0]}+{cmds[1]}]{phi}]] 规范化为 [[[{cmds[0]}+{cmds[1]}]{phi}]]'
    tpls = [
        f'3 选择执行：在可选择执行的集合 {chain} 中，无论选择哪条命令，命题 {phi} 均必然成立。依据选择的幂等与交换规则进行规范化（去重并按字典序），输出最简表达式，答案格式为双层方括号。{example}',
        f'3 选择规则：对可选命令 {chain} 应用必真语义，并根据规范化约定去重与排序，使 {phi} 成立，输出等价的最简表达式，答案用双层方括号。{example}',
        f'3 可选分支必真：给定 {chain} 与命题 {phi}，根据选择组合的幂等律与交换律写出规范化最简式，答案采用双层方括号。{example}'
    ]
    return random.choice(tpls)

def make_q4_desc(cmds, mono_idx, phi):
    example = f'示例 [[[{cmds[0]}*]{phi}]]'
    tpls = [
        f'4 循环：若循环命令 {cmds[mono_idx]} 持续执行直到 {phi} 为真，请给出表示该必真语义的最简表达式，答案格式为双层方括号。{example}',
        f'4 迭代规则：考虑 {cmds[mono_idx]} 的零次或多次迭代，使 {phi} 必然满足，写出等价最简形式，答案用双层方括号。{example}',
        f'4 星闭包语义：基于 {cmds[mono_idx]} 的循环执行，使命题 {phi} 必然成立，请输出规范化最简式，答案采用双层方括号。{example}'
    ]
    return random.choice(tpls)

def make_q5_desc(cmds, equiv_pair, phi):
    c, d = cmds[equiv_pair[0]], cmds[equiv_pair[1]]
    example = f'示例 [[[{d}]{phi}]]'
    tpls = [
        f'5 替换：若命令 {c} 与命令 {d} 等价，则表达式 [{c}]{phi} 与何表达式等价，请给出最简形式，答案格式为双层方括号。{example}',
        f'5 等价替换：已知 {c} 与 {d} 等价，求 [{c}]{phi} 的等价最简表达式，答案用双层方括号。{example}',
        f'5 规则替代：在 {c} 与 {d} 可互换的前提下，化简 [{c}]{phi} 为规范最简式，答案采用双层方括号。{example}'
    ]
    return random.choice(tpls)

def make_q6_desc_mix(cmds, concurrent_pair, choice_multiset, phi, use_diamond):
    a, b = cmds[concurrent_pair[0]], cmds[concurrent_pair[1]]
    chain_choice = _join_cmds(cmds, choice_multiset, '+')
    mode = '可能' if use_diamond else '必然'
    # 示例采用与 use_diamond 一致的符号
    if use_diamond:
        ex_before = f'[[⟨{a}||{b};{cmds[0]}+{cmds[0]}+{cmds[1]}⟩{phi}]]'
        ex_after = f'[[⟨{min(a,b)}||{max(a,b)};{min(cmds[0],cmds[1])}+{max(cmds[0],cmds[1])}⟩{phi}]]'
    else:
        ex_before = f'[[[{a}||{b};{cmds[0]}+{cmds[0]}+{cmds[1]}]{phi}]]'
        ex_after = f'[[[{min(a,b)}||{max(a,b)};{min(cmds[0],cmds[1])}+{max(cmds[0],cmds[1])}]{phi}]]'
    example = f'示例 {mode}语义 {ex_before} 需规范化为 {ex_after}'
    tpls = [
        f'6 组合规范化 并发后接选择：若 {a} 与 {b} 可同时执行，再接着在集合 {chain_choice} 中任选一条命令，命题 {phi} 在{mode}语义下成立。请按并发交换规律对并发部分进行字典序规范化，并对选择部分进行去重与字典序排序，输出最简表达式，答案格式为双层方括号。{example}',
        f'6 并行加选择：考虑并发 {a} 与 {b} 的组合及其后的选择 {chain_choice}，在{mode}语义下进行规范化，输出符合交换与幂等约定的最简式，答案采用双层方括号。{example}',
        f'6 同步执行加分支：在 {a} 与 {b} 并发执行且随后在 {chain_choice} 中选择之一的情况下，对表达式进行并发字典序与选择去重排序的规范化，输出最简表达式，答案用双层方括号。{example}'
    ]
    return random.choice(tpls)

def make_q7_desc(letters_text):
    tpls = [
        f'7 规则识别 异常：下列映射给出了字母与规则名称，请从中找出表示 异常 e 规则 的字母，答案格式 [[X]]。映射 {letters_text}',
        f'7 规则匹配 异常：依据给定的字母到规则名称映射，选择对应 异常 e 规则 的字母，答案格式 [[X]]。映射 {letters_text}',
        f'7 异常语义归类：根据字母与名称的对照表，挑出对应 异常 e 规则 的字母，答案格式 [[X]]。映射 {letters_text}'
    ]
    return random.choice(tpls)

def make_q8_desc(letters_text):
    tpls = [
        f'8 规则识别 资源限制：下列映射给出了字母与规则名称，请从中找出表示 资源 R 规则 的字母，答案格式 [[X]]。映射 {letters_text}',
        f'8 资源条件归类：依据给定映射，选择对应 资源 R 规则 的字母，答案格式 [[X]]。映射 {letters_text}',
        f'8 资源语义匹配：根据字母与名称对照，选出对应 资源 R 规则 的字母，答案格式 [[X]]。映射 {letters_text}'
    ]
    return random.choice(tpls)

def make_intro_desc(cmds, phi, letters_text, difficulty_hint, seq_len, choice_len, use_diamond, choice_sort):
    # 统一答案格式与规范化规则说明文本，避免英文引号，仅中文标点
    diamond_tip = '可能' if use_diamond else '必然'
    # 并发示例根据 use_diamond 切换符号
    if use_diamond:
        conc_example_before = f'[[⟨{cmds[0]}||{cmds[1]};{cmds[0]}+{cmds[1]}⟩{phi}]]'
        conc_example_after = f'[[⟨{min(cmds[0],cmds[1])}||{max(cmds[0],cmds[1])};{min(cmds[0],cmds[1])}+{max(cmds[0],cmds[1])}⟩{phi}]]'
    else:
        conc_example_before = f'[[[{cmds[0]}||{cmds[1]};{cmds[0]}+{cmds[1]}]{phi}]]'
        conc_example_after = f'[[[{min(cmds[0],cmds[1])}||{max(cmds[0],cmds[1])};{min(cmds[0],cmds[1])}+{max(cmds[0],cmds[1])}]{phi}]]'
    rules = (
        '规范化约定如下：'
        '一 选择表达式满足幂等与交换规律，答案需对可选命令去重并按命令名字典序排列；'
        '二 并发表达式满足交换规律，答案中的并发命令按命令名字典序排列；'
        '三 序列表达式保持题干给定顺序；'
        '四 若 c 与 d 等价，则 [c]φ 与 [d]φ 等价，替换后输出规范式；'
        '五 可出现组合结构，如选择后接序列、并发后接选择，需对各部分分别按照约定进行规范化；'
        '六 所有答案统一采用双层方括号格式。'
    )
    return (
        f'本题基于动态逻辑语义，涵盖序列、选择、循环、并发、替换以及可能与必然两种模态。'
        f'语义说明：序列 c1;c2 表示先后执行，选择 c1+c2 表示从多条命令中任选其一，循环 c* 表示零次或多次迭代，并发 c1||c2 表示可同时执行。'
        f'可能语义用菱形写法 ⟨c⟩，必然语义用方框写法 [c]。题目中的并发示例采用{diamond_tip}语义。'
        f'{rules}'
        f'例如 [[[{cmds[0]}]{phi}]]、[[⟨{cmds[0]}⟩{phi}]]、[[[{cmds[0]}+{cmds[0]}+{cmds[1]}]{phi}]] 可规范化为 [[[{cmds[0]}+{cmds[1]}]{phi}]]；'
        f'组合示例 [[[{cmds[0]}+{cmds[0]}+{cmds[1]};{cmds[1]}]{phi}]] 需规范化为 [[[{cmds[0]}+{cmds[1]};{cmds[1]}]{phi}]]；'
        f'并发加选择示例 {conc_example_before} 需规范化为 {conc_example_after}。'
        f'涉及规则字母时，将给出字母与名称的映射，按 [[X]] 输出。'
    )