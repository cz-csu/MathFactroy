# puzzle_18_6.py
from typing import List, Dict, Tuple, Any
import random

# -----------------------
# 基础工具
# -----------------------
def idx(r: int, c: int, n: int) -> int:
    return r * n + c

def in_bounds(r: int, c: int, n: int) -> bool:
    return 0 <= r < n and 0 <= c < n

# -----------------------
# 方向与文本
# -----------------------
def choose_dir_mode(n: int) -> str:
    """
    随机选择方向模式：
    - 'orth': 上右下左
    - 'diag': 左上右上右下左下
    - 'eight': 八方向
    """
    modes = ['orth', 'eight', 'diag']
    weights = [0.45, 0.4, 0.15]
    return random.choices(modes, weights=weights, k=1)[0]

def get_direction_vectors(dir_mode: str) -> Dict[str, object]:
    """
    返回方向向量、名称与legend文本：
    - vectors: List[Tuple[dr, dc]]
    - names: List[str] 与编码一一对应
    - legend: 文本如 '0上 1右 2下 3左' 或 '0左上 1右上 2右下 3左下' 或 '0上 1右上 2右 3右下 4下 5左下 6左 7左上'
    """
    if dir_mode == 'orth':
        vectors = [(-1, 0), (0, 1), (1, 0), (0, -1)]
        names = ['上', '右', '下', '左']
    elif dir_mode == 'diag':
        vectors = [(-1, -1), (-1, 1), (1, 1), (1, -1)]
        names = ['左上', '右上', '右下', '左下']
    else:  # 'eight'
        vectors = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]
        names = ['上', '右上', '右', '右下', '下', '左下', '左', '左上']
    legend = ' '.join([f'{i}{names[i]}' for i in range(len(names))])
    return {'vectors': vectors, 'names': names, 'legend': legend}

def build_policy_text(block_on_numbers: bool) -> str:
    """
    返回阻挡文本片段：
    - True : '石墙和棋盘边界以及其他数字格'
    - False: '石墙和棋盘边界'
    """
    return '石墙和棋盘边界以及其他数字格' if block_on_numbers else '石墙和棋盘边界'

def choose_block_policy() -> bool:
    """
    选择是否将其他数字格视为阻挡，避免在 YAML 中直接依赖 random.choice。
    """
    return random.choice([True, False])

# -----------------------
# 覆盖与网格渲染
# -----------------------
def compute_cover_map(n: int, walls: List[int], nums_pos: List[int],
                      dir_vectors: List[Tuple[int, int]], block_on_numbers: bool) -> List[List[List[int]]]:
    """
    对每个数字格 i 与每个方向 d，计算沿该方向的可见空格路径（不含自身，遇阻即止）。
    阻挡：石墙与棋盘边界；若 block_on_numbers 为 True，则数字格也视为阻挡。
    返回 cover_map[i][d] -> 该方向上的可见空格索引列表。
    """
    walls_set = set(walls)
    nums_set = set(nums_pos)
    cover_map: List[List[List[int]]] = []
    for pos in nums_pos:
        r0, c0 = divmod(pos, n)
        dir_lists: List[List[int]] = []
        for (dr, dc) in dir_vectors:
            path: List[int] = []
            r, c = r0 + dr, c0 + dc
            while in_bounds(r, c, n):
                p = idx(r, c, n)
                if p in walls_set or (block_on_numbers and p in nums_set):
                    break
                path.append(p)
                r += dr
                c += dc
            dir_lists.append(path)
        cover_map.append(dir_lists)
    return cover_map

def format_dir_list(dirs: List[int]) -> str:
    """将方向编码列表转为逗号分隔字符串"""
    return ",".join(str(x) for x in dirs)

def format_grid_annotated(n: int, walls: List[int], nums_pos: List[int],
                          nums_val: List[int], ops_code: List[int]) -> List[str]:
    """
    渲染棋盘为 n 行字符串列表：
    - '#': 石墙
    - 'k=': 等于 k
    - 'k+': 至少 k
    - 'k-': 至多 k
    - '.': 空格
    """
    wall_set = set(walls)
    suffix_map = {0: '=', 1: '+', 2: '-'}
    ann_map = {p: f"{v}{suffix_map[o]}" for p, v, o in zip(nums_pos, nums_val, ops_code)}
    rows: List[str] = []
    for r in range(n):
        row_tokens = []
        for c in range(n):
            p = idx(r, c, n)
            if p in wall_set:
                row_tokens.append('#')
            elif p in ann_map:
                row_tokens.append(ann_map[p])
            else:
                row_tokens.append('.')
        rows.append(" ".join(row_tokens))
    return rows

def format_indexing(n: int, nums_pos: List[int]) -> str:
    """
    生成数字格编号到坐标的映射文本，编号从1开始，坐标采用1基：
    形如 '1:(r,c) 2:(r,c) ...'
    """
    parts: List[str] = []
    for k, p in enumerate(nums_pos, start=1):
        r, c = divmod(p, n)
        parts.append(f"{k}:({r+1},{c+1})")
    return " ".join(parts)

# -----------------------
# 随机墙与版面生成（改进：允许部分基础标注含糊）
# -----------------------
def _random_walls(n: int, wall_count: int, forbidden: List[int]) -> List[int]:
    """在避开 forbidden 的前提下随机采样石墙位置"""
    forb = set(forbidden)
    all_cells = [i for i in range(n * n) if i not in forb]
    wc = min(max(0, wall_count), len(all_cells))
    return random.sample(all_cells, wc)

def gen_layout(n: int, wall_count: int, num_count: int,
               dir_vectors: List[Tuple[int, int]], block_on_numbers: bool) -> Dict[str, List[int]]:
    """
    随机生成布局：
      - 随机放置石墙与数字格位置
      - 计算每个数字格各方向长度
      - 先为每个数字格选定一个解方向 solution_dirs[i]
      - 再为每个数字格设置标注关系（eq/ge/le）与数值，使部分格子存在多方向候选（含糊），再配合高级线索保证全局唯一解
    返回：
      'walls', 'nums_pos', 'nums_val', 'solution_dirs', 'ops_code'
    其中 ops_code: 0 eq 等于, 1 ge 至少, 2 le 至多
    """
    D = len(dir_vectors)
    max_wall_tries = 60
    max_pos_tries = 1000

    def pick_solution_dir(lengths: List[int]) -> int:
        """优先选取正长度方向，若全为0则选任意最大长度方向"""
        pos_dirs = [d for d, L in enumerate(lengths) if L > 0]
        if pos_dirs:
            return random.choice(pos_dirs)
        best_d = 0
        best_L = -1
        for d, L in enumerate(lengths):
            if L > best_L:
                best_L = L
                best_d = d
        return best_d

    def set_hint_for_cell(lengths: List[int], sol_d: int, prefer_ambiguous: bool) -> Tuple[int, int, bool]:
        """
        为单元设置运算符与数值。
        prefer_ambiguous=True 倾向产生多候选；返回 (op_code, value, is_unique_by_itself)
        """
        L_sol = lengths[sol_d]
        # 候选运算符概率
        ops = [0, 1, 2]  # eq, ge, le
        weights = [0.6, 0.25, 0.15]
        if prefer_ambiguous:
            weights = [0.4, 0.35, 0.25]
        op = random.choices(ops, weights=weights, k=1)[0]

        def unique_eq(val: int) -> bool:
            return lengths.count(val) == 1

        def unique_ge(th: int) -> bool:
            return sum(1 for L in lengths if L >= th) == 1

        def unique_le(th: int) -> bool:
            return sum(1 for L in lengths if L <= th) == 1

        if op == 0:  # eq
            val = L_sol
            is_uni = unique_eq(val)
            if prefer_ambiguous and is_uni:
                # 尝试 ge
                t_candidates = [t for t in range(1, L_sol + 1)]
                random.shuffle(t_candidates)
                for t in t_candidates:
                    if not unique_ge(t):
                        return (1, t, False)
                # 尝试 le（需 t >= L_sol）
                t_candidates = list(range(L_sol, (max(lengths) if lengths else L_sol) + 1))
                random.shuffle(t_candidates)
                for t in t_candidates:
                    if not unique_le(t):
                        return (2, t, False)
            return (0, val, is_uni)

        if op == 1:  # ge
            t_list = list(range(1, L_sol + 1)) if L_sol >= 1 else [0]
            random.shuffle(t_list)
            chosen_t = None
            for t in t_list:
                if prefer_ambiguous:
                    if not unique_ge(t):
                        chosen_t = t
                        break
                else:
                    chosen_t = t
                    break
            if chosen_t is None:
                chosen_t = L_sol
            return (1, chosen_t, unique_ge(chosen_t))

        # le
        t_list = list(range(L_sol, (max(lengths) if lengths else L_sol) + 1))
        random.shuffle(t_list)
        chosen_t = None
        for t in t_list:
            if prefer_ambiguous:
                if not unique_le(t):
                    chosen_t = t
                    break
            else:
                chosen_t = t
                break
        if chosen_t is None:
            chosen_t = L_sol
        return (2, chosen_t, unique_le(chosen_t))

    for wall_try in range(max_wall_tries):
        walls = _random_walls(n, wall_count, forbidden=[])
        blank = [i for i in range(n * n) if i not in set(walls)]
        if num_count > len(blank):
            wall_count = max(0, wall_count - 1)
            continue
        for _ in range(max_pos_tries):
            nums_pos = random.sample(blank, num_count)
            nums_pos.sort()
            cover = compute_cover_map(n, walls, nums_pos, dir_vectors, block_on_numbers)
            D = len(dir_vectors)
            solution_dirs: List[int] = []
            nums_val: List[int] = []
            ops_code: List[int] = []

            # 先选择每格的解方向
            per_lengths = [[len(cover[i][d]) for d in range(D)] for i in range(num_count)]
            for i in range(num_count):
                solution_dirs.append(pick_solution_dir(per_lengths[i]))

            # 目标：制造一定比例的含糊格
            target_amb_lo = max(1, num_count // 3)
            target_amb_hi = max(2, num_count // 2)
            target_amb = random.randint(target_amb_lo, target_amb_hi)
            amb_indices = set(random.sample(range(num_count), min(target_amb, num_count)))

            ok = True
            real_amb_cnt = 0
            for i in range(num_count):
                lengths = per_lengths[i]
                sol_d = solution_dirs[i]
                prefer_amb = (i in amb_indices)
                op_code, val, is_uni = set_hint_for_cell(lengths, sol_d, prefer_amb)
                L_sol = lengths[sol_d]
                if (op_code == 1 and L_sol < val) or (op_code == 2 and L_sol > val) or (op_code == 0 and L_sol != val):
                    ok = False
                    break
                if not is_uni:
                    real_amb_cnt += 1
                nums_val.append(val)
                ops_code.append(op_code)

            if not ok:
                continue

            if real_amb_cnt == 0 and num_count > 0:
                i = random.randrange(num_count)
                lengths = per_lengths[i]
                sol_d = solution_dirs[i]
                made = False
                L_sol = lengths[sol_d]
                # ge 尝试
                for t in range(1, L_sol + 1):
                    if sum(1 for L in lengths if L >= t) > 1:
                        ops_code[i] = 1
                        nums_val[i] = t
                        made = True
                        break
                if not made:
                    # le 尝试
                    for t in range(L_sol, (max(lengths) if lengths else L_sol) + 1):
                        if sum(1 for L in lengths if L <= t) > 1:
                            ops_code[i] = 2
                            nums_val[i] = t
                            made = True
                            break
                # 若仍未成功，保留原状

            return {
                'walls': walls,
                'nums_pos': nums_pos,
                'nums_val': nums_val,
                'solution_dirs': solution_dirs,
                'ops_code': ops_code
            }
        wall_count = max(0, wall_count - 1)

    # 兜底：构造较简单布局
    walls = []
    nums_pos: List[int] = []
    c = 1
    while len(nums_pos) < max(1, min(num_count, n - 2)) and c < n - 1:
        nums_pos.append(idx(0, c, n))
        c += 2
    nums_pos.sort()
    cover = compute_cover_map(n, walls, nums_pos, dir_vectors, block_on_numbers)
    D = len(dir_vectors)
    solution_dirs: List[int] = []
    nums_val: List[int] = []
    ops_code: List[int] = []
    for i, per_dir in enumerate(cover):
        lengths = [len(per_dir[d]) for d in range(D)]
        sol_d = pick_solution_dir(lengths)
        solution_dirs.append(sol_d)
        L_sol = lengths[sol_d]
        t = max(1, L_sol // 2) if L_sol > 0 else 0
        if sum(1 for L in lengths if L >= t) > 1:
            ops_code.append(1)
            nums_val.append(t)
        else:
            t2 = max(L_sol, max(lengths) if lengths else L_sol)
            if sum(1 for L in lengths if L <= t2) > 1:
                ops_code.append(2)
                nums_val.append(t2)
            else:
                ops_code.append(0)
                nums_val.append(L_sol)

    return {
        'walls': walls,
        'nums_pos': nums_pos,
        'nums_val': nums_val,
        'solution_dirs': solution_dirs,
        'ops_code': ops_code
    }

# -----------------------
# 高阶线索生成（增强版）
# -----------------------
def _codes_by_vector_group(vectors: List[Tuple[int, int]]) -> Dict[str, List[int]]:
    """
    按几何特征给出若干编码组：
    - 'nonneg_dr': dr >= 0
    - 'nonneg_dc': dc >= 0
    - 'nonpos_dr': dr <= 0
    - 'nonpos_dc': dc <= 0
    - 'zero_dr': dr == 0
    - 'zero_dc': dc == 0
    """
    groups: Dict[str, List[int]] = {
        'nonneg_dr': [],
        'nonneg_dc': [],
        'nonpos_dr': [],
        'nonpos_dc': [],
        'zero_dr': [],
        'zero_dc': []
    }
    for code, (dr, dc) in enumerate(vectors):
        if dr >= 0: groups['nonneg_dr'].append(code)
        if dc >= 0: groups['nonneg_dc'].append(code)
        if dr <= 0: groups['nonpos_dr'].append(code)
        if dc <= 0: groups['nonpos_dc'].append(code)
        if dr == 0: groups['zero_dr'].append(code)
        if dc == 0: groups['zero_dc'].append(code)
    return groups

def gen_advanced_clues(n: int, nums_pos: List[int], dir_vectors: List[Tuple[int, int]],
                       cover_map: List[List[List[int]]], vis_counts: List[List[int]],
                       solution_dirs: List[int]) -> Dict[str, object]:
    """
    生成复合线索：
    - 关系线索：方向编码不同、方向编码相邻、可见格数量差等于某值
    - 奇偶线索：可见格数量为奇数或偶数
    - 编码集合限制线索：方向编码属于给定集合
    返回包含线索索引、参数与可读文本。
    """
    num_count = len(nums_pos)
    D = len(dir_vectors)
    chosen_counts = [vis_counts[i][solution_dirs[i]] for i in range(num_count)]

    # 候选关系线索池
    pairs = [(i, j) for i in range(num_count) for j in range(i + 1, num_count)]
    random.shuffle(pairs)
    rel_i: List[int] = []
    rel_j: List[int] = []
    rel_kind_codes: List[int] = []
    rel_delta: List[int] = []
    rel_texts: List[str] = []

    target_rel_num = max(2, min(num_count - 1, int(2 + 0.6 * num_count)))
    for (i, j) in pairs:
        if len(rel_i) >= target_rel_num:
            break
        di = solution_dirs[i]
        dj = solution_dirs[j]
        ci = chosen_counts[i]
        cj = chosen_counts[j]

        kinds = [0, 1, 2]
        random.shuffle(kinds)
        placed = False
        for kind in kinds:
            if kind == 1:
                if abs(di - dj) == 1:
                    rel_i.append(i); rel_j.append(j)
                    rel_kind_codes.append(1); rel_delta.append(1)
                    rel_texts.append(f"第{i+1}个数字格与第{j+1}个数字格的方向编码相邻 差为1")
                    placed = True
                    break
            elif kind == 0:
                if di != dj:
                    rel_i.append(i); rel_j.append(j)
                    rel_kind_codes.append(0); rel_delta.append(0)
                    rel_texts.append(f"第{i+1}个数字格与第{j+1}个数字格的方向编码不同")
                    placed = True
                    break
            else:  # kind==2
                delta = ci - cj
                if delta != 0 and abs(delta) <= max(3, D + 1):
                    rel_i.append(i); rel_j.append(j)
                    rel_kind_codes.append(2); rel_delta.append(delta)
                    if delta > 0:
                        rel_texts.append(f"第{i+1}个数字格的可见格数量比第{j+1}个多{delta}")
                    else:
                        rel_texts.append(f"第{i+1}个数字格的可见格数量比第{j+1}个少{abs(delta)}")
                    placed = True
                    break

    # 奇偶线索（约半数）
    parity_idx: List[int] = []
    parity_is_odd: List[bool] = []
    parity_texts: List[str] = []
    candidates_parity = list(range(num_count))
    random.shuffle(candidates_parity)
    target_parity_num = max(1, (num_count + 1) // 2)
    for i in candidates_parity[:target_parity_num]:
        is_odd = (chosen_counts[i] % 2 == 1)
        parity_idx.append(i)
        parity_is_odd.append(is_odd)
        parity_texts.append(f"第{i+1}个数字格的可见格数量为{'奇数' if is_odd else '偶数'}")

    # 编码集合限制线索（约半数）
    groups = _codes_by_vector_group(dir_vectors)
    set_hint_idx: List[int] = []
    set_hint_sets: List[List[int]] = []
    set_texts: List[str] = []
    indices = list(range(num_count))
    random.shuffle(indices)
    target_set_num = max(1, (num_count + 1) // 2)
    used_indices = set()
    for i in indices:
        if len(set_hint_idx) >= target_set_num:
            break
        si = solution_dirs[i]
        candidate_sets = []
        for codes in groups.values():
            if si in codes and 2 <= len(codes) <= max(4, D - 1):
                candidate_sets.append(codes)
        if not candidate_sets:
            continue
        allowed = random.choice(candidate_sets)
        allowed = sorted(set(allowed))
        if len(allowed) > max(4, D - 1):
            allowed = sorted(random.sample(allowed, max(4, D - 1)))
        if len(allowed) < 2:
            continue
        if i in used_indices:
            continue
        set_hint_idx.append(i)
        set_hint_sets.append(allowed)
        used_indices.add(i)
        set_texts.append(f"第{i+1}个数字格的方向编码只能取下列之一 {' '.join(str(x) for x in allowed)}")

    # 打包文本
    lines: List[str] = []
    all_texts = []
    for t in rel_texts: all_texts.append(t)
    for t in parity_texts: all_texts.append(t)
    for t in set_texts: all_texts.append(t)
    for k, t in enumerate(all_texts, 1):
        lines.append(f"({k}) {t}")
    clues_text = "\n".join(lines)

    return {
        'rel_i': rel_i,
        'rel_j': rel_j,
        'rel_kind_codes': rel_kind_codes,
        'rel_delta': rel_delta,
        'parity_idx': parity_idx,
        'parity_is_odd': parity_is_odd,
        'set_hint_idx': set_hint_idx,
        'set_hint_sets': set_hint_sets,
        'clues_text': clues_text
    }

def collect_parity_values(vis_counts: List[List[int]]) -> Dict[str, List[List[int]]]:
    """
    为每个数字格收集该格各方向可见数量中的奇数集与偶数集：
    返回 {'odd_vals': List[List[int]], 'even_vals': List[List[int]]}
    """
    odd_vals: List[List[int]] = []
    even_vals: List[List[int]] = []
    for per_dir in vis_counts:
        odds = sorted(set([v for v in per_dir if v % 2 == 1]))
        evens = sorted(set([v for v in per_dir if v % 2 == 0]))
        odd_vals.append(odds)
        even_vals.append(evens)
    return {'odd_vals': odd_vals, 'even_vals': even_vals}

# -----------------------
# 线性聚合线索与参数（用于唯一性收紧）
# -----------------------
def compute_aggregators(dir_vectors: List[Tuple[int, int]],
                        solution_dirs: List[int],
                        vis_counts: List[List[int]]) -> Dict[str, Any]:
    """
    计算三条线性聚合线索所需的参数与文本：
    - total_dir_sum: 所有方向编码之和
    - group_codes/group_count/group_name_text: 选定的一组方向编码与个数
    - total_vis_sum: 所选方向的可见空格总数
    """
    D = len(dir_vectors)
    total_dir_sum = sum(solution_dirs)
    total_vis_sum = 0
    for i, d in enumerate(solution_dirs):
        total_vis_sum += vis_counts[i][d]

    # 构造候选方向组
    def _codes_by_vector_group(vectors: List[Tuple[int, int]]) -> Dict[str, List[int]]:
        groups: Dict[str, List[int]] = {
            'nonneg_dr': [],
            'nonneg_dc': [],
            'nonpos_dr': [],
            'nonpos_dc': [],
            'zero_dr': [],
            'zero_dc': []
        }
        for code, (dr, dc) in enumerate(vectors):
            if dr >= 0: groups['nonneg_dr'].append(code)
            if dc >= 0: groups['nonneg_dc'].append(code)
            if dr <= 0: groups['nonpos_dr'].append(code)
            if dc <= 0: groups['nonpos_dc'].append(code)
            if dr == 0: groups['zero_dr'].append(code)
            if dc == 0: groups['zero_dc'].append(code)
        return groups

    groups = _codes_by_vector_group(dir_vectors)
    name_map = {
        'nonneg_dr': '行位移非负的方向编码集合',
        'nonneg_dc': '列位移非负的方向编码集合',
        'nonpos_dr': '行位移非正的方向编码集合',
        'nonpos_dc': '列位移非正的方向编码集合',
        'zero_dr': '行位移为0的方向编码集合',
        'zero_dc': '列位移为0的方向编码集合'
    }
    candidates: List[Tuple[str, List[int]]] = []
    for k, codes in groups.items():
        if 2 <= len(codes) <= max(4, D - 1):
            candidates.append((k, sorted(set(codes))))
    if not candidates:
        # 兜底：随机抽取一个包含至少2个且至多D-1个编码的集合
        base = list(range(D))
        size = min(max(2, D // 2), max(D - 1, 2))
        chosen = sorted(random.sample(base, size))
        group_name_text = '特定方向编码集合'
        group_codes = chosen
    else:
        k, codes = random.choice(candidates)
        group_name_text = name_map.get(k, '特定方向编码集合')
        group_codes = codes

    group_set = set(group_codes)
    group_count = sum(1 for d in solution_dirs if d in group_set)

    # 文本行
    agg_text_lines = []
    agg_text_lines.append(f"所有数字格的方向编码之和等于 {total_dir_sum}")
    agg_text_lines.append(f"属于{group_name_text}的方向编码个数等于 {group_count} 集合为 {' '.join(str(x) for x in group_codes)}")
    agg_text_lines.append(f"所有数字格在所选方向上的可见空格总数等于 {total_vis_sum}")

    return {
        'total_dir_sum': total_dir_sum,
        'group_codes': group_codes,
        'group_count': group_count,
        'group_name_text': group_name_text,
        'total_vis_sum': total_vis_sum,
        'agg_text_lines': agg_text_lines
    }

# -----------------------
# 兼容执行器导入的通用函数
# -----------------------
def lexicographically_smallest(seq_list: List[List[Any]]) -> List[Any]:
    """
    返回字典序最小的列表；若为空列表则返回空列表。
    用于执行器在多解时按字典序挑选一个候选解的通用工具。
    """
    if not seq_list:
        return []
    best = seq_list[0]
    for s in seq_list[1:]:
        if s < best:
            best = s
    return best