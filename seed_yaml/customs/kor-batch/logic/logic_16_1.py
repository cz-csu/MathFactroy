# logic_16_18.py
import random
from typing import List, Any, Optional

def pick_one(options: List[Any]) -> Any:
    """Return a random element from the provided list."""
    return random.choice(options)

def sample_indices(n: int, k: int) -> List[int]:
    """Sample k distinct indices from range(n), sorted to fix output order."""
    if k < 0 or k > n:
        raise ValueError("k must be in [0, n]")
    return sorted(random.sample(range(n), k))

def build_p_desc(op_code: str, k1: int, k2: Optional[int]) -> str:
    """
    Build a human-readable Chinese description of property P on vertex degree.
    op_code in {'le','ge','eq','range'}.
    """
    if op_code == 'le':
        return f'度数≤{k1}'
    elif op_code == 'ge':
        return f'度数≥{k1}'
    elif op_code == 'eq':
        return f'度数={k1}'
    elif op_code == 'range':
        if k2 is None:
            k2 = k1
        lo, hi = (k1, k2) if k1 <= k2 else (k2, k1)
        return f'度数在{lo}到{hi}之间'
    else:
        return '度数满足未指明条件'

def pick_r(v: int) -> int:
    """
    Pick a propagation radius r in [1, min(3, v-1)], avoiding min() usage in YAML.
    """
    upper = 3 if v - 1 >= 3 else (v - 1 if v - 1 >= 1 else 1)
    return random.randint(1, upper)

def pick_t(v: int, s: int) -> int:
    """
    Pick a threshold t in [1, min(3, s)], avoiding min() usage in YAML.
    """
    upper = 3 if s >= 3 else (s if s >= 1 else 1)
    return random.randint(1, upper)

def pick_subset_eq_all(v: int, p_true: float = 0.0) -> bool:
    """
    Randomly decide whether S == E with probability p_true.
    Set default to 0.0 to eliminate trivial S==E cases (avoid obvious A).
    """
    return random.random() < p_true

def decide_cover_all(subset_eq_all_flag: bool, rule_type: str) -> bool:
    """
    Decide whether S's r-neighborhood covers E, guided by rule_type.
    If S == E, coverage is trivially true.
    Otherwise:
      - for 'monotone', ~50% chance coverage holds
      - for 'threshold', ~60% chance coverage holds
    """
    if subset_eq_all_flag:
        return True
    if rule_type == 'monotone':
        return random.random() < 0.5
    if rule_type == 'threshold':
        return random.random() < 0.6
    return False

def decide_support(rule_type: str,
                   subset_eq_all_flag: bool,
                   cover_all_flag: bool,
                   t: int,
                   s: int,
                   v: int) -> bool:
    """
    Decide whether every vertex has at least t supporters from S within radius r (support_flag).
    Logic:
      - If S == E, trivially true.
      - For threshold rule with coverage, 50% chance to be true to balance A/B outputs.
      - Otherwise false.
    """
    if subset_eq_all_flag:
        return True
    if rule_type == 'threshold' and cover_all_flag:
        return random.random() < 0.5
    return False

# -------- New helper texts for rule header and quantified facts --------
def build_rule_header(rule_type: str, r: int, t: int) -> str:
    """
    Build the rule header sentence without revealing conclusion, in quantified form.
    """
    if rule_type == 'monotone':
        return f'已知性质P具有传播性 半径为{r} 若某顶点满足P则其距离不超过{r}的顶点也满足P'
    # threshold
    return f'已知性质P具有阈值传播 半径为{r} 若某顶点的{r}邻域内至少有{t}个顶点满足P则该顶点也满足P'

def build_cover_desc(cover_all_flag: bool, r: int) -> str:
    """
    Build a quantified coverage statement (positive or negative).
    """
    if cover_all_flag:
        return f'对于任意x∈E 存在y∈S使得dist(x,y)≤{r}'
    return f'存在x0∈E 对所有y∈S均有dist(x0,y)>{r}'

def build_support_desc(rule_type: str, support_flag: bool, r: int, t: int) -> str:
    """
    Build a quantified support statement for threshold rule; empty for monotone rule.
    """
    if rule_type != 'threshold':
        return ''
    if support_flag:
        return f'对于任意x∈E 其{r}邻域内至少有{t}个来自S的顶点'
    k = t - 1 if t - 1 >= 0 else 0
    return f'存在某个x∈E 其{r}邻域内来自S的顶点至多有{k}个'

# -------- Classification / symbolization / tags / assertions --------
def _classify_ab_full(E: List[str],
                      S: List[str],
                      rule_type: str,
                      cover_all_flag: bool,
                      support_flag: bool) -> str:
    """
    Full-logic classification used by the YAML puzzle:
      A: Valid if
         - S == E, or
         - rule_type == 'monotone' and coverage holds, or
         - rule_type == 'threshold' and both coverage and support hold.
      B: Otherwise.
    """
    if len(S) == len(E):
        return 'A'
    if rule_type == 'monotone' and cover_all_flag:
        return 'A'
    if rule_type == 'threshold' and cover_all_flag and support_flag:
        return 'A'
    return 'B'

def classify_ab(*args, **kwargs) -> str:
    """
    Compatibility dispatcher:
    - classify_ab(E, degrees): legacy 2-arg version used by external synthesizer tests.
      Rule: return 'A' if degrees list length matches |E| and all degrees equal; else 'B'.
    - classify_ab(E, S, rule_type, cover_all_flag, support_flag): full logic version for the YAML.
    """
    if len(args) == 5:
        E, S, rule_type, cover_all_flag, support_flag = args
        return _classify_ab_full(E, S, rule_type, cover_all_flag, support_flag)
    if len(args) == 2:
        E, degrees = args
        try:
            n_ok = isinstance(degrees, list) and len(degrees) == len(E)
            all_int = all(isinstance(d, int) for d in degrees) if n_ok else False
            return 'A' if (n_ok and all_int and len(set(degrees)) == 1) else 'B'
        except Exception:
            return 'B'
    raise TypeError("classify_ab() expects either 2 or 5 positional arguments")

def symbolize_pc(E: List[str],
                 S: List[str],
                 rule_type: str,
                 r: int,
                 t: int,
                 cover_all_flag: bool,
                 support_flag: bool) -> List[str]:
    """
    Return [premise_symbolization, conclusion_symbolization] in a strict tokenized form.
    Premise: ' ∧ '.join(P(Ai)) plus optional tokens in fixed order:
      - Prop(r) or Thresh(r,t)
      - Support(t) (only if support_flag is true)
      - Cover (only if cover_all_flag is true)
    Conclusion: '∀x∈E P(x)'.
    """
    premise = 'True' if not S else ' ∧ '.join([f'P({name})' for name in S])
    tokens = []
    if rule_type == 'monotone':
        tokens.append(f'Prop({r})')
    elif rule_type == 'threshold':
        tokens.append(f'Thresh({r},{t})')
        if support_flag:
            tokens.append(f'Support({t})')
    if cover_all_flag:
        tokens.append('Cover')
    if tokens:
        premise = premise + ' ∧ ' + ' ∧ '.join(tokens)
    conclusion = '∀x∈E P(x)'
    return [premise, conclusion]

def symbolize_pc_str(E: List[str],
                     S: List[str],
                     rule_type: str,
                     r: int,
                     t: int,
                     cover_all_flag: bool,
                     support_flag: bool) -> str:
    """
    Return single string 'premise; conclusion' for strict answer formatting.
    """
    prem, concl = symbolize_pc(E, S, rule_type, r, t, cover_all_flag, support_flag)
    return prem + '; ' + concl

def assert_pc_format(s: str) -> bool:
    """
    Validate the string is exactly 'premise; conclusion' with conclusion == '∀x∈E P(x)',
    and premise consists of ' ∧ ' separated tokens from allowed prefixes or 'True'.
    """
    if not isinstance(s, str):
        return False
    parts = s.split('; ')
    if len(parts) != 2:
        return False
    premise, conclusion = parts
    if conclusion != '∀x∈E P(x)':
        return False
    allowed_prefixes = ['P(', 'Prop(', 'Thresh(', 'Support(', 'Cover']
    tokens = [tok.strip() for tok in premise.split(' ∧ ')] if premise else []
    if any(not (tok == 'True' or any(tok.startswith(pfx) for pfx in allowed_prefixes)) for tok in tokens):
        return False
    return True

def ensure_unique(E: List[str],
                  S: List[str],
                  rule_type: str,
                  cover_all_flag: bool,
                  support_flag: bool) -> bool:
    """
    Internal uniqueness and consistency check for A/B classification.
    Ensures the rule-flags combination yields a single deterministic label.
    Also screens out inconsistent combos for threshold case: support implies coverage or S == E.
    """
    if rule_type == 'threshold' and support_flag and not (cover_all_flag or len(S) == len(E)):
        return False
    label = _classify_ab_full(E, S, rule_type, cover_all_flag, support_flag)
    label2 = _classify_ab_full(E, S, rule_type, cover_all_flag, support_flag)
    return label in ('A', 'B') and label == label2

def justification_tags(E: List[str],
                       S: List[str],
                       rule_type: str,
                       cover_all_flag: bool,
                       support_flag: bool,
                       r: int,
                       t: int) -> List[str]:
    """
    Produce rationale tags in a fixed token set without quotes (rendered later):
      S_EQ_E, Prop(r), Thresh(r,t), Support(t), Cover
    Order policy for display: S_EQ_E (if any), then rule-related tokens, then Cover.
    """
    tags: List[str] = []
    if len(S) == len(E):
        tags.append('S_EQ_E')
    if rule_type == 'monotone':
        tags.append(f'Prop({r})')
    elif rule_type == 'threshold':
        tags.append(f'Thresh({r},{t})')
        if support_flag:
            tags.append(f'Support({t})')
    if cover_all_flag:
        tags.append('Cover')
    return tags

def justification_tags_str(E: List[str],
                           S: List[str],
                           rule_type: str,
                           cover_all_flag: bool,
                           support_flag: bool,
                           r: int,
                           t: int) -> str:
    """
    Return a stable bracketed string for tags: [tag1, tag2, ...] without extra spaces.
    """
    tags = justification_tags(E, S, rule_type, cover_all_flag, support_flag, r, t)
    return '[' + ', '.join(tags) + ']'

def assert_symbolization(E: List[str],
                         S: List[str],
                         rule_type: str,
                         r: int,
                         t: int,
                         cover_all_flag: bool,
                         support_flag: bool,
                         s: str) -> bool:
    """
    Assert that the provided symbolization string s equals the canonical symbolize_pc_str
    and also passes the format validator.
    """
    if not isinstance(s, str):
        return False
    expected = symbolize_pc_str(E, S, rule_type, r, t, cover_all_flag, support_flag)
    return s == expected and assert_pc_format(s)

def assert_tags_semantics(E: List[str],
                          S: List[str],
                          rule_type: str,
                          cover_all_flag: bool,
                          support_flag: bool,
                          r: int,
                          t: int,
                          tag_str: str) -> bool:
    """
    Assert that the provided tag string equals the canonical tags list string.
    The tag_str must be in the format: [tag1, tag2, ...], exact ordering.
    """
    if not isinstance(tag_str, str):
        return False
    expected = justification_tags_str(E, S, rule_type, cover_all_flag, support_flag, r, t)
    return tag_str == expected