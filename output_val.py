from z3 import *
from random import randint, uniform, sample
from itertools import product
from utils import *
from collections.abc import Iterable
import re
_solver = Solver()
INDEX_PATTERN = re.compile(r'^__(\d+)__$')
config = {'p_num': 6, 'query_p': 2, 'query_job': 0, 'names': ['李雪', '王辉', '乔淑珍', '陈金凤', '赵成', '汪红梅'], 'jobs': ['运营总监', '电工', '建筑工人', '数据分析师', '项目经理', '水管工'], 'extra1': {'domain': 7, 'pool': [[['__4__', '__5__'], ['__3__', '__0__'], ['__0__', '__1__'], ['__0__']], [['__3__', '__5__'], ['__5__', '__3__'], ['__1__', '__0__'], ['__1__']], [['__3__', '__1__'], ['__5__', '__1__'], ['__1__', '__0__'], ['__1__']], [['__0__', '__3__'], ['__5__', '__3__'], ['__1__', '__0__'], ['__1__']], [['__1__', '__2__'], ['__2__', '__5__'], ['__0__', '__1__'], ['__1__']], [['__0__', '__1__'], ['__5__', '__2__'], ['__0__', '__1__'], ['__1__']], [['__1__', '__4__'], ['__5__', '__3__'], ['__0__', '__1__'], ['__0__']]]}, 'q1': [((1,), (2,), (1,)), ((3,), (3,), (1,)), ((3,), (4,), (0,)), ((0,), (3,), (0,))]}
p_num = config["p_num"]
query_p = config["query_p"]
query_job = config["query_job"]


names = config["names"]
jobs = config["jobs"]


job_s = CustomSym("job_s", {"names": names}, None, "int", "None")


_base_conditions = []
base_conditions = ""
job_s_domain = f"None"
base_conditions += job_s_domain
_base_conditions.append(And([And(job_s[x] >= 0, job_s[x] < p_num) for x in names]))


extra_conditions = ""
_extra_conditions = []
_num = config["extra1"]["domain"]
_pool_indices = config["extra1"]["pool"]
_pool_sources = [names, range(p_num), ['eq', 'neq'], ['or', 'implies']]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
extra1 = CustomCond(domain=_num, data=_pool_vals)
for _index, _sym in enumerate(_pool_vals):

    
    _ind = _pool_indices[_index]
    _ind = [[int(m.group(1)) if (m := INDEX_PATTERN.match(str(idx))) else idx  for idx in item] for item in _ind]
    _extra_conditions.append(And(make_expr(_sym[3][0], make_expr(_sym[2][0], job_s[_sym[0][0]], _sym[1][0]), make_expr(_sym[2][1], job_s[_sym[0][1]], _sym[1][1]))))
    extra1.desc += f"{'如果' if _sym[3][0] == 'implies' else '或者'}{_sym[0][0]}{'不' if _sym[2][0] == 'neq' else ''}是{jobs[_sym[1][0]]}，{'那么' if _sym[3][0] == 'implies' else '或者'}{_sym[0][1]}{'不' if _sym[2][1] == 'neq' else ''}是{jobs[_sym[1][1]]};"
extra_conditions += (extra1.desc if extra1.desc else '') + '; '


for cond in _base_conditions:
    _solver.add(cond)
for cond in _extra_conditions:
    _solver.add(cond)
_solver_size = len(_solver.assertions())
_solutions = []
while _solver.check() == sat:
    model = _solver.model()  # 获取当前解
    _solutions.append(model)  # 保存解
    if(len(_solutions) > 2000):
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
q1 = CustomCond(desc=f"以下哪项如果为真，可得出“{names[query_p]}是{jobs[query_job]}”的结论？" + '\n')

_init = [names, range(p_num), [False, True]]
_amount = [1, 1, 1]
_satisfied_configs, _unsatisfied_configs, _satisfied, _unsatisfied = find_required_event_groups(_init, _solutions, "get_value(_model, job_s[names[query_p]]) == query_job or (get_value(_model, job_s[_opt[0][0]]) == _opt[1][0]) != _opt[2][0]", cond = "all", event_num = _amount, order = None, init_cond = None, custom_cond = [{'scope': 'domain', 'fields': [0], 'constraint': 'any([get_value(_model, job_s[names[query_p]]) == query_job for _model in _solutions])'}, {'scope': 'domain', 'fields': [0, 1], 'constraint': '_opt[0][0] != names[query_p] and _opt[1][0] != query_job'}], env = globals())


_config_opts = config["q1"]
_ans_index = ""
for _index, _opt in enumerate(_config_opts):
    if _opt in _satisfied_configs:
        _ans_index = chr(_index + 65)
_opts = [list(list(_init[i][idx] for idx in _source) for i, _source in enumerate(_opt)) for _opt in _config_opts]

_opt_text = []
for _index, _opt in enumerate(_opts):
    _opt_text.append(chr(_index + 65) + '. ' + f"{_opt[0][0]}{'不' if _opt[2][0] else ''}是{jobs[_opt[1][0]]}")
q1.desc += '\n'.join(_opt_text) + '\n'
query += "1. " + q1.desc + '\n'
ans += _ans_index + '\n'
print(ans)


problem = f"""有以下几个条件成立：{extra1} {q1}
"""
print(problem)