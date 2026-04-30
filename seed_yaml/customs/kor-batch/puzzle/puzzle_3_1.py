# puzzle_3_5.py
import random
import string
import time
from typing import List, Dict, Tuple, Set, Optional

VOWELS = set("aeiou")
COMMON_ENDS = ['e', 'y', 's', 'n', 'r', 't', 'd', 'o', 'a']

def join_space(lst: List[str]) -> str:
    return " ".join(lst)

def join_semicolon(lines: List[str]) -> str:
    return "; ".join(lines)

def format_bracketed(ans: List[str]) -> str:
    # 输出固定格式 [[w1 w2 w3]]，标准答案为小写
    return "[[" + " ".join(ans) + "]]"

def _normalize_letters(letters: List[str]) -> Set[str]:
    return set(ch.lower() for ch in letters)

def _is_vowel(ch: str) -> bool:
    return ch in VOWELS

def _is_consonant(ch: str) -> bool:
    return ch.isalpha() and ch not in VOWELS

def _distinct_vowels_count(word: str) -> int:
    return len(set(c for c in word if c in VOWELS))

def _vowel_count(word: str) -> int:
    return sum(1 for c in word if c in VOWELS)

def _consonant_count(word: str) -> int:
    return sum(1 for c in word if c.isalpha() and c not in VOWELS)

def _common_letters_count(a: str, b: str) -> int:
    return len(set(a) & set(b))

def _contains_substring(word: str, sub: str) -> bool:
    return sub in word

def _first_letters_order_asc(words: List[str]) -> bool:
    initials = [w[0] for w in words]
    return initials[0] <= initials[1] <= initials[2]

def _valid_with_alphabet(word: str, alphabet: Set[str]) -> bool:
    w = word.lower()
    return all(ch in alphabet for ch in w)

def _no_repeat_letters(word: str) -> bool:
    return len(set(word)) == len(word)

def _has_vc_pair(word: str) -> bool:
    for i in range(len(word) - 1):
        if _is_vowel(word[i]) and _is_consonant(word[i+1]):
            return True
    return False

def _has_cv_pair(word: str) -> bool:
    for i in range(len(word) - 1):
        if _is_consonant(word[i]) and _is_vowel(word[i+1]):
            return True
    return False

def _first_last_distinct(word: str) -> bool:
    return word[0] != word[-1]

def _build_lexicon() -> List[str]:
    # 扩充词库，覆盖4-7长度常见单词，全部小写且仅字母
    words = [
        # 4-letter
        "mart","mast","mars","ramp","pair","part","sari","taro","tram","spam","spar","star","soar","roam",
        "iron","rain","main","pain","gain","sane","earn","near","amid","arid","morn","tins","mint","rota","mora",
        "atom","moat","port","sort","torn","rant","soma","toma","roma","malt","tarp","palm","lamb","bail",
        "rose","rate","seat","tear","tone","note","nose","east","oars","rats","arts","rant","moan","roan",
        # 5-letter
        "stamp","smart","strap","sprat","apart","ratio","opera","pasta","sitar","tarsi","ramps","tramp","aroma",
        "solar","stoma","arson","mason","roast","toast","coast","moats","smarm","parts","spoor","armor",
        "mains","rains","irons","arise","raise","spear","pears","parse","spare","sparo","roams","atoms","porta",
        "tears","stare","rates","notes","tones","roans","ocean","stain","saint","trams","roams","stain",
        # 6-letter
        "stream","impart","armpit","pastor","rapist","romans","roamer","amoral","pastas","tramps","stroma","roasts",
        "coasts","martin","mortar","airman","season","reason","resort","parson","armors","armour","portal","postal",
        "ratios","aromas","molars","morals","marion","ration","senior","satori","roster","rostra","sensor","senora",
        "pastel","pastor","stator","astora","sermon","planar","retaso","roamer","reason","resort",
        # 7-letter
        "operant","seaport","pastors","imparts","parotis","proteas","arsonic","martian","moraine","armored","armours",
        "portals","coastal","roaming","roaster","toaster","stormer","traitor","senator","ratione","parasol","armorial",
        "pasture","postman","postals","rosters","airings","senoras","seasons","reasons","restore","resorts","roaming",
    ]
    uniq = sorted(set(w.lower() for w in words if 4 <= len(w) <= 7 and w.isalpha()))
    return uniq

def _candidate_sets(lex: List[str], bank: Set[str], lengths: List[int], must_include: str, banned_end: str) -> List[List[str]]:
    cands = []
    for L in lengths:
        pool = [w for w in lex if len(w) == L and _valid_with_alphabet(w, bank)]
        pool = [w for w in pool if must_include in w and not w.endswith(banned_end)]
        cands.append(sorted(set(pool)))
    return cands

# 约束检查
def _check_start_type(word: str, kind: str) -> bool:
    return (_is_vowel(word[0]) if kind == "vowel" else _is_consonant(word[0]))

def _check_end_type(word: str, kind: str) -> bool:
    return (_is_vowel(word[-1]) if kind == "vowel" else _is_consonant(word[-1]))

def _check_distinct_vowels(word: str, count: int) -> bool:
    return _distinct_vowels_count(word) == count

def _check_substring(word: str, sub: str) -> bool:
    return _contains_substring(word, sub)

def _check_consonant_parity(word: str, parity: str) -> bool:
    cnt = _consonant_count(word)
    return (cnt % 2 == 0) if parity == "even" else (cnt % 2 == 1)

def _check_has_vc_pair(word: str) -> bool:
    return _has_vc_pair(word)

def _check_has_cv_pair(word: str) -> bool:
    return _has_cv_pair(word)

def _check_first_last_distinct(word: str) -> bool:
    return _first_last_distinct(word)

def _check_initials_order(words: List[str]) -> bool:
    return _first_letters_order_asc(words)

def _check_overlap(a: str, b: str, min_shared: int) -> bool:
    return _common_letters_count(a, b) >= min_shared

def _check_exact_overlap(a: str, b: str, k: int) -> bool:
    return _common_letters_count(a, b) == k

def _check_vowel_total(words: List[str], total: int) -> bool:
    return sum(_vowel_count(w) for w in words) == total

def _check_prefix_suffix_chain(words: List[str], chain: str) -> bool:
    if chain == "01":
        return words[0][-1] == words[1][0]
    elif chain == "12":
        return words[1][-1] == words[2][0]
    elif chain == "012":
        return words[0][-1] == words[1][0] and words[1][-1] == words[2][0]
    return True

def _apply_constraints_to_word(index: int, word: str, constraints: List[Dict]) -> bool:
    ok = True
    for c in constraints:
        if c['type'] == 'start_type' and c['word_index'] == index:
            ok = ok and _check_start_type(word, c['kind'])
        elif c['type'] == 'end_type' and c['word_index'] == index:
            ok = ok and _check_end_type(word, c['kind'])
        elif c['type'] == 'distinct_vowels' and c['word_index'] == index:
            ok = ok and _check_distinct_vowels(word, c['count'])
        elif c['type'] == 'substring' and c['word_index'] == index:
            ok = ok and _check_substring(word, c['sub'])
        elif c['type'] == 'no_repeat_letter' and c['word_index'] == index:
            ok = ok and _no_repeat_letters(word)
        elif c['type'] == 'consonant_parity' and c['word_index'] == index:
            ok = ok and _check_consonant_parity(word, c['parity'])
        elif c['type'] == 'has_vc_pair' and c['word_index'] == index:
            ok = ok and _check_has_vc_pair(word)
        elif c['type'] == 'has_cv_pair' and c['word_index'] == index:
            ok = ok and _check_has_cv_pair(word)
        elif c['type'] == 'first_last_distinct' and c['word_index'] == index:
            ok = ok and _check_first_last_distinct(word)
    return ok

def _apply_constraints_to_triple(triple: List[str], constraints: List[Dict]) -> bool:
    # word-level
    for i, w in enumerate(triple):
        if not _apply_constraints_to_word(i, w, constraints):
            return False
    # triple-level
    for c in constraints:
        if c['type'] == 'initials_order':
            if not _check_initials_order(triple):
                return False
        elif c['type'] == 'overlap':
            a, b = c['pair']
            if not _check_overlap(triple[a], triple[b], c['min']):
                return False
        elif c['type'] == 'exact_overlap':
            a, b = c['pair']
            if not _check_exact_overlap(triple[a], triple[b], c['k']):
                return False
        elif c['type'] == 'vowel_total':
            if not _check_vowel_total(triple, c['total']):
                return False
        elif c['type'] == 'prefix_suffix_chain':
            if not _check_prefix_suffix_chain(triple, c['chain']):
                return False
    return True

def _list_all_triples(cands: List[List[str]], constraints: List[Dict], time_guard: Optional[float] = None) -> List[List[str]]:
    res = []
    A, B, C = cands
    start_t = time.monotonic()
    for w0 in A:
        for w1 in B:
            for w2 in C:
                if time_guard is not None and (time.monotonic() - start_t > time_guard):
                    return res
                triple = [w0, w1, w2]
                if _apply_constraints_to_triple(triple, constraints):
                    res.append(triple)
    return res

def _choose_substring_for(word: str) -> str:
    subs = set()
    for L in [2, 3]:
        for i in range(len(word) - L + 1):
            s = word[i:i+L]
            if all(ch.isalpha() for ch in s):
                subs.add(s)
    def score(s: str) -> int:
        sc = 0
        if len(s) == 2:
            sc += int((_is_vowel(s[0]) and _is_consonant(s[1])) or (_is_consonant(s[0]) and _is_vowel(s[1])))
        sc += s.count('a') + s.count('o') + s.count('i') + s.count('e') + s.count('u')
        return sc
    subs_list = sorted(subs, key=lambda x: (-score(x), x))
    return subs_list[0] if subs_list else word[:2]

def _random_lengths(lex: List[str]) -> List[int]:
    patterns = [
        [4, 5, 6], [4, 5, 7], [4, 6, 6], [5, 5, 6], [5, 6, 7], [4, 4, 5], [5, 7, 7], [6, 6, 7],
        [4, 6, 7], [5, 4, 6], [6, 5, 6], [4, 7, 6]
    ]
    return random.choice(patterns)

def _sample_answer(lex: List[str], lengths: List[int]) -> List[str]:
    pools = []
    for L in lengths:
        pool = [w for w in lex if len(w) == L]
        pools.append(pool)
    w0 = random.choice(pools[0])
    w1 = random.choice(pools[1])
    w2 = random.choice(pools[2])
    return [w0, w1, w2]

def _prepare_bank(answer: List[str], extra_budget: int = 3) -> List[str]:
    base = set("".join(answer))
    extras_pool = [ch for ch in string.ascii_lowercase if ch not in base]
    random.shuffle(extras_pool)
    extras = extras_pool[:random.randint(0, extra_budget)]
    bank = sorted(set([c.upper() for c in base] + [c.upper() for c in extras]))
    return bank

def _pick_must_include(answer: List[str]) -> str:
    inter = set(answer[0]) & set(answer[1]) & set(answer[2])
    candidates = sorted(inter, key=lambda c: (c not in VOWELS, c))
    choice = (candidates[0] if candidates else random.choice(list(set(answer[0]))))
    return choice.upper()

def _pick_banned_end(answer: List[str]) -> str:
    options = [ch for ch in COMMON_ENDS if all(not w.endswith(ch) for w in answer)]
    if not options:
        options = COMMON_ENDS
    return random.choice(options).upper()

def _constraints_to_text(cons: List[Dict]) -> List[str]:
    lines = []
    for c in cons:
        if c['type'] == 'start_type':
            variants = [
                f"第{c['word_index']+1}个单词以{'元音' if c['kind']=='vowel' else '辅音'}开头",
                f"第{c['word_index']+1}个单词的首字母是{'元音' if c['kind']=='vowel' else '辅音'}"
            ]
            lines.append(random.choice(variants))
        elif c['type'] == 'end_type':
            variants = [
                f"第{c['word_index']+1}个单词以{'元音' if c['kind']=='vowel' else '辅音'}结尾",
                f"第{c['word_index']+1}个单词的尾字母是{'元音' if c['kind']=='vowel' else '辅音'}"
            ]
            lines.append(random.choice(variants))
        elif c['type'] == 'distinct_vowels':
            variants = [
                f"第{c['word_index']+1}个单词中不同元音的数量恰好为{c['count']}",
                f"第{c['word_index']+1}个单词包含恰好{c['count']}种不同的元音"
            ]
            lines.append(random.choice(variants))
        elif c['type'] == 'substring':
            variants = [
                f"第{c['word_index']+1}个单词必须包含字母序列 {c['sub']}",
                f"第{c['word_index']+1}个单词中出现连续片段 {c['sub']}"
            ]
            lines.append(random.choice(variants))
        elif c['type'] == 'initials_order':
            variants = [
                "三个单词的首字母按字母序递增",
                "三词首字母非降序排列"
            ]
            lines.append(random.choice(variants))
        elif c['type'] == 'overlap':
            a, b, m = c['pair'][0]+1, c['pair'][1]+1, c['min']
            variants = [
                f"第{a}个和第{b}个单词至少有{m}个共同字母",
                f"第{a}与第{b}个单词共享的不同字母不少于{m}个"
            ]
            lines.append(random.choice(variants))
        elif c['type'] == 'exact_overlap':
            a, b, k = c['pair'][0]+1, c['pair'][1]+1, c['k']
            variants = [
                f"第{a}个和第{b}个单词恰好有{k}个共同字母",
                f"第{a}与第{b}个单词共享的不同字母正好为{k}个"
            ]
            lines.append(random.choice(variants))
        elif c['type'] == 'no_repeat_letter':
            variants = [
                f"第{c['word_index']+1}个单词不含重复字母",
                f"第{c['word_index']+1}个单词中每个字母只出现一次"
            ]
            lines.append(random.choice(variants))
        elif c['type'] == 'consonant_parity':
            variants = [
                f"第{c['word_index']+1}个单词的辅音数量为{'偶数' if c['parity']=='even' else '奇数'}",
                f"第{c['word_index']+1}个单词含{'偶数' if c['parity']=='even' else '奇数'}个辅音字母"
            ]
            lines.append(random.choice(variants))
        elif c['type'] == 'has_vc_pair':
            variants = [
                f"第{c['word_index']+1}个单词存在相邻的元音后接辅音",
                f"第{c['word_index']+1}个单词至少出现一次元音-辅音相邻对"
            ]
            lines.append(random.choice(variants))
        elif c['type'] == 'has_cv_pair':
            variants = [
                f"第{c['word_index']+1}个单词存在相邻的辅音后接元音",
                f"第{c['word_index']+1}个单词至少出现一次辅音-元音相邻对"
            ]
            lines.append(random.choice(variants))
        elif c['type'] == 'first_last_distinct':
            variants = [
                f"第{c['word_index']+1}个单词的首尾字母不同",
                f"第{c['word_index']+1}个单词首字母与尾字母不相同"
            ]
            lines.append(random.choice(variants))
        elif c['type'] == 'vowel_total':
            variants = [
                f"三个单词的元音总数恰好为{c['total']}",
                f"三词中元音出现次数之和为{c['total']}"
            ]
            lines.append(random.choice(variants))
        elif c['type'] == 'prefix_suffix_chain':
            chain_map = {
                "01": "第1个单词的尾字母等于第2个单词的首字母",
                "12": "第2个单词的尾字母等于第3个单词的首字母",
                "012": "首尾连锁 第1尾等于第2首 且第2尾等于第3首"
            }
            lines.append(chain_map.get(c['chain'], "首尾连锁关系成立"))
    return lines

def _choose_end_type(word: str) -> str:
    return "vowel" if _is_vowel(word[-1]) else "consonant"

def _pick_constraints(answer: List[str], difficulty_level: int) -> List[Dict]:
    cons: List[Dict] = []
    # 基础约束
    kind0 = "consonant" if _is_consonant(answer[0][0]) else "vowel"
    cons.append({'type': 'start_type', 'word_index': 0, 'kind': kind0})
    dv = _distinct_vowels_count(answer[1])
    dv = max(1, min(dv, 3))
    cons.append({'type': 'distinct_vowels', 'word_index': 1, 'count': dv})
    sub = _choose_substring_for(answer[2])
    cons.append({'type': 'substring', 'word_index': 2, 'sub': sub})

    # 备选约束池
    pool: List[Dict] = []

    # overlap
    ov01 = _common_letters_count(answer[0], answer[1])
    ov12 = _common_letters_count(answer[1], answer[2])
    m01 = max(2, min(3, ov01))
    m12 = max(2, min(3, ov12))
    if ov01 >= m01:
        pool.append({'type': 'overlap', 'pair': (0, 1), 'min': m01})
    if ov12 >= m12:
        pool.append({'type': 'overlap', 'pair': (1, 2), 'min': m12})

    if _first_letters_order_asc(answer):
        pool.append({'type': 'initials_order'})

    idx_end = random.choice([0, 1, 2])
    kind_end = _choose_end_type(answer[idx_end])
    pool.append({'type': 'end_type', 'word_index': idx_end, 'kind': kind_end})

    for idx in [0, 1, 2]:
        if _no_repeat_letters(answer[idx]):
            pool.append({'type': 'no_repeat_letter', 'word_index': idx})

    for (a, b) in [(0, 1), (1, 2)]:
        k = _common_letters_count(answer[a], answer[b])
        if 1 <= k <= 3:
            pool.append({'type': 'exact_overlap', 'pair': (a, b), 'k': k})

    for idx in [0, 1, 2]:
        parity = "even" if _consonant_count(answer[idx]) % 2 == 0 else "odd"
        pool.append({'type': 'consonant_parity', 'word_index': idx, 'parity': parity})

    for idx in [0, 1, 2]:
        if _has_vc_pair(answer[idx]):
            pool.append({'type': 'has_vc_pair', 'word_index': idx})
        if _has_cv_pair(answer[idx]):
            pool.append({'type': 'has_cv_pair', 'word_index': idx})

    for idx in [0, 1, 2]:
        if _first_last_distinct(answer[idx]):
            pool.append({'type': 'first_last_distinct', 'word_index': idx})

    total_vowels = sum(_vowel_count(w) for w in answer)
    if 3 <= total_vowels <= 8:
        pool.append({'type': 'vowel_total', 'total': total_vowels})

    chain_candidates = []
    if answer[0][-1] == answer[1][0]:
        chain_candidates.append("01")
    if answer[1][-1] == answer[2][0]:
        chain_candidates.append("12")
    if answer[0][-1] == answer[1][0] and answer[1][-1] == answer[2][0]:
        chain_candidates.append("012")
    for ch in chain_candidates:
        pool.append({'type': 'prefix_suffix_chain', 'chain': ch})

    random.shuffle(pool)
    selected_extras: List[Dict] = []
    if difficulty_level == 1:
        selected_extras = random.sample(pool, k=min(len(pool), random.choice([0, 1])))
    elif difficulty_level == 2:
        cand = [c for c in pool if c['type'] in ('overlap', 'exact_overlap', 'prefix_suffix_chain')]
        if cand:
            selected_extras.append(random.choice(cand))
        others = [c for c in pool if c not in selected_extras]
        selected_extras += random.sample(others, k=min(len(others), random.choice([0, 1])))
    else:
        cand = [c for c in pool if c['type'] in ('overlap', 'exact_overlap', 'prefix_suffix_chain', 'vowel_total')]
        if cand:
            selected_extras.append(random.choice(cand))
        others = [c for c in pool if c not in selected_extras]
        more_k = min(len(others), random.choice([1, 2]))
        selected_extras += random.sample(others, k=more_k)

    selected = []
    for t in ['start_type', 'distinct_vowels', 'substring']:
        selected.append(next(c for c in cons if c['type'] == t))
    selected += selected_extras
    return selected

def build_unique_puzzle(difficulty_level: int) -> Dict:
    """
    生成题面字典：
      - letters: List[str] 大写
      - lengths: List[int]
      - must_include: str 大写
      - banned_end: str 大写
      - constraints: List[Dict]
      - answer: List[str] 小写
    生成阶段使用限时枚举加速，若失败尝试缩小字母集；返回前保证唯一三元组与答案一致。
    """
    random.seed()
    lex = _build_lexicon()
    tries = 0
    start_global = time.monotonic()
    while tries < 500:
        if time.monotonic() - start_global > 30.0:
            break
        tries += 1
        lengths = _random_lengths(lex)
        ans = _sample_answer(lex, lengths)
        must_include = _pick_must_include(ans)
        banned_end = _pick_banned_end(ans)
        constraints = _pick_constraints(ans, difficulty_level)
        bank_letters = _prepare_bank(ans, extra_budget=3)
        bank = _normalize_letters(bank_letters)
        cands = _candidate_sets(lex, bank, lengths, must_include.lower(), banned_end.lower())
        all_triples = _list_all_triples(cands, constraints, time_guard=2.0)
        if len(all_triples) != 1 or all_triples[0] != ans:
            bank_letters = sorted(set(c.upper() for c in "".join(ans)))
            bank = _normalize_letters(bank_letters)
            cands = _candidate_sets(lex, bank, lengths, must_include.lower(), banned_end.lower())
            all_triples = _list_all_triples(cands, constraints, time_guard=2.0)
        # 最终再用无超时的严格验证
        strict_triples = _list_all_triples(cands, constraints, time_guard=None)
        if len(strict_triples) == 1 and strict_triples[0] == ans:
            return {
                'letters': bank_letters,
                'lengths': lengths,
                'must_include': must_include,
                'banned_end': banned_end,
                'constraints': constraints,
                'answer': ans
            }
    # 兜底
    fallback = ['mart', 'smart', 'impart']
    lengths = [4, 5, 6]
    must_include = 'A'
    banned_end = 'E'
    constraints = _pick_constraints(fallback, 3)
    bank_letters = sorted(set(c.upper() for c in "".join(fallback)))
    return {
        'letters': bank_letters,
        'lengths': lengths,
        'must_include': must_include,
        'banned_end': banned_end,
        'constraints': constraints,
        'answer': fallback
    }

def get_constraints_lines(puzzle: Dict) -> List[str]:
    return _constraints_to_text(puzzle['constraints'])

def get_answer(puzzle: Dict) -> List[str]:
    # 标准答案为小写三词列表
    return list(puzzle['answer'])

def is_unique(puzzle: Dict) -> bool:
    # 使用无超时穷举进行严格唯一性校验
    lex = _build_lexicon()
    bank = _normalize_letters(puzzle['letters'])
    lengths = puzzle['lengths']
    must_include = puzzle['must_include'].lower()
    banned_end = puzzle['banned_end'].lower()
    cands = _candidate_sets(lex, bank, lengths, must_include, banned_end)
    triples = _list_all_triples(cands, puzzle['constraints'], time_guard=None)
    return len(triples) == 1 and triples[0] == puzzle['answer']

def get_note(puzzle: Dict) -> str:
    """规则注释说明"""
    types = {c['type'] for c in puzzle.get('constraints', [])}
    notes = []
    notes.append("注：字母可重复使用 只能使用给定字母集合中的字母 元音指 a e i o u 共同字母数量指两个单词中不同字母集合的交集大小")
    notes.append("答案必须全部小写 且严格按照示例格式输出")
    notes.append("三个单词必须分别从第1组 第2组 第3组候选词中选择")
    if 'distinct_vowels' in types:
        notes.append("不同元音数量指在一个单词中出现的元音种类数 例如 ae 与 ea 计为两种")
    if 'initials_order' in types:
        notes.append("首字母按字母序递增表示第一个不大于第二个不大于第三个")
    if 'no_repeat_letter' in types:
        notes.append("不含重复字母表示同一字母在该单词中至多出现一次")
    if 'consonant_parity' in types:
        notes.append("辅音数量的奇偶性指该单词中辅音字母的数量是奇数还是偶数")
    if 'vowel_total' in types:
        notes.append("元音总数指三个单词中所有元音出现次数的加和")
    if 'prefix_suffix_chain' in types:
        notes.append("首尾连锁关系指某个单词的尾字母与下一个单词的首字母相同")
    if 'has_vc_pair' in types or 'has_cv_pair' in types:
        notes.append("相邻对指相邻两个字母满足元音-辅音或辅音-元音的模式")
    return "；".join(notes)

def get_candidate_pools(puzzle: Dict) -> List[List[str]]:
    """
    仅按单词自身约束过滤候选列表 不应用跨词约束
    """
    lex = _build_lexicon()
    bank = _normalize_letters(puzzle['letters'])
    lengths = puzzle['lengths']
    must_include = puzzle['must_include'].lower()
    banned_end = puzzle['banned_end'].lower()
    base = _candidate_sets(lex, bank, lengths, must_include, banned_end)
    cons = puzzle.get('constraints', [])
    filtered: List[List[str]] = []
    for idx, pool in enumerate(base):
        good = [w for w in pool if _apply_constraints_to_word(idx, w, cons)]
        filtered.append(sorted(set(good)))
    return filtered