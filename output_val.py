from z3 import *
from random import randint, uniform, sample
from itertools import product
from utils import *
import re
_solver = Solver()
INDEX_PATTERN = re.compile(r'^__(\d+)__$')
config = {'student_num': 3, 'stone_num': 5, 'speech_s1': {'pool': [[['__0__'], ['__0__'], ['__0__']], [['__2__'], ['__0__'], ['__0__']], [['__0__'], ['__1__'], ['__0__']]]}, 'speech_s2': {'pool': [[['__4__'], ['__0__'], ['__0__']], [['__3__'], ['__0__'], ['__0__']], [['__1__'], ['__1__'], ['__0__']]]}}
student_num = config["student_num"]
stone_num = config["stone_num"]


correct_num = generate_random_list(2 + 1, 'int', [0, student_num], [f"lambda l: sum(l) == {student_num}"])
correct_num_desc = ', '.join([f'有{v}人说对了{k}句话' for k, v in enumerate(correct_num)])
students = generate_letters(student_num)
stones = generate_letters(stone_num)


stones_s = []
for _stones in stones:
	_sym = Bool(_stones)
	stones_s.append(_sym)
	store_sym_config(_sym, {"p": {"stones": _stones}, "desc": f"矿石是{_stones}"})



_domain = student_num
_pool_indices = config["speech_s1"]["pool"]
_pool_sources = [stones_s, [True, False], ['eq']]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
speech_s1 = []
_desc = []
for _index, _sym in enumerate(_pool_vals):
    _sym = [item[0] for item in _sym]
    set_local_context(locals())
    _s, _d = generate_events({'operand_l': _sym[0], 'operand_r': _sym[1], 'operator': _sym[2], 'desc': '{students[_index]}说："这{"是" if _sym[1] else "不是"}{get_p(_sym[0], "stones")}"'})
    speech_s1.append(_s)
    _desc.append(_d)
for _index, _sym in enumerate(speech_s1):
    store_sym_config(_sym, {"desc": _desc[_index]})

_domain = student_num
_pool_indices = config["speech_s2"]["pool"]
_pool_sources = [stones_s, [True, False], ['eq']]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
speech_s2 = []
_desc = []
for _index, _sym in enumerate(_pool_vals):
    _sym = [item[0] for item in _sym]
    set_local_context(locals())
    _s, _d = generate_events({'operand_l': _sym[0], 'operand_r': _sym[1], 'operator': _sym[2], 'desc': '{students[_index]}说："这{"是" if _sym[1] else "不是"}{get_p(_sym[0], "stones")}"'})
    speech_s2.append(_s)
    _desc.append(_d)
for _index, _sym in enumerate(speech_s2):
    store_sym_config(_sym, {"desc": _desc[_index]})


_base_conditions = []
base = f"矿石必须是金属之一"
_base_conditions.append(gen_event_count_condition(stones_s, 'equal', 1))
_solver.add(gen_event_count_condition(stones_s, 'equal', 1))
teacher_condition = f"{student_num}人判断满足：{correct_num_desc}"
_base_conditions.append(gen_multi_event_count_condition(zip(speech_s1, speech_s2), 'wc', correct_num))
_solver.add(gen_multi_event_count_condition(zip(speech_s1, speech_s2), 'wc', correct_num))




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
q1 = f"根据以上条件，你知道这矿石是什么吗？" + '\n'

query += q1
_ans = get_p(get_TF_events_for_each_solution(stones_s, _solutions, True), 'stones')
assert(len(_ans) == 1)
_ans = _ans[0]
print(f"{_ans}")


problem = f"""地理课上，老师拿出一块矿石要同学辨认。{'，'.join(get_desc(speech_s1))}，{'，'.join(get_desc(speech_s2))}。老师最后说："你们{teacher_condition}。"{q1}"""
print(problem)