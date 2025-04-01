import random

def generate_random_list(size, ele_type, ele_domain, cond):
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
        

# 生成一个长度为3，元素为3到5之间的整数，且总和为9的列表
lst = generate_random_list(3, 'int', [3, 5], ["lambda l: sum(l) == 10"])
print(lst)  # 例如输出: [3, 3, 3]

# 生成一个长度为2，元素为True，且所有元素为True的布尔列表
lst = generate_random_list(2, 'bool', [True], ["lambda l: all(l)"])
print(lst)  # 输出: [True, True]