# logic_18_0.py

import random
from typing import List


def _map_label_for_method(psi_on_A: bool, method: str) -> str:
    """
    根据随机映射 psi_on_A，返回指定方法对应的选项标签 'A' 或 'B'。
    method: 'psi' 表示 Ψ方法；'cmd' 表示 ⌘方法。
    """
    if method not in ('psi', 'cmd'):
        raise ValueError('method 必须为 psi 或 cmd')
    if psi_on_A:
        # A -> Ψ方法, B -> ⌘方法
        return 'A' if method == 'psi' else 'B'
    else:
        # A -> ⌘方法, B -> Ψ方法
        return 'B' if method == 'psi' else 'A'


# ---------- 抽样与互斥工具（提升多样性与鲁棒性） ----------

def choose_core_attrs(pool: List[str], count: int) -> List[str]:
    """
    从pool中无放回抽取count个核心属性。
    """
    if not isinstance(pool, list) or not isinstance(count, int):
        raise ValueError('choose_core_attrs 参数类型错误')
    if count < 1 or count > len(pool):
        raise ValueError('choose_core_attrs 抽样数量非法')
    return random.sample(pool, count)


def choose_plus_attr(pool: List[str], used: List[str]) -> str:
    """
    从pool-used中抽取一个加Ψ属性。
    """
    remaining = [x for x in pool if x not in set(used)]
    if not remaining:
        raise ValueError('choose_plus_attr 无可用剩余属性')
    return random.choice(remaining)


def choose_noise_attr(pool: List[str], used1: List[str], used2: str) -> str:
    """
    从pool中排除used1（列表）与used2（单个）后，抽取噪声属性。
    """
    ban = set(used1) | {used2}
    remaining = [x for x in pool if x not in ban]
    if not remaining:
        raise ValueError('choose_noise_attr 无可用剩余属性')
    return random.choice(remaining)


def choose_life_conds(pool: List[str], count: int) -> List[str]:
    """
    从生命条件池无放回抽取count个条件。
    """
    if not isinstance(pool, list) or not isinstance(count, int):
        raise ValueError('choose_life_conds 参数类型错误')
    if count < 1 or count > len(pool):
        raise ValueError('choose_life_conds 抽样数量非法')
    return random.sample(pool, count)


# ---------- 题面推理函数（答案计算） ----------

def get_reasoning_method_q1(psi_on_A: bool, core_attrs: List[str], psi_plus_attr: str) -> str:
    """
    小问1：正向类比（Ψ方法）
    校验：被推断属性 psi_plus_attr 必须不在核心属性 core_attrs 中。
    满足则返回 Ψ方法对应标签 [[A]] 或 [[B]]（受 psi_on_A 影响）。
    """
    if not isinstance(core_attrs, list) or not isinstance(psi_plus_attr, str):
        raise ValueError('输入类型错误')
    # 唯一性与合理性校验：加Ψ属性不能和核心属性重复
    if psi_plus_attr in core_attrs:
        raise ValueError('加Ψ属性不应包含在核心属性集中')
    label = _map_label_for_method(psi_on_A, 'psi')
    return f'[[{label}]]'


def get_reasoning_method_q2(psi_on_A: bool) -> str:
    """
    小问2：负向类比（⌘方法）
    返回 ⌘方法对应标签 [[A]] 或 [[B]]（受 psi_on_A 影响）。
    """
    label = _map_label_for_method(psi_on_A, 'cmd')
    return f'[[{label}]]'


def get_attribute_class_q3(core_attrs: List[str], target_attr: str) -> str:
    """
    小问3：属性类型归类
    若目标属性在核心属性集中，则为Ψ属性，答案 [[A]]；
    若目标属性不在核心属性集中，则为加Ψ属性，答案 [[B]]。
    """
    if not isinstance(core_attrs, list) or not isinstance(target_attr, str):
        raise ValueError('输入类型错误')
    return '[[A]]' if target_attr in core_attrs else '[[B]]'


def get_validity_q4(missing_all: bool) -> str:
    """
    小问4：若按⌘方法进行推断，结论是否有效。
    - 若另一天体 Z 在所列条件上“全部不具备”，则⌘方法适用，答案 [[A]]（有效）。
    - 若仅“不具备其中若干项”，则⌘方法前提不满足，答案 [[B]]（无效）。
    """
    return '[[A]]' if missing_all else '[[B]]'


def get_validity_q5(missing_core_k: int) -> str:
    """
    小问5：若按Ψ方法进行推断，结论是否有效。
    - 若对象B具备全部Ψ属性（缺失数量 missing_core_k == 0），则Ψ方法适用，答案 [[A]]（有效）。
    - 若对象B缺失任意Ψ属性（missing_core_k > 0），则Ψ方法前提不满足，答案 [[B]]（无效）。
    """
    if not isinstance(missing_core_k, int) or missing_core_k < 0:
        raise ValueError('missing_core_k 非法')
    return '[[A]]' if missing_core_k == 0 else '[[B]]'


def validate_uniqueness(
    obs_count: int,
    core_attrs: List[str],
    psi_plus_attr: str,
    life_cond_count: int,
    psi_on_A: bool,
    q4_missing_all: bool,
    q3_target_attr: str,
    q5_missing_core_k: int
) -> bool:
    """
    唯一性与一致性验证：
    1. 边界校验：样本与条件数量下限，属性类型合法且不重叠。
    2. 当前 A/B 映射下计算 q1/q2/q3/q4/q5 标准答案，并与反转映射对比：
       - q1、q2 在映射反转后答案必须改变（方法识别受映射影响）。
       - q3、q4、q5 与映射无关，应保持不变（前提完备性与适用性判断）。
    """
    # 基本边界
    if not isinstance(obs_count, int) or not isinstance(life_cond_count, int):
        return False
    if obs_count < 3:
        return False
    if life_cond_count < 3:
        return False
    if not isinstance(core_attrs, list) or not isinstance(psi_plus_attr, str):
        return False
    if len(core_attrs) == 0:
        return False
    # 加Ψ属性不能与核心属性重复
    if psi_plus_attr in core_attrs:
        return False
    # q3 目标属性合法
    if not isinstance(q3_target_attr, str):
        return False
    # q5 缺失数量合法
    if not isinstance(q5_missing_core_k, int) or q5_missing_core_k < 0:
        return False

    # 当前映射下答案
    try:
        a1 = get_reasoning_method_q1(psi_on_A, core_attrs, psi_plus_attr)
        a2 = get_reasoning_method_q2(psi_on_A)
        a3 = get_attribute_class_q3(core_attrs, q3_target_attr)
        a4 = get_validity_q4(q4_missing_all)
        a5 = get_validity_q5(q5_missing_core_k)
    except Exception:
        return False

    # 反转映射下的答案
    flipped = not psi_on_A
    try:
        b1 = get_reasoning_method_q1(flipped, core_attrs, psi_plus_attr)
        b2 = get_reasoning_method_q2(flipped)
        b3 = get_attribute_class_q3(core_attrs, q3_target_attr)
        b4 = get_validity_q4(q4_missing_all)
        b5 = get_validity_q5(q5_missing_core_k)
    except Exception:
        return False

    # q1 和 q2 在映射反转后答案必须改变；q3、q4、q5 与映射无关应保持不变
    if a1 == b1:
        return False
    if a2 == b2:
        return False
    if a3 != b3:
        return False
    if a4 != b4:
        return False
    if a5 != b5:
        return False

    # 通过全部校验
    return True