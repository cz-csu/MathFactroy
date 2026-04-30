# logic_1_24.py
import random
import re
from typing import List, Tuple, Dict, Any, Optional

# -----------------------------
# Parentheses helpers
# -----------------------------

def _strip_outer_parentheses(s: str) -> str:
    s = s.strip()
    while s.startswith("(") and s.endswith(")"):
        depth = 0
        closed_at_end = True
        for i, ch in enumerate(s):
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0 and i < len(s) - 1:
                    closed_at_end = False
                    break
        if closed_at_end and depth == 0:
            s = s[1:-1].strip()
        else:
            break
    return s

def _join_formula(parts: List[str], op: str) -> str:
    def norm(x: str) -> str:
        return _strip_outer_parentheses(x)
    if len(parts) == 1:
        return norm(parts[0])
    if len(parts) == 2:
        return f"({norm(parts[0])} {op} {norm(parts[1])})"
    first = f"({norm(parts[0])} {op} {norm(parts[1])})"
    return f"({first} {op} {norm(parts[2])})"

def _wrap_group(s: str) -> str:
    return f"({_strip_outer_parentheses(s)})"

def _join_with_groups(parts: List[str], op: str) -> str:
    if len(parts) == 1:
        return _wrap_group(parts[0])
    if len(parts) == 2:
        return f"({_wrap_group(parts[0])} {op} {_wrap_group(parts[1])})"
    first = f"({_wrap_group(parts[0])} {op} {_wrap_group(parts[1])})"
    return f"({first} {op} {_wrap_group(parts[2])})"

# -----------------------------
# Atom and phrase generation
# -----------------------------

def gen_atoms(n: int) -> List[str]:
    n = max(1, int(n))
    return [f"p{i}" for i in range(1, n + 1)]

def _phrase_pool() -> List[str]:
    return [
        "代码能够编译", "测试通过", "部署成功", "接口就绪", "需求澄清完成", "文档已更新",
        "代码评审完成", "安全审计通过", "性能达标", "回归测试通过", "上线审批完成", "运维确认就绪",
        "环境已配置", "依赖安装完成", "版本打包成功", "灰度验证通过", "监控告警正常",
        "回滚预案评审完成", "数据库迁移完成", "缓存预热完成", "配置同步完成", "网络连通正常",
        "日志可用", "备份完成", "准入验收通过", "压力测试通过", "需求冻结生效", "风险评估通过",
        "代码覆盖率达标", "说明书签署完成"
    ]

def assign_phrases(atoms: List[str], seed: int) -> List[str]:
    rng = random.Random(int(seed))
    pool = _phrase_pool()[:]
    rng.shuffle(pool)
    return pool[:len(atoms)]

def make_atom_desc(atoms: List[str], phrases: List[str]) -> str:
    items = []
    for a, ph in zip(atoms, phrases):
        items.append(f"{a} 表示 {ph}")
    return "给定 " + "，".join(items)

# -----------------------------
# Template base and helpers
# -----------------------------

class Template:
    def __init__(self, name: str, roles: int):
        self.name = name
        self.roles = roles

    def build(self, roles_idx: Tuple[int, ...], atoms: List[str], phrases: List[str]) -> Tuple[str, str, int]:
        raise NotImplementedError

def _impl_str(left: str, right: str) -> str:
    l = _strip_outer_parentheses(left)
    r = _strip_outer_parentheses(right)
    return f"({l}) =::> ({r})"

def _iff_str(left: str, right: str) -> str:
    l = _strip_outer_parentheses(left)
    r = _strip_outer_parentheses(right)
    return f"({l}) <=> ({r})"

# ---- Class A (tautology) templates ----

class TA1(Template):
    def __init__(self): super().__init__("TA1", 3)
    def build(self, roles_idx, atoms, phrases):
        x, y, z = roles_idx
        X, Y, Z = atoms[x], atoms[y], atoms[z]
        PX, PY, PZ = phrases[x], phrases[y], phrases[z]
        f1 = _impl_str(f"({X} & {Y})", X)
        f2 = _impl_str(X, f"({X} || {Z})")
        formula = f"({f1}) & ({f2})"
        nat = f"如果{PX}且{PY}则{PX}，并且如果{PX}则{PX}或者{PZ}"
        return formula, nat, 2

class TA3(Template):
    def __init__(self): super().__init__("TA3", 3)
    def build(self, roles_idx, atoms, phrases):
        x, y, z = roles_idx
        X, Y, Z = atoms[x], atoms[y], atoms[z]
        PX, PY, PZ = phrases[x], phrases[y], phrases[z]
        f1 = _impl_str(f"({X} & {Y})", f"({X} || {Y})")
        f2 = _impl_str(Z, f"({Z} || {X})")
        formula = f"({f1}) & ({f2})"
        nat = f"如果{PX}且{PY}则{PX}或者{PY}，并且如果{PZ}则{PZ}或者{PX}"
        return formula, nat, 2

# ---- Class B (contradiction) templates ----

class TB2(Template):
    def __init__(self): super().__init__("TB2", 2)
    def build(self, roles_idx, atoms, phrases):
        x, y = roles_idx
        X, Y = atoms[x], atoms[y]
        PX, PY = phrases[x], phrases[y]
        f1 = _impl_str(X, Y)
        formula = f"(({f1}) & {X} & ~{Y})"
        nat = f"如果{PX}则{PY}，并且{PX}且非{PY}"
        return formula, nat, 3

class TB3(Template):
    def __init__(self): super().__init__("TB3", 2)
    def build(self, roles_idx, atoms, phrases):
        x, y = roles_idx
        X, Y = atoms[x], atoms[y]
        PX, PY = phrases[x], phrases[y]
        formula = f"(({X} & {Y}) & (~{X} || ~{Y}))"
        nat = f"{PX}且{PY}，并且非{PX}或者非{PY}"
        return formula, nat, 2

# ---- Class C (neither) templates ----

class TC1(Template):
    def __init__(self): super().__init__("TC1", 3)
    def build(self, roles_idx, atoms, phrases):
        x, y, z = roles_idx
        X, Y, Z = atoms[x], atoms[y], atoms[z]
        PX, PY, PZ = phrases[x], phrases[y], phrases[z]
        f1 = _impl_str(f"({X} & {Y})", Z)
        f2 = _impl_str(Z, f"({X} || {Y})")
        formula = f"({f1}) & ({f2})"
        nat = f"如果{PX}且{PY}则{PZ}，并且如果{PZ}则{PX}或者{PY}"
        return formula, nat, 2

class TC2(Template):
    def __init__(self): super().__init__("TC2", 3)
    def build(self, roles_idx, atoms, phrases):
        x, y, z = roles_idx
        X, Y, Z = atoms[x], atoms[y], atoms[z]
        PX, PY, PZ = phrases[x], phrases[y], phrases[z]
        f1 = _impl_str(X, Y)
        f2 = _impl_str(Y, Z)
        f3 = _impl_str(Z, X)
        formula = f"({f1}) & ({f2}) & ({f3})"
        nat = f"如果{PX}则{PY}，并且如果{PY}则{PZ}，并且如果{PZ}则{PX}"
        return formula, nat, 3

class TC3(Template):
    def __init__(self): super().__init__("TC3", 2)
    def build(self, roles_idx, atoms, phrases):
        x, y = roles_idx
        X, Y = atoms[x], atoms[y]
        PX, PY = phrases[x], phrases[y]
        f1 = f"({X} || {Y})"
        f2 = _impl_str(f"~{X}", Y)
        formula = f"({f1}) & ({f2})"
        nat = f"{PX}或者{PY}，并且如果非{PX}则{PY}"
        return formula, nat, 2

class TC4(Template):
    def __init__(self): super().__init__("TC4", 3)
    def build(self, roles_idx, atoms, phrases):
        x, y, z = roles_idx
        X, Y, Z = atoms[x], atoms[y], atoms[z]
        PX, PY, PZ = phrases[x], phrases[y], phrases[z]
        f1 = _iff_str(X, Y)
        f2 = _impl_str(f"~{Y}", Z)
        formula = f"({f1}) & ({f2})"
        nat = f"{PX}当且仅当{PY}，并且如果非{PY}则{PZ}"
        return formula, nat, 2

_TEMPLATES: Dict[str, List[Template]] = {
    "A": [TA1(), TA3()],
    "B": [TB2(), TB3()],
    "C": [TC1(), TC2(), TC3(), TC4()],
}

# -----------------------------
# Classification utilities
# -----------------------------

def _extract_atom_names(formula: str) -> List[str]:
    names = sorted(set(re.findall(r"p\d+", formula)))
    return names

def _expand_binary_once(s: str, token: str, builder) -> str:
    i = s.find(token)
    if i < 0:
        return s
    j = i - 1
    while j >= 0 and s[j].isspace():
        j -= 1
    if j < 0 or s[j] != ')':
        return s
    depth = 1
    k = j - 1
    while k >= 0 and depth > 0:
        if s[k] == ')':
            depth += 1
        elif s[k] == '(':
            depth -= 1
        k -= 1
    if depth != 0:
        return s
    left_start = k + 1
    left_end = j
    left = s[left_start + 1:left_end]

    m = i + len(token)
    while m < len(s) and s[m].isspace():
        m += 1
    if m >= len(s) or s[m] != '(':
        return s
    depth = 1
    n = m + 1
    while n < len(s) and depth > 0:
        if s[n] == '(':
            depth += 1
        elif s[n] == ')':
            depth -= 1
        n += 1
    if depth != 0:
        return s
    right_start = m
    right_end = n - 1
    right = s[right_start + 1:right_end]

    replacement = builder(left, right)
    return s[:left_start] + replacement + s[right_end + 1:]

def _expand_impl_once(s: str) -> str:
    return _expand_binary_once(
        s, "=::>",
        lambda left, right: f"((~({left})) || ({right}))"
    )

def _expand_iff_once(s: str) -> str:
    return _expand_binary_once(
        s, "<=>",
        lambda left, right: f"((({left}) & ({right})) || ((~({left})) & (~({right}))))"
    )

def _eval_formula(formula: str, assignment: Dict[str, bool]) -> bool:
    f = formula
    while True:
        new_f = _expand_impl_once(f)
        new_f2 = _expand_iff_once(new_f)
        if new_f2 == f:
            break
        f = new_f2

    f = f.replace("~", " not ")
    f = f.replace("&", " and ").replace("||", " or ")

    env = {k: bool(v) for k, v in assignment.items()}
    return bool(eval(f, {"__builtins__": None}, env))

def _classify_formula(formula: str) -> str:
    atoms = _extract_atom_names(formula)
    if not atoms:
        val = _eval_formula(formula, {})
        return "A" if val else "B"
    results = []
    total = 1 << len(atoms)
    for mask in range(total):
        assign = {}
        for i, name in enumerate(atoms):
            assign[name] = bool((mask >> i) & 1)
        results.append(_eval_formula(formula, assign))
    if all(results):
        return "A"
    if not any(results):
        return "B"
    return "C"

def count_true_assignments(formula: str) -> int:
    atoms = _extract_atom_names(formula)
    if not atoms:
        return 1 if _eval_formula(formula, {}) else 0
    total = 1 << len(atoms)
    cnt = 0
    for mask in range(total):
        assign = {}
        for i, name in enumerate(atoms):
            assign[name] = bool((mask >> i) & 1)
        if _eval_formula(formula, assign):
            cnt += 1
    return int(cnt)

def _choose_roles(rng: random.Random, k: int, need: int) -> Tuple[int, ...]:
    if need > k:
        picks = list(range(k))
        while len(picks) < need:
            picks.append(rng.randrange(0, k))
        return tuple(picks[:need])
    return tuple(rng.sample(range(k), need))

def choose_class(seed: int) -> str:
    rng = random.Random(int(seed) ^ 0x5A5A5A5A)
    return rng.choice(["A", "B", "C"])

# -----------------------------
# Pack cache
# -----------------------------
_PACK_CACHE: Dict[Tuple[Tuple[str, ...], Tuple[str, ...], str, int], Tuple[str, str, int, List[Tuple[str, str, str]], str]] = {}

def _has_trivial_pattern(formula: str) -> bool:
    s = re.sub(r"\s+", "", formula)
    if re.search(r"p\d+&~p\d+", s) or re.search(r"~p\d+&p\d+", s):
        return True
    if re.search(r"p\d+\|\|~p\d+", s) or re.search(r"~p\d+\|\|p\d+", s):
        return True
    if re.search(r"\(p\d+\)=::>\(p\d+\)", s):
        for m in re.finditer(r"\((p\d+)\)=::>\((p\d+)\)", s):
            if m.group(1) == m.group(2):
                return True
    if re.search(r"\(p\d+\)<=>\(p\d+\)", s):
        for m in re.finditer(r"\((p\d+)\)<=>\((p\d+)\)", s):
            if m.group(1) == m.group(2):
                return True
    if re.search(r"\(p\d+\)<=>\(~(p\d+)\)", s):
        for m in re.finditer(r"\((p\d+)\)<=>\((~(p\d+))\)", s):
            if m.group(1) == m.group(2):
                return True
    return False

# -----------------------------
# Rule pack builder (2 or 3 parts)
# -----------------------------

def _build_pack_instance(atoms: List[str], phrases: List[str], target: str, seed: int) -> Tuple[str, str, int]:
    key = (tuple(atoms), tuple(phrases), str(target), int(seed))
    if key in _PACK_CACHE:
        f, nat, c, _, _ = _PACK_CACHE[key]
        return f, nat, c

    rng = random.Random(int(seed) ^ 0xA1B2C3D4)
    attempts = 2048
    for _ in range(attempts):
        pack_len = rng.choice([2, 3])
        outer_op = rng.choice(["&", "||"])
        parts: List[Tuple[str, str, str]] = []
        clauses: List[int] = []
        nat_set = set()
        allowed_classes = ["A", "C"] if outer_op == "&" else ["B", "C"]

        ok = True
        for _i in range(pack_len):
            part_class = rng.choice(allowed_classes)
            templates = _TEMPLATES[part_class]
            built = False
            for _t in range(48):
                tpl = rng.choice(templates)
                roles = _choose_roles(rng, len(atoms), tpl.roles)
                f_i, nat_i, c_i = tpl.build(roles, atoms, phrases)
                if _has_trivial_pattern(f_i):
                    continue
                if nat_i in nat_set:
                    continue
                nat_set.add(nat_i)
                parts.append((f_i, nat_i, part_class))
                clauses.append(c_i)
                built = True
                break
            if not built:
                ok = False
                break
        if not ok or len(parts) != pack_len:
            continue

        chain_parts = [p[0] for p in parts]
        formula = _join_formula(chain_parts, outer_op)
        if _has_trivial_pattern(formula):
            continue

        label = _classify_formula(formula)
        if label == target:
            if outer_op == "&":
                if pack_len == 2:
                    nat = f"以下各句同时为真：{parts[0][1]}；{parts[1][1]}"
                else:
                    nat = f"以下各句同时为真：{parts[0][1]}；{parts[1][1]}；{parts[2][1]}"
                clause_count = sum(int(x) for x in clauses)
            else:
                if pack_len == 2:
                    nat = f"以下各句至少有一句为真：{parts[0][1]}；{parts[1][1]}"
                else:
                    nat = f"以下各句至少有一句为真：{parts[0][1]}；{parts[1][1]}；{parts[2][1]}"
                clause_count = max(1, pack_len)
            _PACK_CACHE[key] = (formula, nat, clause_count, parts, outer_op)
            return formula, nat, clause_count

    # Fallback to 2 parts
    for _ in range(4096):
        outer_op = rng.choice(["&", "||"])
        allowed_classes = ["A", "C"] if outer_op == "&" else ["B", "C"]
        parts: List[Tuple[str, str, str]] = []
        nat_set = set()
        clauses: List[int] = []
        ok = True
        for _i in range(2):
            part_class = rng.choice(allowed_classes)
            templates = _TEMPLATES[part_class]
            built = False
            for _t in range(64):
                tpl = rng.choice(templates)
                roles = _choose_roles(rng, len(atoms), tpl.roles)
                f_i, nat_i, c_i = tpl.build(roles, atoms, phrases)
                if _has_trivial_pattern(f_i):
                    continue
                if nat_i in nat_set:
                    continue
                nat_set.add(nat_i)
                parts.append((f_i, nat_i, part_class))
                clauses.append(c_i)
                built = True
                break
            if not built:
                ok = False
                break
        if not ok or len(parts) != 2:
            continue
        chain_parts = [p[0] for p in parts]
        formula = _join_formula(chain_parts, outer_op)
        if _has_trivial_pattern(formula):
            continue
        if _classify_formula(formula) == target:
            if outer_op == "&":
                nat = f"以下各句同时为真：{parts[0][1]}；{parts[1][1]}"
                clause_count = sum(int(x) for x in clauses)
            else:
                nat = f"以下各句至少有一句为真：{parts[0][1]}；{parts[1][1]}"
                clause_count = 2
            _PACK_CACHE[key] = (formula, nat, clause_count, parts, outer_op)
            return formula, nat, clause_count

    raise RuntimeError("无法构造满足目标分类的多分组规则包，请更换种子重试")

def _build_template_instance(atoms: List[str], phrases: List[str], target: str, seed: int) -> Tuple[str, str, int]:
    rng = random.Random(int(seed) ^ 0x13579BDF)
    templates = _TEMPLATES[target]
    for _ in range(64):
        tpl = rng.choice(templates)
        roles = _choose_roles(rng, len(atoms), tpl.roles)
        formula, nat, clauses = tpl.build(roles, atoms, phrases)
        if _has_trivial_pattern(formula):
            continue
        label = _classify_formula(formula)
        if label == target:
            return formula, nat, clauses
    tpl = rng.choice(templates)
    roles = _choose_roles(rng, len(atoms), tpl.roles)
    formula, nat, clauses = tpl.build(roles, atoms, phrases)
    return formula, nat, clauses

def build_statement_seed(atoms: List[str], phrases: List[str], target: str, seed: int) -> str:
    formula, nat, _ = _build_template_instance(atoms, phrases, target, seed)
    return nat

def clause_count_by_seed(atoms: List[str], phrases: List[str], target: str, seed: int) -> int:
    _, _, c = _build_template_instance(atoms, phrases, target, seed)
    return int(c)

# -----------------------------
# Operator style selection and rendering
# -----------------------------

def choose_token_style(seed: int) -> Dict[str, str]:
    return {"name": "style1", "neg": "~", "and": "&", "or": "||", "impl": "=::>", "iff": "<=>" }

def render_operator_guide(style: Dict[str, str]) -> str:
    return (
        f"使用 {style['neg']} 表示否定、{style['and']} 表示合取、{style['or']} 表示析取、"
        f"{style['impl']} 表示蕴含、{style['iff']} 表示当且仅当；"
        f"二元连接符左右各保留一个空格；否定符后不加空格且若否定对象为复合式须用括号包裹；"
        f"蕴含与当且仅当的两个操作数必须各用一对括号包裹；"
        f"分组 S1、S2、S3 整体保留括号；"
        f"遵循优先级与左结合规则并在此前提下分组内部仅保留必要括号"
    )

def _style_replace(formula: str, style: Dict[str, str]) -> str:
    g = formula
    g = g.replace("<=>", style["iff"])
    g = g.replace("=::>", style["impl"])
    g = g.replace("||", style["or"])
    g = g.replace("&", style["and"])
    g = g.replace("~", style["neg"])
    return g

# -----------------------------
# Complexity estimation
# -----------------------------

def _count_ops(formula: str) -> Dict[str, int]:
    return {
        "neg": formula.count("~"),
        "and": formula.count("&"),
        "or": formula.count("||"),
        "impl": formula.count("=::>"),
        "iff": formula.count("<=>"),
        "paren": formula.count("(") + formula.count(")")
    }

def compute_complexity_bonus(atoms: List[str], phrases: List[str], target: str, seed: int) -> int:
    f, _, c = _build_pack_instance(atoms, phrases, target, seed)
    ops = _count_ops(f)
    score = c
    score += ops["impl"] * 2
    score += ops["iff"] * 3
    score += ops["neg"] * 1
    score += ops["and"] + ops["or"]
    return int(max(1, score))

# -----------------------------
# Deterministic formula parsing for validation
# -----------------------------

def _split_top_level(s: str) -> Tuple[Optional[str], Optional[str], Optional[str]]:
    s = _strip_outer_parentheses(s)
    depth = 0
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif depth == 0:
            if s.startswith("||", i):
                left = s[:i].strip()
                right = s[i+2:].strip()
                return "||", _strip_outer_parentheses(left), _strip_outer_parentheses(right)
            elif ch == "&":
                left = s[:i].strip()
                right = s[i+1:].strip()
                return "&", _strip_outer_parentheses(left), _strip_outer_parentheses(right)
        i += 1
    return None, None, None

def _extract_chain_parts(formula: str) -> Tuple[Optional[str], List[str]]:
    op, left, right = _split_top_level(formula)
    if op is None or left is None or right is None:
        return None, [formula]
    parts: List[str] = []
    def _flatten(s: str):
        op2, l2, r2 = _split_top_level(s)
        if op2 == op and l2 is not None and r2 is not None:
            _flatten(l2)
            parts.append(r2)
        else:
            parts.append(s)
    _flatten(left)
    parts.append(right)
    return op, parts

# -----------------------------
# Answer composition and validation
# -----------------------------

def compose_answer_from_seed(atoms: List[str], target: str, seed: int, phrases: Optional[List[str]] = None) -> str:
    if phrases is None:
        phrases = assign_phrases(atoms, seed)
    formula = _formula_by_seed(atoms, phrases, target, seed)
    cls = _classify_formula(formula)
    return f"[[(a) {formula} ; (b) {cls}]]"

def validate_instance_seed(atoms: List[str], target: str, seed: int, phrases: Optional[List[str]] = None) -> bool:
    if phrases is None:
        phrases = assign_phrases(atoms, seed)
    formula = _formula_by_seed(atoms, phrases, target, seed)
    cls = _classify_formula(formula)
    return cls == target

def _formula_by_seed(atoms: List[str], phrases: List[str], target: str, seed: int) -> str:
    f, _, _ = _build_pack_instance(atoms, phrases, target, seed)
    return f

def compose_answer_from_pack(atoms: List[str], target: str, seed: int, phrases: Optional[List[str]], style: Dict[str, str]) -> str:
    if phrases is None:
        phrases = assign_phrases(atoms, seed)
    formula, _, _ = _build_pack_instance(atoms, phrases, target, seed)
    cls = _classify_formula(formula)
    styled = _style_replace(formula, style)
    return f"[[(a) {styled} ; (b) {cls}]]"

def compose_answer_strict(atoms: List[str], target: str, seed: int, phrases: Optional[List[str]], style: Dict[str, str]) -> str:
    if phrases is None:
        phrases = assign_phrases(atoms, seed)
    _build_pack_instance(atoms, phrases, target, seed)
    key = (tuple(atoms), tuple(phrases), str(target), int(seed))
    if key not in _PACK_CACHE:
        formula, _, _ = _build_pack_instance(atoms, phrases, target, seed)
        cls = _classify_formula(formula)
        styled = _style_replace(formula, style)
        return f"[[(a) {styled} ; (b) {cls}]]"
    _, _, _, parts, outer_op = _PACK_CACHE[key]
    chain_parts = [p[0] for p in parts]
    grouped = _join_with_groups(chain_parts, outer_op)
    cls = _classify_formula(grouped)
    styled = _style_replace(grouped, style)
    return f"[[(a) {styled} ; (b) {cls}]]"

def compose_answer_strict_ext(atoms: List[str], target: str, seed: int, phrases: Optional[List[str]], style: Dict[str, str]) -> str:
    if phrases is None:
        phrases = assign_phrases(atoms, seed)
    _build_pack_instance(atoms, phrases, target, seed)
    key = (tuple(atoms), tuple(phrases), str(target), int(seed))
    if key not in _PACK_CACHE:
        formula, _, _ = _build_pack_instance(atoms, phrases, target, seed)
        cls = _classify_formula(formula)
        tcnt = count_true_assignments(formula)
        styled = _style_replace(formula, style)
        return f"[[(a) {styled} ; (b) {cls} ; (c) {tcnt}]]"
    _, _, _, parts, outer_op = _PACK_CACHE[key]
    chain_parts = [p[0] for p in parts]
    grouped = _join_with_groups(chain_parts, outer_op)
    cls = _classify_formula(grouped)
    tcnt = count_true_assignments(grouped)
    styled = _style_replace(grouped, style)
    return f"[[(a) {styled} ; (b) {cls} ; (c) {tcnt}]]"

def validate_pack_seed(atoms: List[str], target: str, seed: int, phrases: Optional[List[str]], style: Dict[str, str]) -> bool:
    if phrases is None:
        phrases = assign_phrases(atoms, seed)
    formula, _, _ = _build_pack_instance(atoms, phrases, target, seed)
    cls = _classify_formula(formula)
    return cls == target

def validate_pack_and_uniqueness(atoms: List[str], target: str, seed: int, phrases: Optional[List[str]], style: Dict[str, str]) -> bool:
    if phrases is None:
        phrases = assign_phrases(atoms, seed)
    formula, _, _ = _build_pack_instance(atoms, phrases, target, seed)
    label = _classify_formula(formula)
    if label != target:
        return False

    base_T = count_true_assignments(formula)
    op, parts = _extract_chain_parts(formula)

    if op is None:
        neg_f = f"~({_strip_outer_parentheses(formula)})"
        neg_label = _classify_formula(neg_f)
        neg_T = count_true_assignments(neg_f)
        if neg_label != target or neg_T != base_T:
            return True
        if len(atoms) >= 1:
            a0 = atoms[0]
            tauto = f"({a0} || ~{a0})"
            contra = f"({a0} & ~{a0})"
            if _classify_formula(tauto) != target or count_true_assignments(tauto) != base_T:
                return True
            if _classify_formula(contra) != target or count_true_assignments(contra) != base_T:
                return True
        return False

    flipped_op = "||" if op == "&" else "&"
    flipped_formula = _join_formula(parts, flipped_op)
    if _classify_formula(flipped_formula) != target or count_true_assignments(flipped_formula) != base_T:
        return True

    for i in range(len(parts)):
        pert = parts[:]
        pert[i] = f"~({_strip_outer_parentheses(pert[i])})"
        f_pert = _join_formula(pert, op)
        if _classify_formula(f_pert) != target or count_true_assignments(f_pert) != base_T:
            return True

    if len(parts) >= 2:
        for i in range(len(parts)):
            pert = parts[:i] + parts[i+1:]
            f_pert = _join_formula(pert, op)
            if _classify_formula(f_pert) != target or count_true_assignments(f_pert) != base_T:
                return True

    if len(atoms) >= 1:
        a0 = atoms[0]
        tauto = f"({a0} || ~{a0})"
        contra = f"({a0} & ~{a0})"
        for i in range(len(parts)):
            pert_t = parts[:]
            pert_t[i] = tauto
            f_t = _join_formula(pert_t, op)
            if _classify_formula(f_t) != target or count_true_assignments(f_t) != base_T:
                return True
            pert_c = parts[:]
            pert_c[i] = contra
            f_c = _join_formula(pert_c, op)
            if _classify_formula(f_c) != target or count_true_assignments(f_c) != base_T:
                return True

    return False

# -----------------------------
# Coverage and final validation
# -----------------------------

def ensure_atoms_coverage(atoms: List[str], target: str, seed: int, phrases: Optional[List[str]], style: Dict[str, str]) -> bool:
    if phrases is None:
        phrases = assign_phrases(atoms, seed)
    formula, _, _ = _build_pack_instance(atoms, phrases, target, seed)
    used = set(_extract_atom_names(formula))
    if len(atoms) <= 2:
        threshold = min(2, len(atoms))
    else:
        threshold = min(3, len(atoms))
    if len(used) < threshold:
        return False
    op, parts = _extract_chain_parts(formula)
    seen_sets = set()
    for p in parts:
        s = tuple(sorted(set(_extract_atom_names(p))))
        if len(s) == 0:
            return False
        seen_sets.add(s)
    return len(seen_sets) >= min(2, len(parts))

def validate_final_constraints(atoms: List[str], target: str, seed: int, phrases: Optional[List[str]], style: Dict[str, str]) -> bool:
    return validate_pack_and_uniqueness(atoms, target, seed, phrases, style) and ensure_atoms_coverage(atoms, target, seed, phrases, style)

# -----------------------------
# Missing operators added to match YAML
# -----------------------------

def build_rulepack_seed(atoms: List[str], phrases: List[str], target: str, seed: int) -> str:
    _, nat, _ = _build_pack_instance(atoms, phrases, target, seed)
    return nat

def clause_count_by_pack(atoms: List[str], phrases: List[str], target: str, seed: int) -> str:
    _, _, c = _build_pack_instance(atoms, phrases, target, seed)
    return int(c)

def build_rulepack_struct_guide(atoms: List[str], phrases: List[str], target: str, seed: int, style: Dict[str, str]) -> str:
    _build_pack_instance(atoms, phrases, target, seed)
    key = (tuple(atoms), tuple(phrases), str(target), int(seed))
    if key not in _PACK_CACHE:
        _build_pack_instance(atoms, phrases, target, seed)
    _, _, _, parts, outer_op = _PACK_CACHE[key]
    op_token = style["and"] if outer_op == "&" else style["or"]
    s_texts: List[str] = []
    for i, (_fi, nat_i, _cls_i) in enumerate(parts):
        s_texts.append(f"S{i+1} 为 {nat_i}")
    if len(parts) == 1:
        skeleton = "(S1)"
    elif len(parts) == 2:
        skeleton = f"(S1 {op_token} S2)"
    else:
        skeleton = f"((S1 {op_token} S2) {op_token} S3)"
    guide = f"本题实例的外层括号骨架为 {skeleton}；" + "；".join(s_texts)
    return guide

def gen_example_answer(style: Dict[str, str]) -> str:
    canonical = "((p1) <=> (p2))"
    cls = _classify_formula(canonical)
    tcnt = count_true_assignments(canonical)
    example_formula = _style_replace(canonical, style)
    return f"示例 [[(a) {example_formula} ; (b) {cls} ; (c) {tcnt}]]"