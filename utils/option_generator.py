'''
该模块用来生成不同问题的问题选项
'''


import itertools
from z3 import *
from random import choice, sample
from utils.auxiliary_operator import CustomSym
import time

def get_TF_events_for_each_solution(events, solutions, require=True):
    """
    返回solutions中每一个可行解中值为真/假的事件。

    :param events: z3.Bool 类型的数组
    :param solutions: 多个 Solver.model() 组成的数组
    :param require: 要求事件为真（True）还是假（False）。
    """
    
    return [[var for var in events if (model[var] == require) or (model[var] == None) ] for model in solutions]
    


def get_required_non_solutions(solutions, conditions = [], num = 5):
    """
    找出满足条件（conditions）的num个不为solutions的 非可行解，用于做非正确选项。
    
    :param solutions: 多个 Solver.model() 组成的数组
    :param conditions: 非正确选项需要满足的条件
    :param num: 返回多少组非正确选项
    """

    # 创建求解器
    solver = Solver()

    # 排除可行解
    for model in solutions:
        solver.add(Or([var() != model[var] for var in model]))

    # 添加额外约束
    if len(conditions):
        solver.add(And(*conditions))

    current_num = 0

    non_solutions = []
    while current_num < num and solver.check() == sat:
        model = solver.model()  # 获取当前解
        non_solutions.append(model)  # 保存解
        # 添加排除条件：排除当前解的所有变量赋值
        block = [var() != model[var] for var in model]  # model[var()] 等价 model[var]
        solver.add(Or(block))  # 要求至少有一个变量与当前解不同
        current_num += 1
    
    satisfied_res, unsatisfied_res = solutions, non_solutions
    def work(res):
        _ans = []
        for sol in res:
            _res = []
            for var in sol:
                if sol[var] == True:
                    _res.append(var())
            _ans.append(tuple(_res))
        return _ans
    return work(satisfied_res), work(unsatisfied_res)
def find_always_TF_events(events, solutions, require=True):
    """
    找出在所有可行解 (solutions) 中始终为 True/False 的事件 (events)。
    
    :param events: z3.Bool 类型的数组
    :param solutions: 多个 Solver.model() 组成的数组
    :param require: 要求事件为真（True）还是假（False）。
    :return: 在所有 solutions 中始终为 True 的事件列表satisfied_res，以及不满足条件的结果unsatisfied_res
    """
    satisfied_res = []
    unsatisfied_res = []
    
    for event in events:
        # 检查 event 是否在所有 solutions 里都为 True
        # if all(solution.eval(event, model_completion=True) == True for solution in solutions):
        if all(model[event] == require for model in solutions):
            satisfied_res.append(event)
        else:
            unsatisfied_res.append(event)
    
    return satisfied_res, unsatisfied_res

def find_required_event_groups(events, solutions, formula, cond = "all", event_num = [2], order = None, init_cond = None, custom_cond = [], env = {}):
    """
    找到在所有可行解中满足条件的event_num个事件。
    默认为找出所有最多只有1个为真的2个事件

    :param events: 事件数组，同DSL中init
    :param solutions: 可行解数组（Z3 模型数组）
    :param formula: 同DSL中formula
    :param cond: 对所有解都满足（"all"）还是存在一个满足的解（"any")即可，同DSL中cond
    :param event_num: 数组，每个子事件的数量，同DSL中amount
    :param order: 同DSL中order
    :param init_cond: 同DSL中init_cond
    :param custom_cond: 同DSL中custom_cond
    :param env: 导入translator生成的程序中的环境变量
    :return: 返回满足条件的事件对列表satisfied及其下标列表satisfied_indices，以及不满足条件的组合unsatisfied及其下标列表unsatisfied_indices
    """
    if init_cond is None:
        init_cond = [False for i in range(len(events))]
    
    if order is None:
        order = [False if i == 0 else True for i in range(len(events))]

    for i in range(len(events)):
        if len(events[i]) < event_num[i] and init_cond[i] == False:
            raise Exception(f"Cannot select {event_num[i]} distinct items from {events[i]}")
        if type(events[i]) != list:
            if isinstance(events[i], CustomSym):
                events[i] = events[i].to_list()
            else:
                events[i] = list(events[i])

    satisfied_indices = []
    unsatisfied_indices = []

    # # 第1维用combinations，其他维用permutations
    # combs = (
    #     itertools.combinations(range(len(events[0])), event_num[0]),
    # ) if init_cond[0] == False else (
    #     itertools.combinations_with_replacement(range(len(events[0])), event_num[0]),
    # )
    # if len(events) == 1:
    #     indices = itertools.product(*combs)
    # else:
    #     perms = (
    #         itertools.permutations(range(len(group)), num) if replacement_allowed == False else itertools.product(range(len(group)), repeat=num)
    #         for group, num, replacement_allowed in zip(events[1:], event_num[1:], init_cond[1:])
    #     )
    #     indices = itertools.product(*combs, *perms)

    # 根据order和init_cond生成各维度的迭代器
    generators = []
    for group, num, replacement_allowed, is_perm in zip(events, event_num, init_cond, order):
        if is_perm:
            # 处理排列维度
            if replacement_allowed:
                gen = itertools.product(range(len(group)), repeat=num)
            else:
                gen = itertools.permutations(range(len(group)), num)
        else:
            # 处理组合维度
            if replacement_allowed:
                gen = itertools.combinations_with_replacement(range(len(group)), num)
            else:
                gen = itertools.combinations(range(len(group)), num)
        generators.append(gen)

    # 生成所有维度的笛卡尔积
    indices = itertools.product(*generators)

    check = all if cond == 'all' else any
    compiled_formula = compile(formula, "<string>", "eval")
    base_env = {**env, **globals()}
    for indices_comb in list(indices):
        # 将索引转换为对应事件
        event_comb = []
        for i, sub_indices in enumerate(indices_comb):
            event_comb.append([events[i][idx] for idx in sub_indices])
        # print(event_comb)
        # 判断当前索引是否满足custom_cond
        ok = True
        for cond in custom_cond:
            if not eval(cond["constraint"], {**base_env, "_opt": event_comb, "_solutions": solutions}):
                ok = False
        if not ok:
            continue

        if check(eval(compiled_formula, {**base_env, "_model": _model, "_opt": event_comb}) for _model in solutions):
            satisfied_indices.append(indices_comb)
        else:
            unsatisfied_indices.append(indices_comb)

    # 转换为事件对象列表
    satisfied = [
        tuple(tuple(events[i][idx] for idx in sub_indices) for i, sub_indices in enumerate(comb))
        for comb in satisfied_indices
    ]
    unsatisfied = [
        tuple(tuple(events[i][idx] for idx in sub_indices) for i, sub_indices in enumerate(comb))
        for comb in unsatisfied_indices
    ]

    return satisfied_indices, unsatisfied_indices, satisfied, unsatisfied


def find_always_TF_combined_events(events, solutions, require=True, num=2):
    """
    分析 events 在 solutions 中，哪 num 个 events 的组合一定同时为真或假。
    
    参数:
        events: List[BoolRef], Z3 布尔变量数组（事件数组）。
        solutions: List[Model], 多组可行解（solver.model() 的数组）。
        require: bool, 要求事件为真（True）还是假（False）。
        num: int, 限定的事件组合数量。当 num = 1 时，退化成 find_always_TF_events
    
    返回:
        List[Tuple[BoolRef]], 满足条件的 num 个 events 组合列表。
    """
    result = []
    
    # 遍历所有 num 个 events 的组合
    for event_comb in itertools.combinations(events, num):
        # 检查该组合是否在所有解中同时满足 require 条件
        if all(all(model[event] == require for event in event_comb) for model in solutions):
            result.append(event_comb)
    
    return result



if __name__ == "__main__":

    print(find_always_TF_events("abc", [{"a": True, "b": True, "c": None}, {"a": True, "b": False, "c": True}]))
    print(find_always_TF_combined_events("abc", [{"a": True, "b": True, "c": True}, {"a": True, "b": False, "c": True}]))

    