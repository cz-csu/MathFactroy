from z3 import *

from random import randint, uniform, sample

from itertools import product

from utils import *

_solver = Solver()

p_num = 5
speech_num = 2


names = generate_letters(p_num)
name_desc = '、'.join(names)


names_s = []
for _names in names:
	_sym = Bool(_names)
	names_s.append(_sym)
	store_sym_config(_sym, {"p": {"names": _names}, "desc": f"{_names}做对了"})

_user_context = globals()
speeches_s, _desc = generate_events(speech_num, {'operand_l': names_s, 'operand_r': [True, False], 'operator': ['eq'], 'desc': '有人说：\"{get_p(_operand_l, \"names\")}做{\"对\" if _operand_r else \"错\"}了\"'})
for index, _sym in enumerate(speeches_s):
	store_sym_config(_sym, {"desc": _desc[index]})


_base_conditions = []


_num = 1
extra1 = ''
_pool_vals = choose(range(1, p_num), 1, 1)
for _sym in _pool_vals:
	_solver.add(gen_event_count_condition(names_s, 'equal', _sym[0]))
	extra1 += f"你们{p_num}个人中有{_sym[0]}个人做对了"
_num = 1
extra2 = ''
_pool_vals = choose(range(1, speech_num), 1, 1)
for _sym in _pool_vals:
	_solver.add(gen_event_count_condition(speeches_s, 'equal', _sym[0]))
	extra2 += f"有{_sym[0]}个人说对了"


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
q1 = f"请问，他们中到底谁做对了？" + '\n'
_ans = get_p(get_TF_events_for_each_solution(names_s, _solutions, True), 'names')
ans = f"','.join(get_desc(_ans))"


problem = f"""{name_desc}{p_num}个人在一起做作业，有一道数学题比较难，当他们{p_num}个人都把自己的解法说出来以后，{'，'.join(get_desc(speeches_s))}。在一旁的老师看到他们的答案并听了她们的意见后说：“{extra1},{extra2}。”{query}
"""
print(problem)