# puzzle_24_6.py
# 自定义算子：随机生成可解且满足一组可变规则的 3×3 字母方阵场景（强化版）
# 统一字母编码为标准映射：A->0, B->1, …, Z->25
# 特性：
# - 以对称构型生成方阵：行词与列词集合相同，保证潜在可解
# - 规则池包含：主对角线对称(diag_sym，必选)、副对角线回文(anti_pal)、中心为元音(center_vowel)
#              新增：中列字母互不相同(midcol_distinct)、四角恰好一对相同(corners_one_pair)、边框编码和为偶数(border_even)
# - 仅在当前场景满足某可选规则时才将该规则加入题面规则
# - across 与 down 的顺序各自独立随机打乱
# - 返回 letters 为去重且保序的字母列表；规则文本多样化

import random
from typing import Dict, List

def _pick_rule_text(rule_key: str) -> str:
    if rule_key == 'diag_sym':
        cands = [
            '字母方阵沿主对角线对称',
            '关于主对角线的镜像对称成立',
            '主对角线两侧对应位置字母相同'
        ]
        return random.choice(cands)
    if rule_key == 'anti_pal':
        cands = [
            '副对角线从右上到左下构成回文',
            '副对角线两端字母相同',
            '右上与左下单元的字母一致'
        ]
        return random.choice(cands)
    if rule_key == 'center_vowel':
        cands = [
            '中心格必须是元音之一 A E I O U',
            '中心位置为元音 A E I O U 中的任意一个',
            '中心单元包含元音 A E I O U'
        ]
        return random.choice(cands)
    if rule_key == 'midcol_distinct':
        cands = [
            '中列三格的字母互不相同',
            '第二列的三个字母两两不同',
            '中列不存在重复字母'
        ]
        return random.choice(cands)
    if rule_key == 'corners_one_pair':
        cands = [
            '四个角中恰好有一对相同字母',
            '四角两两比较中仅出现一次相等',
            '角上的字母仅有一处重复配对'
        ]
        return random.choice(cands)
    if rule_key == 'border_even':
        cands = [
            '边框字母的字母编码之和为偶数',
            '外圈八格的字母编码总和是偶数',
            '边框位置字母的编号和为偶数'
        ]
        return random.choice(cands)
    return ''

def gen_word_square3() -> Dict[str, List[str]]:
    """
    生成一个满足基础构型与随机规则的 3×3 场景：
      a b c
      b v f
      c f i
    其中 v 为元音，a b c f i 为不同辅音。
    返回：
    {
      'across': [w1, w2, w3],  # 行词，打乱顺序
      'down':   [w1, w2, w3],  # 列词，打乱顺序
      'letters': [去重保序的字母列表],
      'rules': ['diag_sym', 'anti_pal', ...],  # 被选中的规则键
      'rules_text': ['中文规则说明1', '中文规则说明2', ...]
    }
    说明：
    - diag_sym 必选；
    - 其他规则仅在当前场景满足时才可能被选中；
    - 字母编码采用标准映射 A->0, …, Z->25。
    """
    vowels = ['A', 'E', 'I', 'O', 'U']
    center = random.choice(vowels)

    # 选取5个不同辅音
    consonants_pool = [ch for ch in 'BCDFGHJKLMNPQRSTVWXYZ' if ch not in vowels]
    a, b, c, f, i = random.sample(consonants_pool, 5)

    # 构造基础 3×3 字母方阵的行词
    w1 = a + b + c
    w2 = b + center + f
    w3 = c + f + i
    words = [w1, w2, w3]

    # letters 按首次出现的顺序去重（用于展示，不参与编码）
    seq = w1 + w2 + w3
    letters: List[str] = []
    for ch in seq:
        if ch not in letters:
            letters.append(ch)

    # 生成 across/down 的独立乱序版本
    across = words[:]
    down = words[:]
    random.shuffle(across)
    random.shuffle(down)

    # 基础方阵的具体布局（未打乱）：
    base_grid = [
        [a, b, c],
        [b, center, f],
        [c, f, i]
    ]

    # 使用标准编码 A->0…Z->25 计算结构性质
    def code(ch: str) -> int:
        return ord(ch) - 65

    # 边框位置坐标
    border_coords = [(0,0),(0,1),(0,2),(1,0),(1,2),(2,0),(2,1),(2,2)]
    border_sum = sum(code(base_grid[r][k]) for (r,k) in border_coords)
    border_even_ok = (border_sum % 2 == 0)

    # 中列字母互不相同（b, center, f）
    midcol_distinct_ok = (len({base_grid[0][1], base_grid[1][1], base_grid[2][1]}) == 3)

    # 四角仅有一对相同：角为 a, c, c, i
    corners = [base_grid[0][0], base_grid[0][2], base_grid[2][0], base_grid[2][2]]
    pairs = [(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)]
    equal_pairs = sum(1 for (u,v) in pairs if corners[u] == corners[v])
    corners_one_pair_ok = (equal_pairs == 1)

    # 规则池（必选+候选）
    chosen = ['diag_sym']
    candidates = []
    candidates.append('anti_pal')       # 右上 == 左下
    candidates.append('center_vowel')   # 中心为元音
    if midcol_distinct_ok:
        candidates.append('midcol_distinct')
    if corners_one_pair_ok:
        candidates.append('corners_one_pair')
    if border_even_ok:
        candidates.append('border_even')

    # 再选 2 或 3 条候选规则
    k = random.choice([2, 3]) if len(candidates) >= 3 else min(2, len(candidates))
    chosen.extend(random.sample(candidates, k))
    random.shuffle(chosen)

    rules_text = [_pick_rule_text(rk) for rk in chosen]

    return {
        'across': across,
        'down': down,
        'letters': letters,
        'rules': chosen,
        'rules_text': rules_text
    }