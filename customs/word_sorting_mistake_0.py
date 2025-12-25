import random
import re
import string

# ==========================================
# 1. 真实的高级词汇库 (提供“质感”和“长度”)
# ==========================================
REAL_COMPLEX_WORDS = [
    "absquatulate", "anachronism", "boulevard", "cacophony", "chrysanthemum",
    "defenestration", "ephemeral", "flabbergasted", "gobbledygook", "hippopotamus",
    "iconoclast", "juxtaposition", "kaleidoscope", "lackadaisical", "magnanimous",
    "nonsequitur", "obfuscation", "pandemonium", "quizzical", "rambunctious",
    "schadenfreude", "tintinnabulation", "ubiquitous", "ventriloquist", "wunderkind",
    "xenophobia", "ylang-ylang", "zeitgeist", "algorithm", "bioluminescence",
    "cryptography", "dodecahedron", "etymology", "photosynthesis", "quantum",
    "thermodynamics", "vertebrate", "xylophone", "yachtsmanship", "zoology",
    "ambidextrous", "circumlocution", "idiosyncrasy", "onomatopoeia", "superfluous",
    "acquiesce", "bourgeoisie", "connoisseur", "demagogue", "epiphany"
]

# ==========================================
# 2. 扩充的构词组件 (提供“无限数量”)
# ==========================================
PREFIXES = [
    "ad", "anti", "astro", "auto", "bi", "bio", "circum", "con", "contra", "cyber",
    "de", "dis", "dys", "endo", "epi", "exo", "extra", "fore", "geo", "hemi",
    "hetero", "homo", "hyper", "hypo", "in", "infra", "inter", "intra", "iso",
    "kilo", "macro", "mal", "meta", "micro", "mid", "mis", "mono", "multi",
    "neo", "non", "omni", "out", "over", "pan", "para", "per", "peri", "poly",
    "post", "pre", "pro", "proto", "pseudo", "quadri", "quasi", "re", "retro",
    "semi", "sub", "super", "supra", "syn", "tele", "trans", "tri", "ultra", "un", "uni"
]

# 包含了更多稀有字母 (z, x, q, v) 和复杂拼写的词根
ROOTS = [
    "anthrop", "arch", "aud", "bell", "brev", "capit", "cede", "cent", "chron",
    "cide", "clam", "clud", "cogn", "cord", "corp", "cred", "cur", "cycl",
    "dem", "dict", "doc", "duc", "dur", "equ", "fac", "fer", "fid", "fin",
    "flect", "flu", "form", "fort", "fract", "fus", "gen", "grad", "gram",
    "graph", "grav", "greg", "gress", "hab", "hydr", "ject", "jud", "junct",
    "jur", "lab", "later", "leg", "lig", "loc", "log", "luc", "lum", "lun",
    "magn", "mal", "man", "mand", "mar", "mater", "mech", "mem", "ment",
    "meter", "migr", "min", "mit", "mob", "mon", "morph", "mort", "mot",
    "mut", "narr", "nat", "nav", "neg", "nom", "not", "noun", "nov", "numer",
    "onym", "oper", "opt", "ord", "orig", "orth", "pale", "pan", "pater",
    "path", "ped", "pel", "pend", "pens", "phil", "phon", "photo", "phys",
    "plex", "plic", "plur", "pod", "poli", "pon", "pop", "port", "pos",
    "pot", "prim", "princ", "priv", "prob", "psych", "punct", "put", "pyr",
    "quad", "quer", "quest", "quir", "quis", "rad", "ram", "rect", "reg",
    "rid", "rog", "rupt", "sanct", "scend", "sci", "scop", "scrib", "script",
    "sect", "sed", "sens", "sent", "sequ", "serv", "sign", "simil", "sist",
    "soci", "sol", "solv", "son", "soph", "spec", "spect", "spir", "spond",
    "stat", "strict", "struct", "sum", "tact", "tang", "tech", "temp", "ten",
    "tend", "tens", "term", "terr", "test", "text", "the", "therm", "tort",
    "tract", "trib", "trud", "urb", "vac", "vad", "val", "var", "ven", "ver",
    "vers", "vert", "vest", "via", "vic", "vid", "vict", "vin", "vis", "viv",
    "voc", "vol", "volv", "vor", "xen", "xyl", "zo", "zym"
]

SUFFIXES = [
    "ability", "able", "ac", "acean", "aceous", "ad", "ade", "age", "aholic",
    "al", "algia", "an", "ance", "ant", "ar", "ard", "arian", "arium", "ary",
    "ate", "ation", "ative", "cide", "cracy", "crat", "cule", "cy", "cycle",
    "dom", "dox", "ed", "ee", "eer", "emia", "en", "ence", "ency", "ent", "er",
    "ern", "escence", "ese", "esque", "ess", "est", "etic", "ette", "ful",
    "fy", "gam", "gamy", "gon", "gonic", "hood", "ial", "ian", "iasis", "iatry",
    "ible", "ic", "ice", "icle", "ics", "id", "ide", "ile", "ine", "ing", "ion",
    "ior", "ious", "iq", "ique", "is", "ise", "ish", "isk", "ism", "ist", "ite",
    "itis", "ity", "ium", "ive", "ize", "less", "let", "like", "ling", "log",
    "logy", "ly", "ment", "ness", "oid", "ology", "oma", "onym", "opia", "opsy",
    "or", "ory", "osis", "ous", "path", "pathy", "phile", "phobia", "phone",
    "phyte", "plegia", "plegic", "pnea", "s", "scopy", "scope", "ship", "sion",
    "some", "sophy", "th", "tion", "tome", "tomy", "tude", "ty", "ular", "uous",
    "ure", "ward", "ware", "wise", "y", "zure"
]

# ==========================================
# 3. 核心生成逻辑
# ==========================================

def lex_key(s: str):
    return s.lower()

def _mutate_case(w: str, ratio: float = 0.3):
    """大小写混合，增加随机性"""
    chars = list(w)
    if random.random() < 0.6: # 提高首字母大写的概率，看起来更像专有名词
        chars[0] = chars[0].upper()
    for i in range(len(chars)):
        if random.random() < ratio and chars[i].isalpha():
            chars[i] = chars[i].upper()
    return ''.join(chars)

def _introduce_typo(w: str):
    """引入形近字、易错字干扰"""
    if len(w) < 4: return w
    chars = list(w)
    idx = random.randint(1, len(w) - 2)
    char = chars[idx].lower()
    
    # 扩展的混淆表
    typo_map = {
        'a': ['e', 'o', '4', '@'], 'b': ['d', '8', '6'], 'c': ['k', 's', '('],
        'e': ['3', 'a'], 'g': ['q', '9'], 'i': ['1', 'l', '!'], 'l': ['1', 'i'],
        'o': ['0', 'a', 'e'], 's': ['5', 'z', '$'], 't': ['+', '7'], 'z': ['2', 's'],
        'm': ['rn', 'nn'], 'w': ['vv'], 'ph': ['f'], 'qu': ['kw'], 'x': ['ks']
    }
    
    if char in typo_map:
        rep = random.choice(typo_map[char])
    else:
        rep = random.choice(string.ascii_letters) # 随机字母
        
    # 保持原有大小写倾向，但如果是符号则无视
    if rep.isalpha() and chars[idx].isupper():
        rep = rep.upper()
    
    chars[idx] = rep
    return ''.join(chars)

def _generate_procedural_word():
    """结构化生成：前缀+词根+后缀"""
    r = random.random()
    if r < 0.2:
        # 双词根合成 (e.g., bio-graphy)
        return random.choice(ROOTS) + random.choice(ROOTS) + random.choice(SUFFIXES)
    elif r < 0.5:
        # 标准结构
        return random.choice(PREFIXES) + random.choice(ROOTS) + random.choice(SUFFIXES)
    elif r < 0.8:
        # 简单结构
        return random.choice(ROOTS) + random.choice(SUFFIXES)
    else:
        # 复杂结构
        return random.choice(PREFIXES) + random.choice(PREFIXES) + random.choice(ROOTS)

def make_words(n: int, seed: int):
    random.seed(seed)
    words = set()
    attempts = 0
    
    # 策略：混合 40% 真实难词 + 60% 程序生成词
    # 这样既有真实感，又有无限的变化
    
    while len(words) < n and attempts < n * 50:
        attempts += 1
        
        # 决定词源
        roll = random.random()
        if roll < 0.4:
            base = random.choice(REAL_COMPLEX_WORDS)
        else:
            base = _generate_procedural_word()
            
        # 决定是否变异 (拼写错误/干扰) - 30% 概率
        if random.random() < 0.3:
            base = _introduce_typo(base)
            
        # 决定大小写混乱程度
        final_word = _mutate_case(base, ratio=0.2)
        
        words.add(final_word)
        
    return list(words)


# ==========================================
# 4. 推理过程生成 (逻辑保持不变)
# ==========================================
def make_thoughts(words, error_type: str, err_step: int, seed: int):
    random.seed(seed + 7)
    arr = list(words)
    thoughts = []
    sorted_list = [arr[0]] 
    
    # 生成一个非常明显的错误词
    illegal_word = "ERROR_" + "".join(random.choices(string.ascii_uppercase, k=5))

    for k in range(1, len(arr)):
        to_insert = arr[k]
        before = list(sorted_list)
        pos = 0
        while pos < len(sorted_list) and lex_key(sorted_list[pos]) <= lex_key(to_insert):
            pos += 1
        
        planned_pos = pos
        result = sorted_list[:pos] + [to_insert] + sorted_list[pos:]

        # 错误注入逻辑
        if err_step == k and error_type != 'none':
            if error_type == 'not_in_list':
                result = sorted_list[:pos] + [illegal_word] + sorted_list[pos:] # 插入非法词
                planned_pos = pos
            elif error_type == 'misorder':
                new_pos = pos - 1 if pos > 0 else pos + 1
                planned_pos = new_pos
                result = sorted_list[:new_pos] + [to_insert] + sorted_list[new_pos:]
            elif error_type == 'omission':
                result = list(sorted_list)
            elif error_type == 'duplicate':
                result = sorted_list[:pos] + [to_insert, to_insert] + sorted_list[pos:]
            elif error_type == 'case_misunderstanding':
                # ASCII 比较错误
                pos_wrong = 0
                while pos_wrong < len(sorted_list) and sorted_list[pos_wrong] <= to_insert:
                    pos_wrong += 1
                planned_pos = pos_wrong
                result = sorted_list[:pos_wrong] + [to_insert] + sorted_list[pos_wrong:]

        sorted_list = list(result)
        line = f"思考 {k}: 已排序=[{','.join(before)}]; 待插入={to_insert}; 计划位置={planned_pos}; 结果=[{','.join(result)}]"
        thoughts.append(line)

    return thoughts

# ==========================================
# 5. 校验器 (逻辑保持不变)
# ==========================================
def parse_step(line: str):
    m_k = re.search(r"思考\s+(\d+)\s*:", line)
    k = int(m_k.group(1)) if m_k else -1
    
    # 增强正则，防止单词中包含符号导致解析失败
    m_before = re.search(r"已排序=\[(.*?)\];", line)
    before_list = m_before.group(1).split(",") if m_before and m_before.group(1) else []
    
    m_ins = re.search(r"待插入=([^;]+);", line)
    to_insert = m_ins.group(1).strip() if m_ins else ""
    
    m_pos = re.search(r"计划位置=(\d+);", line)
    planned_pos = int(m_pos.group(1)) if m_pos else -1
    
    m_res = re.search(r"结果=\[(.*?)\]$", line)
    result_list = m_res.group(1).split(",") if m_res and m_res.group(1) else []
    
    return k, before_list, to_insert, planned_pos, result_list

def check_first_error(words, thoughts):
    word_set = set(w for w in words)
    sorted_ref = [words[0]]

    for line in thoughts:
        k, before, to_insert, planned_pos, result = parse_step(line)
        
        # 必须过滤空字符串（split产生的）
        before = [x for x in before if x]
        result = [x for x in result if x]

        if before != sorted_ref: return k if k != -1 else "No"
        
        for x in result:
            if x not in word_set and "ERROR" not in x: # 允许注入的非法词作为特例检测
                return k if k != -1 else "No"
        
        # 模拟正确步骤
        if 0 <= k < len(words):
            expected = words[k]
        else:
            expected = to_insert
            
        pos = 0
        while pos < len(sorted_ref) and lex_key(sorted_ref[pos]) <= lex_key(expected):
            pos += 1
        correct = sorted_ref[:pos] + [expected] + sorted_ref[pos:]
        
        # 比较
        if len(result) != len(correct): return k # 长度不对(漏/多)
        if sorted(result, key=lex_key) != sorted(correct, key=lex_key): return k # 集合不对
        if result != correct: return k # 顺序不对
        
        sorted_ref = list(result)
        
    return "No"

# ==========================================
# 主运行
# ==========================================
if __name__ == "__main__":
    SEED = 999
    # 生成 10 个词，查看丰富度
    words = make_words(n=10, seed=SEED)
    print("【生成的单词列表 (混合了真实词、合成词、变异)】:")
    print(words)
    print("-" * 50)
    
    # 生成一道包含“遗漏”错误的题
    thoughts = make_thoughts(words, error_type='omission', err_step=4, seed=SEED)
    
    for t in thoughts:
        print(t)
        
    print("-" * 50)
    err = check_first_error(words, thoughts)
    print(f"检测到的错误步骤: {err}")