from z3 import *
from random import randint, uniform, sample
from itertools import product
from utils import *
import re
_solver = Solver()
INDEX_PATTERN = re.compile(r'^__(\d+)__$')
config = {'child_num': 9, 'e1': {'domain': 1, 'pool': [[['__2__'], ['__3__'], ['__0__']]]}, 'e2': {'domain': 1, 'pool': [[['__7__'], ['__6__'], ['__0__']]]}, 'q1': [((0, 1, 2, 3, 4, 5, 6, 7, 8), (1, 1, 0, 1, 1, 0, 0, 1, 0)), ((0, 1, 2, 3, 4, 5, 6, 7, 8), (1, 1, 1, 0, 0, 0, 0, 0, 1)), ((0, 1, 2, 3, 4, 5, 6, 7, 8), (0, 0, 0, 0, 0, 0, 0, 1, 1)), ((0, 1, 2, 3, 4, 5, 6, 7, 8), (0, 1, 0, 1, 0, 0, 1, 1, 1))]}
child_num = config["child_num"]


names = generate_letters(child_num)


child_s = CustomSym("child_s", {"names": names}, ["gender", "age_rank"], ["bool", "int"], ["{_sym[0]}的性别是{'男' if _value else '女'}", "{_sym[0]}的年龄排行是{_value}"])




_base_conditions = []
age_rank_value = f"从大到小是{names}"
_base_conditions.append(And([x == idx for idx, x in enumerate(child_s.get('age_rank'))]))


_extra_conditions = []
_num = config["e1"]["domain"]
e1 = ''
_pool_indices = config["e1"]["pool"]
_pool_sources = [names, range(1, child_num), [False, True]]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
for _index, _sym in enumerate(_pool_vals):

    _sym = [item[0] for item in _sym]
    _ind = [item[0] for item in _pool_indices[_index]]
    _ind = [int(m.group(1)) if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in _ind]
    _extra_conditions.append(Sum([If(And(child_s[cname].get('gender') == _sym[2], child_s[cname].get('age_rank') > child_s[_sym[0]].get('age_rank')), 1, 0) for cname in names]) == _sym[1])
    e1 += f"{_sym[0]}有{_sym[1]}个{'弟弟' if _sym[2] else '妹妹'}；"
_num = config["e2"]["domain"]
e2 = ''
_pool_indices = config["e2"]["pool"]
_pool_sources = [names, range(1, child_num), [False, True]]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
for _index, _sym in enumerate(_pool_vals):

    _sym = [item[0] for item in _sym]
    _ind = [item[0] for item in _pool_indices[_index]]
    _ind = [int(m.group(1)) if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in _ind]
    _extra_conditions.append(Sum([If(And(child_s[cname].get('gender') == _sym[2], child_s[cname].get('age_rank') < child_s[_sym[0]].get('age_rank')), 1, 0) for cname in names]) == _sym[1])
    e2 += f"{_sym[0]}有{_sym[1]}个{'哥哥' if _sym[2] else '姐姐'}；"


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
q1 = f"从以上情况可以得出，这{child_num}个孩子的性别分别是什么？" + '\n'

_init = [names, [False, True]]
_amount = [child_num, child_num]
_satisfied_configs, _unsatisfied_configs, _satisfied, _unsatisfied = find_required_event_groups(_init, _solutions, fact = "equal", cond = "any", event_num = _amount, init_cond = [False, True], true_num = child_num, filter_criteria = "lambda e: _model[child_s[e[0]].get('gender').decl()] == e[1]", env = globals())

_config_opts = config["q1"]
res = ""
for _index, _opt in enumerate(_config_opts):
	if _opt in _satisfied_configs:
		res += chr(_index + 65)
print(res)
_opts = [list(list(_init[i][idx] for idx in _source) for i, _source in enumerate(_opt)) for _opt in _config_opts]
for _index, _opt in enumerate(_opts):
	q1 += chr(_index + 65) + '. ' + f"{','.join(['男' if _opt[1][i] else '女' for i in range(child_num)])}" + '\n'
query += "1. " + q1


problem = f"""有一个大家庭，父母共养有{child_num}个子女，从大到小分别是{','.join(names)}，这{child_num}个孩子的情况是这样的：{e1}{e2}。{query}"""
print(problem)