# cipher_14_7.py
import random
import string


def clean_upper_letters(text: str) -> str:
    """
    Keep only alphabetic characters and convert to uppercase.
    Non-letters are removed.
    """
    if text is None:
        return ''
    letters_only = ''.join(ch for ch in text if ch.isalpha())
    return letters_only.upper()


def clean_letters(text: str) -> str:
    """
    Keep only alphabetic characters and preserve original case.
    Non-letters are removed.
    """
    if text is None:
        return ''
    return ''.join(ch for ch in text if ch.isalpha())


def encrypt_caesar(s: str, shift: int) -> str:
    """
    Caesar cipher on an uppercase-only string s with given shift.
    Only A-Z are processed; other characters (if any) are ignored.
    """
    if s is None:
        return ''
    shift = shift % 26
    out = []
    for ch in s:
        if 'A' <= ch <= 'Z':
            base = ord('A')
            pos = ord(ch) - base
            new_pos = (pos + shift) % 26
            out.append(chr(base + new_pos))
        # skip non-letters if any
    return ''.join(out)


def atbash(s: str) -> str:
    """
    Atbash substitution for uppercase letters.
    A<->Z, B<->Y, ...; assumes A-Z only.
    """
    if s is None:
        return ''
    out = []
    for ch in s:
        if 'A' <= ch <= 'Z':
            out.append(chr(ord('Z') - (ord(ch) - ord('A'))))
    return ''.join(out)


def reverse_str(s: str) -> str:
    if s is None:
        return ''
    return s[::-1]


def rotate_left(s: str, k: int) -> str:
    if s is None:
        return ''
    if len(s) == 0:
        return s
    k = k % len(s)
    return s[k:] + s[:k]


def rotate_right(s: str, k: int) -> str:
    if s is None:
        return ''
    if len(s) == 0:
        return s
    k = k % len(s)
    if k == 0:
        return s
    return s[-k:] + s[:-k]


def interleave_halves(s: str) -> str:
    """
    Split s into left and right halves (left gets the extra char when odd).
    Interleave as L0, R0, L1, R1, ...
    """
    if s is None:
        return ''
    n = len(s)
    if n <= 1:
        return s
    mid = (n + 1) // 2  # left longer when odd
    left = s[:mid]
    right = s[mid:]
    out = []
    for i in range(mid):
        out.append(left[i])
        if i < len(right):
            out.append(right[i])
    return ''.join(out)


def drop_every(s: str, k: int) -> str:
    """
    Delete every k-th character when counting positions from 1 left to right.
    k >= 2 recommended; if k <= 1, return empty by specification pressure.
    """
    if s is None:
        return ''
    if k is None or k <= 1:
        return ''
    out = [ch for idx, ch in enumerate(s, start=1) if idx % k != 0]
    return ''.join(out)


def take_every(s: str, k: int) -> str:
    """
    Keep only every k-th character when counting positions from 1 left to right.
    """
    if s is None:
        return ''
    if k is None or k <= 0:
        return ''
    out = [ch for idx, ch in enumerate(s, start=1) if idx % k == 0]
    return ''.join(out)


def chunk_reverse_order(s: str, k: int) -> str:
    """
    Split s into chunks of length k (last chunk may be shorter),
    reverse the order of chunks, keep chunk-internal order.
    """
    if s is None:
        return ''
    if k is None or k <= 1:
        return s
    chunks = [s[i:i + k] for i in range(0, len(s), k)]
    chunks.reverse()
    return ''.join(chunks)


def clean_and_caesar(text: str, shift: int) -> str:
    """
    Clean non-letters, uppercase the result, then apply Caesar cipher with shift.
    """
    cleaned = clean_upper_letters(text)
    return encrypt_caesar(cleaned, shift)


def rand_upper_word(min_len: int, max_len: int) -> str:
    """
    Generate a random uppercase word with length uniformly sampled in [min_len, max_len].
    """
    if min_len is None or max_len is None or min_len <= 0 or max_len < min_len:
        min_len, max_len = 3, 8
    L = random.randint(min_len, max_len)
    return ''.join(random.choice(string.ascii_uppercase) for _ in range(L))


def gen_noisy_text_profile(n: int, profile: int, seed_letters_num: int) -> str:
    """
    Generate a noisy plaintext string of length around n with a given profile:
      profile=0: balanced
      profile=1: letter-heavy
      profile=2: digit-heavy
      profile=3: punctuation-heavy
    Ensures at least seed_letters_num letters appear and includes some non-letter chars.
    Avoids braces and quotes in punctuation to keep YAML-safe rendering.
    """
    # sanitize inputs
    if n is None or n <= 0:
        n = 16
    if seed_letters_num is None or seed_letters_num < 1:
        seed_letters_num = 4
    profile = 0 if profile is None else int(profile) % 4

    letters = string.ascii_letters
    digits = string.digits
    # exclude braces and quotes to avoid YAML desc conflicts
    punct = '-_!@#$%^&*.,;:'
    # include some spaces
    spaces = ' ' * max(1, n // 8)

    # choose weights by profile
    if profile == 0:  # balanced
        weights = {'L': 4, 'D': 2, 'P': 2, 'S': 2}
    elif profile == 1:  # letter-heavy
        weights = {'L': 7, 'D': 1, 'P': 1, 'S': 1}
    elif profile == 2:  # digit-heavy
        weights = {'L': 2, 'D': 5, 'P': 1, 'S': 2}
    else:  # punctuation-heavy
        weights = {'L': 2, 'D': 1, 'P': 5, 'S': 2}

    # seed at least seed_letters_num letters
    base = [random.choice(letters) for _ in range(seed_letters_num)]
    # also seed at least one non-letter to enforce the cleaning step being non-trivial
    base.append(random.choice(digits + punct + ' '))

    # compute remaining length around n
    target_len = max(12, min(2 * n, n + random.randint(-2, 2)))
    remaining = max(0, target_len - len(base))

    # generate remaining characters according to profile weights
    choices = []
    for _ in range(remaining):
        kind_draw = random.choices(
            population=['L', 'D', 'P', 'S'],
            weights=[weights['L'], weights['D'], weights['P'], weights['S']],
            k=1
        )[0]
        if kind_draw == 'L':
            choices.append(random.choice(letters))
        elif kind_draw == 'D':
            choices.append(random.choice(digits))
        elif kind_draw == 'P':
            choices.append(random.choice(punct))
        else:
            choices.append(' ')
    base.extend(choices)
    random.shuffle(base)
    return ''.join(base)


def _num_to_cn(n: int) -> str:
    # for display: 一二三四五六七八九十
    cn_map = {1: '一', 2: '二', 3: '三', 4: '四', 5: '五', 6: '六', 7: '七', 8: '八', 9: '九', 10: '十'}
    return cn_map.get(n, str(n))


def is_upper_letters(s: str) -> bool:
    """
    Return True iff s is a non-empty string consisting only of A-Z.
    """
    if s is None or len(s) == 0:
        return False
    for ch in s:
        if not ('A' <= ch <= 'Z'):
            return False
    return True


def apply_pipeline(text: str, pipeline: list) -> str:
    """
    Apply a pipeline of operations to the given text.
    Each step is a dict with 'op' and optional 'k'.
    """
    s = text if text is not None else ''
    for st in pipeline:
        op = st.get('op')
        if op == 'clean_letters':
            s = clean_letters(s)
        elif op == 'upper':
            s = s.upper() if s is not None else ''
        elif op == 'reverse':
            s = reverse_str(s)
        elif op == 'rotate_left':
            k = int(st.get('k', 1))
            s = rotate_left(s, k)
        elif op == 'rotate_right':
            k = int(st.get('k', 1))
            s = rotate_right(s, k)
        elif op == 'caesar':
            k = int(st.get('k', 0)) % 26
            s = encrypt_caesar(s, k)
        elif op == 'atbash':
            s = atbash(s)
        elif op == 'drop_every':
            k = int(st.get('k', 2))
            s = drop_every(s, k)
        elif op == 'take_every':
            k = int(st.get('k', 2))
            s = take_every(s, k)
        elif op == 'interleave':
            s = interleave_halves(s)
        elif op == 'chunk_rev':
            k = int(st.get('k', 2))
            s = chunk_reverse_order(s, k)
        else:
            # ignore unknown op
            s = s
    return s


def apply_pipeline_upto(text: str, pipeline: list, mid_index: int) -> str:
    """
    Apply the first mid_index steps (1-based) of the pipeline to the text.
    """
    n = max(0, int(mid_index))
    n = min(n, len(pipeline))
    return apply_pipeline(text, pipeline[:n])


def prefix_lengths(text: str, pipeline: list, t: int) -> list:
    """
    Return the list of lengths after applying the first i steps for i=1..t.
    If t exceeds the number of steps, it uses the actual number of steps.
    """
    out = []
    s = text if text is not None else ''
    m = min(max(0, int(t)), len(pipeline))
    for i in range(m):
        s = apply_pipeline(s, [pipeline[i]])
        out.append(len(s))
    return out


def check_unique_instance(text: str, pipeline: list, mid_index: int) -> bool:
    """
    Heuristic uniqueness and quality check:
      - at least 4 steps
      - mid_index in [2, len(steps)-1]
      - cleaned upper non-empty and length >= 3
      - final != mid_result
      - at least one step changes the string
      - at least one step changes the length
      - all outputs from step 2 onward are non-empty uppercase A-Z only
    """
    try:
        if pipeline is None or len(pipeline) < 4:
            return False
        if mid_index < 2 or mid_index >= len(pipeline):
            return False
        cleaned = clean_upper_letters(text)
        if len(cleaned) < 3:
            return False
        # apply sequence and record states
        states = []
        s = text
        for i in range(len(pipeline)):
            s = apply_pipeline(s, [pipeline[i]])
            states.append(s)
        final_res = states[-1]
        mid_res = states[mid_index - 1]
        if final_res == '' or mid_res == '':
            return False
        if final_res == mid_res:
            return False
        # ensure some change occurs
        changed = any(states[i] != states[i - 1] for i in range(1, len(states)))
        if not changed:
            return False
        # ensure at least one length change
        len_changed = any(len(states[i]) != len(states[i - 1]) for i in range(1, len(states)))
        if not len_changed:
            return False
        # ensure step 2 onward are A-Z only and non-empty
        for i in range(1, len(states)):
            if not is_upper_letters(states[i]):
                return False
        return True
    except Exception:
        return False


def validate_prefix_lengths(text: str, pipeline: list, t: int, ans_list) -> bool:
    """
    Validate whether ans_list is exactly the list of lengths after the first t steps.
    Accepts integers or numeric strings in ans_list.
    """
    try:
        expected = prefix_lengths(text, pipeline, t)
        if not isinstance(ans_list, list):
            return False
        if len(ans_list) != len(expected):
            return False
        for a, e in zip(ans_list, expected):
            if int(a) != int(e):
                return False
        return True
    except Exception:
        return False


def rand_pipeline(shift_k: int, plaintext: str) -> dict:
    """
    Randomly generate a pipeline of text operations and a human-readable Chinese description.
    The pipeline always begins with:
      - clean_letters
      - upper
    Then add 3~5 operations with category constraints:
      - 至少一种改变长度的操作: drop_every(k in [2..4]) 或 take_every(k in [2..4])
      - 至少一种重排/反序操作: reverse / rotate_left(k in [1..3]) / rotate_right(k in [1..3]) / interleave / chunk_rev(k in [2..4])
      - 可选一种字母替换类: caesar(k=shift_k) 或 atbash
    Returns:
      {
        'pipeline': [{'op': 'clean_letters'}, {'op': 'upper'}, ...],
        'mid_index': int,               # between 2 and len(pipeline)-1
        'rules_text': str,              # multi-line Chinese steps with indices
        'mid_desc': str                 # a short desc like 前N步
      }
    Ensures instance passes check_unique_instance within bounded attempts.
    """
    def build_pipeline():
        steps = [{'op': 'clean_letters'}, {'op': 'upper'}]

        # candidates by category
        length_ops = [
            {'op': 'drop_every', 'k': random.randint(2, 4)},
            {'op': 'take_every', 'k': random.randint(2, 4)},
        ]
        order_ops = [
            {'op': 'reverse'},
            {'op': 'rotate_left', 'k': random.randint(1, 3)},
            {'op': 'rotate_right', 'k': random.randint(1, 3)},
            {'op': 'interleave'},
            {'op': 'chunk_rev', 'k': random.randint(2, 4)},
        ]
        subst_ops = [
            {'op': 'caesar', 'k': int(shift_k) % 26},
            {'op': 'atbash'},
        ]

        # ensure at least one length-op and one order-op
        chosen = []
        chosen.append(random.choice(length_ops))
        chosen.append(random.choice(order_ops))

        # optionally include one substitution op with 1/2 probability
        if random.random() < 0.5:
            chosen.append(random.choice(subst_ops))

        # add more diversity: from remaining pool without replacement
        pool_extra = []
        # avoid duplicates of same op type already chosen, but allow different params
        pool_extra.extend(length_ops)
        pool_extra.extend(order_ops)
        pool_extra.extend(subst_ops)
        # remove already chosen exact dicts
        pool_extra = [op for op in pool_extra if op not in chosen]

        # target total additional ops to reach 3~5 total extra ops
        extra_needed = random.randint(0, 2)  # chosen currently 2 or 3
        if extra_needed > 0 and len(pool_extra) > 0:
            extra_take = min(extra_needed, len(pool_extra))
            chosen.extend(random.sample(pool_extra, k=extra_take))

        random.shuffle(chosen)
        steps.extend(chosen)
        return steps

    def describe(steps):
        lines = []
        for idx, st in enumerate(steps, start=1):
            op = st['op']
            if op == 'clean_letters':
                text = f"步骤{_num_to_cn(idx)} 移除所有非字母字符"
            elif op == 'upper':
                text = f"步骤{_num_to_cn(idx)} 将剩余字符转为大写"
            elif op == 'reverse':
                text = f"步骤{_num_to_cn(idx)} 将字符串整体反转"
            elif op == 'rotate_left':
                text = f"步骤{_num_to_cn(idx)} 将字符串整体向左循环移动 {st.get('k', 1)} 位"
            elif op == 'rotate_right':
                text = f"步骤{_num_to_cn(idx)} 将字符串整体向右循环移动 {st.get('k', 1)} 位"
            elif op == 'caesar':
                text = f"步骤{_num_to_cn(idx)} 使用凯撒规则对每个字母右移 {st.get('k', 0)} 位"
            elif op == 'atbash':
                text = f"步骤{_num_to_cn(idx)} 使用对映规则将A和Z互换B和Y互换依此类推"
            elif op == 'drop_every':
                text = f"步骤{_num_to_cn(idx)} 从左到右按一为起点删除每第 {st.get('k', 2)} 个字符"
            elif op == 'take_every':
                text = f"步骤{_num_to_cn(idx)} 从左到右按一为起点仅保留每第 {st.get('k', 2)} 个字符"
            elif op == 'interleave':
                text = f"步骤{_num_to_cn(idx)} 将字符串分为左右两半左半多一时保留多一然后依次交错合并"
            elif op == 'chunk_rev':
                text = f"步骤{_num_to_cn(idx)} 将字符串按 {st.get('k', 2)} 分块再将各块顺序整体反转块内顺序不变"
            else:
                text = f"步骤{_num_to_cn(idx)} 未知操作"
            lines.append(text)
        return '\n'.join(lines)

    # bounded attempts for uniqueness
    for _ in range(60):
        steps = build_pipeline()
        if len(steps) < 4:
            continue
        mid_index = random.randint(2, max(2, len(steps) - 1))
        if check_unique_instance(plaintext, steps, mid_index):
            rules_text = describe(steps)
            mid_desc = f"完成前{_num_to_cn(mid_index)}步后的中间结果"
            return {
                'pipeline': steps,
                'mid_index': mid_index,
                'rules_text': rules_text,
                'mid_desc': mid_desc
            }
    # fallback deterministic safe pipeline (satisfies length-change and order-change)
    steps = [
        {'op': 'clean_letters'},
        {'op': 'upper'},
        {'op': 'reverse'},
        {'op': 'rotate_left', 'k': 2},
        {'op': 'drop_every', 'k': 3}
    ]
    mid_index = 3
    rules_text = describe(steps)
    mid_desc = f"完成前{_num_to_cn(mid_index)}步后的中间结果"
    return {
        'pipeline': steps,
        'mid_index': mid_index,
        'rules_text': rules_text,
        'mid_desc': mid_desc
    }