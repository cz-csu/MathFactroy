# filename: cipher_15_5.py
import random
import string

# ----------------------------
# 随机生成明文：控制词数、是否包含数字与标点、是否注入J概率
# ----------------------------
def generate_plaintext(min_words: int, max_words: int, allow_digits: bool, allow_punct: bool, inject_j_prob: float) -> str:
    base_words = [
        'escort','team','bravo','rendezvous','grid','alpha','charlie','delta','report','secure',
        'vector','north','south','east','west','signal','radio','contact','approach','extract',
        'mission','window','target','intel','patrol','silent','steady','advance','hold','position',
        'marker','route','camp','station','cargo','supply','urgent','confirm','repeat','status',
        'launch','return','backup','harbor','sector','bridge','forest','river','hill'
    ]
    n = random.randint(max(min_words, 1), max_words)
    words = []
    for _ in range(n):
        w = random.choice(base_words)
        r = random.random()
        if r < 0.4:
            w = w.capitalize()
        elif r < 0.7:
            w = w.upper()
        if random.random() < max(0.0, min(inject_j_prob, 1.0)):
            jch = 'J' if random.random() < 0.5 else 'j'
            if random.random() < 0.5:
                w = jch + w
            else:
                w = w + jch
        words.append(w)
    sentence = ' '.join(words)

    if allow_digits and random.random() < 0.6:
        num = str(random.randint(1, 999))
        if random.random() < 0.5:
            sentence = sentence + ' ' + num
        else:
            sentence = num + ' ' + sentence

    if allow_punct:
        puncts = ['.', '!', '?', ',', ';', ':']
        if random.random() < 0.7:
            sentence = sentence + random.choice(puncts)
        if random.random() < 0.4:
            parts = sentence.split(' ')
            if parts:
                idx = random.randint(0, len(parts) - 1)
                parts[idx] = parts[idx] + random.choice(puncts)
                sentence = ' '.join(parts)
    return sentence

# ----------------------------
# 随机生成关键字：控制长度并以概率注入J
# ----------------------------
def generate_keyword(min_len: int, max_len: int, inject_j_prob: float) -> str:
    candidates = [
        'BRAVO','ESCORT','VECTOR','DELTA','CHARLIE','SECURE','CONTACT','MISSION','SILENT',
        'PATROL','INTEL','STATION','CARGO','SUPPLY','HARBOR','SECTOR','BRIDGE','FOREST','RIVER','HILL'
    ]
    base = random.choice(candidates)
    target_len = random.randint(min_len, max_len)
    while len(base) < target_len:
        ch = random.choice(string.ascii_uppercase)
        base += ch
    if len(base) > target_len:
        base = base[:target_len]
    if random.random() < max(0.0, min(inject_j_prob, 1.0)):
        pos = random.randint(0, len(base) - 1)
        base = base[:pos] + 'J' + base[pos + 1:]
    return base

# ----------------------------
# 生成诱饵规则配置
# ----------------------------
def generate_mask_spec():
    rule = 'even' if random.random() < 0.5 else 'odd'
    min_len = random.randint(2, 4)
    count = random.randint(1, 3)
    return {
        'open': '<<',
        'close': '>>',
        'rule': rule,
        'min_len': min_len,
        'count': count
    }

# ----------------------------
# 按诱饵规则在文本中注入诱饵段
# 保证至少有一个诱饵段会被剔除，至少一个诱饵段会被保留（若只有一个诱饵段则保证被剔除）
# ----------------------------
def inject_noise(text: str, mask_spec: dict) -> str:
    if text is None:
        text = ''
    open_m = mask_spec['open']
    close_m = mask_spec['close']
    rule = mask_spec['rule']
    min_len = mask_spec['min_len']
    count = mask_spec['count']
    parts = text.split(' ')
    positions = []
    for _ in range(count):
        positions.append(random.randint(0, len(parts)))
    def gen_decoy(length):
        return ''.join(random.choice(string.ascii_uppercase) for _ in range(length))
    def meets_rule(s):
        L = sum(1 for ch in s if 'A' <= ch <= 'Z')
        if rule == 'even':
            return (L % 2 == 0)
        else:
            return (L % 2 == 1)
    decoys = []
    ensure_remove_added = False
    ensure_keep_added = False
    for i in range(count):
        base_len = random.randint(min_len, min_len + 3)
        d = gen_decoy(base_len)
        if count == 1:
            if not meets_rule(d):
                d += 'A'
        else:
            if not ensure_remove_added:
                if not meets_rule(d):
                    d += 'A'
                ensure_remove_added = True
            elif not ensure_keep_added:
                if meets_rule(d):
                    d += 'A'
                ensure_keep_added = True
        decoys.append(d)
    for idx, pos in enumerate(sorted(positions, reverse=True)):
        segment = open_m + decoys[idx] + close_m
        if pos >= len(parts):
            parts.append(segment)
        else:
            parts.insert(pos, segment)
    return ' '.join(parts)

# ----------------------------
# 应用诱饵剔除规则
# ----------------------------
def apply_mask_rules(text: str, mask_spec: dict) -> str:
    if text is None:
        return ''
    open_m = mask_spec['open']
    close_m = mask_spec['close']
    rule = mask_spec['rule']
    out = []
    i = 0
    while i < len(text):
        if text.startswith(open_m, i):
            j = text.find(close_m, i + len(open_m))
            if j == -1:
                out.append(text[i])
                i += 1
                continue
            segment = text[i + len(open_m): j]
            L = sum(1 for ch in segment if 'A' <= ch <= 'Z')
            remove = (L % 2 == 0) if rule == 'even' else (L % 2 == 1)
            if remove:
                i = j + len(close_m)
                continue
            else:
                out.append(segment)
                i = j + len(close_m)
        else:
            out.append(text[i])
            i += 1
    return ''.join(out)

# ----------------------------
# 预处理：先按诱饵规则清理，再进行大小写与J处理，返回纯大写字母串
# merge_j=True 表示J合并到I；False表示删除J
# ----------------------------
def preprocess_and_unmask(text: str, merge_j: bool, mask_spec: dict) -> str:
    cleaned = apply_mask_rules(text, mask_spec)
    return preprocess_cipher_text_mode(cleaned, merge_j)

# ----------------------------
# 保留旧的预处理（删除J）以兼容
# ----------------------------
def preprocess_cipher_text(text: str) -> str:
    return preprocess_cipher_text_mode(text, merge_j=False)

# ----------------------------
# 预处理：模式化J的处理，返回纯大写字母串
# ----------------------------
def preprocess_cipher_text_mode(text: str, merge_j: bool) -> str:
    if text is None:
        return ''
    t = text.upper()
    letters = []
    for ch in t:
        if 'A' <= ch <= 'Z':
            if ch == 'J':
                if merge_j:
                    letters.append('I')
                else:
                    continue
            else:
                letters.append(ch)
    return ''.join(letters)

# ----------------------------
# 构建5x5网格
# ----------------------------
def build_polybius_grid_mode(keyword: str, merge_j: bool):
    if keyword is None:
        keyword = ''
    kw = keyword.upper()
    base_alpha = [c for c in string.ascii_uppercase if c != 'J']
    seen = set()
    seq = []
    for ch in kw:
        if 'A' <= ch <= 'Z':
            if ch == 'J':
                if merge_j:
                    ch = 'I'
                else:
                    continue
            if ch not in seen:
                seen.add(ch)
                seq.append(ch)
    for ch in base_alpha:
        if ch not in seen:
            seq.append(ch)
    grid = [seq[i*5:(i+1)*5] for i in range(5)]
    return grid

# ----------------------------
# 保留旧的构建网格（删除J）以兼容
# ----------------------------
def build_polybius_grid(keyword: str):
    return build_polybius_grid_mode(keyword, merge_j=False)

# ----------------------------
# 网格校验
# ----------------------------
def validate_grid(grid) -> bool:
    try:
        if not isinstance(grid, list) or len(grid) != 5:
            return False
        flat = []
        for row in grid:
            if not isinstance(row, list) or len(row) != 5:
                return False
            for ch in row:
                flat.append(ch)
        target = [c for c in string.ascii_uppercase if c != 'J']
        return sorted(flat) == sorted(target)
    except Exception:
        return False

# ----------------------------
# 生成字母->坐标映射（1-based）
# ----------------------------
def _grid_positions(grid):
    pos = {}
    for r in range(5):
        for c in range(5):
            pos[grid[r][c]] = (r + 1, c + 1)
    return pos

# ----------------------------
# 旧版坐标字符串以兼容
# ----------------------------
def encrypt_with_grid(processed_text: str, grid, as_bracket: bool = True) -> str:
    if processed_text is None:
        processed_text = ''
    pos = _grid_positions(grid)
    coords = []
    for ch in processed_text:
        if ch in pos:
            r, c = pos[ch]
            coords.append(f"{r}{c}")
    inner = ' '.join(coords)
    return f"[[{inner}]]" if as_bracket else inner

# ----------------------------
# 旧版坐标对列表以兼容
# ----------------------------
def encrypt_to_pairs(processed_text: str, grid):
    if processed_text is None:
        processed_text = ''
    pos = _grid_positions(grid)
    pairs = []
    for ch in processed_text:
        if ch in pos:
            r, c = pos[ch]
            pairs.append([r, c])
    return pairs

# ----------------------------
# 计算长度（避免在YAML中直接使用len）
# ----------------------------
def compute_length(s: str) -> int:
    return 0 if s is None else sum(1 for _ in s)

# ----------------------------
# 生成格式规范
# ----------------------------
def generate_format_spec():
    def labels_is_digits():
        return random.random() < 0.5
    def make_labels(use_digits: bool):
        if use_digits:
            return ['1','2','3','4','5']
        else:
            return ['A','B','C','D','E']
    row_labels = make_labels(labels_is_digits())
    col_labels = make_labels(labels_is_digits())
    row_first = True if random.random() < 0.5 else False
    sep = 'space' if random.random() < 0.5 else 'dash'
    wrap = 'brackets' if random.random() < 0.5 else 'parens'
    return {
        'row_labels': row_labels,
        'col_labels': col_labels,
        'row_first': row_first,
        'sep': sep,
        'wrap': wrap,
    }

# ----------------------------
# 使用格式规范加密为坐标字符串
# ----------------------------
def encrypt_with_format(processed_text: str, grid, format_spec: dict) -> str:
    if processed_text is None:
        processed_text = ''
    pos = _grid_positions(grid)
    rl = format_spec['row_labels']
    cl = format_spec['col_labels']
    row_first = format_spec['row_first']
    sep = ' ' if format_spec['sep'] == 'space' else '-'
    wrap_open = '[[' if format_spec['wrap'] == 'brackets' else '(('
    wrap_close = ']]' if format_spec['wrap'] == 'brackets' else '))'
    coords = []
    for ch in processed_text:
        if ch in pos:
            r, c = pos[ch]
            rlab = rl[r - 1]
            clab = cl[c - 1]
            pair = (rlab + clab) if row_first else (clab + rlab)
            coords.append(pair)
    inner = sep.join(coords)
    return wrap_open + inner + wrap_close

# ----------------------------
# 使用格式规范加密为坐标对列表（标签可能是数字或字母）
# ----------------------------
def encrypt_to_pairs_labelled(processed_text: str, grid, format_spec: dict):
    if processed_text is None:
        processed_text = ''
    pos = _grid_positions(grid)
    rl = format_spec['row_labels']
    cl = format_spec['col_labels']
    row_first = format_spec['row_first']
    pairs = []
    for ch in processed_text:
        if ch in pos:
            r, c = pos[ch]
            rlab = rl[r - 1]
            clab = cl[c - 1]
            if row_first:
                pairs.append([rlab, clab])
            else:
                pairs.append([clab, rlab])
    return pairs

# ----------------------------
# 无引号坐标对列表字符串格式化（与题面示例一致）
# ----------------------------
def format_pairs_noquote_list(pairs) -> str:
    inner = ', '.join([f"[{p[0]},{p[1]}]" for p in pairs])
    return f"[[{inner}]]"

# ----------------------------
# 生成格式说明的中文描述（更严谨版本）
# ----------------------------
def describe_format(format_spec: dict) -> str:
    rltype = '数字1到5' if format_spec['row_labels'][0] == '1' else '字母A到E'
    cltype = '数字1到5' if format_spec['col_labels'][0] == '1' else '字母A到E'
    order = '行标在前列标在后' if format_spec['row_first'] else '列标在前行标在后'
    sep = '空格分隔' if format_spec['sep'] == 'space' else '连字符分隔'
    wrap = '双中括号包裹' if format_spec['wrap'] == 'brackets' else '双小括号包裹'
    return f"{wrap} 坐标使用{sep} 每个坐标{order} 行标标签使用{rltype} 列标标签使用{cltype}"

# ----------------------------
# 生成与格式一致的示例密文串（不含英文引号）
# ----------------------------
def format_example(format_spec: dict) -> str:
    rl = format_spec['row_labels']
    cl = format_spec['col_labels']
    row_first = format_spec['row_first']
    sep = ' ' if format_spec['sep'] == 'space' else '-'
    wrap_open = '[[' if format_spec['wrap'] == 'brackets' else '(('
    wrap_close = ']]' if format_spec['wrap'] == 'brackets' else '))'
    p1 = (rl[0] + cl[0]) if row_first else (cl[0] + rl[0])
    p2 = (rl[1] + cl[0]) if row_first else (cl[0] + rl[1])
    p3 = (rl[4] + cl[2]) if row_first else (cl[2] + rl[4])
    return wrap_open + sep.join([p1, p2, p3]) + wrap_close

# ----------------------------
# 生成与格式一致的坐标对示例（Python列表字符串，含引号）
# ----------------------------
def pairs_example(format_spec: dict) -> str:
    rl = format_spec['row_labels']
    cl = format_spec['col_labels']
    row_first = format_spec['row_first']
    if row_first:
        pairs = [[rl[0], cl[0]], [rl[1], cl[0]], [rl[4], cl[2]]]
    else:
        pairs = [[cl[0], rl[0]], [cl[0], rl[1]], [cl[2], rl[4]]]
    return str(pairs)

# ----------------------------
# 生成与格式一致的坐标对示例（不含英文引号，用于desc）
# ----------------------------
def pairs_example_noquote(format_spec: dict) -> str:
    rl = format_spec['row_labels']
    cl = format_spec['col_labels']
    row_first = format_spec['row_first']
    if row_first:
        p0 = f"[{rl[0]},{cl[0]}]"
        p1 = f"[{rl[1]},{cl[0]}]"
        p2 = f"[{rl[4]},{cl[2]}]"
    else:
        p0 = f"[{cl[0]},{rl[0]}]"
        p1 = f"[{cl[0]},{rl[1]}]"
        p2 = f"[{cl[2]},{rl[4]}]"
    return f"[[{p0}, {p1}, {p2}]]"

# ----------------------------
# 生成诱饵规则中文说明
# ----------------------------
def describe_mask(mask_spec: dict) -> str:
    rule = mask_spec['rule']
    min_len = mask_spec['min_len']
    open_m = mask_spec['open']
    close_m = mask_spec['close']
    parity_text = '长度为偶数时剔除' if rule == 'even' else '长度为奇数时剔除'
    return f"诱饵段由{open_m}与{close_m}包裹 按字母数量计算长度 不计入非字母 满足{parity_text} 不满足规则的去除包裹但保留其中内容 诱饵段最小长度为{min_len}"

# ----------------------------
# 生成诱饵规则示例字符串（不含英文引号）
# ----------------------------
def mask_example(mask_spec: dict) -> str:
    rule = mask_spec['rule']
    open_m = mask_spec['open']
    close_m = mask_spec['close']
    if rule == 'even':
        before = f"ABC{open_m}XY{close_m}DEF"
        after = "ABCDEF"
    else:
        before = f"ABC{open_m}XYZ{close_m}DEF"
        after = "ABCXYZDEF"
    return before + " -> " + after

# ----------------------------
# 额外：把标签序列渲染为中文文本（不含英文引号）
# ----------------------------
def labels_text(format_spec: dict) -> str:
    rl = ' '.join(format_spec['row_labels'])
    cl = ' '.join(format_spec['col_labels'])
    return f"行标标签为{rl} 列标标签为{cl}"

# ----------------------------
# 唯一格式匹配性检查：枚举所有32种格式组合与目标密文比较
# ----------------------------
def unique_format_check(processed_text: str, grid, format_spec: dict) -> bool:
    target = encrypt_with_format(processed_text, grid, format_spec)
    rows_variants = [['1','2','3','4','5'], ['A','B','C','D','E']]
    cols_variants = [['1','2','3','4','5'], ['A','B','C','D','E']]
    row_first_variants = [True, False]
    sep_variants = ['space', 'dash']
    wrap_variants = ['brackets', 'parens']
    matches = 0
    for rl in rows_variants:
        for cl in cols_variants:
            for rf in row_first_variants:
                for sp in sep_variants:
                    for wp in wrap_variants:
                        fs = {'row_labels': rl, 'col_labels': cl, 'row_first': rf, 'sep': sp, 'wrap': wp}
                        cand = encrypt_with_format(processed_text, grid, fs)
                        if cand == target:
                            matches += 1
                            if matches > 1:
                                return False
    return matches == 1

# ----------------------------
# 计数坐标对数量（避免在YAML中使用len）
# ----------------------------
def pairs_count(pairs) -> int:
    try:
        return 0 if pairs is None else sum(1 for _ in pairs)
    except Exception:
        return 0

# ----------------------------
# 校验是否为纯大写英文字母串
# ----------------------------
def is_upper_letters(s: str) -> bool:
    try:
        if s is None:
            return False
        for ch in s:
            if not ('A' <= ch <= 'Z'):
                return False
        return True
    except Exception:
        return False