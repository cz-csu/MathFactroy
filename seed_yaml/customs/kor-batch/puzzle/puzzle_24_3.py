# puzzle_24_7.py
import random

VOWELS = set(list("AEIOU"))

def word_to_codes(s):
    """
    Map a string (e.g., 'EEL') to a list of int codes [4, 4, 11] with A->0.
    If s is a list of strings, return list of list of codes.
    """
    if isinstance(s, str):
        return [ord(ch.upper()) - ord('A') for ch in s]
    if isinstance(s, list):
        res = []
        for w in s:
            if not isinstance(w, str):
                raise TypeError("word_to_codes expects a string or list of strings")
            res.append([ord(ch.upper()) - ord('A') for ch in w])
        return res
    raise TypeError("word_to_codes expects a string or list of strings")


def num_to_char(n):
    """
    Map an int code 0..25 to uppercase letter 'A'..'Z'.
    """
    iv = int(n)
    if iv < 0 or iv > 25:
        raise ValueError("num_to_char expects 0..25")
    return chr(iv + ord('A'))


def grid_letters(model, rows, cols, cell):
    """
    Build an N x N grid of letters using the model assignment of cell[(row, col)].
    rows: list like ['r0','r1',...]; cols: ['c0','c1',...]
    cell: dict-like mapping (row, col) -> Z3 Int symbol in [0..25]
    Return: [['A','E','L'], ['E','R','A'], ['L','A','B']] for N=3, etc.
    """
    n = len(rows)
    grid = []
    for i in range(n):
        row_chars = []
        for j in range(n):
            v = model.evaluate(cell[(rows[i], cols[j])], model_completion=True)
            try:
                iv = v.as_long()
            except Exception:
                iv = int(str(v))
            row_chars.append(num_to_char(iv))
        grid.append(row_chars)
    return grid


def get_word_bank(n):
    """
    Return a large uppercase word bank of length-n words.
    """
    if n == 3:
        bank = [
            'ABE','ACE','ACT','ADD','AGE','AIR','ALE','ALL','AND','ANT','ANY','APT','ARC','ARM','ART','ASH','ASK',
            'BAD','BAG','BAN','BAR','BAT','BAY','BED','BEE','BEG','BET','BIB','BIG','BIN','BIT','BOX','BOY','BUG',
            'BUN','BUS','BUT','BUY','CAB','CAN','CAP','CAR','CAT','COW','CUB','CUP','CUT','DAY','DEN','DID','DIG',
            'DIN','DIP','DOG','DOT','DRY','DUE','EAR','EAT','EEL','EGG','END','FAR','FAT','FIG','FIN','FIT','FIX',
            'FOX','FUN','FUR','GAP','GAS','GET','GUM','GUN','GUY','GYM','HAT','HEN','HER','HID','HIP','HOP','HOT',
            'HOW','ICE','INK','ITS','JAM','JAR','JET','JOB','JOY','KEY','LAB','LAD','LAG','LAP','LAW','LAY','LED',
            'LEG','LET','LID','LIE','LOG','LOW','MAD','MAN','MAP','MAT','MAY','MEN','MET','MIX','MOM','MOP','MUD',
            'MUG','NET','NEW','NOD','NOT','NOW','NUT','OAK','OAR','ODD','OFF','OIL','OLD','ONE','ORB','OUR','OUT',
            'OWL','PAD','PAL','PAN','PAR','PAT','PAW','PAY','PEA','PEG','PEN','PET','PIE','PIG','PIN','PIT','POT',
            'PRO','PUT','RAG','RAM','RAN','RAP','RAT','RAW','RED','RIB','RID','RIG','RIM','RIP','ROD','ROG','ROT',
            'ROW','RUB','RUG','RUN','RUT','SAD','SAP','SAW','SEA','SEE','SEW','SHE','SHY','SIP','SIR','SIT','SIX',
            'SKY','SLY','SON','SOW','SOY','SUN','TAG','TAN','TAP','TAR','TEA','TEE','TEN','THE','TIN','TIP','TOP',
            'TOY','TRY','TUB','TUG','TWO','URN','USE','VAN','VAT','VET','WAR','WAS','WAY','WEB','WED','WET','WHO',
            'WHY','WIN','WIT','WOK','WON','YAK','YAM','YAP','YET','YOU','ZAP','ZIP','ZOO'
        ]
    elif n == 4:
        bank = [
            'ABLE','ACID','ACME','ACRE','AGED','AGOG','ALTO','ARCH','AREA','ARMY','ARTS','AUTO','BACK','BAIL','BALL',
            'BAND','BARN','BASE','BASH','BATH','BEAR','BEAT','BEND','BENT','BEST','BIDE','BIKE','BILL','BIND','BIRD',
            'BITE','BLUE','BOAT','BOLD','BOND','BONE','BOOK','BOOM','BOOT','BORN','BOSS','BOTH','BOWL','BULK','BURN',
            'BUSY','CALM','CARD','CARE','CARP','CART','CASE','CAST','CAVE','CENT','CHEF','CHEW','CITY','CLAY','CLIP',
            'CLUB','COAL','COAT','COIN','COLD','COME','COOL','COPY','CORE','COST','CROP','DALE','DARK','DATE','DAWN',
            'DEAR','DEBT','DEED','DEEP','DEER','DIAL','DIET','DIME','DINE','DING','DINT','DIVE','DOCK','DOOR','DOSE',
            'DOWN','DRAW','DROP','DRUM','DUCK','DUST','EACH','EARL','EARN','EASE','EASY','ECHO','EDGE','EDIT','ELSE',
            'EVEN','EVER','EVIL','EXIT','FACE','FACT','FAIL','FAIR','FAKE','FALL','FARM','FAST','FATE','FEAR','FEED',
            'FEEL','FELT','FILE','FILL','FILM','FIND','FINE','FIRE','FIRM','FISH','FIVE','FLAG','FLEW','FLOW','FOLD',
            'FONT','FOOD','FOOL','FOOT','FORK','FORM','FORT','FOWL','FUEL','FULL','GALE','GAME','GATE','GEAR','GIFT',
            'GIRL','GLOW','GOAL','GOAT','GOLD','GOLF','GOOD','GRAB','GRAD','GRIN','GROW','HALO','HALL','HALT','HAND',
            'HARD','HARE','HARM','HATE','HAVE','HAZE','HEAD','HEAR','HEAT','HELD','HELP','HERB','HERE','HERO','HIDE',
            'HIGH','HILL','HINT','HIRE','HOLD','HOLE','HOLY','HOME','HONEY','HONK','HOOD','HOOK','HOOP','HORN','HOST',
            'HOUR','HUGE','HUNG','HURT','ICED','IDEA','IDLE','IDOL','INCH','INFO','INTO','IRON','ISLE','ITEM','IVY'
        ]
    else:
        raise ValueError("Only 3 or 4 supported for grid size")
    bank = sorted(list({w.strip().upper() for w in bank if isinstance(w, str) and len(w.strip()) == n and w.isalpha()}))
    return bank


def _count_vowels_in_row(grid, i):
    return sum(1 for ch in grid[i] if ch in VOWELS)


def _count_vowels_in_col(grid, j):
    return sum(1 for i in range(len(grid)) if grid[i][j] in VOWELS)


def _row_sums(grid):
    return [sum(ord(ch) - ord('A') for ch in row) for row in grid]


def _col_sums(grid):
    n = len(grid)
    res = []
    for j in range(n):
        res.append(sum(ord(grid[i][j]) - ord('A') for i in range(n)))
    return res


def _base26_value(seq):
    # seq is a list of letters, A->0..Z->25, big-endian
    val = 0
    for ch in seq:
        val = val * 26 + (ord(ch) - ord('A'))
    return val


def _row_base_vals(grid):
    return [_base26_value(row) for row in grid]


def _col_base_vals(grid):
    n = len(grid)
    res = []
    for j in range(n):
        col = [grid[i][j] for i in range(n)]
        res.append(_base26_value(col))
    return res


def build_word_grid(n, bank=None, max_tries=20000):
    """
    Construct a consistent n x n letter grid and generate randomized internal clues.
    Returns a dict with across/down words and a set of clues ensuring uniqueness.
    Ensures at least one advanced clue among sum_rel / row_order / diag_vowel.
    Limits 'fix' clues to at most one to avoid trivialization.
    """
    if bank is None:
        bank = get_word_bank(n)
    if len(bank) < n:
        raise ValueError("Word bank too small for grid size")

    for _ in range(max_tries):
        rows = random.sample(bank, n)
        grid = [[rows[i][j] for j in range(n)] for i in range(n)]
        cols = [''.join(grid[i][j] for i in range(n)) for j in range(n)]
        if len(set(cols)) != n:
            continue
        if any(c not in bank for c in cols):
            continue

        def rand_distinct_pair():
            i1, j1 = random.randrange(n), random.randrange(n)
            i2, j2 = random.randrange(n), random.randrange(n)
            while i2 == i1 and j2 == j1:
                i2, j2 = random.randrange(n), random.randrange(n)
            return i1, j1, i2, j2

        i1, j1, i2, j2 = rand_distinct_pair()
        pair1_eq = (grid[i1][j1] == grid[i2][j2])

        if random.random() < 0.5:
            clue2_type = 'pair'
            k1, l1, k2, l2 = rand_distinct_pair()
            c2_eq = (grid[k1][l1] == grid[k2][l2])
            c2_pi = c2_pj = c2_is_vowel = None
        else:
            clue2_type = 'vowel'
            k1, l1 = random.randrange(n), random.randrange(n)
            c2_eq = None
            c2_pi, c2_pj = k1, l1
            c2_is_vowel = (grid[k1][l1] in VOWELS)

        center_is_vowel = False
        if n % 2 == 1:
            mid = n // 2
            center_is_vowel = (grid[mid][mid] in VOWELS)

        # Metrics for advanced clues
        r_sums = _row_sums(grid)
        c_sums = _col_sums(grid)
        r_vals = _row_base_vals(grid)

        # Makers
        def make_pair():
            a1, b1, a2, b2 = rand_distinct_pair()
            return {'type': 'pair', 'i1': a1, 'j1': b1, 'i2': a2, 'j2': b2, 'eq': grid[a1][b1] == grid[a2][b2]}

        def make_fix():
            a, b = random.randrange(n), random.randrange(n)
            code = ord(grid[a][b]) - ord('A')
            return {'type': 'fix', 'fi': a, 'fj': b, 'code': code}

        def make_vowel_count():
            if random.random() < 0.5:
                axis = 'row'
                idx = random.randrange(n)
                k = _count_vowels_in_row(grid, idx)
            else:
                axis = 'col'
                idx = random.randrange(n)
                k = _count_vowels_in_col(grid, idx)
            return {'type': 'vowel_count', 'axis': axis, 'idx': idx, 'k': k}

        def make_sum_rel():
            # Compare a row/col sum with another row/col sum
            if random.random() < 0.5:
                s1_axis, s1_idx = 'row', random.randrange(n)
            else:
                s1_axis, s1_idx = 'col', random.randrange(n)
            if random.random() < 0.5:
                s2_axis, s2_idx = 'row', random.randrange(n)
            else:
                s2_axis, s2_idx = 'col', random.randrange(n)
            v1 = r_sums[s1_idx] if s1_axis == 'row' else c_sums[s1_idx]
            v2 = r_sums[s2_idx] if s2_axis == 'row' else c_sums[s2_idx]
            if v1 < v2:
                rel = 'lt'
            elif v1 > v2:
                rel = 'gt'
            else:
                rel = 'eq'
            return {'type': 'sum_rel', 's1_axis': s1_axis, 's1_idx': s1_idx, 's2_axis': s2_axis, 's2_idx': s2_idx, 'rel': rel}

        def make_row_order():
            # Order by base-26 numeric among rows
            i = random.randrange(n)
            j = random.randrange(n)
            while j == i:
                j = random.randrange(n)
            lt = r_vals[i] < r_vals[j]
            return {'type': 'row_order', 'ri': i, 'rj': j, 'r_lt': lt}

        def make_diag_vowel():
            if random.random() < 0.5:
                diag = 'main'
                k = sum(1 for i in range(n) if grid[i][i] in VOWELS)
            else:
                diag = 'anti'
                k = sum(1 for i in range(n) if grid[i][n - 1 - i] in VOWELS)
            return {'type': 'diag_vowel', 'diag': diag, 'k': k}

        basic_makers = [make_pair, make_fix, make_vowel_count]
        advanced_makers = [make_sum_rel, make_row_order, make_diag_vowel]

        extra_num = random.choice([1, 2, 3])
        # ensure at least one advanced maker included, and limit fix to at most one
        extras_funcs = [random.choice(advanced_makers)]
        pool = basic_makers + advanced_makers
        while len(extras_funcs) < extra_num:
            m = random.choice(pool)
            if m == make_fix and any(f == make_fix for f in extras_funcs):
                continue
            extras_funcs.append(m)

        extras = [m() for m in extras_funcs[:extra_num]]

        # Flatten extras into e1_, e2_, e3_ with defaults
        e1 = extras[0] if len(extras) >= 1 else {'type': 'none'}
        e2 = extras[1] if len(extras) >= 2 else {'type': 'none'}
        e3 = extras[2] if len(extras) >= 3 else {'type': 'none'}

        def unpack_extra(e, prefix):
            out = {}
            t = e.get('type', 'none')
            out[f'{prefix}type'] = t
            # defaults for legacy types
            out[f'{prefix}i1'] = e.get('i1', 0)
            out[f'{prefix}j1'] = e.get('j1', 0)
            out[f'{prefix}i2'] = e.get('i2', 0)
            out[f'{prefix}j2'] = e.get('j2', 0)
            out[f'{prefix}eq'] = e.get('eq', False)
            out[f'{prefix}fi'] = e.get('fi', 0)
            out[f'{prefix}fj'] = e.get('fj', 0)
            out[f'{prefix}code'] = e.get('code', 0)
            out[f'{prefix}axis'] = e.get('axis', 'row')
            out[f'{prefix}idx'] = e.get('idx', 0)
            out[f'{prefix}k'] = e.get('k', 0)
            # advanced fields
            out[f'{prefix}s1_axis'] = e.get('s1_axis', 'row')
            out[f'{prefix}s1_idx'] = e.get('s1_idx', 0)
            out[f'{prefix}s2_axis'] = e.get('s2_axis', 'row')
            out[f'{prefix}s2_idx'] = e.get('s2_idx', 0)
            out[f'{prefix}rel'] = e.get('rel', 'eq')  # 'lt','gt','eq'
            out[f'{prefix}ri'] = e.get('ri', 0)
            out[f'{prefix}rj'] = e.get('rj', 1 if n > 1 else 0)
            out[f'{prefix}r_lt'] = e.get('r_lt', True)
            out[f'{prefix}diag'] = e.get('diag', 'main')  # 'main' or 'anti'
            out[f'{prefix}dv_k'] = e.get('k', 0)
            return out

        extra1 = unpack_extra(e1, 'e1_')
        extra2 = unpack_extra(e2, 'e2_')
        extra3 = unpack_extra(e3, 'e3_')

        result = {
            'across': rows,
            'down': cols,
            'grid': grid,
            'pair1': [i1, j1, i2, j2],
            'pair1_eq': pair1_eq,
            'clue2_type': clue2_type,
            'c2_i1': k1 if clue2_type == 'pair' else 0,
            'c2_j1': l1 if clue2_type == 'pair' else 0,
            'c2_i2': k2 if clue2_type == 'pair' else 0,
            'c2_j2': l2 if clue2_type == 'pair' else 0,
            'c2_eq': c2_eq if clue2_type == 'pair' else False,
            'c2_pi': c2_pi if clue2_type == 'vowel' else 0,
            'c2_pj': c2_pj if clue2_type == 'vowel' else 0,
            'c2_is_vowel': c2_is_vowel if clue2_type == 'vowel' else False,
            'center_is_vowel': center_is_vowel,
            'extra1_type': extra1['e1_type'],
            'extra2_type': extra2['e2_type'],
            'extra3_type': extra3['e3_type'],
        }
        result.update(extra1)
        result.update(extra2)
        result.update(extra3)
        return result

    raise RuntimeError("Failed to construct a valid grid within max_tries")