# puzzle_12_7.py
# 辅助函数库：为 YAML 提供自定义算子与潜在的答案格式校验工具

import random

def pick_block(n, min_h=2, max_h=3, min_w=2, max_w=3):
    """
    在 n×n 网格内随机选择一个高宽分别在 [min_h, max_h]、[min_w, max_w] 范围内的子矩形。
    返回 (r1, c1, r2, c2)，均为 1-based 且满足 1 <= r1 <= r2 <= n, 1 <= c1 <= c2 <= n。
    会自动截断超出 n 的目标尺寸。
    """
    h_max = min(max_h, n)
    w_max = min(max_w, n)
    h_min = min(min_h, h_max)
    w_min = min(min_w, w_max)
    h = random.randint(h_min, h_max)
    w = random.randint(w_min, w_max)
    r1 = random.randint(1, n - h + 1)
    c1 = random.randint(1, n - w + 1)
    r2 = r1 + h - 1
    c2 = c1 + w - 1
    return (r1, c1, r2, c2)

def validate_coord_list(ans, n=None):
    """
    校验答案格式是否为列表 [ (i,j), ... ] 且每个 i,j 均为正整数。
    若提供 n，则进一步验证 1 <= i,j <= n。
    当前未在 YAML 中直接调用，保留作后续扩展。
    """
    if not isinstance(ans, list):
        return False
    for item in ans:
        if not (isinstance(item, tuple) and len(item) == 2):
            return False
        i, j = item
        if not (isinstance(i, int) and isinstance(j, int)):
            return False
        if n is not None:
            if not (1 <= i <= n and 1 <= j <= n):
                return False
    return True

def format_coords(coords):
    """
    将坐标列表按行优先排序后转为标准字符串。
    未被 YAML 调用，保留以备将来使用。
    """
    s = sorted(coords, key=lambda t: (t[0], t[1]))
    return str(s)

if __name__ == '__main__':
    # 简单自检
    for _ in range(3):
        print('block:', pick_block(5))
    example = [(1,1),(2,3)]
    print('validate:', validate_coord_list(example, n=5))
    print('format:', format_coords(example))