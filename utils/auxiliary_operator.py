'''
该模块用来存放辅助算子
'''

import string


def generate_letters(n):
    '''
    返回 n 个按字母表顺序的序列（A, B, C, ...）
    '''
    return string.ascii_uppercase[:n]