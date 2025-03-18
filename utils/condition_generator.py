'''
该模块用来生成不同模板问题的约束条件
'''


from z3 import *


def gen_event_count_condition(events, fact, num):
    """
    返回事件数组中最多/最少/恰好有num个事件为真的条件。

    :param events: z3.Bool 类型的数组
    :param fact: 事件客观事实: "most"（最多）、"least"（最少）或 "equal"（恰好）。
    :param num: 数量，必须大于 0 且小于等于事件列表的长度
    """

    if type(events) == dict:
        events = events.values()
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

    return [Sum([If(v, 1, 0) for v in events]) == num]



if __name__ == "__main__":

    pass

    