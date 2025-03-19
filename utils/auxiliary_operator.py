'''
该模块用来存放辅助算子
'''

import string
import itertools
import random

def generate_letters(n):
    '''
    返回 n 个按字母表顺序的序列（A, B, C, ...）
    '''
    return string.ascii_uppercase[:n]

def choose(candidates, group_size, group_num):
    if type(candidates) == dict:
        candidates = candidates.values()
    # 生成所有唯一的组合，确保顺序不影响
    unique_combinations = set()
    for comb in itertools.combinations(candidates, group_size):
        unique_combinations.add(comb)
    all_combinations = list(unique_combinations)
    m = len(all_combinations)
    
    if m == 0:
        return []
    
    if group_num <= m:
        return random.sample(all_combinations, group_num)
    else:
        base = group_num // m
        remainder = group_num % m
        result = []
        
        # 添加基数次数的组合，每次打乱顺序
        for _ in range(base):
            shuffled = random.sample(all_combinations, m)
            result.extend(shuffled)
        
        # 处理余数部分
        if remainder > 0:
            shuffled_remainder = random.sample(all_combinations, m)
            result.extend(shuffled_remainder[:remainder])
        
        # 打乱整个结果列表以确保随机性
        random.shuffle(result)
        return result
    
def mapSolutionsToVar(satisfied_solutions, unsatisfied_solutions, events):
    def work(sols):
        res = []
        for solution in sols:
            vars = []
            for var in solution:
                tmp = [key for key, val in events.items() if val == var][0]
                vars.append(tmp)
            res.append(tuple(vars))
        return res
    return work(satisfied_solutions), work(unsatisfied_solutions)