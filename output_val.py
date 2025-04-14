from z3 import *
from random import randint, uniform, sample
from itertools import product
from utils import *
from collections.abc import Iterable
import re
_solver = Solver()
INDEX_PATTERN = re.compile(r'^__(\d+)__$')
config = {'p_num': 6, 'max_height': 6, 'e1': {'domain': 4, 'pool': [[['__3__', '__4__']], [['__0__', '__3__']], [['__3__', '__1__']], [['__0__', '__1__']]]}, 'e2': {'domain': 1, 'pool': [[['__2__']]]}, 'q1': [((0, 4),), ((0, 3),), ((1, 3),), ((1, 2),)]}
p_num = config["p_num"]
max_height = config["max_height"]


names = generate_letters(p_num)


height_s = CustomSym("height_s", {"names": names}, None, "int", "None")




_base_conditions = []
height_domain = f"None"
_base_conditions.append(And([And(height_s[p] >= 0, height_s[p] <= max_height) for p in names]))
height_distinct = f"None"
_base_conditions.append(gen_event_count_condition(height_s, 'distinct'))


_extra_conditions = []
_num = config["e1"]["domain"]
_pool_indices = config["e1"]["pool"]
_pool_sources = [names]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
e1 = CustomCond(domain=_num, data=_pool_vals)
for _index, _sym in enumerate(_pool_vals):

    
    _ind = _pool_indices[_index]
    
    _extra_conditions.append([height_s[_sym[0][0]] < height_s[_sym[0][1]]])
    e1.desc += f"{_sym[0][0]}的身高不如{_sym[0][1]}；"
_num = config["e2"]["domain"]
_pool_indices = config["e2"]["pool"]
_pool_sources = [names]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
e2 = CustomCond(domain=_num, data=_pool_vals)
for _index, _sym in enumerate(_pool_vals):

    _sym = [item[0] for item in _sym]
    _ind = [item[0] for item in _pool_indices[_index]]
    _ind = [int(m.group(1)) if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in _ind]
    _extra_conditions.append([height_s[_sym[0]] == max_height])
    e2.desc += f"全队最高的是{_sym[0]}；"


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
q1 = CustomCond(desc=f"除了以下哪项外，其余各项都能从上述信息推出？" + '\n')

_init = [names]
_amount = [2]
_satisfied_configs, _unsatisfied_configs, _satisfied, _unsatisfied = find_required_event_groups(_init, _solutions, "get_value(_model, height_s[_opt[0][0]]) < get_value(_model, height_s[_opt[0][1]])", cond = "all", event_num = _amount, init_cond = None, env = globals())

_config_opts = config["q1"]

res = ""
for _index, _opt in enumerate(_config_opts):
	if _opt in _unsatisfied_configs:
		res += chr(_index + 65)
print(res)
_opts = [list(list(_init[i][idx] for idx in _source) for i, _source in enumerate(_opt)) for _opt in _config_opts]
for _index, _opt in enumerate(_opts):
	q1.desc += chr(_index + 65) + '. ' + f"{_opt[0][0]}的身高不如{_opt[0][1]}。" + '\n'
query += "1. " + q1.desc


problem = f"""在校篮球队中，{e1} {e2} {q1}"""
print(problem)