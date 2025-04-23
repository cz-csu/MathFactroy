from z3 import *
from random import randint, uniform, sample
from itertools import product
from utils import *
from collections.abc import Iterable
import re
_solver = Solver()
INDEX_PATTERN = re.compile(r'^__(\d+)__$')
config = {'p_num': 6, 'extra1': {'domain': 3, 'pool': [[['__5__', '__3__'], ['__0__']], [['__3__', '__2__'], ['__1__']], [['__0__', '__2__'], ['__2__']]]}, 'extra2': {'domain': 1, 'pool': [[['__1__', '__2__']]]}, 'extra3': {'domain': 1, 'pool': [[['__2__'], ['__3__']]]}, 'q1': [((4,), (3,)), ((3,), (2,)), ((2,), (3,)), ((5,), (2,)), ((1,), (1,))]}
p_num = config["p_num"]


products = get_faker(p_num, 'product_cn')


pos = CustomSym("pos", {"products": products}, None, "int", "None")


_base_conditions = []
base_conditions = ""
pos_domain = f"None"
base_conditions += pos_domain
_base_conditions.append(And([And(pos[x] >= 0, pos[x] < p_num) for x in products]))
pos_distinct = f"None"
base_conditions += pos_distinct
_base_conditions.append(gen_event_count_condition(pos, 'distinct'))


extra_conditions = ""
_extra_conditions = []
_num = config["extra1"]["domain"]
_pool_indices = config["extra1"]["pool"]
_pool_sources = [products, range(1, p_num - 2)]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
extra1 = CustomCond(domain=_num, data=_pool_vals)
for _index, _sym in enumerate(_pool_vals):

    
    _ind = _pool_indices[_index]
    _ind = [[int(m.group(1)) if (m := INDEX_PATTERN.match(str(idx))) else idx  for idx in item] for item in _ind]
    _extra_conditions.append(Or(pos[_sym[0][0]] - pos[_sym[0][1]] == _sym[1][0], pos[_sym[0][1]] - pos[_sym[0][0]] == _sym[1][0]))
    extra1.desc += f"{_sym[0][0]}和{_sym[0][1]}之间有{_sym[1][0]}件商品。"
extra_conditions += (extra1.desc if extra1.desc else '') + '; '
_num = config["extra2"]["domain"]
_pool_indices = config["extra2"]["pool"]
_pool_sources = [products]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
extra2 = CustomCond(domain=_num, data=_pool_vals)
for _index, _sym in enumerate(_pool_vals):

    
    _ind = _pool_indices[_index]
    _ind = [[int(m.group(1)) if (m := INDEX_PATTERN.match(str(idx))) else idx  for idx in item] for item in _ind]
    _extra_conditions.append(pos[_sym[0][1]] - pos[_sym[0][0]] == 1)
    extra2.desc += f"{_sym[0][0]}后面紧跟着{_sym[0][1]}。"
extra_conditions += (extra2.desc if extra2.desc else '') + '; '
_num = config["extra3"]["domain"]
_pool_indices = config["extra3"]["pool"]
_pool_sources = [products, range(p_num)]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
extra3 = CustomCond(domain=_num, data=_pool_vals)
for _index, _sym in enumerate(_pool_vals):

    
    _ind = _pool_indices[_index]
    _ind = [[int(m.group(1)) if (m := INDEX_PATTERN.match(str(idx))) else idx  for idx in item] for item in _ind]
    _extra_conditions.append(pos[_sym[0][0]] == _sym[1][0])
    extra3.desc += f"{_sym[0][0]}在第{_sym[1][0]}位置上。"
extra_conditions += (extra3.desc if extra3.desc else '') + '; '


for cond in _base_conditions:
    _solver.add(cond)
for cond in _extra_conditions:
    _solver.add(cond)
_solver_size = len(_solver.assertions())
_solutions = []
while _solver.check() == sat:
    model = _solver.model()  # 获取当前解
    _solutions.append(model)  # 保存解
    if(len(_solutions) > 500):
        print("Too many solutions")
        raise Exception("too many solutions")
    
    # 添加排除条件：排除当前解的所有变量赋值
    block = []
    for var in model:
        block.append(var() != model[var])  # 对每个变量添加反向约束
    _solver.add(Or(block))  # 要求至少有一个变量与当前解不同
assert(len(_solutions) > 0)
query = ''
ans = ''
q1 = CustomCond(desc=f"如果上述陈述为真，那么，以下哪项也为真？" + '\n')

_init = [products, range(p_num)]
_amount = [1, 1]
_satisfied_configs, _unsatisfied_configs, _satisfied, _unsatisfied = find_required_event_groups(_init, _solutions, "get_value(_model, pos[_opt[0][0]]) == _opt[1][0]", cond = "all", event_num = _amount, order = None, init_cond = None, custom_cond = [], env = globals())


_config_opts = config["q1"]
_ans_index = ""
for _index, _opt in enumerate(_config_opts):
    if _opt in _satisfied_configs:
        _ans_index = chr(_index + 65)
_opts = [list(list(_init[i][idx] for idx in _source) for i, _source in enumerate(_opt)) for _opt in _config_opts]

_opt_text = []
for _index, _opt in enumerate(_opts):
    _opt_text.append(chr(_index + 65) + '. ' + f"{_opt[0][0]}在第{_opt[1][0]}位置上。")
q1.desc += '\n'.join(_opt_text) + '\n'
query += "1. " + q1.desc + '\n'
ans += _ans_index + '\n'
print(ans)


problem = f"""在超市购物后，张林把{p_num}件商品放在超市的传送带上，{extra_conditions} {query}
"""
print(problem)