# logic_8_5.py
import random

# -------------------------------
# Base pools (kept and extended)
# -------------------------------

def build_subject_pool():
    return [
        'prime numbers', 'composite numbers', 'rational numbers', 'irrational numbers',
        'real numbers', 'natural numbers', 'integers', 'even numbers', 'odd numbers',
        'multiples of three', 'perfect squares',
        'triangles', 'quadrilaterals', 'pentagons', 'polygons',
        'right triangles', 'isosceles triangles', 'equilateral triangles', 'regular polygons',
        'mammals', 'birds', 'reptiles', 'amphibians', 'fish', 'insects',
        'vertebrates', 'invertebrates', 'animals',
        'planets', 'stars', 'galaxies',
        'chemical elements', 'metals', 'nonmetals', 'noble gases', 'halogens', 'alkali metals',
        'students', 'teachers', 'scientists', 'artists', 'writers', 'philosophers',
        'finite sets', 'infinite sets', 'countable sets', 'uncountable sets'
    ]

def build_predicate_pool():
    return [
        'integers', 'real numbers', 'rational numbers', 'irrational numbers',
        'positive numbers', 'negative numbers', 'even numbers', 'odd numbers',
        'natural numbers', 'countable sets', 'finite sets', 'infinite sets',
        'polygons', 'regular polygons', 'triangles', 'quadrilaterals',
        'animals', 'vertebrates', 'invertebrates', 'mammals', 'birds', 'reptiles', 'fish',
        'elements', 'metals', 'nonmetals', 'gases', 'noble gases', 'halogens',
        'living things', 'celestial bodies', 'professionals', 'creators'
    ]

def build_term_pool():
    """
    Unified, diverse plural noun phrase pool for syllogisms.
    Ensures wide coverage and easy 200+ instance generation.
    """
    base = set(build_subject_pool() + build_predicate_pool())
    extra = {
        'carnivores', 'herbivores', 'omnivores', 'predators', 'prey animals',
        'flying animals', 'aquatic animals', 'land animals',
        'primes greater than ten', 'even integers', 'odd integers',
        'multiples of five', 'square numbers', 'cube numbers',
        'connected graphs', 'trees', 'bipartite graphs',
        'poets', 'novelists', 'painters', 'composers', 'mathematicians', 'physicists',
        'planets with rings', 'dwarf planets', 'exoplanets',
        'chemical compounds', 'organic molecules', 'inorganic salts',
        'programmers', 'engineers', 'designers', 'managers',
        'languages', 'tonal languages', 'romance languages'
    }
    return list(base.union(extra))

# -------------------------------
# Simple pickers (kept)
# -------------------------------

def pick_sp(subject_pool, predicate_pool):
    if not subject_pool or not predicate_pool:
        raise ValueError('Pools must be non-empty.')
    for _ in range(10):
        s = random.choice(subject_pool)
        candidate_preds = [p for p in predicate_pool if p != s]
        if candidate_preds:
            p = random.choice(candidate_preds)
            return (s, p)
    s = random.choice(subject_pool)
    p = random.choice([x for x in predicate_pool if x != s] or predicate_pool)
    return (s, p)

def pick_smp(pool):
    """
    Pick three distinct plural terms S, M, P.
    """
    if len(pool) < 3:
        raise ValueError('Pool too small.')
    terms = random.sample(pool, 3)
    return (terms[0], terms[1], terms[2])

# -------------------------------
# Forms and patterns
# -------------------------------

def choose_form():
    forms = ['A', 'E', 'I', 'O']
    form = random.choice(forms)
    if form == 'A':
        qword = random.choice(['all', 'every'])
        copula = 'are'
    elif form == 'E':
        qword = random.choice(['no', 'none of the'])
        copula = 'are'
    elif form == 'I':
        qword = random.choice(['some', 'at least one'])
        copula = 'are'
    else:
        qword = random.choice(['some', 'at least one'])
        copula = 'are not'
    return {'form': form, 'qword': qword, 'copula': copula}

def choose_form_for(form_letter):
    """
    Pick synonyms bound to a specific form letter.
    """
    if form_letter == 'A':
        return {'form': 'A', 'qword': random.choice(['all', 'every']), 'copula': 'are'}
    if form_letter == 'E':
        return {'form': 'E', 'qword': random.choice(['no', 'none of the']), 'copula': 'are'}
    if form_letter == 'I':
        return {'form': 'I', 'qword': random.choice(['some', 'at least one']), 'copula': 'are'}
    if form_letter == 'O':
        return {'form': 'O', 'qword': random.choice(['some', 'at least one']), 'copula': 'are not'}
    raise ValueError('Invalid form letter')

def choose_pattern(form_dict):
    form = form_dict.get('form')
    patterns = ['plain', 'among']
    if form in ('A', 'E'):
        weights = [0.6, 0.4]
    else:
        weights = [0.5, 0.5]
    return random.choices(patterns, weights=weights, k=1)[0]

def build_sentence(pattern, qword, subject, copula, predicate):
    if not all(isinstance(x, str) and x.strip() for x in [qword, subject, copula, predicate]):
        raise ValueError('Q, S, C, P must be non-empty strings.')
    if pattern == 'among':
        return 'Among ' + subject + ', ' + qword + ' ' + copula + ' ' + predicate + '.'
    return qword.capitalize() + ' ' + subject + ' ' + copula + ' ' + predicate + '.'

def build_categorical_sentence(form_letter, left_term, right_term):
    """
    Wrapper: choose synonyms for given form, choose a pattern, and build the sentence.
    Returns (sentence, form_dict, pattern)
    """
    fd = choose_form_for(form_letter)
    patt = choose_pattern(fd)
    sent = build_sentence(patt, fd['qword'], left_term, fd['copula'], right_term)
    return sent, fd, patt

# -------------------------------
# Valid moods and figures
# -------------------------------

_VALID_MOODS = [
    # Figure 1
    {'code': 'AAA-1', 'figure': 1, 'major': 'A', 'minor': 'A', 'conclusion': 'A',
     'major_rel': ('M', 'P'), 'minor_rel': ('S', 'M')},
    {'code': 'EAE-1', 'figure': 1, 'major': 'E', 'minor': 'A', 'conclusion': 'E',
      'major_rel': ('M', 'P'), 'minor_rel': ('S', 'M')},
    {'code': 'AII-1', 'figure': 1, 'major': 'A', 'minor': 'I', 'conclusion': 'I',
      'major_rel': ('M', 'P'), 'minor_rel': ('S', 'M')},
    {'code': 'EIO-1', 'figure': 1, 'major': 'E', 'minor': 'I', 'conclusion': 'O',
      'major_rel': ('M', 'P'), 'minor_rel': ('S', 'M')},
    # Figure 2
    {'code': 'EAE-2', 'figure': 2, 'major': 'E', 'minor': 'A', 'conclusion': 'E',
      'major_rel': ('P', 'M'), 'minor_rel': ('S', 'M')},
    {'code': 'AEE-2', 'figure': 2, 'major': 'A', 'minor': 'E', 'conclusion': 'E',
      'major_rel': ('P', 'M'), 'minor_rel': ('S', 'M')},
    {'code': 'EIO-2', 'figure': 2, 'major': 'E', 'minor': 'I', 'conclusion': 'O',
      'major_rel': ('P', 'M'), 'minor_rel': ('S', 'M')},
    {'code': 'AOO-2', 'figure': 2, 'major': 'A', 'minor': 'O', 'conclusion': 'O',
      'major_rel': ('P', 'M'), 'minor_rel': ('S', 'M')},
    # Figure 3
    {'code': 'AII-3', 'figure': 3, 'major': 'A', 'minor': 'I', 'conclusion': 'I',
      'major_rel': ('M', 'P'), 'minor_rel': ('M', 'S')},
    {'code': 'IAI-3', 'figure': 3, 'major': 'I', 'minor': 'A', 'conclusion': 'I',
      'major_rel': ('M', 'P'), 'minor_rel': ('M', 'S')},
    {'code': 'EIO-3', 'figure': 3, 'major': 'E', 'minor': 'I', 'conclusion': 'O',
      'major_rel': ('M', 'P'), 'minor_rel': ('M', 'S')},
    # Figure 4
    {'code': 'AEE-4', 'figure': 4, 'major': 'A', 'minor': 'E', 'conclusion': 'E',
      'major_rel': ('P', 'M'), 'minor_rel': ('M', 'S')},
    {'code': 'IAI-4', 'figure': 4, 'major': 'I', 'minor': 'A', 'conclusion': 'I',
      'major_rel': ('P', 'M'), 'minor_rel': ('M', 'S')},
    {'code': 'EIO-4', 'figure': 4, 'major': 'E', 'minor': 'I', 'conclusion': 'O',
      'major_rel': ('P', 'M'), 'minor_rel': ('M', 'S')}
]

def choose_valid_mood():
    """
    Randomly choose a valid syllogism mood-figure configuration from curated list.
    """
    m = random.choice(_VALID_MOODS)
    return dict(m)

# -------------------------------
# Build the full syllogism
# -------------------------------

def build_syllogism(S, M, P, mood):
    """
    Build premise sentences and conclusion sentence with synonyms and patterns.
    Returns a dict with:
      premise1_text, premise2_text, conclusion_text
      premise1_form_dict, premise2_form_dict, conclusion_form_dict
      premise1_pattern, premise2_pattern, conclusion_pattern
      concl_parts: {'qword','subject','copula','predicate'}
    Conventions:
      - Major premise is listed first (premise1), minor second (premise2).
      - Conclusion is always rendered in the plain pattern to ensure consistent surface form.
    """
    term_map = {'S': S, 'M': M, 'P': P}

    # Major premise
    maj_left, maj_right = mood['major_rel']
    maj_text, maj_fd, maj_pat = build_categorical_sentence(mood['major'], term_map[maj_left], term_map[maj_right])

    # Minor premise
    min_left, min_right = mood['minor_rel']
    min_text, min_fd, min_pat = build_categorical_sentence(mood['minor'], term_map[min_left], term_map[min_right])

    # Conclusion uses S-P orientation; force plain pattern for robustness
    concl_fd = choose_form_for(mood['conclusion'])
    concl_pat = 'plain'
    concl_text = build_sentence(concl_pat, concl_fd['qword'], S, concl_fd['copula'], P)

    pack = {
        'premise1_text': maj_text,
        'premise2_text': min_text,
        'conclusion_text': concl_text,
        'premise1_form_dict': maj_fd,
        'premise2_form_dict': min_fd,
        'conclusion_form_dict': concl_fd,
        'premise1_pattern': maj_pat,
        'premise2_pattern': min_pat,
        'conclusion_pattern': concl_pat,
        'concl_parts': {
            'qword': concl_fd['qword'],
            'subject': S,
            'copula': concl_fd['copula'],
            'predicate': P
        }
    }
    return pack

# -------------------------------
# Option mapping and formatting
# -------------------------------

def random_option_map():
    letters = ['A', 'B', 'C', 'D']
    comps = ['Q', 'S', 'C', 'P']
    random.shuffle(comps)
    return {letters[i]: comps[i] for i in range(4)}

def format_options_text(opt_map, qword, subject, copula, predicate):
    comp_text = {'Q': qword, 'S': subject, 'C': copula, 'P': predicate}
    parts = []
    for letter in ['A', 'B', 'C', 'D']:
        comp = opt_map[letter]
        parts.append(letter + '.' + comp_text[comp])
    # Standardize with semicolons for readability and stable parsing
    return '; '.join(parts)

# -------------------------------
# Answers and validation
# -------------------------------

def compute_spcq_answer(opt_map):
    inv = {v: k for k, v in opt_map.items()}
    sL = inv['S']
    pL = inv['P']
    cL = inv['C']
    qL = inv['Q']
    return f'[[{sL}];[{pL}];[{cL}];[{qL}]]'

def compute_form_answer(form_dict):
    f = form_dict.get('form')
    if f not in ('A', 'E', 'I', 'O'):
        raise ValueError('Invalid form.')
    return f

def compute_forms_triplet_str(mood):
    """
    Return 'X-Y-Z' for (premise1, premise2, conclusion) letters.
    """
    return f"{mood['major']}-{mood['minor']}-{mood['conclusion']}"

def compute_mood_code_answer(mood):
    return mood.get('code')

def mood_code_consistency(mood):
    """
    Verify that mood['code'] equals '<major><minor><conclusion>-<figure>'.
    This matches the problem's required format, e.g., 'AAA-1'.
    """
    expected = f"{mood['major']}{mood['minor']}{mood['conclusion']}-{mood.get('figure')}"
    return compute_mood_code_answer(mood) == expected

def validate_unique_options(qword, subject, copula, predicate):
    items = [qword, subject, copula, predicate]
    if not all(isinstance(x, str) and x.strip() for x in items):
        return False
    return len(set(items)) == 4

def validate_opt_map(opt_map):
    if set(opt_map.keys()) != {'A', 'B', 'C', 'D'}:
        return False
    vals = list(opt_map.values())
    return set(vals) == {'Q', 'S', 'C', 'P'} and len(vals) == 4

def validate_sentence_coverage(qword, subject, copula, predicate, sentence):
    """
    Robust coverage check: case-insensitive, tolerant to punctuation and pattern differences.
    """
    if not isinstance(sentence, str) or not sentence:
        return False
    s_lower = sentence.lower()
    q_ok = qword.lower() in s_lower
    s_ok = subject.lower() in s_lower
    c_ok = copula.lower() in s_lower
    p_ok = predicate.lower() in s_lower
    return q_ok and s_ok and c_ok and p_ok

def validate_syllogism_pack(pack):
    """
    Ensure internal consistency of the generated syllogism.
    """
    if not isinstance(pack, dict):
        return False
    try:
        c = pack['conclusion_text']
        fdc = pack['conclusion_form_dict']
        cp = pack['concl_parts']
        if not validate_unique_options(cp['qword'], cp['subject'], cp['copula'], cp['predicate']):
            return False
        if not validate_sentence_coverage(cp['qword'], cp['subject'], cp['copula'], cp['predicate'], c):
            return False
        if fdc['form'] not in ('A', 'E', 'I', 'O'):
            return False
    except Exception:
        return False
    return True

def validate_options_text(options_text, opt_map, qword, subject, copula, predicate):
    """
    Ensure options_text matches opt_map and the four components exactly once,
    using exact 'Letter.Component' tokens to avoid substring collision.
    """
    if not isinstance(options_text, str) or not options_text.strip():
        return False
    comp_text = {'Q': qword, 'S': subject, 'C': copula, 'P': predicate}
    # Check token presence and exact-once count
    for letter in ['A', 'B', 'C', 'D']:
        comp = opt_map.get(letter)
        if comp not in comp_text:
            return False
        token = letter + '.' + comp_text[comp]
        if token not in options_text:
            return False
        if options_text.count(token) != 1:
            return False
    return True

def extract_subject_from_sentence(sentence):
    """
    Heuristic helper used in validate_syllogism_pack: not used for grading.
    """
    if sentence.startswith('Among '):
        try:
            after = sentence.split('Among ')[1]
            subj = after.split(',')[0].strip()
            return subj if subj else 'X'
        except Exception:
            return 'X'
    else:
        try:
            parts = sentence.split(' ')
            subj = ' '.join(parts[1:-2]).strip()
            return subj if subj else 'X'
        except Exception:
            return 'X'

def difficulty_score(form_dict, pattern=None):
    base = 1
    f = form_dict.get('form')
    if f in ('E', 'O'):
        base += 1
    if pattern == 'among':
        base += 0.5
    return int(min(3, round(base)))

def difficulty_score_syllogism(mood, patterns):
    """
    Score 1..3 by combining:
      - any E/O in premises or conclusion +0.8
      - figure not 1 +0.5
      - presence of 'among' increases difficulty a bit
    """
    base = 1.0
    forms = [mood['major'], mood['minor'], mood['conclusion']]
    if any(f in ('E', 'O') for f in forms):
        base += 0.8
    if mood.get('figure') != 1:
        base += 0.5
    if any(p == 'among' for p in patterns):
        base += 0.3
    return int(min(3, round(base)))

def get_field(d, key):
    """
    Safe dict getter exposed to YAML to avoid nested-quote indexing in templates.
    """
    return d[key]