# filename: cipher_6_7.py
import random
from typing import List

# Constants for deck representation
JOKER_A = 53
JOKER_B = 54

def _initial_deck() -> List[int]:
    """
    Standard initial order:
      - 1..52 in ascending order,
      - Joker A (53) and Joker B (54) appended at the end.
    Deck size: 54 cards.
    """
    return list(range(1, 55))

def _sanitize_text(s: str) -> str:
    # Keep only A-Z uppercase letters
    return ''.join(ch for ch in s.upper() if 'A' <= ch <= 'Z')

def _letter_to_val(ch: str) -> int:
    # Map 'A'..'Z' -> 1..26
    return ord(ch) - ord('A') + 1

def _val_to_letter(v: int) -> str:
    # Map 1..26 -> 'A'..'Z', with modulo wrapping
    v = ((v - 1) % 26) + 1
    return chr(ord('A') + v - 1)

def _value_for_count(card: int) -> int:
    """
    In count steps, treat any joker as 53.
    This aligns with the rule: bottom or top joker gives count 53.
    """
    if card == JOKER_A or card == JOKER_B:
        return 53
    return card

def _move_card_down(deck: List[int], card: int, steps: int = 1) -> None:
    """
    Move a specific card down 'steps' positions, with special handling at bottom:
      - If the card is at the bottom when a single-step move is required,
        remove it and insert it under the top card (i.e., into position index 1).
      - For moving two steps, apply the one-step process twice accordingly.
    """
    for _ in range(steps):
        idx = deck.index(card)
        if idx == len(deck) - 1:
            deck.pop(idx)
            deck.insert(1, card)
        else:
            deck[idx], deck[idx + 1] = deck[idx + 1], deck[idx]

def _triple_cut(deck: List[int]) -> None:
    """
    Triple cut around the two jokers:
      - Segment above the first joker moves to bottom,
      - Segment below the second joker moves to top,
      - Jokers and the segment between them stay in the middle.
    """
    a = deck.index(JOKER_A)
    b = deck.index(JOKER_B)
    top = min(a, b)
    bottom = max(a, b)
    top_segment = deck[:top]
    middle_segment = deck[top:bottom + 1]
    bottom_segment = deck[bottom + 1:]
    deck[:] = bottom_segment + middle_segment + top_segment

def _count_cut(deck: List[int], count_val: int = None) -> None:
    """
    Count cut using bottom card's value if count_val is None (jokers treated as 53).
    Otherwise use provided count_val (typically 1..53).
    Edge cases:
      - If count <= 0 or count >= deck size (54), do nothing; bottom card remains.
    """
    bottom_card = deck[-1]
    if count_val is None:
        cut_val = _value_for_count(bottom_card)
    else:
        cut_val = count_val
    if cut_val >= len(deck) or cut_val <= 0:
        return
    top_cut = deck[:cut_val]
    middle = deck[cut_val:-1]
    deck[:] = middle + top_cut + [bottom_card]

def _output_keystream_value(deck: List[int]) -> int:
    """
    Output based on top card count:
      - Top card does NOT count; start counting from the card under the top.
      - Indexing: the card under the top is counted as position 1.
      - Look up the card at the counted position using top card's count (deck[count]).
      - If it is a joker, skip output (caller will repeat full four steps).
      - Otherwise, map 1..52 to 1..26 via modulo 26 for keystream value.
    """
    top = deck[0]
    count = _value_for_count(top)
    card = deck[count]
    if card == JOKER_A or card == JOKER_B:
        return None
    return ((card - 1) % 26) + 1

def _do_four_steps(deck: List[int], variant_type: int) -> None:
    """
    Perform the canonical 'four steps' with variant joker movements:
      variant_type = 0: A down 1, B down 2 (standard)
      variant_type = 1: A down 2, B down 1 (swapped speeds)
      variant_type = 2: A down 1, B down 1 (symmetric)
    Steps: move A, move B, triple cut, count cut (bottom card as count).
    """
    if variant_type == 0:
        a_step, b_step = 1, 2
    elif variant_type == 1:
        a_step, b_step = 2, 1
    else:
        a_step, b_step = 1, 1
    _move_card_down(deck, JOKER_A, a_step)
    _move_card_down(deck, JOKER_B, b_step)
    _triple_cut(deck)
    _count_cut(deck)  # bottom card count cut

def _next_keystream_value(deck: List[int], variant_type: int, ring_shift: int = 0) -> int:
    """
    Generate next keystream value by applying the four Solitaire steps.
    Apply ring shift (effective 0..25) to the output value before mapping to letter.
    """
    while True:
        _do_four_steps(deck, variant_type)
        val = _output_keystream_value(deck)
        if val is not None:
            val = ((val + ring_shift - 1) % 26) + 1
            return val

def _key_deck(deck: List[int], key_phrase: str, variant_type: int) -> None:
    """
    Key the deck with a key phrase.
    For each letter L in the key (A=1..Z=26):
      1) perform the (variant) standard FOUR steps
      2) then do an extra count cut using the letter value
    """
    key = _sanitize_text(key_phrase)
    if not key:
        return
    for ch in key:
        _do_four_steps(deck, variant_type)
        val = _letter_to_val(ch)
        _count_cut(deck, val)

def _encrypt_with_deck(deck: List[int], plaintext: str, variant_type: int, ring_shift: int = 0) -> str:
    """
    Encrypt plaintext using keystream values produced by the evolving deck:
      - Sanitize text to A..Z,
      - For each letter, produce a keystream value,
      - Add (mod 26) and map back to uppercase letter.
    """
    pt = _sanitize_text(plaintext)
    res_chars = []
    for ch in pt:
        p = _letter_to_val(ch)
        k = _next_keystream_value(deck, variant_type, ring_shift)
        c = ((p + k - 1) % 26) + 1
        res_chars.append(_val_to_letter(c))
    return ''.join(res_chars)

def solitaire_encrypt_multi(messages: List[str],
                            variant_type: int,
                            carry_over: bool,
                            init_mode: int,
                            key_phrase: str,
                            ring_shift: int,
                            seg_shift_mode: int) -> List[str]:
    """
    Encrypt multiple messages with the Solitaire cipher (advanced).
    seg_shift_mode:
      0: fixed shift = ring_shift for all segments
      1: per-segment shift = ring_shift + (len(segment_sanitized) % 4)
      2: progressive shift = ring_shift + segment_index (0-based)
    Effective shift is taken modulo 26.
    """
    ciphers: List[str] = []
    if carry_over:
        deck = _initial_deck()
        if init_mode == 1:
            _key_deck(deck, key_phrase, variant_type)
        for idx, msg in enumerate(messages):
            base = ring_shift % 26
            if seg_shift_mode == 0:
                eff = base
            elif seg_shift_mode == 1:
                eff = (base + (len(_sanitize_text(msg)) % 4)) % 26
            else:
                eff = (base + idx) % 26
            ciphers.append(_encrypt_with_deck(deck, msg, variant_type, eff))
    else:
        for idx, msg in enumerate(messages):
            deck = _initial_deck()
            if init_mode == 1:
                _key_deck(deck, key_phrase, variant_type)
            base = ring_shift % 26
            if seg_shift_mode == 0:
                eff = base
            elif seg_shift_mode == 1:
                eff = (base + (len(_sanitize_text(msg)) % 4)) % 26
            else:
                eff = (base + idx) % 26
            ciphers.append(_encrypt_with_deck(deck, msg, variant_type, eff))
    return ciphers

def verify_unique_cipher(messages: List[str],
                         variant_type: int,
                         carry_over: bool,
                         init_mode: int,
                         key_phrase: str,
                         ring_shift: int,
                         seg_shift_mode: int,
                         ans_list: List[str]) -> bool:
    """
    Deterministic uniqueness checker:
      - Recompute ciphertexts with the same parameters.
      - Return True iff exactly matches the provided answer list.
    This verifies the instance has a single deterministic answer.
    """
    recomputed = solitaire_encrypt_multi(messages, variant_type, carry_over,
                                         init_mode, key_phrase, ring_shift,
                                         seg_shift_mode)
    if len(recomputed) != len(ans_list):
        return False
    for a, b in zip(recomputed, ans_list):
        if a != b:
            return False
    return True

def pick_word(pool: list) -> str:
    """
    Pick a random uppercase word from a provided list. If the pool is empty,
    return a safe default 'DATA'.
    """
    if not pool:
        return 'DATA'
    return _sanitize_text(random.choice(pool)) or 'DATA'

def pick_words_from_pools(pools: List[List[str]], k: int) -> List[str]:
    """
    Pick k words from multiple pools. Each pick randomly chooses a pool first,
    then picks a word from that pool.
    Ensures uppercase A-Z only.
    """
    res: List[str] = []
    if k <= 0:
        return res
    non_empty_pools = [p for p in pools if p]
    if not non_empty_pools:
        return ['DATA'] * k
    for _ in range(k):
        pool = random.choice(non_empty_pools)
        word = pick_word(pool)
        res.append(word)
    return res

def total_length(words: List[str]) -> int:
    """
    Compute the total length of a list of strings after sanitization (A-Z only).
    """
    s = 0
    for w in words:
        s += len(_sanitize_text(w))
    return s