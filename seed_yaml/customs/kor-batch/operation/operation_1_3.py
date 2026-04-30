# operation_1_7.py
# 自定义运算与求解函数集合（修订版）
# 变更要点：
# 1）op_window 规则在文本中明确给出允许结果的具体数值集合
# 2）运算定义文本不再重复“定义”，由题干统一引出
# 3）额外规则文本以中文分号拼接并以句号结尾，表达“所有条件同时满足”

from typing import List, Dict, Any
import random
import time

def sum_digits(n: int) -> int:
    n = abs(int(n))
    return sum(int(ch) for ch in str(n))

def digital_root(n: int) -> int:
    n = abs(int(n))
    while n >= 10:
        n = sum_digits(n)
    return n

def op_eval(cfg: Dict[str, Any], x: int, y: int) -> int:
    """
    根据 cfg['op_variant'] 与参数计算自定义二元运算的值。
    支持变体：
    v1: Sx + Sy + c
    v2: Sx + k * Sy + c
    v3: Sx + DRy + c
    v4: |Sx - Sy| + c
    """
    variant = cfg['op_variant']
    c = cfg.get('op_c', 0)
    if variant == 'v1':
        return sum_digits(x) + sum_digits(y) + c
    elif variant == 'v2':
        k = cfg.get('op_k', 2)
        return sum_digits(x) + k * sum_digits(y) + c
    elif variant == 'v3':
        return sum_digits(x) + digital_root(y) + c
    elif variant == 'v4':
        return abs(sum_digits(x) - sum_digits(y)) + c
    else:
        return sum_digits(x) + sum_digits(y) + c

def compute_A(cfg: Dict[str, Any]) -> int:
    a1, a2, a3, a4 = cfg['a1'], cfg['a2'], cfg['a3'], cfg['a4']
    pat = cfg['A_pattern']
    if pat == 'A0':
        left = op_eval(cfg, a1, a2)
        right = op_eval(cfg, a3, a4)
        return op_eval(cfg, left, right)
    elif pat == 'A1':
        left = op_eval(cfg, a1, a3)
        right = op_eval(cfg, a2, a4)
        return op_eval(cfg, left, right)
    else:  # 'A2'
        t = op_eval(cfg, a1, a2)
        t2 = op_eval(cfg, t, a3)
        return op_eval(cfg, t2, a4)

def compute_B_with_x(cfg: Dict[str, Any], x: int) -> int:
    b1, b2, b3 = cfg['b1'], cfg['b2'], cfg['b3']
    pat = cfg['B_pattern']
    if pat == 'B0':
        left = op_eval(cfg, b1, b2)
        right = op_eval(cfg, b3, x)
        return op_eval(cfg, left, right)
    elif pat == 'B1':
        left = op_eval(cfg, b1, x)
        right = op_eval(cfg, b2, b3)
        return op_eval(cfg, left, right)
    else:  # 'B2'
        t = op_eval(cfg, b2, b3)
        t2 = op_eval(cfg, t, x)
        return op_eval(cfg, b1, t2)

def make_A_text(cfg: Dict[str, Any]) -> str:
    a1, a2, a3, a4 = cfg['a1'], cfg['a2'], cfg['a3'], cfg['a4']
    ch = cfg['op_char']
    pat = cfg['A_pattern']
    if pat == 'A0':
        return f"左括号 {a1}{ch}{a2} 右括号 再与 左括号 {a3}{ch}{a4} 右括号 运算"
    elif pat == 'A1':
        return f"左括号 {a1}{ch}{a3} 右括号 再与 左括号 {a2}{ch}{a4} 右括号 运算"
    else:  # 'A2'
        return f"先对 左括号 {a1}{ch}{a2} 右括号 运算 再与 {a3} 运算 最后与 {a4} 运算"

def make_B_text(cfg: Dict[str, Any]) -> str:
    b1, b2, b3 = cfg['b1'], cfg['b2'], cfg['b3']
    ch = cfg['op_char']
    pat = cfg['B_pattern']
    if pat == 'B0':
        return f"左括号 {b1}{ch}{b2} 右括号 再与 左括号 {b3}{ch}X 右括号 运算"
    elif pat == 'B1':
        return f"左括号 {b1}{ch}X 右括号 再与 左括号 {b2}{ch}{b3} 右括号 运算"
    else:  # 'B2'
        return f"{b1} 再与 左括号 左括号 {b2}{ch}{b3} 右括号 {ch}X 右括号 运算"

def make_op_def_text(cfg: Dict[str, Any]) -> str:
    """
    输出为“x{ch}y 等于 …”风格，由题干统一引出“定义{op_name} x{ch}y 的规则如下”。
    不包含英文引号与花括号。
    """
    ch = cfg['op_char']
    variant = cfg['op_variant']
    c = cfg.get('op_c', 0)
    if variant == 'v1':
        return f"x{ch}y 等于 Sx 加 Sy 再加 {c} 其中 Sx 表示 x 的十进制数位和且只进行一次 Sy 表示 y 的十进制数位和且只进行一次"
    elif variant == 'v2':
        k = cfg.get('op_k', 2)
        return f"x{ch}y 等于 Sx 加 {k} 倍 Sy 再加 {c} 其中 Sx 表示 x 的十进制数位和且只进行一次 Sy 表示 y 的十进制数位和且只进行一次"
    elif variant == 'v3':
        return f"x{ch}y 等于 Sx 加 Dy 再加 {c} 其中 Sx 表示 x 的十进制数位和且只进行一次 Dy 表示 y 的数位根即重复求数位和直到为一位数"
    else:  # 'v4'
        return f"x{ch}y 等于 Sx 与 Sy 的差的绝对值再加 {c} 其中 Sx Sy 分别表示一次性的十进制数位和"

def ones_digit(n: int) -> int:
    return abs(int(n)) % 10

def tens_digit(n: int) -> int:
    n = abs(int(n))
    return (n // 10) % 10

def build_constraints_for_x(cfg: Dict[str, Any], x_star: int) -> List[Dict[str, Any]]:
    """
    随机选取 2 至 3 条关于 X 的约束，均由 x_star 导出保证可满足。
    每条约束包含：
    - 'check': Callable[[int], bool]
    - 'text': str 中文描述（公开完整信息，避免隐含约束）
    """
    rules: List[Dict[str, Any]] = []
    candidates = [
        'mod_sum_digits',
        'ones_digit_set',
        'parity_with_b3',
        'dr_mod',
        'tens_digit_eq_or_set',
        'op_window'
    ]
    random.shuffle(candidates)
    pick_num = random.randint(2, 3)
    chosen = candidates[:pick_num]

    # 规则1：sum_digits(X) mod m = r
    if 'mod_sum_digits' in chosen:
        m = random.choice([2, 3, 4, 5])
        r = sum_digits(x_star) % m
        def check_mod(x: int, mm=m, rr=r) -> bool:
            return sum_digits(x) % mm == rr
        text = f"X 的数位和模 {m} 的余数为 {r}"
        rules.append({'check': check_mod, 'text': text})

    # 规则2：ones_digit(X) ∈ {d1, d2}
    if 'ones_digit_set' in chosen:
        d1 = ones_digit(x_star)
        candidates_digits = [d for d in range(10) if d != d1]
        d2 = random.choice(candidates_digits)
        allowed = {d1, d2}
        def check_ones(x: int, allow=allowed) -> bool:
            return ones_digit(x) in allow
        text = f"X 的个位数字为 {d1} 或 {d2}"
        rules.append({'check': check_ones, 'text': text})

    # 规则3：parity of X + b3
    if 'parity_with_b3' in chosen:
        want_even = ((x_star + cfg['b3']) % 2 == 0)
        def check_parity(x: int, want_even_=want_even, b3_=cfg['b3']) -> bool:
            return ((x + b3_) % 2 == 0) == want_even_
        text = f"X 与 {cfg['b3']} 的和为{'偶数' if want_even else '奇数'}"
        rules.append({'check': check_parity, 'text': text})

    # 规则4：digital_root(X) mod m = r
    if 'dr_mod' in chosen:
        m = random.choice([2, 3, 9])
        r = digital_root(x_star) % m
        def check_dr_mod(x: int, mm=m, rr=r) -> bool:
            return digital_root(x) % mm == rr
        text = f"X 的数位根模 {m} 的余数为 {r}"
        rules.append({'check': check_dr_mod, 'text': text})

    # 规则5：tens_digit equals or in set
    if 'tens_digit_eq_or_set' in chosen:
        t = tens_digit(x_star)
        alt = random.choice([d for d in range(10) if d != t])
        if random.choice([True, False]):
            def check_tens_eq(x: int, tt=t) -> bool:
                return tens_digit(x) == tt
            text = f"X 的十位数字等于 {t}"
            rules.append({'check': check_tens_eq, 'text': text})
        else:
            allowed = {t, alt}
            def check_tens_in(x: int, allow=allowed) -> bool:
                return tens_digit(x) in allow
            text = f"X 的十位数字为 {t} 或 {alt}"
            rules.append({'check': check_tens_in, 'text': text})

    # 规则6：op_eval(X, b2) 属于公开的离散集合
    if 'op_window' in chosen:
        base = op_eval(cfg, x_star, cfg['b2'])
        # 固定选择三个偏移，确保文本与校验一致且无需记忆窗口机制
        offsets = sorted(random.sample([-2, -1, 0, 1, 2], 3))
        window_vals = sorted({base + off for off in offsets})
        def check_op_window(x: int, wset=set(window_vals), b2_=cfg['b2']) -> bool:
            return op_eval(cfg, x, b2_) in wset
        # 明确公开允许集合的三个具体数值
        text = f"以 X 与 {cfg['b2']} 进行该自定义运算的结果只能取以下三个数之一：{window_vals[0]}、{window_vals[1]}、{window_vals[2]}"
        rules.append({'check': check_op_window, 'text': text})

    return rules

def constraints_text(rules: List[Dict[str, Any]]) -> str:
    if not rules:
        return "除取值范围与等式外无其他附加条件"
    parts = [r['text'] for r in rules]
    return "此外 X 还需满足以下所有条件：" + "；".join(parts) + "。"

def find_all_solutions_cfg(cfg: Dict[str, Any]) -> List[int]:
    start_t = time.time()
    time_limit = float(cfg.get('time_limit_sec', 180.0))
    A_val = compute_A(cfg)
    x_min, x_max = int(cfg['x_min']), int(cfg['x_max'])
    target_sum = int(cfg['target_sum'])
    rules: List[Dict[str, Any]] = cfg.get('x_rules', [])
    sols: List[int] = []
    for X in range(x_min, x_max + 1):
        if time.time() - start_t > time_limit:
            return []
        if not all(r['check'](X) for r in rules):
            continue
        B_val = compute_B_with_x(cfg, X)
        if A_val + B_val == target_sum:
            sols.append(X)
            if len(sols) > 1:
                break
    return sols

def validate_unique(cfg: Dict[str, Any], ans: int) -> bool:
    sols = find_all_solutions_cfg(cfg)
    return len(sols) == 1 and sols[0] == int(ans)

def get_unique_answer(cfg: Dict[str, Any]) -> int:
    sols = find_all_solutions_cfg(cfg)
    if len(sols) != 1:
        raise ValueError('Instance not unique')
    return sols[0]

# 兼容旧版函数（未在 YAML 使用）
def star_op(x: int, y: int) -> int:
    return sum_digits(x) + sum_digits(y) + 1

def compute_B(b1: int, b2: int, b3: int, x: int) -> int:
    left = star_op(b1, b2)
    right = star_op(b3, x)
    return star_op(left, right)

def find_all_solutions(a1: int, a2: int, a3: int, a4: int,
                       b1: int, b2: int, b3: int,
                       x_min: int, x_max: int, target_sum: int) -> List[int]:
    A = star_op(star_op(a1, a2), star_op(a3, a4))
    sols = []
    for X in range(int(x_min), int(x_max) + 1):
        B = compute_B(b1, b2, b3, X)
        if A + B == target_sum:
            sols.append(X)
    return sols

def generate_unique_instance() -> Dict[str, Any]:
    """
    逆向生成一组参数，保证在 [x_min, x_max] 内 A+B=target_sum 对 X 有唯一解。
    返回字典包含：
    a1,a2,a3,a4,b1,b2,b3,x_min,x_max,x_star,target_sum,op_variant,op_c,op_k,op_name,op_char,op_def_text,A_text,B_text,x_rules,extra_rules_text,rules_num,time_limit_sec
    """
    op_name_pool = ['星运算', '钻运算', '三角运算', '圈运算']
    op_char_pool = ['※', '◆', '△', '⊕']
    A_patterns = ['A0', 'A1', 'A2']
    B_patterns = ['B0', 'B1', 'B2']

    for _ in range(20000):
        op_variant = random.choice(['v1', 'v2', 'v3', 'v4'])
        op_name = random.choice(op_name_pool)
        op_char = random.choice(op_char_pool)
        cfg: Dict[str, Any] = {
            'op_variant': op_variant,
            'op_name': op_name,
            'op_char': op_char,
        }
        if op_variant == 'v1':
            cfg['op_c'] = random.choice([0, 1, 2])
        elif op_variant == 'v2':
            cfg['op_k'] = random.choice([2, 3])
            cfg['op_c'] = random.choice([0, 1])
        elif op_variant == 'v3':
            cfg['op_c'] = random.choice([0, 1])
        elif op_variant == 'v4':
            cfg['op_c'] = random.choice([0, 1, 2])

        a1 = random.randint(10, 999)
        a2 = random.randint(10, 999)
        a3 = random.randint(10, 999)
        a4 = random.randint(10, 999)
        b1 = random.randint(10, 999)
        b2 = random.randint(10, 999)
        b3 = random.randint(10, 999)

        cfg.update({'a1': a1, 'a2': a2, 'a3': a3, 'a4': a4,
                    'b1': b1, 'b2': b2, 'b3': b3})

        cfg['A_pattern'] = random.choice(A_patterns)
        cfg['B_pattern'] = random.choice(B_patterns)

        x_min = random.randint(1, 250)
        span = random.randint(24, 80)
        x_max = x_min + span
        cfg.update({'x_min': x_min, 'x_max': x_max})

        x_star = random.randint(x_min, x_max)
        cfg['x_star'] = x_star

        A_val = compute_A(cfg)
        target_sum = A_val + compute_B_with_x(cfg, x_star)
        cfg['target_sum'] = target_sum

        cfg['time_limit_sec'] = random.choice([30.0, 60.0, 90.0, 120.0])

        x_rules = build_constraints_for_x(cfg, x_star)
        cfg['x_rules'] = x_rules
        cfg['extra_rules_text'] = constraints_text(x_rules)
        cfg['rules_num'] = len(x_rules)

        cfg['op_def_text'] = make_op_def_text(cfg)
        cfg['A_text'] = make_A_text(cfg)
        cfg['B_text'] = make_B_text(cfg)

        sols = find_all_solutions_cfg(cfg)
        if len(sols) == 1 and sols[0] == x_star:
            return cfg

    raise RuntimeError('Failed to generate a unique instance')

def extract(cfg: Dict[str, Any], key: str) -> Any:
    return cfg[key]