# cipher_15_7.py
import random
import re
from typing import List

def preprocess_text(text: str) -> str:
    """
    Keep only letters and convert to lowercase.
    """
    return re.sub(r'[^A-Za-z]', '', text).lower()

def caesar_encrypt(plain: str, shift: int) -> str:
    """
    Caesar cipher with possibly negative shift.
    Shift > 0 means shifting to the right in the alphabet.
    Shift < 0 means shifting to the left.
    """
    res = []
    base = ord('a')
    for ch in plain:
        o = ord(ch) - base
        res.append(chr((o + shift) % 26 + base))
    return ''.join(res)

def choose_shift_mode() -> str:
    """
    Choose a shift rule mode: 'linear' or 'alternating'.
    """
    return random.choice(['linear', 'alternating'])

def _compute_shift(base_shift: int, delta: int, i: int, shift_mode: str) -> int:
    """
    Compute raw non-signed shift s_i in [0,25] according to shift_mode.
    i is 0-based index; description uses i starting from 1.
    - linear: s_i = (base_shift + i*delta) % 26  (i is 0-based, equals (i+1)-1 in description)
    - alternating: if (i+1) is even => +delta; if (i+1) is odd => -delta
    """
    if shift_mode == 'linear':
        s = (base_shift + i * delta) % 26
    else:
        sign = 1 if ((i + 1) % 2 == 0) else -1
        s = (base_shift + sign * delta) % 26
    return s

def compute_shifts(base_shift: int, delta: int, seg_num: int, shift_mode: str) -> List[int]:
    """
    Return list of raw non-signed shifts [s1, s2, ..., sk] with s_i in [0,25].
    Here i is natural order index (1-based in description, 0-based in code).
    """
    return [_compute_shift(base_shift, delta, i, shift_mode) for i in range(seg_num)]

def choose_actions(seg_num: int) -> List[str]:
    """
    For each segment choose one action from ['none','reverse','even','odd'].
    """
    options = ['none', 'reverse', 'even', 'odd']
    return [random.choice(options) for _ in range(seg_num)]

def actions_to_labels(actions: List[str]) -> List[str]:
    """
    Map actions to display labels: none->N, reverse->Rev, even->Even, odd->Odd.
    """
    m = {'none': 'N', 'reverse': 'Rev', 'even': 'Even', 'odd': 'Odd'}
    return [m.get(a, 'N') for a in actions]

def encrypt_segments(segments: List[str],
                     base_shift: int,
                     delta: int,
                     dirs: List[int],
                     shift_mode: str,
                     actions: List[str]) -> List[str]:
    """
    For segment i (0-based), compute s_i according to shift_mode:
    - linear: s_i = (base_shift + i*delta) % 26
    - alternating: if (i+1) even => +delta; if (i+1) odd => -delta, then mod 26
    If dirs[i] = 1, apply +s_i (right shift); if dirs[i] = -1, apply -s_i (left shift).
    Preprocess each segment before encrypting.
    Then apply per-segment post action:
      - none: keep unchanged
      - reverse: reverse the whole string
      - even: keep characters at 0-based even indices 0,2,4,...
      - odd:  keep characters at 0-based odd indices 1,3,5,...
    Return list of encrypted segments in natural order S1..Sk.
    """
    enc = []
    for i, seg in enumerate(segments):
        p = preprocess_text(seg)
        s_raw = _compute_shift(base_shift, delta, i, shift_mode)
        s_signed = s_raw if dirs[i] >= 0 else -s_raw
        ciph = caesar_encrypt(p, s_signed)
        act = actions[i] if i < len(actions) else 'none'
        if act == 'reverse':
            ciph = ciph[::-1]
        elif act == 'even':
            ciph = ''.join([ciph[j] for j in range(0, len(ciph), 2)])
        elif act == 'odd':
            ciph = ''.join([ciph[j] for j in range(1, len(ciph), 2)])
        enc.append(ciph)
    return enc

def compute_checksums(ciphers: List[str]) -> List[int]:
    """
    For each cipher string, map a..z->0..25, sum, and mod 26.
    Non-letters are ignored (though our pipeline keeps only letters).
    """
    res = []
    for s in ciphers:
        total = 0
        for ch in s:
            if 'a' <= ch <= 'z':
                total += (ord(ch) - ord('a'))
        res.append(total % 26)
    return res

def choose_reorder_rule() -> str:
    """
    Choose a checksum-based reorder rule: 'even_first' or 'rotate_by_sum'.
    """
    return random.choice(['even_first', 'rotate_by_sum'])

def reorder_by_checksum(ciphers: List[str],
                        order: List[int],
                        checksums: List[int],
                        rule: str) -> List[int]:
    """
    Reorder the given 'order' based on 'checksums' using the selected 'rule'.
    - even_first: stable sort by parity (even checksums first, then odd), preserving
      the original relative order within each parity group.
    - rotate_by_sum: rotate the order list left by k where k = sum(checksums) % len(order).
    """
    if not order:
        return order[:]
    if rule == 'even_first':
        evens = [idx for idx in order if (checksums[idx] % 2 == 0)]
        odds = [idx for idx in order if (checksums[idx] % 2 == 1)]
        return evens + odds
    else:
        shift = sum(checksums) % len(order)
        return order[shift:] + order[:shift]

def combine_by_pattern(ciphers: List[str], pattern: str, order: List[int], group_size: int) -> str:
    """
    Combine ciphers by:
    - concat: concatenate in the order specified by 'order'
    - round_robin: cyclically take group_size chars from each cipher (in 'order') until all are exhausted.
    """
    if pattern == 'concat':
        return ''.join([ciphers[idx] for idx in order])
    arranged = [ciphers[idx] for idx in order]
    pointers = [0] * len(arranged)
    lengths = [len(s) for s in arranged]
    total = sum(lengths)
    res = []
    consumed = 0
    while consumed < total:
        for j, s in enumerate(arranged):
            if pointers[j] >= lengths[j]:
                continue
            take_end = min(pointers[j] + group_size, lengths[j])
            res.append(s[pointers[j]:take_end])
            consumed += (take_end - pointers[j])
            pointers[j] = take_end
    return ''.join(res)

def final_assemble(ciphers: List[str],
                   pattern: str,
                   order: List[int],
                   group_size: int,
                   separator_char: str,
                   sep_repeat: int) -> str:
    """
    Assemble final ciphertext using the provided 'order' (already reordered).
    - If pattern == 'concat': join with separator between segments.
    - If pattern == 'round_robin': interleave with group_size; separators ignored.
    Returns final combined ciphertext string.
    """
    if pattern == 'concat':
        sep = separator_char * max(1, sep_repeat)
        parts = [ciphers[idx] for idx in order]
        return sep.join(parts)
    else:
        return combine_by_pattern(ciphers, 'round_robin', order, group_size)

def generate_segments(seg_num: int) -> List[str]:
    """
    Sample seg_num plaintexts from a phrase bank.
    """
    bank = [
        "Signal alpha north perimeter secure",
        "Reinforce sector delta now",
        "Evacuate base immediately",
        "Proceed to checkpoint bravo",
        "Maintain radio silence",
        "Coordinate supply lines",
        "Extract team at sunrise",
        "Secure the data vault",
        "Patrol the southern ridge",
        "Establish fallback position",
        "Monitor thermal readings",
        "Calibrate sensor array",
        "Inspect hull integrity",
        "Authorize launch sequence",
        "Deactivate alarm system",
        "Override access control",
        "Track anomalous signal",
        "Assess structural damage",
        "Deploy countermeasures",
        "Stabilize power grid",
        "Quarantine research lab",
        "Isolate critical process",
        "Initiate lockdown protocol",
        "Confirm satellite uplink",
        "Regulate coolant flow",
        "Reset navigation beacons",
        "Align orbital platform",
        "Reboot core subsystem",
        "Transmitting status update",
        "Schedule maintenance run",
        "Route around interference",
        "Verify encryption keys",
        "Update mission briefing",
        "Reconnoiter the valley",
        "Fortify the barricade",
        "Survey the coastline",
        "Ascend to observation deck",
        "Dispatch rapid response",
        "Prepare relief supplies",
        "Scan for life signs",
        "Analyze debris pattern",
        "Mark extraction corridor",
        "Control civilian traffic",
        "Seal compromised section",
        "Balance reactor output",
        "Test emergency broadcast",
        "Confirm identity token",
        "Authorize cargo transfer",
        "Compile incident report",
        "Recover black box data",
        "Activate remote relays",
        "Hold position and wait"
    ]
    sample = random.sample(bank, seg_num)
    return sample

def gen_dirs(seg_num: int) -> List[int]:
    """
    Generate directions for each segment: 1 for right shift, -1 for left shift.
    """
    return [1 if random.random() < 0.5 else -1 for _ in range(seg_num)]

def dirs_to_labels(dirs: List[int]) -> List[str]:
    """
    Convert numeric dirs to labels: R for 1, L for -1.
    """
    return ['R' if d >= 0 else 'L' for d in dirs]

def make_order(seg_num: int) -> List[int]:
    """
    Return a random permutation of 0..seg_num-1.
    """
    idxs = list(range(seg_num))
    random.shuffle(idxs)
    return idxs

def to_order_labels(order: List[int]) -> List[str]:
    """
    Map a permutation to label list like ['S2','S1',...].
    """
    return [f"S{idx+1}" for idx in order]

def generate_labels(seg_num: int) -> List[str]:
    """
    Generate labels ['S1','S2',...,'Sk'].
    """
    return [f"S{i+1}" for i in range(seg_num)]

def choose_pattern() -> str:
    """
    Choose a merging pattern: 'concat' or 'round_robin'.
    """
    return random.choice(['concat', 'round_robin'])

def list_to_csv(items: List[str]) -> str:
    """
    Join a list of strings by ', '.
    """
    return ', '.join(items)

def render_segments(labels: List[str], segments: List[str]) -> str:
    """
    Render text like 'S1为 xxx, S2为 yyy, ...' respecting natural order S1..Sk.
    """
    parts = []
    for i in range(min(len(labels), len(segments))):
        parts.append(f"{labels[i]}为 {segments[i]}")
    return ', '.join(parts)

def choose_separator() -> str:
    """
    Choose a separator letter for concat mode between segments.
    """
    return random.choice(['x', 'z', 'q'])

def separator_repeat_num(base_shift: int, delta: int) -> int:
    """
    Compute a small repeat count for the separator, 1 or 2, from base_shift and delta.
    """
    return 1 + ((base_shift + abs(delta)) % 2)

def cipher_uniqueness_check(ciphers: List[str],
                            order: List[int],
                            reordered_order: List[int],
                            final_text: str,
                            pattern: str,
                            separator_char: str,
                            sep_repeat: int,
                            group_size: int) -> bool:
    """
    Ensure final answer is well-defined and strictly matches the assembly rule:
    - final_text is a string and non-empty
    - final_text length > max single segment length
    - not all segments identical (if multiple segments)
    - 'order' and 'reordered_order' are valid permutations
    - final_text equals expected assembly under the chosen pattern:
        * concat: join with separator_char repeated sep_repeat between segments in reordered_order
        * round_robin: interleave group_size chars from each cipher in reordered_order
    """
    if not isinstance(final_text, str) or len(final_text) == 0:
        return False
    max_len = max((len(s) for s in ciphers), default=0)
    if len(final_text) <= max_len:
        return False
    if len(ciphers) > 1 and len(set(ciphers)) == 1:
        return False
    n = len(ciphers)
    if sorted(order) != list(range(n)):
        return False
    if sorted(reordered_order) != list(range(n)):
        return False
    if pattern == 'concat':
        sep = separator_char * max(1, sep_repeat)
        parts = [ciphers[idx] for idx in reordered_order]
        expected = sep.join(parts)
    else:
        expected = combine_by_pattern(ciphers, 'round_robin', reordered_order, group_size)
    return final_text == expected

# --- New validation helpers for stricter assertions ---

def validate_ciphers(segments: List[str],
                     base_shift: int,
                     delta: int,
                     dirs: List[int],
                     shift_mode: str,
                     actions: List[str],
                     ans_list: List[str]) -> bool:
    """
    Recompute ciphers from provided parameters and require exact match with ans_list.
    """
    expected = encrypt_segments(segments, base_shift, delta, dirs, shift_mode, actions)
    return expected == ans_list

def validate_shifts(base_shift: int,
                    delta: int,
                    seg_num: int,
                    shift_mode: str,
                    ans_list: List[int]) -> bool:
    """
    Recompute non-signed shifts and require exact match with ans_list.
    """
    expected = compute_shifts(base_shift, delta, seg_num, shift_mode)
    return expected == ans_list

def validate_reorder(ciphers: List[str],
                     order: List[int],
                     checksums: List[int],
                     rule: str,
                     ans_labels: List[str]) -> bool:
    """
    Recompute reorder based on checksums and rule, compare with ans_labels.
    """
    exp_order = reorder_by_checksum(ciphers, order, checksums, rule)
    exp_labels = to_order_labels(exp_order)
    return exp_labels == ans_labels