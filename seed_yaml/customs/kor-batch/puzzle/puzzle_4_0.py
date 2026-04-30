# filename: puzzle_4_0.py
from typing import Dict, List, Tuple, Set, Optional
import random

# Curated full-anagram families: base word -> list of valid anagrams (excluding the base itself).
# Only common words are included to keep puzzles fair. All entries are lowercase.
_FAMILIES: Dict[str, List[str]] = {
    # Larger families preferred for multiple unique constraints
    'listen': ['silent', 'enlist', 'tinsel', 'inlets'],
    'spare': ['parse', 'pears', 'reaps', 'rapes', 'spear'],
    'resin': ['rinse', 'risen', 'siren', 'reins'],
    'acres': ['cares', 'races', 'scare'],
    'stare': ['tears', 'rates', 'aster'],
    'stop': ['spot', 'pots', 'post', 'tops'],
    'evil': ['live', 'veil', 'vile'],
    'caret': ['crate', 'trace', 'react'],
    'staple': ['pastel', 'petals', 'plates', 'palest', 'pleats'],
    'recast': ['caster', 'reacts', 'traces', 'crates', 'carets'],
    'lament': ['mantel', 'mantle', 'mental'],
    # Smaller families retained to increase variability:
    'planet': ['platen'],
    'finder': ['friend'],
    'scone': ['cones'],
    'dusty': ['study'],
    'diary': ['dairy'],
    'thing': ['night'],
    'state': ['taste'],
    'rescue': ['secure'],
    'spider': ['prides'],
    'castor': ['costar', 'actors'],
    'arches': ['search', 'chaser'],
    'remain': ['marine', 'airmen'],
}

# -----------------------------
# Atom evaluation and rendering
# -----------------------------

def _alpha_min_letter(base: str) -> str:
    # Alphabetically earliest letter in base word
    return sorted(base)[0]

def _alpha_max_letter(base: str) -> str:
    return sorted(base)[-1]

def _word_bigrams(w: str) -> Set[str]:
    return {w[i:i+2] for i in range(len(w)-1)} if len(w) >= 2 else set()

def _word_trigrams(w: str) -> Set[str]:
    return {w[i:i+3] for i in range(len(w)-2)} if len(w) >= 3 else set()

def _holds_atom(base: str, w: str, ctype: str, param: str) -> bool:
    # Evaluate whether word w satisfies atom (ctype, param)
    if not w:
        return False
    if ctype == 'starts_with':
        return w[0] == param
    if ctype == 'ends_with':
        return w[-1] == param
    if ctype == 'contains_bigram':
        return param in _word_bigrams(w)
    if ctype == 'contains_trigram':
        return param in _word_trigrams(w)
    if ctype == 'pos_is':
        # param pos:ch, pos is 1-based
        try:
            pos_s, ch = param.split(':', 1)
            pos = int(pos_s)
            if 1 <= pos <= len(w):
                return w[pos-1] == ch
        except Exception:
            return False
        return False
    if ctype == 'starts_with_min_letter':
        return w[0] == _alpha_min_letter(base)
    if ctype == 'ends_with_max_letter':
        return w[-1] == _alpha_max_letter(base)
    if ctype == 'pos_from_base':
        # param p:k, both 1-based
        try:
            p_s, k_s = param.split(':', 1)
            p = int(p_s)
            k = int(k_s)
            if 1 <= p <= len(w) and 1 <= k <= len(base):
                return w[p-1] == base[k-1]
        except Exception:
            return False
        return False
    if ctype == 'contains_base_bigram':
        # param is start index i for base bigram (1-based), check that w contains base[i-1:i+1]
        try:
            i = int(param)
            if 1 <= i < len(base):
                pair = base[i-1:i+1]
                return pair in _word_bigrams(w)
        except Exception:
            return False
        return False
    return False

def _atom_text(base: str, ctype: str, param: str) -> str:
    # No quotes in any returned string
    if ctype == 'starts_with':
        return f'starts with letter {param}'
    if ctype == 'ends_with':
        return f'ends with letter {param}'
    if ctype == 'contains_bigram':
        return f'contains bigram {param} in order'
    if ctype == 'contains_trigram':
        return f'contains trigram {param} in order'
    if ctype == 'pos_is':
        pos_s, ch = param.split(':', 1)
        return f'letter at position {int(pos_s)} is {ch}'
    if ctype == 'starts_with_min_letter':
        m = _alpha_min_letter(base)
        return f'starts with the alphabetically earliest letter of the base word which is {m}'
    if ctype == 'ends_with_max_letter':
        M = _alpha_max_letter(base)
        return f'ends with the alphabetically latest letter of the base word which is {M}'
    if ctype == 'pos_from_base':
        p_s, k_s = param.split(':', 1)
        p = int(p_s)
        k = int(k_s)
        if 1 <= k <= len(base):
            return f'letter at position {p} equals the letter at position {k} of the base word which is {base[k-1]}'
        return f'letter at position {p} equals a specific letter from the base word'
    if ctype == 'contains_base_bigram':
        i = int(param)
        if 1 <= i < len(base):
            pair = base[i-1:i+1]
            return f'contains the bigram {pair} that appears consecutively in the base word'
        return f'contains a consecutive letter pair from the base word'
    return f'satisfies constraint {ctype} {param}'

# -----------------------------
# Unique atom discovery helpers
# -----------------------------

def _unique_atoms_single(cands: List[str]) -> List[Tuple[str, str, str]]:
    # Return single atoms that uniquely identify a word: (ctype, param, target)
    out: List[Tuple[str, str, str]] = []
    # starts_with
    by_first: Dict[str, List[str]] = {}
    for w in cands:
        by_first.setdefault(w[0], []).append(w)
    for ch, ws in by_first.items():
        if len(ws) == 1:
            out.append(('starts_with', ch, ws[0]))
    # ends_with
    by_last: Dict[str, List[str]] = {}
    for w in cands:
        by_last.setdefault(w[-1], []).append(w)
    for ch, ws in by_last.items():
        if len(ws) == 1:
            out.append(('ends_with', ch, ws[0]))
    # bigram
    by_bg: Dict[str, List[str]] = {}
    for w in cands:
        seen = set()
        for i in range(len(w)-1):
            bg = w[i:i+2]
            if bg not in seen:
                by_bg.setdefault(bg, []).append(w)
                seen.add(bg)
    for bg, ws in by_bg.items():
        if len(ws) == 1:
            out.append(('contains_bigram', bg, ws[0]))
    # trigram
    by_tg: Dict[str, List[str]] = {}
    for w in cands:
        seen = set()
        for i in range(len(w)-2):
            tg = w[i:i+3]
            if tg not in seen:
                by_tg.setdefault(tg, []).append(w)
                seen.add(tg)
    for tg, ws in by_tg.items():
        if len(ws) == 1:
            out.append(('contains_trigram', tg, ws[0]))
    # pos_is
    L = len(cands[0]) if cands else 0
    by_pos: Dict[Tuple[int, str], List[str]] = {}
    for w in cands:
        if len(w) != L:
            continue
        for i in range(L):
            key = (i, w[i])
            by_pos.setdefault(key, []).append(w)
    for (i, ch), ws in by_pos.items():
        if len(ws) == 1:
            out.append(('pos_is', f'{i+1}:{ch}', ws[0]))
    return out

def _all_atoms_for_word(base: str, w: str) -> List[Tuple[str, str]]:
    L = len(w)
    atoms: List[Tuple[str, str]] = []
    # classical
    atoms.append(('starts_with', w[0]))
    atoms.append(('ends_with', w[-1]))
    seen = set()
    for i in range(L-1):
        bg = w[i:i+2]
        if bg not in seen:
            atoms.append(('contains_bigram', bg))
            seen.add(bg)
    seen_t = set()
    for i in range(L-2):
        tg = w[i:i+3]
        if tg not in seen_t:
            atoms.append(('contains_trigram', tg))
            seen_t.add(tg)
    for i in range(L):
        atoms.append(('pos_is', f'{i+1}:{w[i]}'))
    # base derived
    if w[0] == _alpha_min_letter(base):
        atoms.append(('starts_with_min_letter', 'min'))
    if w[-1] == _alpha_max_letter(base):
        atoms.append(('ends_with_max_letter', 'max'))
    # pos_from_base at k in {1, mid, L}
    pivots = {1, L, (L+1)//2}
    for p in range(1, L+1):
        for k in pivots:
            if 1 <= k <= len(base) and w[p-1] == base[k-1]:
                atoms.append(('pos_from_base', f'{p}:{k}'))
    for i in range(1, len(base)):
        pair = base[i-1:i+1]
        if pair in _word_bigrams(w):
            atoms.append(('contains_base_bigram', f'{i}'))
    return atoms

def _index_atom_support(base: str, cands: List[str]) -> Dict[Tuple[str, str], Set[str]]:
    # Map atom -> set of words that satisfy it
    idx: Dict[Tuple[str, str], Set[str]] = {}
    for w in cands:
        for ctype, param in _all_atoms_for_word(base, w):
            idx.setdefault((ctype, param), set()).add(w)
    return idx

# -----------------------------
# Uniqueness verification
# -----------------------------

def _verify_unique(base: str, cands: List[str], constraints: List[Dict[str, object]]) -> None:
    # For each constraint, evaluate all cands and confirm exactly one equals its answer
    cset = set(cands)
    used_answers: Set[str] = set()
    for c in constraints:
        ans = c['answer']
        if ans not in cset:
            raise ValueError('Answer not in candidate set')
        atoms = c.get('atoms', [])
        if not atoms:
            raise ValueError('Constraint has no atoms')
        survivors = [w for w in cands if all(_holds_atom(base, w, a[0], a[1]) for a in atoms)]
        if len(survivors) != 1 or survivors[0] != ans:
            raise ValueError('Uniqueness violation in constraint verification')
        if ans in used_answers:
            raise ValueError('Duplicate answers across constraints')
        used_answers.add(ans)

# -----------------------------
# Public helper expected by external synthesizers
# -----------------------------

def pick_base_word(seed: Optional[int] = None, min_q: int = 2, max_q: int = 4) -> str:
    """
    Deterministically pick a base word whose anagram family size can support at least min_q constraints.
    This function exists to satisfy external import expectations.
    """
    rng = random.Random(seed)
    bases = list(_FAMILIES.keys())
    rng.shuffle(bases)
    # prefer families that can support the requested number of constraints
    for base in bases:
        if len(_FAMILIES.get(base, [])) >= max(1, int(min_q)):
            return base
    # fallback: return any base
    return bases[0] if bases else 'listen'

# -----------------------------
# Instance generator
# -----------------------------

def generate_instance(seed: int, min_q: int = 2, max_q: int = 4) -> Dict[str, object]:
    """
    Generate a single anagram puzzle instance with randomized composite constraints.
    Returns:
      {
        'base_word': str,
        'candidates': List[str],   # allowed anagram candidates shown to the solver
        'constraints': [
            {
              'answer': str,         # unique target anagram for this constraint
              'atoms': [(ctype, param), ...],  # internal atoms, used for validation only
              'text': str            # human friendly description summarizing the atoms
            },
            ...
        ]
      }
    Guarantees:
      - Each constraint singles out exactly one anagram among the candidates.
      - All selected constraints have distinct answers.
      - Most constraints are composite (two atoms) when possible.
      - Number of constraints is uniformly chosen between min_q and max_q, bounded by availability.
      - A uniqueness check validates the final set of constraints.
    """
    rng = random.Random(seed)
    # Sanitize bounds
    min_q = max(1, int(min_q))
    max_q = max(min_q, int(max_q))

    bases = list(_FAMILIES.keys())
    rng.shuffle(bases)

    for base in bases:
        cands = list(_FAMILIES.get(base, []))
        if len(cands) < min_q:
            continue

        # Build indices for atom supports
        idx = _index_atom_support(base, cands)

        # Try to build composite constraints per target
        target_words = cands[:]  # we will pick a subset later
        rng.shuffle(target_words)

        # Attempt to build an atom bank per target
        per_target_atoms: Dict[str, List[Tuple[str, str]]] = {
            w: _all_atoms_for_word(base, w) for w in cands
        }

        # Build candidate constraints: prefer pairs that uniquely identify a word
        candidate_constraints: List[Dict[str, object]] = []
        for w in target_words:
            atoms = per_target_atoms[w][:]
            rng.shuffle(atoms)

            # Search for a pair that uniquely identifies w
            found = None
            for i in range(len(atoms)):
                for j in range(i+1, len(atoms)):
                    a1 = atoms[i]
                    a2 = atoms[j]
                    support1 = idx.get(a1, set())
                    support2 = idx.get(a2, set())
                    inter = support1 & support2
                    if len(inter) == 1 and w in inter:
                        found = [a1, a2]
                        break
                if found:
                    break

            if found is not None:
                text = _atom_text(base, found[0][0], found[0][1]) + ' and ' + _atom_text(base, found[1][0], found[1][1])
                candidate_constraints.append({'answer': w, 'atoms': found, 'text': text})
            else:
                # Fallback to unique single atoms if available
                uniques = _unique_atoms_single(cands)
                rng.shuffle(uniques)
                single = None
                for ctype, param, target in uniques:
                    if target == w:
                        single = (ctype, param)
                        break
                if single is not None:
                    text = _atom_text(base, single[0], single[1])
                    candidate_constraints.append({'answer': w, 'atoms': [single], 'text': text})
                # else: no viable constraint for this word, skip it

        # Filter distinct answers and pick target_k of them
        if not candidate_constraints:
            continue

        # Deduplicate by answer keeping the first occurrence
        seen_ans = set()
        deduped: List[Dict[str, object]] = []
        for c in candidate_constraints:
            if c['answer'] in seen_ans:
                continue
            deduped.append(c)
            seen_ans.add(c['answer'])

        if len(deduped) < min_q:
            continue

        target_k = rng.randint(min_q, min(max_q, len(deduped)))
        rng.shuffle(deduped)
        chosen = deduped[:target_k]

        # Verify uniqueness rigorously
        _verify_unique(base, cands, chosen)

        # Randomize surface phrasing a bit by shuffling atom order in composite
        for c in chosen:
            if len(c['atoms']) == 2 and rng.random() < 0.5:
                a1, a2 = c['atoms']
                c['atoms'] = [a2, a1]
                c['text'] = _atom_text(base, a2[0], a2[1]) + ' and ' + _atom_text(base, a1[0], a1[1])

        # Build final constraint dicts to expose only text and answer
        constraints_dicts = [
            {
                'answer': c['answer'],
                'text': c['text']
            }
            for c in chosen
        ]

        return {
            'base_word': base,
            'candidates': cands,
            'constraints': constraints_dicts
        }

    raise ValueError('No eligible base word found to satisfy the requested number of unique constraints. Try a different seed or adjust bounds.')