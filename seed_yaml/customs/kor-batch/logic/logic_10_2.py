# logic_10_0.py
# Custom operators for categorical syllogism generation, parsing, validation, formatting, and analytics.
import random

# Valid moods per classical figure (including existential variants)
_VALID_MOODS = {
    'I':  ['AAA', 'EAE', 'AII', 'EIO', 'AAI', 'EAO'],  # Barbara, Celarent, Darii, Ferio, Barbari*, Celaront*
    'II': ['EAE', 'AEE', 'EIO', 'AOO', 'EAO'],         # Cesare, Camestres, Festino, Baroco, (EAO requires EI)
    'III': ['IAI', 'AII', 'OAO', 'EIO', 'AAI', 'EAO'], # Disamis, Datisi, Bocardo, Ferison, Darapti*, Felapton*
    'IV': ['AEE', 'IAI', 'EIO', 'EAO', 'AAI']          # Camenes, Dimaris, Fresison, Fesapo*, Bramantip*
}
# Moods that require existential import (EI) in traditional logic
_REQUIRES_EI = {'AAI', 'EAO'}

def _make_statement(letter, subj, pred):
    """
    Create a statement string using letters A/E/I/O and terms like S/M/P.
    A: ∀S⇒P
    E: ∀S⇒¬P
    I: ∃S⇒P
    O: ∃S⇒¬P
    """
    if letter not in ('A','E','I','O'):
        raise ValueError('Invalid letter for categorical proposition')
    if letter == 'A':
        return f'∀{subj}⇒{pred}'
    if letter == 'E':
        return f'∀{subj}⇒¬{pred}'
    if letter == 'I':
        return f'∃{subj}⇒{pred}'
    # O
    return f'∃{subj}⇒¬{pred}'

def _parse_statement(s):
    """
    Parse a statement like '∀M⇒P', '∀S⇒¬M', '∃P⇒M', '∃S⇒¬P'.
    Returns: (subject, predicate, quantifier, neg_consequent, letter)
    """
    s = s.strip()
    if '∀' in s:
        quant = '∀'
    elif '∃' in s:
        quant = '∃'
    else:
        raise ValueError('Statement must contain ∀ or ∃')
    parts = s.split('⇒')
    if len(parts) != 2:
        raise ValueError('Statement must contain ⇒')
    left = parts[0].replace('∀', '').replace('∃', '').strip()
    right = parts[1].strip()
    neg = False
    if right.startswith('¬'):
        neg = True
        right = right.replace('¬', '').strip()
    subj = left
    pred = right
    if quant == '∀' and not neg:
        letter = 'A'
    elif quant == '∀' and neg:
        letter = 'E'
    elif quant == '∃' and not neg:
        letter = 'I'
    else:
        letter = 'O'
    return subj, pred, quant, neg, letter

def _determine_figure(p1_tuple, p2_tuple):
    """
    Determine figure by positions of the middle term M in major (p1) and minor (p2).
    Figures:
      I:   Major M–P, Minor S–M
      II:  Major P–M, Minor S–M
      III: Major M–P, Minor M–S
      IV:  Major P–M, Minor M–S
    """
    s1, p1 = p1_tuple[0], p1_tuple[1]
    s2, p2 = p2_tuple[0], p2_tuple[1]
    if s1 == 'M' and p1 == 'P' and s2 == 'S' and p2 == 'M':
        return 'I'
    if s1 == 'P' and p1 == 'M' and s2 == 'S' and p2 == 'M':
        return 'II'
    if s1 == 'M' and p1 == 'P' and s2 == 'M' and p2 == 'S':
        return 'III'
    if s1 == 'P' and p1 == 'M' and s2 == 'M' and p2 == 'S':
        return 'IV'
    # Fallback by M positions (robustness)
    if s1 == 'M' and p2 == 'M':
        return 'I'
    if p1 == 'M' and p2 == 'M':
        return 'II'
    if s1 == 'M' and s2 == 'M':
        return 'III'
    if p1 == 'M' and s2 == 'M':
        return 'IV'
    raise ValueError('Cannot determine figure from given premises')

def _mood_to_props(figure, mood):
    """
    Build (p1, p2, c) strings from figure and mood.
    p1: major premise; p2: minor premise; c: conclusion.
    """
    if figure not in _VALID_MOODS or mood not in _VALID_MOODS[figure]:
        raise ValueError('Invalid figure–mood combination')
    maj, minr, concl = mood[0], mood[1], mood[2]
    # Subject and predicate per figure
    # Major:
    if figure in ('I', 'III'):
        maj_subj, maj_pred = 'M', 'P'
    else:
        maj_subj, maj_pred = 'P', 'M'
    # Minor:
    if figure in ('I', 'II'):
        min_subj, min_pred = 'S', 'M'
    else:
        min_subj, min_pred = 'M', 'S'
    # Conclusion always S ⇒ P
    c_subj, c_pred = 'S', 'P'
    p1 = _make_statement(maj, maj_subj, maj_pred)
    p2 = _make_statement(minr, min_subj, min_pred)
    c  = _make_statement(concl, c_subj, c_pred)
    return p1, p2, c

def has_depth(mood):
    """Require at least one of E/I/O to ensure non-trivial reasoning depth."""
    return any(ch in ('E', 'I', 'O') for ch in mood)

def get_display_templates(figure):
    """
    Return display templates for the three lines with parentheses to be filled: ().
    Dict keys: 'major', 'minor', 'conclusion'
    """
    if figure == 'I':
        return {'major': 'M()P', 'minor': 'S()M', 'conclusion': '∴S()P'}
    if figure == 'II':
        return {'major': 'P()M', 'minor': 'S()M', 'conclusion': '∴S()P'}
    if figure == 'III':
        return {'major': 'M()P', 'minor': 'M()S', 'conclusion': '∴S()P'}
    if figure == 'IV':
        return {'major': 'P()M', 'minor': 'M()S', 'conclusion': '∴S()P'}
    raise ValueError('Unknown figure')

def fill_line(template, letter):
    """Fill the single occurrence of () in a template like 'M()P' with the letter, keeping parentheses."""
    if letter is None:
        return template
    return template.replace('()', f'({letter})')

def generate_syllogism_instance():
    """
    Randomly sample a valid figure and mood with depth, then construct premises and conclusion.
    Filter out low-depth AAA to ensure multi-rule reasoning.
    Returns a dict with keys: figure, mood, p1, p2, c
    """
    figures = list(_VALID_MOODS.keys())
    while True:
        figure = random.choice(figures)
        mood = random.choice(_VALID_MOODS[figure])
        if has_depth(mood) and not (figure == 'I' and mood == 'AAA'):
            break
    p1, p2, c = _mood_to_props(figure, mood)
    return {'figure': figure, 'mood': mood, 'p1': p1, 'p2': p2, 'c': c}

def determine_syllogism(p1, p2, c):
    """
    Compute figure and mood for the syllogism.
    Returns string '[[{Figure}];[{Mood}]]'
    """
    st1 = _parse_statement(p1)
    st2 = _parse_statement(p2)
    stc = _parse_statement(c)
    figure = _determine_figure(st1, st2)
    mood = ''.join([st1[4], st2[4], stc[4]])
    return f'[[{figure}];[{mood}]]'

def fill_parentheses_for_lines(figure, mood):
    """
    Return the mood letters to fill into the three line-templates in order:
    '[[{major}];[{minor}];[{conclusion}]]'
    """
    if figure not in _VALID_MOODS or mood not in _VALID_MOODS[figure]:
        raise ValueError('Invalid figure–mood combination')
    return f'[[{mood[0]}];[{mood[1]}];[{mood[2]}]]'

def is_valid_instance(p1, p2, c):
    """
    Validate that the given strings form a standard valid syllogism:
    the computed figure–mood belongs to our valid set.
    """
    st1 = _parse_statement(p1)
    st2 = _parse_statement(p2)
    stc = _parse_statement(c)
    figure = _determine_figure(st1, st2)
    mood = ''.join([st1[4], st2[4], stc[4]])
    return mood in _VALID_MOODS.get(figure, [])

def existential_count_from_mood(mood):
    """Count I or O letters as existential components."""
    return sum(1 for ch in mood if ch in ('I', 'O'))

def compute_difficulty(figure, mood, clue_strength=0):
    """
    Heuristic difficulty: base on figure and existential/negative content, minus clue strength.
    - Figure weight: I=1, II=2, III=2, IV=3
    - Each I or O adds 1
    - Each E or O (negative) adds 1
    - Each clue strength point subtracts 1 (easier with more clues); here strength is number of prefilled lines (0–1)
    """
    fig_w = {'I': 1, 'II': 2, 'III': 2, 'IV': 3}[figure]
    exist = existential_count_from_mood(mood)
    negative = sum(1 for ch in mood if ch in ('E', 'O'))
    base = fig_w + exist + negative
    return max(1, base - int(clue_strength))

def choose_clue_config(figure, mood):
    """
    Decide how many and which lines to prefill as clues.
    Returns dict:
      {
        'strength': 0 or 1,
        'major': None or letter,
        'minor': None or letter,
        'conclusion': None or letter
      }
    Strategy (reduced salience):
      - With probability 0.92 give no clues.
      - With probability 0.08 give exactly one line as a clue, and only among 'major' or 'minor'.
      - Never give the conclusion line as a clue.
    """
    letters = {'major': mood[0], 'minor': mood[1], 'conclusion': mood[2]}
    r = random.random()
    if r < 0.92:
        return {'strength': 0, 'major': None, 'minor': None, 'conclusion': None}
    else:
        choice = random.choice(['major', 'minor'])
        return {
            'strength': 1,
            'major': letters['major'] if choice == 'major' else None,
            'minor': letters['minor'] if choice == 'minor' else None,
            'conclusion': None
        }

def apply_clues_to_templates(templates_dict, mood, clues_dict):
    """
    Apply clue letters to the three display templates.
    templates_dict: {'major': 'M()P', 'minor':'...', 'conclusion':'...'}
    clues_dict: {'major': None or 'A/E/I/O', ...}
    Returns dict with displayed strings: {'major': str, 'minor': str, 'conclusion': str}
    """
    out = {}
    for k in ['major', 'minor', 'conclusion']:
        tpl = templates_dict[k]
        letter = clues_dict.get(k, None)
        out[k] = fill_line(tpl, letter) if letter else tpl
    return out

def _letter_from_statement(s):
    """Extract A/E/I/O from a statement string."""
    return _parse_statement(s)[4]

def ensure_unique_puzzle(figure, mood, templates_dict, clues_dict, p1, p2, c):
    """
    Strengthened coherence and uniqueness check:
      - Mood derived from premises and conclusion equals the intended mood;
      - Figure derived from the two premises equals the intended figure;
      - Display templates contain the required keys;
      - Mood satisfies depth requirement (contains at least one of E/I/O, and not figure I with AAA);
      - Any prefilled clue letters must match the derived letters from premises (major/minor only);
      - Conclusion line must not be prefilled by design.
    """
    l_major = _letter_from_statement(p1)
    l_minor = _letter_from_statement(p2)
    l_concl = _letter_from_statement(c)
    derived_mood = ''.join([l_major, l_minor, l_concl])

    st1 = _parse_statement(p1)
    st2 = _parse_statement(p2)
    derived_figure = _determine_figure(st1, st2)

    mood_ok = (derived_mood == mood)
    figure_ok = (derived_figure == figure)
    tpl_ok = set(templates_dict.keys()) == {'major', 'minor', 'conclusion'}
    depth_ok = has_depth(mood) and not (figure == 'I' and mood == 'AAA')

    # Clue consistency checks
    clue_major = clues_dict.get('major', None)
    clue_minor = clues_dict.get('minor', None)
    clue_conclusion = clues_dict.get('conclusion', None)
    clues_ok = True
    if clue_major is not None and clue_major != l_major:
        clues_ok = False
    if clue_minor is not None and clue_minor != l_minor:
        clues_ok = False
    if clue_conclusion is not None:
        clues_ok = False  # conclusion must never be prefilled

    return mood_ok and figure_ok and tpl_ok and depth_ok and clues_ok

def build_meta_hints_text(mood):
    """
    Build a soft meta-hint string (kept for compatibility; not used in YAML now).
    """
    if random.random() < 0.5:
        return '提示：本题包含否定或存在成分至少一个'
    else:
        return '提示：无额外提示'

def _distribution_for_letter(letter):
    """
    Distribution rules for categorical propositions:
    Returns (subject_distributed, predicate_distributed)
      A: subject distributed, predicate undistributed
      E: subject distributed, predicate distributed
      I: subject undistributed, predicate undistributed
      O: subject undistributed, predicate distributed
    """
    if letter == 'A':
        return True, False
    if letter == 'E':
        return True, True
    if letter == 'I':
        return False, False
    if letter == 'O':
        return False, True
    raise ValueError('Invalid letter for distribution')

def classify_validity_and_distribution(p1, p2, c, figure, mood):
    """
    Return a canonical dict-string (legacy, kept for backward compatibility).
    """
    # Premise letters
    l_major = _letter_from_statement(p1)
    l_minor = _letter_from_statement(p2)
    l_concl = _letter_from_statement(c)

    # figure-dependent term positions
    if figure in ('I', 'III'):
        maj_subj, maj_pred = 'M', 'P'
    else:
        maj_subj, maj_pred = 'P', 'M'
    if figure in ('I', 'II'):
        min_subj, min_pred = 'S', 'M'
    else:
        min_subj, min_pred = 'M', 'S'
    concl_subj, concl_pred = 'S', 'P'

    # Distribution mapping
    maj_sd, maj_pd = _distribution_for_letter(l_major)
    min_sd, min_pd = _distribution_for_letter(l_minor)
    con_sd, con_pd = _distribution_for_letter(l_concl)

    # Aggregate distributions:
    S_premise = (min_subj == 'S' and min_sd) or (min_pred == 'S' and min_pd)
    S_concl = con_sd
    P_premise = (maj_subj == 'P' and maj_sd) or (maj_pred == 'P' and maj_pd)
    P_concl = con_pd
    M_major = (maj_subj == 'M' and maj_sd) or (maj_pred == 'M' and maj_pd)
    M_minor = (min_subj == 'M' and min_sd) or (min_pred == 'M' and min_pd)

    requires_existential = (mood in _REQUIRES_EI)
    valid = (mood in _VALID_MOODS.get(figure, []))

    result = {
        'valid': valid,
        'requires_existential': requires_existential,
        'distribution': {
            'S': {'premise': S_premise, 'conclusion': S_concl},
            'P': {'premise': P_premise, 'conclusion': P_concl},
            'M': {'major': M_major, 'minor': M_minor}
        }
    }
    return ("{'valid': " + str(result['valid']) +
            ", 'requires_existential': " + str(result['requires_existential']) +
            ", 'distribution': {" +
            "'S': {'premise': " + str(result['distribution']['S']['premise']) +
            ", 'conclusion': " + str(result['distribution']['S']['conclusion']) + "}, " +
            "'P': {'premise': " + str(result['distribution']['P']['premise']) +
            ", 'conclusion': " + str(result['distribution']['P']['conclusion']) + "}, " +
            "'M': {'major': " + str(result['distribution']['M']['major']) +
            ", 'minor': " + str(result['distribution']['M']['minor']) + "}" +
            "}}")

def classify_validity_and_distribution_flat(p1, p2, c, figure, mood):
    """
    Return a flat, fixed-format string without braces and quotes:
    valid=<bool>; requires_existential=<bool>; S=(premise:<bool>, conclusion:<bool>);
    P=(premise:<bool>, conclusion:<bool>); M=(major:<bool>, minor:<bool>)
    """
    # Premise letters
    l_major = _letter_from_statement(p1)
    l_minor = _letter_from_statement(p2)
    l_concl = _letter_from_statement(c)

    # figure-dependent term positions
    if figure in ('I', 'III'):
        maj_subj, maj_pred = 'M', 'P'
    else:
        maj_subj, maj_pred = 'P', 'M'
    if figure in ('I', 'II'):
        min_subj, min_pred = 'S', 'M'
    else:
        min_subj, min_pred = 'M', 'S'
    # Conclusion always S ⇒ P

    # Distribution mapping
    maj_sd, maj_pd = _distribution_for_letter(l_major)
    min_sd, min_pd = _distribution_for_letter(l_minor)
    con_sd, con_pd = _distribution_for_letter(l_concl)

    # Aggregate distributions:
    S_premise = (min_subj == 'S' and min_sd) or (min_pred == 'S' and min_pd)
    S_concl = con_sd
    P_premise = (maj_subj == 'P' and maj_sd) or (maj_pred == 'P' and maj_pd)
    P_concl = con_pd
    M_major = (maj_subj == 'M' and maj_sd) or (maj_pred == 'M' and maj_pd)
    M_minor = (min_subj == 'M' and min_sd) or (min_pred == 'M' and min_pd)

    requires_existential = (mood in _REQUIRES_EI)
    valid = (mood in _VALID_MOODS.get(figure, []))

    return (
        "valid=" + str(valid) +
        "; requires_existential=" + str(requires_existential) +
        "; S=(premise:" + str(S_premise) + ", conclusion:" + str(S_concl) + ")" +
        "; P=(premise:" + str(P_premise) + ", conclusion:" + str(P_concl) + ")" +
        "; M=(major:" + str(M_major) + ", minor:" + str(M_minor) + ")"
    )

# -----------------------------------------------------------------------------
# Display helpers to increase variety while keeping answers evaluable
# -----------------------------------------------------------------------------
def verbalize_statement(s):
    """
    Convert a symbolic statement to a concise Chinese verbal form:
      ∀S⇒P   -> 所有S都是P
      ∀S⇒¬P  -> 所有S都不是P
      ∃S⇒P   -> 有些S是P
      ∃S⇒¬P  -> 有些S不是P
    """
    subj, pred, quant, neg, _ = _parse_statement(s)
    if quant == '∀' and not neg:
        return f'所有{subj}都是{pred}'
    if quant == '∀' and neg:
        return f'所有{subj}都不是{pred}'
    if quant == '∃' and not neg:
        return f'有些{subj}是{pred}'
    # ∃ and neg
    return f'有些{subj}不是{pred}'

def build_premises_display(p1, p2, c):
    """
    Randomly choose among symbolic, verbal, or mixed display and optionally swap premise order.
    Returns a dict {'p1': str, 'p2': str, 'c': str} representing the order shown in the stem.
    """
    r = random.random()
    if r < 0.4:
        style = 'symbolic'
    elif r < 0.8:
        style = 'verbal'
    else:
        style = 'mixed'
    swap = random.random() < 0.5

    def fmt_symbolic(x): return x
    def fmt_verbal(x): return verbalize_statement(x)

    a, b = (p2, p1) if swap else (p1, p2)

    if style == 'symbolic':
        p1_out = fmt_symbolic(a)
        p2_out = fmt_symbolic(b)
        c_out = fmt_symbolic(c) if random.random() < 0.6 else fmt_verbal(c)
    elif style == 'verbal':
        p1_out = fmt_verbal(a)
        p2_out = fmt_verbal(b)
        c_out = fmt_verbal(c) if random.random() < 0.6 else fmt_symbolic(c)
    else:
        # mixed
        if random.random() < 0.5:
            p1_out = fmt_symbolic(a)
            p2_out = fmt_verbal(b)
        else:
            p1_out = fmt_verbal(a)
            p2_out = fmt_symbolic(b)
        c_out = fmt_symbolic(c) if random.random() < 0.5 else fmt_verbal(c)

    return {'p1': p1_out, 'p2': p2_out, 'c': c_out}

# -----------------------------------------------------------------------------
# Additional helper for explicit mapping text with randomized variants
# -----------------------------------------------------------------------------
def get_letter_mapping_text():
    """
    Return a concise mapping text for A/E/I/O to both formal pattern and Chinese phrasing.
    Multiple variants to increase textual diversity.
    """
    variants = [
        (
            "字母与表达对应关系 A 对应 形式 ∀X⇒Y 表述 所有X都是Y "
            "E 对应 形式 ∀X⇒¬Y 表述 所有X都不是Y "
            "I 对应 形式 ∃X⇒Y 表述 有些X是Y "
            "O 对应 形式 ∃X⇒¬Y 表述 有些X不是Y"
        ),
        (
            "命题类型说明 A 表示 全称肯定 形式 ∀X⇒Y 读作 所有X都是Y "
            "E 表示 全称否定 形式 ∀X⇒¬Y 读作 所有X都不是Y "
            "I 表示 特称肯定 形式 ∃X⇒Y 读作 有些X是Y "
            "O 表示 特称否定 形式 ∃X⇒¬Y 读作 有些X不是Y"
        ),
        (
            "A E I O 与语义对照 A 全称肯定 形式 ∀X⇒Y 含义 所有X都是Y "
            "E 全称否定 形式 ∀X⇒¬Y 含义 所有X都不是Y "
            "I 特称肯定 形式 ∃X⇒Y 含义 有些X是Y "
            "O 特称否定 形式 ∃X⇒¬Y 含义 有些X不是Y"
        ),
    ]
    return random.choice(variants)

# -----------------------------------------------------------------------------
# Compatibility helper functions for external synthesizer imports
# -----------------------------------------------------------------------------
def _letter_by_which(mood, which):
    """Return the letter for given mood and which in {'major','minor','conclusion'}."""
    if mood is None or which is None:
        return None
    if which == 'major':
        return mood[0]
    if which == 'minor':
        return mood[1]
    if which == 'conclusion':
        return mood[2]
    return None

def _filled_line_for_figure(figure, mood, which):
    """Return the filled text for a given figure, mood and line selector."""
    if figure not in _VALID_MOODS:
        return None
    templates = get_display_templates(figure)
    if which not in templates:
        return None
    letter = _letter_by_which(mood, which)
    if letter is None:
        return None
    return fill_line(templates[which], letter)

def fill_parentheses_figure1_line(*args, **kwargs):
    """
    Compatibility wrapper for figure I.
    Accepts mood and which as positional or keyword args.
    Optional: as_text=True returns filled line text, otherwise returns letter.
    """
    mood = kwargs.get('mood', None)
    which = kwargs.get('which', None)
    as_text = kwargs.get('as_text', True)
    if len(args) >= 1 and mood is None:
        mood = args[0]
    if len(args) >= 2 and which is None:
        which = args[1]
    if mood is None or which is None:
        return None
    if as_text:
        return _filled_line_for_figure('I', mood, which)
    return _letter_by_which(mood, which)

def fill_parentheses_figure2_line(*args, **kwargs):
    """
    Compatibility wrapper for figure II.
    Accepts mood and which as positional or keyword args.
    Optional: as_text=True returns filled line text, otherwise returns letter.
    """
    mood = kwargs.get('mood', None)
    which = kwargs.get('which', None)
    as_text = kwargs.get('as_text', True)
    if len(args) >= 1 and mood is None:
        mood = args[0]
    if len(args) >= 2 and which is None:
        which = args[1]
    if mood is None or which is None:
        return None
    if as_text:
        return _filled_line_for_figure('II', mood, which)
    return _letter_by_which(mood, which)

def fill_parentheses_figure3_line(*args, **kwargs):
    """
    Compatibility wrapper for figure III.
    Accepts mood and which as positional or keyword args.
    Optional: as_text=True returns filled line text, otherwise returns letter.
    """
    mood = kwargs.get('mood', None)
    which = kwargs.get('which', None)
    as_text = kwargs.get('as_text', True)
    if len(args) >= 1 and mood is None:
        mood = args[0]
    if len(args) >= 2 and which is None:
        which = args[1]
    if mood is None or which is None:
        return None
    if as_text:
        return _filled_line_for_figure('III', mood, which)
    return _letter_by_which(mood, which)

def fill_parentheses_figure4_line(*args, **kwargs):
    """
    Compatibility wrapper for figure IV.
    Accepts mood and which as positional or keyword args.
    Optional: as_text=True returns filled line text, otherwise returns letter.
    """
    mood = kwargs.get('mood', None)
    which = kwargs.get('which', None)
    as_text = kwargs.get('as_text', True)
    if len(args) >= 1 and mood is None:
        mood = args[0]
    if len(args) >= 2 and which is None:
        which = args[1]
    if mood is None or which is None:
        return None
    if as_text:
        return _filled_line_for_figure('IV', mood, which)
    return _letter_by_which(mood, which)