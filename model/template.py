from typing import List, Dict, Union, Callable, Optional
from pydantic import BaseModel

# 定义变量结构
class DefinedVar(BaseModel):
    type: str  # 变量类型，如 int、bool等
    domain: str  # 变量的取值范围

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

