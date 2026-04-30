# puzzle_11_5.py
# 自定义算子集合：用于生成素数、随机列与给定位置、围栏与外圈、给定文本与格式示例
import random

def primes_upto(n):
    """
    返回不大于 n 的所有质数列表，按升序排列。
    """
    if n < 2:
        return []
    sieve = [True] * (n + 1)
    sieve[0] = sieve[1] = False
    p = 2
    while p * p <= n:
        if sieve[p]:
            step = p
            start = p * p
            sieve[start:n+1:step] = [False] * (((n - start) // step) + 1)
        p += 1
    return [i for i, is_p in enumerate(sieve) if is_p]

def choose_k(n, k):
    """
    从 range(n) 中无放回等概率抽取 k 个唯一整数，升序返回。
    """
    k = max(0, min(k, n))
    return sorted(random.sample(range(n), k))

def pick_givens_positions(r, c, k):
    """
    选取 k 个不同的网格位置 (i, j)。
    优先覆盖不同行，其余随机补全，确保分布尽量均匀。
    """
    k = max(0, min(k, r * c))
    pos = set()
    rows = list(range(r))
    random.shuffle(rows)
    # 先尽量覆盖不同行
    t = min(k, r)
    for i in rows[:t]:
        j = random.randrange(c)
        pos.add((i, j))
    # 若不够则继续随机补全
    all_cells = [(i, j) for i in range(r) for j in range(c)]
    random.shuffle(all_cells)
    for cell in all_cells:
        if len(pos) >= k:
            break
        if cell not in pos:
            pos.add(cell)
    return list(pos)

def format_givens(giv_pos, giv_vals):
    """
    将给定位置与取值格式化为中文描述，元素形如：
    第i行第j列为v
    以空格连接。
    """
    parts = []
    for (i, j), v in zip(giv_pos, giv_vals):
        parts.append(f"第{i+1}行第{j+1}列为{v}")
    return " ".join(parts)

def format_example(r, c):
    """
    生成一个严格格式的示例答案字符串（多行字符串版，不再用于最终题面，仅保留以备参考）。
    共 r 行，每行 c 个整数，以空格分隔，行与行用换行分隔。
    """
    row = " ".join(str(x) for x in range(1, c + 1))
    return "\n".join(row for _ in range(r))

def format_example_list(r, c):
    """
    生成一个严格格式的示例答案字符串（列表版），形如：
    [[1, 2, 3], [1, 2, 3]]
    """
    row = [x for x in range(1, c + 1)]
    grid = [row[:] for _ in range(r)]
    return str(grid)

def gen_cages(r, c, cage_num, max_size):
    """
    生成若干不重叠的围栏（cage），每个为若干相邻或近邻单元格的集合。
    目标：规模 2..max_size，尽量覆盖不同区域以增加跨行列关联。
    返回：列表，每个元素是 [(i,j), ...]
    """
    cage_num = max(1, min(cage_num, (r * c) // 2))
    max_size = max(2, min(max_size, r * c))
    cells = [(i, j) for i in range(r) for j in range(c)]
    random.shuffle(cells)
    used = set()
    cages = []
    tries = 0
    while len(cages) < cage_num and tries < r * c * 10:
        tries += 1
        # 找一个未使用的起点
        start = None
        for (i, j) in cells:
            if (i, j) not in used:
                start = (i, j)
                break
        if start is None:
            break
        size = random.randint(2, max_size)
        cage = [start]
        used.add(start)
        # 尝试加入邻近位置（上下左右或斜向），以增加连通性但不强制连通
        candidates = []
        si, sj = start
        neighs = [
            (si - 1, sj), (si + 1, sj), (si, sj - 1), (si, sj + 1),
            (si - 1, sj - 1), (si - 1, sj + 1), (si + 1, sj - 1), (si + 1, sj + 1)
        ]
        for (ni, nj) in neighs:
            if 0 <= ni < r and 0 <= nj < c and (ni, nj) not in used:
                candidates.append((ni, nj))
        random.shuffle(candidates)
        for (ni, nj) in candidates:
            if len(cage) >= size:
                break
            cage.append((ni, nj))
            used.add((ni, nj))
        # 若候选不够补充随机未使用单元格
        if len(cage) < size:
            rest = [(i, j) for (i, j) in cells if (i, j) not in used]
            random.shuffle(rest)
            for (ri, rj) in rest:
                if len(cage) >= size:
                    break
                cage.append((ri, rj))
                used.add((ri, rj))
        # 加入围栏
        cages.append(cage)
    return cages

def format_cages(cages, cage_sums):
    """
    将围栏及其总和格式化为中文描述：
    形如：围栏1：第i行第j列 第x行第y列 总和为Z；围栏2：...
    多个围栏用分号连接。
    """
    parts = []
    for idx, cage in enumerate(cages):
        cells = " ".join([f"第{i+1}行第{j+1}列" for (i, j) in cage])
        parts.append(f"围栏{idx+1}：{cells} 总和为{cage_sums[idx]}")
    return "；".join(parts)

def ring_positions(r, c):
    """
    返回外圈所有单元格位置，按顺序列出，不重复。
    """
    ring = []
    # 顶行
    for j in range(c):
        ring.append((0, j))
    # 右侧边（不含顶行角）
    for i in range(1, r):
        ring.append((i, c - 1))
    # 底行（反向，不含右下角）
    if r > 1:
        for j in range(c - 2, -1, -1):
            ring.append((r - 1, j))
    # 左侧边（向上，不含左上角与左下角）
    if c > 1:
        for i in range(r - 2, 0, -1):
            ring.append((i, 0))
    # 去重（一般不重复，此处防御）
    seen = set()
    unique = []
    for pos in ring:
        if pos not in seen:
            unique.append(pos)
            seen.add(pos)
    return unique

def format_ring(ring_pos, ring_sum):
    """
    将外圈信息格式化：
    外圈共有N个单元格 总和为X
    """
    n = len(ring_pos)
    return f"外圈共有{n}个单元格 总和为{ring_sum}"