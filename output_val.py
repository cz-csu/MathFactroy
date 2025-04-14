from z3 import *
from random import randint, uniform, sample
from itertools import product
from utils import *
from collections.abc import Iterable
import re
_solver = Solver()
INDEX_PATTERN = re.compile(r'^__(\d+)__$')
config = {'pair_num': 3, 'e1': {'domain': 3, 'pool': [[['__0__', '__2__'], ['__2__', '__1__']], [['__2__', '__0__'], ['__0__', '__1__']], [['__1__', '__2__'], ['__0__', '__1__']]]}, 'q1': [((0, 1, 2), (0, 2, 1)), ((0, 1, 2), (2, 1, 0)), ((0, 1, 2), (1, 2, 0)), ((0, 1, 2), (0, 1, 2))]}
pair_num = config["pair_num"]


boys = generate_letters(pair_num)
girls = generate_letters(pair_num)


pair_s = CustomSym("pair_s", {"girls": girls}, None, "int", "None")


_base_conditions = []
pair_domain = f"None"
_base_conditions.append(And([And(x >= 0, x < pair_num) for x in pair_s]))
pair_distinct = f"None"
_base_conditions.append(gen_event_count_condition(pair_s, 'distinct'))


_extra_conditions = []
_num = config["e1"]["domain"]
_pool_indices = config["e1"]["pool"]
_pool_sources = [range(pair_num), range(pair_num)]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
e1 = CustomCond(domain=_num, data=_pool_vals)
for _index, _sym in enumerate(_pool_vals):

    
    _ind = _pool_indices[_index]
    
    _extra_conditions.append(And(pair_s[girls[_sym[1][0]]] != _sym[0][0], pair_s[girls[_sym[1][1]]] != _sym[0][1]))
    e1.desc += f"第{_index + 1}盘对局情况是：{boys[_sym[0][0]]}和{girls[_sym[1][0]]}对{boys[_sym[0][1]]}和{girls[_sym[1][1]]}。"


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
q1 = CustomCond(desc=f"请根据题干的条件，确定以下哪项为真？" + '\n')

_init = [range(pair_num), range(pair_num)]
_amount = [pair_num, pair_num]
_satisfied_configs, _unsatisfied_configs, _satisfied, _unsatisfied = find_required_event_groups(_init, _solutions, "all([get_value(_model, pair_s[girls[i]]) == _opt[1][i] for i in range(pair_num)])", cond = "all", event_num = _amount, init_cond = None, env = globals())

_config_opts = config["q1"]

res = ""
for _index, _opt in enumerate(_config_opts):
	if _opt in _satisfied_configs:
		res += chr(_index + 65)
print(res)
_opts = [list(list(_init[i][idx] for idx in _source) for i, _source in enumerate(_opt)) for _opt in _config_opts]
for _index, _opt in enumerate(_opts):
	q1.desc += chr(_index + 65) + '. ' + f"{','.join([boys[_opt[1][i]] + '和' + girls[i] for i in range(pair_num)])}各是兄妹。" + '\n'
query += "1. " + q1.desc


problem = f"""{'、'.join(boys)} {pair_num}个男同学各有一个妹妹，这天，{pair_num * 2}个人一起打乒乓球，举行的是男女混合双打，并且规定，兄妹两人不搭伴。{e1} {query}"""
print(problem)