'''
该模块用来存放辅助算子
'''

import string
import itertools
import random
from z3 import *
import re
import numpy as np
import ast
import contextvars

_sym_config = {} # 储存所有symbol的相关信息，包括其依赖的变量p、描述方式等
_user_context_global = {}
_user_context_local = {}
cnt = 0

def store_sym_config(key, value):
    if isinstance(key, (list, tuple)):
        _sym_config[_convert_to_hashable(key)] = value
    else:
        _sym_config[key] = value

def set_global_context(ctx):
    global _user_context_global
    _user_context_global = ctx

def set_local_context(ctx):
    global _user_context_local
    _user_context_local = ctx

def _convert_to_hashable(obj):
    """递归将列表/元组转换为元组，确保可哈希性"""
    if isinstance(obj, (list, tuple)):
        return tuple(_convert_to_hashable(e) for e in obj)
    else:
        return obj
def get_p(sym, p):
    '''
    返回符号sym的名为p的依赖变量值
    当sym为列表时，对每个元素如此做
    '''
    # if isinstance(sym, (list, tuple)):
    #     return type(sym)(get_p(item, p) for item in sym)
    key = _convert_to_hashable(sym)
    if key in _sym_config:
        return _sym_config.get(key)["p"][p]
    elif isinstance(sym, (list, tuple)):
        return type(sym)(get_p(item, p) for item in sym)
    else:
        raise Exception(f"Cannot find the p of {sym}")

def get_desc(sym):
    '''
    返回符号sym的描述
    当sym为列表时，对每个元素如此做
    '''
    # if isinstance(sym, (list, tuple)):
    #     return type(sym)(get_desc(item) for item in sym)
    key = _convert_to_hashable(sym)
    # print(key, _sym_config)
    if key in _sym_config:
        return _sym_config[key]["desc"]
    elif isinstance(sym, (list, tuple)):
        return type(sym)(get_desc(item) for item in sym)
    else:
        raise Exception(f"Cannot find the description of {sym}")

def generate_random_indices(choose, amount, domain, domain_cond=True, dim=1, dim_cond=[], custom_cond=[]):
    assert(len(choose) == len(amount)) 

    ran = [list(range(0, item)) for item in choose]
    subdim = len(choose)

    # 第一步处理：先处理dim conditions
    if len(dim_cond) == 0:
        dim_cond = [list(range(subdim))]
    flat_dim_cond = [element for row in dim_cond for element in row]
    assert(len(set(flat_dim_cond)) == len(flat_dim_cond)) # 验证dim_cond不能有重复元素
    combs = []
    for c in dim_cond:
        pools_per_dim = [[list(p) for p in itertools.permutations(ran[j], amount[j])] for j in c] # 3维: len(c) * (permutation_num * amount)
        pool = [[list(item) for item in prod_tuple] for prod_tuple in itertools.product(*pools_per_dim)] # 3维 product_num * len(c) * amount
        comb_dim = [[list(comb_item) for comb_item in comb] for comb in itertools.combinations(pool, dim)] # 4维 comb_num * dim * (len(c) * amount)
        combs.append(list(comb_dim)) # 5维 len(dim_cond) * comb_num * dim * (len(c) * amount)
    combs = list(itertools.product(*combs)) # 5维 product_num' * len(dim_cond) * dim * (len(c) * amount)
    # combs = np.array(combs).tolist()
    combs_new = [[[None for _l in range(subdim)] for _k in range(dim)] for i in range(len(combs))]
    for i in range(len(combs)):
        assert(len(combs[i]) == len(dim_cond))
        for j in range(len(combs[i])):
            assert(len(combs[i][j]) == dim)
            for k in range(dim):
                # 先合并倒数第二维
                record_per_dim = combs[i][j][k]
                new_record_per_dim = [None for _ in range(subdim)]
                assert(len(dim_cond[j]) == len(record_per_dim))
                for l in range(len(dim_cond[j])):
                    field_idx = dim_cond[j][l]
                    new_record_per_dim[field_idx] = record_per_dim[l]
                combs[i][j][k] = new_record_per_dim # 5维 product_num' * len(dim_cond) * dim * subdim * amount
        # 再对dim_cond进行合并
        for k in range(dim):
            merged = [None for _ in range(subdim)]
            for l in range(subdim):
                for j in range(len(dim_cond)):
                    if combs[i][j][k][l] is not None:
                        merged[l] = combs[i][j][k][l]
            combs_new[i][k] = merged

    # print(combs_new[0]) # 4维 product_num' * dim * subdim * amount

    # 第二步处理custom conditions
    custom_dim_cond = list(filter(lambda item: item['scope'] == 'dim', custom_cond))
    def init_filter(candidate_comb): # 先对已经能判断的dim类custom condition进行一遍预过滤
        ok = True
        for cond in custom_dim_cond:
            if set(cond["fields"]).issubset(set(flat_dim_cond)): # 如果当前cond涉及到的fields全部已经随机过，执行过滤
                l = []
                for row in candidate_comb:
                    for idx, item in enumerate(row):
                        if idx in cond["fields"]:
                            l.append(item)
                func = eval(cond["constraint"])
                # print(l, func(l))
                if not func(l):
                    ok = False
        return ok
    combs_new = list(filter(init_filter, combs_new))


    # 计算剩余dim类custom condition中未处理的fields
    field_idxs = set()
    for cond in custom_dim_cond:
        if not set(cond["fields"]).issubset(set(flat_dim_cond)): # 如果当前cond涉及到的fields全部未随机过，先进行随机
            field_idxs |= set(cond["fields"])
    field_idxs -= set(flat_dim_cond) # 剩余的为尚未随机过的fields
    field_idxs = list(field_idxs)
    # 对剩余dim类custom condition中未处理的fields进行随机，与之前的结果合并
    if len(field_idxs) > 0:
        pools_per_dim = [[list(p) for p in itertools.permutations(ran[j], amount[j])] for j in field_idxs] # 3维: len(field_idxs) * (permutation_num * amount)
        pool = [[list(item) for item in prod_tuple] for prod_tuple in itertools.product(*pools_per_dim)] # 3维 product_num * len(field_idxs) * amount
        combs = [[list(comb_item) for comb_item in comb] for comb in itertools.product(pool, repeat=dim)] # 4维 comb_num * dim * (len(field_idxs) * amount)
        for i in range(len(combs)):
            assert(len(combs[i]) == dim)
            for j in range(len(combs[i])):
                # 先合并倒数第二维
                record_per_dim = combs[i][j]
                new_record_per_dim = [None for _ in range(subdim)]
                assert(len(field_idxs) == len(record_per_dim))
                for l in range(len(field_idxs)):
                    field_idx = field_idxs[l]
                    new_record_per_dim[field_idx] = record_per_dim[l]
                combs[i][j] = new_record_per_dim # 4维 comb_num * dim * subdim * amount
        
        combs = list(itertools.product(combs_new, combs)) # 5维 product_num' * 2 * dim * subdim * amount
        combs_new = [[[None for _l in range(subdim)] for _k in range(dim)] for i in range(len(combs))] # 4维 product_num' * dim * subdim * amount
        # 再对dim_cond进行合并
        for i in range(len(combs)):
            for k in range(dim):
                merged = [None for _ in range(subdim)]
                for l in range(subdim):
                    for j in range(2):
                        if combs[i][j][k][l] is not None:
                            merged[l] = combs[i][j][k][l]
                combs_new[i][k] = merged 

        # 二次过滤
        flat_dim_cond = list(set(flat_dim_cond) | set(field_idxs))
        combs_new = list(filter(init_filter, combs_new)) # 4维 product_num' * dim * subdim * amount

    # 第三步：随机选取domain组，并将剩余未随机的部分随机化
    if len(combs_new) < domain:
        raise Exception("Fail to generate sufficient random indices to fulfill all conditions")
    res_combs = random.sample(combs_new, domain) if domain_cond else random.choices(combs_new, k=domain) # 4维 domain * dim * subdim * amount
    for comb in res_combs:
        for comb_dim in comb:
            assert(len(comb_dim) == subdim)
            for i in range(subdim):
                if comb_dim[i] is None:
                    comb_dim[i] = list(random.sample(ran[i], amount[i]))

    # 当dim为1时，简化该维
    if dim == 1:
        for idx in range(len(res_combs)):
            res_combs[idx] = res_combs[idx][0]

    def res_to_str(arr):
        if type(arr) == list:
            return [res_to_str(arr[idx]) for idx in range(len(arr))]
        else:
            return f"__{arr}__"

            
    res_combs_str = res_to_str(res_combs)
    # print(res_combs)
    return res_combs, res_combs_str
    
    

def generate_letters(n):
    '''
    返回 n 个按字母表顺序的序列（A, B, C, ...）
    '''
    global cnt
    base = string.ascii_uppercase[cnt % 26]
    cnt += 1
    return [base + str(i + 1) for i in range(n)]

def generate_random_list(size, ele_type, ele_domain, cond):
    '''
    返回一个随机数组
    size: 数组长度
    ele_type: 数组中元素的类型，如'int', 'bool'
    ele_domain: 数组中元素的取值范围，如[3, 5]
    cond: 数组中元素需要满足的条件，为一数组，其中每个元素为一个函数字符串，如"lambda r: sum(l) == 5"
    '''
    # 参数有效性检查
    if not isinstance(size, int) or size <= 0:
        raise ValueError("size must be a positive integer")
    
    supported_types = ['int', 'bool', 'float']
    if ele_type not in supported_types:
        raise ValueError(f"Unsupported element type: {ele_type}")
    
    if ele_type in ['int', 'float']:
        if len(ele_domain) < 2:
            raise ValueError("ele_domain must have at least two elements for int or float types")
        if ele_domain[0] > ele_domain[1]:
            raise ValueError("ele_domain[0] must be <= ele_domain[1] for int or float types")
    elif ele_type == 'bool':
        if not isinstance(ele_domain, list) or len(ele_domain) == 0:
            raise ValueError("ele_domain must be a non-empty list for bool type")
    
    # 转换条件字符串为函数
    conditions = []
    for c in cond:
        try:
            conditions.append(eval(c))
        except:
            raise ValueError(f"Invalid condition string: {c}")
    
    # 生成满足条件的列表
    while True:
        # 生成候选列表
        lst = []
        for _ in range(size):
            if ele_type == 'int':
                element = random.randint(ele_domain[0], ele_domain[1])
            elif ele_type == 'bool':
                element = random.choice(ele_domain)
            elif ele_type == 'float':
                element = random.uniform(ele_domain[0], ele_domain[1])
            else:
                raise ValueError("Unsupported element type")
            lst.append(element)
        
        # 检查条件
        satisfied = True
        for cond_func in conditions:
            try:
                if not cond_func(lst):
                    satisfied = False
                    break
            except:
                satisfied = False
                break
        if satisfied:
            return lst
def choose(candidates, group_size, group_num):
    '''
    从若干个符号/事件（candidates）中选取group_num个长度为group_size的tuple
    '''
    if type(candidates) == dict:
        candidates = candidates.values()
    # 生成所有唯一的组合，确保顺序不影响
    unique_combinations = set()
    for comb in itertools.combinations(candidates, group_size):
        unique_combinations.add(comb)
    all_combinations = list(unique_combinations)
    m = len(all_combinations)
    
    if m == 0:
        return []
    
    if group_num <= m:
        return random.sample(all_combinations, group_num)
    else:
        base = group_num // m
        remainder = group_num % m
        result = []
        
        # 添加基数次数的组合，每次打乱顺序
        for _ in range(base):
            shuffled = random.sample(all_combinations, m)
            result.extend(shuffled)
        
        # 处理余数部分
        if remainder > 0:
            shuffled_remainder = random.sample(all_combinations, m)
            result.extend(shuffled_remainder[:remainder])
        
        # 打乱整个结果列表以确保随机性
        random.shuffle(result)
        return result
    
# def mapSolutionsToVar(satisfied_solutions, unsatisfied_solutions, events):
#     '''
#     将z3.solver的解(_solution)转换为答案
#     返回一个list，每个元素为一个tuple，包含每组解中的变量
#     '''
#     def work(sols):
#         res = []
#         for solution in sols:
#             vars = []
#             for var in solution:
#                 tmp = get_p
#                 vars.append(tmp)
#             res.append(tuple(vars))
#         return res
#     return work(satisfied_solutions), work(unsatisfied_solutions)


# def generate_events(event_num, config):
#     '''
#     生成随机【简单】逻辑事件，保证逻辑互不等价
#     注：简单逻辑不包含与、或等逻辑运算符的逻辑表达式，如a>1, b!=2等。与之相对的是复合逻辑，由若干个简单逻辑复合而成，如a=1 and b=2
#     参数解释：
#     event_num: int类型，生成的逻辑个数
#     config：dict类型，描述每个逻辑表达式的可选范围
#     - operand_l: 表示左算子的值域，list类型（可以是具体的值域表达式，也可以引用init中的变量）
#     - operand_r：表示右算子的值域，list类型
#     - operator：list类型，可选字段，表示算子的类型，包含["eq", "lt", "gt", "lte", "gte", "neq"]，默认为以上全部
#     返回值：
#     一个list包含event_num个z3逻辑表达式
#     '''
#     op_map = {
#         'eq': lambda l, r: l == r,
#         'neq': lambda l, r: l != r,
#         'lt': lambda l, r: l < r,
#         'gt': lambda l, r: l > r,
#         'lte': lambda l, r: l <= r,
#         'gte': lambda l, r: l >= r,
#     }
#     operators = config.get('operator', ["eq", "lt", "gt", "lte", "gte", "neq"])
#     seen = set()
#     events = []
    
#     def generate_operand(domain_config):
#         # 处理离散集合（列表、range、NumPy数组等）
#         if isinstance(domain_config, (list, range, np.ndarray)):
#             if isinstance(domain_config, np.ndarray):
#                 return np.random.choice(domain_config)
#             else:
#                 return random.choice(list(domain_config))
#         elif isinstance(domain_config, dict):
#             return generate_events(domain_config.values())
#         # 处理连续区间（通过元组表示范围，如(0,1)）
#         elif isinstance(domain_config, tuple) and len(domain_config) == 2:
#             return random.uniform(domain_config[0], domain_config[1])
#         else:
#             return domain_config
    
#     def reverse_op(op):
#         reversed_ops = {
#             'lt': 'gt', 'gt': 'lt',
#             'lte': 'gte', 'gte': 'lte',
#             'eq': 'eq', 'neq': 'neq'
#         }
#         return reversed_ops.get(op, op)
    
#     def standardize(left, op, right):
#         is_left_var = isinstance(left, ArithRef)
#         is_right_var = isinstance(right, ArithRef)
        
#         # Swap if left is constant and right is variable
#         if not is_left_var and is_right_var:
#             return standardize(right, reverse_op(op), left)
        
#         # If both are variables, order by name
#         if is_left_var and is_right_var:
#             left_str = str(left)
#             right_str = str(right)
#             if left_str > right_str:
#                 return (right, reverse_op(op), left)
        
#         return (left, op, right)
    
#     while len(events) < event_num:
#         try:
#             left = generate_operand(config['operand_l'])
#             right = generate_operand(config['operand_r'])
#         except KeyError as e:
#             raise ValueError(f"Invalid domain configuration: {e}")
        
#         # Ensure at least one operand is a variable
#         # if not (isinstance(left, ArithRef) or isinstance(right, ArithRef)):
#         #     continue
        
#         if type(operators) == list:
#             op = random.choice(operators)
#         else:
#             op = operators
#         std_left, std_op, std_right = standardize(left, op, right)
#         expr = op_map[std_op](std_left, std_right)
#         expr_str = repr(expr)
        
#         if expr_str not in seen:
#             seen.add(expr_str)
#             events.append(expr)
    
#     return events

class SafeTemplate:
    def __init__(self, template):
        self.template = template
        self._parsed = self._validate_syntax()

    def _get_call_func_name(self, node):
        """解析被调用函数名称"""
        if isinstance(node, ast.Name):
            return node.id
        elif isinstance(node, ast.Attribute):
            return node.attr
        return 'unknown'
    def _validate_syntax(self):
        """通过AST验证模板语法安全性"""
        try:
            tree = ast.parse(f"f{repr(self.template)}", mode='eval')
            for node in ast.walk(tree):
                # 禁止以下不安全结构
                if isinstance(node, ast.Call):
                    func_name = self._get_call_func_name(node.func)
                    if func_name not in _user_context_global and func_name not in _user_context_local and func_name not in globals():
                        raise ValueError(f"禁止调用的函数: {func_name}")
                # if isinstance(node, ast.Subscript):
                #     raise ValueError("禁止下标操作")
            return True
        except SyntaxError:
            return False

    def render(self, context):
        """安全渲染模板"""
        if not self._parsed:
            return self.template
        
        try:
            code = compile(f"f{repr(self.template)}", "<string>", "eval")
            # print(code, context, f"f{repr(self.template)}", get_p(context["_operand_l"], "names"))
            # print(context["students"], context["_index"])
            return eval(code, {'__builtins__': None}, context) 
        except Exception as e:
            raise e
            return self.template
def generate_events(config):
    """
    生成带自然语言描述的逻辑表达式
    返回: tuple (z3_expr, description)
    """
    op_translation = {
        'eq': ('==', '等于'),
        'neq': ('!=', '不等于'),
        'lt': ('<', '小于'),
        'gt': ('>', '大于'),
        'lte': ('<=', '小于等于'),
        'gte': ('>=', '大于等于'),
        'and': (And, '并且'),
        'or': (Or, '或者'),
        'implies': (Implies, '则')
    }

    # seen = set()
    # results = []
    # results_desc = []

    def generate_operand(domain_config):
        # 处理离散集合（列表、range、NumPy数组等）
        if isinstance(domain_config, (list, range, np.ndarray)):
            if isinstance(domain_config, np.ndarray):
                return np.random.choice(domain_config)
            else:
                return random.choice(list(domain_config))
        # 处理连续区间（通过元组表示范围，如(0,1)）
        elif isinstance(domain_config, tuple) and len(domain_config) == 2:
            return random.uniform(domain_config[0], domain_config[1])
        else:
            return domain_config

    def build_expr(config_node):
        """递归构建表达式与描述"""
        if not isinstance(config_node, dict):  # 叶子节点（变量/常量）
            val = generate_operand(config_node)
            display_val = val.decl().name() if isinstance(val, z3.ExprRef) else val
            if isinstance(display_val, bool):
                display_val = '真' if display_val else '假'
            return val, display_val

        # 解析当前节点配置
        candidates_operators = list(op_translation.keys()) if (not isinstance(config_node["operand_l"], dict) and not isinstance(config_node["operand_r"], dict)) else ["and", "or", "implies"]
        operators = config.get('operator', candidates_operators)
        if type(operators) != list:
            operators = [operators]
        op_type = random.choice(operators)
        op_symbol, op_desc = op_translation[op_type]
        left_expr, left_desc = build_expr(config_node['operand_l'])
        right_expr, right_desc = build_expr(config_node['operand_r'])

        # 构建Z3表达式
        z3_op, _ = op_translation[op_type]
        if callable(z3_op):
            z3_expr = z3_op(left_expr, right_expr)
        else:
            z3_expr = eval(f"left_expr {z3_op} right_expr")

        # 准备模板变量
        template_vars = {
            '_operator': op_symbol,
            '_operand_l': left_expr,
            '_operand_r': right_expr,
            **(_user_context_global or {}),
            **(_user_context_local or {}),
            **(globals())
        }
        # print(template_vars["students"], template_vars["_index"])
        # print(_user_context_local)

        # 渲染描述模板
        # desc_template = config_node.get('desc', 
        #     f"{left_desc} {op_desc} {right_desc}"
        # )

        template = SafeTemplate(config_node.get('desc', f"{left_desc} {op_desc} {right_desc}"))
        description = template.render(template_vars)

        # description = eval(f"f'{desc_template}'", None, template_vars)

        return z3_expr, description

    return build_expr(config)
    # expr_hash = repr(expr)
    
    # if expr_hash not in seen:
    #     seen.add(expr_hash)
    #     results.append(expr)
    #     results_desc.append(desc)

    # return results, results_desc