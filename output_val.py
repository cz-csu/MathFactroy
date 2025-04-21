from z3 import *
from random import randint, uniform, sample
from itertools import product
from utils import *
from collections.abc import Iterable
import re
_solver = Solver()
INDEX_PATTERN = re.compile(r'^__(\d+)__$')
config = {'wine_num': 6, 'beer_num': 1, 'bought_wine_of_first_customer': 2, 'vol_times': 5, '_sol_id': 0, 'vol': [1, 2, 3, 4, 5, 23], 'q1': [((0,),), ((3,),), ((1,),), ((2,),)]}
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


extra_conditions = ""
_extra_conditions = []


for cond in _base_conditions:
    _solver.add(cond)
for cond in _extra_conditions:
    _solver.add(cond)
_solver_size = len(_solver.assertions())
_solutions = []
_solver.set('random_seed', 50)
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
sort_solutions(_solutions)
_sol_id = config["_sol_id"]
_sol = _solutions[_sol_id]
_post_gen_conditions = []
post_gen_conditions = ""

vol = config["vol"]

e1 = f"None"
_post_gen_conditions.append(And([wine_s[w].get('volume') == vol[i] for i, w in enumerate(wines)]))
post_gen_conditions += e1 + ';'

_solver.reset()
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
ans = ''
q1 = CustomCond(desc=f"哪一个桶里装的是啤酒？（整桶卖）" + '\n')

_init = [range(0, wine_num)]
_amount = [beer_num]
_satisfied_configs, _unsatisfied_configs, _satisfied, _unsatisfied = find_required_event_groups(_init, _solutions, "sum([get_value(_model, wine_s[wines[_opt[0][i]]].get('belonging')) == 0 for i in range(beer_num)]) == beer_num", cond = "all", event_num = _amount, order = None, init_cond = None, custom_cond = [], env = globals())


_config_opts = config["q1"]
_ans_index = ""
for _index, _opt in enumerate(_config_opts):
    if _opt in _satisfied_configs:
        _ans_index = chr(_index + 65)
_opts = [list(list(_init[i][idx] for idx in _source) for i, _source in enumerate(_opt)) for _opt in _config_opts]

_opt_text = []
for _index, _opt in enumerate(_opts):
    _opt_text.append(chr(_index + 65) + '. ' + f"{','.join([str(vol[_opt[0][i]]) for i in range(beer_num)])}加仑")
q1.desc += '\n'.join(_opt_text) + '\n'
query += "1. " + q1.desc + '\n'
ans += _ans_index + '\n'
print(ans)


problem = f"""一个酒商有{wine_num}桶葡萄酒和啤酒，容量分别为：{','.join([str(v) + '加仑' for v in vol])}。有{wine_num - beer_num}个桶里装着葡萄酒，{wine_0}，{wine_1}，{wine_times}。没有葡萄酒剩余。
{query}"""
print(problem)