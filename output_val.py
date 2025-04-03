from z3 import *
from random import randint, uniform, sample
from itertools import product
from utils import *
import re
_solver = Solver()
INDEX_PATTERN = re.compile(r'^__(\d+)__$')
config = {'p_num': 4, 'speeches_s': {'pool': [[['__2__'], ['__1__'], ['__0__']], [['__3__'], ['__1__'], ['__0__']], [['__0__'], ['__0__'], ['__0__']], [['__0__'], ['__1__'], ['__0__']]]}}
p_num = config["p_num"]


names = generate_letters(p_num)
name_desc = '、'.join(names)


names_s = []
for _names in names:
	_sym = Bool(_names)
	names_s.append(_sym)
	store_sym_config(_sym, {"p": {"names": _names}, "desc": f"{_names}打破了花瓶"})



_domain = p_num
_pool_indices = config["speeches_s"]["pool"]
_pool_sources = [names_s, [True, False], ['eq']]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
speeches_s = []
_desc = []
for _index, _sym in enumerate(_pool_vals):
    _sym = [item[0] for item in _sym]
    set_local_context(locals())
    _s, _d = generate_events({'operand_l': _sym[0], 'operand_r': _sym[1], 'operator': _sym[2], 'desc': '{names[_index]}说："{get_p(_sym[0], "names")}{"打碎了" if _sym[1] else "没有打碎"}花瓶"'})
    speeches_s.append(_s)
    _desc.append(_d)
store_sym_config(speeches_s, {"desc": _desc})
for _index, _sym in enumerate(speeches_s):
    store_sym_config(_sym, {"desc": _desc[_index]})


_base_conditions = []
extra1 = f"你们{p_num}个人中有1个人打碎了花瓶"
_base_conditions.append(gen_event_count_condition(names_s, 'equal', 1))
_solver.add(gen_event_count_condition(names_s, 'equal', 1))
extra2 = f"妈妈知道，打破花瓶那个孩子一定在撒谎"
_base_conditions.append([Implies(names_s[i], Not(speeches_s[i])) for i in range(p_num)])
_solver.add([Implies(names_s[i], Not(speeches_s[i])) for i in range(p_num)])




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

query = ''
q1 = f"请问，他们中到底谁打碎了花瓶？" + '\n'

query += q1
_ans = get_p(get_TF_events_for_each_solution(names_s, _solutions, True), 'names')
assert(len(_ans) == 1)
_ans = _ans[0]
print(f"{','.join(_ans)}")


problem = f"""在家里有{name_desc}四个孩子，其中有个孩子把花瓶打碎了，妈妈回来后问怎么回事：{'，'.join(get_desc(speeches_s))}。{extra2}, {extra1}。{query}
"""
print(problem)