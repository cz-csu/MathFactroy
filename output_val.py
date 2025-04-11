from z3 import *
from random import randint, uniform, sample
from itertools import product
from utils import *
from collections.abc import Iterable
import re
_solver = Solver()
INDEX_PATTERN = re.compile(r'^__(\d+)__$')
config = {'patient_num': 4, 'doctor_num': 3, 'genders': [True, True, False, False], 'is_adult': [False, True, True, True], 'e1': {'domain': 2, 'pool': [[['__2__'], ['__0__']], [['__1__'], ['__0__']]]}, 'e2': {'domain': 1, 'pool': [[['__1__']]]}, 'q1': [((0,), (1,)), ((0,), (0,)), ((1,), (2,)), ((3,), (1,))], 'q2': [((2, 3), (0,)), ((0, 1), (0,)), ((0, 3), (0,)), ((0, 3), (1,))], 'q3': [((1,), (0,), (0,)), ((0,), (1,), (0,)), ((2,), (0,), (0,)), ((1,), (1,), (1,))]}
patient_num = config["patient_num"]
doctor_num = config["doctor_num"]
genders = config["genders"]
is_adult = config["is_adult"]


patients = generate_letters(patient_num)
doctors = generate_letters(doctor_num)
males = [a for a, b in zip(patients, genders) if not b]
children = [a for a, b in zip(patients, is_adult) if b]


patient_s = CustomSym("patient_s", {"patients": patients}, ["gender", "is_adult", "doctor"], ["bool", "bool", "int"], "None")




_base_conditions = []
doctor_domain = f"None"
_base_conditions.append(And([And(patient_s[p].get('doctor') >= 0, patient_s[p].get('doctor') < doctor_num) for p in patients]))
two_patients_at_most_per_doctor = f"None"
_base_conditions.append(And([Sum([If(x == d, 1, 0) for x in patient_s.get('doctor')]) <= 2 for d in range(doctor_num)]))
set_genders = f"None"
_base_conditions.append([patient_s[p].get('gender') == g for p, g in zip(patients, genders)])
set_is_adult = f"None"
_base_conditions.append([patient_s[p].get('is_adult') == i for p, i in zip(patients, is_adult)])


_extra_conditions = []
_num = config["e1"]["domain"]
_pool_indices = config["e1"]["pool"]
_pool_sources = [range(doctor_num), [False, True]]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
e1 = CustomCond(domain=_num, data=_pool_vals)
for _index, _sym in enumerate(_pool_vals):

    _sym = [item[0] for item in _sym]
    _ind = [item[0] for item in _pool_indices[_index]]
    _ind = [int(m.group(1)) if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in _ind]
    _extra_conditions.append([Implies(patient_s[p].get('gender') != _sym[1], patient_s[p].get('doctor') != _sym[0]) for p in patients])
    e1.desc += f"{doctors[_sym[0]]}只负责治疗{'男' if _sym[1] else '女'}性患者；"
_num = config["e2"]["domain"]
_pool_indices = config["e2"]["pool"]
_pool_sources = [range(doctor_num)]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
e2 = CustomCond(domain=_num, data=_pool_vals)
for _index, _sym in enumerate(_pool_vals):

    _sym = [item[0] for item in _sym]
    _ind = [item[0] for item in _pool_indices[_index]]
    _ind = [int(m.group(1)) if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in _ind]
    _extra_conditions.append(Sum([If(patient_s[p].get('doctor') == _sym[0], 1, 0) for p in patients]) == 1)
    e2.desc += f"{doctors[_sym[0]]}只负责1名患者的治疗工作；"
e3 = CustomCond(desc = f"如果某名医生负责治疗1名儿童患者，那么他必须负责与这个患儿性别相同的 1名成人患者的治疗工作；")
_extra_conditions.append(And([Implies(And(patient_s[p].get('is_adult') == False, patient_s[p].get('doctor') == d), Or([And(patient_s[p2].get('is_adult') == True, patient_s[p2].get('doctor') == d, patient_s[p2].get('gender') == patient_s[p].get('gender')) for p2 in patients])) for d in range(doctor_num) for p in patients]))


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
q1 = CustomCond(desc=f"根据上面的条件，以下哪项肯定为真？" + '\n')

_init = [patients, range(doctor_num)]
_amount = [1, 1]
_satisfied_configs, _unsatisfied_configs, _satisfied, _unsatisfied = find_required_event_groups(_init, _solutions, "get_value(_model, patient_s[_opt[0][0]].get('doctor')) == _opt[1][0]", cond = "all", event_num = _amount, init_cond = None, env = globals())

_config_opts = config["q1"]
res = ""
for _index, _opt in enumerate(_config_opts):
	if _opt in _satisfied_configs:
		res += chr(_index + 65)
print(res)
_opts = [list(list(_init[i][idx] for idx in _source) for i, _source in enumerate(_opt)) for _opt in _config_opts]
for _index, _opt in enumerate(_opts):
	q1.desc += chr(_index + 65) + '. ' + f"{_opt[0][0]}由{doctors[_opt[1][0]]}负责治疗" + '\n'
query += "1. " + q1.desc
q2 = CustomCond(desc=f"根据上面的条件，以下哪项可能为真？" + '\n')

_init = [patients, range(doctor_num)]
_amount = [2, 1]
_satisfied_configs, _unsatisfied_configs, _satisfied, _unsatisfied = find_required_event_groups(_init, _solutions, "get_value(_model, patient_s[_opt[0][0]].get('doctor')) == _opt[1][0] and get_value(_model, patient_s[_opt[0][1]].get('doctor')) == _opt[1][0]", cond = "any", event_num = _amount, init_cond = None, env = globals())

_config_opts = config["q2"]
res = ""
for _index, _opt in enumerate(_config_opts):
	if _opt in _satisfied_configs:
		res += chr(_index + 65)
print(res)
_opts = [list(list(_init[i][idx] for idx in _source) for i, _source in enumerate(_opt)) for _opt in _config_opts]
for _index, _opt in enumerate(_opts):
	q2.desc += chr(_index + 65) + '. ' + f"{_opt[0][0]}和{_opt[0][1]}由{doctors[_opt[1][0]]}负责治疗" + '\n'
query += "2. " + q2.desc
q3 = CustomCond(desc=f"根据题干，以下哪一项肯定为真？" + '\n')

_init = [range(doctor_num), [False, True], [False, True]]
_amount = [1, 1, 1]
_satisfied_configs, _unsatisfied_configs, _satisfied, _unsatisfied = find_required_event_groups(_init, _solutions, "sum([get_value(_model, patient_s[p].get('doctor')) == _opt[0][0] and get_value(_model, patient_s[p].get('gender')) == _opt[1][0] for p in patients]) >= 1 if _opt[2][0] else sum([get_value(_model, patient_s[p].get('doctor')) == _opt[0][0] and get_value(_model, patient_s[p].get('is_adult')) == _opt[1][0] for p in patients]) >= 1", cond = "all", event_num = _amount, init_cond = None, env = globals())

_config_opts = config["q3"]
res = ""
for _index, _opt in enumerate(_config_opts):
	if _opt in _satisfied_configs:
		res += chr(_index + 65)
print(res)
_opts = [list(list(_init[i][idx] for idx in _source) for i, _source in enumerate(_opt)) for _opt in _config_opts]
for _index, _opt in enumerate(_opts):
	q3.desc += chr(_index + 65) + '. ' + f"{(doctors[_opt[0][0]] + '至少负责治疗一名' + ('男' if _opt[1][0] else '女') + '性患者') if _opt[2][0] else (doctors[_opt[0][0]] + '至少负责治疗一名' + ('成年' if _opt[1][0] else '儿童') + '患者')}" + '\n'
query += "3. " + q3.desc


problem = f"""有{patient_num}名心脏病患者{','.join(patients)}要分配给{doctor_num}名医生负责治疗，他们是{','.join(doctors)}。每名患者只能由1位医生负责，每位医生最多负责两名患者的治疗。患者中{','.join(children)}是儿童，其余{patient_num - len(children)}个是成年人；{','.join(males)}是男性，其余{patient_num - len(males)}人是女性。以下条件必须满足：{e1} {e2} {e3} {query}"""
print(problem)