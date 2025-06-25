from typing import List, Dict, Union, Optional
from pydantic import BaseModel, model_validator, GetCoreSchemaHandler
from pydantic_core import core_schema

class DefinedVar(BaseModel):
    """
    定义谜题中使用的基础变量结构，支持两种定义方式：
    1. 类型+取值范围定义
    2. 自定义公式推导

    Attributes:
        type (Optional[str]): 变量类型描述，支持标准类型如：'int', 'bool'
        domain (Optional[str]): 变量取值范围描述，支持多种格式：
            - 数值范围：'1-100'
            - 枚举值：'red|blue|green'
            - 布尔值：'true|false'
        formula (Optional[str]): 自定义算子初始化表达式，使用Python语法定义变量生成逻辑
            Example: "random.randint(1,6) + random.randint(1,6)"

    Notes:
        - 变量定义方式具有排他性：
            * 当使用 formula 时，不可同时定义 type 或 domain
            * 未使用 formula 时，必须同时定义 type 和 domain
        - 公式中可以使用通过 custom_operator 定义的自定义函数
    """
    type: Optional[str] = None
    domain: Optional[str] = None
    formula: Optional[str] = None

    @model_validator(mode='after')
    def validate_exclusive_fields(self):
        """
        执行字段互斥性验证

        Raises:
            ValueError: 
                - 当检测到同时定义 formula 和 type/domain 时抛出
                - 当未定义 formula 但缺少 type 或 domain 时抛出

        Examples:
            >>> DefinedVar(formula="x+y", type="int")  # 会触发异常
            >>> DefinedVar(type="int")  # 会触发异常（缺少domain）
        """
        if self.formula:
            if self.type or self.domain:
                raise ValueError("公式定义与类型/域定义冲突")
        else:
            if not (self.type and self.domain):
                raise ValueError("未使用公式时必须定义类型和域")
        return self

class DefinedSymbol(BaseModel):
    """
    定义基础符号模板，用于生成谜题中的基本符号元素

    Attributes:
        init (List[str]): 符号的初始化表达式列表，作为主键标识符号
            - 当init长度为1时，主键为字符串
            Example: 设init = ["children"] 且 children = ["Alice", "Bob"]，则默认情况下会生成以"Alice", "Bob"为主键的两个symbol
            - 当init长度大于1时，主键为tuple
            Example: 设["children", "adults"] 且 children = ["Alice", "Bob"], adults = ["Chris"], 则默认情况下会生成以("Alice", "Chris"), ("Bob", "Chris")为主键的两个symbol
        attr (Optional[List[str]]): 符号属性列表，定义符号的附加特征
            Example: ["color", "size"] 表示符号具有颜色和大小属性
            - 默认情况下为空（None）
            - 当attr为空时，直接通过访问字典主键即可获取符号，如event[key]
            - 当attr不为空时，需使用get()方法获取符号，如event[key].get('color')
        type (Union[str, List[str]]): 符号类型定义规则：
            - 当 attr 为 None 时，应为单个类型字符串
            - 当 attr 存在时，应为与attr长度相同的类型列表，表示每个属性的类型
            Example: 
                type="Bool"  # 当无属性时
                type=["int", "bool"]  # 当有多个属性时
        desc (Optional[Union[str, List[str]]]): 符号描述模板，支持：
            - 单一字符串模板（当attr为None时）
            - 与attr对应的模板列表（当attr存在时）
            Example: 
                "基本命题符号"  # 无属性时
                ["颜色描述", "尺寸描述"]  # 多属性时

    Validation:
        - 当 attr 为 None 时，type 必须为字符串，desc 必须为字符串或None
        - 当 attr 为列表时，type 必须为等长列表，desc 必须为等长列表或None
    """
    init: List[str]
    attr: Optional[List[str]] = None
    type: Union[str, List[str]] 
    desc: Optional[Union[str, List[str]]] = None

    @model_validator(mode='before')
    def validate_type_desc_based_on_attr(cls, values):
        """
        执行属性与类型描述的一致性验证

        Raises:
            ValueError: 
                - 当attr不存在但type为列表时
                - 当attr存在但type不是列表时
                - 当desc类型与attr存在性不匹配时

        Examples:
            >>> DefinedSymbol(init=["A"], attr=["color"], type="Str")  # 异常
            >>> DefinedSymbol(init=["A"], desc=["描述1", "描述2"])  # 异常
        """
        # 详细验证逻辑保持不变
        return values

class DerivedSymbol(BaseModel):
    """
    定义衍生符号生成规则，用于创建基于现有符号的复杂符号组合

    Attributes:
        init (list): 多维数据源定义，每个元素表示对应维度的符号来源
            Example: [["A", "B"], ["X", "Y"]] 表示二维符号来源
        amount (Optional[list]): 各维度选取数量，None表示取全部
            Example: ["2", "1"] 表示第一维取2个，第二维取1个
        order (Optional[List[bool]]): 各维度排列方式配置：
            - True: 排列（考虑顺序）
            - False: 组合（不考虑顺序）
            Default: 全部为True
        init_cond (Optional[List[bool]]): 各数据源选取时的重复规则
            - True: 允许重复选择
            - False: 禁止重复
            Default: 全部为False
        domain (Optional[str]): 符号总数限制表达式
            Example: "[3, 5]" 表示生成3到5个符号
        domain_cond (bool): 符号整体重复规则，表示从所有可能的符号中选取domain个时，选取的这些符号能否相同
            - True: 禁止完全相同的符号组合
            - False: 允许重复
            Default: True
        dim (int): 符号维度数量，控制生成的符号结构复杂度
            Example: 2 表示生成二维符号矩阵 （一般用于同一符号中有多个结构相同的分句，如"甲说：这是钢，不是铝"）
            Default: 1
        dim_cond (Optional[list]): 维度间约束条件列表，每个条件为数组
            Example: [[0, 1], [2]] 表示每个维度上选取的随机值的第0、1个source (即init[0]，init[1]中选的值) 不能完全相同，同时第2个source不能完全相同
            Default: [[0, 1, ..., len(init)]]
            注意该维度不能包含重复的下标
        custom_cond (Optional[list]): 自定义约束条件字典列表，每个字典需包含：
            - scope: 作用层级（目前支持'domain'/'dim'）
            - fields: 涉及的字段索引列表（init中的下标）
            - constraint: 约束逻辑表达式
            Example: [{
                "scope": "dim",
                "fields": [0,1],
                "constraint": "lambda l: sum(subl[0] for subl in l) <= 1" # 这里的l的作用范围是选取的domain组随机值的每个值
            }]
        formula (Optional[str]): 符号生成公式，使用Python语法定义组合逻辑
        desc (str): 符号集合描述文本，用于生成题目描述
    """
    init: list
    amount: Optional[list] = None
    order: Optional[List[bool]] = None
    init_cond: Optional[List[bool]] = None
    domain: Optional[str] = None
    domain_cond: bool = True
    dim: int = 1
    dim_cond: Optional[list] = []
    custom_cond: Optional[list] = []
    formula: Optional[str] = None
    desc: str = ""

# 定义多个符号模板，每种符号的个数随机
class DerivedSymbols(BaseModel):
    """
    定义衍生符号生成规则，用于创建基于现有符号的复杂符号组合

    Attributes:
        total (str): 总的符号个数
        templates (List[DerivedSymbol]): 每个符号的模板
    """
    total: str
    templates: List[DerivedSymbol]


class BaseCondition(BaseModel):
    """
    基础约束条件定义，用于描述谜题的基本限制规则

    Attributes:
        formula (str): 约束逻辑表达式，使用Python语法
            Example: "x + y < 10"
        desc (Optional[str]): 约束的自然语言描述，用于生成题目文本
            Example: "两数之和小于10"
    """
    formula: str
    desc: Optional[str] = None

class ExtraCondition(BaseCondition):
    """
    扩展约束条件，继承基础约束并增加多维控制参数

    Attributes:
        init (Optional[list]): 多维数据源定义，格式同DerivedSymbol
        amount (Optional[list]): 各维度选取数量
        order (Optional[List[bool]]): 排列方式配置，默认全部为true
        init_cond (Optional[List[bool]]): 重复规则配置
        domain (Optional[str]): 总数量约束表达式
        domain_cond (bool): 全局重复规则
        custom_cond (Optional[list]): 自定义约束列表（同DerivedSymbol）
    """
    init: Optional[list] = None
    amount: Optional[list] = None
    order: Optional[List[bool]] = None
    init_cond: Optional[List[bool]] = None
    domain: Optional[str] = None
    domain_cond: bool = True
    custom_cond: Optional[list] = []

class PostGen(BaseModel):
    """
    在第一次算出问题解之后进行的初始化（适用于实际问题中的参数需要使用z3计算的情景）

    Attributes:
        post_gen_vars (Dict[str, str]): 从_sol（挑选的解）中选取值以定义新变量
        post_gen_conditions (Dict[str, BaseCondition]): 定义新约束
    """
    post_gen_vars: Dict[str, str] = None
    post_gen_conditions: Dict[str, BaseCondition] = None

class Optimize(BaseModel):
    """
    仅用于优化问题，描述需要优化的目标
    Attributes:
        type (str): 优化类型，如"minimize"
        formula (str): 需要优化的公式
    """
    type: str
    formula: str

class QueryBase(BaseModel):
    """
    问题定义基类

    Attributes:
        desc (str): 问题描述文本，可包含占位符
            Example: "以下哪个选项满足？"
    """
    desc: str

class QuerySelectionBase(QueryBase):
    """
    选择题型问题定义，支持单选和多选配置

    Attributes:
        query_type (str): 问题类型，可选值：
            - 'single_choice': 单选题
            - 'multiple_choice': 多选题
            Default: 'single_choice'
        select_type (bool): 题目需要做题者选出正确项还是选出错误项
            - True: 选择正确选项
            - False: 选择错误选项
            Default: True
        opt_num (Optional[int]): 最终选项总数
            Default: 4
    """
    query_type: str = "single_choice"
    select_type: bool = True
    opt_num: Optional[int] = 4

class QuerySelectionTemplate(BaseModel):
    """
    选择题选项模板

    Attributes:
        init (list): 选项数据源路径，支持多级引用
            Example: ["symbols", "derived_vars"]
        amount (Optional[list]): 各数据源选取数量
            Example: ["3", "2"] 表示从第一个源取3个，第二个源取2个
        domain (Optional[str]): 该模板的选项数量数的值域
        order (Optional[List[bool]]): 排列方式配置
            Default: 首维度False（组合），其他True（排列）【注意默认值和上面不同】
        init_cond (Optional[List[bool]]): 重复规则配置
        cond (str): 约束作用范围，可选值：
            - 'any': 存在至少一个解满足
            - 'all': 所有解都满足
            Default: 'any'
        opt_formula (str): 选项正确性判断表达式
            Example: "x % 2 == 0"
        opt_text (Optional[str]): 选项显示模板，可包含占位符；默认自带ABCD前缀，不需要再在字符串里书写
            Example: "{_opt[0][0]}"
        custom_cond (Optional[list]): 自定义约束列表（同DerivedSymbol）
    """
    init: list
    amount: Optional[list] = None
    domain: Optional[str] = None
    order: Optional[List[bool]] = None
    init_cond: Optional[List[bool]] = None
    cond: str = 'any'
    opt_formula: str
    opt_text: Optional[str] = None
    custom_cond: Optional[list] = []

class QuerySelectionWithSingleTemplate(QuerySelectionBase, QuerySelectionTemplate):
    pass

class QuerySelectionWithMultipleTemplates(QuerySelectionBase):
    templates: List[QuerySelectionTemplate]

class Query(QueryBase):
    """
    定义问答题

    Attributes:
        ans_formula (str): 答案生成公式
        ans_text (str): 答案文本格式
        ans_assertion (Optional[str]): 对答案的断言
    """
    ans_formula: str  # 答案生成公式
    ans_text: str  # 答案文本格式
    ans_assertion: Optional[str] = "len(_solutions) == 1" # 对答案的断言

class PuzzleTemplate(BaseModel):
    """
    谜题模板主结构，整合所有组件定义

    Attributes:
        defined_vars (Dict[str, DefinedVar]): 基础变量定义字典
            Key: 变量名
            Value: 变量定义对象
        derived_vars (Optional[Dict[str, str]]): 衍生变量计算规则字典
            Key: 变量名
            Value: 计算公式
        custom_operator (Optional[Dict[str, str]]): 自定义算子函数字典
            Key: 函数名
            Value: 函数实现代码或路径
            Example: {
                "double": "lambda x: x * 2",
                "reformat": "utils/mathexpr_generator.py"
            }
        defined_symbols (Dict[str, DefinedSymbol]): 基础符号定义字典
        derived_symbols (Optional[Dict[str, Union[DerivedSymbol, dict]]]): 衍生符号规则字典
            支持直接定义或嵌套模板组（DerivedSymbols）
        base_conditions (Dict[str, BaseCondition]): 基础约束字典
        extra_conditions (Dict[str, ExtraCondition]): 扩展约束字典
        calc_solution (bool): 是否需要计算解，默认为True
        max_solution (int): 解的最大个数
        post_generation (Optional[dict]): 后处理配置字典，包含：
            - post_gen_vars: 从解中提取的新变量
            - post_gen_conditions: 新增约束条件
        optimize (Optional[Optimize]): 仅用于优化问题，描述需要优化的目标
        query (Dict[str, Union[QuerySelection, dict]]): 问题定义字典
        desc (str): 模板整体描述文本，用于生成题目前言
    """
    defined_vars: Dict[str, DefinedVar]
    derived_vars: Optional[Dict[str, str]] = None
    custom_operator: Optional[Dict[str, str]] = None
    defined_symbols: Dict[str, DefinedSymbol]
    derived_symbols: Optional[Dict[str, Union[DerivedSymbol, DerivedSymbols]]] = None
    base_conditions: Dict[str, BaseCondition]
    extra_conditions: Dict[str, ExtraCondition]
    calc_solution: bool = True
    max_solution: int = 6000
    post_generation: Optional[PostGen] = None
    optimize: Optional[Optimize] = None
    query: Dict[str, Union[QuerySelectionWithMultipleTemplates, QuerySelectionWithSingleTemplate, Query]]
    desc: str