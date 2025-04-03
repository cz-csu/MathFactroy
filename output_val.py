from z3 import *
from random import randint, uniform, sample
from itertools import product
from utils import *
import re
_solver = Solver()
INDEX_PATTERN = re.compile(r'^__(\d+)__$')
config = {'p_num': 8, 'sub_num': 5, 'extra1': {'domain': 1, 'pool': [[['__4__', '__0__']]]}, 'extra2': {'domain': 1, 'pool': [[['__2__', '__6__']]]}, 'q1': [((0, 4, 5, 6, 7),), ((0, 3, 4, 5, 7),), ((0, 2, 3, 5, 7),), ((0, 2, 3, 4, 6),), ((0, 2, 4, 5, 7),)], 'q2': [((1, 2),), ((1, 5),), ((1, 6),), ((3, 7),)], 'q3': [((3, 4),), ((0, 3),), ((5, 6),), ((0, 4),), ((2, 5),)]}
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
_pool_sources = [events]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
for _index, _sym in enumerate(_pool_vals):

    
    _solver.add(gen_event_count_condition(_sym[0], 'equal', 1))
    extra1 += f"{get_p(_sym[0][0], 'names')}和{get_p(_sym[0][1], 'names')}至少选派一个，但不能都选派。"
_num = config["extra2"]["domain"]
extra2 = ''
_pool_indices = config["extra2"]["pool"]
_pool_sources = [events]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
for _index, _sym in enumerate(_pool_vals):

    
    _solver.add(Implies(_sym[0][1], _sym[0][0]))
    extra2 += f"除非选派{get_p(_sym[0][0], 'names')}，否则不能选派{get_p(_sym[0][1], 'names')}。"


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
q1 = f"以下哪项可以是符合条件的人选？" + '\n'

_init = [events]
_amount = [sub_num]
_satisfied_configs, _unsatisfied_configs, _satisfied, _unsatisfied = find_required_event_groups(_init, _solutions, fact = 'equal', cond = 'any', event_num = _amount, true_num = sub_num)

_config_opts = config["q1"]
res = ""
for _index, _opt in enumerate(_config_opts):
	if _opt in _satisfied_configs:
		res += chr(_index + 65)
print(res)
_opts = [list(list(_init[i][idx] for idx in _source) for i, _source in enumerate(_opt)) for _opt in _config_opts]
for _index, _opt in enumerate(_opts):
	q1 += chr(_index + 65) + '. ' + f"{'、'.join(get_p(_opt[0], 'names'))}" + '\n'
query += "1. " + q1
q2 = f"被选派的人中一定包括：" + '\n'

_init = [events]
_amount = [2]
_satisfied_configs, _unsatisfied_configs, _satisfied, _unsatisfied = find_required_event_groups(_init, _solutions, fact = 'least', cond = 'all', event_num = _amount, true_num = 1)

_config_opts = config["q2"]
res = ""
for _index, _opt in enumerate(_config_opts):
	if _opt in _satisfied_configs:
		res += chr(_index + 65)
print(res)
_opts = [list(list(_init[i][idx] for idx in _source) for i, _source in enumerate(_opt)) for _opt in _config_opts]
for _index, _opt in enumerate(_opts):
	q2 += chr(_index + 65) + '. ' + f"{get_p(_opt[0][0], 'names')}或{get_p(_opt[0][1], 'names')}或二者都被选派。" + '\n'
query += "2. " + q2
q3 = f"以下哪两个人不可能被同时选派？" + '\n'

_init = [events]
_amount = [2]
_satisfied_configs, _unsatisfied_configs, _satisfied, _unsatisfied = find_required_event_groups(_init, _solutions, fact = 'most', cond = 'all', event_num = _amount, true_num = 1)

_config_opts = config["q3"]
res = ""
for _index, _opt in enumerate(_config_opts):
	if _opt in _satisfied_configs:
		res += chr(_index + 65)
print(res)
_opts = [list(list(_init[i][idx] for idx in _source) for i, _source in enumerate(_opt)) for _opt in _config_opts]
for _index, _opt in enumerate(_opts):
	q3 += chr(_index + 65) + '. ' + f"{get_p(_opt[0][0], 'names')}和{get_p(_opt[0][1], 'names')}" + '\n'
query += "3. " + q3


problem = f"""在{p_num}个毕业生{name_desc}中，{base}。选派必须满足以下条件：
{extra1}
{extra2}
{query}
"""
print(problem)