import random
import z3
import math
import re

class ExprNode:
    def to_z3(self, vars): raise NotImplementedError
    def evaluate(self, values): raise NotImplementedError
    def to_latex(self, var_names): raise NotImplementedError
    def serialize(self): raise NotImplementedError

class Variable(ExprNode):
    def __init__(self, index): self.index = index
    def to_z3(self, vars):  return vars[self.index], []  # 无额外约束
    def evaluate(self, values): return values[self.index]
    def to_latex(self, var_names): return var_names[self.index]
    def serialize(self): return f"(Var {self.index})"

class Constant(ExprNode):
    def __init__(self, value): self.value = value
    def to_z3(self, _): return self.value, []  # 无额外约束
    def evaluate(self, _): return self.value
    def to_latex(self, _): return f"{self.value}"
    def serialize(self): return f"(Const {self.value})"

class Add(ExprNode):
    def __init__(self, left, right):
        self.left = left
        self.right = right
    def to_z3(self, vars): 
        left_expr, left_constraint = self.left.to_z3(vars)
        right_expr, right_constraint = self.right.to_z3(vars)
        return left_expr + right_expr, left_constraint + right_constraint
    def evaluate(self, values): return self.left.evaluate(values) + self.right.evaluate(values)
    def to_latex(self, var_names): return f"({self.left.to_latex(var_names)} + {self.right.to_latex(var_names)})"
    def serialize(self): return f"(Add {self.left.serialize()} {self.right.serialize()})"

class Subtract(ExprNode):
    def __init__(self, left, right):
        self.left = left
        self.right = right
    def to_z3(self, vars): 
        left_expr, left_constraint = self.left.to_z3(vars)
        right_expr, right_constraint = self.right.to_z3(vars)
        return left_expr - right_expr, left_constraint + right_constraint
    def evaluate(self, values): return self.left.evaluate(values) - self.right.evaluate(values)
    def to_latex(self, var_names): return f"({self.left.to_latex(var_names)} - {self.right.to_latex(var_names)})"
    def serialize(self): return f"(Sub {self.left.serialize()} {self.right.serialize()})"

class Multiply(ExprNode):
    def __init__(self, left, right):
        self.left = left
        self.right = right
    def to_z3(self, vars): 
        left_expr, left_constraint = self.left.to_z3(vars)
        right_expr, right_constraint = self.right.to_z3(vars)
        return left_expr * right_expr, left_constraint + right_constraint
    
    def evaluate(self, values): return self.left.evaluate(values) * self.right.evaluate(values)
    def to_latex(self, var_names): return f"{self.left.to_latex(var_names)} \\cdot {self.right.to_latex(var_names)}"
    def serialize(self): return f"(Mul {self.left.serialize()} {self.right.serialize()})"

class Divide(ExprNode):
    def __init__(self, num, den):
        self.num = num
        self.den = den

    def to_z3(self, vars):
        num_expr, num_constraint = self.num.to_z3(vars)
        den_expr, den_constraint = self.den.to_z3(vars)

        # Convert to Z3 Real if not already a Z3 expression
        if not isinstance(num_expr, z3.ExprRef):
            num_expr = z3.RealVal(num_expr)
        if not isinstance(den_expr, z3.ExprRef):
            den_expr = z3.RealVal(den_expr)

        # Only apply ToReal if the expression is an integer
        if z3.is_int(num_expr):
            num_expr = z3.ToReal(num_expr)
        if z3.is_int(den_expr):
            den_expr = z3.ToReal(den_expr)

        return (
            num_expr / den_expr,
            num_constraint + den_constraint + [den_expr != 0]
        )

    def evaluate(self, values): 
        den_val = self.den.evaluate(values)
        if den_val == 0: 
            raise ValueError("Division by zero")
        return self.num.evaluate(values) / den_val  # Python 默认是浮点除法

    def to_latex(self, var_names): 
        return f"\\frac{{{self.num.to_latex(var_names)}}}{{{self.den.to_latex(var_names)}}}"

    def serialize(self): 
        return f"(Div {self.num.serialize()} {self.den.serialize()})"

class Power(ExprNode):
    def __init__(self, var, exponent):
        self.var = var  # 必须是 Variable
        self.exponent = exponent  # 必须是正整数

    def to_z3(self, vars):
        var_expr, var_constraints = self.var.to_z3(vars)
        if not isinstance(var_expr, z3.ExprRef):
            var_expr = z3.RealVal(var_expr)
        # 确保指数是正整数
        if not isinstance(self.exponent, int) or self.exponent < 1:
            raise ValueError(f"Exponent must be a positive integer, got {self.exponent}")
        return var_expr ** self.exponent, var_constraints
    def evaluate(self, values):
        return self.var.evaluate(values) ** self.exponent

    def to_latex(self, var_names):
        var_name = self.var.to_latex(var_names)
        return f"{var_name}^{{{self.exponent}}}"

    def serialize(self):
        return f"(Power {self.var.serialize()} {self.exponent})"
    

class Comparison(ExprNode):
    OPS = {
        '<=': (lambda a,b: a <= b, r'\leq'),
        '>=': (lambda a,b: a >= b, r'\geq'),
        '==': (lambda a,b: a == b, '='),
        '<':  (lambda a,b: a < b, '<'),
        '>':  (lambda a,b: a > b, '>')
    }
    
    def __init__(self, left, op, right):
        self.left = left
        self.op = op
        self.right = right
    
    def to_z3(self, vars): 
        left_expr, left_constraint = self.left.to_z3(vars)
        right_expr, right_constraint = self.right.to_z3(vars)
        op_func, _ = Comparison.OPS[self.op]
        return (
            op_func(left_expr, right_expr),
            left_constraint + right_constraint
        )
    
    def evaluate(self, values): 
        return Comparison.OPS[self.op][0](self.left.evaluate(values), self.right.evaluate(values))
    
    def to_latex(self, var_names): 
        return f"{self.left.to_latex(var_names)} {Comparison.OPS[self.op][1]} {self.right.to_latex(var_names)}"
    
    def serialize(self): 
        return f"(Cmp {self.op} {self.left.serialize()} {self.right.serialize()})"

def to_value(s):
    # 先检查是否可以转换为整数（不含小数点或科学计数法）
    if '.' not in s and 'e' not in s.lower():
        try:
            return int(s)
        except ValueError:
            pass  # 如果不能转为整数，继续尝试转为浮点数
    # 尝试转为浮点数
    try:
        return float(s)
    except ValueError:
        raise ValueError(f"输入的字符串 '{s}' 不是有效的数值格式")
    
class FormulaConfig:
    def __init__(self, root, vars_num):
        self.root = root
        self.vars_num = vars_num
    
    def get_z3_expr(self, z3_vars):
        if len(z3_vars) != self.vars_num:
            raise ValueError(f"Expected {self.vars_num} variables, got {len(z3_vars)}")
        return self.root.to_z3(z3_vars)
    
    def get_value(self, values):
        if len(values) != self.vars_num:
            raise ValueError(f"Expected {self.vars_num} variables, got {len(values)}")
        try: 
            return self.root.evaluate(values)
        except Exception as e: 
            return f"Error: {str(e)}"
    
    def get_latex(self, vars):
        if len(vars) != self.vars_num:
            raise ValueError(f"Expected {self.vars_num} variables, got {len(vars)}")
        return self.root.to_latex(vars)
    
    def serialize(self): 
        return self.root.serialize()
    
    @classmethod
    def deserialize(cls, s, vars_num):
        def tokenize(s):
            return re.findall(r'[()]|[^()\s]+', s)

        def parse(tokens):
            stack = []
            current = []
            for token in tokens:
                if token == '(':
                    stack.append(current)
                    current = []
                elif token == ')':
                    if not stack:
                        raise ValueError("Unbalanced parentheses")
                    parent = stack.pop()
                    parent.append(current)
                    current = parent
                else:
                    current.append(token)
            if len(current) != 1:
                raise ValueError(f"Invalid structure: {current}")
            return current[0]

        def build_node(parts):
            if not isinstance(parts, list):
                if parts.startswith('Var'):
                    idx = int(parts[3:])
                    if idx >= vars_num:
                        raise ValueError(f"Variable index {idx} exceeds vars_num {vars_num}")
                    return Variable(idx)
                if parts.startswith('Const'):
                    return Constant(to_value(parts[5:]))
                try:
                    return Constant(to_value(parts))
                except ValueError:
                    raise ValueError(f"Unexpected token: {parts}")
            
            node_type = parts[0]
            
            if node_type == 'Cmp':
                if len(parts) != 4:
                    raise ValueError(f"Cmp requires 3 parts, got {len(parts)}")
                return Comparison(
                    left=build_node(parts[2]),
                    op=parts[1],
                    right=build_node(parts[3])
                )
            elif node_type == 'Const':
                if len(parts) != 2:
                    raise ValueError(f"Const requires 1 argument, got {len(parts)-1}")
                return Constant(to_value(parts[1]))
            elif node_type == 'Var':
                if len(parts) != 2:
                    raise ValueError(f"Var requires 1 argument, got {len(parts)-1}")
                idx = int(parts[1])
                if idx >= vars_num:
                    raise ValueError(f"Variable index {idx} exceeds vars_num {vars_num}")
                return Variable(idx)
            elif node_type in {'Add', 'Sub', 'Mul', 'Div'}:
                expected_args = 2
                if len(parts)-1 != expected_args:
                    raise ValueError(f"{node_type} requires {expected_args} arguments, got {len(parts)-1}")
                children = [build_node(child) for child in parts[1:]] 
                cls_map = {
                    'Add': Add,
                    'Sub': Subtract,
                    'Mul': Multiply,
                    'Div': Divide
                }
                return cls_map[node_type](*children)
            elif node_type == 'Power':
                if len(parts) != 3:
                    raise ValueError(f"Power requires 2 arguments (base, exponent), got {len(parts)-1}")
                var = build_node(parts[1])
                if not isinstance(var, Variable):
                    raise ValueError(f"Power base must be a Variable, got {type(var)}")
                try:
                    exponent = int(parts[2])
                    if exponent < 1:
                        raise ValueError(f"Exponent must be positive, got {exponent}")
                except ValueError:
                    raise ValueError(f"Invalid exponent: {parts[2]}")
                return Power(var, exponent)
            else:
                raise ValueError(f"Unsupported node type: {node_type}")

        try:
            # print("s: ", s)
            tokens = tokenize(s)
            # print("tokens: ", tokens)
            parsed = parse(tokens)
            # print("parsed: ", parsed)
            root = build_node(parsed)
            return cls(root, vars_num)
        except Exception as e:
            raise ValueError(f"Deserialization failed: {str(e)}\nInput: {s}")

def generate_expr(vars_num, depth=0, max_depth=5, allow_const=True, 
                 force_var=False, parent_op=None, allow_power=True, max_const=10):
    """
    生成表达式树

    参数:
        vars_num (int): 变量个数，决定生成的变量索引范围（0到vars_num-1）
        depth (int): 当前递归深度，用于控制表达式复杂度，默认为0
        max_depth (int): 最大递归深度，控制表达式最大复杂度，默认为5
        allow_const (bool): 是否允许生成常数项，默认为True
        force_var (bool): 是否强制生成变量（当allow_const为False时自动生效），默认为False
        parent_op (str): 父节点操作类型，用于某些操作的特殊处理，默认为None
        allow_power (bool): 是否允许生成幂运算（x²或x³），默认为True
        max_const (int): 生成常数的最大值，默认为10

    返回:
        Expression: 生成的表达式树对象（可能是Variable, Constant, Add, Subtract, Multiply或Power）
        
    注意:
        1. 当depth >= max_depth时，会强制生成叶子节点（变量或常数）
        2. 乘法运算会特殊处理，确保不会生成两个常数相乘的情况
        3. 幂运算只允许x²或x³的形式
        4. 加减法会防止生成两个常数相加/减的情况
    """
    if depth >= max_depth:
        if force_var or not allow_const:
            return Variable(random.randint(0, vars_num - 1))
        else:
            return random.choice([
                Variable(random.randint(0, vars_num - 1)),
                Constant(random.randint(1, max_const))
            ])
    
    # 调整操作类型概率分布
    op_weights = {
        'Add': 4,
        'Subtract': 3,
        'Multiply': 2,
        'Power': 1 if allow_power else 0  # 根据参数决定是否允许幂运算
    }
    op_types = [op for op, w in op_weights.items() if w > 0]
    weights = [w for op, w in op_weights.items() if w > 0]
    
    op_type = random.choices(op_types, weights=weights, k=1)[0]

    if op_type == 'Power' and allow_power:
        # 幂运算的底数必须是单一变量
        var = Variable(random.randint(0, vars_num - 1))
        exponent = random.choice([2, 3])  # 只允许x²或x³
        return Power(var, exponent)

    elif op_type == 'Multiply':
        # 生成左操作数（强制为常数或简单变量）
        left = generate_expr(
            vars_num, depth+1, max_depth, 
            allow_const=True, 
            force_var=False,
            parent_op='Multiply',
            allow_power=allow_power
        )
        
        # 生成右操作数（强制为另一种类型）
        if isinstance(left, Constant):
            right = generate_expr(
                vars_num, depth+1, max_depth,
                allow_const=False,
                force_var=True,
                parent_op='Multiply',
                allow_power=allow_power
            )
        else:
            right = Constant(random.randint(2, max_const))
        
        return Multiply(left, right)

    else:  # Add/Subtract
        left = generate_expr(
            vars_num, depth+1, max_depth, 
            allow_const, 
            force_var=False,
            parent_op=op_type,
            allow_power=allow_power
        )
        right = generate_expr(
            vars_num, depth+1, max_depth, 
            allow_const,
            force_var=False,
            parent_op=op_type,
            allow_power=allow_power
        )
        
        # 防止两边都是常数
        if isinstance(left, Constant) and isinstance(right, Constant):
            if random.choice([True, False]):
                left = Variable(random.randint(0, vars_num - 1))
            else:
                right = Variable(random.randint(0, vars_num - 1))
        
        return Add(left, right) if op_type == 'Add' else Subtract(left, right)

def generate_formula(vars_num, is_cond=False, allow_power=True, max_depth=5):
    """
    生成单个数学公式表达式
    
    参数:
        vars_num (int): 变量个数，决定生成的变量索引范围（0到vars_num-1）
        is_cond (bool): 是否生成比较条件表达式（如x > 0），默认为False
        allow_power (bool): 是否允许生成幂运算（x²或x³），默认为True
        max_depth (int): 表达式树的最大深度，控制表达式复杂度，默认为5
        
    返回:
        str: 序列化后的公式配置字符串
        
    注意:
        1. 当is_cond为True时，会生成与0比较的条件表达式
        2. 比较运算符从['<=', '>=', '==', '<', '>']中随机选择
    """
    expr = generate_expr(vars_num, max_depth=max_depth, allow_power=allow_power)
    if is_cond:
        op = random.choice(['<=', '>=', '==', '<', '>'])
        comparison = Comparison(expr, op, Constant(0))
        return FormulaConfig(comparison, vars_num).serialize()
    else:
        return FormulaConfig(expr, vars_num).serialize()

def generate_formulas(formula_num, vars_num, is_cond=False, allow_power=True, max_depth=5):
    """
    生成指定数量的合法公式
    
    参数:
        formula_num (int): 需要生成的公式数量
        vars_num (int): 变量数量
        is_cond (bool): 是否生成比较表达式（如x > 0），默认为False
        allow_power (bool): 是否允许使用幂运算（x²,x³等），默认为True
        max_depth (int): 表达式树的最大深度，控制表达式复杂度，默认为5
        
    返回:
        list[str]: 包含所有有效公式的列表，每个元素是序列化后的公式配置字符串
        
    异常:
        ValueError: 当无法生成任何有效公式时抛出
        
    注意:
        1. 会进行多次尝试直到生成足够数量的有效公式或达到最大尝试次数
        2. 每个生成的公式都会经过有效性验证
        3. 确保不会生成重复的公式
    """
    def is_valid(formula, allow_power):
        try:
            cfg = FormulaConfig.deserialize(formula, vars_num)
            
            # 检查使用的变量集合
            used_vars = set()
            
            # 检查节点是否合法，并记录变量使用
            def check_node(node):
                if isinstance(node, Variable):
                    used_vars.add(node.index)
                    return True
                elif isinstance(node, Power):
                    if not allow_power:  # 如果不允许幂运算
                        return False
                    if not isinstance(node.var, Variable):
                        return False
                    if node.exponent < 1:
                        return False
                    used_vars.add(node.var.index)
                    return True
                elif isinstance(node, Multiply):
                    # 检查乘法是否有一边是常数
                    left_const = isinstance(node.left, Constant)
                    right_const = isinstance(node.right, Constant)
                    if not left_const and not right_const:
                        return False
                return True
            
            # 广度优先遍历检查所有节点
            from collections import deque
            queue = deque([cfg.root])
            while queue:
                node = queue.popleft()
                if not check_node(node):
                    return False
                
                # 添加子节点到队列
                if hasattr(node, 'left'):
                    queue.append(node.left)
                if hasattr(node, 'right'):
                    queue.append(node.right)
                if hasattr(node, 'var') and not isinstance(node, Power):
                    queue.append(node.var)
                if hasattr(node, 'num'):
                    queue.append(node.num)
                    queue.append(node.den)
            
            # 检查是否使用了至少一个变量
            if not used_vars:
                return False
                
            return True
        except Exception as e:
            print(f"Validation failed: {str(e)}")
            return False

    valid_formulas = []
    attempts = 0
    max_attempts = formula_num * 10
    
    while len(valid_formulas) < formula_num and attempts < max_attempts:
        attempts += 1
        try:
            new_formula = generate_formula(vars_num, is_cond, allow_power, max_depth=max_depth)
            if is_valid(new_formula, allow_power) and new_formula not in valid_formulas:
                valid_formulas.append(new_formula)
        except Exception as e:
            continue
    
    if not valid_formulas:
        raise ValueError(f"Failed to generate any valid formulas after {max_attempts} attempts")
    
    return valid_formulas

def build_system(configs, vars, var_names=None):
    """
    构建方程系统，生成Z3表达式和LaTeX格式字符串
    
    参数:
        configs (list[str]): 序列化后的公式配置列表
        vars (list): Z3变量列表
        var_names (list[str], optional): 变量名称列表，用于LaTeX输出
        
    返回:
        dict: 包含以下键的字典:
            - 'z3_expr': 所有公式的Z3表达式列表
            - 'z3_constraint': 所有约束条件的列表
            - 'latex_str': 系统的LaTeX格式字符串表示
            
    注意:
        1. 当只有一个公式时，返回单个LaTeX表达式
        2. 多个公式时会用cases环境包裹
        3. 自动添加幂运算的正指数约束
    """
    vars = list(vars)
    vars_num = len(vars)
    configs = [FormulaConfig.deserialize(config, vars_num=vars_num) for config in configs]
    # print("configs: ", configs)
    
    z3_vars = vars
    str_vars = var_names if var_names else [v.decl().name() for v in vars]
    
    # 收集所有表达式和约束
    all_exprs = []
    all_constraints = []
    
    for config in configs:
        expr, constraints = config.root.to_z3(z3_vars)
        all_exprs.append(expr)
        all_constraints.extend(constraints)
        if isinstance(config.root, Power):
            all_constraints.append(config.root.exponent > 0)
    
    # print("all_exprs: ", all_exprs)
    # print("all_constraints: ", all_constraints)
    
    return {
        'z3_expr': all_exprs,
        'z3_constraint': all_constraints,
        'latex_str': r'\begin{cases} ' + ' \\\\ '.join(
            [config.get_latex(str_vars) for config in configs]
        ) + r' \end{cases}' if len(configs) > 1 else configs[0].get_latex(str_vars)
    }

def get_formula_value(config, values): 
    """
    计算给定变量值时公式的值
    
    参数:
        config (str): 序列化后的公式配置
        values (list): 变量值列表，顺序对应变量索引
        
    返回:
        float: 公式计算结果
        
    注意:
        1. 变量值列表长度必须与公式中变量数量匹配
        2. 会处理所有支持的运算类型（加减乘除、幂运算等）
    """
    return FormulaConfig.deserialize(config, vars_num=len(values)).get_value(values)

if __name__ == "__main__":
    configs = generate_formulas(formula_num=2, vars_num=3, is_cond=True)
    print("configs:", configs)
    
    vars = [z3.Real('x'), z3.Real('y'), z3.Real('z')]
    
    system = build_system(configs, vars)
    print("Generated System:")
    print(system['latex_str'])
    
    solver = z3.Solver()
    solver.add(system['z3_expr'])
    print("\nZ3 Constraints:", solver)