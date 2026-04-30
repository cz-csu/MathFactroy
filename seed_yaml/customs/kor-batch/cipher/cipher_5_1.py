# filename: cipher_5_5.py
import random
import string
from typing import Optional, List, Dict, Any, Tuple

# ----------------------------
# Low-level primitive ciphers
# ----------------------------
def affine_encrypt(plaintext: str, A: int, B: int, alphabet: Optional[str] = None) -> str:
    if alphabet is None:
        alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    m = len(alphabet)
    idx = {ch: i for i, ch in enumerate(alphabet)}
    out: List[str] = []
    for ch in plaintext:
        if ch in idx:
            x = idx[ch]
            y = (A * x + B) % m
            out.append(alphabet[y])
        else:
            out.append(ch)
    return "".join(out)

def rot_shift(plaintext: str, S: int, alphabet: Optional[str] = None) -> str:
    if alphabet is None:
        alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    m = len(alphabet)
    idx = {ch: i for i, ch in enumerate(alphabet)}
    out: List[str] = []
    for ch in plaintext:
        if ch in idx:
            x = idx[ch]
            y = (x + S) % m
            out.append(alphabet[y])
        else:
            out.append(ch)
    return "".join(out)

def mirror_substitution(s: str, alphabet: Optional[str] = None) -> str:
    if alphabet is None:
        alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    m = len(alphabet)
    idx = {ch: i for i, ch in enumerate(alphabet)}
    out: List[str] = []
    for ch in s:
        if ch in idx:
            x = idx[ch]
            y = m - 1 - x
            out.append(alphabet[y])
        else:
            out.append(ch)
    return "".join(out)

def reverse_text(s: str) -> str:
    return s[::-1]

def block_rotate(s: str, k: int, direction: str = "right", steps: int = 1) -> str:
    if k <= 0:
        return s
    blocks: List[str] = [s[i:i + k] for i in range(0, len(s), k)]
    n = len(blocks)
    if n <= 1:
        return s
    steps = steps % n
    if steps == 0:
        return "".join(blocks)
    if direction == "right":
        new_blocks = blocks[-steps:] + blocks[:-steps]
    else:
        new_blocks = blocks[steps:] + blocks[:steps]
    return "".join(new_blocks)

def swap_halves(s: str) -> str:
    n = len(s)
    if n <= 1:
        return s
    half = n // 2
    if n % 2 == 0:
        return s[half:] + s[:half]
    else:
        return s[half+1:] + s[half] + s[:half]

def chunk_reverse(s: str, k: int) -> str:
    if k <= 0:
        return s
    out: List[str] = []
    for i in range(0, len(s), k):
        seg = s[i:i+k]
        out.append(seg[::-1])
    return "".join(out)

def pipeline_encrypt(plaintext: str, S: int, A: int, B: int, alphabet: Optional[str] = None) -> str:
    after_rot = rot_shift(plaintext, S, alphabet=alphabet)
    return affine_encrypt(after_rot, A, B, alphabet=alphabet)

# ----------------------------
# Plan generation and executor
# ----------------------------
def choose_affine_A() -> int:
    valid = [1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25]
    return random.choice(valid)

def randint_incl(lo: int, hi: int) -> int:
    return random.randint(lo, hi)

def _random_positional_step() -> Dict[str, Any]:
    op = random.choice(["reverse", "block_rotate", "swap_halves", "chunk_reverse"])
    if op == "reverse":
        return {"op": "reverse"}
    if op == "block_rotate":
        return {"op": "block_rotate", "k": randint_incl(2, 6), "direction": random.choice(["left", "right"]), "steps": randint_incl(1, 3)}
    if op == "swap_halves":
        return {"op": "swap_halves"}
    return {"op": "chunk_reverse", "k": randint_incl(2, 6)}

def generate_ops_plan() -> Dict[str, Any]:
    # Ensure at least one letter-substitution step exists
    base = random.choice(["rot", "affine"])
    steps: List[Dict[str, Any]] = []
    if base == "rot":
        steps.append({"op": "rot", "S": randint_incl(1, 25)})
    else:
        steps.append({"op": "affine", "A": choose_affine_A(), "B": randint_incl(0, 25)})

    candidates = ["rot", "affine", "mirror", "reverse", "block_rotate", "swap_halves", "chunk_reverse"]
    extra_count = randint_incl(2, 4)
    for _ in range(extra_count):
        op = random.choice(candidates)
        if op == "rot":
            steps.append({"op": "rot", "S": randint_incl(1, 25)})
        elif op == "affine":
            steps.append({"op": "affine", "A": choose_affine_A(), "B": randint_incl(0, 25)})
        elif op == "mirror":
            steps.append({"op": "mirror"})
        elif op == "reverse":
            steps.append({"op": "reverse"})
        elif op == "block_rotate":
            k = randint_incl(2, 6)
            direction = random.choice(["left", "right"])
            t = randint_incl(1, 3)
            steps.append({"op": "block_rotate", "k": k, "direction": direction, "steps": t})
        elif op == "swap_halves":
            steps.append({"op": "swap_halves"})
        elif op == "chunk_reverse":
            k = randint_incl(2, 6)
            steps.append({"op": "chunk_reverse", "k": k})

    has_positional = any(st["op"] in {"reverse", "block_rotate", "swap_halves", "chunk_reverse"} for st in steps)
    if not has_positional:
        steps.append(_random_positional_step())

    return {"steps": steps}

def run_pipeline(plaintext: str, ops_plan: Dict[str, Any]) -> str:
    s = plaintext
    for st in ops_plan.get("steps", []):
        op = st.get("op")
        if op == "rot":
            s = rot_shift(s, st["S"])
        elif op == "affine":
            s = affine_encrypt(s, st["A"], st["B"])
        elif op == "mirror":
            s = mirror_substitution(s)
        elif op == "reverse":
            s = reverse_text(s)
        elif op == "block_rotate":
            s = block_rotate(s, st["k"], st.get("direction", "right"), st.get("steps", 1))
        elif op == "swap_halves":
            s = swap_halves(s)
        elif op == "chunk_reverse":
            s = chunk_reverse(s, st["k"])
        else:
            s = s
    return s

# ----------------------------
# Letter-only and position-only
# ----------------------------
def compose_affine(a1: int, b1: int, a2: int, b2: int, m: int = 26) -> Tuple[int, int]:
    a = (a2 * a1) % m
    b = (a2 * b1 + b2) % m
    return a, b

def collapse_affine_params(ops_plan: Dict[str, Any], m: int = 26) -> Tuple[int, int]:
    a_net, b_net = 1, 0
    for st in ops_plan.get("steps", []):
        op = st.get("op")
        if op == "rot":
            a_net, b_net = compose_affine(a_net, b_net, 1, st["S"], m)
        elif op == "affine":
            a_net, b_net = compose_affine(a_net, b_net, st["A"], st["B"], m)
        elif op == "mirror":
            a_net, b_net = compose_affine(a_net, b_net, 25, 25, m)
        else:
            pass
    return a_net, b_net

def run_substitution_only(plaintext: str, ops_plan: Dict[str, Any]) -> str:
    s = plaintext
    for st in ops_plan.get("steps", []):
        op = st.get("op")
        if op == "rot":
            s = rot_shift(s, st["S"])
        elif op == "affine":
            s = affine_encrypt(s, st["A"], st["B"])
        elif op == "mirror":
            s = mirror_substitution(s)
        else:
            pass
    return s

def run_positional_only(s: str, ops_plan: Dict[str, Any]) -> str:
    out = s
    for st in ops_plan.get("steps", []):
        op = st.get("op")
        if op == "reverse":
            out = reverse_text(out)
        elif op == "block_rotate":
            out = block_rotate(out, st["k"], st.get("direction", "right"), st.get("steps", 1))
        elif op == "swap_halves":
            out = swap_halves(out)
        elif op == "chunk_reverse":
            out = chunk_reverse(out, st["k"])
        else:
            pass
    return out

# ----------------------------
# Index permutation (position stage)
# ----------------------------
def block_lengths(n: int, k: int) -> List[int]:
    return [min(k, n - i) for i in range(0, n, k)]

def block_rotate_mapping(n: int, k: int, direction: str, steps: int) -> List[int]:
    lengths = block_lengths(n, k)
    bcount = len(lengths)
    steps = steps % bcount if bcount > 0 else 0
    order = list(range(bcount))
    if bcount <= 1 or steps == 0:
        new_order = order
    else:
        if direction == "right":
            new_order = order[-steps:] + order[:-steps]
        else:
            new_order = order[steps:] + order[:steps]
    starts: List[int] = []
    acc = 0
    for idx in new_order:
        starts.append(acc)
        acc += lengths[idx]
    pos_of_block: Dict[int, int] = {}
    for pos, b in enumerate(new_order):
        pos_of_block[b] = starts[pos]
    f = [0] * n
    for i in range(n):
        b = min(i // k, bcount - 1)
        r = i - b * k
        if r >= lengths[b]:
            r = lengths[b] - 1
        new_i = pos_of_block[b] + r
        f[i] = new_i
    return f

def chunk_reverse_mapping(n: int, k: int) -> List[int]:
    f = [0] * n
    for i in range(n):
        base = (i // k) * k
        end = min(base + k, n)
        offset = i - base
        new_i = base + (end - base - 1 - offset)
        f[i] = new_i
    return f

def swap_halves_mapping(n: int) -> List[int]:
    f = [0] * n
    half = n // 2
    if n % 2 == 0:
        for i in range(n):
            if i < half:
                f[i] = i + half
            else:
                f[i] = i - half
    else:
        mid = half
        for i in range(n):
            if i < mid:
                f[i] = mid + 1 + i
            elif i == mid:
                f[i] = mid
            else:
                f[i] = i - (mid + 1)
    return f

def index_permutation(n: int, ops_plan: Dict[str, Any]) -> List[int]:
    P = list(range(n))
    for st in ops_plan.get("steps", []):
        op = st.get("op")
        if op == "reverse":
            f = [n - 1 - i for i in range(n)]
        elif op == "block_rotate":
            f = block_rotate_mapping(n, st["k"], st.get("direction", "right"), st.get("steps", 1))
        elif op == "swap_halves":
            f = swap_halves_mapping(n)
        elif op == "chunk_reverse":
            f = chunk_reverse_mapping(n, st["k"])
        else:
            f = None
        if f is not None:
            P = [f[x] for x in P]
    return P

def positional_is_permutation(n: int, ops_plan: Dict[str, Any]) -> bool:
    P = index_permutation(n, ops_plan)
    return len(P) == n and sorted(P) == list(range(n))

# ----------------------------
# Utility helpers for YAML
# ----------------------------
def wrap_double_brackets(s: str) -> str:
    return "[[" + s + "]]"

def bracket_content(s: str) -> str:
    if len(s) >= 4 and s[:2] == '[[' and s[-2:] == ']]':
        return s[2:-2]
    return s

def is_all_upper_letters(s: str) -> bool:
    for ch in s:
        if ch < 'A' or ch > 'Z':
            return False
    return True

def str_len(s: str) -> int:
    return len(s)

def gen_upper_string(n: int) -> str:
    letters = string.ascii_uppercase
    return "".join(random.choices(letters, k=n))

def parse_int_list(s: str) -> List[int]:
    s = s.strip()
    if not s:
        return []
    parts = [p.strip() for p in s.split(",")]
    out: List[int] = []
    for p in parts:
        if p == "":
            continue
        if not (p.lstrip("-").isdigit()):
            return [-1]
        out.append(int(p))
    return out

def list_to_compact_bracketed(lst: List[int]) -> str:
    return "[[" + ",".join(str(x) for x in lst) + "]]"

# ----------------------------
# Uniqueness / bijection checker
# ----------------------------
def pipeline_is_bijection(ops_plan: Dict[str, Any]) -> bool:
    a_net, b_net = collapse_affine_params(ops_plan)
    if a_net % 2 == 0:
        return False
    return True

# ----------------------------
# Human-readable rule text and examples
# ----------------------------
def plan_to_text(ops_plan: Dict[str, Any]) -> str:
    parts: List[str] = []
    steps = ops_plan.get("steps", [])
    for i, st in enumerate(steps, 1):
        op = st.get("op")
        if op == "rot":
            parts.append(f"步骤{i} 将每个字母在字母表中向后平移 {st['S']} 位 超出 Z 则从 A 继续 属于字母变换类")
        elif op == "affine":
            parts.append(f"步骤{i} 使用仿射加密公式 y 等于 A 乘以 x 加 B 对 26 取模 本题取 A 为 {st['A']} B 为 {st['B']} x 为字母在 A 到 Z 中的序号从 0 开始 属于字母变换类")
        elif op == "mirror":
            parts.append(f"步骤{i} 进行镜像映射 即 A 与 Z 对换 B 与 Y 对换 以此类推 属于字母变换类")
        elif op == "reverse":
            parts.append(f"步骤{i} 将整个字符串反转 属于位置变换类")
        elif op == "block_rotate":
            dir_cn = "向右" if st.get("direction", "right") == "right" else "向左"
            parts.append(f"步骤{i} 按每 {st['k']} 个字符为一块进行分块 不不足一块的不做填充 只改变分块顺序 将这些分块整体{dir_cn}轮转 {st['steps']} 次 块内字符顺序保持不变 属于位置变换类")
        elif op == "swap_halves":
            parts.append(f"步骤{i} 将字符串的前半段与后半段整体交换 若长度为奇数则中间字符保持原位 属于位置变换类")
        elif op == "chunk_reverse":
            parts.append(f"步骤{i} 以每 {st['k']} 个字符为一块 对每一块内部进行反转 最后一块长度不足时按实际长度反转 属于位置变换类")
    return " ".join(parts)

def plan_example_text(ops_plan: Dict[str, Any]) -> str:
    sample = "ABCD"
    out = run_pipeline(sample, ops_plan)
    return f"例如示例明文为 {sample} 则按上述步骤处理后的密文为 {out} 因此输出应为[[{out}]]"

def plan_example_substitution_text(ops_plan: Dict[str, Any]) -> str:
    sample = "ABCD"
    mid = run_substitution_only(sample, ops_plan)
    return f"例如示例明文为 {sample} 若仅执行字母变换类步骤 中间结果为 {mid} 因此该小问答案示例为[[{mid}]]"

def plan_example_permutation_text(ops_plan: Dict[str, Any]) -> str:
    n = 4
    P = index_permutation(n, ops_plan)
    compact = ",".join(str(x) for x in P)
    return f"例如示例长度为 {n} 若仅执行位置变换类步骤 索引从原始位置到最终位置的映射列表为 {compact} 因此该小问答案示例为[[{compact}]]"