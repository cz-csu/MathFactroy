'''
该模块用来生成不同模板问题的约束条件
'''


from z3 import *
from utils.auxiliary_operator import CustomSym


def gen_event_count_condition(events, fact, num=0):
    """
    返回事件数组中最多/最少/恰好有num个事件为真的条件。

    :param events: z3.Bool 类型的数组
    :param fact: 事件客观事实: "most"（最多）、"least"（最少）或 "equal"（恰好）。
    :param num: 数量，必须大于 0 且小于等于事件列表的长度
    """

    if type(events) == dict:
        events = events.values()
    elif isinstance(events, CustomSym):
        events = events.to_list()
        
    n = len(events)
    
    # 检查 num 的范围
    if num <= 0:
        num = 0
    elif num > n:
        num = n
    
    if fact == "most":
        return [Sum([If(v, 1, 0) for v in events]) <= num]

    if fact == "least":
        return [Sum([If(v, 1, 0) for v in events]) >= num]

    if fact == "equal":
        return [Sum([If(v, 1, 0) for v in events]) == num]

    if fact == "distinct":
        return [Distinct(*events)]

def gen_multi_event_count_condition(events, op, target):
    """
    根据多维事件数组生成条件。

    :param events: 事件数组，每个元素是一个symbol
    :param op: 算子，如wc (word count)
    :param target: 条件的目标值
    """
    # events = zip(*events)
    # print(events)
    if op == "wc":
        constraints = []
        group_counts = []
        # allowed_counts = [i for i, cnt in enumerate(target) if cnt > 0]

        # 生成每组的真事件数并添加范围约束
        for group in events:
            count = Sum([If(e, 1, 0) for e in group])
            group_counts.append(count)
            # constraints.append(Or([count == k for k in allowed_counts]))  # 每组必须符合允许的计数

        # 添加分布约束
        for i, required in enumerate(target):
            if required < 0:
                raise ValueError(f"Invalid target count at index {i}: {required}")
            if required == 0:
                continue
            
            # 统计实际满足i个真事件的组数
            actual = Sum([If(gc == i, 1, 0) for gc in group_counts])
            constraints.append(actual == required)

        return constraints


if __name__ == "__main__":

    pass

    