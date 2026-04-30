# filename: cipher_4_7.py
import random
from typing import List, Dict, Tuple, Set, Any

# 常量：I/J合并的25字母序
SQUARE_ALPHA = "ABCDEFGHIKLMNOPQRSTUVWXYZ"

def pick_one(seq):
    """从序列中随机选一个元素"""
    return random.choice(seq)

def _normalize_IJ(ch: str) -> str:
    """I/J 合并到 I，其他字母大写不变"""
    c = ch.upper()
    if c in ('I', 'J'):
        return 'I'
    return c

def _dedup_keep_order(chars: List[str]) -> List[str]:
    """保持顺序去重"""
    seen = set()
    res = []
    for c in chars:
        if c not in seen:
            seen.add(c)
            res.append(c)
    return res

def gen_keyword(n: int) -> str:
    """
    生成长度不少于 n 的密钥（去重后计数），I/J 合并到 I。
    通过随机抽取字母直至去重后的长度达到 n。
    """
    letters = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    pool = [_normalize_IJ(c) for c in letters]  # J 会变成 I
    pool = _dedup_keep_order(pool)
    chosen: List[str] = []
    while len(_dedup_keep_order(chosen)) < n:
        chosen.append(random.choice(pool))
    unique = _dedup_keep_order(chosen)
    return "".join(unique)

def gen_plaintext(n: int) -> str:
    """生成长度为 n 的随机明文（A-Z），可包含 J；I/J 在后续映射中合并。"""
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    return "".join(random.choice(letters) for _ in range(n))

def gen_letter_set(kind: str, size: int) -> List[str]:
    """
    生成镜像判定字母集合，I/J 视为同一字母（以 I 表示）。
    kind = 'vowels' 返回 A,E,I,O,U（或其子集，受 size 限制）
    kind = 'random' 则在不含 J 的25字母中随机选 size 个
    """
    vowels = ['A', 'E', 'I', 'O', 'U']
    base25 = list(SQUARE_ALPHA)
    if kind == 'vowels':
        if size <= len(vowels):
            return _dedup_keep_order(random.sample(vowels, k=size))
        else:
            extra_needed = size - len(vowels)
            extras = _dedup_keep_order(
                random.sample([c for c in base25 if c not in vowels],
                              k=min(extra_needed, len(base25) - len(vowels)))
            )
            return vowels + extras
    else:
        k = max(1, min(size, len(base25)))
        return _dedup_keep_order(random.sample(base25, k=k))

def letters_to_str(ls: List[str]) -> str:
    """将字母列表转为无引号的人类可读串，例如 A、B、C。"""
    return "、".join(ls)

def make_fill_text(fill_mode: str, keyword: str) -> str:
    """
    生成中文说明：方阵填充方式与密钥。
    不使用英文引号。
    """
    if fill_mode == 'row':
        mode_text = "按行优先自左至右自上而下填充"
    else:
        mode_text = "按列优先自上而下自左至右填充"
    return f"构造五乘五方阵I与J共用同一格先写入去重后的密钥{keyword}{mode_text}然后按字母顺序补全其余未出现的字母"

def _is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True

def _fibo_set_upto(n: int) -> Set[int]:
    """返回不大于 n 的斐波那契数集合，定义为 1,2,3,5,8,..."""
    res: Set[int] = set()
    a, b = 1, 2
    while a <= n:
        res.add(a)
        a, b = b, a + b
    return res

def _square_set_upto(n: int) -> Set[int]:
    """返回不大于 n 的完全平方数集合，定义为 1,4,9,16,..."""
    res: Set[int] = set()
    k = 1
    while k * k <= n:
        res.add(k * k)
        k += 1
    return res

def gen_rule_cfg(text_len: int) -> Dict[str, Any]:
    """
    随机生成索引交换规则配置。
    rule_cfg 结构示例：
    {
      'family': 'prime' | 'fibo' | 'multiple' | 'square' | 'arith_prog',
      'param': {'m': 3} 或 {'start': 2, 'step': 3} 或 {},
      'pos_filter': {'type': 'all'} 或 {'type': 'range','L':2,'R':7} 或 {'type': 'mod_class','m':4,'r':1}
    }
    """
    families = ['prime', 'fibo', 'multiple', 'square', 'arith_prog']
    family = random.choice(families)
    param: Dict[str, int] = {}

    if family == 'multiple':
        param['m'] = random.choice([2, 3, 4, 5])
    elif family == 'arith_prog':
        step = random.choice([2, 3, 4, 5])
        start = random.randint(1, min(step, max(1, text_len)))
        param['start'] = start
        param['step'] = step
    else:
        param = {}

    pf_type = random.choice(['all', 'range', 'mod_class'])
    pos_filter: Dict[str, int] = {'type': 'all'}
    if pf_type == 'range' and text_len >= 4:
        L = random.randint(1, text_len - 1)
        R = random.randint(L, text_len)
        pos_filter = {'type': 'range', 'L': L, 'R': R}
    elif pf_type == 'mod_class':
        m = random.choice([2, 3, 4, 5])
        r = random.randint(0, m - 1)
        pos_filter = {'type': 'mod_class', 'm': m, 'r': r}
    else:
        pos_filter = {'type': 'all'}

    cfg = {'family': family, 'param': param, 'pos_filter': pos_filter}
    if not _has_effective_positions(text_len, cfg):
        cfg['pos_filter'] = {'type': 'all'}
    return cfg

def gen_axis_cfg(text_len: int) -> Dict[str, Any]:
    """
    随机生成轴向反射规则配置，结构同 gen_rule_cfg。
    为增强有效性，若无命中则自动回退。
    """
    cfg = gen_rule_cfg(text_len)
    if not _has_effective_positions(text_len, cfg):
        cfg['pos_filter'] = {'type': 'all'}
    return cfg

def make_rule_text(rule_cfg: Dict[str, Any]) -> str:
    """
    根据通用规则配置生成中文说明文本。
    无英文引号。
    """
    family = rule_cfg.get('family')
    param = rule_cfg.get('param', {})
    pf = rule_cfg.get('pos_filter', {'type': 'all'})

    if family == 'prime':
        base = "从1开始编号若位置k为质数则交换该位置数字对的行与列"
    elif family == 'fibo':
        base = "从1开始编号若位置k属于斐波那契序列取1 2 3 5 8等则交换该位置数字对的行与列"
    elif family == 'multiple':
        m = param.get('m', 2)
        base = f"从1开始编号若位置k是m的倍数其中m等于{m}则交换该位置数字对的行与列"
    elif family == 'square':
        base = "从1开始编号若位置k为平方数例如1 4 9等则交换该位置数字对的行与列"
    else:
        a = param.get('start', 1)
        d = param.get('step', 2)
        base = f"从1开始编号若位置k属于等差序列以{a}为首项以{d}为公差则交换该位置数字对的行与列"

    pf_text = ""
    if pf.get('type') == 'range':
        L, R = pf.get('L', 1), pf.get('R', 1)
        pf_text = f"该规则仅对位置落在区间{L}到{R}的这些位置生效"
    elif pf.get('type') == 'mod_class':
        mm, rr = pf.get('m', 2), pf.get('r', 0)
        pf_text = f"该规则仅对满足位置k模{mm}同余于{rr}的这些位置生效"
    else:
        pf_text = "该规则对所有位置生效"

    return base + "。" + pf_text

def make_axis_text(axis_kind: str, axis_cfg: Dict[str, Any]) -> str:
    """
    生成中文说明：轴向反射规则。
    axis_kind 为 row 或 col
    row 表示仅行坐标变换 r 替换为 6 减 r
    col 表示仅列坐标变换 c 替换为 6 减 c
    """
    family = axis_cfg.get('family')
    param = axis_cfg.get('param', {})
    pf = axis_cfg.get('pos_filter', {'type': 'all'})
    if family == 'prime':
        base = "从1开始编号若位置k为质数则执行轴向反射"
    elif family == 'fibo':
        base = "从1开始编号若位置k属于斐波那契序列取1 2 3 5 8等则执行轴向反射"
    elif family == 'multiple':
        m = param.get('m', 2)
        base = f"从1开始编号若位置k是m的倍数其中m等于{m}则执行轴向反射"
    elif family == 'square':
        base = "从1开始编号若位置k为平方数例如1 4 9等则执行轴向反射"
    else:
        a = param.get('start', 1)
        d = param.get('step', 2)
        base = f"从1开始编号若位置k属于等差序列以{a}为首项以{d}为公差则执行轴向反射"

    if pf.get('type') == 'range':
        L, R = pf.get('L', 1), pf.get('R', 1)
        pf_text = f"该规则仅对位置落在区间{L}到{R}的这些位置生效"
    elif pf.get('type') == 'mod_class':
        mm, rr = pf.get('m', 2), pf.get('r', 0)
        pf_text = f"该规则仅对满足位置k模{mm}同余于{rr}的这些位置生效"
    else:
        pf_text = "该规则对所有位置生效"

    axis_cn = "仅行坐标r替换为6减r" if axis_kind == 'row' else "仅列坐标c替换为6减c"
    return base + "。" + pf_text + "。" + axis_cn

def make_mirror_text(apply_mirror: bool, letter_set_str: str) -> str:
    """
    生成中文说明：镜像规则文字。
    """
    if not apply_mirror:
        return "不使用镜像规则"
    return f"若某位置对应的明文字母属于集合S其中S为{letter_set_str}且I与J视为同一字母则对该位置数字对进行镜像将每个数字x替换为6减x"

def make_order_text_v2(order_mode: str) -> str:
    """
    生成中文说明：处理顺序，包含三步。
    order_mode 取值：
    MSA 表示先镜像后交换再轴向反射
    SAM 表示先交换再轴向反射后镜像
    """
    if order_mode == 'MSA':
        return "处理顺序为先镜像后交换再轴向反射"
    else:
        return "处理顺序为先交换再轴向反射后镜像"

def _build_square_mapping(keyword: str, fill_mode: str) -> Dict[str, Tuple[int, int]]:
    """
    基于密钥与填充方式构造映射：字母 -> (行, 列)，I/J 合并到 I 的坐标，J 也映射到同坐标。
    fill_mode == 'row': 顺序序列按行填充
    fill_mode == 'col': 顺序序列按列填充
    """
    kw = "".join(_normalize_IJ(c) for c in keyword.upper() if c.isalpha())
    kw_unique = _dedup_keep_order(list(kw))
    remaining = [c for c in SQUARE_ALPHA if c not in kw_unique]
    seq = kw_unique + remaining  # 长度25
    mapping: Dict[str, Tuple[int, int]] = {}

    if fill_mode == 'row':
        for idx, ch in enumerate(seq):
            r = idx // 5 + 1
            c = idx % 5 + 1
            mapping[ch] = (r, c)
    else:
        for idx, ch in enumerate(seq):
            r = idx % 5 + 1
            c = idx // 5 + 1
            mapping[ch] = (r, c)
    if 'I' in mapping:
        mapping['J'] = mapping['I']
    return mapping

def _in_pos_filter(k: int, pf: Dict[str, int]) -> bool:
    """位置k是否通过过滤器"""
    t = pf.get('type', 'all')
    if t == 'all':
        return True
    if t == 'range':
        L, R = pf.get('L', 1), pf.get('R', 1)
        return L <= k <= R
    if t == 'mod_class':
        m, r = pf.get('m', 2), pf.get('r', 0)
        return k % m == r
    return True

def _need_swap(k: int, text_len: int, rule_cfg: Dict[str, Any]) -> bool:
    """决定位置k是否触发指定规则"""
    family = rule_cfg.get('family')
    param = rule_cfg.get('param', {})
    pf = rule_cfg.get('pos_filter', {'type': 'all'})
    if not _in_pos_filter(k, pf):
        return False
    if family == 'prime':
        return _is_prime(k)
    if family == 'fibo':
        return k in _fibo_set_upto(text_len)
    if family == 'multiple':
        m = param.get('m', 2)
        return k % m == 0
    if family == 'square':
        return k in _square_set_upto(text_len)
    # arith_prog
    a = param.get('start', 1)
    d = param.get('step', 2)
    if k < a:
        return False
    return (k - a) % d == 0

def _has_effective_positions(text_len: int, rule_cfg: Dict[str, Any]) -> bool:
    """检查在1..text_len范围内是否存在至少一个位置会触发该规则"""
    for k in range(1, text_len + 1):
        if _need_swap(k, text_len, rule_cfg):
            return True
    return False

def compute_cipher(text: str,
                   keyword: str,
                   fill_mode: str,
                   rule_cfg: Dict[str, Any],
                   axis_cfg: Dict[str, Any],
                   axis_kind: str,
                   apply_mirror: bool,
                   order_mode: str,
                   letter_set: List[str]) -> List[List[int]]:
    """
    主计算函数：
    1. 构造密钥方阵映射。
    2. 将明文映射到数字对。
    3. 针对每个位置，根据三种规则与顺序执行：
       - 镜像规则：若字母在集合S中，对(r,c)执行 r<-6-r, c<-6-c。
       - 索引交换规则：若位置匹配 rule_cfg，交换(r,c)。
       - 轴向反射规则：若位置匹配 axis_cfg，仅对行或列执行坐标反射。
    4. 顺序由 order_mode 决定：MSA 或 SAM。
    返回 [[r, c], ...]。
    """
    mp = _build_square_mapping(keyword, fill_mode)
    # 集合S转为规范化集合（I/J 合并）
    norm_set = set(_normalize_IJ(ch) for ch in letter_set)

    def do_mirror(rr: int, cc: int, pc: str) -> Tuple[int, int]:
        if apply_mirror and (pc in norm_set):
            return 6 - rr, 6 - cc
        return rr, cc

    def do_swap(rr: int, cc: int, k: int, n: int) -> Tuple[int, int]:
        if _need_swap(k, n, rule_cfg):
            return cc, rr
        return rr, cc

    def do_axis(rr: int, cc: int, k: int, n: int) -> Tuple[int, int]:
        if _need_swap(k, n, axis_cfg):
            if axis_kind == 'row':
                return 6 - rr, cc
            else:
                return rr, 6 - cc
        return rr, cc

    res: List[List[int]] = []
    n = len(text)
    for idx, ch in enumerate(text, start=1):
        pc = _normalize_IJ(ch)
        if pc not in mp:
            raise ValueError("明文包含不受支持的字符")
        r, c = mp[pc]

        if order_mode == 'MSA':
            r, c = do_mirror(r, c, pc)
            r, c = do_swap(r, c, idx, n)
            r, c = do_axis(r, c, idx, n)
        else:  # SAM
            r, c = do_swap(r, c, idx, n)
            r, c = do_axis(r, c, idx, n)
            r, c = do_mirror(r, c, pc)

        res.append([r, c])
    return res

def verify_cipher(text: str,
                  keyword: str,
                  fill_mode: str,
                  rule_cfg: Dict[str, Any],
                  axis_cfg: Dict[str, Any],
                  axis_kind: str,
                  apply_mirror: bool,
                  order_mode: str,
                  letter_set: List[str],
                  pairs: List[List[int]]) -> bool:
    """
    验证模块：
    - 长度匹配且坐标范围合法
    - 重计算与给定 pairs 一致
    - 至少有一个位置发生了变化，避免退化为恒等映射
    """
    if not isinstance(pairs, (list, tuple)):
        return False
    if len(pairs) != len(text):
        return False
    for p in pairs:
        if not (isinstance(p, (list, tuple)) and len(p) == 2):
            return False
        if not (1 <= int(p[0]) <= 5 and 1 <= int(p[1]) <= 5):
            return False

    recomputed = compute_cipher(text, keyword, fill_mode, rule_cfg, axis_cfg,
                                axis_kind, apply_mirror, order_mode, letter_set)
    if recomputed != [list(p) for p in pairs]:
        return False

    # 至少有一个位置发生变化：和原始映射对比
    mp = _build_square_mapping(keyword, fill_mode)
    changed = 0
    n = len(text)
    norm_set = set(_normalize_IJ(ch) for ch in letter_set)

    def do_mirror(rr: int, cc: int, pc: str) -> Tuple[int, int]:
        if apply_mirror and (pc in norm_set):
            return 6 - rr, 6 - cc
        return rr, cc

    def do_swap(rr: int, cc: int, k: int, n: int) -> Tuple[int, int]:
        if _need_swap(k, n, rule_cfg):
            return cc, rr
        return rr, cc

    def do_axis(rr: int, cc: int, k: int, n: int) -> Tuple[int, int]:
        if _need_swap(k, n, axis_cfg):
            if axis_kind == 'row':
                return 6 - rr, cc
            else:
                return rr, 6 - cc
        return rr, cc

    for idx, ch in enumerate(text, start=1):
        pc = _normalize_IJ(ch)
        r0, c0 = mp[pc]
        r, c = r0, c0
        if order_mode == 'MSA':
            r, c = do_mirror(r, c, pc)
            r, c = do_swap(r, c, idx, n)
            r, c = do_axis(r, c, idx, n)
        else:
            r, c = do_swap(r, c, idx, n)
            r, c = do_axis(r, c, idx, n)
            r, c = do_mirror(r, c, pc)
        if (r, c) != (r0, c0):
            changed += 1

    # 至少一个位置变更；若镜像关闭且两套规则都无效，或集合S与明文无交集时会失败
    return changed >= 1