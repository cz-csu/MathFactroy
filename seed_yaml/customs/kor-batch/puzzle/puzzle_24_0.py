# puzzle_24_0.py
from typing import List, Tuple, Dict, Optional
import random
import string
import itertools
import time

# ---------------------------
# 随机规则选择与描述工具
# ---------------------------

def choose_fill_symbol() -> str:
    # 固定为点号以避免与真实字母 X 混淆
    return '.'

def choose_block_symbol() -> str:
    # 不可填格符号：0 或 井号 #
    return random.choice(['0', '#'])

def choose_across_dir() -> str:
    # 横向扫描与段内字符方向：L2R 或 R2L
    return random.choice(['L2R', 'R2L'])

def choose_down_dir() -> str:
    # 纵向扫描与段内字符方向：T2B 或 B2T
    return random.choice(['T2B', 'B2T'])

def choose_mask_symbol() -> str:
    # 遮罩符号：* 或 ?
    return random.choice(['*', '?'])

def _sym_readable(ch: str) -> str:
    if ch == 'X':
        return '字母X'
    if ch == '.':
        return '点号 .'
    if ch == '0':
        return '数字 0'
    if ch == '#':
        return '井号 #'
    if ch == '*':
        return '星号 *'
    if ch == '?':
        return '问号 ?'
    return ch

def rules_to_desc(fill_symbol: str, block_symbol: str, across_dir: str, down_dir: str, mask_symbol: str) -> str:
    adir_scan = '从左到右' if across_dir == 'L2R' else '从右到左'
    adir_char = '从左到右' if across_dir == 'L2R' else '从右到左'
    ddir_scan = '从上到下' if down_dir == 'T2B' else '从下到上'
    ddir_char = '从上到下' if down_dir == 'T2B' else '从下到上'
    fill_desc = f'{_sym_readable(fill_symbol)} 表示可填字母的格'
    block_desc = f'{_sym_readable(block_symbol)} 表示不可填位置'
    mask_desc = f'本题遮罩符号为 {_sym_readable(mask_symbol)}，遮罩字符串中该符号表示该位置字母未知；为保证唯一解，部分位置的字母可能已直接给出'
    s = (
        f'{fill_desc}，{block_desc}。'
        f'横向单词按每行{adir_scan}的扫描顺序，依字符{adir_char}方向填入；'
        f'纵向单词按每列{ddir_scan}的扫描顺序，在合法起始处依字符{ddir_char}方向填入，'
        f'在所有交叉格处字母必须一致。'
        f'{mask_desc}；遮罩字符方向与填写方向一致，遮罩与段均从 1 开始编号。'
        f'字母编码为 A=1，B=2，…，Z=26；题面给出每一行与每一列的字母编码总和，用于辅助推理。'
        f'横向段指一行中由连续可填格组成且被边界或不可填格分隔的区间；'
        f'纵向段的起点是列中位于顶端或其上方为不可填格的位置。'
        f'行列编号从 1 开始计数。'
        f'答案按行从上到下、列从左到右排列；每行元素用空格分隔，行之间用逗号分隔，整体用双中括号包裹；'
        f'不可填位置在答案中仍显示为 {_sym_readable(block_symbol)}，其他位置填入推得的大写字母。'
    )
    return s

def format_example(block_symbol: str) -> str:
    # 与答案格式一致的最小示例，阻塞符号随参数变化
    return f'[[A C T,{block_symbol} A {block_symbol},{block_symbol} T {block_symbol}]]'


# ---------------------------
# 基础工具
# ---------------------------

def grid_to_desc(grid: List[List[str]]) -> str:
    """
    将网格转换为描述字符串：每行元素空格分隔，行之间用逗号连接，无引号。
    示例：'X X X,0 X 0,0 X 0'
    """
    return ','.join(' '.join(row) for row in grid)

def list_to_desc(items: List[str]) -> str:
    """
    列表转为逗号加空格分隔的描述串（无引号）。
    """
    return ', '.join(items)

def compute_black_cell_num(rows: int, cols: int) -> int:
    """
    依据行列随机确定黑格数量，保证既有足够的字母格，也不至于过于稀疏。
    """
    total = rows * cols
    max_black = max(1, total // 3)
    min_black = max(1, (rows + cols) // 3)
    if min_black > max_black:
        min_black = max_black
    return random.randint(min_black, max_black)


# ---------------------------
# 段查找与顺序（参数化）
# ---------------------------

def find_across_segments(grid: List[List[str]], fill_symbol: str, block_symbol: str, across_dir: str) -> List[Tuple[int, int, int]]:
    """
    返回按横向扫描顺序的段列表 (row, start_col, length)。
    - across_dir = L2R：每行从左到右枚举段
    - across_dir = R2L：每行从右到左枚举段
    """
    segments: List[Tuple[int, int, int]] = []
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    for r in range(rows):
        runs: List[Tuple[int, int]] = []
        c = 0
        while c < cols:
            if grid[r][c] == fill_symbol:
                start = c
                while c < cols and grid[r][c] == fill_symbol:
                    c += 1
                runs.append((start, c - start))
            else:
                c += 1
        if across_dir == 'L2R':
            for start, length in runs:
                segments.append((r, start, length))
        else:
            for start, length in reversed(runs):
                segments.append((r, start, length))
    return segments

def find_down_segments(grid: List[List[str]], fill_symbol: str, block_symbol: str, down_dir: str) -> List[Tuple[int, int, int]]:
    """
    返回按纵向扫描顺序的段列表 (start_row, col, length)。
    纵向段起点：位于顶行或其正上方为 block_symbol 的位置。
    - down_dir = T2B：按列从上到下枚举起点
    - down_dir = B2T：最终列表整体反转以体现从下到上扫描顺序
    """
    segments: List[Tuple[int, int, int]] = []
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    for c in range(cols):
        r = 0
        while r < rows:
            if grid[r][c] == fill_symbol and (r == 0 or grid[r - 1][c] == block_symbol):
                start = r
                while r < rows and grid[r][c] == fill_symbol:
                    r += 1
                segments.append((start, c, r - start))
            else:
                r += 1
    if down_dir == 'B2T':
        segments.reverse()
    return segments

def count_across_segments(grid: List[List[str]], fill_symbol: str, block_symbol: str, across_dir: str) -> int:
    return len(find_across_segments(grid, fill_symbol, block_symbol, across_dir))

def count_down_segments(grid: List[List[str]], fill_symbol: str, block_symbol: str, down_dir: str) -> int:
    return len(find_down_segments(grid, fill_symbol, block_symbol, down_dir))


# ---------------------------
# 段索引与坐标描述（用于题面消歧义）
# ---------------------------

def segments_to_desc_across(grid: List[List[str]], fill_symbol: str, block_symbol: str, across_dir: str) -> str:
    """
    生成横段的 [(r,c,L), ...] 描述，r,c 为 1 基。
    起点随方向定义：L2R 起点为最左端，R2L 起点为最右端。
    """
    segs = find_across_segments(grid, fill_symbol, block_symbol, across_dir)
    items = []
    for (r, start_c, length) in segs:
        if across_dir == 'L2R':
            sr, sc = r + 1, start_c + 1
        else:
            sr, sc = r + 1, start_c + length  # 最右端
        items.append(f'({sr},{sc},{length})')
    return '[' + ', '.join(items) + ']'

def segments_to_desc_down(grid: List[List[str]], fill_symbol: str, block_symbol: str, down_dir: str) -> str:
    """
    生成纵段的 [(r,c,L), ...] 描述，r,c 为 1 基。
    起点随方向定义：T2B 起点为最上端，B2T 起点为最下端。
    """
    segs = find_down_segments(grid, fill_symbol, block_symbol, down_dir)
    items = []
    for (start_r, c, length) in segs:
        if down_dir == 'T2B':
            sr, sc = start_r + 1, c + 1
        else:
            sr, sc = start_r + length, c + 1  # 最下端
        items.append(f'({sr},{sc},{length})')
    return '[' + ', '.join(items) + ']'


# ---------------------------
# 网格与词列表生成（参数化）
# ---------------------------

def gen_grid(rows: int, cols: int, black_cell_num: int, fill_symbol: str, block_symbol: str) -> List[List[str]]:
    """
    随机生成含 fill_symbol 与 block_symbol 的网格，满足：
    - 至少有一个横向段与一个纵向段
    - 横/纵段总数 >= 3
    - 至少一个横段长度 >= 2 且一个纵向长度 >= 2
    - 单字母段数量不超过 26
    - 可填格数量不少于总格数的四分之一
    - 每一行与每一列至少存在一个可填格（避免退化）
    若多次尝试仍失败，则回退到一个保守可解样例。
    """
    attempts = 800
    for _ in range(attempts):
        grid = [[fill_symbol for _ in range(cols)] for _ in range(rows)]
        black = min(black_cell_num, rows * cols - 1)
        positions = [(r, c) for r in range(rows) for c in range(cols)]
        random.shuffle(positions)
        for i in range(black):
            r, c = positions[i]
            grid[r][c] = block_symbol

        # 至少每行每列有一个可填格
        if any(all(grid[r][c] == block_symbol for c in range(cols)) for r in range(rows)):
            continue
        if any(all(grid[r][c] == block_symbol for r in range(rows)) for c in range(cols)):
            continue

        across_segs = find_across_segments(grid, fill_symbol, block_symbol, 'L2R')
        down_segs = find_down_segments(grid, fill_symbol, block_symbol, 'T2B')

        if len(across_segs) == 0 or len(down_segs) == 0:
            continue
        if len(across_segs) + len(down_segs) < 3:
            continue
        if max([seg[2] for seg in across_segs]) < 2:
            continue
        if max([seg[2] for seg in down_segs]) < 2:
            continue
        single_across = sum(1 for _, _, L in across_segs if L == 1)
        single_down = sum(1 for _, _, L in down_segs if L == 1)
        if single_across > 26 or single_down > 26:
            continue
        letter_cells = sum(1 for r in range(rows) for c in range(cols) if grid[r][c] == fill_symbol)
        if letter_cells < max(3, (rows * cols) // 4):
            continue
        return grid

    # 回退样例（保证可解）
    fallback = [
        [fill_symbol, fill_symbol, fill_symbol],
        [block_symbol, fill_symbol, block_symbol],
        [block_symbol, fill_symbol, block_symbol],
    ]
    return fallback

def _unique_random_word(length: int, used: set) -> str:
    """
    生成指定长度的大写随机词，保证在 used 集合中未出现过。
    单字母从 26 个字母中不重复抽取；多字母长度使用补偿（最多尝试 500 次）。
    """
    if length == 1:
        available = [ch for ch in string.ascii_uppercase if ch not in used]
        if not available:
            ch = random.choice(string.ascii_uppercase)
            while ch in used:
                ch = random.choice(string.ascii_uppercase)
            used.add(ch)
            return ch
        ch = random.choice(available)
        used.add(ch)
        return ch
    tries = 500
    for _ in range(tries):
        w = ''.join(random.choice(string.ascii_uppercase) for _ in range(length))
        if w not in used:
            used.add(w)
            return w
    w = ''.join(random.choice(string.ascii_uppercase) for _ in range(length))
    used.add(w)
    return w

def gen_across_words(grid: List[List[str]], fill_symbol: str, block_symbol: str, across_dir: str) -> List[str]:
    """
    依据网格与横向扫描顺序生成横向单词，严格匹配每段长度，且全局不重复。
    """
    across_segs = find_across_segments(grid, fill_symbol, block_symbol, across_dir)
    used = set()
    words: List[str] = []
    for (_, _, L) in across_segs:
        words.append(_unique_random_word(L, used))
    return words

def _place_across_preview(grid: List[List[str]], across: List[str], fill_symbol: str, block_symbol: str, across_dir: str) -> List[List[str]]:
    """
    将横向单词按规则放入预览矩阵：
    - across_dir = L2R：字符从左到右写入
    - across_dir = R2L：字符从右到左写入（即 word[0] 对应最右端）
    """
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    preview: List[List[str]] = [[block_symbol if grid[r][c] == block_symbol else None for c in range(cols)] for r in range(rows)]
    across_segs = find_across_segments(grid, fill_symbol, block_symbol, across_dir)
    if len(across_segs) != len(across):
        raise ValueError('Across words count does not match across segments')
    for idx, (r, start_c, length) in enumerate(across_segs):
        word = across[idx]
        if len(word) != length:
            raise ValueError('Across word length mismatch')
        for i in range(length):
            if across_dir == 'L2R':
                ch = word[i]
                pos_c = start_c + i
            else:
                ch = word[length - 1 - i]
                pos_c = start_c + i
            if preview[r][pos_c] is None:
                preview[r][pos_c] = ch
            else:
                if preview[r][pos_c] != ch:
                    raise ValueError('Across placement conflict')
    return preview

def gen_down_words(grid: List[List[str]], across: List[str], fill_symbol: str, block_symbol: str, down_dir: str, across_dir: str) -> List[str]:
    """
    基于横向预览按纵向扫描顺序生成纵向单词，保证交叉一致：
    - down_dir = T2B：字符从上到下写入
    - down_dir = B2T：字符从下到上写入（即 word[0] 对应最靠近方向起点的一端）
    """
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    preview = _place_across_preview(grid, across, fill_symbol, block_symbol, across_dir)
    down_words: List[str] = []
    down_segs = find_down_segments(grid, fill_symbol, block_symbol, down_dir)
    for (start_r, c, length) in down_segs:
        cells: List[Tuple[int, int]] = [(start_r + i, c) for i in range(length)]
        if down_dir == 'B2T':
            cells = list(reversed(cells))
        letters = []
        for (r, cc) in cells:
            if preview[r][cc] is None:
                letters.append(random.choice(string.ascii_uppercase))
            else:
                letters.append(preview[r][cc])
        down_words.append(''.join(letters))
    return down_words


# ---------------------------
# 求解、答案包装（新增基于公开信息求解）
# ---------------------------

def solve_crossword(grid: List[List[str]], across: List[str], down: List[str],
                    fill_symbol: str, block_symbol: str, across_dir: str, down_dir: str) -> List[List[str]]:
    """
    按题面规则求解填字：
    - 横向按 across_dir 的扫描顺序与段内方向顺次填入 across
    - 纵向按 down_dir 的扫描顺序与段内方向顺次填入 down
    - 所有交叉格字母必须一致；不可填格保持 block_symbol
    """
    if not grid or not grid[0]:
        raise ValueError('Empty grid is invalid')
    rows = len(grid)
    cols = len(grid[0])
    filled: List[List[str]] = [[block_symbol if grid[r][c] == block_symbol else None for c in range(cols)] for r in range(rows)]
    across_segs = find_across_segments(grid, fill_symbol, block_symbol, across_dir)
    down_segs = find_down_segments(grid, fill_symbol, block_symbol, down_dir)

    if len(across_segs) != len(across):
        raise ValueError('Across words count does not match across segments')
    if len(down_segs) != len(down):
        raise ValueError('Down words count does not match down segments')

    # 放置横向
    for idx, (r, start_c, length) in enumerate(across_segs):
        word = across[idx]
        if len(word) != length:
            raise ValueError('Across word length mismatch')
        for i in range(length):
            if across_dir == 'L2R':
                ch = word[i]
                pos_c = start_c + i
            else:
                ch = word[length - 1 - i]
                pos_c = start_c + i
            if filled[r][pos_c] is None:
                filled[r][pos_c] = ch
            else:
                if filled[r][pos_c] == block_symbol:
                    raise ValueError('Attempting to place a letter into a blocked cell')
                if filled[r][pos_c] != ch:
                    raise ValueError('Across-down letter conflict')

    # 放置纵向
    for idx, (start_r, c, length) in enumerate(down_segs):
        word = down[idx]
        if len(word) != length:
            raise ValueError('Down word length mismatch')
        cells: List[Tuple[int, int]] = [(start_r + i, c) for i in range(length)]
        if down_dir == 'T2B':
            chars = list(word)
        else:
            chars = list(word)
            cells = list(reversed(cells))
        for (ch, (r, cc)) in zip(chars, cells):
            if filled[r][cc] is None:
                filled[r][cc] = ch
            else:
                if filled[r][cc] == block_symbol:
                    raise ValueError('Attempting to place a letter into a blocked cell')
                if filled[r][cc] != ch:
                    raise ValueError('Across-down letter conflict')

    # 校验所有可填格都已填充
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == fill_symbol and (filled[r][c] is None or filled[r][c] == block_symbol):
                raise ValueError('Unfilled letter cell detected')
    return filled

def answer_wrap(grid: List[List[str]], across: List[str], down: List[str],
                fill_symbol: str, block_symbol: str, across_dir: str, down_dir: str) -> str:
    """
    计算填充后的网格并按指定格式输出：
    元素用空格分隔，行用逗号分隔，整体用双中括号包裹。
    示例：[[A C T,0 A 0,0 T 0]]
    """
    filled = solve_crossword(grid, across, down, fill_symbol, block_symbol, across_dir, down_dir)
    row_strs = [' '.join(row) for row in filled]
    return f'[[{",".join(row_strs)}]]'

def math_factorial(n: int) -> int:
    res = 1
    for i in range(2, n + 1):
        res *= i
    return res

def verify_unique_fill(grid: List[List[str]], across: List[str], down: List[str],
                       fill_symbol: str, block_symbol: str, across_dir: str, down_dir: str) -> bool:
    """
    唯一解验证（原版）：
    - 在“同长度组内”的 across 词做排列（枚举或抽样），若存在另一排列与现有 down 一起仍能成功求解且得到不同填充网格，则判定为非唯一。
    - 否则判定唯一。
    """
    try:
        base_str = answer_wrap(grid, across, down, fill_symbol, block_symbol, across_dir, down_dir)
    except Exception:
        return False

    lengths = [len(w) for w in across]
    length_positions: Dict[int, List[int]] = {}
    length_words: Dict[int, List[str]] = {}
    for idx, L in enumerate(lengths):
        length_positions.setdefault(L, []).append(idx)
        length_words.setdefault(L, []).append(across[idx])

    total_space = 1
    for L, ws in length_words.items():
        n = len(ws)
        if n > 1:
            if len(set(ws)) != n:
                continue
            total_space *= math_factorial(n)

    max_checks = 300
    group_perms: Dict[int, List[Tuple[str, ...]]] = {}
    for L, ws in length_words.items():
        if len(ws) <= 1 or len(set(ws)) != len(ws):
            group_perms[L] = [tuple(ws)]
        else:
            group_perms[L] = list(itertools.permutations(ws))

    lengths_sorted = sorted(group_perms.keys())

    def combos_iter():
        if total_space <= max_checks:
            for prod in itertools.product(*[group_perms[L] for L in lengths_sorted]):
                yield {L: list(prod[i]) for i, L in enumerate(lengths_sorted)}
        else:
            for _ in range(max_checks):
                sample = {}
                for L in lengths_sorted:
                    perms = group_perms[L]
                    sample[L] = list(random.choice(perms))
                yield sample

    for assign in combos_iter():
        new_across = across[:]
        for L in lengths_sorted:
            pos_list = length_positions[L]
            order_words = assign[L]
            original_words = [across[i] for i in pos_list]
            if order_words == original_words:
                continue
            for i, p in enumerate(pos_list):
                new_across[p] = order_words[i]

        try:
            alt_str = answer_wrap(grid, new_across, down, fill_symbol, block_symbol, across_dir, down_dir)
            if alt_str != base_str:
                return False
        except Exception:
            pass

    return True

# ---------------------------
# 遮罩生成与行列和与最小值
# ---------------------------

def masks_to_desc(masks: List[str]) -> str:
    return ', '.join(masks)

def letter_value(ch: str) -> int:
    return ord(ch) - ord('A') + 1

def compute_row_sums(grid: List[List[str]], across: List[str], down: List[str],
                     fill_symbol: str, block_symbol: str, across_dir: str, down_dir: str) -> List[int]:
    """
    基于最终填充网格计算每一行的字母值总和（A=1…Z=26），不可填格忽略。
    """
    filled = solve_crossword(grid, across, down, fill_symbol, block_symbol, across_dir, down_dir)
    sums: List[int] = []
    for row in filled:
        s = 0
        for ch in row:
            if ch != block_symbol:
                s += letter_value(ch)
        sums.append(s)
    return sums

def compute_col_sums(grid: List[List[str]], across: List[str], down: List[str],
                     fill_symbol: str, block_symbol: str, across_dir: str, down_dir: str) -> List[int]:
    """
    基于最终填充网格计算每一列的字母值总和（A=1…Z=26），不可填格忽略。
    """
    filled = solve_crossword(grid, across, down, fill_symbol, block_symbol, across_dir, down_dir)
    rows = len(filled)
    cols = len(filled[0]) if rows > 0 else 0
    sums: List[int] = []
    for c in range(cols):
        s = 0
        for r in range(rows):
            if filled[r][c] != block_symbol:
                s += letter_value(filled[r][c])
        sums.append(s)
    return sums

def compute_row_mins(grid: List[List[str]], across: List[str], down: List[str],
                     fill_symbol: str, block_symbol: str, across_dir: str, down_dir: str) -> List[int]:
    """
    基于最终填充网格计算每一行的最小字母值（A=1…Z=26），不可填格忽略。
    """
    filled = solve_crossword(grid, across, down, fill_symbol, block_symbol, across_dir, down_dir)
    mins: List[int] = []
    for row in filled:
        vals = [letter_value(ch) for ch in row if ch != block_symbol]
        mins.append(min(vals))
    return mins

def compute_col_mins(grid: List[List[str]], across: List[str], down: List[str],
                     fill_symbol: str, block_symbol: str, across_dir: str, down_dir: str) -> List[int]:
    """
    基于最终填充网格计算每一列的最小字母值（A=1…Z=26），不可填格忽略。
    """
    filled = solve_crossword(grid, across, down, fill_symbol, block_symbol, across_dir, down_dir)
    rows = len(filled)
    cols = len(filled[0]) if rows > 0 else 0
    mins: List[int] = []
    for c in range(cols):
        vals = [letter_value(filled[r][c]) for r in range(rows) if filled[r][c] != block_symbol]
        mins.append(min(vals))
    return mins

def row_col_to_desc(values: List[int]) -> str:
    """
    将行或列的和或最小值列表转为逗号加空格分隔的描述串。
    """
    return ', '.join(str(v) for v in values)

# ---------------------------
# 遮罩唯一性验证与基于公开信息的求解（加入行/列最小值约束）
# ---------------------------

def _build_known_cell_map_from_masks(grid: List[List[str]], fill_symbol: str, block_symbol: str,
                                     across_dir: str, down_dir: str,
                                     across_mask: List[str], down_mask: List[str]) -> Tuple[Dict[Tuple[int,int], str], List[Tuple[int,int]]]:
    """
    根据遮罩字符串建立已知字母的格子映射：
    - 横向遮罩与纵向遮罩在同一格上如同时给出字母必须一致（若不一致，优先保留先写入侧，忽略另一侧冲突）
    - 返回：known_map（坐标->已知字母），以及所有可填格坐标列表
    """
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    known: Dict[Tuple[int,int], str] = {}
    fills: List[Tuple[int,int]] = [(r,c) for r in range(rows) for c in range(cols) if grid[r][c] == fill_symbol]

    # 横向遮罩映射
    a_segs = find_across_segments(grid, fill_symbol, block_symbol, across_dir)
    if len(a_segs) != len(across_mask):
        raise ValueError('Across mask count mismatch')
    for idx, (r, start_c, length) in enumerate(a_segs):
        mask = across_mask[idx]
        if len(mask) != length:
            raise ValueError('Across mask length mismatch')
        for i in range(length):
            pos_c = start_c + i
            ch = mask[i] if across_dir == 'L2R' else mask[length - 1 - i]
            if ch != '*' and ch != '?':
                if (r, pos_c) in known:
                    if known[(r, pos_c)] != ch:
                        pass
                else:
                    known[(r, pos_c)] = ch

    # 纵向遮罩映射
    d_segs = find_down_segments(grid, fill_symbol, block_symbol, down_dir)
    if len(d_segs) != len(down_mask):
        raise ValueError('Down mask count mismatch')
    for idx, (start_r, c, length) in enumerate(d_segs):
        mask = down_mask[idx]
        if len(mask) != length:
            raise ValueError('Down mask length mismatch')
        cells: List[Tuple[int,int]] = [(start_r + i, c) for i in range(length)]
        if down_dir == 'B2T':
            cells = list(reversed(cells))
        for i, (rr, cc) in enumerate(cells):
            ch = mask[i]
            if ch != '*' and ch != '?':
                if (rr, cc) in known:
                    if known[(rr, cc)] != ch:
                        pass
                else:
                    known[(rr, cc)] = ch

    return known, fills

def verify_unique_masked(grid: List[List[str]],
                         across_mask: List[str], down_mask: List[str],
                         row_sums: List[int], col_sums: List[int],
                         row_mins: List[int], col_mins: List[int],
                         fill_symbol: str, block_symbol: str,
                         across_dir: str, down_dir: str,
                         mask_symbol: str,
                         time_limit_sec: float = 150.0) -> bool:
    """
    遮罩与行列和与最小值约束下的唯一性验证：
    - 建立所有可填格变量，其域为 A..Z
    - 已知位置由遮罩直接赋值
    - 行列和作为强约束（A=1..Z=26），不可填格忽略
    - 行列最小值作为强约束：
        * 任意字母值不得小于对应行/列的最小值
        * 若已知最小值未满足，则该行/列至少有一个未知格必须取最小值
    - 交叉一致由同一格只有一个变量自然满足
    - 回溯搜索，使用行列和上下界剪枝、最小剩余启发式，以及行/列最小值必要性剪枝
    - 时间上限默认 150 秒
    返回 True 表示唯一；False 表示非唯一或不可解或超时。
    """
    start_t = time.time()
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    try:
        known, fills = _build_known_cell_map_from_masks(grid, fill_symbol, block_symbol, across_dir, down_dir, across_mask, down_mask)
    except Exception:
        return False

    if len(row_sums) != rows or len(col_sums) != cols:
        return False
    if len(row_mins) != rows or len(col_mins) != cols:
        return False

    row_remain = row_sums[:]
    col_remain = col_sums[:]
    for (r, c), ch in known.items():
        val = letter_value(ch)
        row_remain[r] -= val
        col_remain[c] -= val

    unknown_cells = [pos for pos in fills if pos not in known]

    row_unknown_counts: List[int] = [0]*rows
    col_unknown_counts: List[int] = [0]*cols
    for (r, c) in unknown_cells:
        row_unknown_counts[r] += 1
        col_unknown_counts[c] += 1

    # 计算行/列已知最小值，并判定是否需要“至少一个未知取最小值”
    row_known_min: List[Optional[int]] = [None]*rows
    col_known_min: List[Optional[int]] = [None]*cols
    for (r, c), ch in known.items():
        v = letter_value(ch)
        row_known_min[r] = v if (row_known_min[r] is None or v < row_known_min[r]) else row_known_min[r]
        col_known_min[c] = v if (col_known_min[c] is None or v < col_known_min[c]) else col_known_min[c]

    row_need_min: List[bool] = [False]*rows
    col_need_min: List[bool] = [False]*cols
    for r in range(rows):
        km = row_known_min[r]
        if km is not None and km < row_mins[r]:
            return False
        if km is None or km > row_mins[r]:
            # 该行尚未满足最小值，需要在未知格中至少一个取 row_mins[r]
            if row_unknown_counts[r] == 0:
                return False
            row_need_min[r] = True
    for c in range(cols):
        km = col_known_min[c]
        if km is not None and km < col_mins[c]:
            return False
        if km is None or km > col_mins[c]:
            if col_unknown_counts[c] == 0:
                return False
            col_need_min[c] = True

    # 基础上下界剪枝（和约束）
    for r in range(rows):
        min_possible = max(row_mins[r], 1)*row_unknown_counts[r]
        max_possible = 26*row_unknown_counts[r]
        if not (min_possible <= row_remain[r] <= max_possible):
            return False
    for c in range(cols):
        min_possible = max(col_mins[c], 1)*col_unknown_counts[c]
        max_possible = 26*col_unknown_counts[c]
        if not (min_possible <= col_remain[c] <= max_possible):
            return False

    def score_cell(cell: Tuple[int,int]) -> Tuple[int,int,int]:
        r, c = cell
        return (row_unknown_counts[r], col_unknown_counts[c], row_remain[r] + col_remain[c])
    unknown_cells.sort(key=score_cell)

    solutions = 0
    row_need_min_left = [1 if row_need_min[r] else 0 for r in range(rows)]
    col_need_min_left = [1 if col_need_min[c] else 0 for c in range(cols)]

    def bounds_ok(r: int, c: int) -> bool:
        min_r = max(row_mins[r], 1)*(row_unknown_counts[r])
        max_r = 26*(row_unknown_counts[r])
        if not (min_r <= row_remain[r] <= max_r):
            return False
        min_c = max(col_mins[c], 1)*(col_unknown_counts[c])
        max_c = 26*(col_unknown_counts[c])
        if not (min_c <= col_remain[c] <= max_c):
            return False
        # 必要性剪枝：若某行/列仍需最小值，但未知格已用尽，则不可能
        if row_need_min_left[r] == 1 and row_unknown_counts[r] == 0:
            return False
        if col_need_min_left[c] == 1 and col_unknown_counts[c] == 0:
            return False
        return True

    def dfs(idx: int) -> bool:
        nonlocal solutions, start_t
        if time.time() - start_t > time_limit_sec:
            return False
        if solutions > 1:
            return False
        if idx == len(unknown_cells):
            if all(v == 0 for v in row_remain) and all(v == 0 for v in col_remain):
                # 所有行列的“至少一个等于最小值”要求必须已满足
                if sum(row_need_min_left) == 0 and sum(col_need_min_left) == 0:
                    solutions += 1
            return True

        r, c = unknown_cells[idx]
        # 和约束下的可行范围
        min_v = max(1, row_remain[r] - 26*(row_unknown_counts[r]-1))
        max_v = min(26, row_remain[r] - max(row_mins[r], 1)*(row_unknown_counts[r]-1))
        # 列方向修正
        min_v = max(min_v, col_remain[c] - 26*(col_unknown_counts[c]-1))
        max_v = min(max_v, col_remain[c] - max(col_mins[c], 1)*(col_unknown_counts[c]-1))
        # 最小值下界
        min_v = max(min_v, row_mins[r], col_mins[c])
        if min_v > max_v:
            return True

        candidates = list(range(min_v, max_v+1))
        # 若该行仅剩最后一个未知且仍需最小值，则强制该格取行最小值
        r_force = None
        c_force = None
        if row_need_min_left[r] == 1 and row_unknown_counts[r] == 1:
            r_force = row_mins[r]
        if col_need_min_left[c] == 1 and col_unknown_counts[c] == 1:
            c_force = col_mins[c]
        if r_force is not None and c_force is not None and r_force != c_force:
            return True
        if r_force is not None:
            candidates = [v for v in candidates if v == r_force]
        if c_force is not None:
            candidates = [v for v in candidates if v == c_force]
        if not candidates:
            return True

        for v in candidates:
            ch = chr(ord('A') + v - 1)
            # 应用赋值
            row_remain[r] -= v
            col_remain[c] -= v
            row_unknown_counts[r] -= 1
            col_unknown_counts[c] -= 1
            if v == row_mins[r] and row_need_min_left[r] == 1:
                row_need_min_left[r] = 0
            min_hit_row = (v == row_mins[r])
            min_hit_col = (v == col_mins[c])
            if min_hit_col and col_need_min_left[c] == 1:
                col_need_min_left[c] = 0

            if bounds_ok(r, c):
                dfs(idx + 1)

            # 回溯
            if min_hit_row and (row_need_min[r] and row_need_min_left[r] == 0):
                # 恢复
                row_need_min_left[r] = 1
            if min_hit_col and (col_need_min[c] and col_need_min_left[c] == 0):
                col_need_min_left[c] = 1
            row_unknown_counts[r] += 1
            col_unknown_counts[c] += 1
            row_remain[r] += v
            col_remain[c] += v

            if solutions > 1:
                return False

        return True

    dfs(0)
    return solutions == 1

def answer_from_masks(grid: List[List[str]],
                      across_mask: List[str], down_mask: List[str],
                      row_sums: List[int], col_sums: List[int],
                      row_mins: List[int], col_mins: List[int],
                      fill_symbol: str, block_symbol: str,
                      across_dir: str, down_dir: str,
                      mask_symbol: str,
                      time_limit_sec: float = 150.0) -> str:
    """
    基于题面公开约束（遮罩、行列和、行列最小值）求解并生成答案字符串。
    要求唯一解；若无唯一解或超时，抛出异常。
    """
    start_t = time.time()
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    known, fills = _build_known_cell_map_from_masks(grid, fill_symbol, block_symbol, across_dir, down_dir, across_mask, down_mask)

    if len(row_sums) != rows or len(col_sums) != cols:
        raise ValueError('Row/Col sum length mismatch')
    if len(row_mins) != rows or len(col_mins) != cols:
        raise ValueError('Row/Col min length mismatch')

    row_remain = row_sums[:]
    col_remain = col_sums[:]
    for (r, c), ch in known.items():
        val = letter_value(ch)
        row_remain[r] -= val
        col_remain[c] -= val

    unknown_cells = [pos for pos in fills if pos not in known]
    row_unknown_counts: List[int] = [0]*rows
    col_unknown_counts: List[int] = [0]*cols
    for (r, c) in unknown_cells:
        row_unknown_counts[r] += 1
        col_unknown_counts[c] += 1

    # 行列已知最小值与必要性判断
    row_known_min: List[Optional[int]] = [None]*rows
    col_known_min: List[Optional[int]] = [None]*cols
    for (r, c), ch in known.items():
        v = letter_value(ch)
        row_known_min[r] = v if (row_known_min[r] is None or v < row_known_min[r]) else row_known_min[r]
        col_known_min[c] = v if (col_known_min[c] is None or v < col_known_min[c]) else col_known_min[c]

    row_need_min: List[bool] = [False]*rows
    col_need_min: List[bool] = [False]*cols
    for r in range(rows):
        km = row_known_min[r]
        if km is not None and km < row_mins[r]:
            raise ValueError('Row min infeasible')
        if km is None or km > row_mins[r]:
            if row_unknown_counts[r] == 0:
                raise ValueError('Row min cannot be satisfied')
            row_need_min[r] = True
    for c in range(cols):
        km = col_known_min[c]
        if km is not None and km < col_mins[c]:
            raise ValueError('Col min infeasible')
        if km is None or km > col_mins[c]:
            if col_unknown_counts[c] == 0:
                raise ValueError('Col min cannot be satisfied')
            col_need_min[c] = True

    # 基础上下界剪枝
    for r in range(rows):
        min_possible = max(row_mins[r], 1)*row_unknown_counts[r]
        max_possible = 26*row_unknown_counts[r]
        if not (min_possible <= row_remain[r] <= max_possible):
            raise ValueError('Row bound infeasible')
    for c in range(cols):
        min_possible = max(col_mins[c], 1)*col_unknown_counts[c]
        max_possible = 26*col_unknown_counts[c]
        if not (min_possible <= col_remain[c] <= max_possible):
            raise ValueError('Col bound infeasible')

    def score_cell(cell: Tuple[int,int]) -> Tuple[int,int,int]:
        r, c = cell
        return (row_unknown_counts[r], col_unknown_counts[c], row_remain[r] + col_remain[c])
    unknown_cells.sort(key=score_cell)

    solutions = []
    assign: Dict[Tuple[int,int], str] = {}
    row_need_min_left = [1 if row_need_min[r] else 0 for r in range(rows)]
    col_need_min_left = [1 if col_need_min[c] else 0 for c in range(cols)]

    def bounds_ok(r: int, c: int) -> bool:
        min_r = max(row_mins[r], 1)*(row_unknown_counts[r])
        max_r = 26*(row_unknown_counts[r])
        if not (min_r <= row_remain[r] <= max_r):
            return False
        min_c = max(col_mins[c], 1)*(col_unknown_counts[c])
        max_c = 26*(col_unknown_counts[c])
        if not (min_c <= col_remain[c] <= max_c):
            return False
        if row_need_min_left[r] == 1 and row_unknown_counts[r] == 0:
            return False
        if col_need_min_left[c] == 1 and col_unknown_counts[c] == 0:
            return False
        return True

    def dfs(idx: int):
        if time.time() - start_t > time_limit_sec:
            return
        if len(solutions) > 1:
            return
        if idx == len(unknown_cells):
            if all(v == 0 for v in row_remain) and all(v == 0 for v in col_remain):
                if sum(row_need_min_left) == 0 and sum(col_need_min_left) == 0:
                    solutions.append(assign.copy())
            return
        r, c = unknown_cells[idx]
        min_v = max(1, row_remain[r] - 26*(row_unknown_counts[r]-1))
        max_v = min(26, row_remain[r] - max(row_mins[r], 1)*(row_unknown_counts[r]-1))
        min_v = max(min_v, col_remain[c] - 26*(col_unknown_counts[c]-1))
        max_v = min(max_v, col_remain[c] - max(col_mins[c], 1)*(col_unknown_counts[c]-1))
        min_v = max(min_v, row_mins[r], col_mins[c])
        if min_v > max_v:
            return
        candidates = list(range(min_v, max_v+1))
        r_force = None
        c_force = None
        if row_need_min_left[r] == 1 and row_unknown_counts[r] == 1:
            r_force = row_mins[r]
        if col_need_min_left[c] == 1 and col_unknown_counts[c] == 1:
            c_force = col_mins[c]
        if r_force is not None and c_force is not None and r_force != c_force:
            return
        if r_force is not None:
            candidates = [v for v in candidates if v == r_force]
        if c_force is not None:
            candidates = [v for v in candidates if v == c_force]
        if not candidates:
            return

        for v in candidates:
            ch = chr(ord('A') + v - 1)
            assign[(r, c)] = ch
            row_remain[r] -= v
            col_remain[c] -= v
            row_unknown_counts[r] -= 1
            col_unknown_counts[c] -= 1
            min_hit_row = False
            min_hit_col = False
            if v == row_mins[r] and row_need_min_left[r] == 1:
                row_need_min_left[r] = 0
                min_hit_row = True
            if v == col_mins[c] and col_need_min_left[c] == 1:
                col_need_min_left[c] = 0
                min_hit_col = True

            if bounds_ok(r, c):
                dfs(idx + 1)

            # 回溯恢复
            if min_hit_row:
                row_need_min_left[r] = 1
            if min_hit_col:
                col_need_min_left[c] = 1
            row_unknown_counts[r] += 1
            col_unknown_counts[c] += 1
            row_remain[r] += v
            col_remain[c] += v
            del assign[(r, c)]
            if len(solutions) > 1:
                return

    dfs(0)
    if len(solutions) != 1:
        raise ValueError('Non-unique or no solution under public constraints')
    sol = solutions[0]
    filled: List[List[str]] = [[block_symbol if grid[r][c] == block_symbol else None for c in range(cols)] for r in range(rows)]
    for (r, c) in [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == fill_symbol]:
        if (r, c) in known:
            filled[r][c] = known[(r, c)]
        else:
            filled[r][c] = sol[(r, c)]
    row_strs = [' '.join(filled[r]) for r in range(rows)]
    return f'[[{",".join(row_strs)}]]'

# ---------------------------
# 生成辅助：在生成阶段尝试提升遮罩唯一性与难度（加入最小值约束）
# ---------------------------

def _mask_lists_to_mutable(across_mask: List[str], down_mask: List[str]) -> Tuple[List[List[str]], List[List[str]]]:
    return [list(s) for s in across_mask], [list(s) for s in down_mask]

def _mutable_to_mask_lists(a_chars: List[List[str]], d_chars: List[List[str]]) -> Tuple[List[str], List[str]]:
    return [''.join(cs) for cs in a_chars], [''.join(cs) for cs in d_chars]

def _segment_has_unknown(chars: List[str], mask_symbol: str) -> bool:
    return any(ch == mask_symbol for ch in chars)

def _build_across_mask_cells(grid, fill_symbol, block_symbol, across_dir, across_mask) -> Dict[Tuple[int,int], Tuple[int,int,int,int]]:
    """
    返回字典：(r,c) -> (seg_idx, i_in_seg, length, char_index_in_mask)
    用于在需要时将某格的横向遮罩字符设置为 mask_symbol。
    """
    segs = find_across_segments(grid, fill_symbol, block_symbol, across_dir)
    mapping: Dict[Tuple[int,int], Tuple[int,int,int,int]] = {}
    for seg_idx, (r, start_c, length) in enumerate(segs):
        for i in range(length):
            c = start_c + i
            mask_idx = i if across_dir == 'L2R' else (length - 1 - i)
            mapping[(r, c)] = (seg_idx, i, length, mask_idx)
    return mapping

def _build_down_mask_cells(grid, fill_symbol, block_symbol, down_dir, down_mask) -> Dict[Tuple[int,int], Tuple[int,int,int,int]]:
    """
    返回字典：(r,c) -> (seg_idx, i_in_seg, length, char_index_in_mask)
    """
    segs = find_down_segments(grid, fill_symbol, block_symbol, down_dir)
    mapping: Dict[Tuple[int,int], Tuple[int,int,int,int]] = {}
    for seg_idx, (start_r, c, length) in enumerate(segs):
        cells: List[Tuple[int, int]] = [(start_r + i, c) for i in range(length)]
        if down_dir == 'B2T':
            cells = list(reversed(cells))
        for i, (r, cc) in enumerate(cells):
            mapping[(r, cc)] = (seg_idx, i, length, i)
    return mapping

def _avoid_double_reveal(grid, fill_symbol, block_symbol, across_dir, down_dir, mask_symbol, across_mask, down_mask):
    """
    若同一格在横向和纵向均被揭示，遮掉一侧（优先遮掉对应更长段的一侧或纵向）。
    同时确保每个长度>=2的段至少有一个未知位。
    """
    a_map = _build_across_mask_cells(grid, fill_symbol, block_symbol, across_dir, across_mask)
    d_map = _build_down_mask_cells(grid, fill_symbol, block_symbol, down_dir, down_mask)
    a_chars = [list(s) for s in across_mask]
    d_chars = [list(s) for s in down_mask]

    for (r, c), (aseg_idx, ai, alen, amask_idx) in a_map.items():
        if (r, c) not in d_map:
            continue
        dseg_idx, di, dlen, dmask_idx = d_map[(r, c)]
        ac = a_chars[aseg_idx][amask_idx]
        dc = d_chars[dseg_idx][dmask_idx]
        if ac != mask_symbol and dc != mask_symbol:
            if alen > dlen:
                d_chars[dseg_idx][dmask_idx] = mask_symbol
            elif dlen > alen:
                a_chars[aseg_idx][amask_idx] = mask_symbol
            else:
                d_chars[dseg_idx][dmask_idx] = mask_symbol

    for idx, chars in enumerate(a_chars):
        if len(chars) >= 2 and all(ch != mask_symbol for ch in chars):
            pos = random.randrange(len(chars))
            a_chars[idx][pos] = mask_symbol
    for idx, chars in enumerate(d_chars):
        if len(chars) >= 2 and all(ch != mask_symbol for ch in chars):
            pos = random.randrange(len(chars))
            d_chars[idx][pos] = mask_symbol

    return [''.join(cs) for cs in a_chars], [''.join(cs) for cs in d_chars]

def _make_across_masks(grid: List[List[str]], across: List[str],
                       fill_symbol: str, block_symbol: str,
                       across_dir: str, mask_symbol: str, base_ratio: float) -> List[str]:
    """
    依据横向段与 across 单词生成遮罩：
    - 遮罩索引方向与 across_dir 一致（L2R: 左到右；R2L: 右到左）
    - 长度>=2的段：至少一个未知位(mask_symbol)，且至少一个已知字母
    - 长度=1的段：随机揭示或隐藏
    """
    segs = find_across_segments(grid, fill_symbol, block_symbol, across_dir)
    if len(segs) != len(across):
        raise ValueError('Across words count does not match across segments')
    masks: List[str] = []
    for idx, (_, _, length) in enumerate(segs):
        word = across[idx]
        if len(word) != length:
            raise ValueError('Across word length mismatch while making masks')
        # 初始：按 base_ratio 随机未知/已知
        chars = []
        for j in range(length):
            if length == 1:
                # 单字母段：随机揭示或隐藏
                reveal = random.random() < 0.5
            else:
                reveal = random.random() > base_ratio
            if reveal:
                # 已知位直接填真实字母；遮罩方向与填写方向一致：索引 j 对应 word[j]
                chars.append(word[j])
            else:
                chars.append(mask_symbol)
        if length >= 2:
            # 保证至少一个未知
            if all(ch != mask_symbol for ch in chars):
                pos = random.randrange(length)
                chars[pos] = mask_symbol
            # 保证至少一个已知
            if all(ch == mask_symbol for ch in chars):
                pos = random.randrange(length)
                chars[pos] = word[pos]
        masks.append(''.join(chars))
    return masks

def _make_down_masks(grid: List[List[str]], down: List[str],
                     fill_symbol: str, block_symbol: str,
                     down_dir: str, mask_symbol: str, base_ratio: float) -> List[str]:
    """
    依据纵向段与 down 单词生成遮罩：
    - 遮罩索引方向与 down_dir 一致（T2B: 上到下；B2T: 下到上）
    - 长度>=2的段：至少一个未知位(mask_symbol)，且至少一个已知字母
    - 长度=1的段：随机揭示或隐藏
    """
    segs = find_down_segments(grid, fill_symbol, block_symbol, down_dir)
    if len(segs) != len(down):
        raise ValueError('Down words count does not match down segments')
    masks: List[str] = []
    for idx, (_, _, length) in enumerate(segs):
        word = down[idx]
        if len(word) != length:
            raise ValueError('Down word length mismatch while making masks')
        chars = []
        for j in range(length):
            if length == 1:
                reveal = random.random() < 0.5
            else:
                reveal = random.random() > base_ratio
            if reveal:
                chars.append(word[j])
            else:
                chars.append(mask_symbol)
        if length >= 2:
            if all(ch != mask_symbol for ch in chars):
                pos = random.randrange(length)
                chars[pos] = mask_symbol
            if all(ch == mask_symbol for ch in chars):
                pos = random.randrange(length)
                chars[pos] = word[pos]
        masks.append(''.join(chars))
    return masks

def gen_masks(grid: List[List[str]], across: List[str], down: List[str],
              fill_symbol: str, block_symbol: str, across_dir: str, down_dir: str, mask_symbol: str) -> Tuple[List[str], List[str]]:
    """
    生成 across_mask 与 down_mask：
    - 初始遮罩比例在 [0.25, 0.5] 随机
    - 对长度>=2段：至少保留一个已知字母且至少有一个未知位
    - 对长度=1段：随机揭示或隐藏（由唯一性验证筛选）
    - 避免双侧同时揭示
    """
    base_ratio = random.uniform(0.25, 0.5)
    across_mask = _make_across_masks(grid, across, fill_symbol, block_symbol, across_dir, mask_symbol, base_ratio)
    down_mask = _make_down_masks(grid, down, fill_symbol, block_symbol, down_dir, mask_symbol, base_ratio)
    across_mask, down_mask = _avoid_double_reveal(grid, fill_symbol, block_symbol, across_dir, down_dir, mask_symbol, across_mask, down_mask)
    return across_mask, down_mask

def _check_row_col_unknowns(grid: List[List[str]], fill_symbol: str, block_symbol: str,
                            across_dir: str, down_dir: str,
                            across_mask: List[str], down_mask: List[str],
                            require_row_col_unknown: bool, mask_symbol: str) -> bool:
    """
    检查有可填格的行/列是否仍保留至少一个未知位（用于避免显见线索）。
    """
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    try:
        known_map, _ = _build_known_cell_map_from_masks(grid, fill_symbol, block_symbol, across_dir, down_dir, across_mask, down_mask)
    except Exception:
        return False
    row_has_fill = [False]*rows
    col_has_fill = [False]*cols
    row_unknown = [False]*rows
    col_unknown = [False]*cols
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == fill_symbol:
                row_has_fill[r] = True
                col_has_fill[c] = True
                if (r, c) not in known_map:
                    row_unknown[r] = True
                    col_unknown[c] = True
    if not require_row_col_unknown:
        return True
    for r in range(rows):
        if row_has_fill[r] and not row_unknown[r]:
            return False
    for c in range(cols):
        if col_has_fill[c] and not col_unknown[c]:
            return False
    return True

def _reveal_one_cell_minimally(grid: List[List[str]], filled: List[List[str]],
                               fill_symbol: str, block_symbol: str,
                               across_dir: str, down_dir: str, mask_symbol: str,
                               across_mask: List[str], down_mask: List[str],
                               require_row_col_unknown: bool = True) -> Optional[Tuple[List[str], List[str]]]:
    """
    在不破坏段长≥2至少一未知、且可选地保持每行每列至少一未知的前提下，最小增量揭示一个格子的字母。
    返回新的遮罩对；若无法找到合规位置返回 None。
    """
    a_map = _build_across_mask_cells(grid, fill_symbol, block_symbol, across_dir, across_mask)
    d_map = _build_down_mask_cells(grid, fill_symbol, block_symbol, down_dir, down_mask)
    a_chars_mut, d_chars_mut = _mask_lists_to_mutable(across_mask, down_mask)
    candidates: List[Tuple[int,int]] = []
    for (r, c), (aseg_idx, ai, alen, amask_idx) in a_map.items():
        if grid[r][c] != fill_symbol:
            continue
        dseg_idx, di, dlen, dmask_idx = d_map[(r, c)]
        a_known = a_chars_mut[aseg_idx][amask_idx] != mask_symbol
        d_known = d_chars_mut[dseg_idx][dmask_idx] != mask_symbol
        if not (a_known and d_known):
            candidates.append((r, c))
    random.shuffle(candidates)
    for (r, c) in candidates:
        ch = filled[r][c]
        aseg_idx, ai, alen, amask_idx = a_map[(r, c)]
        dseg_idx, di, dlen, dmask_idx = d_map[(r, c)]
        for mode in ['across', 'down']:
            a_chars = [row[:] for row in a_chars_mut]
            d_chars = [row[:] for row in d_chars_mut]
            if mode == 'across' and a_chars[aseg_idx][amask_idx] == mask_symbol:
                a_chars[aseg_idx][amask_idx] = ch
            elif mode == 'down' and d_chars[dseg_idx][dmask_idx] == mask_symbol:
                d_chars[dseg_idx][dmask_idx] = ch
            else:
                continue
            if alen >= 2 and not _segment_has_unknown(a_chars[aseg_idx], mask_symbol):
                continue
            if dlen >= 2 and not _segment_has_unknown(d_chars[dseg_idx], mask_symbol):
                continue
            new_across, new_down = _mutable_to_mask_lists(a_chars, d_chars)
            if not _check_row_col_unknowns(grid, fill_symbol, block_symbol, across_dir, down_dir, new_across, new_down, require_row_col_unknown, mask_symbol):
                continue
            return new_across, new_down
    return None

def _force_reveal_until_unique(grid: List[List[str]],
                               across: List[str], down: List[str],
                               fill_symbol: str, block_symbol: str,
                               across_dir: str, down_dir: str,
                               mask_symbol: str,
                               base_across_mask: List[str], base_down_mask: List[str],
                               row_sums: List[int], col_sums: List[int],
                               row_mins: List[int], col_mins: List[int],
                               per_try_time_limit: float) -> Tuple[List[str], List[str]]:
    """
    兜底策略：放宽展示约束，逐格揭示真实字母，直到唯一解。
    """
    filled = solve_crossword(grid, across, down, fill_symbol, block_symbol, across_dir, down_dir)
    a_map = _build_across_mask_cells(grid, fill_symbol, block_symbol, across_dir, base_across_mask)
    d_map = _build_down_mask_cells(grid, fill_symbol, block_symbol, down_dir, base_down_mask)
    a_chars_mut, d_chars_mut = _mask_lists_to_mutable(base_across_mask, base_down_mask)

    def verify_current(a_chars_list: List[List[str]], d_chars_list: List[List[str]]) -> bool:
        a_masks, d_masks = _mutable_to_mask_lists(a_chars_list, d_chars_list)
        return verify_unique_masked(grid, a_masks, d_masks, row_sums, col_sums, row_mins, col_mins,
                                    fill_symbol, block_symbol, across_dir, down_dir, mask_symbol,
                                    time_limit_sec=per_try_time_limit)

    if verify_current(a_chars_mut, d_chars_mut):
        return _mutable_to_mask_lists(a_chars_mut, d_chars_mut)

    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    fill_cells = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == fill_symbol]

    max_steps = rows * cols * 4
    steps = 0
    while steps < max_steps:
        steps += 1
        both_unknown = []
        one_unknown = []
        for (r, c) in fill_cells:
            aseg_idx, ai, alen, amask_idx = a_map[(r, c)]
            dseg_idx, di, dlen, dmask_idx = d_map[(r, c)]
            a_unknown = (a_chars_mut[aseg_idx][amask_idx] == mask_symbol)
            d_unknown = (d_chars_mut[dseg_idx][dmask_idx] == mask_symbol)
            if a_unknown and d_unknown:
                both_unknown.append((r, c))
            elif a_unknown or d_unknown:
                one_unknown.append((r, c))
        candidates = both_unknown if both_unknown else one_unknown
        if not candidates:
            break
        random.shuffle(candidates)
        r, c = candidates[0]
        ch = filled[r][c]
        aseg_idx, ai, alen, amask_idx = a_map[(r, c)]
        dseg_idx, di, dlen, dmask_idx = d_map[(r, c)]
        if a_chars_mut[aseg_idx][amask_idx] == mask_symbol:
            a_chars_mut[aseg_idx][amask_idx] = ch
        elif d_chars_mut[dseg_idx][dmask_idx] == mask_symbol:
            d_chars_mut[dseg_idx][dmask_idx] = ch
        if verify_current(a_chars_mut, d_chars_mut):
            return _mutable_to_mask_lists(a_chars_mut, d_chars_mut)

    # 仍未唯一：完全揭示
    for (r, c) in fill_cells:
        ch = filled[r][c]
        aseg_idx, ai, alen, amask_idx = a_map[(r, c)]
        dseg_idx, di, dlen, dmask_idx = d_map[(r, c)]
        if a_chars_mut[aseg_idx][amask_idx] == mask_symbol:
            a_chars_mut[aseg_idx][amask_idx] = ch
        if d_chars_mut[dseg_idx][dmask_idx] == mask_symbol:
            d_chars_mut[dseg_idx][dmask_idx] = ch
    return _mutable_to_mask_lists(a_chars_mut, d_chars_mut)

def improve_masks_for_uniqueness(grid: List[List[str]],
                                 across: List[str], down: List[str],
                                 fill_symbol: str, block_symbol: str,
                                 across_dir: str, down_dir: str,
                                 mask_symbol: str,
                                 max_attempts: int = 14,
                                 per_try_time_limit: float = 150.0) -> Tuple[List[str], List[str]]:
    """
    生成遮罩后，尝试在不同遮罩比例下找到通过唯一性验证且不显著降低难度的遮罩。
    若未找到，采用最小增量揭示策略强制达到唯一解；
    若仍失败，进入兜底：逐格揭示真实字母直到唯一（必要时完全揭示）。
    验证时纳入行列最小值约束以增强剪枝。
    """
    # 生成行列和与最小值用于唯一性验证
    row_sums = compute_row_sums(grid, across, down, fill_symbol, block_symbol, across_dir, down_dir)
    col_sums = compute_col_sums(grid, across, down, fill_symbol, block_symbol, across_dir, down_dir)
    row_mins = compute_row_mins(grid, across, down, fill_symbol, block_symbol, across_dir, down_dir)
    col_mins = compute_col_mins(grid, across, down, fill_symbol, block_symbol, across_dir, down_dir)

    reveal_candidates = [0.3, 0.35, 0.4, 0.45, random.uniform(0.25, 0.5), 0.5, 0.55, 0.6, 0.65, 0.7]
    random.shuffle(reveal_candidates)

    for ratio in reveal_candidates[:max_attempts]:
        across_mask = _make_across_masks(grid, across, fill_symbol, block_symbol, across_dir, mask_symbol, ratio)
        down_mask = _make_down_masks(grid, down, fill_symbol, block_symbol, down_dir, mask_symbol, ratio)
        across_mask, down_mask = _avoid_double_reveal(grid, fill_symbol, block_symbol, across_dir, down_dir, mask_symbol, across_mask, down_mask)

        ok_struct = _check_row_col_unknowns(grid, fill_symbol, block_symbol, across_dir, down_dir, across_mask, down_mask, True, mask_symbol)
        if not ok_struct:
            continue

        if verify_unique_masked(grid, across_mask, down_mask, row_sums, col_sums, row_mins, col_mins,
                                fill_symbol, block_symbol, across_dir, down_dir, mask_symbol,
                                time_limit_sec=per_try_time_limit):
            return across_mask, down_mask

    # 强制唯一：最小增量揭示策略
    filled = solve_crossword(grid, across, down, fill_symbol, block_symbol, across_dir, down_dir)
    for require_row_col_unknown in [True, False]:
        ratio = 0.35
        across_mask = _make_across_masks(grid, across, fill_symbol, block_symbol, across_dir, mask_symbol, ratio)
        down_mask = _make_down_masks(grid, down, fill_symbol, block_symbol, down_dir, mask_symbol, ratio)
        across_mask, down_mask = _avoid_double_reveal(grid, fill_symbol, block_symbol, across_dir, down_dir, mask_symbol, across_mask, down_mask)
        if verify_unique_masked(grid, across_mask, down_mask, row_sums, col_sums, row_mins, col_mins,
                                fill_symbol, block_symbol, across_dir, down_dir, mask_symbol,
                                time_limit_sec=per_try_time_limit):
            return across_mask, down_mask
        steps = 0
        max_steps = len(grid)*len(grid[0])*3
        while steps < max_steps:
            steps += 1
            res = _reveal_one_cell_minimally(grid, filled, fill_symbol, block_symbol, across_dir, down_dir, mask_symbol,
                                             across_mask, down_mask, require_row_col_unknown=require_row_col_unknown)
            if res is None:
                break
            across_mask, down_mask = res
            if verify_unique_masked(grid, across_mask, down_mask, row_sums, col_sums, row_mins, col_mins,
                                    fill_symbol, block_symbol, across_dir, down_dir, mask_symbol,
                                    time_limit_sec=per_try_time_limit):
                return across_mask, down_mask

    # 兜底：逐格揭示直到唯一（必要时全面揭示）
    base_ratio = 0.3
    base_across = _make_across_masks(grid, across, fill_symbol, block_symbol, across_dir, mask_symbol, base_ratio)
    base_down = _make_down_masks(grid, down, fill_symbol, block_symbol, down_dir, mask_symbol, base_ratio)
    base_across, base_down = _avoid_double_reveal(grid, fill_symbol, block_symbol, across_dir, down_dir, mask_symbol, base_across, base_down)
    final_across, final_down = _force_reveal_until_unique(grid, across, down, fill_symbol, block_symbol, across_dir, down_dir,
                                                          mask_symbol, base_across, base_down, row_sums, col_sums, row_mins, col_mins, per_try_time_limit)
    return final_across, final_down