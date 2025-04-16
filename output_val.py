from z3 import *
from random import randint, uniform, sample
from itertools import product
from utils import *
from collections.abc import Iterable
import re
_solver = Solver()
INDEX_PATTERN = re.compile(r'^__(\d+)__$')
config = {'p_num': 6, 'speech_num': 6, 'speeches_s': {'pool': [[['__2__'], ['__1__'], ['__0__']], [['__2__'], ['__0__'], ['__0__']], [['__1__'], ['__0__'], ['__0__']], [['__5__'], ['__0__'], ['__0__']], [['__4__'], ['__0__'], ['__0__']], [['__1__'], ['__1__'], ['__0__']]]}, 'extra1': {'domain': 1, 'pool': [[['__2__']]]}, 'extra2': {'domain': 1, 'pool': [[['__0__']]]}}
p_num = config["p_num"]
speech_num = config["speech_num"]


names = generate_letters(p_num)
name_desc = '、'.join(names)


names_s = CustomSym("names_s", {"names": names}, None, "Bool", "{_names}做对了")



_domain = speech_num
_pool_indices = config["speeches_s"]["pool"]
_pool_sources = [names_s, [True, False], ['eq']]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
speeches_s = []
_desc = []
for _index, _sym in enumerate(_pool_vals):
    _sym = [item[0] for item in _sym]
    set_local_context(locals())
    _s = make_expr(_sym[2], _sym[0], _sym[1])
    _d = f"""有人说："{get_p(_sym[0], "names")}做{"对" if _sym[1] else "错"}了"；"""
    speeches_s.append(_s)
    _desc.append(_d)
store_sym_config(speeches_s, {"desc": _desc})
for _index, _sym in enumerate(speeches_s):
    store_sym_config(_sym, {"desc": _desc[_index]})


_base_conditions = []


_extra_conditions = []
_num = config["extra1"]["domain"]
_pool_indices = config["extra1"]["pool"]
_pool_sources = [range(p_num // 2 - 1, p_num // 2 + 2)]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
extra1 = CustomCond(domain=_num, data=_pool_vals)
for _index, _sym in enumerate(_pool_vals):

    _sym = [item[0] for item in _sym]
    _ind = [item[0] for item in _pool_indices[_index]]
    _ind = [int(m.group(1)) if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in _ind]
    _extra_conditions.append(gen_event_count_condition(names_s, 'equal', _sym[0]))
    extra1.desc += f"你们{p_num}个人中有{_sym[0]}个人做对了"
_num = config["extra2"]["domain"]
_pool_indices = config["extra2"]["pool"]
_pool_sources = [range(speech_num // 2 - 1, speech_num // 2 + 2)]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
extra2 = CustomCond(domain=_num, data=_pool_vals)
for _index, _sym in enumerate(_pool_vals):

    _sym = [item[0] for item in _sym]
    _ind = [item[0] for item in _pool_indices[_index]]
    _ind = [int(m.group(1)) if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in _ind]
    _extra_conditions.append(gen_event_count_condition(speeches_s, 'equal', _sym[0]))
    extra2.desc += f"有{_sym[0]}个人说对了"


for cond in _base_conditions:
    _solver.add(cond)
for cond in _extra_conditions:
    _solver.add(cond)
_solver_size = len(_solver.assertions())
_solutions = []
while _solver.check() == sat:
    model = _solver.model()  # 获取当前解
    _solutions.append(model)  # 保存解
    
    # 添加排除条件：排除当前解的所有变量赋值
    block = []
    for var in model:
        block.append(var() != model[var])  # 对每个变量添加反向约束
    _solver.add(Or(block))  # 要求至少有一个变量与当前解不同
assert(len(_solutions) > 0)
print(len(_solutions)) 
query = ''
ans = ''
q1 = CustomCond(desc=f"请问，他们中到底谁做对了？" + '\n')

query += q1.desc
_ans = get_p(get_TF_events_for_each_solution(names_s, _solutions, True), 'names')
assert(len(_ans) == 1)
_ans = _ans[0]
ans += f"{','.join(_ans)}"
print(ans)


problem = f"""{name_desc} {p_num}个人在一起做作业，有一道数学题比较难，当他们{p_num}个人都把自己的解法说出来以后，{'，'.join(get_desc(speeches_s))}。在一旁的老师看到他们的答案并听了她们的意见后说：“{extra1},{extra2}。”{query}
"""
print(problem)