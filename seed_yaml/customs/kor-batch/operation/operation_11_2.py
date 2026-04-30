# operation_11_6.py
from typing import List, Tuple
import math

def _power(base: int, exp: int) -> int:
    """
    幂运算遵循题目约定：
    - exp < 0 不允许（负指数不出现）
    - exp == 0 返回 1（k^0 = 1），但禁止 0^0
    - base == 0 且 exp > 0 返回 0（0^k = 0）
    - 其余情况使用标准整数幂（允许负底数的整数幂）
    """
    if exp < 0:
        raise ValueError('Negative exponent is not allowed.')
    if exp == 0:
        if base == 0:
            raise ValueError('0^0 is not allowed.')
        return 1
    if base == 0:
        return 0
    return base ** exp

def op_y(a: int, b: int) -> int:
    """
    定义运算 ¥：a¥b = a^b - b^a，遵循幂运算的题设约定。
    要求：不出现 0^0 或负指数。
    """
    return _power(a, b) - _power(b, a)

# ---------------- 安全性检查 ----------------

def _pair_safe(a: int, b: int) -> bool:
    """
    检查一对操作数是否安全：
    - 不触发 0^0 或负指数
    """
    try:
        _power(a, b)
        _power(b, a)
        return True
    except Exception:
        return False

# ---------------- 工具与隐式辅助变量 ----------------

def _sigma(n: int, m: int, p: int, q: int) -> int:
    """
    σ 定义：σ = gcd(n, m) + min(p, q)
    """
    return math.gcd(n, m) + min(p, q)

def _post_operand(n: int, m: int, p: int, q: int, post_choice: int) -> Tuple[int, str]:
    """
    根据 post_choice 选择后续调整右操作数与其标签：
    1 -> n
    2 -> m
    3 -> p
    4 -> q
    5 -> σ（如上定义）
    """
    if post_choice == 1:
        return n, f'{n}'
    elif post_choice == 2:
        return m, f'{m}'
    elif post_choice == 3:
        return p, f'{p}'
    elif post_choice == 4:
        return q, f'{q}'
    elif post_choice == 5:
        sig = _sigma(n, m, p, q)
        return sig, 'σ'
    else:
        raise ValueError('Unsupported post_choice.')

# ---------------- 尾项构造：返回 (label, value, a, b) ----------------

def _tails(n: int, m: int, p: int, q: int,
           include_pq: bool, include_qp: bool, include_1n: bool, include_m1: bool,
           include_np: bool, include_2m: bool) -> List[Tuple[str, int, int, int]]:
    """
    构造尾项（独立的安全项），固定顺序：
    - p¥q
    - q¥p
    - 1¥n
    - m¥1
    - n¥p
    - 2¥m
    返回四元组 (label, value, a, b) 便于安全校验
    """
    res: List[Tuple[str, int, int, int]] = []
    if include_pq:
        res.append((f'{p}¥{q}', op_y(p, q), p, q))
    if include_qp:
        res.append((f'{q}¥{p}', op_y(q, p), q, p))
    if include_1n:
        res.append((f'1¥{n}', op_y(1, n), 1, n))
    if include_m1:
        res.append((f'{m}¥1', op_y(m, 1), m, 1))
    if include_np:
        res.append((f'{n}¥{p}', op_y(n, p), n, p))
    if include_2m:
        res.append((f'2¥{m}', op_y(2, m), 2, m))
    return res

# ---------------- 通用表达式构造 ----------------

def _seed_value_and_label(n: int, m: int, p: int, q: int, seed_type: int) -> Tuple[int, str]:
    """
    返回起始中间值和其文案标签：
    - 1: n¥n  -> 0
    - 2: n¥1  -> n - 1  (>= 0)
    - 3: m¥1  -> m - 1  (>= 0)
    """
    if seed_type == 1:
        return op_y(n, n), f'{n}¥{n}'
    elif seed_type == 2:
        return op_y(n, 1), f'{n}¥1'
    elif seed_type == 3:
        return op_y(m, 1), f'{m}¥1'
    else:
        raise ValueError('Unsupported seed_type.')

def _second_arg_and_label(n: int, m: int, p: int, q: int, family: int, chain_len: int) -> Tuple[int, str]:
    """
    根据表达式家族与链控制选择第二步的右操作数 X：
    - family 1: 在 m 和 n 间选择（受 chain_len 奇偶影响）
    - family 2: 在 p 和 q 间选择（受 chain_len 值影响）
    - family 3: 在 q 和 p 间选择（受 chain_len 值影响）
    """
    if family == 1:
        x = m if (chain_len % 2 == 0) else n
        return x, f'{x}'
    elif family == 2:
        x = p if (chain_len == 2) else q
        return x, f'{x}'
    elif family == 3:
        x = q if (chain_len <= 3) else p
        return x, f'{x}'
    else:
        raise ValueError('Unsupported family.')

def _compute_general(n: int, m: int, p: int, q: int,
                     family: int, chain_len: int, seed_type: int,
                     include_pq: bool, include_qp: bool, include_1n: bool, include_m1: bool,
                     include_np: bool, include_2m: bool,
                     include_post: bool, post_choice: int) -> Tuple[int, List[int], List[str]]:
    """
    通用计算：
    - 中间值列表：依次 [seed, second, 若启用再接 post, 每一个尾项值...]
    - S 总值：若启用 post 用 post 后值，否则用 second 值；再加上尾项值求和
    - 标签列表：与中间值一一对应，形如 ['n¥n', '(n¥n)¥m', '((second 的绝对值取模 t))¥X', 'p¥q', ...]
    其中 post 步骤：
    - t = 5 + ((n + m) % 3)
    - r = abs(second_val) % t
    - 选择 X ∈ {n, m, p, q, σ}，σ = gcd(n, m) + min(p, q)
    - 计算 r¥X
    """
    # 起始项
    seed_val, seed_label = _seed_value_and_label(n, m, p, q, seed_type)
    # 第二步右操作数
    x, x_label = _second_arg_and_label(n, m, p, q, family, chain_len)
    # 第二步计算
    second_val = op_y(seed_val, x)
    second_label = f'({seed_label})¥{x_label}'

    labels: List[str] = [seed_label, second_label]
    inter: List[int] = [seed_val, second_val]

    # 可选第三步 post 调整
    use_val = second_val
    if include_post:
        t = 5 + ((n + m) % 3)
        r = abs(second_val) % t
        post_rhs, post_rhs_label = _post_operand(n, m, p, q, post_choice)
        post_val = op_y(r, post_rhs)
        post_label = f'(({second_label} 的绝对值取模 {t}))¥{post_rhs_label}'
        inter.append(post_val)
        labels.append(post_label)
        use_val = post_val

    # 尾项
    tail_items = _tails(n, m, p, q, include_pq, include_qp, include_1n, include_m1, include_np, include_2m)
    inter += [v for (_, v, _, _) in tail_items]
    labels += [lab for (lab, _, _, _) in tail_items]

    # 总值：用 use_val 加尾项值求和
    total = use_val + sum([v for (_, v, _, _) in tail_items])
    return total, inter, labels

def total_value_general(n: int, m: int, p: int, q: int,
                        family: int, chain_len: int, seed_type: int,
                        include_pq: bool, include_qp: bool, include_1n: bool, include_m1: bool,
                        include_np: bool, include_2m: bool,
                        include_post: bool, post_choice: int) -> int:
    """
    返回 S 的总值
    """
    total, _, _ = _compute_general(n, m, p, q, family, chain_len, seed_type,
                                   include_pq, include_qp, include_1n, include_m1,
                                   include_np, include_2m,
                                   include_post, post_choice)
    return total

def intermediates_general(n: int, m: int, p: int, q: int,
                          family: int, chain_len: int, seed_type: int,
                          include_pq: bool, include_qp: bool, include_1n: bool, include_m1: bool,
                          include_np: bool, include_2m: bool,
                          include_post: bool, post_choice: int) -> List[int]:
    """
    返回关键中间值列表（按顺序）
    """
    _, inter, _ = _compute_general(n, m, p, q, family, chain_len, seed_type,
                                   include_pq, include_qp, include_1n, include_m1,
                                   include_np, include_2m,
                                   include_post, post_choice)
    return inter

def valid_total_general(n: int, m: int, p: int, q: int,
                        family: int, chain_len: int, seed_type: int,
                        include_pq: bool, include_qp: bool, include_1n: bool, include_m1: bool,
                        include_np: bool, include_2m: bool,
                        include_post: bool, post_choice: int,
                        ans: int) -> bool:
    """
    校验总值：
    - 类型：ans 必须是整数
    - 安全性：所有用到的 op_y 的参数对均安全（含 post 步）
    - 复杂度下限：标签数量至少为 3（即包含 seed、second，且至少包含 post 或 1 个尾项）
    - 等值性：ans 等于 total_value_general 的结果
    """
    try:
        if not isinstance(ans, int):
            return False

        total, inter, labels = _compute_general(n, m, p, q, family, chain_len, seed_type,
                                                include_pq, include_qp, include_1n, include_m1,
                                                include_np, include_2m,
                                                include_post, post_choice)
        # 复杂度下限
        if len(labels) < 3:
            return False

        # 种子安全
        if seed_type == 1:
            if not _pair_safe(n, n):
                return False
        elif seed_type == 2:
            if not _pair_safe(n, 1):
                return False
        elif seed_type == 3:
            if not _pair_safe(m, 1):
                return False
        else:
            return False

        # 第二步安全：seed_val 与 X
        seed_val, _ = _seed_value_and_label(n, m, p, q, seed_type)
        x, _ = _second_arg_and_label(n, m, p, q, family, chain_len)
        if not _pair_safe(seed_val, x):
            return False

        # 第三步安全（若启用）
        if include_post:
            t = 5 + ((n + m) % 3)
            second_val = op_y(seed_val, x)
            r = abs(second_val) % t
            post_rhs, _ = _post_operand(n, m, p, q, post_choice)
            if not _pair_safe(r, post_rhs):
                return False

        # 尾项安全性
        tail_items = _tails(n, m, p, q, include_pq, include_qp, include_1n, include_m1, include_np, include_2m)
        for _, _, a, b in tail_items:
            if not _pair_safe(a, b):
                return False

        # 等值性
        return ans == total
    except Exception:
        return False

def valid_intermediates_general(n: int, m: int, p: int, q: int,
                                family: int, chain_len: int, seed_type: int,
                                include_pq: bool, include_qp: bool, include_1n: bool, include_m1: bool,
                                include_np: bool, include_2m: bool,
                                include_post: bool, post_choice: int,
                                ans_list: List[int]) -> bool:
    """
    校验中间值列表：
    - 类型与结构：必须是 int 列表，长度与期望一致
    - 等值性：与 intermediates_general 完全一致
    - 安全性与复杂度下限：复用 valid_total_general 校验
    """
    try:
        if not isinstance(ans_list, list):
            return False
        if any(not isinstance(x, int) for x in ans_list):
            return False

        expected = intermediates_general(n, m, p, q, family, chain_len, seed_type,
                                         include_pq, include_qp, include_1n, include_m1,
                                         include_np, include_2m,
                                         include_post, post_choice)
        if len(ans_list) != len(expected):
            return False
        if ans_list != expected:
            return False

        total = total_value_general(n, m, p, q, family, chain_len, seed_type,
                                    include_pq, include_qp, include_1n, include_m1,
                                    include_np, include_2m,
                                    include_post, post_choice)
        return valid_total_general(n, m, p, q, family, chain_len, seed_type,
                                   include_pq, include_qp, include_1n, include_m1,
                                   include_np, include_2m,
                                   include_post, post_choice, total)
    except Exception:
        return False

# ---------------- 文案渲染 ----------------

def render_expr_text(n: int, m: int, p: int, q: int,
                     family: int, chain_len: int, seed_type: int,
                     include_pq: bool, include_qp: bool, include_1n: bool, include_m1: bool,
                     include_np: bool, include_2m: bool,
                     include_post: bool, post_choice: int) -> str:
    """
    根据配置渲染题面文本中的表达式说明片段，确保与计算一致，且不包含英文引号。
    对不达标样本（标签数量 < 3）直接抛出异常，避免出现占位文案。
    """
    total, inter, labels = _compute_general(n, m, p, q, family, chain_len, seed_type,
                                            include_pq, include_qp, include_1n, include_m1,
                                            include_np, include_2m,
                                            include_post, post_choice)

    # 复杂度下限：至少 seed、second 与 post 或 1 个尾项
    if len(labels) < 3:
        raise ValueError('Invalid instance: not enough components to form a proper expression.')

    # 构造 S 表达式文案
    if include_post:
        main_label = labels[2]
        start_idx = 3
    else:
        main_label = labels[1]
        start_idx = 2
    s_expr = f'{main_label}'
    for lab in labels[start_idx:]:
        s_expr += f' + {lab}'

    # 家族与起始类型说明
    seed_desc = '起始项为 '
    if seed_type == 1:
        seed_desc += f'{n}¥{n}'
    elif seed_type == 2:
        seed_desc += f'{n}¥1'
    elif seed_type == 3:
        seed_desc += f'{m}¥1'

    # 尾项说明
    tails_desc_parts = []
    if include_pq:
        tails_desc_parts.append(f'{p}¥{q}')
    if include_qp:
        tails_desc_parts.append(f'{q}¥{p}')
    if include_1n:
        tails_desc_parts.append(f'1¥{n}')
    if include_m1:
        tails_desc_parts.append(f'{m}¥1')
    if include_np:
        tails_desc_parts.append(f'{n}¥{p}')
    if include_2m:
        tails_desc_parts.append(f'2¥{m}')
    tail_desc = '尾项包括 ' + '、'.join(tails_desc_parts) if tails_desc_parts else '无额外尾项'

    # 规则说明文本（与实现一致）
    rule_text = (
        '对任意非负整数 a 与 b 定义 a¥b 等于 a 的 b 次幂减去 b 的 a 次幂，'
        '所有实际参与幂运算的指数均为非负整数，多重运算从左到右。'
        '约定 0 的 k 次幂当 k 大于 0 等于 0，且任意 k 的 0 次幂等于 1，'
        '但不出现 0 的 0 次幂，亦不出现负指数。'
    )

    # post 步规则文本
    post_text = ''
    if include_post:
        t = 5 + ((n + m) % 3)
        sig = _sigma(n, m, p, q)
        post_text = (
            f'设 σ 等于 n 与 m 的最大公约数加上 p 与 q 中较小者，因此 σ 等于 {sig}。'
            f'定义 t 等于 5 加上 n 与 m 之和对 3 的余数，因此 t 等于 {t}。'
            f'在第二步之后进行后续调整：取第二步结果的绝对值并对 t 取模，记为 r；再计算 (({labels[1]} 的绝对值取模 {t}))¥{_post_operand(n, m, p, q, post_choice)[1]}。'
        )

    # 关键中间值标签顺序，确保作答顺序无歧义
    labels_text = '、'.join(labels)
    order_text = f'关键中间值的标签顺序依次为：{labels_text}。请严格按该顺序输出对应的数值列表。'

    # 完整文案
    text = (
        f'{rule_text}给定正整数 n 等于 {n}、m 等于 {m}、p 等于 {p}、q 等于 {q}。'
        f'{seed_desc}；{tail_desc}。'
        f'具体表达式为 S 等于 {s_expr}。'
        f'{post_text}{order_text}'
        '请计算 S，并给出关键中间值列表。'
        '答案格式说明：第一个问题输出一个整数例如 42；第二个问题输出一个列表例如 [1, 2, 3]。'
    )
    return text