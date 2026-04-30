# logic_10_17.py

import random
from typing import Tuple, Dict, List, Optional, Any

def choose_three_distinct(pool: List[str]) -> List[str]:
    """
    随机抽取3个不重复的标签
    """
    if pool is None or len(pool) < 3:
        raise ValueError("Pool must contain at least 3 distinct items")
    return random.sample(pool, 3)

def choose_one(lst: List[Any]) -> Any:
    """
    随机从列表中抽取一个元素
    """
    if not lst:
        raise ValueError("List must be non-empty")
    return random.choice(lst)

def choose_mood_letters() -> str:
    """
    随机生成三字母情态串（从 A,E,I,O 独立选择）
    """
    letters = ['A', 'E', 'I', 'O']
    return ''.join(random.choice(letters) for _ in range(3))

def _strip_trailing_punct(s: str) -> str:
    """
    去除末尾常见标点，防止解析项时出现非原子项
    """
    return s.rstrip('。．.,，、;；!！?？')

def _parse_chain(stmt: str) -> Tuple[str, str, str]:
    """
    解析链式陈述为 (字母, 主项, 谓项)
    输入形如：'∀P⇒¬M' 或 '∃M->S' 或 '∃S=>¬P'
    返回：
      letter in {'A','E','I','O'}
      subj, pred 均为单字母项（S/M/P）
    """
    if stmt is None:
        raise ValueError("Empty statement")
    s = stmt.replace(" ", "")
    s = _strip_trailing_punct(s)
    if len(s) < 3:
        raise ValueError(f"Bad statement: {stmt}")
    quant = s[0]
    # 统一处理不同长度的蕴含符号
    sep = None
    if "⇒" in s:
        sep = "⇒"
    elif "->" in s:
        sep = "->"
    elif "=>" in s:
        sep = "=>"
    else:
        raise ValueError(f"Implication symbol not found in {stmt}")
    idx = s.index(sep)
    subj = s[1:idx]
    rhs = s[idx + len(sep):]
    rhs = _strip_trailing_punct(rhs)
    neg = False
    if rhs.startswith("¬") or rhs.startswith("~") or rhs.startswith("!"):
        neg = True
        rhs = rhs[1:]
    pred = rhs
    if len(subj) != 1 or len(pred) != 1:
        raise ValueError(f"Non atomic terms in {stmt}")
    if quant == "∀":
        letter = "E" if neg else "A"
    elif quant == "∃":
        letter = "O" if neg else "I"
    else:
        raise ValueError(f"Unknown quantifier {quant} in {stmt}")
    return letter, subj, pred

def _assign_roles(p1: Tuple[str,str,str], p2: Tuple[str,str,str], concl: Tuple[str,str,str]) -> Dict[str, Dict]:
    """
    根据三条陈述分配角色：
      major: 大前提（含结论的 P）
      minor: 小前提（含结论的 S）
      M: 中项（在两前提中出现而结论中不出现）
    返回包含字母、主项、谓项以及 S/P/M 的字典
    """
    concl_letter, S_term, P_term = concl[0], concl[1], concl[2]
    p1_terms = {p1[1], p1[2]}
    p2_terms = {p2[1], p2[2]}
    if P_term in p1_terms and S_term in p2_terms:
        major, minor = p1, p2
    elif P_term in p2_terms and S_term in p1_terms:
        major, minor = p2, p1
    else:
        major, minor = p1, p2
    mid_candidates = (p1_terms & p2_terms) - {S_term, P_term}
    if len(mid_candidates) == 1:
        M_term = next(iter(mid_candidates))
    else:
        if 'M' in (p1_terms & p2_terms):
            M_term = 'M'
        else:
            M_term = sorted(list((p1_terms & p2_terms)))[0] if (p1_terms & p2_terms) else 'M'
    return {
        'major': {'letter': major[0], 'subj': major[1], 'pred': major[2]},
        'minor': {'letter': minor[0], 'subj': minor[1], 'pred': minor[2]},
        'concl': {'letter': concl_letter, 'subj': S_term, 'pred': P_term},
        'S': S_term, 'P': P_term, 'M': M_term
    }

def _figure_from_positions(major: Dict, minor: Dict, S: str, P: str, M: str) -> str:
    """
    依据中项在大小前提中的位置判定图式 I/II/III/IV
    """
    if major['subj'] == M and major['pred'] == P:
        major_form = 'M-P'
    elif major['subj'] == P and major['pred'] == M:
        major_form = 'P-M'
    else:
        major_form = 'P-M' if major['pred'] == M else 'M-P'
    if minor['subj'] == M and minor['pred'] == S:
        minor_form = 'M-S'
    elif minor['subj'] == S and minor['pred'] == M:
        minor_form = 'S-M'
    else:
        minor_form = 'S-M' if minor['pred'] == M else 'M-S'
    mapping = {
        ('M-P','S-M'): 'I',
        ('P-M','S-M'): 'II',
        ('M-P','M-S'): 'III',
        ('P-M','M-S'): 'IV'
    }
    return mapping.get((major_form, minor_form), 'IV')

def figure_and_mood(premise1: str, premise2: str, conclusion: str) -> str:
    """
    输出如 '[[IV];[EIO]]' 的编码：图式 + 三字母情态
    """
    p1 = _parse_chain(premise1)
    p2 = _parse_chain(premise2)
    c = _parse_chain(conclusion)
    roles = _assign_roles(p1, p2, c)
    fig = _figure_from_positions(roles['major'], roles['minor'], roles['S'], roles['P'], roles['M'])
    mood = f"{roles['major']['letter']}{roles['minor']['letter']}{roles['concl']['letter']}"
    return f"[[{fig}];[{mood}]]"

def fill_parentheses(premise1: str, premise2: str, conclusion: str) -> str:
    """
    括号填空：
      第一对括号填入大前提的字母，结论括号填入结论的字母
    输出形如 '[[E];[O]]'
    """
    p1 = _parse_chain(premise1)
    p2 = _parse_chain(premise2)
    c = _parse_chain(conclusion)
    roles = _assign_roles(p1, p2, c)
    first_letter = roles['major']['letter']
    concl_letter = roles['concl']['letter']
    return f"[[{first_letter}];[{concl_letter}]]"

def _build_chain(letter: str, subj: str, pred: str,
                 implies_sym: Optional[str] = None,
                 neg_sym: Optional[str] = None) -> str:
    """
    生成链式陈述：
      A -> ∀subj⇒pred; E -> ∀subj⇒¬pred; I -> ∃subj⇒pred; O -> ∃subj⇒¬pred
    符号随机；如传入指定符号则使用指定符号
    """
    implies_choices = ['⇒', '->', '=>']
    neg_choices = ['¬', '~', '!']
    if implies_sym is None:
        implies_sym = random.choice(implies_choices)
    if neg_sym is None:
        neg_sym = random.choice(neg_choices)
    if letter not in {'A', 'E', 'I', 'O'}:
        raise ValueError("Mood letter must be one of A,E,I,O")
    quant = '∀' if letter in {'A', 'E'} else '∃'
    neg = (letter in {'E', 'O'})
    rhs = f"{neg_sym}{pred}" if neg else pred
    return f"{quant}{subj}{implies_sym}{rhs}"

def build_syllogism(fig: str, mood: str) -> Dict[str, str]:
    """
    构造满足目标图式与情态的三条链式陈述（两前提随机置换）
    返回：{'premise1','premise2','conclusion','figure','mood'}
    """
    if fig not in {'I', 'II', 'III', 'IV'}:
        raise ValueError("Figure must be one of I, II, III, IV")
    if not isinstance(mood, str) or len(mood) != 3 or any(ch not in 'AEIO' for ch in mood):
        raise ValueError("Mood must be a 3-letter string over A,E,I,O")
    L_major, L_minor, L_concl = mood[0], mood[1], mood[2]
    if fig == 'I':
        major_chain = _build_chain(L_major, 'M', 'P')
        minor_chain = _build_chain(L_minor, 'S', 'M')
    elif fig == 'II':
        major_chain = _build_chain(L_major, 'P', 'M')
        minor_chain = _build_chain(L_minor, 'S', 'M')
    elif fig == 'III':
        major_chain = _build_chain(L_major, 'M', 'P')
        minor_chain = _build_chain(L_minor, 'M', 'S')
    else:
        major_chain = _build_chain(L_major, 'P', 'M')
        minor_chain = _build_chain(L_minor, 'M', 'S')
    conclusion_chain = _build_chain(L_concl, 'S', 'P')
    premises = [major_chain, minor_chain]
    random.shuffle(premises)
    p1, p2 = premises[0], premises[1]
    computed = figure_and_mood(p1, p2, conclusion_chain)
    target = f"[[{fig}];[{mood}]]"
    if computed != target:
        for _ in range(3):
            premises = [major_chain, minor_chain]
            random.shuffle(premises)
            p1, p2 = premises[0], premises[1]
            computed = figure_and_mood(p1, p2, conclusion_chain)
            if computed == target:
                break
        else:
            p1, p2 = major_chain, minor_chain
            computed = figure_and_mood(p1, p2, conclusion_chain)
            if computed != target:
                raise RuntimeError("Failed to construct syllogism matching the target figure and mood")
    return {
        'premise1': p1,
        'premise2': p2,
        'conclusion': conclusion_chain,
        'figure': fig,
        'mood': mood
    }

def bracket_prompt(premise1: str, premise2: str, conclusion: str) -> str:
    """
    根据当前三条陈述自动生成括号填空的版式提示：
      大前提提示：M()P 或 P()M
      小前提提示：S()M 或 M()S
      结论提示：S()P
    """
    p1 = _parse_chain(premise1)
    p2 = _parse_chain(premise2)
    c = _parse_chain(conclusion)
    roles = _assign_roles(p1, p2, c)
    mj = roles['major']
    mn = roles['minor']
    S = roles['S']
    P = roles['P']
    major_layout = f"{mj['subj']}(){mj['pred']}"
    minor_layout = f"{mn['subj']}(){mn['pred']}"
    concl_layout = f"{S}(){P}"
    return f"版式为 {major_layout} 与 {minor_layout} 因此 {concl_layout}"

def explain_notation() -> str:
    """
    生成符号说明文本（中文、无英引号），便于阅读不同符号风格：
      ∀ 表示所有，∃ 表示存在，¬/~/! 表示否定，⇒/->/=> 均表示蕴含
    """
    styles_neg = ['¬', '~', '!']
    styles_imp = ['⇒', '->', '=>']
    if random.choice([True, False]):
        return f"记号说明 ∀表示所有，∃表示存在，{'、'.join(styles_neg)}表示否定，{'、'.join(styles_imp)}表示蕴含"
    else:
        return f"记号说明 ∀为全称命题，∃为存在命题，{'、'.join(styles_neg)}为否定记号，{'、'.join(styles_imp)}为蕴含记号"

def validate_unique(premise1: str, premise2: str, conclusion: str) -> bool:
    """
    唯一性与一致性校验：
      1) 解析原文本获得编码 code_fig_mood 与 code_brackets
      2) 在不同符号风格下，基于同一字母与项位置重建等价文本，要求得到相同编码
    """
    try:
        base_code1 = figure_and_mood(premise1, premise2, conclusion)
        base_code2 = fill_parentheses(premise1, premise2, conclusion)
        p1 = _parse_chain(premise1)
        p2 = _parse_chain(premise2)
        c = _parse_chain(conclusion)
        roles = _assign_roles(p1, p2, c)
        imp_choices = ['⇒', '->', '=>']
        neg_choices = ['¬', '~', '!']
        samples_ok = True
        for imp in imp_choices:
            for neg in neg_choices:
                mj = _build_chain(roles['major']['letter'], roles['major']['subj'], roles['major']['pred'], imp, neg)
                mn = _build_chain(roles['minor']['letter'], roles['minor']['subj'], roles['minor']['pred'], imp, neg)
                cc = _build_chain(roles['concl']['letter'], roles['concl']['subj'], roles['concl']['pred'], imp, neg)
                code1 = figure_and_mood(mj, mn, cc)
                code2 = fill_parentheses(mj, mn, cc)
                if code1 != base_code1 or code2 != base_code2:
                    samples_ok = False
                    break
            if not samples_ok:
                break
        return samples_ok
    except Exception:
        return False

def normalize_syllogism(premise1: str, premise2: str, conclusion: str) -> List[str]:
    """
    统一符号标准输出：将三条陈述按角色归位并固定符号为 ∀、∃、¬、⇒
    返回 [major_text, minor_text, concl_text]
    """
    p1 = _parse_chain(premise1)
    p2 = _parse_chain(premise2)
    c = _parse_chain(conclusion)
    roles = _assign_roles(p1, p2, c)
    mj = _build_chain(roles['major']['letter'], roles['major']['subj'], roles['major']['pred'], implies_sym='⇒', neg_sym='¬')
    mn = _build_chain(roles['minor']['letter'], roles['minor']['subj'], roles['minor']['pred'], implies_sym='⇒', neg_sym='¬')
    cc = _build_chain(roles['concl']['letter'], roles['concl']['subj'], roles['concl']['pred'], implies_sym='⇒', neg_sym='¬')
    return [mj, mn, cc]

def normalize_syllogism_text(premise1: str, premise2: str, conclusion: str) -> str:
    """
    将规范化陈述以无引号标准格式输出：'[∀M⇒P, ∀S⇒M, ∃S⇒P]'
    """
    items = normalize_syllogism(premise1, premise2, conclusion)
    return "[" + ", ".join(items) + "]"

def layout_codes(premise1: str, premise2: str, conclusion: str) -> str:
    """
    输出项位置编码：'[[X];[Y]]'
    X 为大前提项位置（M-P 或 P-M），Y 为小前提项位置（S-M 或 M-S）
    """
    p1 = _parse_chain(premise1)
    p2 = _parse_chain(premise2)
    c = _parse_chain(conclusion)
    roles = _assign_roles(p1, p2, c)
    mj = roles['major']
    mn = roles['minor']
    major_layout = 'M-P' if (mj['subj'] == roles['M'] and mj['pred'] == roles['P']) else 'P-M'
    minor_layout = 'S-M' if (mn['subj'] == roles['S'] and mn['pred'] == roles['M']) else 'M-S'
    return f"[[{major_layout}];[{minor_layout}]]"

def pack_full_code(premise1: str, premise2: str, conclusion: str) -> Dict[str, str]:
    """
    输出综合字典（Python字典）：
    {
      'figure': 图式I/II/III/IV,
      'mood': 三字母情态,
      'major_letter': 大前提字母,
      'minor_letter': 小前提字母,
      'concl_letter': 结论字母,
      'major_layout': 'M-P' 或 'P-M',
      'minor_layout': 'S-M' 或 'M-S'
    }
    """
    p1 = _parse_chain(premise1)
    p2 = _parse_chain(premise2)
    c = _parse_chain(conclusion)
    roles = _assign_roles(p1, p2, c)
    fig = _figure_from_positions(roles['major'], roles['minor'], roles['S'], roles['P'], roles['M'])
    mood = f"{roles['major']['letter']}{roles['minor']['letter']}{roles['concl']['letter']}"
    major_layout = 'M-P' if (roles['major']['subj'] == roles['M'] and roles['major']['pred'] == roles['P']) else 'P-M'
    minor_layout = 'S-M' if (roles['minor']['subj'] == roles['S'] and roles['minor']['pred'] == roles['M']) else 'M-S'
    return {
        'figure': fig,
        'mood': mood,
        'major_letter': roles['major']['letter'],
        'minor_letter': roles['minor']['letter'],
        'concl_letter': roles['concl']['letter'],
        'major_layout': major_layout,
        'minor_layout': minor_layout
    }

def pack_full_code_text(premise1: str, premise2: str, conclusion: str) -> str:
    """
    将综合字典以无引号标准格式输出：
    '{figure: IV, mood: EIO, major_letter: E, minor_letter: I, concl_letter: O, major_layout: P-M, minor_layout: S-M}'
    """
    d = pack_full_code(premise1, premise2, conclusion)
    keys_order = ['figure', 'mood', 'major_letter', 'minor_letter', 'concl_letter', 'major_layout', 'minor_layout']
    items = [f"{k}: {d[k]}" for k in keys_order]
    return "{" + ", ".join(items) + "}"