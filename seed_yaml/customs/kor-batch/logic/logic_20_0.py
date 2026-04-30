# logic_20_16.py
import random
from typing import List

def pick_city() -> str:
    """Return a random city label for variety, avoiding quotes in downstream desc."""
    cities = [
        'City A', 'City B', 'City C', 'Metro K', 'Urban Q',
        'Harbor M', 'Delta N', 'Riverton', 'Highland', 'Coastal P'
    ]
    return random.choice(cities)

def pick_intervention() -> str:
    """Return a random intervention description, phrased without quotes."""
    interventions = [
        'bus signal priority',
        'dedicated bus lanes',
        'transit only corridors',
        'queue jump and priority control',
        'integrated bus rapid network',
        'dynamic bus lane with enforcement',
        'peak hour bus gates'
    ]
    return random.choice(interventions)

def gen_premises() -> List[bool]:
    """
    Generate a list of 4 to 7 premise booleans with non-tie majority.
    True means a premise is confirmed; confirmed premises tend to lower emissions.
    Majority can be True or False to increase variation, but ties are avoided.
    """
    n = random.choice([4, 5, 6, 7])
    # choose count_true ensuring not tie and within [1, n-1]
    possible_counts = [c for c in range(1, n) if c != n // 2 or (n % 2 == 0 and c != n // 2)]
    count_true = random.choice(possible_counts)
    flags = [True] * count_true + [False] * (n - count_true)
    random.shuffle(flags)
    return flags

def pick_premises_items(flags: List[bool], intervention: str) -> List[str]:
    """
    Pick a list of premise texts with the same length as flags.
    All listed premises are of the type that, if confirmed, tend to lower emissions.
    """
    catalog = [
        f'the measure {intervention} reduces private car congestion',
        'lighter congestion lowers per vehicle emissions',
        'mode shift to transit reduces total fleet emissions',
        'higher bus speed reduces idle time at signals',
        'priority at intersections reduces stop and go patterns',
        'reduced signal delay cuts unnecessary acceleration events',
        'improved bus reliability encourages fewer car trips',
        'better schedule adherence reduces bunching and acceleration bursts',
        'optimized progression smooths average speeds on corridors'
    ]
    idxs = list(range(len(catalog)))
    random.shuffle(idxs)
    chosen = [catalog[i] for i in idxs[:len(flags)]]
    return chosen

def build_premises_full_text(items: List[str], flags: List[bool]) -> str:
    """
    Build an enumerated text showing each premise and its confirmation status.
    Example: '1) premise A confirmed; 2) premise B not confirmed; ...'
    """
    parts = []
    for i, (txt, flag) in enumerate(zip(items, flags), start=1):
        status = 'confirmed' if flag else 'not confirmed'
        parts.append(f'{i}) {txt} {status}')
    return '; '.join(parts)

def count_true(flags: List[bool]) -> int:
    """Return the count of True values in flags."""
    return sum(1 for x in flags if x)

def compute_expected_down(flags: List[bool]) -> bool:
    """
    Expected emissions direction by majority rule:
    - If more premises are confirmed than not confirmed, expected is 'down' -> True.
    - Otherwise, expected is 'up' -> False.
    """
    true_count = sum(1 for x in flags if x)
    false_count = len(flags) - true_count
    return true_count > false_count

def pick_cause() -> str:
    """
    Pick a cause category governing whether observed outcome matches or contradicts expectation.
    Returns one of: 'consistent', 'induced', 'network'.
    """
    return random.choices(['consistent', 'induced', 'network'], weights=[4, 3, 3], k=1)[0]

def pick_horizon() -> str:
    """
    Pick a time horizon descriptor for observations to add contextual nuance.
    """
    horizons = [
        'in the first quarter',
        'over six months',
        'over the first year',
        'during the early rollout period'
    ]
    return random.choice(horizons)

def build_observed_text(observed_up: bool, cause: str, horizon: str) -> str:
    """
    Return a neutral observation text stating only the direction and horizon.
    Do not leak mechanism keywords here to avoid trivial answers.
    """
    if observed_up:
        return f'rose {horizon}'
    else:
        return f'fell {horizon}'

def build_evidence_text(cause: str, horizon: str) -> str:
    """
    Provide secondary evidence fragment reinforcing the likely mechanism,
    with wording that distinguishes categories without explicitly naming them.
    """
    if cause == 'induced':
        options = [
            f'vehicle kilometers traveled increased {horizon}',
            f'parking occupancy tightened near key corridors {horizon}',
            f'peak period traffic counts grew {horizon}',
            f'cordon screenline volumes rose {horizon}'
        ]
    elif cause == 'network':
        options = [
            f'average path length across trips increased {horizon}',
            f'rerouting indicators showed longer typical paths {horizon}',
            f'side street utilization patterns lengthened trajectories {horizon}',
            f'network assignment metrics indicated longer distances {horizon}'
        ]
    else:
        options = [
            f'bus speeds and progression improved {horizon}',
            f'queueing and idle time decreased {horizon}',
            f'mode share shifted toward transit {horizon}',
            f'stop and go cycles reduced {horizon}'
        ]
    return random.choice(options)

def decide_observed_up(expected_down: bool, cause: str) -> bool:
    """
    Decide observed direction:
    - If cause is 'consistent', observation aligns with expectation:
      observed_up = not expected_down.
    - If cause is 'induced' or 'network', observation contradicts expectation:
      observed_up = expected_down.
    """
    if cause == 'consistent':
        return (not expected_down)
    return expected_down

def get_paradox_letter(induced_demand: bool,
                       network_rebound: bool,
                       premises_flags: List[bool],
                       observed_up: bool) -> str:
    """
    Map premises and observation to classification label:
    - Compute expected_down from majority of premises_flags True.
    - If observed matches expected: [[A]] Consistent outcome.
    - If observed contradicts expected and induced_demand is True: [[B]] Demand feedback paradox.
    - If observed contradicts expected and network_rebound is True: [[C]] Network reconfiguration paradox.
    """
    expected_down = compute_expected_down(premises_flags)
    matches = (expected_down and (not observed_up)) or ((not expected_down) and observed_up)
    if matches:
        return '[[A]]'
    if induced_demand and not network_rebound:
        return '[[B]]'
    if network_rebound and not induced_demand:
        return '[[C]]'
    # Fallback if both hints were somehow equal, bias to B to maintain determinism
    return '[[B]]'

def is_unique_classification(premises_flags: List[bool],
                             observed_up: bool,
                             induced_demand: bool,
                             network_rebound: bool,
                             letter: str) -> bool:
    """
    Hidden uniqueness checker:
    - Compute expected_down and matches.
    - Evaluate three candidate conditions for A, B, C.
    - Exactly one must be True, and the provided letter must be the one that is True.
    """
    expected_down = compute_expected_down(premises_flags)
    matches = (expected_down and (not observed_up)) or ((not expected_down) and observed_up)
    condA = matches
    condB = (not matches) and induced_demand and (not network_rebound)
    condC = (not matches) and (not induced_demand) and network_rebound
    valid_map = {
        '[[A]]': condA,
        '[[B]]': condB,
        '[[C]]': condC
    }
    true_count = sum(1 for k in valid_map if valid_map[k])
    return (letter in valid_map) and valid_map[letter] and (true_count == 1)