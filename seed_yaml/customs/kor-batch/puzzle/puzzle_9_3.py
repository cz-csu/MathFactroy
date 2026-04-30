# puzzle_9_7.py
# 自定义算子：提供权重矩阵、目标值、占位符、结构与文本生成等，名称需与 YAML 中 custom_operator 完全一致。

import random
import string

def gen_weight_vector(n, low, high, distinct=True):
    """
    生成长度为 n 的权重数组，值域 [low, high]，不含 0。
    当 distinct=True 且候选数足够时尽量不重复；否则允许少量重复以保证长度。
    """
    if n <= 0:
        return []
    if low > high:
        low, high = high, low
    candidates = [x for x in range(low, high + 1) if x != 0]
    if not candidates:
        return [1] * n
    if distinct and len(candidates) >= n:
        return random.sample(candidates, n)
    return [random.choice(candidates) for _ in range(n)]

def gen_weight_matrix(m, k, low=1, high=30):
    """
    生成 k 行、每行长度为 m 的整数权重矩阵，每个元素在 [low, high] 或其相反数中取值且不含 0。
    尽量避免行之间完全相同。
    """
    seen = set()
    mat = []
    for _ in range(k):
        row = []
        for _j in range(m):
            v = 0
            while v == 0:
                base = random.randint(low, high)
                v = base if random.choice([True, False]) else -base
            row.append(v)
        key = tuple(row)
        tries = 0
        while key in seen and tries < 10:
            idx = random.randrange(m)
            delta = random.choice([-1, 1]) * random.randint(1, max(2, (high - low) // 2))
            v = row[idx] + delta
            if v == 0:
                v += 1
            row[idx] = v
            key = tuple(row)
            tries += 1
        seen.add(key)
        mat.append(row)
    return mat

def gen_target(bound):
    """
    基于 bound 生成目标值，范围在 [-2*bound*bound, 2*bound*bound] 内。
    """
    span = max(1, 2 * bound * bound)
    return random.randint(-span, span)

def gen_placeholders(n):
    """
    生成 n 个占位符名称，使用从 'a' 开始的小写字母。
    若 n > 26，则继续生成 aa, ab, ...
    """
    letters = list(string.ascii_lowercase)
    res = []
    idx = 0
    while len(res) < n:
        if idx < len(letters):
            res.append(letters[idx])
        else:
            first = letters[(idx // len(letters)) - 1]
            second = letters[idx % len(letters)]
            res.append(first + second)
        idx += 1
    return res

def gen_check_num(low=2, high=3):
    """
    随机选择线性校验条数，默认在 2 到 3 之间。
    """
    if low > high:
        low, high = high, low
    return random.randint(low, high)

def gen_sign():
    """
    随机返回 1 或 -1，分别表示加或减。
    """
    return random.choice([1, -1])

def gen_product_pair(placeholders, start_index=2, length=4):
    """
    从 placeholders 的子序列中（默认从 c 开始的四个：c、d、e、f）随机选取两个不同字母作为乘积对。
    返回 ['c','e'] 这样的列表。
    """
    sub = placeholders[start_index:start_index + length]
    if len(sub) < 2:
        raise ValueError("Not enough placeholders to choose a product pair.")
    pair = random.sample(sub, 2)
    return pair

def format_checks(w_list, s_list):
    """
    将线性校验转换为可阅读的多行文本，每行形如：
    线性校验1 3a + (-5)b + 2c + ... 的值等于 42
    """
    vars_seq = ['a', 'b', 'c', 'd', 'e', 'f']
    lines = []
    for i, row in enumerate(w_list):
        parts = []
        for coeff, vname in zip(row, vars_seq):
            if coeff >= 0:
                parts.append(f"{coeff}{vname}")
            else:
                parts.append(f"({coeff}){vname}")
        line = f"线性校验{i+1} " + " + ".join(parts) + f" 的值等于 {s_list[i]}"
        lines.append(line)
    return "\\n".join(lines)

def gen_mod_bases(k, low=5, high=19):
    """
    生成 k 个模数，取奇数且不为 1，尽量为互不相同的素数或奇数。
    """
    if k <= 0:
        return []
    if low > high:
        low, high = high, low
    candidates = [x for x in range(low, high + 1) if x > 2 and x % 2 == 1]
    if len(candidates) < k:
        candidates = list(range(3, max(high, 31), 2))
    return random.sample(candidates, k)

def format_mods(mw_list, mod_base_list, r_list_m):
    """
    渲染同余校验文本：
    同余校验1 2a + (-3)b + 5c + ... 模 11 的余数为 7
    """
    vars_seq = ['a', 'b', 'c', 'd', 'e', 'f']
    lines = []
    for i, row in enumerate(mw_list):
        parts = []
        for coeff, vname in zip(row, vars_seq):
            if coeff >= 0:
                parts.append(f"{coeff}{vname}")
            else:
                parts.append(f"({coeff}){vname}")
        line = f"同余校验{i+1} " + " + ".join(parts) + f" 模 {mod_base_list[i]} 的余数为 {r_list_m[i]}"
        lines.append(line)
    return "\\n".join(lines)

if __name__ == "__main__":
    # 简单自检
    print("gen_weight_vector(6, 1, 12, True):", gen_weight_vector(6, 1, 12, True))
    print("gen_weight_matrix(6, 3, 1, 30):", gen_weight_matrix(6, 3, 1, 30))
    print("gen_target(10):", gen_target(10))
    print("gen_placeholders(6):", gen_placeholders(6))
    print("gen_check_num(2,3):", gen_check_num(2, 3))
    print("gen_sign():", gen_sign())
    print("gen_product_pair(['a','b','c','d','e','f']):", gen_product_pair(['a','b','c','d','e','f']))
    print("gen_mod_bases(2,5,19):", gen_mod_bases(2, 5, 19))