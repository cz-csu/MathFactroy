from z3 import *
from random import randint, uniform, sample
from itertools import product
from utils import *
from collections.abc import Iterable
import re
_solver = Solver()
INDEX_PATTERN = re.compile(r'^__(\d+)__$')
config = {'p_num': 5, 'correct_num': 4, 'speeches_s': {'pool_domain': [1, 1, 1, 1, 1], 'pool': [[[['__2__']]], [[['__4__']]], [[['__4__', '__1__']]], [[['__4__']]], [[['__4__', '__0__']]]]}, 'e2': {'domain': 1, 'pool': [[['__0__']]]}, 'q1': [((3,),), ((4,),), ((0,),), ((2,),)]}
p_num = config["p_num"]
correct_num = config["correct_num"]


names = generate_letters(p_num)
name_desc = '、'.join(names)


hunt_s = CustomSym("hunt_s", {"names": names}, None, "Bool", "None")



_pool_domain = config["speeches_s"]["pool_domain"]
_index = 0
speeches_s = []
_desc = []

# Generate Symbols for Template #0
_domain = _pool_domain[0]
_pool_indices = config["speeches_s"]["pool"][0]
_pool_sources = [names]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
for _sym in _pool_vals:
    _sym = [item[0] for item in _sym]
    set_local_context(locals())
    _s = Or(hunt_s[names[_index]], hunt_s[_sym[0]])
    _d = f"""{names[_index]}说："或者是我射中的，或者是{_sym[0]}射中的。"""""
    speeches_s.append(_s)
    _desc.append(_d)
    _index += 1
    store_sym_config(_s, {"desc": _d})

# Generate Symbols for Template #1
_domain = _pool_domain[1]
_pool_indices = config["speeches_s"]["pool"][1]
_pool_sources = [names]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
for _sym in _pool_vals:
    _sym = [item[0] for item in _sym]
    set_local_context(locals())
    _s = Not(hunt_s[_sym[0]])
    _d = f"""{names[_index]}说："不是{_sym[0]}射中的。"""""
    speeches_s.append(_s)
    _desc.append(_d)
    _index += 1
    store_sym_config(_s, {"desc": _d})

# Generate Symbols for Template #2
_domain = _pool_domain[2]
_pool_indices = config["speeches_s"]["pool"][2]
_pool_sources = [names]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
for _sym in _pool_vals:
    
    set_local_context(locals())
    _s = Implies(Not(hunt_s[_sym[0][0]]), hunt_s[_sym[0][1]])
    _d = f"""{names[_index]}说："如果不是{_sym[0][0]}射中的，那么一定是{_sym[0][1]}射中的。"""""
    speeches_s.append(_s)
    _desc.append(_d)
    _index += 1
    store_sym_config(_s, {"desc": _d})

# Generate Symbols for Template #3
_domain = _pool_domain[3]
_pool_indices = config["speeches_s"]["pool"][3]
_pool_sources = [names]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
for _sym in _pool_vals:
    _sym = [item[0] for item in _sym]
    set_local_context(locals())
    _s = And(Not(hunt_s[names[_index]]), Not(hunt_s[_sym[0]]))
    _d = f"""{names[_index]}说："既不是我射中的，也不是{_sym[0]}射中的。"""""
    speeches_s.append(_s)
    _desc.append(_d)
    _index += 1
    store_sym_config(_s, {"desc": _d})

# Generate Symbols for Template #4
_domain = _pool_domain[4]
_pool_indices = config["speeches_s"]["pool"][4]
_pool_sources = [names]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
for _sym in _pool_vals:
    
    set_local_context(locals())
    _s = And(Not(hunt_s[_sym[0][0]]), Not(hunt_s[_sym[0][1]]))
    _d = f"""{names[_index]}说："既不是{_sym[0][0]}射中的，也不是{_sym[0][1]}射中的。"""""
    speeches_s.append(_s)
    _desc.append(_d)
    _index += 1
    store_sym_config(_s, {"desc": _d})

store_sym_config(speeches_s, {"desc": _desc})
_base_conditions = []
e1 = f"None"
_base_conditions.append(gen_event_count_condition(hunt_s, 'equal', 1))


_extra_conditions = []
_num = config["e2"]["domain"]
_pool_indices = config["e2"]["pool"]
_pool_sources = [range(1, p_num)]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
e2 = CustomCond(domain=_num, data=_pool_vals)
for _index, _sym in enumerate(_pool_vals):

    _sym = [item[0] for item in _sym]
    _ind = [item[0] for item in _pool_indices[_index]]
    _ind = [int(m.group(1)) if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in _ind]
    _extra_conditions.append(gen_event_count_condition(speeches_s, 'equal', _sym[0]))
    e2.desc += f"国王让人把射中鹿的箭拿来，看了看，说：“你们{p_num}位将军的猜测，只有{_sym[0]}个人的话是真的。”"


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
query = ''
q1 = CustomCond(desc=f"请根据国王的话，判定以下哪项是真的？" + '\n')

_init = [hunt_s]
_amount = [1]
_satisfied_configs, _unsatisfied_configs, _satisfied, _unsatisfied = find_required_event_groups(_init, _solutions, "get_value(_model, _opt[0][0])", cond = "all", event_num = _amount, init_cond = None, env = globals())

_config_opts = config["q1"]

res = ""
for _index, _opt in enumerate(_config_opts):
	if _opt in _satisfied_configs:
		res += chr(_index + 65)
print(res)
_opts = [list(list(_init[i][idx] for idx in _source) for i, _source in enumerate(_opt)) for _opt in _config_opts]
for _index, _opt in enumerate(_opts):
	q1.desc += chr(_index + 65) + '. ' + f"{get_p(_opt[0][0], 'names')}射中此鹿。" + '\n'
query += "1. " + q1.desc


problem = f"""古代一位国王和他的{name_desc}五位将军一同出外打猎，各人的箭上都刻有自己的姓氏。打猎中， 一只鹿中箭倒下，但不知是何人所射。{'，'.join(get_desc(speeches_s))} {e2} {query}
"""
print(problem)