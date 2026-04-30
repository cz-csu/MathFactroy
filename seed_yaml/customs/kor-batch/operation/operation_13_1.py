# operation_13_6.py
import random
import math
import time
from typing import List, Dict, Any, Tuple

# -----------------------------
# Helper structures and utilities
# -----------------------------

def _make_element(idx: int) -> Dict[str, Any]:
    return {'kind': 'element', 'idx': idx}

def _make_series(children: List[Dict[str, Any]]) -> Dict[str, Any]:
    return {'kind': 'series', 'children': children}

def _make_parallel(children: List[Dict[str, Any]]) -> Dict[str, Any]:
    return {'kind': 'parallel', 'children': children}

def _count_groups(node: Dict[str, Any]) -> int:
    """Count non-element groups (series or parallel) for difficulty estimation."""
    if node['kind'] == 'element':
        return 0
    return 1 + sum(_count_groups(ch) for ch in node['children'])

def _count_elements(node: Dict[str, Any]) -> int:
    """Count element nodes."""
    if node['kind'] == 'element':
        return 1
    return sum(_count_elements(ch) for ch in node['children'])

def _eval_node(node: Dict[str, Any], zlist: List[complex]) -> complex:
    """Evaluate equivalent impedance of the given topology node."""
    kind = node['kind']
    if kind == 'element':
        return zlist[node['idx']]
    elif kind == 'series':
        s = 0+0j
        for ch in node['children']:
            s += _eval_node(ch, zlist)
        return s
    elif kind == 'parallel':
        denom = 0+0j
        for ch in node['children']:
            zc = _eval_node(ch, zlist)
            if zc == 0:
                raise ZeroDivisionError("Parallel branch has zero impedance.")
            denom += 1/zc
        if denom == 0:
            raise ZeroDivisionError("Parallel group has zero total admittance.")
        return 1/denom
    else:
        raise ValueError("Unknown node kind")

def _labels(n: int) -> List[str]:
    return [f"Z{i+1}" for i in range(n)]

def _collect_ids(node: Dict[str, Any]) -> List[int]:
    ids: List[int] = []
    def walk(n):
        if n['kind'] == 'element':
            ids.append(n['idx']+1)
        else:
            for cc in n['children']:
                walk(cc)
    walk(node)
    return sorted(ids)

def _fmt_num(x: float, decimals: int) -> str:
    """Format number with fixed decimals, normalize -0.0 to 0.0."""
    y = round(float(x), decimals)
    if abs(y) < 10**(-decimals) or y == -0.0:
        y = 0.0
    fmt = f"{{:.{decimals}f}}"
    return fmt.format(y)

def _fmt_pair(a: float, b: float, decimals: int) -> str:
    return f"[{_fmt_num(a, decimals)}, {_fmt_num(b, decimals)}]"

# -----------------------------
# Public operators: topology and formatting
# -----------------------------

def choose_topology() -> Dict[str, Any]:
    """
    Randomly choose a topology with a PARALLEL root to match the current-magnitude distinctness condition.
    Returns a dict with:
      - 'root': topology tree
      - 'elem_count': total elements
      - 'group_count': number of non-element groups
      - 'top_level_count': number of direct children of the root (branches)
    """
    patt = random.choice(['P_S', 'P_S_S', 'P_mix'])
    next_idx = 0

    def next_element():
        nonlocal next_idx
        node = _make_element(next_idx)
        next_idx += 1
        return node

    if patt == 'P_S':
        # parallel: single element || series(2~3)
        k = random.choice([2, 3])
        ser = _make_series([next_element() for _ in range(k)])
        other = next_element()
        root = _make_parallel([other, ser])
    elif patt == 'P_S_S':
        # parallel: series(2) || series(2)
        ser1 = _make_series([next_element(), next_element()])
        ser2 = _make_series([next_element(), next_element()])
        root = _make_parallel([ser1, ser2])
    else:  # 'P_mix'
        # parallel of 3 branches; each is single element or series of 2
        branches = []
        for _ in range(3):
            if random.random() < 0.5:
                branches.append(next_element())
            else:
                branches.append(_make_series([next_element(), next_element()]))
        root = _make_parallel(branches)

    elem_count = _count_elements(root)
    group_count = _count_groups(root)
    top_level_count = len(root['children'])
    return {'root': root, 'elem_count': elem_count, 'group_count': group_count, 'top_level_count': top_level_count}

def gen_impedances(topology: Dict[str, Any]) -> List[Dict[str, int]]:
    """
    Generate element impedances for a given topology.
    Each element k has impedance Zk = re + j*im with:
      re in [5, 80], im in [-30, 30], not both zero.
    Ensure network is numerically robust for parallel operations.
    """
    n = int(topology['elem_count'])
    max_trials = 400
    for _ in range(max_trials):
        vals: List[Dict[str, int]] = []
        used_pairs = set()
        for _i in range(n):
            trials = 0
            while True:
                re = random.randint(5, 80)
                im = random.randint(-30, 30)
                if (re, im) not in used_pairs and not (re == 0 and im == 0):
                    used_pairs.add((re, im))
                    vals.append({'re': re, 'im': im})
                    break
                trials += 1
                if trials > 200:
                    vals.append({'re': re, 'im': im})
                    break
        try:
            zlist = [complex(v['re'], v['im']) for v in vals]
            _ = _eval_node(topology['root'], zlist)
            return vals
        except ZeroDivisionError:
            continue
    raise ValueError("Failed to generate a valid impedance set for the topology.")

def format_network(topology: Dict[str, Any]) -> str:
    """
    Render a human-readable Chinese description of the topology without quotes.
    Always enumerate the composition of each top-level branch to ensure solvability.
    """
    root = topology['root']
    branch_num = len(root['children'])

    def branch_line(idx: int, ch: Dict[str, Any]) -> str:
        header = f"第{idx+1}支路"
        if ch['kind'] == 'series':
            ids_str = " ".join([f"Z{i}" for i in _collect_ids(ch)])
            return f"{header} 为 串联 包含 {ids_str}"
        elif ch['kind'] == 'parallel':
            ids_str = " ".join([f"Z{i}" for i in _collect_ids(ch)])
            return f"{header} 为 并联 包含 {ids_str}"
        else:  # element
            return f"{header} 为 单个元件 Z{ch['idx']+1}"

    # Root is guaranteed parallel by choose_topology
    lines = [branch_line(i, ch) for i, ch in enumerate(root['children'])]
    return f"整体为并联结构 顶层包含{branch_num}条支路 " + "  ".join(lines)

def format_values(vals: List[Dict[str, int]]) -> str:
    """
    Render lines like:
    Z1 = 10 ⊕ 5 Ω
    Z2 = 14 ⊕ -7 Ω
    """
    parts = []
    for i, v in enumerate(vals, start=1):
        parts.append(f"Z{i} = {v['re']} ⊕ {v['im']} Ω")
    return "\n".join(parts)

# -----------------------------
# Public operators: computations (numeric)
# -----------------------------

def compute_network(topology: Dict[str, Any], vals: List[Dict[str, int]], decimals: int) -> Tuple[float, float]:
    """Return (Re, Im) of overall equivalent impedance."""
    zlist = [complex(v['re'], v['im']) for v in vals]
    zeq = _eval_node(topology['root'], zlist)
    return (round(zeq.real, decimals), round(zeq.imag, decimals))

def compute_segment_equivalents(topology: Dict[str, Any], vals: List[Dict[str, int]], decimals: int) -> Tuple[Tuple[float, float], ...]:
    """Return per-branch (Re, Im)."""
    root = topology['root']
    zlist = [complex(v['re'], v['im']) for v in vals]
    results: List[Tuple[float, float]] = []
    for ch in root['children']:
        zeq = _eval_node(ch, zlist)
        results.append((round(zeq.real, decimals), round(zeq.imag, decimals)))
    return tuple(results)

def compute_mag_phase(topology: Dict[str, Any], vals: List[Dict[str, int]], decimals: int) -> Tuple[float, float]:
    """Return (|Zeq|, angle_deg)."""
    zlist = [complex(v['re'], v['im']) for v in vals]
    zeq = _eval_node(topology['root'], zlist)
    mag = math.hypot(zeq.real, zeq.imag)
    ang_deg = math.degrees(math.atan2(zeq.imag, zeq.real))
    return (round(mag, decimals), round(ang_deg, decimals))

def compute_parallel_impedance(re1: float, im1: float, re2: float, im2: float, decimals: int) -> Tuple[float, float]:
    """Two-element parallel equivalent."""
    z1 = complex(re1, im1)
    z2 = complex(re2, im2)
    denom = z1 + z2
    if denom == 0:
        raise ValueError("Z1 + Z2 is zero; parallel impedance is undefined.")
    zeq = (z1 * z2) / denom
    return (round(zeq.real, decimals), round(zeq.imag, decimals))

# -----------------------------
# Voltage selection and current/power analysis
# -----------------------------

def choose_voltage(topology: Dict[str, Any], vals: List[Dict[str, int]], decimals: int) -> int:
    """
    Choose a source voltage magnitude (rms) such that:
      - Top-level branch current magnitudes are pairwise distinct when rounded to 'decimals'
      - The element with maximal real power is unique
    Search over an expanded integer range to stabilize success.
    """
    candidates = list(range(30, 181, 1))
    random.shuffle(candidates)
    for vs in candidates:
        if validate_uniqueness(topology, vals, vs, decimals):
            return vs
    # Fallback: try a deterministic sweep (no shuffle)
    for vs in range(30, 181):
        if validate_uniqueness(topology, vals, vs, decimals):
            return vs
    # Final fallback: random pick (may fail later in assertion, but extremely rare)
    return random.randint(30, 180)

def _distribute_currents(node: Dict[str, Any], zlist: List[complex],
                         applied_voltage: complex = None,
                         applied_current: complex = None,
                         element_currents: Dict[int, complex] = None):
    """
    Recursively distribute currents down to elements.
    - For parallel node: same voltage across children -> currents differ.
    - For series node: same current through children -> voltages differ.
    """
    if element_currents is None:
        element_currents = {}

    kind = node['kind']
    if kind == 'element':
        idx = node['idx']
        z = zlist[idx]
        if applied_voltage is not None:
            i = applied_voltage / z
        elif applied_current is not None:
            i = applied_current
        else:
            raise ValueError("Element without applied context.")
        element_currents[idx] = i
        return

    zeq = _eval_node(node, zlist)
    if applied_voltage is not None and applied_current is None:
        current = applied_voltage / zeq
        if kind == 'series':
            for ch in node['children']:
                _distribute_currents(ch, zlist, applied_voltage=None, applied_current=current, element_currents=element_currents)
        elif kind == 'parallel':
            for ch in node['children']:
                _distribute_currents(ch, zlist, applied_voltage=applied_voltage, applied_current=None, element_currents=element_currents)
        else:
            raise ValueError("Unknown node kind.")
    elif applied_current is not None and applied_voltage is None:
        voltage = applied_current * zeq
        if kind == 'parallel':
            for ch in node['children']:
                _distribute_currents(ch, zlist, applied_voltage=voltage, applied_current=None, element_currents=element_currents)
        elif kind == 'series':
            for ch in node['children']:
                _distribute_currents(ch, zlist, applied_voltage=None, applied_current=applied_current, element_currents=element_currents)
        else:
            raise ValueError("Unknown node kind.")
    else:
        raise ValueError("Node must have exactly one applied context.")

def _root_distribute(topology: Dict[str, Any], vals: List[Dict[str, int]], vs_mag: float) -> Dict[int, complex]:
    """Entry to distribute currents at root given source voltage magnitude (phase 0 deg)."""
    zlist = [complex(v['re'], v['im']) for v in vals]
    root = topology['root']
    zeq = _eval_node(root, zlist)
    Vs = complex(vs_mag, 0.0)

    element_currents: Dict[int, complex] = {}
    if root['kind'] == 'series':
        Iroot = Vs / zeq
        _distribute_currents(root, zlist, applied_voltage=None, applied_current=Iroot, element_currents=element_currents)
    elif root['kind'] == 'parallel':
        _distribute_currents(root, zlist, applied_voltage=Vs, applied_current=None, element_currents=element_currents)
    else:
        _distribute_currents(root, zlist, applied_voltage=Vs, applied_current=None, element_currents=element_currents)

    return element_currents

def compute_top_level_current_mags(topology: Dict[str, Any], vals: List[Dict[str, int]],
                                   vs_mag: float, decimals: int) -> Tuple[float, ...]:
    """Return magnitude of current through each top-level branch for given Vs (root is parallel by construction)."""
    zlist = [complex(v['re'], v['im']) for v in vals]
    root = topology['root']
    Vs = complex(vs_mag, 0.0)
    mags: List[float] = []
    for ch in root['children']:
        zc = _eval_node(ch, zlist)
        Ic = Vs / zc
        mags.append(round(abs(Ic), decimals))
    return tuple(mags)

def compute_input_current_mag_pf(topology: Dict[str, Any], vals: List[Dict[str, int]],
                                 vs_mag: float, decimals: int) -> Tuple[float, float]:
    """Return (|I_in|, PF) where PF = cos(angle(Zeq))."""
    zlist = [complex(v['re'], v['im']) for v in vals]
    zeq = _eval_node(topology['root'], zlist)
    Vs = complex(vs_mag, 0.0)
    I = Vs / zeq
    I_mag = abs(I)
    ang_deg = math.degrees(math.atan2(zeq.imag, zeq.real))
    pf = math.cos(math.radians(ang_deg))
    return (round(I_mag, decimals), round(pf, decimals))

def max_power_element(topology: Dict[str, Any], vals: List[Dict[str, int]],
                      vs_mag: float, decimals: int) -> str:
    """Return the element name 'Zk' with strictly maximal real power: Pk = |Ik|^2 * Re(Zk)."""
    zlist = [complex(v['re'], v['im']) for v in vals]
    currents = _root_distribute(topology, vals, vs_mag)
    powers: List[Tuple[int, float]] = []
    for idx, I in currents.items():
        re_part = zlist[idx].real
        P = (abs(I) ** 2) * re_part
        powers.append((idx, P))
    maxP = max(p for _, p in powers)
    winners = [idx for idx, p in powers if abs(p - maxP) < 1e-9]
    k = winners[0]
    return f"Z{k+1}"

def validate_uniqueness(topology: Dict[str, Any], vals: List[Dict[str, int]],
                        vs_mag: float, decimals: int) -> bool:
    """
    Validate under time budget:
      - Top-level branch current magnitudes are pairwise distinct when rounded to 'decimals'.
      - Unique maximum real power element.
    """
    start = time.time()
    mags = compute_top_level_current_mags(topology, vals, vs_mag, decimals)
    # Compare rounded values for equality to match displayed precision
    for i in range(len(mags)):
        for j in range(i+1, len(mags)):
            if round(mags[i], decimals) == round(mags[j], decimals):
                return False
    zlist = [complex(v['re'], v['im']) for v in vals]
    currents = _root_distribute(topology, vals, vs_mag)
    powers = [(idx, (abs(currents[idx]) ** 2) * zlist[idx].real) for idx in range(len(zlist))]
    maxP = max(p for _, p in powers)
    winners = [idx for idx, p in powers if abs(p - maxP) < 1e-9]
    if len(winners) != 1:
        return False
    return (time.time() - start) < 180.0

# -----------------------------
# Public operators: computations (pre-formatted text)
# -----------------------------

def compute_network_text(topology: Dict[str, Any], vals: List[Dict[str, int]], decimals: int) -> str:
    """Return '[[Re, Im]]' formatted string."""
    re, im = compute_network(topology, vals, decimals)
    return f"[{_fmt_pair(re, im, decimals)}]"

def compute_segment_equivalents_text(topology: Dict[str, Any], vals: List[Dict[str, int]], decimals: int) -> str:
    """Return '[[Re1, Im1], [Re2, Im2], ...]' formatted string."""
    pairs = compute_segment_equivalents(topology, vals, decimals)
    inside = ", ".join([_fmt_pair(a, b, decimals) for a, b in pairs])
    return f"[{inside}]"

def compute_mag_phase_text(topology: Dict[str, Any], vals: List[Dict[str, int]], decimals: int) -> str:
    """Return '[[Mag, AngleDeg]]' formatted string."""
    mag, ang = compute_mag_phase(topology, vals, decimals)
    return f"[{_fmt_pair(mag, ang, decimals)}]"

def compute_top_level_current_mags_text(topology: Dict[str, Any], vals: List[Dict[str, int]],
                                        vs_mag: float, decimals: int) -> str:
    """Return '[I1, I2, ...]' formatted string."""
    mags = compute_top_level_current_mags(topology, vals, vs_mag, decimals)
    inside = ", ".join([_fmt_num(x, decimals) for x in mags])
    return f"[{inside}]"

def compute_input_current_mag_pf_text(topology: Dict[str, Any], vals: List[Dict[str, int]],
                                      vs_mag: float, decimals: int) -> str:
    """Return '[[Imag, PF]]' formatted string."""
    I_mag, pf = compute_input_current_mag_pf(topology, vals, vs_mag, decimals)
    return f"[{_fmt_pair(I_mag, pf, decimals)}]"