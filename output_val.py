from z3 import *
from random import randint, uniform, sample
from itertools import product
from utils import *
from collections.abc import Iterable
import re
_solver = Solver()
INDEX_PATTERN = re.compile(r'^__(\d+)__$')
config = {'wine_num': 7, 'beer_num': 2, 'bought_wine_of_first_customer': 1, 'vol_times': 3, '_sol_id': 8, 'q1': [((3, 6),), ((0, 3),), ((0, 5),), ((3, 5),)]}
wine_num = config["wine_num"]
beer_num = config["beer_num"]
bought_wine_of_first_customer = config["bought_wine_of_first_customer"]
vol_times = config["vol_times"]


wines = generate_letters(wine_num)


wine_s = CustomSym("wine_s", {"wines": wines}, ["volume", "belonging"], ["int", "int"], "None")




_base_conditions = []
wine_belonging = f"None"
_base_conditions.append(And([Or(x == 0, x == 1, x == 2) for x in wine_s.get('belonging')]))
wine_0 = f"{beer_num}个桶里装着啤酒"
_base_conditions.append(Sum([If(x == 0, 1, 0) for x in wine_s.get('belonging')]) == beer_num)
wine_1 = f"第一位顾客买了{bought_wine_of_first_customer}桶葡萄酒"
_base_conditions.append(Sum([If(x == 1, 1, 0) for x in wine_s.get('belonging')]) == bought_wine_of_first_customer)
wine_times = f"第二位顾客购买的葡萄酒是第一位顾客的{vol_times}倍"
_base_conditions.append(Sum([If(x1 == 2, x2, 0) for x1, x2 in zip(wine_s.get('belonging'), wine_s.get('volume'))]) == vol_times * Sum([If(x1 == 1, x2, 0) for x1, x2 in zip(wine_s.get('belonging'), wine_s.get('volume'))]))
wine_volume_domain = f"None"
_base_conditions.append(And([And(x > 0, x <= 50) for x in wine_s.get('volume')]))
wine_volume_distinct = f"None"
_base_conditions.append(gen_event_count_condition(wine_s.get('volume'), 'distinct'))


_extra_conditions = []


for cond in _base_conditions:
    _solver.add(cond)
for cond in _extra_conditions:
    _solver.add(cond)
_solver_size = len(_solver.assertions())
_solutions = []
cnt = 0 
while _solver.check() == sat and cnt < 10: # 只取前10组解
    model = _solver.model()  # 获取当前解
    _solutions.append(model)  # 保存解
    cnt += 1
    
    # 添加排除条件：排除当前解的所有变量赋值
    block = []
    for var in model:
        block.append(var() != model[var])  # 对每个变量添加反向约束
    _solver.add(Or(block))  # 要求至少有一个变量与当前解不同
_sol_id = config["_sol_id"]
_sol = _solutions[_sol_id]
_post_gen_conditions = []

vol = wine_s.get('volume')
if isinstance(vol, Iterable) and not isinstance(vol, (str, bytes)):
    _post_gen_conditions.extend(vol)
else:
    _post_gen_conditions.append(vol)
vol = get_value(_sol, vol)

_post_gen_conditions = [_sym == get_value(_sol, _sym) for _sym in _post_gen_conditions]
for cond in _base_conditions:
    _solver.add(cond)
for cond in _extra_conditions:
    _solver.add(cond)
for cond in _post_gen_conditions:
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
q1 = CustomCond(desc=f"哪一个桶里装的是啤酒？（整桶卖）" + '\n')

_init = [wine_s.get("belonging")]
_amount = [beer_num]
_satisfied_configs, _unsatisfied_configs, _satisfied, _unsatisfied = find_required_event_groups(_init, _solutions, fact = "equal", cond = "all", event_num = _amount, init_cond = None, true_num = beer_num, filter_criteria = "lambda e: _model[e] == 0", env = globals())

_config_opts = config["q1"]
res = ""
for _index, _opt in enumerate(_config_opts):
	if _opt in _satisfied_configs:
		res += chr(_index + 65)
print(res)
_opts = [list(list(_init[i][idx] for idx in _source) for i, _source in enumerate(_opt)) for _opt in _config_opts]
for _index, _opt in enumerate(_opts):
	q1.desc += chr(_index + 65) + '. ' + f"{','.join([str(get_value(_sol, wine_s[get_p(_opt[0][i], 'wines')].get('volume'))) for i in range(beer_num)])}加仑" + '\n'
query += "1. " + q1.desc


problem = f"""一个酒商有{wine_num}桶葡萄酒和啤酒，容量分别为：{','.join([str(get_value(_sol, wine_s[wine].get('volume'))) + '加仑' for wine in wines])}。有{wine_num - beer_num}个桶里装着葡萄酒，{wine_0}，{wine_1}，{wine_times}。没有葡萄酒剩余。
{query}"""
print(problem)