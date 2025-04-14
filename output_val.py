from z3 import *
from random import randint, uniform, sample
from itertools import product
from utils import *
from collections.abc import Iterable
import re
_solver = Solver()
INDEX_PATTERN = re.compile(r'^__(\d+)__$')
config = {'flower_num': 4, 'max_selected_num': 6, 'added_flower_index': 3, 'e1': {'domain': 1, 'pool': [[['__0__', '__3__']]]}, 'e2': {'domain': 1, 'pool': [[['__0__', '__2__']]]}, 'e3': {'domain': 1, 'pool': [[['__1__', '__3__'], ['__1__']]]}, 'e4': {'domain': 1, 'pool': [[['__3__']]]}, 'q1': [((3, 3, 3, 6),), ((1, 1, 2, 4),), ((5, 5, 5, 5),), ((0, 0, 5, 5),)], 'q2': [((0, 1),), ((1, 3),), ((2, 3),), ((1, 2),)]}
flower_num = config["flower_num"]
max_selected_num = config["max_selected_num"]
added_flower_index = config["added_flower_index"]


flowers = generate_letters(flower_num)
flowers_desc = '、'.join(flowers)


flower_s = CustomSym("flower_s", {"flowers": flowers}, None, "int", "None")




_base_conditions = []
flower_domain = f"None"
_base_conditions.append(And([And(flower_s[p] >= 0, flower_s[p] <= max_selected_num) for p in flowers]))
select_two_distinct_types_at_least = f"None"
_base_conditions.append(Sum([If(flower_s[p] > 0, 1, 0) for p in flowers]) >= 2)
add_flower = f"None"
_base_conditions.append(flower_s[flowers[added_flower_index]] >= 1)


_extra_conditions = []
_num = config["e1"]["domain"]
_pool_indices = config["e1"]["pool"]
_pool_sources = [flowers]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
e1 = CustomCond(domain=_num, data=_pool_vals)
for _index, _sym in enumerate(_pool_vals):

    
    _ind = _pool_indices[_index]
    
    _extra_conditions.append([Implies(flower_s[_sym[0][0]] > 0, flower_s[_sym[0][1]] == 0)])
    e1.desc += f"如果有{_sym[0][0]}，则不能有{_sym[0][1]}；"
_num = config["e2"]["domain"]
_pool_indices = config["e2"]["pool"]
_pool_sources = [flowers]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
e2 = CustomCond(domain=_num, data=_pool_vals)
for _index, _sym in enumerate(_pool_vals):

    
    _ind = _pool_indices[_index]
    
    _extra_conditions.append([Implies(flower_s[_sym[0][0]] > 0, flower_s[_sym[0][1]] == flower_s[_sym[0][0]])])
    e2.desc += f"如果有{_sym[0][0]}，则必须有{_sym[0][1]}，并且{_sym[0][1]}的数量必须和{_sym[0][0]}一样多；"
_num = config["e3"]["domain"]
_pool_indices = config["e3"]["pool"]
_pool_sources = [flowers, range(2, 5)]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
e3 = CustomCond(domain=_num, data=_pool_vals)
for _index, _sym in enumerate(_pool_vals):

    
    _ind = _pool_indices[_index]
    
    _extra_conditions.append([Implies(flower_s[_sym[0][0]] > 0, flower_s[_sym[0][1]] == _sym[1][0] * flower_s[_sym[0][0]])])
    e3.desc += f"如果有{_sym[0][0]}，则必须有{_sym[0][1]}，并且{_sym[0][1]}的数量是{_sym[0][0]}的{_sym[1][0]}倍；"
_num = config["e4"]["domain"]
_pool_indices = config["e4"]["pool"]
_pool_sources = [flowers]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
e4 = CustomCond(domain=_num, data=_pool_vals)
for _index, _sym in enumerate(_pool_vals):

    _sym = [item[0] for item in _sym]
    _ind = [item[0] for item in _pool_indices[_index]]
    _ind = [int(m.group(1)) if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in _ind]
    _extra_conditions.append([Implies(flower_s[_sym[0]] > 0, flower_s[_sym[0]] > Sum([flower_s[p] for p in flowers if p != _sym[0]]))])
    e4.desc += f"如果有{_sym[0]}，则{_sym[0]}的数量必须大于所用到的其它花的数量的总和；"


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
q1 = CustomCond(desc=f"以下哪个配制，只须加上一枝{flowers[added_flower_index]}，就可成为一件合格的插花？" + '\n')

_init = [range(max_selected_num + 1)]
_amount = [flower_num]
_satisfied_configs, _unsatisfied_configs, _satisfied, _unsatisfied = find_required_event_groups(_init, _solutions, "all([get_value(_model, flower_s[flowers[i]]) == _opt[0][i] + (1 if i == added_flower_index else 0) for i in range(flower_num)])", cond = "any", event_num = _amount, init_cond = [True], env = globals())

_config_opts = config["q1"]

res = ""
for _index, _opt in enumerate(_config_opts):
	if _opt in _satisfied_configs:
		res += chr(_index + 65)
print(res)
_opts = [list(list(_init[i][idx] for idx in _source) for i, _source in enumerate(_opt)) for _opt in _config_opts]
for _index, _opt in enumerate(_opts):
	q1.desc += chr(_index + 65) + '. ' + f"{'，'.join([(str(_opt[0][i]) + '枝' + flowers[i]) for i in range(flower_num) if _opt[0][i] > 0])}" + '\n'
query += "1. " + q1.desc
q2 = CustomCond(desc=f"以下各项所列的两种花都可以搭配在一起组成一件合格的插花，除了：" + '\n')

_init = [flowers]
_amount = [2]
_satisfied_configs, _unsatisfied_configs, _satisfied, _unsatisfied = find_required_event_groups(_init, _solutions, "get_value(_model, flower_s[_opt[0][0]]) > 0 and get_value(_model, flower_s[_opt[0][1]]) > 0", cond = "any", event_num = _amount, init_cond = None, env = globals())

_config_opts = config["q2"]

res = ""
for _index, _opt in enumerate(_config_opts):
	if _opt in _unsatisfied_configs:
		res += chr(_index + 65)
print(res)
_opts = [list(list(_init[i][idx] for idx in _source) for i, _source in enumerate(_opt)) for _opt in _config_opts]
for _index, _opt in enumerate(_opts):
	q2.desc += chr(_index + 65) + '. ' + f"{_opt[0][0]}和{_opt[0][1]}" + '\n'
query += "2. " + q2.desc


problem = f"""一个花匠正在配制插花。可供配制的花共有{flowers_desc} {flower_num}个品种。一件合格的插花须有两种以上花组成，同时须满足以下条件：{e1} {e2} {e3} {e4}。{query}"""
print(problem)