# cipher_10_0.py
import random

# 25 reels, each is a permutation of A-Z
REELS = [
    "ABCEIGDJFVUYMHTQKZOLRXSPWN",
    "ACDEHFIJKTLMOUVYGZNPQXRWSB",
    "ADKOMJUBGEPHSCZINXFYQRTVWL",
    "AEDCBIFGJHLKMRUOQVPTNWYXZS",
    "AFNQUKDOPITJBRHCYSLWEMZVXG",
    "AGPOCIXLURNDYZHWBJSQFKVMET",
    "AHXJEZBNIKPVROGSYDULCFMQTW",
    "AIHPJOBWKCVFZLQERYNSUMGTDX",
    "AJDSKQOIVTZEFHGYUNLPMBXWCR",
    "AKELBDFJGHONMTPRQSVZUXYWIC",
    "ALTMSXVQPNOHUWDIZYCGKRFBEJ",
    "AMNFLHQGCUJTBYPZKXISRDVEWO",
    "ANCJILDHBMKGXUZTSWQYVORPFE",
    "AODWPKJVIUQHZCTXBLEGNYRSMF",
    "APBVHIYKSGUENTCXOWFQDRLJZM",
    "AQJNUBTGIMWZRVLXCSHDEOKFPY",
    "ARMYOFTHEUSZJXDPCWGQIBKLNV",
    "ASDMCNEQBOZPLGVJRKYTFUIWXH",
    "ATOJYLFXNGWHVCMIRBSEKUPDZQ",
    "AUTRZXQLYIOVBPESNHJWMDGFCK",
    "AVNKHRGOXEYBFSJMUDQCLZWTIP",
    "AWVSFDLIEBHKNRJQZGMXPUCOTY",
    "AXKWREVDTUFOYHMLSIQNJCPGBZ",
    "AYJPXMVKBQWUGLOSTECHNZFRID",
    "AZDNBUHYFWJLVGRCQMPSOEXTKI",
]


def is_prime(n: int) -> bool:
    if n <= 1:
        return False
    if n <= 3:
        return True
    if n % 2 == 0:
        return False
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def choice_direction() -> str:
    # 保留给兼容使用：返回 'forward' 或 'alternate_by_pos'
    return random.choice(['forward', 'alternate_by_pos'])


def gen_random_text(length: int) -> str:
    # 生成大写 A-Z 的随机字符串
    return ''.join(random.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ') for _ in range(length))


def _rand_dir_mode():
    # 三选一：固定前进、按位置奇偶交替、按块交替
    modes = ['forward', 'alternate_by_pos', 'alternate_by_block']
    # 略提高常见模式概率
    weights = [0.5, 0.3, 0.2]
    return random.choices(modes, weights=weights, k=1)[0]


def _rand_reel_advance():
    # 转盘推进模式：固定步、按位置奇偶交替、三步循环
    modes = ['fixed', 'alt_pos', 'pattern3']
    weights = [0.6, 0.25, 0.15]
    m = random.choices(modes, weights=weights, k=1)[0]
    if m == 'fixed':
        return {'mode': 'fixed', 'step': random.randint(1, 5)}
    elif m == 'alt_pos':
        a, b = random.randint(1, 5), random.randint(1, 5)
        while b == a:
            b = random.randint(1, 5)
        return {'mode': 'alt_pos', 'step_a': a, 'step_b': b}
    else:
        pat = [random.randint(1, 5) for _ in range(3)]
        # 避免全相同
        if pat[0] == pat[1] == pat[2]:
            pat[2] = (pat[2] % 5) + 1
        return {'mode': 'pattern3', 'pattern': pat}


def _rand_triggers():
    # 额外偏移触发器池：
    # - prime_positions: 位置号从1开始，若为质数则额外增加 k
    # - every_n: 每第 N 个字符额外增加 k
    # - idx_mod_eq: 按周期 m，从第 r+1 个开始每隔 m 个字符额外增加 k
    pool = ['prime_positions', 'every_n', 'idx_mod_eq']
    count = random.choice([0, 1, 2])  # 0到2个触发器
    chosen = random.sample(pool, k=count)
    triggers = []
    for t in chosen:
        if t == 'prime_positions':
            k = random.randint(1, 2)
            triggers.append({'type': 'prime_positions', 'k': k})
        elif t == 'every_n':
            n = random.randint(3, 6)
            k = random.randint(1, 2)
            triggers.append({'type': 'every_n', 'n': n, 'k': k})
        elif t == 'idx_mod_eq':
            m = random.randint(3, 5)
            r = random.randint(0, m - 1)
            k = random.randint(1, 2)
            triggers.append({'type': 'idx_mod_eq', 'm': m, 'r': r, 'k': k})
    return triggers


def _rand_post_map():
    # 后置映射：identity 无操作；mirror 镜像；rot k 为全局循环平移
    modes = ['identity', 'mirror', 'rot']
    weights = [0.4, 0.3, 0.3]
    m = random.choices(modes, weights=weights, k=1)[0]
    if m == 'identity':
        return {'mode': 'identity'}
    elif m == 'mirror':
        return {'mode': 'mirror'}
    else:
        k = random.randint(1, 3)
        return {'mode': 'rot', 'k': k}


def build_rule_cfg(start_idx: int,
                   step_size=None,
                   direction_mode=None,
                   extra_shift_applies_to=None,
                   offset_k=None) -> dict:
    """
    构建加解密规则配置。
    - 兼容旧版参数：若提供 step_size/direction_mode/extra_shift_applies_to/offset_k 则优先采用对应简化模式
    - 新版随机化：不提供旧参数时，从更广的规则空间中随机抽取一套配置
    字段：
      start_idx: 起始转盘索引
      dir_mode: 'forward' | 'alternate_by_pos' | 'alternate_by_block'
      block_size: 若为按块交替时的块大小
      base_mag: 基础位移位数 >= 1
      triggers: 额外偏移触发器列表
      reel_advance: 转盘推进规则
      post_map: {'mode': 'identity'/'mirror'/'rot', 'k': int 可选}
    """
    cfg = {
        'start_idx': int(start_idx) % len(REELS),
    }

    # 若提供旧版参数，则按旧版语义构建一个简化配置
    if step_size is not None or direction_mode is not None or extra_shift_applies_to is not None:
        dm = str(direction_mode) if direction_mode is not None else 'forward'
        cfg['dir_mode'] = 'forward' if dm == 'forward' else 'alternate_by_pos'
        cfg['block_size'] = None
        cfg['base_mag'] = 1
        if extra_shift_applies_to == 'prime_positions' and offset_k is not None:
            cfg['triggers'] = [{'type': 'prime_positions', 'k': int(offset_k)}]
        else:
            cfg['triggers'] = []
        # 旧版推进是固定步长
        ss = int(step_size) if step_size is not None else random.randint(1, 5)
        cfg['reel_advance'] = {'mode': 'fixed', 'step': max(1, min(5, ss))}
        cfg['post_map'] = {'mode': 'identity'}
        return cfg

    # 新版随机生成
    cfg['dir_mode'] = _rand_dir_mode()
    cfg['block_size'] = random.randint(2, 4) if cfg['dir_mode'] == 'alternate_by_block' else None
    cfg['base_mag'] = random.randint(1, 3)
    cfg['triggers'] = _rand_triggers()
    cfg['reel_advance'] = _rand_reel_advance()
    cfg['post_map'] = _rand_post_map()
    return cfg


def _dir_sign(cfg: dict, idx0: int) -> int:
    # idx0 为0基索引，位置号为 idx0+1
    mode = cfg.get('dir_mode', 'forward')
    if mode == 'forward':
        return +1
    elif mode == 'alternate_by_pos':
        # 奇数位(1,3,5,...)向后，偶数位向前
        return +1 if ((idx0 + 1) % 2 == 1) else -1
    elif mode == 'alternate_by_block':
        bsz = cfg.get('block_size', 2) or 2
        blk = (idx0 // bsz)
        return +1 if (blk % 2 == 0) else -1
    else:
        return +1


def _extra_k_only(cfg: dict, idx0: int) -> int:
    extra = 0
    for t in cfg.get('triggers', []):
        ttype = t.get('type')
        if ttype == 'prime_positions':
            if is_prime(idx0 + 1):
                extra += int(t['k'])
        elif ttype == 'every_n':
            n = int(t['n'])
            if n > 0 and ((idx0 + 1) % n == 0):
                extra += int(t['k'])
        elif ttype == 'idx_mod_eq':
            m = int(t['m'])
            r = int(t['r'])
            if m > 0 and (idx0 % m) == r:
                extra += int(t['k'])
    return extra


def step_delta(cfg: dict, idx0: int) -> int:
    """
    计算在当前转盘上的位移量（带方向）。
    delta = sign * (base_mag + sum_k(trigger 满足))
    所有触发器仅依赖位置索引，确保可逆。
    """
    sign = _dir_sign(cfg, idx0)
    base = int(cfg.get('base_mag', 1))
    extra = _extra_k_only(cfg, idx0)
    return sign * (base + extra)


def _reel_step(cfg: dict, idx0: int) -> int:
    """
    根据推进规则返回当前位置到下一个字符时转盘索引的增量（对25取模）
    """
    ra = cfg.get('reel_advance', {'mode': 'fixed', 'step': 1})
    mode = ra.get('mode', 'fixed')
    if mode == 'fixed':
        return int(ra.get('step', 1))
    elif mode == 'alt_pos':
        # 奇数位用 step_a，偶数位用 step_b
        odd = ((idx0 + 1) % 2 == 1)
        return int(ra.get('step_a', 1) if odd else ra.get('step_b', 2))
    elif mode == 'pattern3':
        pat = ra.get('pattern', [1, 2, 3])
        if not pat:
            pat = [1]
        return int(pat[idx0 % len(pat)])
    else:
        return 1


def _alpha_mirror(ch: str) -> str:
    # A<->Z, B<->Y, ...
    o = ord(ch) - ord('A')
    return chr(ord('Z') - o)


def _rot_char(ch: str, k: int) -> str:
    o = (ord(ch) - ord('A') + k) % 26
    return chr(ord('A') + o)


def _apply_post_map(s: str, post_map: dict, forward: bool = True) -> str:
    mode = (post_map or {}).get('mode', 'identity')
    if mode == 'identity':
        return s
    if mode == 'mirror':
        return ''.join(_alpha_mirror(c) for c in s)
    if mode == 'rot':
        k = int(post_map.get('k', 0))
        k = k if forward else (-k)
        return ''.join(_rot_char(c, k) for c in s)
    return s


def cipher_encrypt(plaintext: str, rule_cfg: dict) -> str:
    """
    使用规则配置对明文加密：
      - 从 start_idx 指定的转盘开始
      - 对于第 i 个字符：
         * 在当前转盘上找到该字符位置 pos
         * 计算位移 delta（带方向）
         * 替换为该转盘上 pos+delta 处的字母（mod 26）
         * 根据推进规则更新转盘索引（mod 25）
      - 全部字符替换完成后，应用全局后置映射 post_map
    """
    res = []
    reel_idx = int(rule_cfg.get('start_idx', 0)) % len(REELS)
    for i, ch in enumerate(plaintext):
        reel = REELS[reel_idx]
        pos = reel.find(ch)
        if pos == -1:
            raise ValueError(f'Character {ch} not found on reel {reel_idx+1}')
        delta = step_delta(rule_cfg, i)
        new_pos = (pos + delta) % 26
        res.append(reel[new_pos])
        reel_idx = (reel_idx + _reel_step(rule_cfg, i)) % len(REELS)
    s = ''.join(res)
    s = _apply_post_map(s, rule_cfg.get('post_map'), forward=True)
    return s


def cipher_decrypt(ciphertext: str, rule_cfg: dict) -> str:
    """
    使用相同规则配置对密文解密：
      - 先对密文应用后置映射的逆变换
      - 从 start_idx 指定的转盘开始
      - 对于第 i 个字符：
         * 在当前转盘上找到该字符位置 pos
         * 计算位移 delta
         * 回退到该转盘上 pos-delta 处的字母（mod 26）
         * 根据推进规则更新转盘索引（mod 25）
    """
    pre = _apply_post_map(ciphertext, rule_cfg.get('post_map'), forward=False)
    res = []
    reel_idx = int(rule_cfg.get('start_idx', 0)) % len(REELS)
    for i, ch in enumerate(pre):
        reel = REELS[reel_idx]
        pos = reel.find(ch)
        if pos == -1:
            raise ValueError(f'Character {ch} not found on reel {reel_idx+1}')
        delta = step_delta(rule_cfg, i)
        orig_pos = (pos - delta) % 26
        res.append(reel[orig_pos])
        reel_idx = (reel_idx + _reel_step(rule_cfg, i)) % len(REELS)
    return ''.join(res)


def count_extra_shift(text: str, rule_cfg: dict) -> int:
    """
    统计在 text 加密过程中由触发器带来的额外位移总和。
    只累加触发器额外位数的绝对值，不计基础位移，方向不影响计数。
    """
    total = 0
    for i in range(len(text)):
        total += _extra_k_only(rule_cfg, i)
    return int(total)


def get_post_map_tag(rule_cfg: dict) -> str:
    """
    返回标准化的后置映射标识：
      - identity
      - mirror
      - rot_k （例如 rot_2）
    """
    pm = (rule_cfg or {}).get('post_map', {'mode': 'identity'})
    mode = pm.get('mode', 'identity')
    if mode == 'identity':
        return 'identity'
    if mode == 'mirror':
        return 'mirror'
    if mode == 'rot':
        k = int(pm.get('k', 0))
        return f'rot_{k}'
    return 'identity'


def get_rule_text(rule_cfg: dict) -> str:
    """
    将规则配置转为可读描述并给出全部二十五个转盘序列：
      - 位置号从 1 开始计数
      - 描述方向模式、块大小、基础位移、额外偏移触发器
      - 描述转盘推进模式与参数
      - 描述全局后置映射
      - 明确所有字母均为大写英文字母
      - 明确给出所有转盘的字母序列 以保证题目可独立求解
      文本不包含英文引号
    """
    start1 = int(rule_cfg.get('start_idx', 0)) + 1
    # 方向描述
    dm = rule_cfg.get('dir_mode', 'forward')
    if dm == 'forward':
        dir_text = '方向模式为固定向后替换 即每个字符在当前转盘上沿正向移动'
    elif dm == 'alternate_by_pos':
        dir_text = '方向模式为按位置交替 奇数位置向后 偶数位置向前 位置号从 1 开始计数'
    elif dm == 'alternate_by_block':
        bsz = rule_cfg.get('block_size', 2) or 2
        dir_text = f'方向模式为按块交替 每 {bsz} 个字符为一块 第一块向后 下一块向前 依次交替'
    else:
        dir_text = '方向模式为固定向后替换'

    base_mag = int(rule_cfg.get('base_mag', 1))
    base_text = f'基础位移为 {base_mag} 位'

    # 触发器描述
    trig = rule_cfg.get('triggers', [])
    if not trig:
        extra_text = '无额外偏移'
    else:
        parts = []
        for t in trig:
            if t['type'] == 'prime_positions':
                parts.append(f'在质数位置额外增加 {t["k"]} 位 其中质数位置指位置号为 2 3 5 7 等')
            elif t['type'] == 'every_n':
                parts.append(f'每第 {t["n"]} 个字符额外增加 {t["k"]} 位')
            elif t['type'] == 'idx_mod_eq':
                m = t['m']
                r = t['r']
                parts.append(f'按周期 {m} 循环 从第 {r + 1} 个开始每隔 {m} 个字符额外增加 {t["k"]} 位')
        extra_text = '额外偏移规则如下 ' + ' '.join(parts)

    # 推进规则描述
    ra = rule_cfg.get('reel_advance', {'mode': 'fixed', 'step': 1})
    md = ra.get('mode', 'fixed')
    if md == 'fixed':
        adv_text = f'转盘推进为固定每步增加 {ra.get("step", 1)} 并按二十五个转盘循环'
    elif md == 'alt_pos':
        adv_text = f'转盘推进按位置交替 奇数位置增加 {ra.get("step_a", 1)} 偶数位置增加 {ra.get("step_b", 2)} 并循环'
    elif md == 'pattern3':
        pat = ra.get('pattern', [1, 2, 3])
        adv_text = f'转盘推进按三步循环 依次增加 {pat[0]} {pat[1]} {pat[2]} 并循环'
    else:
        adv_text = '转盘推进为固定每步增加 1 并循环'

    # 后置映射描述
    pm = rule_cfg.get('post_map', {'mode': 'identity'})
    pm_mode = pm.get('mode', 'identity')
    if pm_mode == 'identity':
        pm_text = '全局后置映射为无'
    elif pm_mode == 'mirror':
        pm_text = '全局后置映射为镜像替换 即 A 与 Z 对应 B 与 Y 对应 以此类推'
    elif pm_mode == 'rot':
        k = int(pm.get('k', 0))
        pm_text = f'全局后置映射为全局循环平移 {k} 位 正向加 {k} 位 逆向减 {k} 位'
    else:
        pm_text = '全局后置映射为无'

    # 全部转盘序列
    reels_lines = []
    for i, seq in enumerate(REELS):
        reels_lines.append(f'第 {i + 1} 个转盘序列为 {seq}')
    reels_text = '为保证可独立求解 现给出全部二十五个转盘的字母序列 下列每一串从左到右构成该转盘上的环形顺序 字母均为大写\n' + '\n'.join(reels_lines)

    return (
        f'共有二十五个转盘 操作从第 {start1} 个转盘开始 {adv_text} '
        f'{dir_text} {base_text} 若满足额外偏移触发条件 则在当前方向上叠加偏移 {extra_text} '
        f'所有替换均在当前转盘进行 并对二十六个字母循环 '
        f'{pm_text}\n'
        f'{reels_text}'
    )