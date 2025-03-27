from itertools import product
from random import randint, uniform
from model.template import Query, QuerySelection, PuzzleTemplate
import json, os

symlist = {}
def init_program():
  global symlist 
  symlist = {}
  exec("from random import randint, uniform\n", symlist)
  return """from z3 import *\n
from random import randint, uniform, sample\n
from itertools import product\n
from utils import *\n
_solver = Solver()\n
"""

def resolve_rand(domain_str: str, isint: bool):
    domain_data = domain_str[1:-1].split(',')
    if isint:
        exec(f"a = randint(int({eval(domain_data[0], symlist)}), int({eval(domain_data[1], symlist)}))", symlist)
        return symlist["a"]
    else:
        exec(f"a = uniform({eval(domain_data[0], symlist)}, {eval(domain_data[1], symlist)})", symlist)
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


def process_defined_symbols(Dict: dict):
    res = ""
    for sym in Dict:
        type_text = Dict[sym]["type"]
        desc_text = Dict[sym]["desc"]
        init = Dict[sym]['init'][1:-1].split(',')
        # res += f"{var} = {{{type_text}(str(item)) for item in {Dict[var]['init'][1:-1] if len(init) == 1 else 'product(' + Dict[var]['init'][1:-1] + ')'}}}\n"

        res += f"{sym} = []\n"
        # 构建for循环，展开每个依赖的参数p
        indent = "" # for循环每层前面的indent
        var_name_str = "" # 计算变量名的程序字符串
        p_str = "" # 计算sym config中的参数p信息的程序字符串
        for index, p in enumerate(init):
            res += f"{indent}for _{p} in {p}:\n"
            indent += '\t'
            var_name_str += (" + " if index != 0 else "") + f"_{p}"
            p_str += (", " if index != 0 else "") + f"\"{p}\": _{p}"
        res += f"{indent}_sym = {type_text}({var_name_str})\n"
        res += f"{indent}{sym}.append(_sym)\n"
        res += f"{indent}store_sym_config(_sym, {{\"p\": {{{p_str}}}, \"desc\": f\"{desc_text}\"}})\n"
        
    return res + '\n\n'

def process_derived_symbols(Dict: dict):
    res = ""
    for sym in Dict:
        res += "_user_context = globals()\n"
        res += f"{sym}, _desc = {Dict[sym]['formula']}\n"
        res += f"for _index, _sym in enumerate({sym}):\n"
        res += f"\tstore_sym_config(_sym, {{\"desc\": _desc[_index]}})\n"
    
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
        if "domain" in Dict[item] and Dict[item]["domain"] != None:
            _num = resolve_rand(Dict[item]["domain"], True)
        else:
            _num = 1
        res += f"_num = {_num}\n"
        res += f"{item} = ''\n"
        res += f"_pool_vals = {Dict[item]['pool_vals']}\n"
        res += "for _sym in _pool_vals:\n"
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
        if "opt_num" in Dict[q]:
            res += f"opt_num = {Dict[q]['opt_num']}\n"
            if 'opt_formula' in Dict[q]:
                res += f"_satisfied, _unsatisfied = {Dict[q]['opt_formula']}\n"
                res += f"_satisfied = sample(_satisfied, 1)\n"
                res += f"_unsatisfied = sample(_unsatisfied, opt_num - 1)\n"
                # res += f"_satisfied_vars, _unsatisfied_vars = mapSolutionsToVar(_satisfied, _unsatisfied, events)\n"
                ans_index = randint(1, Dict[q]['opt_num']) - 1
                # res += f"_opts = _unsatisfied_vars[:{ans_index}] + _satisfied_vars + _unsatisfied_vars[{ans_index}:]\n"
                res += f"_opts = _unsatisfied[:{ans_index}] + _satisfied + _unsatisfied[{ans_index}:]\n"
                if 'opt_text' in Dict[q]:
                    res += f"for _index, _opt in enumerate(_opts):\n\t"
                    res += f"{q} += chr(_index + 65) + '. ' + f\"{Dict[q]['opt_text']}\" + '\\n'\n"
                res += f"ans += '{chr(ans_index + 65)}' + '\\n' \n"
            res += f"query += \"{cnt}. \" + {q}\n"
        elif 'ans_formula' in Dict[q] and 'ans_text' in Dict[q]:
            res += f"query += {q}\n"
            res += f"_ans = {Dict[q]['ans_formula']}\n"
            res += f"assert(len(_ans) == 1)\n"
            res += f"_ans = _ans[0]\n"
            res += f"ans += f\"{{{Dict[q]['ans_text']}}}\"\n"
    return res + '\n\n'


def translator(spec: dict):
    res = init_program() # the result program
    
    # process defined_vars
    if 'defined_vars' in spec:
        res += process_defined_vars(spec['defined_vars'])
    
    # process custom operator
    # if 'custom_operator' in spec :
    if spec.get('custom_operator'):
        res += process_custom_operator(spec['custom_operator'])

    # process derived vars
    if 'derived_vars' in spec:
        res += process_derived_vars(spec['derived_vars'])

    # process defined symbols
    if 'defined_symbols' in spec:
        res += process_defined_symbols(spec['defined_symbols'])

    # process derived symbols
    if 'derived_symbols' in spec:
        res += process_derived_symbols(spec['derived_symbols'])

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
    solution = res

    # process query
    if 'defined_vars' in spec:
        res += process_query(spec['query'])

    res += f"problem = f\"\"\"{spec['desc']}\"\"\"\n"

    res += f"print(problem)"

    # with open("output.py", "w", encoding='utf-8') as fp:
    #     fp.write(res)
    
    return solution, res


def process(puzzle_template):
  solution, code = translator(puzzle_template)
#   print(code)

  # for debug
  with open("output.py", "w", encoding="utf-8") as output_file:
      output_file.write(code)

  symlist_code = {}
  exec(code, symlist_code)
  problem = symlist_code["problem"]
  answer = symlist_code["ans"]
  sym_num = 0
  for var in puzzle_template["defined_symbols"]:
      sym_num += len(symlist_code[var])
  sym_type = list(set([v["type"] for v in puzzle_template["defined_symbols"].values()]))
  cond_num = int(symlist_code["_solver_size"])
  return {
    "problem": problem,
    "answer": answer,
    "solution": solution,
    "parameters": {
        "cond_num": cond_num,
        "sym_num": sym_num,
        "sym_type":  sym_type
    }
  }


def repeat_process(puzzle_spec_path, new_puzzles_num=100):
    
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

    output_path = os.path.join(os.path.dirname(puzzle_spec_path), "output.jsonl")
    with open(output_path, "w", encoding="utf-8") as output_file:
        for i in range(new_puzzles_num):
          while True:
            try:
                sample = process(puzzle_template)
                output_file.write(json.dumps(sample, ensure_ascii=False) + '\n')
                break
            except Exception as e:
                # raise e
                # break
                continue
    return True 
    

if __name__ == "__main__":
    
    puzzle_spec_path = r'cases\sat2\spec.json'
    new_puzzles_num = 10
    repeat_process(puzzle_spec_path, new_puzzles_num)
