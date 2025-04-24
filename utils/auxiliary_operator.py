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
from typing import Optional, List, Union, Any, Dict
from itertools import product

class CustomSym(dict):
    def __init__(
        self,
        name: str,
        init: Dict[str, List[Union[str, int]]],
        attr: Optional[List[str]] = None,
        type: Union[str, List[str]] = "Int",
        desc: Optional[Union[str, List[str]]] = None,
    ):
        super().__init__()
        self._name = name
        self._init = init
        self._attr = attr
        self._type = type
        self._desc = desc
        self._dimension = len(init)
        self._categories = list(init.keys())
        
        # 生成笛卡尔积作为keys
        self._keys = list(product(*init.values()))
        
        # 初始化Z3变量
        if attr is None:
            # 单属性模式
            for key in self._get_key_variants():
                var_name = f"{name}_{self._key_to_str(key)}"
                if isinstance(type, str):
                    self[key] = self._create_z3_var(var_name, type)
                    # 为每个变量存储配置
                    self._store_var_config(var_name, key, None)
                else:
                    raise ValueError("When attr is None, type must be str")
        else:
            # 多属性模式
            if not isinstance(type, list) or len(type) != len(attr):
                raise ValueError("type list length must match attr list length")
            
            for key in self._get_key_variants():
                key_str = self._key_to_str(key)
                self[key] = {}
                for a, t in zip(attr, type):
                    var_name = f"{name}_{key_str}_{a}"
                    self[key][a] = self._create_z3_var(var_name, t)
                    # 为每个变量存储配置
                    self._store_var_config(var_name, key, a)

    def _store_var_config(self, var_name: str, key, attr: Optional[str]):
        """为单个Z3变量存储配置（只存储模板，不计算具体值）"""
        if isinstance(key, (tuple, list)):
            p_values = {
                self._categories[i]: key[i] for i in range(len(self._categories))
            }
        else:
            p_values = {self._categories[0]: key}

        config = {
            "p": p_values,
            "type": self._type if attr is None else self._type[self._attr.index(attr)],
            "desc": self._get_var_desc(key, attr)  # 只存储模板
        }
        
        # 添加多维信息
        if isinstance(key, tuple) and len(key) > 1:
            config["p"].update({
                f"dim_{i}": {
                    "category": cat,
                    "value": key[i],
                    "init_values": self._init[cat]
                }
                for i, cat in enumerate(self._categories[1:], start=1)
            })
        store_sym_config(self[key][attr] if attr is not None else self[key], config)

    def _get_var_desc(self, key, attr: Optional[str]) -> Optional[str]:
        """仅获取描述模板（不计算具体值）"""
        if self._desc is None:
            return None
            
        if attr is None:
            return self._desc if isinstance(self._desc, str) else None
        else:
            if not isinstance(self._desc, list):
                return None
            attr_index = self._attr.index(attr)
            return self._desc[attr_index] if attr_index < len(self._desc) else None

    # def get_desc(self, key, attr: Optional[str] = None) -> str:
    #     """获取计算后的描述字符串（动态计算）"""
    #     template = self._get_var_desc(key, attr)
    #     if template is None:
    #         return ""
        
    #     # 获取当前值
    #     if attr is None:
    #         value = self[key]
    #     else:
    #         value = self[key][attr]
        
    #     # 动态计算描述
    #     return self._eval_desc(template, key, value)
        
    def _store_config(self):
        """存储符号配置"""
        if self._attr is None:
            config = {
                "p": {k: v for k, v in self._init.items()},
                "desc": self._desc
            }
            store_sym_config(self._name, config)
        

    def _key_to_str(self, key) -> str:
        """将key转换为字符串形式"""
        if isinstance(key, tuple):
            return "_".join(key)
        return str(key)

    def _get_key_variants(self):
        """获取所有key变体（1维时返回字符串，多维返回元组）"""
        if self._dimension == 1:
            return [k[0] for k in self._keys]
        return self._keys

    def _create_z3_var(self, name: str, type_str: str) -> Any:
        """创建Z3变量"""
        type_str = type_str.lower()
        if type_str == "int":
            return Int(name)
        elif type_str == "bool":
            return Bool(name)
        elif type_str == "real":
            return Real(name)
        elif type_str == "bitvec" or type_str.startswith("bv"):
            if type_str == "bitvec":
                return BitVec(name, 8)  # 默认8位
            else:
                # 处理类似"bv16"的格式
                try:
                    bits = int(type_str[2:])
                    return BitVec(name, bits)
                except:
                    return BitVec(name, 8)
        else:
            raise ValueError(f"Unsupported Z3 type: {type_str}")

    # def _eval_desc(self, desc: str, key, value=None) -> str:
    #     """解析desc模板，支持eval计算表达式"""
    #     if not desc:
    #         return ""
        
    #     # 准备环境变量
    #     env = {
    #         '_sym': key,
    #         '_value': value,
    #         'countries': {},  # 示例全局变量
    #         'majors': {},     # 示例全局变量
    #         **(globals())     # 包含所有全局变量
    #     }
        
    #     # 添加多维key的引用
    #     # if isinstance(key, tuple):
    #     #     for i, k in enumerate(key[1:], start=1):
    #     #         env[f'_sym[{i}]'] = k
        
    #     try:
    #         # 使用eval计算表达式
    #         # 首先处理所有{...}内的表达式
    #         pattern = r'\{([^}]+)\}'
    #         def replace_match(match):
    #             expr = match.group(1)
    #             try:
    #                 return str(eval(expr, env))
    #             except:
    #                 return match.group(0)  # 计算失败时返回原内容
            
    #         result = re.sub(pattern, replace_match, desc)
    #         return result
    #     except Exception as e:
    #         print(f"Error evaluating description: {e}")
    #         return desc

    def __len__(self):
        return len(self._keys)

    def __iter__(self):
        return iter(self.to_list())

    def get(self, attr: str) -> List[Any]:
        """
        获取所有记录的指定属性
        - a.get('age') -> 返回所有age值
        - 获取特定key的属性请使用 a[key].get('age')
        """
        if self._attr is None:
            raise ValueError("Single-attribute dict should use values() directly")
        
        if attr not in self._attr:
            raise ValueError(f"Attribute '{attr}' does not exist")
        
        return [v[attr] for v in self.values()]

    # 使字典值也能调用get
    class DictValue(dict):
        def get(self, attr: str, default=None) -> Any:
            return super().get(attr, default) if default is not None else self[attr]

    def __getitem__(self, key):
        # 处理1维情况
        if self._dimension == 1:
            if isinstance(key, tuple):
                return super().__getitem__(key[0])
            return super().__getitem__(key)
        # 多维情况必须使用tuple
        if isinstance(key, tuple):
            return super().__getitem__(key)
        raise KeyError(f"For {self._dimension}-dimensional init, key must be a tuple")

    def to_list(self) -> Union[List[Any], List[List[Any]]]:
        """
        将CustomDict转换为列表
        - 单维无attr：返回包含所有值的一维列表 [v1, v2, ...]
        - 多维有attr：返回二维列表，每行对应一个attr [[attr1_values], [attr2_values], ...]
        """
        if self._attr is None:
            # 单维情况：直接返回所有值的一维列表
            return list(self.values())
        else:
            # 多维情况：返回二维列表，每行对应一个attr
            return [
                [v[attr] for v in self.values()]  # 获取当前attr的所有值
                for attr in self._attr
            ]

class CustomCond(str):
    """继承str类型并添加desc属性实现双向兼容"""
    def __new__(cls, domain: int = 0, desc: str = "", data: list = None):
        # 创建str实例时使用desc作为基础值
        instance = super().__new__(cls, desc)
        # 初始化附加属性
        instance.domain = domain
        instance._desc = desc
        instance.data = data if data is not None else []
        return instance
    
    def __init__(self, domain: int = 0, desc: str = "", data: list = None):
        # 由于str是不可变类型，大部分工作已在__new__中完成
        # 这里可以留空或用于其他初始化
        super().__init__()

    @property
    def desc(self):
        """desc属性代理到字符串值"""
        return str(self)

    @desc.setter
    def desc(self, value):
        """修改desc时会同步修改底层字符串值"""
        # 由于str是不可变类型，这里需要重新创建实例
        self.__dict__.update(_desc=value, data=self.data)

    # 核心字符串协议实现
    def __str__(self):
        return self._desc
    
    def __add__(self, other):
        return CustomCond(self._desc + str(other), self.data.copy())
    
    def __iadd__(self, other):
        self._desc += str(other)
        return self
    
    def __radd__(self, other):
        return CustomCond(str(other) + self._desc, self.data.copy())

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
    # print(key, _sym_config)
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
    
def get_value(sol, vars):
    '''
    返回vars在z3-solver的解sol中的值
    '''
    if isinstance(vars, (list, tuple)):
        return [get_value(sol, item) for item in vars]
    else:
        res = sol[vars.decl()]
        if isinstance(res, BoolRef):
            return is_true(res)  # 确保布尔值正确转换
        elif isinstance(res, IntNumRef):
            return res.as_long()  # 将Z3整数转为Python int
        else:
            return res

def generate_random_indices(choose, amount, domain, domain_cond=True, dim=1, dim_cond=[], custom_cond=[], order=[], init_cond=[], env={}):
    assert(len(choose) == len(amount)) 

    if order is None or order == []:
        order = [True] * len(choose)
    if init_cond is None or init_cond == []:
        init_cond = [False] * len(choose)
    assert len(order) == len(choose)
    assert len(init_cond) == len(choose)

    ran = [list(range(0, item)) for item in choose]
    subdim = len(choose)

    # 定义生成选项池的辅助函数
    def generate_pool(j, amount_j):
        if order[j]:
            if init_cond[j]:
                pool = itertools.product(ran[j], repeat=amount_j)
            else:
                pool = itertools.permutations(ran[j], amount_j)
        else:
            if init_cond[j]:
                pool = itertools.combinations_with_replacement(ran[j], amount_j)
            else:
                pool = itertools.combinations(ran[j], amount_j)
        return [list(p) for p in pool]

    # 第一步处理：先处理dim conditions
    if len(dim_cond) == 0:
        dim_cond = [list(range(subdim))]
    flat_dim_cond = [element for row in dim_cond for element in row]
    assert(len(set(flat_dim_cond)) == len(flat_dim_cond)) # 验证dim_cond不能有重复元素
    combs = []
    for c in dim_cond:
        pools_per_dim = [generate_pool(j, amount[j]) for j in c] # 3维: len(c) * (permutation_num * amount)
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
    custom_domain_cond = list(filter(lambda item: item['scope'] == 'domain', custom_cond))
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
        pools_per_dim = [generate_pool(j, amount[j]) for j in field_idxs] # 3维: len(field_idxs) * (permutation_num * amount)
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
    def is_valid(combs, conds):
        # 判断选出的部分是否满足custom domain condition
        for cond in conds:
            l = []
            if 'fields' in cond:
                l = [  [ [comb_dim[i] for i in cond['fields']] for comb_dim in comb ] for comb in combs]
            else:
                l = copy.deepcopy(combs)
            if 'constraint' in cond:
                if isinstance(env, dict):
                    func = eval(cond['constraint'], {**env, **globals()})
                else:  
                    func = eval(cond['constraint'])  
            else:
                func = lambda l: len(l) == len(set(l))
            if func(to_hashable(l)) == False:
                return False
        return True
    
    max_attempts = 100  # 设定最大尝试次数

    # 原有条件检查（确保domain_cond为True时有足够元素）
    if domain_cond and len(combs_new) < domain:
        raise Exception("Fail to generate sufficient random indices to fulfill all conditions")

    valid = False
    res_combs = None

    for _ in range(max_attempts):
        # 生成候选组合
        if domain_cond:
            current_candidates = random.sample(combs_new, domain)
        else:
            current_candidates = random.choices(combs_new, k=domain)
        
        # 深拷贝避免污染原始数据
        temp_candidates = copy.deepcopy(current_candidates)
        
        # 处理None值（随机填充）
        for comb in temp_candidates:
            for comb_dim in comb:
                assert len(comb_dim) == subdim
                for i in range(subdim):
                    if comb_dim[i] is None:
                        comb_dim[i] = list(random.sample(ran[i], amount[i]))
        
        # 有效性检查
        if is_valid(temp_candidates, custom_domain_cond):
            res_combs = temp_candidates
            valid = True
            break

    if not valid:
        raise Exception(f"Failed to generate valid combs after {max_attempts} attempts")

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

import random

def generate_random_list(size, ele_type, ele_domain, cond = []):
    '''
    返回一个随机数组。

    参数:
        size (int): 数组长度。
        ele_type (str): 数组中元素的类型，如 'int', 'bool', 'enum'。
        ele_domain (list or tuple): 元素的取值范围。例如：

            - int/float: 取值范围 [min, max]
            - bool: 允许的值列表，如 [True, False]
            - enum: 允许的值列表，如 ['red', 'blue', 'green']

        cond (list): 元素需满足的条件列表，每个为一个函数字符串，如 "lambda l: sum(l) == 5"。
    '''
    # 参数有效性检查
    if not isinstance(size, int) or size <= 0:
        raise ValueError("size must be a positive integer")
    
    supported_types = ['int', 'bool', 'float', 'enum']
    if ele_type not in supported_types:
        raise ValueError(f"Unsupported element type: {ele_type}")
    
    # 根据类型验证ele_domain
    if ele_type in ['int', 'float']:
        if len(ele_domain) < 2:
            raise ValueError("ele_domain must have at least two elements for int/float types")
        if ele_domain[0] > ele_domain[1]:
            raise ValueError("ele_domain[0] must be <= ele_domain[1] for int/float types")
    elif ele_type in ['bool', 'enum']:
        if not isinstance(ele_domain, list) or len(ele_domain) == 0:
            raise ValueError(f"ele_domain must be a non-empty list for {ele_type} type")
    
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
            elif ele_type == 'enum':
                element = random.choice(ele_domain)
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
# def generate_events(config):
#     """
#     生成带自然语言描述的逻辑表达式
#     返回: tuple (z3_expr, description)
#     """
#     op_translation = {
#         'eq': ('==', '等于'),
#         'neq': ('!=', '不等于'),
#         'lt': ('<', '小于'),
#         'gt': ('>', '大于'),
#         'lte': ('<=', '小于等于'),
#         'gte': ('>=', '大于等于'),
#         'and': (And, '并且'),
#         'or': (Or, '或者'),
#         'implies': (Implies, '则')
#     }

#     def generate_operand(domain_config):
#         # 处理离散集合（列表、range、NumPy数组等）
#         if isinstance(domain_config, (list, range, np.ndarray)):
#             if isinstance(domain_config, np.ndarray):
#                 return np.random.choice(domain_config)
#             else:
#                 return random.choice(list(domain_config))
#         # 处理连续区间（通过元组表示范围，如(0,1)）
#         elif isinstance(domain_config, tuple) and len(domain_config) == 2:
#             return random.uniform(domain_config[0], domain_config[1])
#         else:
#             return domain_config

#     def build_expr(config_node):
#         """递归构建表达式与描述"""
#         if not isinstance(config_node, dict):  # 叶子节点（变量/常量）
#             val = generate_operand(config_node)
#             display_val = val.decl().name() if isinstance(val, z3.ExprRef) else val
#             if isinstance(display_val, bool):
#                 display_val = '真' if display_val else '假'
#             return val, display_val

#         # 解析当前节点配置
#         candidates_operators = list(op_translation.keys()) if (not isinstance(config_node["operand_l"], dict) and not isinstance(config_node["operand_r"], dict)) else ["and", "or", "implies"]
#         operators = config.get('operator', candidates_operators)
#         if type(operators) != list:
#             operators = [operators]
#         op_type = random.choice(operators)
#         op_symbol, op_desc = op_translation[op_type]
#         left_expr, left_desc = build_expr(config_node['operand_l'])
#         right_expr, right_desc = build_expr(config_node['operand_r'])

#         # 构建Z3表达式
#         z3_op, _ = op_translation[op_type]
#         if callable(z3_op):
#             z3_expr = z3_op(left_expr, right_expr)
#         else:
#             z3_expr = eval(f"left_expr {z3_op} right_expr")

#         # 准备模板变量
#         template_vars = {
#             '_operator': op_symbol,
#             '_operand_l': left_expr,
#             '_operand_r': right_expr,
#             **(_user_context_global or {}),
#             **(_user_context_local or {}),
#             **(globals())
#         }
#         # print(template_vars["students"], template_vars["_index"])
#         # print(_user_context_local)

#         # 渲染描述模板
#         # desc_template = config_node.get('desc', 
#         #     f"{left_desc} {op_desc} {right_desc}"
#         # )

#         template = SafeTemplate(config_node.get('desc', f"{left_desc} {op_desc} {right_desc}"))
#         description = template.render(template_vars)

#         # description = eval(f"f'{desc_template}'", None, template_vars)

#         return z3_expr, description

#     return build_expr(config)

def make_expr(op: str, *operands):
    # 运算符映射表（支持 "eq" 和 "==" 两种形式）
    op_to_z3_func = {
        # 比较运算符
        "eq": lambda x, y: x == y,   "==": lambda x, y: x == y,
        "neq": lambda x, y: x != y,   "!=": lambda x, y: x != y,
        "gt": lambda x, y: x > y,    ">": lambda x, y: x > y,
        "ge": lambda x, y: x >= y,   ">=": lambda x, y: x >= y,
        "lt": lambda x, y: x < y,    "<": lambda x, y: x < y,
        "le": lambda x, y: x <= y,   "<=": lambda x, y: x <= y,
        # 逻辑运算符
        "and": And,     "&&": And,
        "or": Or,       "||": Or,
        "not": Not,     "!": Not,
        "implies": Implies, "=>": Implies,
        # 算术运算符
        "add": Sum,     "+": lambda *args: Sum(*args),
        "sub": lambda x, y: x - y, "-": lambda x, y: x - y,
        "mul": lambda x, y: x * y, "*": lambda x, y: x * y,
        "div": lambda x, y: x / y, "/": lambda x, y: x / y,
    }

    # 检查运算符是否支持
    if op not in op_to_z3_func:
        raise ValueError(f"Unsupported operator: '{op}'")

    # 获取对应的 Z3 函数
    z3_func = op_to_z3_func[op]

    # 检查算子数量是否合法
    if op in ("not", "!") and len(operands) != 1:
        raise ValueError(f"Operator '{op}' requires exactly 1 operand")
    elif op in ("eq", "ne", "gt", "ge", "lt", "le", "==", "!=", ">", ">=", "<", "<=", "+", "-", "*", "/"):
        if len(operands) != 2:
            raise ValueError(f"Operator '{op}' requires exactly 2 operands")
    # 对于可变参数的运算符（如 And/Or），不检查数量

    # 动态调用 Z3 函数
    return z3_func(*operands)


def to_hashable(element):
    # 将任意类型的数组转换为可哈希的类型
    if isinstance(element, list):
        return tuple(to_hashable(e) for e in element)
    return element

def to_unique(l):
    # 去除数组里的重复元素
    if not isinstance(l, list):
        return l
    res = []
    s = set()
    for item in l:
        item_hash = to_hashable(item)
        if item_hash not in s:
            s.add(item_hash)
            res.append(item)
    return res

def sort_solutions(solutions, key_func=None):
    """
    对Z3求解器得到的解列表进行排序。
    
    参数:
    solutions (list): 要排序的解列表，每个元素是一个Z3模型。
    key_func (callable, optional): 用于生成排序键的函数，接收一个模型并返回可排序的值。默认为按变量名排序后的值元组。
    """
    if not solutions:
        return  # 无解，无需排序
    
    if key_func is None:
        # 提取所有变量并按名称排序
        vars = sorted(solutions[0], key=lambda v: v.name())
        
        def default_key(model):
            key = []
            for var in vars:
                val = model[var]
                if isinstance(val, IntNumRef):
                    key.append(val.as_long())
                elif isinstance(val, BoolRef):
                    key.append(is_true(val))
                elif isinstance(val, BitVecNumRef):
                    key.append(val.as_signed_long())
                else:
                    key.append(str(val))  # 其他类型转为字符串
            return tuple(key)
        
        key_func = default_key
    
    # 原地排序
    solutions.sort(key=key_func)