from z3 import *
from random import randint, uniform, sample
from itertools import product
from utils import *
import re
_solver = Solver()
INDEX_PATTERN = re.compile(r'^__(\d+)__$')
config = {'p_num': 9, 'sub_num': 4, 'extra1': {'domain': 1, 'pool': [['__1__', '__8__']]}, 'extra2': {'domain': 1, 'pool': [['__8__', '__6__']]}, 'q1': [(0, 3, 4, 5), (2, 3, 5, 6), (1, 2, 6, 7), (1, 5, 6, 7), (1, 3, 5, 7)], 'q2': [(1, 8), (3, 8), (0, 3), (4, 7)], 'q3': [(2, 6), (5, 8), (4, 7), (1, 6), (7, 8)]}
p_num = config["p_num"]
sub_num = config["sub_num"]


names = generate_letters(p_num)
name_desc = '、'.join(names)


events = []
for _names in names:
	_sym = Bool(_names)
	events.append(_sym)
	store_sym_config(_sym, {"p": {"names": _names}, "desc": f"{_names}被选派参加了"})




_base_conditions = []
base = f"将选派{sub_num}个人参加毕业典礼"
_base_conditions.append(gen_event_count_condition(events, 'equal', sub_num))
_solver.add(gen_event_count_condition(events, 'equal', sub_num))


_num = config["extra1"]["domain"]
extra1 = ''
_pool_indices = config["extra1"]["pool"]
_pool_sources = [events, events]
_pool_vals = [[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for src, idx in zip(_pool_sources, item) ] for item in _pool_indices ]
for _sym in _pool_vals:
	_solver.add(gen_event_count_condition(_sym, 'equal', 1))
	extra1 += f"{get_p(_sym[0], 'names')}和{get_p(_sym[1], 'names')}至少选派一个，但不能都选派。"
_num = config["extra2"]["domain"]
extra2 = ''
_pool_indices = config["extra2"]["pool"]
_pool_sources = [events, events]
_pool_vals = [[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for src, idx in zip(_pool_sources, item) ] for item in _pool_indices ]
for _sym in _pool_vals:
	_solver.add(Implies(_sym[1], _sym[0]))
	extra2 += f"除非选派{get_p(_sym[0], 'names')}，否则不能选派{get_p(_sym[1], 'names')}。"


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


_satisfied_configs, _unsatisfied_configs, _satisfied, _unsatisfied = find_required_event_groups(events, _solutions, fact = 'equal', cond = 'any', event_num = sub_num, true_num = sub_num)

_config_opts = config["q1"]
res = ""
for _index, _opt in enumerate(_config_opts):
	if _opt in _satisfied_configs:
		res += chr(_index + 65)
print(res)

_satisfied_configs, _unsatisfied_configs, _satisfied, _unsatisfied = find_required_event_groups(events, _solutions, fact = 'least', cond = 'all', event_num = 2, true_num = 1)

_config_opts = config["q2"]
res = ""
for _index, _opt in enumerate(_config_opts):
	if _opt in _satisfied_configs:
		res += chr(_index + 65)
print(res)

_satisfied_configs, _unsatisfied_configs, _satisfied, _unsatisfied = find_required_event_groups(events, _solutions, fact = 'most', cond = 'all', event_num = 2, true_num = 1)

_config_opts = config["q3"]
res = ""
for _index, _opt in enumerate(_config_opts):
	if _opt in _satisfied_configs:
		res += chr(_index + 65)
print(res)


