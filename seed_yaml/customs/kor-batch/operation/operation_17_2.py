# operation_17_7.py
import random
from typing import List, Sequence, Tuple, Optional

def rand_pick(seq: Sequence):
    """Return a random element from a non-empty sequence."""
    if not seq:
        raise ValueError("rand_pick received an empty sequence")
    return random.choice(seq)

def choose_x_deriv(x0: int, low: int, high: int, p_pow: Optional[int] = None) -> int:
    """
    Choose the derivative evaluation point x1 in [low, high].
    - If p_pow == 2: prefer points with x1 != x0; additionally ensure 2*x1 - x0 lies in [low, high] if possible
      to maintain richer algebraic variety (though no longer used by text).
    - Else (p_pow != 2): 50% chance x1 == x0; otherwise choose from [low, high] \ {x0}.
    """
    if not (isinstance(x0, int) and isinstance(low, int) and isinstance(high, int)):
        raise TypeError("x0, low, high must be integers")
    if low > high:
        raise ValueError("low must be <= high")

    if p_pow == 2:
        feasible = [x for x in range(low, high + 1) if low <= 2 * x - x0 <= high and x != x0]
        if not feasible:
            feasible = [x for x in range(low, high + 1) if x != x0] or [x0]
        return random.choice(feasible)

    candidates = [i for i in range(low, high + 1) if i != x0]
    if not candidates:
        return x0
    if random.random() < 0.5:
        return x0
    return random.choice(candidates)

def check_canonical(ans_str: str) -> bool:
    """
    Canonical format checker for the param string:
      - Must be a string
      - Must start with '{a: ' and contain ', b: ', ', c: ', ', param: ' in order
      - Must not contain any single or double quotes
      - Must end with '}'
    """
    if not isinstance(ans_str, str):
        return False
    if not ans_str.startswith("{a: "):
        return False
    required_order = [", b: ", ", c: ", ", param: "]
    pos = 0
    for token in required_order:
        npos = ans_str.find(token, pos)
        if npos == -1:
            return False
        pos = npos + len(token)
    if not ans_str.endswith("}"):
        return False
    if "'" in ans_str or '"' in ans_str:
        return False
    return True

def _canonical_param_string_general(
    x_eval: int, alpha: int, beta: int, d_var: int,
    psym: str, p_pow: int, x_deriv: int
) -> str:
    """
    Canonical, quote-free dict-like string for the general parametric family:
      Unknowns: (a, b, c), parameter: psym
      Model: f(x) = a*x^p_pow + b; g(x) = alpha*e^(beta*x) + c*x + d_var
      Constraints: h(x_eval) = 0 and h'(x_deriv) = 0
      Derived:
        c = p_pow*x_deriv^(p_pow-1)*psym - alpha*beta*e^(beta*x_deriv)
        b = psym*(p_pow*x_deriv^(p_pow-1)*x_eval - x_eval^p_pow)
            + alpha*e^(beta*x_eval) - alpha*beta*x_eval*e^(beta*x_deriv) + d_var
        a = psym
      Formatting rules:
        - exactly one space after each colon and each comma
        - keys in order: a, b, c, param
        - use '^' for powers and 'e^(...)' for exponentials
        - no quotes anywhere
    """
    if p_pow not in (1, 2):
        raise ValueError("p_pow must be 1 or 2")
    if not isinstance(psym, str) or not psym.isidentifier():
        raise ValueError("psym must be a valid identifier string")

    e_eval = f"e^({beta}*{x_eval})"
    e_deriv = f"e^({beta}*{x_deriv})"

    c_expr = f"{p_pow}*{x_deriv}^{p_pow-1}*{psym} - {alpha}*{beta}*{e_deriv}"
    b_expr = (
        f"{psym}*({p_pow}*{x_deriv}^{p_pow-1}*{x_eval} - {x_eval}^{p_pow})"
        f" + {alpha}*{e_eval} - {alpha}*{beta}*{x_eval}*{e_deriv} + {d_var}"
    )

    return (
        "{a: " + f"{psym}, "
        "b: " + f"{b_expr}, "
        "c: " + f"{c_expr}, "
        "param: " + f"{psym}" + "}"
    )

def gen_options(
    x_eval: int, alpha: int, beta: int, d_var: int,
    psym: str, p_pow: int, x_deriv: int
) -> List:
    """
    Generate four candidate strings:
      - One correct (canonical) option
      - Three plausible distractors with subtle but incorrect changes
    Return [options_list, correct_index]
    """
    correct = _canonical_param_string_general(x_eval, alpha, beta, d_var, psym, p_pow, x_deriv)

    e_eval = f"e^({beta}*{x_eval})"
    e_deriv = f"e^({beta}*{x_deriv})"
    # Base correct pieces
    c_true = f"{p_pow}*{x_deriv}^{p_pow-1}*{psym} - {alpha}*{beta}*{e_deriv}"
    b_true = f"{psym}*({p_pow}*{x_deriv}^{p_pow-1}*{x_eval} - {x_eval}^{p_pow}) + {alpha}*{e_eval} - {alpha}*{beta}*{x_eval}*{e_deriv} + {d_var}"

    # Distractor 1: flip sign in c's exponential term
    c_wrong1 = f"{p_pow}*{x_deriv}^{p_pow-1}*{psym} + {alpha}*{beta}*{e_deriv}"
    d1 = "{a: " + f"{psym}, " + "b: " + f"{b_true}, " + "c: " + f"{c_wrong1}, " + "param: " + f"{psym}" + "}"

    # Distractor 2: change minus to plus inside the parentheses of b
    b_wrong2 = f"{psym}*({p_pow}*{x_deriv}^{p_pow-1}*{x_eval} + {x_eval}^{p_pow}) + {alpha}*{e_eval} - {alpha}*{beta}*{x_eval}*{e_deriv} + {d_var}"
    d2 = "{a: " + f"{psym}, " + "b: " + f"{b_wrong2}, " + "c: " + f"{c_true}, " + "param: " + f"{psym}" + "}"

    # Distractor 3: flip the sign of the alpha*e^(beta*x_eval) term and also the alpha*beta*x_eval*e^(beta*x_deriv) term
    b_wrong3 = f"{psym}*({p_pow}*{x_deriv}^{p_pow-1}*{x_eval} - {x_eval}^{p_pow}) - {alpha}*{e_eval} - {alpha}*{beta}*{x_eval}*{e_deriv} + {d_var}"
    d3 = "{a: " + f"{psym}, " + "b: " + f"{b_wrong3}, " + "c: " + f"{c_true}, " + "param: " + f"{psym}" + "}"

    options = [correct, d1, d2, d3]
    # Ensure canonical format for all options
    options = [opt for opt in options if check_canonical(opt)]
    # Deduplicate if necessary
    uniq = []
    for o in options:
        if o not in uniq:
            uniq.append(o)
    options = uniq
    # Pad to 4 if needed with small variants
    while len(options) < 4:
        b_wrong_alt = f"{psym}*({p_pow}*{x_eval}^{p_pow-1}*{x_eval} - {x_eval}^{p_pow}) + {alpha}*{e_eval} - {alpha}*{beta}*{x_eval}*{e_deriv} + {d_var}"
        d_alt = "{a: " + f"{psym}, " + "b: " + f"{b_wrong_alt}, " + "c: " + f"{c_true}, " + "param: " + f"{psym}" + "}"
        if check_canonical(d_alt) and d_alt not in options:
            options.append(d_alt)
        else:
            b_wrong_alt2 = f"{psym}*({p_pow}*{x_deriv}^{p_pow-1}*{x_eval} - {x_eval}^{p_pow}) + {alpha}*{e_eval} - {alpha}*{beta}*{x_eval}*{e_deriv} - {d_var}"
            d_alt2 = "{a: " + f"{psym}, " + "b: " + f"{b_wrong_alt2}, " + "c: " + f"{c_true}, " + "param: " + f"{psym}" + "}"
            if check_canonical(d_alt2) and d_alt2 not in options:
                options.append(d_alt2)
            else:
                break

    # Shuffle and record correct index
    idx_map = list(range(len(options)))
    random.shuffle(idx_map)
    shuffled = [options[i] for i in idx_map]
    # Ensure correct option is present
    if correct not in shuffled:
        if len(shuffled) >= 4:
            shuffled[0] = correct
        else:
            shuffled.append(correct)
    # Trim/Pad to exactly 4
    shuffled = shuffled[:4]
    while len(shuffled) < 4:
        shuffled.append(d1 if len(shuffled) % 2 == 0 else d2)
    correct_index = shuffled.index(correct)
    return [shuffled, correct_index]

def ensure_opt_valid(
    options: List[str],
    correct_index: int,
    x0: int, alpha: int, beta: int, d_var: int,
    psym: str, p_pow: int, x1: int
) -> bool:
    """
    Validate that:
      - options is a list of 4 canonical strings
      - options[correct_index] equals the canonical answer
      - other options are canonical-formatted but not equal to the canonical answer
    """
    if not isinstance(options, list) or len(options) != 4:
        return False
    if not (isinstance(correct_index, int) and 0 <= correct_index < 4):
        return False
    for s in options:
        if not check_canonical(s):
            return False
    expected = _canonical_param_string_general(x0, alpha, beta, d_var, psym, p_pow, x1)
    if options[correct_index] != expected:
        return False
    for i, s in enumerate(options):
        if i != correct_index and s == expected:
            return False
    return True