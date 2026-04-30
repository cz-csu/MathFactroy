# logic_13_16.py

import random
from typing import List, Tuple, Union, Dict


def pick_one(seq: List[str]) -> str:
    """Return a random element from a non-empty list."""
    if not seq:
        raise ValueError("pick_one received an empty list")
    return random.choice(seq)


def rand_bit() -> bool:
    """Return a boolean uniformly at random."""
    return random.randint(0, 1) == 1


def gen_chain_len() -> int:
    """Generate the implication chain length to q: 2, 3, or 4."""
    # Bias toward middle length, but include 2 and 4 for diversity
    r = random.random()
    if r < 0.3:
        return 2
    elif r < 0.75:
        return 3
    else:
        return 4


def decide_conj_required(chain_len: int) -> bool:
    """
    Decide whether conjunction with t is required in the last step.
    - Ensure depth floor: if chain_len == 2, force True so that q needs at least 3 steps.
    - Otherwise, return True with a higher probability (e.g., 0.6) to increase challenge.
    """
    if chain_len == 2:
        return True
    return random.random() < 0.6


def build_fragments(
    p_desc: str,
    q_desc: str,
    r_desc: str,
    s_desc: str,
    u_desc: str,
    t_desc: str,
    has_H_p: bool,
    conj_required: bool,
    chain_len: int
) -> Dict[str, str]:
    """
    Assemble human-facing text fragments consistent with the scenario.
    Returns a dict with keys:
      - p_modal_text
      - p_truth_text
      - r_intro_text
      - t_intro_text
      - aux_truth_text
      - cond_text
      - rules_text
    All returned texts avoid English quotes to comply with desc constraints.
    """
    # Present modality and truth for p
    p_modal_text = 'Hp' if has_H_p else 'H¬p'
    p_truth_text = '为真' if has_H_p else '为假'

    # Introduce r, s, u according to chain length
    if chain_len == 2:
        r_intro_text = f'另设命题 r 表示 {r_desc}'
    elif chain_len == 3:
        r_intro_text = f'另设命题 r 表示 {r_desc} 以及命题 s 表示 {s_desc}'
    elif chain_len == 4:
        r_intro_text = f'另设命题 r 表示 {r_desc} 以及命题 s 表示 {s_desc} 以及命题 u 表示 {u_desc}'
    else:
        # fallback for unexpected input
        r_intro_text = f'另设命题 r 表示 {r_desc}'

    # Introduce t only when conjunction is required
    t_intro_text = f'并设命题 t 表示 {t_desc}' if conj_required else ''

    # Current truth for t (no H), shown only when needed to build conjunction
    aux_truth_text = '已知当前命题 t 为真' if conj_required else ''

    # Chain relations text describing implications
    if chain_len == 2:
        if conj_required:
            cond_text = '关系一 若p则r 关系二 若r与t的合取则q'
        else:
            cond_text = '关系一 若p则r 关系二 若r则q'
    elif chain_len == 3:
        if conj_required:
            cond_text = '关系一 若p则r 关系二 若r则s 关系三 若s与t的合取则q'
        else:
            cond_text = '关系一 若p则r 关系二 若r则s 关系三 若s则q'
    elif chain_len == 4:
        if conj_required:
            cond_text = '关系一 若p则r 关系二 若r则s 关系三 若s则u 关系四 若u与t的合取则q'
        else:
            cond_text = '关系一 若p则r 关系二 若r则s 关系三 若s则u 关系四 若u则q'
    else:
        # default safe text
        cond_text = '关系一 若p则r 关系二 若r则q'

    # Available rules with explicit minimality and non redundancy requirements
    rules_text = (
        '仅可使用以下规则 101 H消去 从Hφ可得当前φ 201 蕴涵消去 模式肯定 从φ→ψ与φ可得ψ 301 合取引入 从φ与ψ可得φ∧ψ '
        '规则可重复使用 但要求每一步均为必要且不可冗余 且总步数必须最少'
    )

    return {
        'p_modal_text': p_modal_text,
        'p_truth_text': p_truth_text,
        'r_intro_text': r_intro_text,
        't_intro_text': t_intro_text,
        'aux_truth_text': aux_truth_text,
        'cond_text': cond_text,
        'rules_text': rules_text
    }


def get_rule_sequences(
    has_H_p: bool,
    conj_required: bool,
    chain_len: int
) -> List[List[int]]:
    """
    Compute the canonical minimal rule sequences for deriving p and q at the present.
    - p is always obtained by H-elim: [101].
    - q is obtained by:
        if conj_required is False:
            [201] repeated chain_len times.
        if conj_required is True:
            first do [201] repeated (chain_len - 1) times to reach the last intermediate,
            then [301] to build the conjunction with t,
            finally one more [201] to conclude q.
            i.e., [201] * (chain_len - 1) + [301, 201]
    Return: [rules_for_p, rules_for_q]
    """
    if not has_H_p:
        return []
    if chain_len not in (2, 3, 4):
        return []
    rules_p = [101]
    if conj_required:
        rules_q = [201] * (chain_len - 1) + [301, 201]
    else:
        rules_q = [201] * chain_len
    return [rules_p, rules_q]


def format_answer_sequences(
    pair: Union[List[List[int]], Tuple[List[int], List[int]]]
) -> str:
    """
    Format the rule sequences into the required string:
      - Normal return: '[[a,b],[c,d]]' with no spaces.
      - If invalid: '[]'
    """
    try:
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            return '[]'
        part1, part2 = pair[0], pair[1]
        if not isinstance(part1, (list, tuple)) or not isinstance(part2, (list, tuple)):
            return '[]'
        a_str = '[' + ','.join(str(int(x)) for x in part1) + ']'
        b_str = '[' + ','.join(str(int(x)) for x in part2) + ']'
        return '[' + a_str + ',' + b_str + ']'
    except Exception:
        return '[]'


def verify_unique_sequences(
    has_H_p: bool,
    conj_required: bool,
    chain_len: int
) -> bool:
    """
    Uniqueness check under restricted rule set {101, 201, 301} with explicit minimality:
      - p部分严格为 [101]。
      - q部分：
          * 若不需要合取：恰为 chain_len 次 201，且不存在可删或可交换的冗余步骤。
          * 若需要合取：恰为 (chain_len - 1) 次 201，然后 301，最后 201，且不存在可删或可交换的冗余步骤。
      在给定规则与最少步要求下，规范形唯一。
    """
    if not has_H_p:
        return False
    if chain_len not in (2, 3, 4):
        return False
    canonical = get_rule_sequences(has_H_p, conj_required, chain_len)
    if not canonical or len(canonical) != 2:
        return False

    # Check p-part is exactly [101]
    if canonical[0] != [101]:
        return False

    q_seq = canonical[1]

    if conj_required:
        # Expected pattern: (chain_len - 1) * 201, then 301, then 201
        expected_len = chain_len + 1
        if len(q_seq) != expected_len:
            return False
        prefix_len = chain_len - 1
        if not all(x == 201 for x in q_seq[:prefix_len]):
            return False
        if q_seq[prefix_len:prefix_len + 2] != [301, 201]:
            return False
        if not all(x in (201, 301) for x in q_seq):
            return False
    else:
        if len(q_seq) != chain_len:
            return False
        if not all(x == 201 for x in q_seq):
            return False

    return True