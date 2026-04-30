# file: cipher_10_5.py
import re
import random
import string
from typing import List, Dict, Optional

def _extract_reel_index(reel_name: str) -> int:
    m = re.search(r'(\d+)', reel_name or '')
    return int(m.group(1)) if m else 0

def compute_reel_shift(reel_name: str) -> int:
    """
    Base helper kept for compatibility. Returns (index % 26).
    """
    return _extract_reel_index(reel_name) % 26

def gen_special_letters(k: int) -> List[str]:
    """
    Generate k distinct uppercase letters.
    """
    k = max(1, min(k, 26))
    return random.sample(list(string.ascii_uppercase), k)

def gen_plaintext(min_len: int, max_len: int, special_letters: List[str], toggle_letters: List[str]) -> str:
    """
    Generate an uppercase plaintext length in [min_len, max_len],
    ensuring it contains at least one letter from special_letters
    and at least one letter from toggle_letters (if provided).
    If both sets are non-empty, enforce planting at two distinct positions
    to avoid one overwrite removing the other guarantee.
    """
    if min_len > max_len:
        min_len, max_len = max_len, min_len
    n = random.randint(min_len, max_len)
    chars = [random.choice(string.ascii_uppercase) for _ in range(n)]

    specials = list(set(special_letters or []))
    toggles = list(set(toggle_letters or []))

    if specials and toggles:
        # Plant special and toggle at distinct positions
        pos1 = random.randrange(n)
        pos2 = random.randrange(n)
        if n >= 2:
            while pos2 == pos1:
                pos2 = random.randrange(n)
        # Choose letters (allow overlap of actual letters if sets intersect)
        chars[pos1] = random.choice(specials)
        chars[pos2] = random.choice(toggles)
    elif specials:
        pos = random.randrange(n)
        chars[pos] = random.choice(specials)
    elif toggles:
        pos = random.randrange(n)
        chars[pos] = random.choice(toggles)

    return ''.join(chars)

def gen_rule_pack() -> Dict[str, object]:
    """
    Randomly assemble a rule pack controlling optional behaviors.
    Fields:
      - enable_mirror: bool
      - mirror_scope: 'none' | 'all' | 'special'
      - enable_vowel_gear: bool
      - gear_bonus: int (0 if disabled)
      - enable_mid_reset: bool
    """
    enable_mirror = random.choice([True, False])
    mirror_scope = 'none'
    if enable_mirror:
        mirror_scope = random.choice(['all', 'special'])
    enable_vowel_gear = random.choice([True, False])
    gear_bonus = random.choice([1, 2]) if enable_vowel_gear else 0
    enable_mid_reset = random.choice([True, False])

    return {
        'enable_mirror': enable_mirror,
        'mirror_scope': mirror_scope,
        'enable_vowel_gear': enable_vowel_gear,
        'gear_bonus': gear_bonus,
        'enable_mid_reset': enable_mid_reset,
    }

def _normalize_rule_pack(rule_pack: Optional[Dict[str, object]]) -> Dict[str, object]:
    rp = rule_pack or {}
    return {
        'enable_mirror': bool(rp.get('enable_mirror', False)),
        'mirror_scope': rp.get('mirror_scope', 'none'),
        'enable_vowel_gear': bool(rp.get('enable_vowel_gear', False)),
        'gear_bonus': int(rp.get('gear_bonus', 0)),
        'enable_mid_reset': bool(rp.get('enable_mid_reset', False)),
    }

def _mirror_letter(ch: str) -> str:
    """
    Mirror uppercase letter over the alphabet: A<->Z, B<->Y, ...
    Non-uppercase letters are returned unchanged.
    """
    if 'A' <= ch <= 'Z':
        base = ord('A')
        pos = ord(ch) - base
        mir = 25 - pos
        return chr(base + mir)
    return ch

def encrypt_chain(
    plaintext: str,
    start_reel: str,
    special_letters: List[str],
    step_step: int,
    extra_step: int,
    toggle_letters: List[str],
    segment_len: int,
    jump_offset: int,
    initial_dir: bool,
    rule_pack: Optional[Dict[str, object]] = None
) -> str:
    """
    Encrypt according to multi-step rules:
    Base:
    - Current shift = (effective_reel_index % 26) * (+1 for clockwise, -1 for counterclockwise).
    - Apply shift only to A-Z; keep other characters unchanged.
    - After processing each character:
        reel_index += step_step
        if char in special_letters: reel_index += extra_step
        if segment_len > 0 and processed_count % segment_len == 0: reel_index += jump_offset
        if char in toggle_letters: direction *= -1
    Optional behaviors from rule_pack:
    - Vowel gear: if plaintext char is in AEIOU, temporarily use effective_reel_index = reel_index + gear_bonus for current shift only.
    - Mirror: after shifting, mirror letter across A Z either for all letters or only when plaintext char is in special_letters.
    - Midpoint reset: when processed_count reaches len(plaintext)//2, flip direction once.
    """
    rp = _normalize_rule_pack(rule_pack)
    vowels = set('AEIOU')
    idx = _extract_reel_index(start_reel)
    dir_sign = 1 if initial_dir else -1
    res: List[str] = []
    specials = set(special_letters or [])
    toggles = set(toggle_letters or [])
    count = 0
    mid_trigger = len(plaintext) // 2 if len(plaintext) > 0 else -1

    for ch in plaintext:
        # Effective index with optional vowel gear
        effective_idx = idx
        if rp['enable_vowel_gear'] and ch in vowels and 'A' <= ch <= 'Z':
            effective_idx = idx + rp['gear_bonus']

        shift = (effective_idx % 26) * dir_sign
        if 'A' <= ch <= 'Z':
            base = ord('A')
            pos = ord(ch) - base
            new_pos = (pos + shift) % 26
            enc = chr(base + new_pos)
            # Optional mirror
            if rp['enable_mirror']:
                if rp['mirror_scope'] == 'all':
                    enc = _mirror_letter(enc)
                elif rp['mirror_scope'] == 'special' and ch in specials:
                    enc = _mirror_letter(enc)
            res.append(enc)
        else:
            res.append(ch)

        # Post-processing updates
        count += 1
        idx += step_step
        if ch in specials:
            idx += extra_step
        if segment_len > 0 and (count % segment_len == 0):
            idx += jump_offset
        if ch in toggles:
            dir_sign *= -1
        if rp['enable_mid_reset'] and count == mid_trigger:
            dir_sign *= -1

    return ''.join(res)

def verify_cipher(
    plaintext: str,
    start_reel: str,
    special_letters: List[str],
    step_step: int,
    extra_step: int,
    toggle_letters: List[str],
    segment_len: int,
    jump_offset: int,
    initial_dir: bool,
    candidate: str,
    rule_pack: Optional[Dict[str, object]] = None
) -> bool:
    """
    Recompute the expected ciphertext and compare with candidate.
    Also enforce uppercase-only output and length match.
    """
    expected = encrypt_chain(
        plaintext,
        start_reel,
        special_letters,
        step_step,
        extra_step,
        toggle_letters,
        segment_len,
        jump_offset,
        initial_dir,
        rule_pack
    )
    if candidate != expected:
        return False
    if len(candidate) != len(plaintext):
        return False
    return all('A' <= c <= 'Z' for c in candidate)

def format_rules_text(
    rule_pack: Dict[str, object],
    start_reel: str,
    direction_label: str,
    step_step: int,
    extra_step: int,
    segment_len: int,
    jump_offset: int,
    special_desc: str,
    toggle_desc: str
) -> str:
    """
    Produce a clean human-readable description of the active rules without any quotes.
    Also clarifies CW/CCW mapping and the source of the reel index.
    """
    rp = _normalize_rule_pack(rule_pack)
    idx0 = _extract_reel_index(start_reel)
    parts: List[str] = []
    parts.append(f"起始转盘名中的数字作为转盘编号，初始编号为{idx0}，初始方向为{direction_label}。当前位移值等于有效编号对二十六取模后乘以方向符号（顺时针为正，逆时针为负）；仅对大写英文字母进行位移，其他字符保持不变。")
    parts.append(f"处理完一个字符后，转盘前进{step_step}位；若该字符属于特殊推进字母集合{special_desc}，则额外再前进{extra_step}位；每处理满{segment_len}个字符后，再额外前进{jump_offset}位；若该字符属于翻转方向字母集合{toggle_desc}，则方向立即翻转。")
    if rp['enable_vowel_gear']:
        parts.append(f"若该字符是元音字母A E I O U，则本次位移前临时将转盘编号再增加{rp['gear_bonus']}位后再计算位移，临时增加不影响后续步进。")
    if rp['enable_mirror']:
        if rp['mirror_scope'] == 'all':
            parts.append("位移完成后将结果字母按A Z对称翻转，例如 A 与 Z 对应，B 与 Y 对应。")
        elif rp['mirror_scope'] == 'special':
            parts.append("位移完成后仅当该字符属于特殊推进字母集合时按A Z对称翻转。")
    if rp['enable_mid_reset']:
        parts.append("当处理到整段明文的中点位置时方向额外翻转一次。")
    parts.append("统计中的方向值使用CW或CCW，其中CW表示顺时针，CCW表示逆时针。")
    parts.append("统计字段含义如下：gear_hits为使用元音齿轮的次数，mirror_hits为发生镜像翻转的次数，toggle_flips为因遇到翻转方向字母而发生的方向翻转次数，special_hits为遇到特殊推进字母的次数，mid_reset表示是否启用中点翻转功能，final_index为全部处理完成后的最终转盘编号，final_dir为最终方向CW或CCW。")
    return " ".join(parts)

def compute_trace(
    plaintext: str,
    start_reel: str,
    special_letters: List[str],
    step_step: int,
    extra_step: int,
    toggle_letters: List[str],
    segment_len: int,
    jump_offset: int,
    initial_dir: bool,
    rule_pack: Optional[Dict[str, object]] = None
) -> List[Dict[str, object]]:
    """
    Produce a per-character trace:
      - i: 1-based index
      - ch_in: plaintext char
      - ch_out: ciphertext char
      - idx_before: reel index before processing this char
      - dir_before: 'CW' or 'CCW'
      - shift: signed shift used this step
      - mirrored: whether mirror was applied after shifting
      - gear: whether vowel gear was applied for this step
    """
    rp = _normalize_rule_pack(rule_pack)
    vowels = set('AEIOU')
    idx = _extract_reel_index(start_reel)
    dir_sign = 1 if initial_dir else -1
    specials = set(special_letters or [])
    toggles = set(toggle_letters or [])
    count = 0
    mid_trigger = len(plaintext) // 2 if len(plaintext) > 0 else -1

    trace: List[Dict[str, object]] = []
    for ch in plaintext:
        i = count + 1
        idx_before = idx
        dir_before = 'CW' if dir_sign == 1 else 'CCW'

        gear_applied = bool(rp['enable_vowel_gear'] and ch in vowels and 'A' <= ch <= 'Z')
        effective_idx = idx_before + (rp['gear_bonus'] if gear_applied else 0)
        shift = (effective_idx % 26) * dir_sign

        if 'A' <= ch <= 'Z':
            base = ord('A')
            pos = ord(ch) - base
            new_pos = (pos + shift) % 26
            out_char = chr(base + new_pos)
            mirrored = False
            if rp['enable_mirror']:
                if rp['mirror_scope'] == 'all':
                    out_char = _mirror_letter(out_char)
                    mirrored = True
                elif rp['mirror_scope'] == 'special' and ch in specials:
                    out_char = _mirror_letter(out_char)
                    mirrored = True
        else:
            out_char = ch
            mirrored = False

        trace.append({
            'i': i,
            'ch_in': ch,
            'ch_out': out_char,
            'idx_before': idx_before,
            'dir_before': dir_before,
            'shift': shift,
            'mirrored': mirrored,
            'gear': gear_applied
        })

        # Updates
        count += 1
        idx += step_step
        if ch in specials:
            idx += extra_step
        if segment_len > 0 and (count % segment_len == 0):
            idx += jump_offset
        if ch in toggles:
            dir_sign *= -1
        if rp['enable_mid_reset'] and count == mid_trigger:
            dir_sign *= -1

    return trace

def trace_stats(
    plaintext: str,
    start_reel: str,
    special_letters: List[str],
    step_step: int,
    extra_step: int,
    toggle_letters: List[str],
    segment_len: int,
    jump_offset: int,
    initial_dir: bool,
    rule_pack: Optional[Dict[str, object]] = None
) -> Dict[str, object]:
    """
    Aggregate stats from a run:
      - gear_hits: number of steps where vowel gear applied
      - mirror_hits: number of steps where mirror applied
      - toggle_flips: number of times direction flipped due to toggle letters
      - special_hits: count of special letters encountered
      - mid_reset: whether mid reset feature was active (True/False)
      - final_index: final reel index after processing all chars
      - final_dir: 'CW' or 'CCW' at the end
    """
    rp = _normalize_rule_pack(rule_pack)
    t = compute_trace(
        plaintext, start_reel, special_letters, step_step, extra_step,
        toggle_letters, segment_len, jump_offset, initial_dir, rp
    )
    gear_hits = sum(1 for e in t if bool(e['gear']))
    mirror_hits = sum(1 for e in t if bool(e['mirrored']))
    toggle_flips = sum(1 for ch in plaintext if ch in (toggle_letters or []))
    special_hits = sum(1 for ch in plaintext if ch in (special_letters or []))

    # Re-simulate final index and final direction quickly
    idx = _extract_reel_index(start_reel)
    dir_sign = 1 if initial_dir else -1
    count = 0
    mid_trigger = len(plaintext) // 2 if len(plaintext) > 0 else -1
    specials = set(special_letters or [])
    toggles = set(toggle_letters or [])
    for ch in plaintext:
        count += 1
        idx += step_step
        if ch in specials:
            idx += extra_step
        if segment_len > 0 and (count % segment_len == 0):
            idx += jump_offset
        if ch in toggles:
            dir_sign *= -1
        if rp['enable_mid_reset'] and count == mid_trigger:
            dir_sign *= -1

    final_dir = 'CW' if dir_sign == 1 else 'CCW'
    return {
        'gear_hits': int(gear_hits),
        'mirror_hits': int(mirror_hits),
        'toggle_flips': int(toggle_flips),
        'special_hits': int(special_hits),
        'mid_reset': bool(rp['enable_mid_reset']),
        'final_index': int(idx),
        'final_dir': final_dir
    }

def verify_uniqueness(
    plaintext: str,
    start_reel: str,
    special_letters: List[str],
    step_step: int,
    extra_step: int,
    toggle_letters: List[str],
    segment_len: int,
    jump_offset: int,
    initial_dir: bool,
    candidate: str,
    rule_pack: Optional[Dict[str, object]] = None
) -> bool:
    """
    Lightweight uniqueness check:
    - Ensure candidate matches canonical encryption.
    - Probe a small neighborhood of parameter variations; if any yields the same candidate, reject uniqueness.
    This bounded probe is constant-time scale and fast.
    """
    rp = _normalize_rule_pack(rule_pack)
    canonical = encrypt_chain(
        plaintext, start_reel, special_letters, step_step, extra_step,
        toggle_letters, segment_len, jump_offset, initial_dir, rp
    )
    if candidate != canonical:
        return False

    base_idx = _extract_reel_index(start_reel)
    # Prepare a few alternative settings
    alt_settings = []

    # Flip initial direction
    alt_settings.append(('dir_flip', {
        'initial_dir': not initial_dir
    }))

    # Nudge start reel index +/- 1 within a reasonable band
    if base_idx + 1 <= 200:
        alt_settings.append(('idx_plus', {'start_reel': f"Reel{base_idx + 1}"}))
    if base_idx - 1 >= 1:
        alt_settings.append(('idx_minus', {'start_reel': f"Reel{base_idx - 1}"}))

    # Change step_step slightly
    alt_s = 1 if step_step != 1 else 2
    alt_settings.append(('step_change', {'step_step': alt_s}))

    # Change extra_step, jump_offset slightly
    alt_settings.append(('extra_step_bump', {'extra_step': (extra_step + 1) % 4}))
    alt_settings.append(('jump_bump', {'jump_offset': (jump_offset + 1) % 4}))

    # Toggle mirror / scope
    alt_rp = dict(rp)
    alt_rp['enable_mirror'] = not rp['enable_mirror']
    if alt_rp['enable_mirror'] and alt_rp['mirror_scope'] == 'none':
        alt_rp['mirror_scope'] = 'all'
    alt_settings.append(('mirror_toggle', {'rule_pack': alt_rp}))

    if rp['enable_mirror']:
        alt_rp2 = dict(rp)
        alt_rp2['mirror_scope'] = 'special' if rp['mirror_scope'] == 'all' else 'all'
        alt_settings.append(('mirror_scope_switch', {'rule_pack': alt_rp2}))

    # Toggle vowel gear / bonus
    alt_rp3 = dict(rp)
    if alt_rp3['enable_vowel_gear']:
        alt_rp3['gear_bonus'] = 1 if alt_rp3['gear_bonus'] != 1 else 2
    else:
        alt_rp3['enable_vowel_gear'] = True
        alt_rp3['gear_bonus'] = 1
    alt_settings.append(('gear_toggle_or_bump', {'rule_pack': alt_rp3}))

    # Toggle mid reset
    alt_rp4 = dict(rp)
    alt_rp4['enable_mid_reset'] = not rp['enable_mid_reset']
    alt_settings.append(('mid_reset_toggle', {'rule_pack': alt_rp4}))

    # Evaluate alternatives
    for _, delta in alt_settings:
        p = {
            'plaintext': plaintext,
            'start_reel': start_reel,
            'special_letters': special_letters,
            'step_step': step_step,
            'extra_step': extra_step,
            'toggle_letters': toggle_letters,
            'segment_len': segment_len,
            'jump_offset': jump_offset,
            'initial_dir': initial_dir,
            'rule_pack': rp
        }
        p.update(delta)
        trial = encrypt_chain(
            p['plaintext'], p['start_reel'], p['special_letters'],
            p['step_step'], p['extra_step'], p['toggle_letters'],
            p['segment_len'], p['jump_offset'], p['initial_dir'], p['rule_pack']
        )
        if trial == candidate:
            return False
    return True

# ---------- Formatting helpers to match puzzle text (no quotes, booleans in lowercase) ----------

def _fmt_bool(b: bool) -> str:
    return 'true' if bool(b) else 'false'

def _fmt_val(v: object) -> str:
    if isinstance(v, bool):
        return _fmt_bool(v)
    return str(v)

def format_stats_dict(stats: Dict[str, object]) -> str:
    """
    Render stats dictionary into a no-quote string with fixed key order:
    {gear_hits:2, mirror_hits:1, toggle_flips:3, special_hits:1, mid_reset:true, final_index:57, final_dir:CW}
    """
    order = ['gear_hits', 'mirror_hits', 'toggle_flips', 'special_hits', 'mid_reset', 'final_index', 'final_dir']
    parts = [f"{k}:{_fmt_val(stats.get(k))}" for k in order]
    return "{" + ", ".join(parts) + "}"

def format_trace_dict(entry: Dict[str, object]) -> str:
    """
    Render per-position trace entry with fixed key order and no quotes, booleans in lowercase:
    {i:5, ch_in:A, ch_out:B, idx_before:42, dir_before:CW, shift:16, mirrored:false, gear:false}
    """
    order = ['i', 'ch_in', 'ch_out', 'idx_before', 'dir_before', 'shift', 'mirrored', 'gear']
    parts = [f"{k}:{_fmt_val(entry.get(k))}" for k in order]
    return "{" + ", ".join(parts) + "}"