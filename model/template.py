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
    init: Optional[str] # 符号的初始化表达式
    type: str  # 符号类型，如 Bool
    desc: Optional[str] = None # 自定义符号描述模板，缺省时会使用默认模板

# 衍生符号定义
class DerivedSymbol(BaseModel):
    init: list # 每一维的source
    amount: Optional[list] = None # 每一维的大小
    domain: str # 符号的个数
    domain_cond: bool = True # domain层上的约束；True表示domain层上元素不能一致，False无限制
    dim: int = 1 # 符号的维数（用于要生成多个相同的符号）
    dim_cond: Optional[list] = [] # dim层上的约束
    custom_cond: Optional[list] = [] # 自定义约束，需声明scope（作用层）、fields（涉及到的fields在init中的下标）、constraint（自定义函数字符串，用于表示约束）
    formula: Optional[str] # 衍生符号

# 基础约束条件
class BaseCondition(BaseModel):
    formula: str  # 约束公式
    desc: Optional[str] = None  # 约束描述

# 额外约束条件
class ExtraCondition(BaseCondition):
    init: list # 每一维的source
    amount: Optional[list] = None # 每一维的大小
    domain: Optional[str] = None  # 控制随机数量
    assertion: Optional[str] = None # 控制随机数生成的条件        

# 查询问题
class QuerySelection(BaseModel):
    desc: str  # 问题描述
    init: list # 选项来源
    amount: list # 每个来源中选择的个数
    opt_num: Optional[int] = 4  # 选项数量（可选）
    opt_formula: str  # 选项生成公式
    opt_text: str  # 选项文本格式
    
class Query(BaseModel):
    desc: str  # 问题描述
    ans_formula: str  # 答案生成公式
    ans_text: str  # 答案文本格式

# 主模板结构
class PuzzleTemplate(BaseModel):
    defined_vars: Dict[str, DefinedVar]  # 定义变量
    derived_vars: Optional[Dict[str, str]] = None  # 计算衍生变量
    custom_operator: Optional[Dict[str, str]] = None  # 自定义算子（函数名）
    defined_symbols: Dict[str, DefinedSymbol]  # 符号定义
    derived_symbols: Optional[Dict[str, DerivedSymbol]] = None  # 符号定义
    base_conditions: Dict[str, BaseCondition]  # 基础约束
    extra_conditions: Dict[str, ExtraCondition]  # 额外约束
    query: Dict[str, Union[QuerySelection, Query]]  # 查询问题
    desc: str  # 文字描述

