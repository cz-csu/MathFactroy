from z3 import *
from random import randint, uniform, sample
from itertools import product
from utils import *
import re
_solver = Solver()
INDEX_PATTERN = re.compile(r'^__(\d+)__$')
config = {}
student_num = 3
config["student_num"] = student_num
country_num = randint(student_num, student_num)
config["country_num"] = country_num
major_num = randint(student_num, student_num)
config["major_num"] = major_num


students = generate_letters(student_num)
countries = generate_letters(country_num)
majors = generate_letters(major_num)


stu_s = CustomSym("stu_s", {"students": students}, ["country", "major"], ["int", "int"], ["{_sym[0]}来自{countries[_value]}", "{_sym[0]}的专业是{majors[_value]}"])



_base_conditions = []
stu_coun_domain = f""
_base_conditions.append(And([And(x >= 0, x < country_num) for x in stu_s.get('country')]))
# _solver.add(And([And(x >= 0, x < country_num) for x in stu_s.get('country')]))
stu_maj_domain = f""
_base_conditions.append(And([And(x >= 0, x < major_num) for x in stu_s.get('major')]))
# _solver.add(And([And(x >= 0, x < major_num) for x in stu_s.get('major')]))
coun_1_stu = f"每个国家只能有一个学生"
_base_conditions.append(gen_event_count_condition(stu_s.get("country"), 'distinct'))
# _solver.add(gen_event_count_condition(stu_s.get("country"), 'distinct'))
maj_1_stu = f"每个专业只能有一个学生"
_base_conditions.append(gen_event_count_condition(stu_s.get("major"), 'distinct'))
# _solver.add(gen_event_count_condition(stu_s.get("major"), 'distinct'))


_extra_conditions = []
_num = randint(student_num // 2, student_num)
config["stu_maj_cond"] = {"domain": _num}
stu_maj_cond = ''
_pool_len = [len(students), len(majors), len(['eq', 'neq'])]
_pool_amount = [1 for _ in range(len(_pool_len))]
_pool_indices, _pool_indices_str = generate_random_indices(_pool_len, _pool_amount, _num)
config["stu_maj_cond"]["pool"] = _pool_indices_str
_pool_sources = [students, majors, ['eq', 'neq']]
_pool_vals = [[[list(src)[idx] for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
for _index, _sym in enumerate(_pool_vals):

    _sym = [item[0] for item in _sym]
    _ind = [item[0] for item in _pool_indices[_index]]
    _extra_conditions.append(stu_s[_sym[0]].get('major') == _ind[1] if _sym[2] == 'eq' else stu_s[_sym[0]].get('major') != _ind[1])
    stu_maj_cond += f"{students[_ind[0]]}{'是' if _sym[2] == 'eq' else '不是'}学{majors[_ind[1]]}的；"
_num = randint(student_num // 2, student_num)
config["stu_coun_cond"] = {"domain": _num}
stu_coun_cond = ''
_pool_len = [len(students), len(countries), len(['eq', 'neq'])]
_pool_amount = [1 for _ in range(len(_pool_len))]
_pool_indices, _pool_indices_str = generate_random_indices(_pool_len, _pool_amount, _num)
config["stu_coun_cond"]["pool"] = _pool_indices_str
_pool_sources = [students, countries, ['eq', 'neq']]
_pool_vals = [[[list(src)[idx] for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
for _index, _sym in enumerate(_pool_vals):

    _sym = [item[0] for item in _sym]
    _ind = [item[0] for item in _pool_indices[_index]]
    _extra_conditions.append(stu_s[_sym[0]].get('country') == _ind[1] if _sym[2] == 'eq' else stu_s[_sym[0]].get('country') != _ind[1])
    stu_coun_cond += f"{students[_ind[0]]}{'是' if _sym[2] == 'eq' else '不是'}来自{countries[_ind[1]]}；"
_num = randint(student_num // 2, student_num)
config["maj_coun_cond"] = {"domain": _num}
maj_coun_cond = ''
_pool_len = [len(majors), len(countries), len(['eq', 'neq'])]
_pool_amount = [1 for _ in range(len(_pool_len))]
_pool_indices, _pool_indices_str = generate_random_indices(_pool_len, _pool_amount, _num)
config["maj_coun_cond"]["pool"] = _pool_indices_str
_pool_sources = [majors, countries, ['eq', 'neq']]
_pool_vals = [[[list(src)[idx] for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
for _index, _sym in enumerate(_pool_vals):

    _sym = [item[0] for item in _sym]
    _ind = [item[0] for item in _pool_indices[_index]]
    _extra_conditions.append([Implies(stu_s[sname].get('major') == _ind[0], stu_s[sname].get('country') != _ind[1]) for sname in students])
    maj_coun_cond += f"学{_sym[0]}的{'是' if _sym[2] == 'eq' else '不是'}来自{_sym[1]}；"

# _solver.add(*_base_conditions, *_extra_conditions)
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
ans = ''
q1 = f"以上条件成立，以下哪项为真？" + '\n'
opt_num = 4

_init = [students, range(major_num)]
_amount = [student_num, major_num]
_satisfied_configs, _unsatisfied_configs, _satisfied, _unsatisfied = find_required_event_groups(_init, _solutions, fact = 'equal', cond = 'any', event_num = _amount, true_num = student_num, filter_criteria = "lambda e: _model[stu_s[e[0]].get('major').decl()] == e[1]", env = globals())

_satisfied_index = sample(list(range(len(_satisfied))), 1)[0]
_unsatisfied_index = sample(list(range(len(_unsatisfied))), opt_num - 1)
_satisfied = _satisfied[_satisfied_index]
_unsatisfied = [_unsatisfied[i] for i in _unsatisfied_index]
_satisfied_configs = _satisfied_configs[_satisfied_index]
_unsatisfied_configs = [_unsatisfied_configs[i] for i in _unsatisfied_index]
_ans_index = randint(0, opt_num - 1)
_opts = _unsatisfied[:_ans_index] + [_satisfied] + _unsatisfied[_ans_index:]
_configs = _unsatisfied_configs[:_ans_index] + [_satisfied_configs] + _unsatisfied_configs[_ans_index:]
config["q1"] = _configs
for _index, _opt in enumerate(_opts):
    print(_opt)
    q1 += chr(_index + 65) + '. ' + f"{','.join([_opt[0][i] + '学' + majors[_opt[1][i]] for i in range(student_num)])}" + '\n'
ans += chr(_ans_index + 65) + '\n' 
query += "1. " + q1


problem = f"""{'， '.join(students)} {student_num}个学生来自{'， '.join(countries)}，其中一个学{'，一个学'.join(majors)}。已知：{stu_maj_cond}{stu_coun_cond}{maj_coun_cond}。{q1}"""
print(problem)