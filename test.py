from z3 import *

from random import randint, uniform, sample

from itertools import product

from utils import *

_solver = Solver()

p_num = 6
sub_num = 4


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


_num = 1
extra1 = ''
_pool_vals = choose(events, 2, _num)
for _sym in _pool_vals:
    _solver.add(gen_event_count_condition(_sym, 'equal', 1))
    extra1 += f"{get_p(_sym[0], 'names')}和{get_p(_sym[1], 'names')}至少选派一个，但不能都选派。"
_num = 2
extra2 = ''
_pool_vals = choose(events, 2, _num)
for _sym in _pool_vals:
    _solver.add(Implies(_sym[0], _sym[1]))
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

    
print(_solutions)