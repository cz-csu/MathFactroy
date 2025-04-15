from z3 import *
from random import randint, uniform, sample
from itertools import product
from utils import *
from collections.abc import Iterable
import re
_solver = Solver()
INDEX_PATTERN = re.compile(r'^__(\d+)__$')
config = {'stu_num': 5, 'e1': {'domain': 13, 'pool': [[['__2__'], ['__0__'], ['__2__']], [['__1__'], ['__0__'], ['__2__']], [['__0__'], ['__0__'], ['__1__']], [['__4__'], ['__1__'], ['__1__']], [['__2__'], ['__1__'], ['__2__']], [['__3__'], ['__2__'], ['__0__']], [['__1__'], ['__3__'], ['__0__']], [['__4__'], ['__2__'], ['__1__']], [['__0__'], ['__1__'], ['__0__']], [['__3__'], ['__4__'], ['__0__']], [['__4__'], ['__4__'], ['__0__']], [['__1__'], ['__2__'], ['__2__']], [['__4__'], ['__0__'], ['__0__']]]}, 'q1': [((0, 1, 2, 3, 4), (4, 0, 1, 3, 2)), ((0, 1, 2, 3, 4), (4, 3, 0, 2, 1)), ((0, 1, 2, 3, 4), (3, 0, 4, 2, 1)), ((0, 1, 2, 3, 4), (2, 1, 3, 0, 4))]}
stu_num = config["stu_num"]


names = generate_letters(stu_num)
names_desc = '、'.join(names)
places = generate_letters(stu_num)
places_desc = '，'.join([('一个是' + p + '人') for p in places])


stu_s = CustomSym("stu_s", {"names": names}, ["home", "age_rank"], ["int", "int"], "None")


_base_conditions = []
age_rank_domain = f"None"
_base_conditions.append(And([And(stu_s[p].get('age_rank') >= 0, stu_s[p].get('age_rank') < stu_num) for p in names]))
home_domain = f"None"
_base_conditions.append(And([And(stu_s[p].get('home') >= 0, stu_s[p].get('home') < stu_num) for p in names]))
age_rank_distinct = f"None"
_base_conditions.append(gen_event_count_condition(stu_s.get('age_rank'), 'distinct'))
home_distinct = f"None"
_base_conditions.append(gen_event_count_condition(stu_s.get('home'), 'distinct'))


_extra_conditions = []
_num = config["e1"]["domain"]
_pool_indices = config["e1"]["pool"]
_pool_sources = [names, range(stu_num), ['neq', 'gt', 'lt']]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
e1 = CustomCond(domain=_num, data=_pool_vals)
for _index, _sym in enumerate(_pool_vals):

    _sym = [item[0] for item in _sym]
    _ind = [item[0] for item in _pool_indices[_index]]
    _ind = [int(m.group(1)) if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in _ind]
    _extra_conditions.append(And(stu_s[_sym[0]].get('home') != _sym[1], And([Implies(stu_s[p].get('home') == _sym[1], make_expr(_sym[2], stu_s[_sym[0]].get('age_rank'), stu_s[p].get('age_rank'))) for p in names])) )
    e1.desc += f"{_sym[0]}{'和' if _sym[2] == 'neq' else '比'}{places[_sym[1]]}人{'不同岁' if _sym[2] == 'neq' else '小' if _sym[2] == 'gt' else '大'}；"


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
q1 = CustomCond(desc=f"根据题干所述, 以下哪项是关于他们{stu_num}人的年龄次序(由大到小)的正确表述？" + '\n')

_init = [names, names]
_amount = [stu_num, stu_num]
_satisfied_configs, _unsatisfied_configs, _satisfied, _unsatisfied = find_required_event_groups(_init, _solutions, "sum([get_value(_model, stu_s[_opt[1][i]].get('age_rank')) == i for i in range(stu_num)]) == stu_num", cond = "all", event_num = _amount, init_cond = None, env = globals())

_config_opts = config["q1"]

res = ""
for _index, _opt in enumerate(_config_opts):
	if _opt in _satisfied_configs:
		res += chr(_index + 65)
print(res)
_opts = [list(list(_init[i][idx] for idx in _source) for i, _source in enumerate(_opt)) for _opt in _config_opts]
for _index, _opt in enumerate(_opts):
	q1.desc += chr(_index + 65) + '. ' + f"{'、'.join(_opt[1])}" + '\n'
query += "1. " + q1.desc


problem = f"""{names_desc}是同班同学，住在同一宿舍。其中，{places_desc}。{e1} {query}"""
print(problem)