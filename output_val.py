from z3 import *
from random import randint, uniform, sample
from itertools import product
from utils import *
import re
_solver = Solver()
INDEX_PATTERN = re.compile(r'^__(\d+)__$')
config = {'student_num': 5, 'country_num': 5, 'major_num': 5, 'stu_maj_cond': {'domain': 4, 'pool': [[['__0__'], ['__1__'], ['__1__']], [['__1__'], ['__1__'], ['__1__']], [['__3__'], ['__2__'], ['__0__']], [['__1__'], ['__4__'], ['__1__']]]}, 'stu_coun_cond': {'domain': 4, 'pool': [[['__2__'], ['__4__'], ['__1__']], [['__3__'], ['__1__'], ['__1__']], [['__0__'], ['__1__'], ['__0__']], [['__0__'], ['__3__'], ['__1__']]]}, 'maj_coun_cond': {'domain': 2, 'pool': [[['__2__'], ['__2__'], ['__1__']], [['__3__'], ['__3__'], ['__0__']]]}, 'q1': [((0, 1, 2, 3, 4), (4, 3, 1, 2, 0)), ((0, 1, 2, 3, 4), (2, 4, 3, 0, 1)), ((0, 1, 2, 3, 4), (0, 2, 1, 4, 3)), ((0, 1, 2, 3, 4), (1, 3, 0, 4, 2))]}
student_num = config["student_num"]
country_num = config["country_num"]
major_num = config["major_num"]


students = generate_letters(student_num)
countries = generate_letters(country_num)
majors = generate_letters(major_num)


stu_s = CustomSym("stu_s", {"students": students}, ["country", "major"], ["int", "int"], ["{_sym[0]}来自{countries[_value]}", "{_sym[0]}的专业是{majors[_value]}"])




_base_conditions = []
stu_coun_domain = f"None"
_base_conditions.append(And([And(x >= 0, x < country_num) for x in stu_s.get('country')]))
stu_maj_domain = f"None"
_base_conditions.append(And([And(x >= 0, x < major_num) for x in stu_s.get('major')]))
coun_1_stu = f"每个国家只能有一个学生"
_base_conditions.append(gen_event_count_condition(stu_s.get('country'), 'distinct'))
maj_1_stu = f"每个专业只能有一个学生"
_base_conditions.append(gen_event_count_condition(stu_s.get('major'), 'distinct'))


_extra_conditions = []
_num = config["stu_maj_cond"]["domain"]
stu_maj_cond = ''
_pool_indices = config["stu_maj_cond"]["pool"]
_pool_sources = [students, majors, ['eq', 'neq']]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
for _index, _sym in enumerate(_pool_vals):

    _sym = [item[0] for item in _sym]
    _ind = [item[0] for item in _pool_indices[_index]]
    _ind = [int(m.group(1)) if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in _ind]
    _extra_conditions.append(stu_s[_sym[0]].get('major') == _ind[1] if _sym[2] == 'eq' else stu_s[_sym[0]].get('major') != _ind[1])
    stu_maj_cond += f"{students[_ind[0]]}{'是' if _sym[2] == 'eq' else '不是'}学{majors[_ind[1]]}的；"
_num = config["stu_coun_cond"]["domain"]
stu_coun_cond = ''
_pool_indices = config["stu_coun_cond"]["pool"]
_pool_sources = [students, countries, ['eq', 'neq']]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
for _index, _sym in enumerate(_pool_vals):

    _sym = [item[0] for item in _sym]
    _ind = [item[0] for item in _pool_indices[_index]]
    _ind = [int(m.group(1)) if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in _ind]
    _extra_conditions.append(stu_s[_sym[0]].get('country') == _ind[1] if _sym[2] == 'eq' else stu_s[_sym[0]].get('country') != _ind[1])
    stu_coun_cond += f"{students[_ind[0]]}{'是' if _sym[2] == 'eq' else '不是'}来自{countries[_ind[1]]}；"
_num = config["maj_coun_cond"]["domain"]
maj_coun_cond = ''
_pool_indices = config["maj_coun_cond"]["pool"]
_pool_sources = [majors, countries, ['eq', 'neq']]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
for _index, _sym in enumerate(_pool_vals):

    _sym = [item[0] for item in _sym]
    _ind = [item[0] for item in _pool_indices[_index]]
    _ind = [int(m.group(1)) if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in _ind]
    _extra_conditions.append([Implies(stu_s[sname].get('major') == _ind[0], stu_s[sname].get('country') == _ind[1]) if _sym[2] == 'eq' else Implies(stu_s[sname].get('major') == _ind[0], stu_s[sname].get('country') != _ind[1]) for sname in students])
    maj_coun_cond += f"学{_sym[0]}的{'是' if _sym[2] == 'eq' else '不是'}来自{_sym[1]}；"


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
q1 = f"以上条件成立，以下哪项为真？" + '\n'

_init = [students, range(major_num)]
_amount = [student_num, major_num]
_satisfied_configs, _unsatisfied_configs, _satisfied, _unsatisfied = find_required_event_groups(_init, _solutions, fact = "equal", cond = "any", event_num = _amount, true_num = student_num, filter_criteria = "lambda e: _model[stu_s[e[0]].get('major').decl()] == e[1]", env = globals())

_config_opts = config["q1"]
res = ""
for _index, _opt in enumerate(_config_opts):
	if _opt in _satisfied_configs:
		res += chr(_index + 65)
print(res)
_opts = [list(list(_init[i][idx] for idx in _source) for i, _source in enumerate(_opt)) for _opt in _config_opts]
for _index, _opt in enumerate(_opts):
	q1 += chr(_index + 65) + '. ' + f"{','.join([_opt[0][i] + '学' + majors[_opt[1][i]] for i in range(student_num)])}" + '\n'
query += "1. " + q1


problem = f"""{','.join(students)} {student_num}个学生来自{','.join(countries)}，其中一个学{'，一个学'.join(majors)}。已知：{stu_maj_cond}{stu_coun_cond}{maj_coun_cond}。{query}"""
print(problem)