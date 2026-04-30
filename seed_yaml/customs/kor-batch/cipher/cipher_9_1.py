# cipher_9_5.py
# 自定义操作符文件，供 YAML 使用

import random
import string
from typing import Dict, List, Tuple, Literal, Any


def _rotate_string(s: str, k: int, direction: Literal['LEFT', 'RIGHT']) -> str:
    """将字符串 s 按指定方向旋转 k 位"""
    if not s:
        return s
    n = len(s)
    k = k % n
    if k == 0:
        return s
    if direction.upper() == 'LEFT':
        return s[k:] + s[:k]
    elif direction.upper() == 'RIGHT':
        return s[-k:] + s[:-k]
    else:
        raise ValueError(f'Invalid rotation direction: {direction}')


def random_include_digits() -> bool:
    """是否在外盘字符集中引入数字"""
    return random.random() < 0.5


def gen_outer_disk(include_digits: bool = False) -> str:
    """
    生成外盘字符集：
    - 基础为 26 个大写字母
    - include_digits 为 True 时可加入 0-9 数字
    - 为了可玩性，长度在 [20, 可用字符总数] 内随机
    """
    base_chars = list(string.ascii_uppercase)
    if include_digits:
        base_chars += list(string.digits)
    total = len(base_chars)
    n = random.randint(20, total)
    selected = random.sample(base_chars, n)
    random.shuffle(selected)
    return ''.join(selected)


def gen_inner_disk(outer_disk: str) -> str:
    """
    基于给定外盘长度生成内盘：与外盘等长的随机排列，且不与外盘完全相同。
    """
    letters = list(outer_disk)
    while True:
        random.shuffle(letters)
        candidate = ''.join(letters)
        if candidate != outer_disk:
            return candidate


def gen_plaintext() -> str:
    """
    生成变长明文：
    - 从词库随机取 2 到 4 个词，以空格或连字符连接
    - 随机在末尾附加 0 到 2 位数字
    - 全部为大写，非字母字符保留，便于体现未加密字符规则
    """
    _WORD_BANK = [
        'ALPHA', 'BRAVO', 'CHARLIE', 'DELTA', 'ECHO', 'FOXTROT', 'GOLF',
        'HOTEL', 'INDIA', 'JULIET', 'KILO', 'LIMA', 'MIKE', 'NOVEMBER',
        'OSCAR', 'PAPA', 'QUEBEC', 'ROMEO', 'SIERRA', 'TANGO', 'UNIFORM',
        'VICTOR', 'WHISKEY', 'XRAY', 'YANKEE', 'ZULU', 'NORTH', 'SOUTH',
        'EAST', 'WEST', 'CIPHER', 'ENIGMA', 'RADAR', 'SONAR', 'BEACON',
        'FLEET', 'NAVY', 'GEAR', 'CARGO', 'DOCK', 'HARBOR', 'ANCHOR'
    ]
    k = random.randint(2, 4)
    words = random.sample(_WORD_BANK, k)
    sep = random.choice([' ', '-', ' '])
    base = sep.join(words)
    digit_len = random.randint(0, 2)
    suffix = ''.join(random.choices('0123456789', k=digit_len))
    return base + (suffix if suffix else '')


def gen_rule_config(outer_disk: str) -> Dict[str, Any]:
    """
    生成可组合的旋转规则配置：
    - 方向模式：FIXED ALTERNATE GATED
      FIXED 固定方向
      ALTERNATE 每次旋转后在 LEFT 与 RIGHT 间交替
      GATED 仅在周期触发后切换门状态 gate_parity 使后续旋转方向在基方向与其相反方向之间切换 分类触发不改变门状态
    - 触发器：周期总字符、周期加密字符 至少启用一种；分类触发 0-2 种
    - 步长模式：CONST ARITH CYCLE FIBO
      FIBO 使用两项种子与模数构成取模序列 0 视为模数值
    - 冻结窗口 cooldown：每次发生旋转后 冻结窗口长度内分类触发不生效
    - 锁定 lock：命中特定类别字符后 在 lock_span 长度内跳过周期触发
    """
    n = len(outer_disk)
    max_step = min(6, max(1, n - 1))

    # 方向
    base_direction = random.choice(['LEFT', 'RIGHT'])
    direction_mode = random.choices(['FIXED', 'ALTERNATE', 'GATED'], weights=[3, 4, 3], k=1)[0]

    # 周期触发（至少启用一种）
    use_total = random.choice([True, False])
    use_enc = random.choice([True, False])
    if not (use_total or use_enc):
        use_total = True

    period_total = random.randint(2, 7) if use_total else None
    period_enc = random.randint(2, 7) if use_enc else None

    # 分类触发（0-2 种）
    categories = []
    all_cats = ['VOWEL', 'CONSONANT', 'DIGIT', 'HYPHEN', 'SPACE']
    m = random.choice([0, 1, 2])
    for cat in random.sample(all_cats, m):
        categories.append((cat, random.randint(1, min(3, max_step))))

    # 步长模式
    step_type = random.choices(['CONST', 'ARITH', 'CYCLE', 'FIBO'], weights=[3, 3, 2, 2], k=1)[0]
    base_step = None
    delta = None
    steps = None
    fib_seed = None
    fib_mod = None
    if step_type == 'CONST':
        base_step = random.randint(1, max_step)
    elif step_type == 'ARITH':
        base_step = random.randint(1, max_step)
        delta = random.randint(1, min(3, max_step))
    elif step_type == 'CYCLE':
        steps_len = random.randint(2, 4)
        steps = [random.randint(1, max_step) for _ in range(steps_len)]
    else:
        # FIBO
        a = random.randint(1, max_step)
        b = random.randint(1, max_step)
        fib_seed = (a, b)
        fib_mod = random.randint(max(4, max_step), max(8, max_step + 6))

    # 冻结窗口与锁定
    cooldown = random.choice([0, 1, 2])
    lock_classes_pool = ['HYPHEN', 'SPACE']
    lock_classes = []
    r = random.random()
    if r < 0.6:
        lock_classes = random.sample(lock_classes_pool, k=1)
    elif r < 0.9:
        lock_classes = lock_classes_pool.copy()
    else:
        lock_classes = []
    lock_span = random.choice([0, 1, 2])  # 0 表示不启用锁定

    return {
        'direction_mode': direction_mode,
        'base_direction': base_direction,
        'period_total': period_total,
        'period_enc': period_enc,
        'categories': categories,
        'step_type': step_type,
        'base_step': base_step,
        'delta': delta,
        'steps': steps,
        'fib_seed': fib_seed,
        'fib_mod': fib_mod,
        'cooldown': cooldown,
        'lock_classes': lock_classes,
        'lock_span': lock_span
    }


def _classify_char(ch: str) -> str:
    """返回字符分类名称之一：VOWEL/CONSONANT/DIGIT/HYPHEN/SPACE/OTHER"""
    if ch in 'AEIOU':
        return 'VOWEL'
    if ch in string.ascii_uppercase and ch not in 'AEIOU':
        return 'CONSONANT'
    if ch in string.digits:
        return 'DIGIT'
    if ch == '-':
        return 'HYPHEN'
    if ch == ' ':
        return 'SPACE'
    return 'OTHER'


def _compute_step(idx: int, rc: Dict[str, Any]) -> int:
    """按步长模式返回第 idx 次旋转的步数（idx 从 0 开始）"""
    st = rc['step_type']
    if st == 'CONST':
        return int(rc['base_step'])
    elif st == 'ARITH':
        return int(rc['base_step'] + idx * rc['delta'])
    elif st == 'CYCLE':
        steps = rc['steps']
        return int(steps[idx % len(steps)])
    else:
        # FIBO 取模序列 0 视为 fib_mod
        a, b = rc['fib_seed']
        modv = int(rc['fib_mod'])
        if idx == 0:
            v = a % modv
        elif idx == 1:
            v = b % modv
        else:
            x, y = a % modv, b % modv
            for _ in range(2, idx + 1):
                x, y = y, (x + y) % modv
            v = y
        return int(v if v != 0 else modv)


def _opposite_dir(d: str) -> str:
    return 'LEFT' if d == 'RIGHT' else 'RIGHT'


def encrypt_disk_cipher_general(
    outer_disk: str,
    inner_disk: str,
    rule_config: Dict[str, Any],
    plaintext: str
) -> str:
    """
    通用双盘加密（扩展版）：
    - 映射：若字符在外盘中，以索引映射到当前内盘相同索引字符；否则保持不变
    - 每处理一个字符后，依次检查两个触发层级：
      1 周期触发（总字符数与被加密字符数）满足则各触发一次
      2 分类触发（若当前字符满足某分类）则触发一次
      触发多项时依次多次旋转
    - 方向：
      FIXED 固定方向
      ALTERNATE 每次旋转后在 LEFT 与 RIGHT 间交替
      GATED 仅在发生周期触发时切换门状态 从而使后续旋转方向在基方向与其相反方向间切换 分类触发不改变门状态
    - 冻结窗口：每发生一次旋转后 启动长度为 cooldown 的冻结窗口 在冻结窗口内 分类触发不生效 周期触发仍可生效
    - 锁定：当处理到 lock_classes 类别字符时 从该字符起启动 lock_span 长度的锁定期 在锁定期内跳过周期触发 分类触发按冻结窗口规则判断
    - 步长：CONST ARITH CYCLE FIBO 四种模式 其中 FIBO 为两项取模递推 0 视为模数值
    """
    if not isinstance(outer_disk, str) or not isinstance(inner_disk, str):
        raise TypeError('outer_disk and inner_disk must be strings')
    if len(outer_disk) != len(inner_disk):
        raise ValueError('outer_disk and inner_disk must have the same length')
    if len(set(outer_disk)) != len(outer_disk) or len(set(inner_disk)) != len(inner_disk):
        raise ValueError('outer_disk and inner_disk must contain unique characters')

    rc = rule_config
    cur_inner = inner_disk
    total_cnt = 0
    enc_cnt = 0
    rot_idx = 0  # 全局旋转事件序号（0 开始）

    # 方向状态
    dir_mode = rc['direction_mode']
    base_dir = rc['base_direction']
    dir_state = base_dir  # 给 ALTERNATE 使用
    gate_parity = 0       # 给 GATED 使用 仅在周期触发后切换

    # 类别额外步长
    cat_map = {c: s for c, s in rc['categories']}

    # 冻结窗口与锁定
    cooldown_len = int(rc.get('cooldown', 0))
    cooldown_timer = 0
    lock_classes = set(rc.get('lock_classes', []))
    lock_span = int(rc.get('lock_span', 0))
    lock_timer = 0

    def _current_direction(event_type: str) -> str:
        nonlocal dir_state, gate_parity
        if dir_mode == 'FIXED':
            return base_dir
        elif dir_mode == 'ALTERNATE':
            return dir_state
        else:
            # GATED：按门状态选择方向，门状态仅在周期触发后切换
            return base_dir if gate_parity % 2 == 0 else _opposite_dir(base_dir)

    def _after_rotation(event_type: str):
        nonlocal dir_state, gate_parity, cooldown_timer, rot_idx
        rot_idx += 1
        if dir_mode == 'ALTERNATE':
            dir_state = _opposite_dir(dir_state)
        elif dir_mode == 'GATED':
            if event_type == 'periodic':
                gate_parity ^= 1
        if cooldown_len > 0:
            cooldown_timer = cooldown_len

    out = []
    for ch in plaintext:
        # 先分类，用于锁定立即生效与分类触发
        cat = _classify_char(ch)

        # 锁定：遇到锁定类别字符则从本字符起立即启动或刷新锁定
        if cat in lock_classes and lock_span > 0:
            lock_timer = lock_span

        # 加密映射或保持不变
        idx = outer_disk.find(ch)
        if idx >= 0:
            out.append(cur_inner[idx])
            enc_cnt += 1
        else:
            out.append(ch)
        total_cnt += 1

        # 是否跳过周期触发（锁定期内跳过）
        skip_periodic = lock_timer > 0

        # 先检查周期触发
        if not skip_periodic:
            if rc['period_total'] is not None and total_cnt % rc['period_total'] == 0:
                step = _compute_step(rot_idx, rc)
                direction = _current_direction('periodic')
                cur_inner = _rotate_string(cur_inner, step, direction)
                _after_rotation('periodic')

            if rc['period_enc'] is not None and enc_cnt > 0 and enc_cnt % rc['period_enc'] == 0:
                step = _compute_step(rot_idx, rc)
                direction = _current_direction('periodic')
                cur_inner = _rotate_string(cur_inner, step, direction)
                _after_rotation('periodic')

        # 再检查分类触发（冻结窗口内分类触发不生效，分类与是否加密无关）
        if cat in cat_map and cooldown_timer == 0:
            step = _compute_step(rot_idx, rc) + int(cat_map[cat])
            direction = _current_direction('category')
            cur_inner = _rotate_string(cur_inner, step, direction)
            _after_rotation('category')

        # 回合末计时器衰减
        if cooldown_timer > 0:
            cooldown_timer -= 1
        if lock_timer > 0:
            lock_timer -= 1

    return ''.join(out)


def rules_to_text(rc: Dict[str, Any]) -> str:
    """将规则配置转为可读文字，便于题面展示（不含英文引号）"""
    parts: List[str] = []

    # 方向说明（以中文呈现）
    def dir_cn(d: str) -> str:
        return '向左' if d == 'LEFT' else '向右'

    if rc['direction_mode'] == 'FIXED':
        parts.append(f'旋转方向模式为固定 每次均沿 {dir_cn(rc["base_direction"])} 方向')
    elif rc['direction_mode'] == 'ALTERNATE':
        parts.append(f'旋转方向模式为交替 第一次为 {dir_cn(rc["base_direction"])} 方向 此后每次在 向左 与 向右 之间交替')
    else:
        parts.append(f'旋转方向模式为门控 初始沿 {dir_cn(rc["base_direction"])} 方向 仅当发生周期触发时切换门状态 使后续旋转方向在基方向与其相反方向之间切换 分类触发不改变门状态')

    # 步长说明（统一以“已发生旋转次数 r 从 0 开始”表述）
    st = rc['step_type']
    if st == 'CONST':
        parts.append(f'旋转步长规则为常量 每次旋转 {rc["base_step"]} 位')
    elif st == 'ARITH':
        parts.append(f'旋转步长规则为等差 已发生旋转次数记为 r 从 0 开始 第 r 次旋转步长为 初始步长 {rc["base_step"]} 加上 r 乘以公差 {rc["delta"]}')
    elif st == 'CYCLE':
        seq = ','.join(str(x) for x in rc['steps'])
        parts.append(f'旋转步长规则为循环序列 已发生旋转次数记为 r 从 0 开始 每次旋转依次取序列下一项并循环 序列为 {seq}')
    else:
        a, b = rc['fib_seed']
        parts.append(f'旋转步长规则为斐波那契取模 已发生旋转次数记为 r 从 0 开始 序列第 0 与第 1 项为 {a} 与 {b} 其后各项为前两项之和对 {rc["fib_mod"]} 取模 若结果为 0 则按 {rc["fib_mod"]} 位旋转')

    # 周期触发
    t = rc['period_total']
    e = rc['period_enc']
    if t is not None:
        parts.append(f'每处理 {t} 个字符触发一次旋转')
    if e is not None:
        parts.append(f'每成功加密 {e} 个字符触发一次旋转')
    if t is None and e is None:
        parts.append('无周期触发')

    # 分类触发与步长合成规则
    if rc['categories']:
        cat_texts = []
        for c, s in rc['categories']:
            cat_texts.append(f'{c} 额外增加 {s} 位步长')
        parts.append('存在分类触发 当前字符命中某分类时立即额外旋转 该次旋转的步长为 当前规则步长 加上分类额外步长 规则为 ' + ' 且 '.join(cat_texts))
    else:
        parts.append('无分类触发')

    # 冻结与锁定
    cd = rc.get('cooldown', 0)
    if cd > 0:
        parts.append(f'每发生一次旋转后 启动冻结窗口 长度为 {cd} 在冻结窗口内 分类触发不生效 周期触发仍可生效 同一字符内若周期触发已导致旋转且冻结窗口大于 0 则该字符的分类触发不生效')
    else:
        parts.append('无冻结窗口')

    lc = rc.get('lock_classes', [])
    ls = rc.get('lock_span', 0)
    if lc and ls > 0:
        parts.append(f'当处理到 {" 或 ".join(lc)} 类字符时 从该字符起立即启动锁定 接下来共 {ls} 次处理内 跳过周期触发 分类触发是否生效仍受冻结窗口约束')
    else:
        parts.append('无锁定跳过规则')

    # 分类定义与适用范围
    parts.append('分类定义如下 VOWEL 指 AEIOU 大写字母 CONSONANT 指除 AEIOU 以外的大写字母 DIGIT 指 0 到 9 HYPHEN 指连字符 - SPACE 指空格 分类判断与是否在外盘中无关')

    # 顺序与起始态
    parts.append('每处理一个字符后 先检查周期触发再检查分类触发 同一字符可能引发多次旋转')
    parts.append('开始时内盘未旋转')

    return '；'.join(parts)


def validate_cipher_general(
    outer_disk: str,
    inner_disk: str,
    rule_config: Dict[str, Any],
    plaintext: str,
    ciphertext: str
) -> bool:
    """验证给定密文是否与参数加密结果一致"""
    try:
        recomputed = encrypt_disk_cipher_general(outer_disk, inner_disk, rule_config, plaintext)
        return recomputed == ciphertext
    except Exception:
        return False


def ensure_unique_cipher(
    outer_disk: str,
    inner_disk: str,
    rule_config: Dict[str, Any],
    plaintext: str,
    ciphertext: str
) -> bool:
    """
    唯一解验证模块：
    - 确定性重计算校验密文一致性
    - 给定相同参数与明文 加密算法是确定性的 因此密文唯一
    - O(n) 执行时间
    """
    try:
        recomputed = encrypt_disk_cipher_general(outer_disk, inner_disk, rule_config, plaintext)
        if recomputed != ciphertext:
            return False
        return True
    except Exception:
        return False


# 供难度评估的提取函数
def get_total_period(rc: Dict[str, Any]) -> int:
    """若未启用则返回 0"""
    return int(rc['period_total']) if rc.get('period_total') is not None else 0


def get_enc_period(rc: Dict[str, Any]) -> int:
    """若未启用则返回 0"""
    return int(rc['period_enc']) if rc.get('period_enc') is not None else 0


def get_step_complexity(rc: Dict[str, Any]) -> int:
    """
    步长复杂度粗略度量：
    - CONST: 1
    - ARITH: 2 + 公差
    - CYCLE: 1 + 序列长度 + 平均步长 // 2
    - FIBO: 3 + fib_mod // 3
    """
    st = rc['step_type']
    if st == 'CONST':
        return 1
    elif st == 'ARITH':
        return 2 + int(rc['delta'])
    elif st == 'CYCLE':
        steps = rc['steps']
        avg = sum(steps) / len(steps)
        return 1 + len(steps) + int(avg // 2)
    else:
        return 3 + int(rc['fib_mod']) // 3


def get_trigger_count(rc: Dict[str, Any]) -> int:
    """
    触发器数量粗略度量：
    - 周期触发启用计数
    - 分类触发按类别数累加
    """
    c = 0
    if rc.get('period_total') is not None:
        c += 1
    if rc.get('period_enc') is not None:
        c += 1
    c += len(rc.get('categories', []))
    return int(c)


def get_cooldown(rc: Dict[str, Any]) -> int:
    """返回冻结窗口长度"""
    return int(rc.get('cooldown', 0))


def get_lock_span(rc: Dict[str, Any]) -> int:
    """返回锁定跨度 未启用返回 0"""
    return int(rc.get('lock_span', 0))


def get_mode_switch_complexity(rc: Dict[str, Any]) -> int:
    """
    方向模式复杂度量化：
    - FIXED: 0
    - ALTERNATE: 1
    - GATED: 2 若同时存在两类周期触发 再加 1
    """
    dm = rc.get('direction_mode', 'FIXED')
    if dm == 'FIXED':
        base = 0
    elif dm == 'ALTERNATE':
        base = 1
    else:
        base = 2
    pm = 0
    if rc.get('period_total') is not None and rc.get('period_enc') is not None:
        pm = 1
    return int(base + pm)