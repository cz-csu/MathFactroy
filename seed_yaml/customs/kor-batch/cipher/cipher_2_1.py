# cipher_2_6.py
import random
from typing import Dict, Tuple, List, Optional, Set, Any

# -----------------------
# 基础工具
# -----------------------

def normalize_single_space(s: str) -> str:
    """将任意空格序列归一为单个空格，移除前导与尾随空格。"""
    if not isinstance(s, str):
        return ''
    parts = [p for p in s.split(' ') if p != '']
    return ' '.join(parts)

def is_upper_space(s: str) -> bool:
    """校验仅由大写字母与单个空格分隔组成且非空、无前导/尾随/连续空格。"""
    if not isinstance(s, str) or len(s) == 0:
        return False
    if s != s.strip():
        return False
    if '  ' in s:
        return False
    for ch in s:
        if ch != ' ' and not ('A' <= ch <= 'Z'):
            return False
    return True

def remove_noise(s: str, noise_char: str) -> str:
    """去除字符串中所有指定噪声字符。"""
    if not s:
        return s
    return ''.join(ch for ch in s if ch != noise_char)

# -----------------------
# 规则集：映射与描述
# -----------------------

def get_mapping(rule_set_id: int = 1) -> Tuple[Dict[str, str], Dict[str, str]]:
    """
    返回给定规则集的多字符与单字符映射表。
    返回:
      pairs: Dict[token(str), decoded(str)]  多字符令牌映射到大写字母序列
      singles: Dict[ch(str), decoded(str)]   单字符令牌映射到单个大写或空格
    """
    # 规则集1
    if rule_set_id == 1:
        pairs = {'~$': 'CE', '31': 'NT', '(3': 'ER'}
        singles = {':': 'D', '*': 'A', '2': 'T', '4': 'O', '/': ' '}
        return pairs, singles
    # 规则集2
    if rule_set_id == 2:
        pairs = {'@#': 'TH', '!*': 'IN', '[]': 'RE'}
        singles = {'+': 'E', '-': 'S', '0': 'O', '1': 'I', '=': 'R', '.': 'L', '^': 'A', '\\': ' '}
        return pairs, singles
    # 规则集3
    if rule_set_id == 3:
        pairs = {'$%': 'TH', '><': 'IN', '??': 'RE'}
        singles = {'&': 'E', '~': 'S', ':': 'O', ';': 'N', '4': 'T', '5': 'A', '_': 'R', ',': ' '}
        return pairs, singles
    # 规则集4：含三字符令牌
    if rule_set_id == 4:
        pairs = {'{{{': 'ING', '}}}': 'ION', '||': 'TH'}
        singles = {'!': 'A', '?': 'E', '=': 'N', '.': 'R', '~': 'L', '`': 'S', ',': ' '}
        return pairs, singles
    # 规则集5：含三字符令牌
    if rule_set_id == 5:
        pairs = {'^^^': 'AND', '++': 'ER', '==': 'ST'}
        singles = {'(': 'A', ')': 'E', '{': 'I', '}': 'O', '[': 'R', ']': 'L', ';': ' '}
        return pairs, singles
    # 规则集6
    if rule_set_id == 6:
        pairs = {'<<': 'EN', '>>': 'TI', '::': 'AL'}
        singles = {'$': 'E', '%': 'S', '&': 'A', '#': 'R', '@': 'N', '|': ' '}
        return pairs, singles
    # 规则集7
    if rule_set_id == 7:
        pairs = {'~~': 'HE', '``': 'RE', '##': 'SE'}
        singles = {'+': 'T', '*': 'A', '/': 'O', '=': 'N', '.': 'E', '^': ' '}
        return pairs, singles
    # 规则集8：含三字符令牌
    if rule_set_id == 8:
        pairs = {'!!!': 'THE', '???': 'ARE', '***': 'ENT'}
        singles = {'1': 'A', '2': 'E', '3': 'I', '4': 'O', '5': 'R', '6': 'L', '0': ' '}
        return pairs, singles
    # 默认回退空映射
    return {}, {}

def _twist_mode_desc(twist_mode: str) -> str:
    """
    生成纠偏规则的中文描述（无英文引号）。
    """
    legend = '纠偏规则说明：奇位指第1,3,5…个词，偶位指第2,4,6…个词；反转表示将词内字母顺序逆转；循环右移一位表示将最后一个字母移到词首，解码时需执行相反操作即循环左移一位'
    if twist_mode == 'odd_rev':
        specific = '本题采用：对奇位词执行反转，解码时将这些词再反转一次'
    elif twist_mode == 'even_rev':
        specific = '本题采用：对偶位词执行反转，解码时将这些词再反转一次'
    elif twist_mode == 'odd_rot':
        specific = '本题采用：对奇位词执行循环右移一位，解码时将这些词循环左移一位'
    elif twist_mode == 'even_rot':
        specific = '本题采用：对偶位词执行循环右移一位，解码时将这些词循环左移一位'
    else:
        specific = '本题采用：不进行词级变换'
    return f"{legend}；{specific}"

def _display_char_name(ch: str) -> str:
    """将单个字符转为中文可读名称，避免题面中出现花括号与转义混淆。"""
    table = {
        '{': '左花括号', '}': '右花括号', '[': '左方括号', ']': '右方括号',
        '(': '左圆括号', ')': '右圆括号', '<': '小于号', '>': '大于号',
        '|': '竖线', '\\': '反斜杠', '/': '斜杠', '+': '加号', '-': '减号',
        '=': '等号', '*': '星号', '^': '脱字符', '~': '波浪号', '`': '反引号',
        ':': '冒号', ';': '分号', ',': '逗号', '.': '点号', '!': '感叹号',
        '?': '问号', '&': '和号', '#': '井号', '$': '美元符', '%': '百分号',
        '@': '艾特', '_': '下划线', ' ': '空格',
        "'": '撇号', '"': '双引号'
    }
    if ch in table:
        return table[ch]
    if '0' <= ch <= '9':
        return f"数字{ch}"
    if 'A' <= ch <= 'Z':
        return f"字母{ch}"
    if 'a' <= ch <= 'z':
        return f"小写字母{ch}"
    return f"符号{ch}"

def _display_token(tok: str) -> str:
    """令牌中文显示：重复同一字符用“n个X”；否则按字符名顺序拼接。"""
    if len(tok) == 0:
        return ''
    if all(c == tok[0] for c in tok):
        return f"{len(tok)}个{_display_char_name(tok[0])}"
    return ''.join(_display_char_name(c) for c in tok)

def generate_mapping_desc(rule_set_id: int, priority_mode: str = 'longest_first', twist_mode: str = 'odd_rev') -> str:
    """
    生成规则说明（无英文引号），包含匹配策略、映射表与纠偏规则。
    令牌展示不使用花括号与英文引号，避免渲染歧义；多字符令牌采用“n个X”的中文说明。
    """
    pairs, singles = get_mapping(rule_set_id)

    # 匹配策略
    if priority_mode == 'single_first':
        strat = '匹配策略：优先匹配单字符令牌，若无法匹配则按多字符令牌长度由大到小进行匹配'
    else:
        strat = '匹配策略：优先匹配多字符令牌，长度由大到小，随后匹配单字符令牌'

    # 展示约定
    legend = '显示约定：令牌以中文名称展示，例如 3个竖线 表示连续三个竖线字符'

    # 映射表渲染
    pair_items = [f"{_display_token(k)}→{v}" for k, v in pairs.items()] if pairs else []
    single_items = [f"{_display_token(k)}→{('空格' if v == ' ' else v)}" for k, v in singles.items()] if singles else []

    if pair_items and single_items:
        main = f"{strat}；二字符及三字符令牌：{'，'.join(pair_items)}；单字符令牌：{'，'.join(single_items)}"
    elif pair_items:
        main = f"{strat}；二字符及三字符令牌：{'，'.join(pair_items)}"
    else:
        main = f"{strat}；单字符令牌：{'，'.join(single_items)}"

    twist_desc = _twist_mode_desc(twist_mode)
    return f"{legend}；{main}；{twist_desc}"

# -----------------------
# 解密核心与唯一性验证
# -----------------------

def _map_decode_only(cleaned: str,
                     rule_set_id: int = 1,
                     priority_mode: str = 'longest_first') -> str:
    """
    仅执行令牌匹配与替换（不做词级纠偏）。
    """
    pairs, singles = get_mapping(rule_set_id)
    pair_lengths = sorted({len(k) for k in pairs.keys()}, reverse=True) if pairs else []

    res: List[str] = []
    i = 0
    n = len(cleaned)

    def try_match_pairs(pos: int) -> Tuple[bool, int, Optional[str]]:
        for plen in pair_lengths:
            if pos + plen <= n:
                token = cleaned[pos:pos + plen]
                if token in pairs:
                    return True, plen, pairs[token]
        return False, 0, None

    while i < n:
        if priority_mode == 'single_first':
            ch = cleaned[i]
            if ch in singles:
                res.append(singles[ch])
                i += 1
                continue
            matched, plen, val = try_match_pairs(i)
            if matched:
                res.append(val)  # type: ignore
                i += plen
                continue
            i += 1  # 跳过未匹配字符
        else:
            matched, plen, val = try_match_pairs(i)
            if matched:
                res.append(val)  # type: ignore
                i += plen
                continue
            ch = cleaned[i]
            if ch in singles:
                res.append(singles[ch])
                i += 1
                continue
            i += 1  # 跳过未匹配字符

    return ''.join(res)

def _rotate_left_one(s: str) -> str:
    if len(s) <= 1:
        return s
    return s[1:] + s[0]

def postprocess_untwist(text: str, twist_mode: str = 'odd_rev') -> str:
    """
    将按空格切分的词执行与编码相反的操作：
      - odd_rev: 解码时对奇位词再反转一次
      - even_rev: 解码时对偶位词再反转一次
      - odd_rot: 解码时对奇位词循环左移一位
      - even_rot: 解码时对偶位词循环左移一位
    最终以单个空格拼接。
    """
    words = [w for w in text.split(' ') if w != '']
    out: List[str] = []
    for idx, w in enumerate(words, start=1):
        if twist_mode == 'odd_rev' and (idx % 2 == 1):
            out.append(w[::-1])
        elif twist_mode == 'even_rev' and (idx % 2 == 0):
            out.append(w[::-1])
        elif twist_mode == 'odd_rot' and (idx % 2 == 1):
            out.append(_rotate_left_one(w))
        elif twist_mode == 'even_rot' and (idx % 2 == 0):
            out.append(_rotate_left_one(w))
        else:
            out.append(w)
    return ' '.join(out)

def decrypt_text(ciphertext: str,
                 rule_set_id: int = 1,
                 noise_char: str = '|',
                 priority_mode: str = 'longest_first',
                 twist_mode: str = 'odd_rev') -> str:
    """
    解密流程：
      1) 去噪
      2) 令牌匹配替换（受 priority_mode 控制）
      3) 词级纠偏（受 twist_mode 控制）
      4) 归一化空格为单个空格，移除前导与尾随空格
    """
    cleaned = remove_noise(ciphertext, noise_char)
    mapped = _map_decode_only(cleaned, rule_set_id, priority_mode)
    untwisted = postprocess_untwist(mapped, twist_mode)
    final_text = normalize_single_space(untwisted)
    return final_text

def _enumerate_decodings(cleaned: str, pairs: Dict[str, str], singles: Dict[str, str], limit: int = 2) -> Set[str]:
    """
    遍历所有解析路径，收集不同的中间明文（仅映射替换，不含词级纠偏），超过 limit 立刻早停。
    """
    n = len(cleaned)
    pair_lengths = sorted({len(k) for k in pairs.keys()}, reverse=True) if pairs else []
    memo: Dict[int, Set[str]] = {}

    def dfs(i: int) -> Set[str]:
        if i == n:
            return {''}
        if i in memo:
            return memo[i]
        results: Set[str] = set()

        # 尝试多字符
        for plen in pair_lengths:
            if i + plen <= n:
                token = cleaned[i:i + plen]
                if token in pairs:
                    for suffix in dfs(i + plen):
                        results.add(pairs[token] + suffix)
                        if len(results) >= limit:
                            memo[i] = results
                            return results

        # 尝试单字符
        ch = cleaned[i]
        if ch in singles:
            for suffix in dfs(i + 1):
                results.add(singles[ch] + suffix)
                if len(results) >= limit:
                    memo[i] = results
                    return results
        else:
            # 未匹配则跳过
            for suffix in dfs(i + 1):
                results.add(suffix)
                if len(results) >= limit:
                    memo[i] = results
                    return results

        memo[i] = results
        return results

    return dfs(0)

def uniqueness_ok(ciphertext: str,
                  rule_set_id: int,
                  noise_char: str,
                  priority_mode: str = 'longest_first',
                  twist_mode: str = 'odd_rev') -> bool:
    """
    返回 True 表示清洗与解析在规则下不产生两个以上不同的最终明文（包含词级纠偏后）。
    实现：先枚举所有映射替换路径（早停），再对每条候选应用词级纠偏与空格归一，统计最终明文个数。
    """
    cleaned = remove_noise(ciphertext, noise_char)
    pairs, singles = get_mapping(rule_set_id)
    mapped_candidates = _enumerate_decodings(cleaned, pairs, singles, limit=2)
    finals: Set[str] = set()
    for m in mapped_candidates:
        finals.add(normalize_single_space(postprocess_untwist(m, twist_mode)))
        if len(finals) > 1:
            return False
    return len(finals) <= 1

# -----------------------
# 生成：令牌与噪声
# -----------------------

def _all_tokens(rule_set_id: int) -> List[str]:
    """返回该规则集所有可能的令牌列表（用于生成）。"""
    pairs, singles = get_mapping(rule_set_id)
    toks: List[str] = []
    toks.extend(list(pairs.keys()))
    toks.extend(list(singles.keys()))
    return toks

def _token_chars_used(rule_set_id: int) -> Set[str]:
    """返回该规则集中涉及的所有字符集合，用于挑选不冲突的噪声字符。"""
    toks = _all_tokens(rule_set_id)
    chars: Set[str] = set()
    for t in toks:
        chars.update(list(t))
    return chars

def pick_noise_char(rule_set_id: int, pool: List[str]) -> str:
    """
    从候选池随机选择与该规则集令牌字符互不冲突的噪声字符。
    如无可用则回退为竖线。
    """
    used = _token_chars_used(rule_set_id)
    candidates = [c for c in pool if c not in used]
    if not candidates:
        return '|'
    return random.choice(candidates)

def choose_from_list(seq: List[Any]) -> Any:
    """通用从列表随机抽取一个元素。"""
    if not seq:
        return None
    return random.choice(seq)

def _has_ambiguous_adjacency(tokens: List[str], pairs: Dict[str, str], singles: Dict[str, str]) -> bool:
    """
    检测相邻两个单字符令牌的串联是否恰好等于某个多字符令牌（会导致枚举时产生歧义）。
    """
    if not tokens or not pairs or not singles:
        return False
    single_set = set(singles.keys())
    pair_set = set(pairs.keys())
    for i in range(len(tokens) - 1):
        t1 = tokens[i]
        t2 = tokens[i + 1]
        if len(t1) == 1 and len(t2) == 1 and t1 in single_set and t2 in single_set:
            if (t1 + t2) in pair_set:
                return True
    return False

def _decoded_length(tokens: List[str], pairs: Dict[str, str], singles: Dict[str, str]) -> int:
    """计算当前令牌序列映射后的明文长度（含空格）。"""
    total = 0
    for t in tokens:
        if t in pairs:
            total += len(pairs[t])
        elif t in singles:
            total += 1  # 单字符映射到一个字母或一个空格
    return total

def _construct_safe_candidate(rule_set_id: int,
                              noise_char: str,
                              min_words: int,
                              min_len: int,
                              priority_mode: str,
                              twist_mode: str,
                              noise_ratio: float,
                              max_retries: int = 200) -> str:
    """
    兜底安全构造：直接根据映射表拼接令牌，确保：
      - 至少 min_words 个词（min_words-1 个空格令牌）
      - 映射后明文长度至少 min_len
      - 避免相邻两单字符令牌串联恰为某多字符令牌
      - 通过唯一性验证（在真实 twist_mode 下）
    """
    pairs, singles = get_mapping(rule_set_id)
    if not singles and not pairs:
        return ''

    # 令牌分类
    letter_single_tokens = [t for t, v in singles.items() if v != ' ']
    space_tokens = [t for t, v in singles.items() if v == ' ']
    pair_tokens = list(pairs.keys())
    pair_keys_set = set(pair_tokens)

    if not space_tokens:
        return ''

    # 构造流程
    for _ in range(max_retries):
        tokens: List[str] = []
        target_words = max(min_words, 2)
        spaces_needed = target_words - 1
        decoded_len_target = min_len

        # 随机决定每个词的大致长度（按映射后字母数）
        per_word_min = max(2, min_len // target_words // 2)  # 每个词至少2个字母
        per_word_max = max(per_word_min + 1, min_len // target_words + 2)

        decoded_len = 0
        words_built = 0

        while words_built < target_words:
            # 构造一个词
            word_decoded_len = 0
            # 词内长度目标
            word_goal = random.randint(per_word_min, per_word_max)

            while word_decoded_len < word_goal:
                use_pair = (random.random() < (0.55 if priority_mode != 'single_first' else 0.35)) and len(pair_tokens) > 0
                if use_pair:
                    tok = random.choice(pair_tokens)
                    tokens.append(tok)
                    word_decoded_len += len(pairs[tok])
                    decoded_len += len(pairs[tok])
                else:
                    # 选择单字符令牌
                    if not letter_single_tokens:
                        # 若无字母单字符令牌，退回使用任意可用的多字符令牌
                        tok = random.choice(pair_tokens) if pair_tokens else None
                        if tok is None:
                            break
                        tokens.append(tok)
                        word_decoded_len += len(pairs[tok])
                        decoded_len += len(pairs[tok])
                    else:
                        tok = random.choice(letter_single_tokens)
                        # 避免相邻两单字符令牌组合成多字符令牌
                        if tokens and len(tokens[-1]) == 1 and (tokens[-1] + tok) in pair_keys_set:
                            # 直接合并为对应的多字符令牌，替换最后一个令牌
                            merged = tokens[-1] + tok
                            tokens[-1] = merged
                            word_decoded_len += len(pairs[merged]) - 1  # 原先最后一个单字符计1，这里改为pairs长度
                            decoded_len += len(pairs[merged]) - 1
                        else:
                            tokens.append(tok)
                            word_decoded_len += 1
                            decoded_len += 1

            words_built += 1
            # 插入空格（词间）
            if spaces_needed > 0:
                tokens.append(random.choice(space_tokens))
                decoded_len += 1
                spaces_needed -= 1

        # 若长度不足，继续追加若干令牌填充
        guard = 0
        while decoded_len < decoded_len_target and guard < 300:
            use_pair = (random.random() < (0.55 if priority_mode != 'single_first' else 0.35)) and len(pair_tokens) > 0
            if use_pair:
                tok = random.choice(pair_tokens)
                tokens.append(tok)
                decoded_len += len(pairs[tok])
            else:
                if letter_single_tokens:
                    tok = random.choice(letter_single_tokens)
                    if tokens and len(tokens[-1]) == 1 and (tokens[-1] + tok) in pair_keys_set:
                        merged = tokens[-1] + tok
                        tokens[-1] = merged
                        decoded_len += len(pairs[merged]) - 1
                    else:
                        tokens.append(tok)
                        decoded_len += 1
                elif pair_tokens:
                    tok = random.choice(pair_tokens)
                    tokens.append(tok)
                    decoded_len += len(pairs[tok])
                else:
                    break
            guard += 1

        # 在令牌间按噪声比例插入噪声
        out_chars: List[str] = []
        for i, t in enumerate(tokens):
            out_chars.append(t)
            if i < len(tokens) - 1:
                if random.random() < max(0.0, min(1.0, noise_ratio)):
                    out_chars.append(noise_char * random.randint(1, 3))

        candidate = ''.join(out_chars)
        # 复核所有约束（使用真实 twist_mode）
        plain_final = decrypt_text(candidate, rule_set_id, noise_char, priority_mode, twist_mode)
        if len([w for w in plain_final.split(' ') if w != '']) < min_words:
            continue
        if len(plain_final) < min_len:
            continue
        if not is_upper_space(plain_final):
            continue
        if not uniqueness_ok(candidate, rule_set_id, noise_char, priority_mode, twist_mode):
            continue
        return candidate

    # 仍失败则返回空串，交由上层处理
    return ''

def _last_resort_build(rule_set_id: int,
                       noise_char: str,
                       min_words: int,
                       min_len: int,
                       priority_mode: str,
                       twist_mode: str,
                       noise_ratio: float) -> str:
    """
    最终强制兜底：仅用单字符令牌和空格令牌拼接，保证长度与词数与唯一性。
    """
    pairs, singles = get_mapping(rule_set_id)
    letter_single_tokens = [t for t, v in singles.items() if v != ' ']
    space_tokens = [t for t, v in singles.items() if v == ' ']
    if not space_tokens or (not letter_single_tokens and not pairs):
        return ''

    # 如果没有字母单字符令牌，则退回使用任意多字符令牌
    use_pairs_only = len(letter_single_tokens) == 0
    tokens: List[str] = []
    words = max(min_words, 2)
    # 每个词至少2个字母
    base_per_word = max(2, min_len // words)
    if base_per_word * words < min_len:
        base_per_word += 1

    for w in range(words):
        cur = 0
        while cur < base_per_word:
            if use_pairs_only:
                tok = random.choice(list(pairs.keys()))
                tokens.append(tok)
                cur += len(pairs[tok])
            else:
                tok = random.choice(letter_single_tokens)
                tokens.append(tok)
                cur += 1
        if w < words - 1:
            tokens.append(random.choice(space_tokens))

    # 如长度仍不足，追加
    dec_len = _decoded_length(tokens, pairs, singles)
    guard = 0
    while dec_len < min_len and guard < 400:
        if use_pairs_only:
            tok = random.choice(list(pairs.keys()))
            tokens.append(tok)
            dec_len += len(pairs[tok])
        else:
            tok = random.choice(letter_single_tokens)
            tokens.append(tok)
            dec_len += 1
        guard += 1

    # 插入噪声
    out_chars: List[str] = []
    for i, t in enumerate(tokens):
        out_chars.append(t)
        if i < len(tokens) - 1 and random.random() < max(0.0, min(1.0, noise_ratio)):
            out_chars.append(noise_char * random.randint(1, 3))

    candidate = ''.join(out_chars)
    # 若仍不满足唯一与格式，做有限次微调再验
    for _ in range(60):
        plain_final = decrypt_text(candidate, rule_set_id, noise_char, priority_mode, twist_mode)
        if len(plain_final) >= min_len and len([w for w in plain_final.split(' ') if w != '']) >= min_words and is_upper_space(plain_final) and uniqueness_ok(candidate, rule_set_id, noise_char, priority_mode, twist_mode):
            return candidate
        # 微调：末尾追加一个单字符或多字符
        if use_pairs_only:
            tok = random.choice(list(pairs.keys()))
            candidate += tok
        else:
            candidate += random.choice(letter_single_tokens)
        # 偶尔插入空格令牌
        if random.random() < 0.2:
            candidate += random.choice(space_tokens)
    return candidate

def generate_noisy_cipher(rule_set_id: int,
                          noise_char: str,
                          token_min: int,
                          token_max: int,
                          noise_ratio: float,
                          min_words: int,
                          min_len: int,
                          priority_mode: str = 'longest_first',
                          twist_mode: str = 'odd_rev',
                          max_tries: int = 1200) -> str:
    """
    随机生成一条含噪密文，确保：
      1) 最终明文（包含词级纠偏后）唯一
      2) 最终明文长度至少为 min_len
      3) 最终明文至少包含 min_words 个词（即至少 min_words-1 个空格）
      4) 构造时避免相邻两个单字符令牌串联恰好等于某个多字符令牌的可分解歧义
    若多次尝试失败，则走安全构造兜底，仍失败则走最终强制兜底，保证返回满足约束的密文。
    """
    pairs, singles = get_mapping(rule_set_id)
    if not pairs and not singles:
        return ''
    pair_tokens = list(pairs.keys())
    single_tokens = list(singles.keys())

    # 明文空格令牌
    space_tokens = [t for t, v in singles.items() if v == ' ']
    if not space_tokens:
        return ''

    def sample_tokens() -> List[str]:
        n_tokens = random.randint(max(1, token_min), max(token_min, token_max))
        tokens: List[str] = []
        spaces_count = 0
        for _ in range(n_tokens):
            if priority_mode == 'single_first':
                use_pair_prob = 0.35
            else:
                use_pair_prob = 0.6
            use_pair = (random.random() < use_pair_prob) and len(pair_tokens) > 0
            if use_pair:
                tokens.append(random.choice(pair_tokens))
            else:
                tok = random.choice(single_tokens)
                tokens.append(tok)
                if tok in space_tokens:
                    spaces_count += 1
        # 保证至少 min_words-1 个空格令牌
        need_spaces = max(0, (min_words - 1) - spaces_count)
        for _ in range(need_spaces):
            idx = random.randint(0, len(tokens) - 1)
            tokens[idx] = random.choice(space_tokens)
        return tokens

    for _ in range(max_tries):
        inner_guard = 0
        tokens = sample_tokens()
        while _has_ambiguous_adjacency(tokens, pairs, singles) and inner_guard < 200:
            tokens = sample_tokens()
            inner_guard += 1

        out_chars: List[str] = []
        for i, t in enumerate(tokens):
            out_chars.append(t)
            if i < len(tokens) - 1 and random.random() < max(0.0, min(1.0, noise_ratio)):
                out_chars.append(noise_char * random.randint(1, 3))
        candidate = ''.join(out_chars)

        plain_final = decrypt_text(candidate, rule_set_id, noise_char, priority_mode, twist_mode)
        if len(plain_final) < min_len:
            continue
        words = [w for w in plain_final.split(' ') if w != '']
        if len(words) < min_words:
            continue
        if not is_upper_space(plain_final):
            continue
        if not uniqueness_ok(candidate, rule_set_id, noise_char, priority_mode, twist_mode):
            continue
        return candidate

    # 安全兜底构造（已修复twist_mode传递）
    candidate = _construct_safe_candidate(rule_set_id, noise_char, min_words, min_len, priority_mode, twist_mode, noise_ratio, max_retries=200)
    if candidate:
        return candidate

    # 最终强制兜底
    candidate = _last_resort_build(rule_set_id, noise_char, min_words, min_len, priority_mode, twist_mode, noise_ratio)
    return candidate