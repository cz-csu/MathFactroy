from z3 import *
from random import randint, uniform, sample
from itertools import product
from utils import *
import re
_solver = Solver()
INDEX_PATTERN = re.compile(r'^__(\d+)__$')
config = {}
p_num = randint(5, 12)
config["p_num"] = p_num
sub_num = randint(5, 12)
config["sub_num"] = sub_num

names = generate_letters(p_num)
# config["names"] = names
name_desc = '、'.join(names)
# config["name_desc"] = name_desc

events = []
for _names in names:
	_sym = Bool(_names)
	events.append(_sym)
	store_sym_config(_sym, {"p": {"names": _names}, "desc": f"{_names}被选派参加了"})




_base_conditions = []
base = f"将选派{sub_num}个人参加毕业典礼"
_base_conditions.append(gen_event_count_condition(events, 'equal', sub_num))
_solver.add(gen_event_count_condition(events, 'equal', sub_num))

_num = randint(1, 3)
config["extra1"] = {"domain": _num}
extra1 = ''
_pool_len = [len(events), len(events)]
_pool_indices, _pool_indices_str = generate_random_indices(_pool_len, _num)
config["extra1"]["pool"] = _pool_indices_str
_pool_sources = [events, events]
_pool_vals = [[list(src)[idx] for src, idx in zip(_pool_sources, item) ] for item in _pool_indices ]
for _sym in _pool_vals:
	_solver.add(gen_event_count_condition(_sym, 'equal', 1))
	extra1 += f"{get_p(_sym[0], 'names')}和{get_p(_sym[1], 'names')}至少选派一个，但不能都选派。"
_num = config["extra2"]['domain'] if "extra2" in config and type(config["extra2"]) == dict and 'domain' in config["extra2"] else 2
extra2 = ''
_pool_indices = config["extra2"]['pool']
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

    
query = ''
ans = ''
q1 = f"以下哪项可以是符合条件的人选？" + '\n'
opt_num = 5
_satisfied_configs, _unsatisfied_configs, _satisfied, _unsatisfied = get_required_non_solutions(_solutions, _base_conditions, opt_num-1)
_satisfied_index = sample(list(range(len(_satisfied))), 1)
_unsatisfied_index = sample(list(range(len(_satisfied))), opt_num - 1)
_satisfied = _satisfied[_satisfied_index]
_unsatisfied = [_unsatisfied[i] for i in _unsatisfied_index]
_satisfied_configs = _satisfied_configs[_satisfied_index]
_unsatisfied_configs = [_unsatisfied_configs[i] for i in _unsatisfied_index]
_opts = _unsatisfied[:2] + _satisfied + _unsatisfied[2:]
_configs = _unsatisfied_configs[:2] + _satisfied_configs + _unsatisfied_configs[2:]
config["q1"] = _configs
for _index, _opt in enumerate(_opts):
	q1 += chr(_index + 65) + '. ' + f"{'、'.join(get_p(_opt, 'names'))}" + '\n'
ans += 'C' + '\n' 
query += "1. " + q1
q2 = f"被选派的人中一定包括：" + '\n'
opt_num = 4
_satisfied_configs, _unsatisfied_configs, _satisfied, _unsatisfied = find_required_event_groups(events, _solutions, fact = 'least', event_num = 2, true_num = 1)
_satisfied_index = sample(_satisfied, 1)
_unsatisfied = sample(_unsatisfied, opt_num - 1)
_opts = _unsatisfied[:1] + _satisfied + _unsatisfied[1:]
_configs =  _satisfied_configs
for _index, _opt in enumerate(_opts):
	q2 += chr(_index + 65) + '. ' + f"{get_p(_opt[0], 'names')}或{get_p(_opt[1], 'names')}或二者都被选派。" + '\n'
ans += 'B' + '\n' 
query += "2. " + q2
q3 = f"以下哪两个人不可能被同时选派？" + '\n'
opt_num = 5
_satisfied, _unsatisfied = find_required_event_groups(events, _solutions, fact = 'most', event_num = 2, true_num = 1)
_satisfied = sample(_satisfied, 1)
_unsatisfied = sample(_unsatisfied, opt_num - 1)
_opts = _unsatisfied[:1] + _satisfied + _unsatisfied[1:]
for _index, _opt in enumerate(_opts):
	q3 += chr(_index + 65) + '. ' + f"{get_p(_opt[0], 'names')}和{get_p(_opt[1], 'names')}" + '\n'
ans += 'B' + '\n' 
query += "3. " + q3


problem = f"""在{p_num}个毕业生{name_desc}中，{base}。选派必须满足以下条件：
{extra1}
{extra2}
{query}
"""
print(problem)