from itertools import product
from random import randint, uniform
from model.template import PuzzleTemplate
import json

symlist = {}
def init_program():
  global symlist 
  symlist = {}
  exec("from random import randint, uniform\n", symlist)
  return """
from z3 import *\n
from random import randint, uniform, sample\n
from itertools import product\n
from utils import *\n
_solver = Solver()\n
"""

def resolve_rand(domain_str: str, isint: bool):
    if isint:
        exec(f"a = randint({eval(domain_str[1:-1].split(',')[0], symlist)}, {eval(domain_str[1:-1].split(',')[1], symlist)})", symlist)
        return symlist["a"]
    else:
        exec(f"a = uniform({eval(domain_str[1:-1].split(',')[0], symlist)}, {eval(domain_str[1:-1].split(',')[1], symlist)})", symlist)
        return symlist["a"]
    
def process_defined_vars(Dict: dict):
    res = ""
    for var in Dict:
        val = resolve_rand(Dict[var]["domain"], Dict[var]["type"] == "int")
        res += f"{var} = {val}\n"
        exec(f"{var} = {val}\n", symlist)
    return res + '\n\n'



def process_custom_operator(Dict: dict):
    # res = ""
    # for func in Dict:
    #     res += f"def {func}:\n"
    #     lines = Dict[func].split('\n')
    #     for line in lines:
    #         res += '\t' + line
    # return res + '\n\n'
    return process_derived_vars(Dict)

def process_derived_vars(Dict: dict):
    res = ""
    for var in Dict:
        res += f"{var} = {Dict[var]}\n"
    return res + '\n\n'


def process_symbols(Dict: dict):
    res = ""
    for var in Dict:
        type_text = Dict[var]["type"]
        init = Dict[var]['init'][1:-1].split(',')
        res += f"{var} = {{str(item): {type_text}(str(item)) for item in {Dict[var]['init'][1:-1] if len(init) == 1 else 'product(' + Dict[var]['init'][1:-1] + ')'}}}"
    return res + '\n\n'

def process_base_conditions(Dict: dict):
    res = ""
    res += "_base_conditions = []\n"
    for item in Dict:
        res += f"{item} = f\"{Dict[item]['desc']}\"\n"
        res += f"_base_conditions.append({Dict[item]['formula']})\n"
        res += f"_solver.add({Dict[item]['formula']})\n"
    return res + '\n\n'

def process_extra_conditions(Dict: dict):
    res = ""
    for item in Dict:
        _num = resolve_rand(Dict[item]["domain"], True)
        res += f"_num = {_num}\n"
        res += f"{item} = ''\n"
        res += f"_pool_vals = {Dict[item]['pool_vals']}\n"
        res += "for _p in _pool_vals:\n"
        res += f"\t_solver.add({Dict[item]['formula']})\n"
        res += f"\t{item} += f\"{Dict[item]['desc']}\"\n"
    return res + '\n\n'

def process_query(Dict: dict):
    res = ""
    res += "query = ''\n"
    res += "ans = ''\n"
    cnt = 0
    for q in Dict:
        cnt += 1
        res += f"{q} = f\"{Dict[q]['desc']}\" + '\\n'\n"
        res += f"opt_num = {Dict[q]['opt_num']}\n"
        if 'opt_formula' in Dict[q]:
            res += f"_satisfied, _unsatisfied = {Dict[q]['opt_formula']}\n"
            res += f"_satisfied = sample(_satisfied, 1)\n"
            res += f"_unsatisfied = sample(_unsatisfied, opt_num - 1)\n"
            res += f"_satisfied_vars, _unsatisfied_vars = mapSolutionsToVar(_satisfied, _unsatisfied, events)\n"
            ans_index = randint(1, Dict[q]['opt_num']) - 1
            res += f"_opts = _unsatisfied_vars[:{ans_index}] + _satisfied_vars + _unsatisfied_vars[{ans_index}:]\n"
            if 'opt_text' in Dict[q]:
                res += f"for _index, _opt in enumerate(_opts):\n\t"
                res += f"{q} += chr(_index + 65) + '. ' + f\"{Dict[q]['opt_text']}\" + '\\n'\n"
            res += f"ans += '{chr(ans_index + 65)}' + '\\n' \n"
        res += f"query += \"{cnt}. \" + {q}\n"
    return res + '\n\n'


def translator(spec: str):
    res = init_program() # the result program
    
    # process defined_vars
    if 'defined_vars' in spec:
        res += process_defined_vars(spec['defined_vars'])
    
    # process custom operator
    if 'custom_operator' in spec:
        res += process_custom_operator(spec['custom_operator'])

    # process derived vars
    if 'derived_vars' in spec:
        res += process_derived_vars(spec['derived_vars'])

    # process symbols
    if 'symbols' in spec:
        res += process_symbols(spec['symbols'])

    # process base conditions
    if 'base_conditions' in spec:
        res += process_base_conditions(spec['base_conditions'])

    # process extra conditions
    if 'extra_conditions' in spec:
        res += process_extra_conditions(spec['extra_conditions'])

    res += """_solver_size = len(_solver.assertions())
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

    # process query
    if 'defined_vars' in spec:
        res += process_query(spec['query'])

    res += f"problem = f\"\"\"{spec['desc']}\"\"\"\n"

    res += f"print(problem)"

    # with open("output.py", "w", encoding='utf-8') as fp:
    #     fp.write(res)
    
    return res

puzzle_template = {
  "defined_vars": {
    "p_num": {
      "type": "int",
      "domain": "[5, 12]"
    },
    "sub_num": {
      "type": "int",
      "domain": "[p_num // 2, p_num // 1.5]"
    }
  },
  "derived_vars": {
    "names": "generate_letters(p_num)",
    "name_desc": "'、'.join(names)"
  },
  "symbols": {
    "events": {
      "init": "[names]",
      "type": "Bool"
    }
  },
  "base_conditions": {
    "base": {
      "formula": "gen_event_count_condition(events, 'equal', sub_num)",
      "desc": "将选派{sub_num}个人参加毕业典礼"
    }
  },
  "extra_conditions": {
    "extra1": {
      "domain": "[1, 3]",
      "pool_vals": "choose(events, 2, _num)",
      "formula": "gen_event_count_condition(_p, 'equal', 1)",
      "desc": "{_p[0]}和{_p[1]}至少选派一个，但不能都选派。"
    },
    "extra2": {
        "domain": '[1, 3]',
        "pool_vals": "choose(events, 2, _num)",
        "formula": 'Implies(_p[0], _p[1])',
        "desc": '除非选派{_p[1]}，否则不能选派{_p[0]}。',
    }
  },
  "query": {
    "q1": {
      "desc": "以下哪项可以是符合条件的人选？",
      "opt_num": 5,
      "opt_formula": "get_required_non_solutions(_solutions, _base_conditions, opt_num-1)",
      "opt_text": "{'、'.join(_opt)}"
    },
    "q2": {
      "desc": "被选派的人中一定包括：",
      "opt_num": 4,
      "opt_formula": "find_required_event_groups(events, _solutions, fact = 'least', event_num = 2, true_num = 1)",
      "opt_text": "{_opt[0]}或{_opt[1]}或二者都被选派。"
    },
    "q3": {
      "desc": "以下哪两个人不可能被同时选派？",
      "opt_num": 5,
      "opt_formula": "find_required_event_groups(events, _solutions, fact = 'most', event_num = 2, true_num = 1)",
      "opt_text": "{_opt[0]}和{_opt[1]}"
    }
  },
  "desc": "在{p_num}个毕业生{name_desc}中，{base}。选派必须满足以下条件：\n{extra1}\n{extra2}\n{query}\n"
}


template = PuzzleTemplate.model_validate_json(json.dumps(puzzle_template))
json_data = template.model_dump_json(indent=2)  # 转换为 JSON

# print(json_data)

def process(puzzle_template):
  code = translator(puzzle_template)
  # print(code)
  symlist_code = {}
  exec(code, symlist_code)
  problem = symlist_code["problem"]
  answer = symlist_code["ans"]
  sym_num = 0
  for var in puzzle_template["symbols"]:
      sym_num += len(symlist_code[var])
  sym_type = list(set([v["type"] for v in puzzle_template["symbols"].values()]))
  cond_num = int(symlist_code["_solver_size"])
  return {
    "problem": problem,
    "answer": answer,
    "parameters": {
        "cond_num": cond_num,
        "sym_num": sym_num,
        "sym_type":  sym_type
    }
  }

def repeat_process(puzzle_template, times):
    res = []
    for i in range(times):
      while True:
        try:
            res.append(process(puzzle_template))
            break
        except:
            continue
    with open("output.json", "w", encoding="utf-8") as fp:
        fp.write(json.dumps(res, ensure_ascii=False))

repeat_process(puzzle_template, 100)