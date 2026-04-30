# File: cipher_17_0.py
from random import choice, choices, randint
import string
from typing import List, Dict, Tuple


def choose_one(options: List):
    """Return a random element from a non-empty list."""
    if not isinstance(options, list) or len(options) == 0:
        raise ValueError("options must be a non-empty list")
    return choice(options)


def choose_sep_diff(prev: str) -> str:
    """
    Choose a separator different from prev from the allowed set {'#','|','/','~','^'}.
    Ensures that in double-stage pipelines, stage-B separator will not collide with
    any separator that might already exist in the stage-B plaintext.
    """
    allowed = ['#', '|', '/', '~', '^']
    if prev not in allowed:
        raise ValueError("prev must be one of allowed separators")
    candidates = [s for s in allowed if s != prev]
    return choice(candidates)


def gen_upper_string(length: int) -> str:
    """
    Generate a random uppercase alphabetic string of given length.
    """
    if not isinstance(length, int) or length <= 0:
        raise ValueError("length must be a positive integer")
    return ''.join(choices(string.ascii_uppercase, k=length))


def _row_direction_is_ltr(row_index: int, start_ltr: bool) -> bool:
    """
    Determine whether the given row should be left-to-right (True) or right-to-left (False)
    under snake rules. row_index is 0-based.
    If start_ltr is True: rows 0,2,4,... are LTR and 1,3,5,... are RTL.
    If start_ltr is False: rows 0,2,4,... are RTL and 1,3,5,... are LTR.
    """
    if not isinstance(row_index, int) or row_index < 0:
        raise ValueError("row_index must be a non-negative integer")
    return (row_index % 2 == 0) == start_ltr


def encrypt_flex(plaintext: str,
                 max_chars_per_line: int,
                 start_ltr: bool,
                 col_dir: str,
                 sep_char: str,
                 trailing: bool) -> str:
    """
    Flexible encryption:
      1) Split plaintext into lines with length <= max_chars_per_line.
      2) Apply a snake row pattern:
         - If start_ltr: rows at indices 0,2,4... are LTR; 1,3,5... are RTL.
         - If not start_ltr: rows at indices 0,2,4... are RTL; 1,3,5... are LTR.
      3) Determine number of columns as max row length.
      4) Read by columns:
         - If col_dir == 'down': top -> bottom
         - If col_dir == 'up': bottom -> top
      5) Join column segments using sep_char. Append sep_char at the end if trailing is True.
    """
    if not isinstance(plaintext, str):
        raise ValueError("plaintext must be a string")
    if not isinstance(max_chars_per_line, int) or max_chars_per_line <= 0:
        raise ValueError("max_chars_per_line must be a positive integer")
    if col_dir not in ('down', 'up'):
        raise ValueError("col_dir must be 'down' or 'up'")
    if not isinstance(sep_char, str) or len(sep_char) != 1:
        raise ValueError("sep_char must be a single character")
    if not isinstance(trailing, bool):
        raise ValueError("trailing must be a boolean")

    # Build snake rows
    rows: List[str] = []
    idx = 0
    n = len(plaintext)
    row_idx = 0
    while idx < n:
        chunk = plaintext[idx: idx + max_chars_per_line]
        # Transform chunk according to snake pattern
        ltr = _row_direction_is_ltr(row_idx, start_ltr)
        chunk_t = chunk if ltr else chunk[::-1]
        rows.append(chunk_t)
        idx += max_chars_per_line
        row_idx += 1

    if len(rows) == 0:
        return sep_char if trailing else ""

    num_cols = max(len(r) for r in rows) if rows else 0

    # Create column segments according to column reading direction
    segments: List[str] = []
    for c in range(num_cols):
        col_chars = []
        if col_dir == 'down':
            r_iter = range(len(rows))
        else:
            r_iter = range(len(rows) - 1, -1, -1)
        for r in r_iter:
            if c < len(rows[r]):
                col_chars.append(rows[r][c])
        segments.append(''.join(col_chars))

    if trailing:
        return sep_char.join(segments) + sep_char
    else:
        return sep_char.join(segments)


def decrypt_flex(ciphertext: str,
                 num_lines: int,
                 start_ltr: bool,
                 col_dir: str,
                 sep_char: str,
                 trailing: bool) -> str:
    """
    Flexible decryption inverse of encrypt_flex:
      1) Split ciphertext into column segments by sep_char.
         - If trailing is True, ignore the final empty split part.
      2) Prepare a grid of num_lines rows and len(segments) columns.
      3) Fill each column:
         - If col_dir == 'down': first char of segment -> row 0, next -> row 1, etc.
         - If col_dir == 'up':   first char of segment -> row num_lines-1, next -> row num_lines-2, etc.
      4) Read rows left-to-right, but reverse those rows that were RTL in encryption:
         - If start_ltr: reverse rows with odd index (1,3,...)
         - If not start_ltr: reverse rows with even index (0,2,...)
      5) Concatenate to reconstruct plaintext.
    """
    if not isinstance(ciphertext, str):
        raise ValueError("ciphertext must be a string")
    if not isinstance(num_lines, int) or num_lines <= 0:
        raise ValueError("num_lines must be a positive integer")
    if col_dir not in ('down', 'up'):
        raise ValueError("col_dir must be 'down' or 'up'")
    if not isinstance(sep_char, str) or len(sep_char) != 1:
        raise ValueError("sep_char must be a single character")
    if not isinstance(trailing, bool):
        raise ValueError("trailing must be a boolean")

    raw_parts = ciphertext.split(sep_char)
    # Remove the last empty token if a trailing separator is present
    if trailing and len(raw_parts) > 0 and raw_parts[-1] == '':
        raw_parts = raw_parts[:-1]
    # Also drop any accidental empty segments to be robust
    segments = [seg for seg in raw_parts if seg != '']
    num_cols = len(segments)

    # Initialize grid with None
    grid: List[List[str]] = [[None for _ in range(num_cols)] for _ in range(num_lines)]

    # Fill grid column by column
    for c, seg in enumerate(segments):
        if col_dir == 'down':
            for i, ch in enumerate(seg):
                if i >= num_lines:
                    break
                grid[i][c] = ch
        else:  # 'up'
            for i, ch in enumerate(seg):
                r = num_lines - 1 - i
                if r < 0:
                    break
                grid[r][c] = ch

    # Read out rows, reversing those that were RTL in encryption
    result_chars: List[str] = []
    for r in range(num_lines):
        row_seq = [grid[r][c] for c in range(num_cols) if grid[r][c] is not None]
        was_ltr = _row_direction_is_ltr(r, start_ltr)
        if was_ltr:
            result_chars.extend(row_seq)
        else:
            result_chars.extend(reversed(row_seq))

    return ''.join(result_chars)


def make_rule_desc(width: int,
                   start_ltr: bool,
                   col_dir: str,
                   sep_char: str,
                   trailing: bool,
                   mode: str) -> str:
    """
    Construct a clear Chinese rule description string consistent with parameters.
    mode: 'encrypt' or 'decrypt'
    """
    if col_dir not in ('down', 'up'):
        raise ValueError("col_dir must be 'down' or 'up'")
    if mode not in ('encrypt', 'decrypt'):
        raise ValueError("mode must be 'encrypt' or 'decrypt'")
    row_part = '奇数行从左到右 偶数行从右到左' if start_ltr else '奇数行从右到左 偶数行从左到右'
    col_part = '按列自上而下读取' if col_dir == 'down' else '按列自下而上读取'
    sep_part = f'列之间使用{sep_char}作为分隔符'
    tail_part = '末尾再加一个分隔符' if trailing else '末尾不加分隔符'
    if mode == 'encrypt':
        return f'每行至多 {width} 个字符 采用蛇形行方向 {row_part} 然后{col_part} {sep_part} {tail_part}'
    else:
        return f'按列读取方向为{"自上而下" if col_dir == "down" else "自下而上"} 采用蛇形行方向 {row_part} {sep_part} {tail_part} 行数由题面给定'


def example_cipher(sep_char: str, trailing: bool) -> str:
    """
    Build an example showing the ciphertext format with the chosen separator policy.
    The example is minimal and neutral regarding the actual content.
    """
    base = f'[[AB{sep_char}CD'
    if trailing:
        return base + f'{sep_char}]]'
    else:
        return base + ']]'


def encode_sep(sep_char: str) -> int:
    """
    Map separator char to a numeric code:
    1 -> '#', 2 -> '|', 3 -> '/', 4 -> '~', 5 -> '^'
    """
    mapping = {'#': 1, '|': 2, '/': 3, '~': 4, '^': 5}
    if sep_char not in mapping:
        raise ValueError("unsupported separator")
    return mapping[sep_char]


def _detect_sep_and_trailing(ciphertext: str) -> Tuple[str, bool]:
    """
    Detect separator character and trailing flag from ciphertext.
    Assumes plaintext is uppercase letters only; sep is from set {'#','|','/','~','^'}.
    """
    seps = {'#', '|', '/', '~', '^'}
    cand = None
    for ch in ciphertext:
        if ch in seps:
            cand = ch
            break
    if cand is None:
        raise ValueError("separator not found in ciphertext")
    trailing = ciphertext.endswith(cand)
    return cand, trailing


def deduce_params_codes(plaintext: str, ciphertext: str) -> List[int]:
    """
    Given plaintext and ciphertext, deduce:
      width, start_ltr_code (1/0), col_dir_code (0/1), sep_code (1..5), trailing_code (1/0).
    Ensures uniqueness by checking which start_ltr/col_dir combo reproduces ciphertext.
    """
    sep_char, trailing = _detect_sep_and_trailing(ciphertext)
    raw_parts = ciphertext.split(sep_char)
    if trailing and raw_parts and raw_parts[-1] == '':
        raw_parts = raw_parts[:-1]
    segments = [seg for seg in raw_parts if seg != '']
    width = len(segments)

    matches: List[Tuple[bool, str]] = []
    for start_ltr in (True, False):
        for col_dir in ('down', 'up'):
            trial = encrypt_flex(plaintext, width, start_ltr, col_dir, sep_char, trailing)
            if trial == ciphertext:
                matches.append((start_ltr, col_dir))

    if len(matches) != 1:
        raise ValueError("parameters are not uniquely determined")

    start_ltr, col_dir = matches[0]
    return [
        width,
        1 if start_ltr else 0,
        0 if col_dir == 'down' else 1,
        encode_sep(sep_char),
        1 if trailing else 0
    ]


def gen_deduction_case() -> Dict[str, object]:
    """
    Generate a randomized deduction instance ensuring uniqueness:
    - Pick width in [3,8]
    - Pick length in [2*width, 5*width]
    - Random plaintext (uppercase)
    - Random start_ltr, col_dir, sep, trailing
    - Compute ciphertext by encrypt_flex
    - Verify deduce_params_codes returns exactly the intended configuration
    Return a dict with fields for YAML extraction.
    """
    seps = ['#', '|', '/', '~', '^']
    max_trials = 1000
    for _ in range(max_trials):
        width = randint(3, 8)
        length = randint(2 * width, 5 * width)
        plaintext = gen_upper_string(length)
        start_ltr = choose_one([True, False])
        col_dir = choose_one(['down', 'up'])
        sep_char = choose_one(seps)
        trailing = choose_one([True, False])

        ciphertext = encrypt_flex(plaintext, width, start_ltr, col_dir, sep_char, trailing)

        intended_codes = [
            width,
            1 if start_ltr else 0,
            0 if col_dir == 'down' else 1,
            encode_sep(sep_char),
            1 if trailing else 0
        ]
        try:
            deduced_codes = deduce_params_codes(plaintext, ciphertext)
        except Exception:
            continue

        if deduced_codes == intended_codes:
            return {
                'plaintext': plaintext,
                'ciphertext': ciphertext,
                'width': width,
                'start_ltr': start_ltr,
                'col_dir': col_dir,
                'sep': sep_char,
                'trailing': trailing,
                'answer_codes': deduced_codes
            }
    raise RuntimeError("failed to generate a unique deduction case within bounds")


def get_case_field(case: Dict[str, object], key: str):
    """Helper to fetch a field from a case dict."""
    if key not in case:
        raise KeyError(f"key {key} not found in case")
    return case[key]


def get_case_answer_codes(case: Dict[str, object]) -> List[int]:
    """Return the encoded answer list for the deduction case."""
    return get_case_field(case, 'answer_codes')


def chain_encrypt(plaintext: str,
                  w1: int, s1: bool, c1: str, p1: str, t1: bool,
                  w2: int, s2: bool, c2: str, p2: str, t2: bool) -> str:
    """
    Apply encryption twice:
      Stage A: encrypt_flex(plaintext, w1, s1, c1, p1, t1)
      Stage B: encrypt_flex(stageA_cipher, w2, s2, c2, p2, t2)
    Return the final ciphertext.
    """
    stage1 = encrypt_flex(plaintext, w1, s1, c1, p1, t1)
    return encrypt_flex(stage1, w2, s2, c2, p2, t2)


def chain_decrypt(ciphertext_final: str,
                  # Stage B parameters and lines first (we start by reversing B)
                  lines_b: int, s2: bool, c2: str, p2: str, t2: bool,
                  # Stage A parameters and lines second
                  lines_a: int, s1: bool, c1: str, p1: str, t1: bool) -> str:
    """
    Reverse double encryption:
      1) Decrypt stage B: decrypt_flex(ciphertext_final, lines_b, s2, c2, p2, t2) -> mid_text
      2) Decrypt stage A: decrypt_flex(mid_text, lines_a, s1, c1, p1, t1) -> original plaintext
    """
    mid_text = decrypt_flex(ciphertext_final, lines_b, s2, c2, p2, t2)
    return decrypt_flex(mid_text, lines_a, s1, c1, p1, t1)


def compute_lines_by_width(length: int, width: int) -> int:
    """
    Compute the number of rows when splitting a text of given length into lines
    of at most 'width' characters.
    """
    if not isinstance(length, int) or length <= 0:
        raise ValueError("length must be a positive integer")
    if not isinstance(width, int) or width <= 0:
        raise ValueError("width must be a positive integer")
    return (length + width - 1) // width


def compute_lines_from_text(text: str, width: int) -> int:
    """
    Compute the number of rows from an actual text by its length and given width.
    """
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    if not isinstance(width, int) or width <= 0:
        raise ValueError("width must be a positive integer")
    return compute_lines_by_width(len(text), width)