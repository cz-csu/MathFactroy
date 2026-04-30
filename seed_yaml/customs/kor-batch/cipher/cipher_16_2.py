# cipher_16_6.py
# -*- coding: utf-8 -*-
import random
from typing import List, Dict, Tuple, Optional

def _caesar_shift(s: str, k: int) -> str:
    """
    Apply Caesar shift on A-Z by k (can be negative).
    Non A-Z chars are kept as-is.
    """
    res = []
    for ch in s:
        if 'A' <= ch <= 'Z':
            base = ord('A')
            res.append(chr(base + ((ord(ch) - base + k) % 26)))
        else:
            res.append(ch)
    return ''.join(res)

def _letter_to_index(ch: str) -> int:
    """Map 'A'..'Z' to 0..25; for non A-Z return -1."""
    if len(ch) == 1 and 'A' <= ch <= 'Z':
        return ord(ch) - ord('A')
    return -1

def _index_to_letter(idx: int) -> str:
    """Map 0..25 to 'A'..'Z' modulo 26."""
    return chr(ord('A') + (idx % 26))

def _row_checksum_letter(tokens: List[str]) -> str:
    """
    Compute checksum letter from row tokens (plaintext letters A-Z),
    excluding the checksum itself.
    """
    total = 0
    for t in tokens:
        if len(t) != 1 or not ('A' <= t <= 'Z'):
            continue
        total += _letter_to_index(t)
    return _index_to_letter(total % 26)

def reconstruct_rows(cipher_text: str, row_sep: str, token_sep: str) -> List[str]:
    """
    Split ciphertext by row_sep, drop empty fragments,
    and strictly repair: exactly one row must have lost its trailing token_sep.
    If not exactly one, return [] to signal invalid instance.
    """
    if not isinstance(cipher_text, str) or not isinstance(row_sep, str) or not isinstance(token_sep, str):
        return []
    rows = [r for r in cipher_text.split(row_sep) if r != '']
    missing = [i for i, r in enumerate(rows) if not r.endswith(token_sep)]
    if len(missing) != 1:
        return []
    fixed = rows[:]
    fixed[missing[0]] = fixed[missing[0]] + token_sep
    return fixed

def _encrypt_rows_with_checksum(rows_plain: List[List[str]], k: int, token_sep: str) -> List[str]:
    """
    For each plaintext row:
    - append checksum letter computed from the row (excluding checksum).
    - apply Caesar +k on all letters.
    - join tokens with token_sep and append trailing token_sep.
    """
    enc_rows = []
    for row in rows_plain:
        c = _row_checksum_letter(row)
        row_with_checksum = row + [c]
        enc_tokens = [_caesar_shift(tok, k) for tok in row_with_checksum]
        enc_rows.append(token_sep.join(enc_tokens) + token_sep)
    return enc_rows

def _build_ciphertext_with_deletion(enc_rows: List[str], missing_idx: int, row_sep: str, token_sep: str) -> str:
    """
    Remove the trailing token_sep from the specified row index,
    then join rows by row_sep and append a trailing row_sep.
    """
    if 0 <= missing_idx < len(enc_rows):
        if enc_rows[missing_idx].endswith(token_sep):
            enc_rows[missing_idx] = enc_rows[missing_idx][:-len(token_sep)]
    return row_sep.join(enc_rows) + row_sep

def _pick_separators() -> Tuple[str, str]:
    """
    Pick (row_sep, token_sep) ensuring they are different.
    """
    row_sep_candidates = ['*', '|', '~']
    token_sep_candidates = ['#', '/', '@']
    row_sep = random.choice(row_sep_candidates)
    token_sep = random.choice(token_sep_candidates)
    if row_sep == token_sep:
        token_sep_candidates2 = [t for t in token_sep_candidates if t != row_sep]
        token_sep = random.choice(token_sep_candidates2) if token_sep_candidates2 else token_sep
    return row_sep, token_sep

def gen_uav_instance(row_count: int, shift_k: int) -> Dict[str, object]:
    """
    Generate a randomized UAV log instance with checksum rule and ensure uniqueness of k:
    - row_count rows, each with base length in [3, 5], tokens are random A-Z single letters.
    - per row append checksum letter (computed on base tokens).
    - pick random (row_sep, token_sep), row_sep != token_sep.
    - encrypt rows by Caesar +shift_k, join by token_sep, append trailing token_sep.
    - choose a random missing_idx and delete that row's trailing token_sep.
    - retry up to max_tries until count_valid_shifts(...) == 1 to boost uniqueness yield.
    Returns dict with ciphertext, plaintext, rows_plain, missing_idx, shift_k, row_sep, token_sep.
    """
    if row_count < 1:
        row_count = 1
    max_tries = 200
    ciphertext = ''
    rows_plain: List[List[str]] = []
    missing_idx = 0
    row_sep = '|'
    token_sep = '/'
    for _try in range(max_tries):
        row_sep, token_sep = _pick_separators()
        rows_plain = []
        for _ in range(row_count):
            L = random.randint(3, 5)  # base tokens; with checksum becomes 4..6
            row = [chr(ord('A') + random.randint(0, 25)) for _ in range(L)]
            rows_plain.append(row)
        enc_rows = _encrypt_rows_with_checksum(rows_plain, shift_k, token_sep)
        missing_idx = random.randint(0, row_count - 1)
        ciphertext = _build_ciphertext_with_deletion(enc_rows, missing_idx, row_sep, token_sep)
        plaintext = ''.join(''.join(r) for r in rows_plain)
        # check uniqueness of k
        if count_valid_shifts(ciphertext, row_sep, token_sep) == 1:
            return {
                'ciphertext': ciphertext,
                'plaintext': plaintext,
                'rows_plain': rows_plain,
                'missing_idx': missing_idx,
                'shift_k': shift_k,
                'row_sep': row_sep,
                'token_sep': token_sep
            }
    # fallback: return the last built instance even if uniqueness not guaranteed,
    # generation pipeline will discard by ans_assertion if needed.
    plaintext = ''.join(''.join(r) for r in rows_plain) if rows_plain else ''
    return {
        'ciphertext': ciphertext,
        'plaintext': plaintext,
        'rows_plain': rows_plain,
        'missing_idx': missing_idx,
        'shift_k': shift_k,
        'row_sep': row_sep,
        'token_sep': token_sep
    }

def decrypt_uav_log(cipher_text: str, k: int, row_sep: str, token_sep: str) -> str:
    """
    Decrypt with checksum validation:
    1) Reconstruct rows and append missing trailing token_sep (must be exactly one missing).
    2) For each row, apply Caesar -k on A-Z (left shift k).
    3) Split by token_sep, verify last token equals the checksum letter computed
       from preceding tokens; if any row fails, return ''.
    4) Concatenate base tokens (excluding the checksum token of each row) across rows.
    Return plaintext in uppercase without separators; '' means invalid k.
    """
    rows = reconstruct_rows(cipher_text, row_sep, token_sep)
    if not rows:
        return ''
    out_tokens: List[str] = []
    for r in rows:
        dec = _caesar_shift(r, -k)
        toks = [t for t in dec.split(token_sep) if t != '']
        if len(toks) < 2:
            return ''
        base_tokens = toks[:-1]
        chk = toks[-1]
        expect_chk = _row_checksum_letter(base_tokens)
        if chk != expect_chk:
            return ''
        out_tokens.extend(base_tokens)
    return ''.join(out_tokens)

def infer_shift_k(cipher_text: str, row_sep: str, token_sep: str) -> Optional[int]:
    """
    Enumerate k in [1..25], return unique k for which decrypt_uav_log != ''.
    If not unique, return None.
    """
    candidates = []
    for k in range(1, 26):
        plain = decrypt_uav_log(cipher_text, k, row_sep, token_sep)
        if plain != '':
            candidates.append(k)
            if len(candidates) > 1:
                return None
    if len(candidates) == 1:
        return candidates[0]
    return None

def count_valid_shifts(cipher_text: str, row_sep: str, token_sep: str) -> int:
    """
    Count how many k in [1..25] yield valid decryption under checksum rule.
    Early break after detecting more than 1.
    """
    cnt = 0
    for k in range(1, 26):
        if decrypt_uav_log(cipher_text, k, row_sep, token_sep) != '':
            cnt += 1
            if cnt > 1:
                break
    return cnt

def solve_uav(cipher_text: str, row_sep: str, token_sep: str) -> str:
    """
    Solve end-to-end: infer unique k and return plaintext; '' if not unique.
    """
    k = infer_shift_k(cipher_text, row_sep, token_sep)
    if k is None:
        return ''
    return decrypt_uav_log(cipher_text, k, row_sep, token_sep)

def find_missing_row_index(cipher_text: str, row_sep: str, token_sep: str) -> int:
    """
    Detect the index (0-based) of the row that lost its trailing token_sep
    by scanning raw rows before reconstruction.
    """
    rows = [r for r in cipher_text.split(row_sep) if r != '']
    for i, r in enumerate(rows):
        if not r.endswith(token_sep):
            return i
    return -1