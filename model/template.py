from typing import List, Dict, Union, Callable, Optional
from pydantic import BaseModel, model_validator, ValidationError

# 定义变量结构
class DefinedVar(BaseModel):
    type: Optional[str] = None  # 变量类型，如 int、bool等
    domain: Optional[str] = None  # 变量的取值范围
    formula: Optional[str] = None # 部分变量需要用自定义算子随机初始化
    @model_validator(mode='after')
    def validate_exclusive_fields(self):
        # 确保要么只填 type + domain，要么只填 formula
        if self.formula:
            if self.type is not None or self.domain is not None:
                raise ValueError("Cannot have 'formula' along with 'type' or 'domain'")
        else:
            if self.type is None or self.domain is None:
                raise ValueError("Must provide both 'type' and 'domain' when 'formula' is not present")
        return self

# 符号定义
class DefinedSymbol(BaseModel):
    init: List[str]  # 符号的初始化表达式，字符串数组，作为主键
    attr: Optional[List[str]] = None  # 符号的属性，字符串数组，如["name"]
    type: Union[str, List[str]]  # 符号类型，如 Bool
    desc: Optional[Union[str, List[str]]] = None  # 自定义符号描述模板，缺省时会使用默认模板

    @model_validator(mode='before')
    def validate_type_desc_based_on_attr(cls, values):
        attr = values.get('attr')
        type_val = values.get('type')
        desc_val = values.get('desc')

        if attr is None:
            # 当 attr 为 None 时，type 应该是 str，desc 应该是 Optional[str]
            if isinstance(type_val, list):
                raise ValueError("When attr is None, type must be str")
            if desc_val is not None and isinstance(desc_val, list):
                raise ValueError("When attr is None, desc must be str or None")
        else:
            # 当 attr 是 list 时，type 和 desc 也应该是 list
            if not isinstance(type_val, list):
                raise ValueError("When attr is list, type must be list")
            if desc_val is not None and not isinstance(desc_val, list):
                raise ValueError("When attr is list, desc must be list or None")

        return values

# 衍生符号定义
class DerivedSymbol(BaseModel):
    init: list # 每一维的source
    amount: Optional[list] = None # 每一维的大小
    order: Optional[List[bool]] = None # 每次选择是选排列(true)还是组合(false)，默认全部为true
    init_cond: Optional[List[bool]] = None # init层选取时的约束，bool型数组，每个元素表示init中的每个source选取时是否可重复。默认为全false
    domain: str = None # 符号的个数
    domain_cond: bool = True # domain层上的约束；True表示domain层上元素不能一致，False无限制
    dim: int = 1 # 符号的维数（用于要生成多个相同的符号）
    dim_cond: Optional[list] = [] # dim层上的约束
    custom_cond: Optional[list] = [] # 自定义约束，需声明scope（作用层）、fields（涉及到的fields在init中的下标）、constraint（自定义函数字符串，用于表示约束）
    formula: Optional[str] # 衍生符号
    desc: str = "" # 符号描述

# 定义多个符号模板，每种符号的个数随机
class DerivedSymbols(BaseModel):
    total: str # 总符号数
    templates: List[DerivedSymbol] # 每个符号的模板

# 基础约束条件
class BaseCondition(BaseModel):
    formula: str  # 约束公式
    desc: Optional[str] = None  # 约束描述

# 额外约束条件
class ExtraCondition(BaseCondition):
    init: Optional[list] = None # 每一维的source
    amount: Optional[list] = None # 每一维的大小
    order: Optional[List[bool]] = None # 每次选择是选排列(true)还是组合(false)，默认全部为true
    init_cond: Optional[List[bool]] = None # init层选取时的约束，bool型数组，每个元素表示init中的每个source选取时是否可重复。默认为全false
    domain: Optional[str] = None  # 控制随机数量
    domain_cond: bool = True # domain层上的约束；True表示domain层上元素不能一致，False无限制
    custom_cond: Optional[list] = [] # 自定义约束，需声明scope（作用层）、fields（涉及到的fields在init中的下标）、constraint（自定义函数字符串，用于表示约束）     

# 查询问题
class QuerySelection(BaseModel):
    query_type: str = "single_choice" # 问题类型，单选题single_choice、问答题answer
    desc: str  # 问题描述
    init: list # 选项来源
    amount: Optional[list]  # 每个来源中选择的个数
    order: Optional[List[bool]] = None # 每次选择是选排列(true)还是组合(false)，默认第一维用false，其他维用true
    init_cond: Optional[List[bool]] = None # init层选取时的约束，bool型数组，每个元素表示init中的每个source选取时是否可重复。默认为全false
    opt_num: Optional[int] = 4  # 选项数量（可选）
    cond: str = 'any' # 可取"any"或"all"，表示对所有解成立，还是存在一组解成立
    opt_formula: str # 判断选项是否正确的条件表达式
    select_type: bool = True # 问题问的是需要选出正确的一项还是错误的一项
    opt_text: Optional[str] = None  # 选项文本格式
    ans_text: Optional[str] = None # 答案文本格式
    max_answer_num: Optional[str] = None # 断言，最大选项个数 
    custom_cond: Optional[list] = [] # 自定义约束，需声明scope（作用层）、fields（涉及到的fields在init中的下标）、constraint（自定义函数字符串，用于表示约束）     

class PostGen(BaseModel):
    post_gen_vars: Dict[str, str] = None # 从_sol（挑选的解）中选取值以定义新变量
    post_gen_conditions: Dict[str, BaseCondition] = None # 定义新约束
    
class Query(BaseModel):
    desc: str  # 问题描述
    ans_formula: str  # 答案生成公式
    ans_text: str  # 答案文本格式
    ans_assertion: Optional[str] = "len(_solutions) == 1" # 对答案的断言

# 主模板结构
class PuzzleTemplate(BaseModel):
    defined_vars: Dict[str, DefinedVar]  # 定义变量
    derived_vars: Optional[Dict[str, str]] = None  # 计算衍生变量
    custom_operator: Optional[Dict[str, str]] = None  # 自定义算子（函数名）
    defined_symbols: Dict[str, DefinedSymbol]  # 符号定义
    derived_symbols: Optional[Dict[str, Union[DerivedSymbol, DerivedSymbols]]] = None  # 符号定义
    base_conditions: Dict[str, BaseCondition]  # 基础约束
    extra_conditions: Dict[str, ExtraCondition]  # 额外约束
    #  assert_one_solution: bool = False # 是否需要保证只有一个解
    post_generation: Optional[PostGen] = None # 是否需要挑选一个解来组织问题; 值为None时表示不需要；
    query: Dict[str, Union[QuerySelection, Query]]  # 查询问题
    desc: str  # 文字描述

