from z3 import *
from random import randint, uniform, sample
from itertools import product
from utils import *
import re
_solver = Solver()
INDEX_PATTERN = re.compile(r'^__(\d+)__$')
config = {'p_num': 3, 'speech_num': 3, 'speeches_s': {'pool': [['__1__', '__0__', '__0__'], ['__2__', '__0__', '__0__'], ['__1__', '__1__', '__0__']]}, 'extra1': {'domain': 1, 'pool': [['__1__']]}, 'extra2': {'domain': 1, 'pool': [['__0__']]}}
p_num = config["p_num"]
speech_num = config["speech_num"]


names = generate_letters(p_num)
name_desc = '、'.join(names)


names_s = []
for _names in names:
    _sym = Bool(_names)
    names_s.append(_sym)
    store_sym_config(_sym, {"p": {"names": _names}, "desc": f"{_names}做对了"})



_domain = speech_num
_pool_indices = config["speeches_s"]["pool"]
_pool_sources = [names_s, [True, False], ['eq']]
_pool_vals = [[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for src, idx in zip(_pool_sources, item) ] for item in _pool_indices ]
speeches_s = []
_desc = []
for _sym in _pool_vals:
    print(_sym)
    set_local_context(locals())
    _s, _d = generate_events({'operand_l': _sym[0], 'operand_r': _sym[1], 'operator': _sym[2], 'desc': '有人说："{get_p(_sym[0], "names")}做{"对" if _sym[1] else "错"}了"'})
    speeches_s.append(_s)
    _desc.append(_d)
for _index, _sym in enumerate(speeches_s):
    store_sym_config(_sym, {"desc": _desc[_index]})


_base_conditions = []


_num = config["extra1"]["domain"]
extra1 = ''
_pool_indices = config["extra1"]["pool"]
_pool_sources = [range(1, p_num)]
_pool_vals = [[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for src, idx in zip(_pool_sources, item) ] for item in _pool_indices ]
for _sym in _pool_vals:
    _solver.add(gen_event_count_condition(names_s, 'equal', _sym[0]))
    extra1 += f"你们{p_num}个人中有{_sym[0]}个人做对了"
_num = config["extra2"]["domain"]
extra2 = ''
_pool_indices = config["extra2"]["pool"]
_pool_sources = [range(1, speech_num)]
_pool_vals = [[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for src, idx in zip(_pool_sources, item) ] for item in _pool_indices ]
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

_ans = get_p(get_TF_events_for_each_solution(names_s, _solutions, True), 'names')
assert(len(_ans) == 1)
_ans = _ans[0]
print(f"{','.join(_ans)}")


