from itertools import product
from random import randint, uniform
from model.template import PuzzleTemplate
import json, os
import argparse

def ext(s):
    """
    在s前后加空格以适应f" " "环境
    """
    return ('\"' if s[0] == '\"' else '') + s + ('\"' if s[-1] == '\"' else '')

symlist = {}
def init_program():
    global symlist 
    symlist = {}
    exec("from random import randint, uniform\n", symlist)
    p = """# -*- coding: utf-8 -*-
from z3 import *
from random import randint, uniform, sample, choice
import itertools
from utils import *
from collections.abc import Iterable
import re
import os
import sys
set_option(timeout=15000)
INDEX_PATTERN = re.compile(r'^__(\d+)__$')
"""
    return p + "config = {}\n", p + "config = __config__\n"

def resolve_rand(domain_str: str, isint: bool):
    domain_data = domain_str[1:-1].split(',')
    if isint:
        exec(f"a = randint(int({eval(domain_data[0], symlist)}), int({eval(domain_data[1], symlist)}))", symlist)
        return symlist["a"]
    else:
        exec(f"a = uniform({eval(domain_data[0], symlist)}, {eval(domain_data[1], symlist)})", symlist)
        return symlist["a"]
     
def process_defined_vars(Dict: dict):
    codegen = ""
    codeval = ""
    for var in Dict:
        # val = resolve_rand(Dict[var]["domain"], Dict[var]["type"] == "int")
        if Dict[var]["formula"]:
            if 'generate_random_list' in Dict[var]["formula"]:
                codegen += "set_local_context(locals())\n"
            codegen += f"{var} = {Dict[var]['formula']}\n"
        else:
            codegen += f"{var} = randint({Dict[var]['domain'][1:-1]})\n"
        codegen += f"config[\"{var}\"] = {var}\n"
        codeval += f"{var} = config[\"{var}\"]\n"
    return codegen + '\n\n', codeval + '\n\n'



def process_custom_operator(Dict: dict):
    # res = ""
    # for func in Dict:
    #     res += f"def {func}:\n"
    #     lines = Dict[func].split('\n')
    #     for line in lines:
    #         res += '\t' + line
    # return res + '\n\n'
    def is_valid_path(path_str):
        try:
            _ = os.path.normpath(path_str)
            return True
        except (TypeError, AttributeError):
            return False
    
    res = ""
    for var in Dict:
        if is_valid_path(Dict[var]):
            if os.path.exists(Dict[var]):
                _dirname = os.path.dirname(Dict[var])
                _basename = os.path.basename(Dict[var]).split('.')[0]
                res += f"sys.path.append(\"{_dirname}\")\nfrom {_basename} import {var}\n"
                continue
            # else:
            #     print(f"Warning: Path '{Dict[var]}' does not exist and will be parsed as a function.")
        res += f"{var} = {Dict[var]}\n"
    return res + '\n\n', res + '\n\n'

def process_derived_vars(Dict: dict):
    codegen = ""
    codeval = ""
    for var in Dict:
        if 'generate_random_list' in Dict[var]:
            codegen += "set_local_context(locals())\n"
            codeval += "set_local_context(locals())\n"
        codegen += f"{var} = {Dict[var]}\n"
        codegen += f"config[\"{var}\"] = {var}\n"
        codeval += f"{var} = config[\"{var}\"]\n"
    return codegen + '\n\n', codeval + '\n\n'


def process_defined_symbols(Dict: dict):
    res = ""
    for sym in Dict:
        if 'init' in Dict[sym]:
            types = Dict[sym]["type"]
            type_text = '[' + ', '.join([f"\"{item}\"" for item in types]) + ']' if isinstance(types, list) else f"\"{types}\""
            descs = Dict[sym]["desc"]
            desc_text = '[' + ', '.join([f"\"{item}\"" for item in descs]) + ']' if isinstance(descs, list) else f"\"{descs}\""
            init = Dict[sym]['init']
            init_text = '{' + ', '.join([f"\"{s}\": {s}" for s in init]) + '}'
            attr = Dict[sym]['attr']
            attr_text = None if attr is None else '[' + ', '.join([f"\"{item}\"" for item in attr]) + ']'
            # res += f"{var} = {{{type_text}(str(item)) for item in {Dict[var]['init'][1:-1] if len(init) == 1 else 'product(' + Dict[var]['init'][1:-1] + ')'}}}\n"

            res += f"{sym} = CustomSym(\"{sym}\", {init_text}, {attr_text}, {type_text}, {desc_text})\n"
        # elif 'type' in Dict[sym]:
        #     if 'formula' in Dict[sym]:
        #         print(f"Warning: The 'formula' field of symbol {sym} is ignored.")
        #     if Dict[sym]["type"] not in ["int", "bool", "real"]:
        #         raise Exception(f"{sym}: Type {Dict[sym]["type"]} is not supported")
        #     type_text = "Int" if Dict[sym]["type"] == 'int' else "Bool" if Dict[sym]["type"] == 'bool' else 'Real'
        #     res += f"{sym} = {type_text}(\"{sym}\")\n"
        # elif 'formula' in Dict[sym]:
        #     res += f"{sym} = {Dict[sym]['formula']}\n"
        # else:
        #     raise Exception(f"Error: Failed to parse {sym}")

    return res + '\n\n', res + '\n\n'

def process_derived_symbols(Dict: dict):
    codegen = ""
    codeval = ""
    if Dict is None:
        return codegen, codeval
    for sym in Dict:
        if "total" in Dict[sym] and "templates" in Dict[sym]:
            tmp_code = process_multiple_derived_symbols(sym, Dict[sym])
        else:
            tmp_code = process_single_derived_symbols(sym, Dict[sym])
        codegen += tmp_code[0]
        codeval += tmp_code[1]
    return codegen, codeval

def process_multiple_derived_symbols(sym: str, templates: str):
    codegen = ""
    codeval = ""
    if templates is None:
        return codegen, codeval
    codegen += f"""
_total = {templates["total"]}
_num_of_templates = {len(templates["templates"])}
_pool_domain = generate_random_list(_num_of_templates, "int", [0, _total], [f"lambda l: sum(l) == {{_total}}"])
config["{sym}"] = {{"pool_domain": _pool_domain, "pool": []}}
_index = 0
{sym} = []
_desc = []
"""
    codeval += f"""
_pool_domain = config["{sym}"]["pool_domain"]
_index = 0
{sym} = []
_desc = []
"""
    for i, template in enumerate(templates["templates"]):
        codegen += f"""
# Generate Symbols for Template #{i}
_domain = _pool_domain[{i}]
_domain_cond = {template['domain_cond']}
_dim = {template['dim']}
_dim_cond = {template['dim_cond']}
_custom_cond = {template['custom_cond']}
_pool_len = [{', '.join('len(' + str(i) + ')' for i in template['init'])}]
_pool_amount = [{', '.join(str(i) for i in template['amount']) if template["amount"] else "1 for _ in range(len(_pool_len))"}]
_pool_indices, _pool_indices_str = generate_random_indices(_pool_len, _pool_amount, _domain, domain_cond=_domain_cond, dim=_dim, dim_cond=_dim_cond, custom_cond=_custom_cond, order={template['order']}, init_cond={template['init_cond']}, env=globals())
config["{sym}"]["pool"].append(_pool_indices_str)
_pool_sources = [{', '.join(template['init'])}]
"""
        if template['dim'] == 1:
            codegen += f"""
_pool_vals = [[[list(src)[idx] for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
for _sym in _pool_vals:
    {'_sym = [item[0] for item in _sym]' if not template['amount'] else ''}
    set_local_context(locals())
    _s = {template['formula']}
    _d = f\"\"\"{ext(template['desc'])}\"\"\"
    {sym}.append(_s)
    _desc.append(_d)
    _index += 1
    store_sym_config(_s, {{"desc": _d, "data": _sym}})
"""
            codeval += f"""
# Generate Symbols for Template #{i}
_domain = _pool_domain[{i}]
_pool_indices = config["{sym}"]["pool"][{i}]
_pool_sources = [{', '.join(template['init'])}]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
for _sym in _pool_vals:
    {'_sym = [item[0] for item in _sym]' if not template['amount'] else ''}
    set_local_context(locals())
    _s = {template['formula']}
    _d = f\"\"\"{ext(template['desc'])}\"\"\"
    {sym}.append(_s)
    _desc.append(_d)
    _index += 1
    store_sym_config(_s, {{"desc": _d, "data": _sym}})
"""
        else:
            codegen += f"""
_pool_vals = [[[[list(src)[idx] for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, _idx_dim) ] for _idx_dim in _idx_domain] for _idx_domain in _pool_indices ]
for _pool_vals_domain in _pool_vals:
    _ss = []
    _dd = []
    for _sym in _pool_vals_domain:
        {'_sym = [item[0] for item in _sym]' if not template['amount'] else ''}
        set_local_context(locals())
        _s = {template['formula']}
        _d = f\"\"\"{ext(template['desc'])}\"\"\"
        _ss.append(_s)
        _dd.append(_d)
        store_sym_config(_s, {{"desc": _d, "data": _sym}})
    {sym}.append(_ss)
    _desc.append(_dd)
    _index += 1
"""
            codeval += f"""
# Generate Symbols for Template #{i}
_domain = _pool_domain[{i}]
_pool_indices = config["{sym}"]["pool"]["{i}"]
_pool_sources = [{', '.join(template['init'])}]
_pool_vals = [[[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, _idx_dim) ] for _idx_dim in _idx_domain ] for _idx_domain in _pool_indices ]
for  _index, _pool_vals_domain in enumerate(_pool_vals):
    _ss = []
    _dd = []
    for _sym in _pool_vals_domain:
        {'_sym = [item[0] for item in _sym]' if not template['amount'] else ''}
        set_local_context(locals())
        _s = {template['formula']}
        _d = f\"\"\"{ext(template['desc'])}\"\"\"
        _ss.append(_s)
        _dd.append(_d)
        store_sym_config(_s, {{"desc": _d, "data": _sym}})
    {sym}.append(_ss)
    _desc.append(_dd)
    _index += 1
"""

    codegen += f"""
store_sym_config({sym}, {{"desc": _desc, "data": _pool_vals}})
"""
    codeval += f"""
store_sym_config({sym}, {{"desc": _desc, "data": _pool_vals}})
"""
    return codegen, codeval

def process_single_derived_symbols(sym: str, template: str):
    codegen = ""
    codeval = ""
    if template is None:
        return codegen, codeval

    # 随机化参数
    codegen += f"""
_domain = {template['domain']}
_domain_cond = {template['domain_cond']}
_dim = {template['dim']}
_dim_cond = {template['dim_cond']}
_custom_cond = {template['custom_cond']}
_pool_len = [{', '.join('len(' + str(i) + ')' for i in template['init'])}]
"""
    if template['amount']:
        codegen += f"_pool_amount = [{', '.join(str(i) for i in template['amount'])}]\n"
    else:
        codegen += f"_pool_amount = [1 for _ in range(len(_pool_len))]\n"
    codegen += f"""
_pool_indices, _pool_indices_str = generate_random_indices(_pool_len, _pool_amount, _domain, domain_cond=_domain_cond, dim=_dim, dim_cond=_dim_cond, custom_cond=_custom_cond, order={template['order']}, init_cond={template['init_cond']}, env=globals())
config["{sym}"] = {{"pool": _pool_indices_str}}
_pool_sources = [{', '.join(template['init'])}]
{sym} = []
_desc = []
"""
    if template['dim'] == 1:
        codegen += f"""
_pool_vals = [[[list(src)[idx] for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
for _index, _sym in enumerate(_pool_vals):
    {'_sym = [item[0] for item in _sym]' if not template['amount'] else ''}
    set_local_context(locals())
    _s = {template['formula']}
    _d = f\"\"\"{ext(template['desc'])}\"\"\"
    {sym}.append(_s)
    _desc.append(_d)
store_sym_config({sym}, {{\"desc\": _desc, \"data\": _pool_vals}})
for _index, _sym in enumerate({sym}):
    store_sym_config(_sym, {{\"desc\": _desc[_index], \"data\": _pool_vals[_index]}})
"""
        codeval += f"""
_domain = {template['domain']}
_pool_indices = config[\"{sym}\"][\"pool\"]
_pool_sources = [{', '.join(template['init'])}]
_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]
{sym} = []
_desc = []
for _index, _sym in enumerate(_pool_vals):
    {'_sym = [item[0] for item in _sym]' if not template['amount'] else ''}
    set_local_context(locals())
    _s = {template['formula']}
    _d = f\"\"\"{ext(template['desc'])}\"\"\"
    {sym}.append(_s)
    _desc.append(_d)
store_sym_config({sym}, {{\"desc\": _desc, \"data\": _pool_vals}})
for _index, _sym in enumerate({sym}):
    store_sym_config(_sym, {{\"desc\": _desc[_index], \"data\": _pool_vals[_index]}})
"""
    else:
        codegen += f"""
_pool_vals = [[[[list(src)[idx] for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, _idx_dim) ] for _idx_dim in _idx_domain] for _idx_domain in _pool_indices ]
for  _index, _pool_vals_domain in enumerate(_pool_vals):
    _ss = []
    _dd = []
    for _sym in _pool_vals_domain:
        {'_sym = [item[0] for item in _sym]' if not template['amount'] else ''}
        set_local_context(locals())
        _s = {template['formula']}
        _d = f\"\"\"{ext(template['desc'])}\"\"\"
        _ss.append(_s)
        _dd.append(_d)
    {sym}.append(_ss)
    _desc.append(_dd)
store_sym_config({sym}, {{\"desc\": _desc, \"data\": _pool_vals}})
for _idx_domain, _sym_d in enumerate({sym}):
    for _idx_dim, _sym in enumerate(_sym_d):
        store_sym_config(_sym, {{\"desc\": _desc[_idx_domain][_idx_dim], \"data\": _pool_vals[_idx_domain][_idx_dim]}})
"""
        codeval += f"""
_domain = {template['domain']}
_pool_indices = config[\"{sym}\"][\"pool\"]
_pool_sources = [{', '.join(template['init'])}]
{sym} = []
_desc = []
_pool_vals = [[[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, _idx_dim) ] for _idx_dim in _idx_domain ] for _idx_domain in _pool_indices ]
for  _index, _pool_vals_domain in enumerate(_pool_vals):
    _ss = []
    _dd = []
    for _sym in _pool_vals_domain:
        {'_sym = [item[0] for item in _sym]' if not template['amount'] else ''}
        set_local_context(locals())
        _s = {template['formula']}
        _d = f\"\"\"{ext(template['desc'])}\"\"\"
        _ss.append(_s)
        _dd.append(_d)
    {sym}.append(_ss)
    _desc.append(_dd)
store_sym_config({sym}, {{\"desc\": _desc, \"data\": _pool_vals}})
for _idx_domain, _sym_d in enumerate({sym}):
    for _idx_dim, _sym in enumerate(_sym_d):
        store_sym_config(_sym, {{\"desc\": _desc[_idx_domain][_idx_dim], \"data\": _pool_vals[_idx_domain][_idx_dim]}})
"""

    
    return codegen + '\n\n', codeval + '\n\n'

def process_base_conditions(Dict: dict):
    res = ""
    res += "_base_conditions = []\n"
    res += "base_conditions = \"\"\n"
    for item in Dict:
        if Dict[item]['desc']:
            res += f"{item} = f\"{Dict[item]['desc']}\"\n"
        else:
            res += f"{item} = ''\n"
        res += f"base_conditions += {item}\n"
        res += f"_base_conditions.append({Dict[item]['formula']})\n"
    return res + '\n\n', res + '\n\n'

def process_extra_conditions(Dict: dict):
    codegen = ""
    codeval = ""
    codegen += "extra_conditions = \"\"\n"
    codeval += "extra_conditions = \"\"\n"
    codegen += "_extra_conditions = []\n"
    codeval += "_extra_conditions = []\n"
    for item in Dict:
        if Dict[item]['init'] is None:
            codegen += f"""{item} = CustomCond(desc = f\"{Dict[item]['desc']}\")
_extra_conditions.append({Dict[item]['formula']})
extra_conditions += ({item}.desc if {item}.desc else '')
"""
            codeval += f"""{item} = CustomCond(desc = f\"{Dict[item]['desc']}\")
_extra_conditions.append({Dict[item]['formula']})
extra_conditions += ({item}.desc if {item}.desc else '')
"""
            continue

        # 生成随机domain
        if Dict[item]['domain']:
            codegen += f"_num = randint({Dict[item]['domain'][1:-1]})\n"
        else:
            codegen += f"_num = 1\n"
        codegen += f"config[\"{item}\"] = {{\"domain\": _num}}\n"
        codeval += f"_num = config[\"{item}\"][\"domain\"]\n"
        # 生成随机下标
        codegen += f"_pool_len = [{', '.join('len(' + str(i) + ')' for i in Dict[item]['init'])}]\n"
        if Dict[item]['amount']:
            codegen += f"_pool_amount = [{', '.join(str(i) for i in Dict[item]['amount'])}]\n"
        else:
            codegen += f"_pool_amount = [1 for _ in range(len(_pool_len))]\n"
        codegen += f"_pool_indices, _pool_indices_str = generate_random_indices(_pool_len, _pool_amount, _num, domain_cond={Dict[item]['domain_cond']}, custom_cond={Dict[item]['custom_cond']}, env=globals())\n"
        codegen += f"config[\"{item}\"][\"pool\"] = _pool_indices_str\n"
        codeval += f"_pool_indices = config[\"{item}\"][\"pool\"]\n"
        codegen += f"_pool_sources = [{', '.join(Dict[item]['init'])}]\n"
        codeval += f"_pool_sources = [{', '.join(Dict[item]['init'])}]\n"
        codegen += "_pool_vals = [[[list(src)[idx] for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]\n"
        codeval += "_pool_vals = [[[list(src)[int(m.group(1))] if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in idx_tuple] for src, idx_tuple in zip(_pool_sources, item) ] for item in _pool_indices ]\n"
        codegen += f"{item} = CustomCond(domain=_num, data=_pool_vals)\n"
        codeval += f"{item} = CustomCond(domain=_num, data=_pool_vals)\n"

        codegen += f"""for _index, _sym in enumerate(_pool_vals):\n
    {'_sym = [item[0] for item in _sym]' if Dict[item]['amount'] is None else ''}
    {'_ind = [item[0] for item in _pool_indices[_index]]' if Dict[item]['amount'] is None else '_ind = _pool_indices[_index]'}
    _extra_conditions.append({Dict[item]['formula']})
    {item}.desc += f\"{Dict[item]['desc']}\"
extra_conditions += ({item}.desc if {item}.desc else '') + '; '
"""
        codeval += f"""for _index, _sym in enumerate(_pool_vals):\n
    {'_sym = [item[0] for item in _sym]' if Dict[item]['amount'] is None else ''}
    {'_ind = [item[0] for item in _pool_indices[_index]]' if Dict[item]['amount'] is None else '_ind = _pool_indices[_index]'}
    {'_ind = [int(m.group(1)) if (m := INDEX_PATTERN.match(str(idx))) else idx for idx in _ind]' if Dict[item]['amount'] is None else '_ind = [[int(m.group(1)) if (m := INDEX_PATTERN.match(str(idx))) else idx  for idx in item] for item in _ind]'}
    _extra_conditions.append({Dict[item]['formula']})
    {item}.desc += f\"{Dict[item]['desc']}\"
extra_conditions += ({item}.desc if {item}.desc else '') + '; '
"""
    return codegen + '\n\n', codeval + '\n\n'

def process_post_generation(Dict: dict, calc_solution=True):
    codegen = ""
    codeval = ""
    # 随机选取一个解，作为生成问题的基准
    codesol = """_solver = Solver()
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
"""
    codegen += codesol + """_sol_id = 0
config["_sol_id"] = _sol_id
_sol = _solutions[_sol_id] 
"""
    codeval += codesol + """_sol_id = config["_sol_id"]
_sol = _solutions[_sol_id]
"""
    # 对于post_gen_vars中的每个符号，代入目标解中的值
    codegen += "_post_gen_conditions = []\n"
    codeval += "_post_gen_conditions = []\n"
    codegen += "post_gen_conditions = \"\"\n"
    codeval += "post_gen_conditions = \"\"\n"
    if Dict["post_gen_vars"]:
        for sym, val in Dict["post_gen_vars"].items():
            codegen += f"""
{sym} = {val}
config["{sym}"] = {sym}
"""
            codeval += f"""
{sym} = config["{sym}"]
"""
    # 对于post_gen_condition中的每个条件，代入新问题
    if calc_solution:
        if Dict["post_gen_conditions"]:
            codesol2 = ""
            for item in Dict["post_gen_conditions"]:
                codesol2 += f"""
    {item} = f\"{Dict["post_gen_conditions"][item]['desc']}\"
    _post_gen_conditions.append({Dict["post_gen_conditions"][item]['formula']})
    post_gen_conditions += {item} + ';'
    """
            codegen += codesol2
            codeval += codesol2
                
        codesol3 = """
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
    """
        codegen += codesol3
        codeval += codesol3
    else:
        codesol3 = "_solver_size = 0\n"
        codegen += codesol3
        codeval += codesol3
    return codegen, codeval

def process_optimize(Dict: dict):
    codegen = ""
    codeval = ""
    optimize_type = Dict["type"]
    optimize_formula = Dict["formula"]
    codesol = f"""_solver = Optimize()
for cond in _base_conditions:
    _solver.add(cond)
for cond in _extra_conditions:
    _solver.add(cond)
_optimize_type = f\"{optimize_type}\"
_optimize_formula = {optimize_formula}
if _optimize_type == 'minimize':
    _solver.minimize(_optimize_formula)
else:
    _solver.maximize(_optimize_formula)
_solver_size = len(_solver.assertions())
_solutions = []
_value = None
# print(_solver)
if _solver.check() == sat:
    model = _solver.model()  # 获取当前解
    _solutions.append(model)  # 保存解
    _value = model.evaluate(_optimize_formula)
assert(len(_solutions) == 1)
_solutions = _solutions[0]
print(_solutions, _value)
"""
    codegen += codesol
    codeval += codesol
    codegen += "print(len(_solutions)) \n"
    return codegen, codeval
def process_query(Dict: dict):
    codegen = ""
    codeval = ""
    codegen += "query = ''\n"
    codeval += "query = ''\n"
    codegen += "ans = ''\n"
    codeval += "ans = ''\n"
    cnt = 0
    for q in Dict:
        cnt += 1
        codegen += f"{q} = CustomCond(desc=f\"{Dict[q]['desc']}\" + '\\n')\n"
        codeval += f"{q} = CustomCond(desc=f\"{Dict[q]['desc']}\" + '\\n')\n"
        
        if "init" in Dict[q]:
            # 生成随机数池
            codegen += f"""
_init = [{', '.join(Dict[q]['init'])}]
_amount = [{', '.join(Dict[q]['amount']) if Dict[q]['amount'] else ', '.join(['1' for i in range(len(Dict[q]['init']))])}]
_satisfied_configs, _unsatisfied_configs, _satisfied, _unsatisfied = find_required_event_groups(_init, _solutions, "{Dict[q]['opt_formula']}", cond = "{Dict[q]['cond']}", event_num = _amount, order = {Dict[q]['order']}, init_cond = {Dict[q]['init_cond']}, custom_cond = {Dict[q]['custom_cond']}, env = globals())\n
"""
            codeval += f"""
_init = [{', '.join(Dict[q]['init'])}]
_amount = [{', '.join(Dict[q]['amount']) if Dict[q]['amount'] else ', '.join(['1' for i in range(len(Dict[q]['init']))])}]
_satisfied_configs, _unsatisfied_configs, _satisfied, _unsatisfied = find_required_event_groups(_init, _solutions, "{Dict[q]['opt_formula']}", cond = "{Dict[q]['cond']}", event_num = _amount, order = {Dict[q]['order']}, init_cond = {Dict[q]['init_cond']}, custom_cond = {Dict[q]['custom_cond']}, env = globals())\n
"""
            # 生成选项
            if Dict[q]["query_type"] != "answer": # 如果是选择题
                if Dict[q]['select_type'] == True: # 问的是正确选项：1个正确项 + （opt_num - 1)个错误项
                    codegen += f"""
opt_num = {Dict[q]['opt_num']}
_satisfied_index = sample(list(range(len(_satisfied))), 1)[0]
_unsatisfied_index = sample(list(range(len(_unsatisfied))), opt_num - 1)
_satisfied = _satisfied[_satisfied_index]
_unsatisfied = [_unsatisfied[i] for i in _unsatisfied_index]
_satisfied_configs = _satisfied_configs[_satisfied_index]
_unsatisfied_configs = [_unsatisfied_configs[i] for i in _unsatisfied_index]
_ans_index = randint(0, opt_num - 1)
_opts = _unsatisfied[:_ans_index] + [_satisfied] + _unsatisfied[_ans_index:]
_configs = _unsatisfied_configs[:_ans_index] + [_satisfied_configs] + _unsatisfied_configs[_ans_index:]
config["{q}"] = _configs
"""
                    codeval += f"""
_config_opts = config[\"{q}\"]
_ans_index = ""
for _index, _opt in enumerate(_config_opts):
    if _opt in _satisfied_configs:
        _ans_index = chr(_index + 65)
_opts = [list(list(_init[i][idx] for idx in _source) for i, _source in enumerate(_opt)) for _opt in _config_opts]
"""
                else: # 问的是错误选项：1个错误项 + （opt_num - 1)个正确项
                    codegen += f"""
opt_num = {Dict[q]['opt_num']}
_satisfied_index = sample(list(range(len(_satisfied))), opt_num - 1)
_unsatisfied_index = sample(list(range(len(_unsatisfied))), 1)[0]
_satisfied = [_satisfied[i] for i in _satisfied_index]
_unsatisfied = _unsatisfied[_unsatisfied_index] 
_satisfied_configs = [_satisfied_configs[i] for i in _satisfied_index]
_unsatisfied_configs = _unsatisfied_configs[_unsatisfied_index]
_ans_index = randint(0, opt_num - 1)
_opts = _satisfied[:_ans_index] + [_unsatisfied] + _satisfied[_ans_index:]
_configs = _satisfied_configs[:_ans_index] + [_unsatisfied_configs] + _satisfied_configs[_ans_index:]
config["{q}"] = _configs
"""
                    codeval += f"""
_config_opts = config[\"{q}\"]
_ans_index = ""
for _index, _opt in enumerate(_config_opts):
    if _opt in _unsatisfied_configs:
        _ans_index = chr(_index + 65)
_opts = [list(list(_init[i][idx] for idx in _source) for i, _source in enumerate(_opt)) for _opt in _config_opts]
"""
            else: # 如果是问答题
                if Dict[q]['select_type'] == True: # 问的是正确选项
                    codegen += f"_opts = _satisfied\n"
                    codeval += f"_opts = _satisfied\n"
                    codegen += f"assert(len(_satisfied) > 0)\n"
                    codeval += f"assert(len(_satisfied) > 0)\n"
                else: # 问的是错误选项
                    codegen += f"_opts = _unsatisfied\n"
                    codeval += f"_opts = _unsatisfied\n"
                    codegen += f"assert(len(_unsatisfied) > 0)\n"
                    codeval += f"assert(len(_unsatisfied) > 0)\n"
                if "max_answer_num" in Dict[q] and Dict[q]["max_answer_num"] is not None:
                    codegen += f"assert(len(_opts) <= {Dict[q]['max_answer_num']})\n"

            # 生成选项文本
            if Dict[q]["query_type"] != "answer": # 如果是选择题
                codegen += f"""
_opt_text = []
for _index, _opt in enumerate(_opts):
    _opt_text.append(chr(_index + 65) + '. ' + f\"{Dict[q]['opt_text']}\")
{q}.desc += '\\n'.join(_opt_text) + '\\n'
"""
                codeval += f"""
_opt_text = []
for _index, _opt in enumerate(_opts):
    _opt_text.append(chr(_index + 65) + '. ' + f\"{Dict[q]['opt_text']}\")
{q}.desc += '\\n'.join(_opt_text) + '\\n'
"""
            else: # 如果是问答题
                codegen += f"""
_opt_text = []
for _index, _opt in enumerate(_opts):
    _opt_text.append(f\"{Dict[q]['opt_text']}\")
"""
                codeval += f"""
_opt_text = []
for _index, _opt in enumerate(_opts):
    _opt_text.append(f\"{Dict[q]['opt_text']}\")
"""

            codegen += f"query += \"{cnt}. \" + {q}.desc + '\\n'\n"
            codeval += f"query += \"{cnt}. \" + {q}.desc + '\\n'\n"

            # 生成答案
            if Dict[q]["query_type"] != "answer": # 如果是选择题
                codegen += f"ans += chr(_ans_index + 65) + '\\n'\n"
                codeval += f"ans += _ans_index + '\\n'\n"
            else: # 如果是问答题
                codegen += f"ans += str({Dict[q]['ans_text']})\n" if Dict[q]['ans_text'] else f"ans += '\\n'.join(_opt_text) + '\\n'\n"
                codeval += f"ans += str({Dict[q]['ans_text']})\n" if Dict[q]['ans_text'] else f"ans += '\\n'.join(_opt_text) + '\\n'\n"

    
        else:
            codegen += f"""
query += \"{cnt}. \" + {q}.desc
_ans = {Dict[q]['ans_formula']}
assert({Dict[q]['ans_assertion']})
ans += str({Dict[q]['ans_text']}) + \'\\n\'
"""
            codeval += f"""
query += \"{cnt}. \" + {q}.desc
_ans = {Dict[q]['ans_formula']}
assert({Dict[q]['ans_assertion']})
ans += str({Dict[q]['ans_text']}) + \'\\n\'
"""
    codeval += f"print(ans)\n"
    return codegen + '\n\n', codeval + '\n\n'


def translator(spec: dict):
    codegen, codeval = init_program() # the result program
    
    # process defined_vars
    if 'defined_vars' in spec:
        res = process_defined_vars(spec['defined_vars'])
        codegen += res[0]
        codeval += res[1]
    
    # process custom operator
    # if 'custom_operator' in spec :
    if spec.get('custom_operator'):
        res = process_custom_operator(spec['custom_operator'])
        codegen += res[0]
        codeval += res[1]

    # process derived vars
    if 'derived_vars' in spec:
        res = process_derived_vars(spec['derived_vars'])
        codegen += res[0]
        codeval += res[1]

    # process defined symbols
    if 'defined_symbols' in spec:
        res = process_defined_symbols(spec['defined_symbols'])
        codegen += res[0]
        codeval += res[1]

    # process derived symbols
    if 'derived_symbols' in spec:
        res = process_derived_symbols(spec['derived_symbols'])
        codegen += res[0]
        codeval += res[1]

    # process base conditions
    if 'base_conditions' in spec:
        res = process_base_conditions(spec['base_conditions'])
        codegen += res[0]
        codeval += res[1]

    # process extra conditions
    if 'extra_conditions' in spec:
        res = process_extra_conditions(spec['extra_conditions'])
        codegen += res[0]
        codeval += res[1]

    if spec['post_generation']:
        res = process_post_generation(spec['post_generation'], calc_solution=spec['calc_solution'])
        codegen += res[0]
        codeval += res[1]
    elif spec['optimize']:
        res = process_optimize(spec['optimize'])
        codegen += res[0]
        codeval += res[1]
    elif spec['calc_solution']:
        codesol = f"""_solver = Solver()
for cond in _base_conditions:
    _solver.add(cond)
for cond in _extra_conditions:
    _solver.add(cond)
_solver_size = len(_solver.assertions())
_solutions = []
while _solver.check() == sat:
    model = _solver.model()  # 获取当前解
    _solutions.append(model)  # 保存解
    if(len(_solutions) > {spec['max_solution']}):
        print("Too many solutions")
        raise Exception("too many solutions")
    
    # 添加排除条件：排除当前解的所有变量赋值
    block = []
    for var in model:
        block.append(var() != model[var])  # 对每个变量添加反向约束
    _solver.add(Or(block))  # 要求至少有一个变量与当前解不同
assert(len(_solutions) > 0)
"""
        codegen += codesol
        codeval += codesol
        codegen += "print(len(_solutions)) \n"
        # if spec["assert_one_solution"]:
        #     codegen += "assert(len(_solutions) == 1)\n"
        #     codeval += "assert(len(_solutions) == 1)\n"
    else:
        codesol = "_solver_size = 0\n"
        codegen += codesol
        codeval += codesol

    # process query
    if 'defined_vars' in spec:
        res = process_query(spec['query'])
        codegen += res[0]
        codeval += res[1]

    codegen += f"problem = f\"\"\"{spec['desc']}\"\"\"\n"

    codegen += f"print(problem)\n"

    codegen += f"print(ans)"

    codeval += f"problem = f\"\"\"{spec['desc']}\"\"\"\n"

    codeval += f"print(problem)\n"

    codeval += f"print(ans)"

    # with open("output.py", "w", encoding='utf-8') as fp:
    #     fp.write(codegen)
    
    return codegen, codeval


def process(puzzle_template, mode):
    codegen, codeval = translator(puzzle_template)
    #   print(code)

    # for debug
    if '-t' in mode:
        with open("output.py", "w", encoding="utf-8") as output_file:
            output_file.write(codegen)

    symlist_code = {}
    #   print(config)
    exec(codegen, symlist_code)
    config = symlist_code['config']
    codeval = codeval.replace("__config__", str(config))
    if '-t' in mode:
        with open("output_val.py", "w", encoding="utf-8") as output_file:
            output_file.write(codeval)
        with open("config.json", "w", encoding="utf-8") as output_file:
            output_file.write(json.dumps(config, ensure_ascii=False))
    problem = symlist_code["problem"]
    answer = symlist_code["ans"]
    sym_num = 0
    for var in puzzle_template["defined_symbols"]:
        sym_num += len(symlist_code[var])
    sym_type = list(set(
        item 
        for v in puzzle_template["defined_symbols"].values() 
        for item in (v["type"] if isinstance(v["type"], list) else [v["type"]])
    ))
    cond_num = int(symlist_code["_solver_size"])
    return {
        "problem": problem,
        "answer": answer,
        "solution": codeval,
        "parameters": {
            "cond_num": cond_num,
            "sym_num": sym_num,
            "sym_type":  sym_type,
            **({"opt_solution": str(symlist_code['_solutions'])} if puzzle_template["optimize"] is not None else {})
        },
        "config": config
    }


def repeat_process(puzzle_spec_path, output_path, new_puzzles_num=100, mode = "-t"):
    
    puzzle_template = None
    try:
        with open(puzzle_spec_path, "r", encoding="utf-8") as file:
            content = file.read()
            puzzle_template = PuzzleTemplate.model_validate_json(content)
            # puzzle_template_json = puzzle_template.model_dump_json(indent=2)  # 转换为 JSON str
            puzzle_template = puzzle_template.model_dump()  # 转换为 JSON Data
    except Exception as e:
        print(e)

    if not puzzle_template:
        return False

    with open(output_path, "w", encoding="utf-8") as output_file:
        for i in range(new_puzzles_num):
          while True:
            try:
                sample = process(puzzle_template, mode)
                output_file.write(json.dumps(sample, ensure_ascii=False) + '\n')
                break
            except Exception as e:
                if '-c' not in mode:
                    raise e
                # break
                continue
    return True 

def process_with_config(puzzle_spec_path, output_path, config_file):
    puzzle_template = None
    try:
        with open(puzzle_spec_path, "r", encoding="utf-8") as file:
            content = file.read()
            puzzle_template = PuzzleTemplate.model_validate_json(content)
            # puzzle_template_json = puzzle_template.model_dump_json(indent=2)  # 转换为 JSON str
            puzzle_template = puzzle_template.model_dump()  # 转换为 JSON Data
    except Exception as e:
        print(e)

    if not puzzle_template:
        return False

    codegen, codeval = translator(puzzle_template)
    codeval = codeval.replace("__config__", config_file)

    # for debug
    if '-t' in mode:
        with open("output.py", "w", encoding="utf-8") as output_file:
            output_file.write(codeval)

    symlist_code = {}
    #   print(config)
    exec(codeval, symlist_code)
    problem = symlist_code["problem"]
    answer = symlist_code["ans"]
    sym_num = 0
    for var in puzzle_template["defined_symbols"]:
        sym_num += len(symlist_code[var])
    sym_type = list(set(
        item 
        for v in puzzle_template["defined_symbols"].values() 
        for item in (v["type"] if isinstance(v["type"], list) else [v["type"]])
    ))
    cond_num = int(symlist_code["_solver_size"])
    res = {
        "problem": problem,
        "answer": answer,
        "solution": codeval,
        "parameters": {
            "cond_num": cond_num,
            "sym_num": sym_num,
            "sym_type":  sym_type,
            **({"opt_solution": str(symlist_code['_solutions'])} if puzzle_template["optimize"] is not None else {})
        },
        "config": config_file
    }

    with open(output_path, "w", encoding="utf-8") as output_file:
        try:
            output_file.write(json.dumps(res, ensure_ascii=False) + '\n')
        except Exception as e:
            raise e


if __name__ == "__main__":

    parser = argparse.ArgumentParser()
    parser.add_argument('-d', '--deploy', 
                        help="Enable deploy mode")
    parser.add_argument('-t', '--test', 
                        help="Enable test mode")
    parser.add_argument('-n', '--num', 
                        help="Enable test mode")
    parser.add_argument('-c','--continuous',
                        action='store_true',
                        help="Enable continuous search")
    parser.add_argument('-o', '--output', 
                        help="Specify output file name")
    parser.add_argument('-g', '--config', 
                        help="Specify configuration file",
                        required=False)
    args = parser.parse_args()

    mode =  []
    if args.continuous:
        mode.append("-c")
    
    # 根据参数选择模式
    if not args.deploy and not args.test:
        raise Exception("Either -d or -t should be specified.")
    elif args.deploy:
        # Mode 2
        puzzle_spec_path = args.deploy
        new_puzzles_num = int(args.num) if args.num else 1000
        output_path = args.output if args.output else os.path.join(os.path.dirname(puzzle_spec_path), "output_1k.jsonl")
        mode.append("-d")
        mode.append("-c")
    else:
        # Mode 1
        puzzle_spec_path = args.test
        new_puzzles_num = int(args.num) if args.num else 1
        output_path = args.output if args.output else os.path.join(os.path.dirname(puzzle_spec_path), "output.jsonl")
        mode.append("-t")
    
    if args.config:
        try:
            with open(args.config, "r", encoding="utf-8") as file:
                config_file = file.read()
        except Exception as e:
            print(e)
        process_with_config(puzzle_spec_path, output_path, config_file)
    else:
        repeat_process(puzzle_spec_path, output_path, new_puzzles_num, mode=mode)
