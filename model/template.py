from typing import List, Dict, Union, Callable, Optional
from pydantic import BaseModel

# 定义变量结构
class DefinedVar(BaseModel):
    type: str  # 变量类型，如 int、bool 等
    domain: str  # 变量的取值范围

# 符号定义
class Symbol(BaseModel):
    init: str  # 符号的初始化表达式
    type: str  # 符号类型，如 Bool

# 基础约束条件
class BaseCondition(BaseModel):
    formula: str  # 约束公式
    desc: Optional[str] = None  # 约束描述

# 额外约束条件
class ExtraCondition(BaseCondition):
    domain: Optional[str] = None  # 控制随机数量
    pool_vals: Optional[str] = None  # 约束变量的来源

# 查询问题
class Query(BaseModel):
    desc: str  # 问题描述
    opt_num: Optional[int] = None  # 选项数量（可选）
    opt_formula: Optional[str] = None  # 选项生成公式
    opt_text: Optional[str] = None  # 选项文本格式

# 主模板结构
class PuzzleTemplate(BaseModel):
    defined_vars: Dict[str, DefinedVar]  # 定义变量
    custom_operator: Optional[Dict[str, str]] = None  # 自定义算子（函数名）
    derived_vars: Dict[str, str]  # 计算衍生变量
    symbols: Dict[str, Symbol]  # 符号定义
    base_conditions: Dict[str, BaseCondition]  # 基础约束
    extra_conditions: Dict[str, ExtraCondition]  # 额外约束
    query: Dict[str, Query]  # 查询问题
    desc: str  # 文字描述

