# operation_11_5.py
import random
from typing import List, Tuple, Dict, Any, Union

from z3 import And, Or, BoolVal  # noqa: F401


def op_yen(a: int, b: int) -> int:
    """
    自定义运算 ¥ 的实现：a¥b = a^b - b^a，要求 a,b 为正整数。
    """
    if not (isinstance(a, int) and isinstance(b, int)):
        raise TypeError("op_yen expects integer arguments")
    if a <= 0 or b <= 0:
        raise ValueError("op_yen expects positive integers")
    return pow(a, b) - pow(b, a)


def compute_expr(x: int, y: int, z: int) -> int:
    """
    备用示例函数：当前未直接在 YAML 中使用。
    """
    if not all(isinstance(t, int) for t in (x, y, z)):
        raise TypeError("X, Y, Z must be integers")
    if x <= 0 or y <= 0 or z <= 0:
        raise ValueError("X, Y, Z must be positive")
    return op_yen(y, z)


def compute_expr_terms(x: int, y: int, z: int, terms: List[Tuple[Union[int, str], Union[int, str]]]) -> int:
    """
    根据项列表计算表达式总值。每个项为 (A, B)，A 或 B 可为 'X','Y','Z' 或正整数。
    """
    mapping = {'X': x, 'Y': y, 'Z': z}
    total = 0
    for a, b in terms:
        av = mapping[a] if isinstance(a, str) else a
        bv = mapping[b] if isinstance(b, str) else b
        if not (isinstance(av, int) and isinstance(bv, int)):
            raise TypeError("terms must map to integers")
        if av <= 0 or bv <= 0:
            raise ValueError("¥ expects positive integers in evaluation")
        total += op_yen(av, bv)
    return total


def _term_to_text(t: Tuple[Union[int, str], Union[int, str]]) -> str:
    def atom(a: Union[int, str]) -> str:
        return str(a) if isinstance(a, int) else a
    return f"{atom(t[0])}¥{atom(t[1])}"


def _ineq_text(t: str) -> str:
    if t == 'x_ge_y':
        return "X 不小于 Y"
    if t == 'x_le_y':
        return "X 不大于 Y"
    if t == 'y_ge_z':
        return "Y 不小于 Z"
    if t == 'y_le_z':
        return "Y 不大于 Z"
    if t == 'x_ge_z':
        return "X 不小于 Z"
    if t == 'x_le_z':
        return "X 不大于 Z"
    if t == 'all_distinct':
        return "X Y Z 互不相等"
    if t == 'x_even':
        return "X 为偶数"
    if t == 'x_odd':
        return "X 为奇数"
    if t == 'y_even':
        return "Y 为偶数"
    if t == 'y_odd':
        return "Y 为奇数"
    if t == 'z_even':
        return "Z 为偶数"
    if t == 'z_odd':
        return "Z 为奇数"
    return ""


def _coeff_row_for_eq(eq_type: str, params: Any) -> List[int]:
    """
    将约束类型映射到线性系数行 [coef_x, coef_y, coef_z]
    """
    if eq_type == 'sum_pair_xy':
        return [1, 1, 0]
    if eq_type == 'sum_pair_xz':
        return [1, 0, 1]
    if eq_type == 'sum_pair_yz':
        return [0, 1, 1]
    if eq_type == 'xy_weighted':
        a, b, _ = params
        return [a, b, 0]
    if eq_type == 'xz_weighted':
        a, b, _ = params
        return [a, 0, b]
    if eq_type == 'yz_weighted':
        a, b, _ = params
        return [0, a, b]
    if eq_type == 'xyz_weighted':
        u, v, w, _ = params
        return [u, v, w]
    if eq_type == 'sum_xyz':
        return [1, 1, 1]
    # 不等式或非线性提示不参与满秩检查
    return [0, 0, 0]


def _det3(a11: int, a12: int, a13: int,
          a21: int, a22: int, a23: int,
          a31: int, a32: int, a33: int) -> int:
    return (
        a11 * (a22 * a33 - a23 * a32)
        - a12 * (a21 * a33 - a23 * a31)
        + a13 * (a21 * a32 - a22 * a31)
    )


def build_blueprint(min_val: int, max_val: int) -> Dict[str, Any]:
    """
    生成完整蓝图，并保证前三条线性约束满秩（唯一解）：
    - 真值 (x,y,z)
    - 线性约束类型与参数 eq_types, eq_params，约束文本 texts
    - q1 表达式项 expr_terms 与表达式文本 expr_text（限制项规模：仅允许 变量-小常数 或 小常数-变量 形态）
    """
    if not (isinstance(min_val, int) and isinstance(max_val, int)):
        raise TypeError("min_val and max_val must be integers")
    if min_val <= 0 or max_val <= 0 or min_val + 2 > max_val:
        raise ValueError("invalid range for blueprint")

    # 幂规模软限制至 12，同时保证上界不低于下界，避免空区间
    upper = max(min(max_val, 12), min_val)

    for _ in range(200):
        x = random.randint(min_val, upper)
        y = random.randint(min_val, upper)
        z = random.randint(min_val, upper)

        eq_types: List[str] = []
        eq_params: List[Any] = []
        texts: List[str] = []

        # 约束1：二元和
        pair_sum_types = ['sum_pair_xy', 'sum_pair_xz', 'sum_pair_yz']
        eq1_choice = random.choice(pair_sum_types)
        if eq1_choice == 'sum_pair_xy':
            sp = x + y
            eq_types.append('sum_pair_xy'); eq_params.append(sp)
            texts.append(f"X 与 Y 的和等于 {sp}")
            used_pairs = {('X', 'Y')}
        elif eq1_choice == 'sum_pair_xz':
            sp = x + z
            eq_types.append('sum_pair_xz'); eq_params.append(sp)
            texts.append(f"X 与 Z 的和等于 {sp}")
            used_pairs = {('X', 'Z')}
        else:
            sp = y + z
            eq_types.append('sum_pair_yz'); eq_params.append(sp)
            texts.append(f"Y 与 Z 的和等于 {sp}")
            used_pairs = {('Y', 'Z')}

        # 约束2：二元加权和（不与约束1重复变量对）
        weighted_choices = ['xy_weighted', 'xz_weighted', 'yz_weighted']

        def pair_of(t: str):
            if t == 'xy_weighted':
                return ('X', 'Y')
            if t == 'xz_weighted':
                return ('X', 'Z')
            return ('Y', 'Z')

        candidates2 = [t for t in weighted_choices if pair_of(t) not in used_pairs]
        second_pick = random.choice(candidates2)
        a = random.choice([1, 2, 3])
        b = random.choice([1, 2, 3])
        if second_pick == 'xy_weighted':
            c = a * x + b * y
            eq_types.append('xy_weighted'); eq_params.append((a, b, c))
            texts.append(f"{a} 倍的 X 与 {b} 倍的 Y 的和等于 {c}")
        elif second_pick == 'xz_weighted':
            c = a * x + b * z
            eq_types.append('xz_weighted'); eq_params.append((a, b, c))
            texts.append(f"{a} 倍的 X 与 {b} 倍的 Z 的和等于 {c}")
        else:  # yz_weighted
            c = a * y + b * z
            eq_types.append('yz_weighted'); eq_params.append((a, b, c))
            texts.append(f"{a} 倍的 Y 与 {b} 倍的 Z 的和等于 {c}")

        # 约束3：三元和或三元加权和
        third_pick = random.choice(['xyz_weighted', 'sum_xyz'])
        if third_pick == 'xyz_weighted':
            u = random.choice([1, 2])
            v = random.choice([1, 2])
            w = random.choice([1, 2])
            t = u * x + v * y + w * z
            eq_types.append('xyz_weighted'); eq_params.append((u, v, w, t))
            texts.append(f"{u} 倍的 X 加 {v} 倍的 Y 加 {w} 倍的 Z 的和等于 {t}")
        else:
            t = x + y + z
            eq_types.append('sum_xyz'); eq_params.append(t)
            texts.append(f"X 与 Y 与 Z 的和等于 {t}")

        # 满秩性检查（三条线性约束）
        r1 = _coeff_row_for_eq(eq_types[0], eq_params[0])
        r2 = _coeff_row_for_eq(eq_types[1], eq_params[1])
        r3 = _coeff_row_for_eq(eq_types[2], eq_params[2])
        det = _det3(r1[0], r1[1], r1[2], r2[0], r2[1], r2[2], r3[0], r3[1], r3[2])
        if det == 0:
            continue

        # 约束4：方向性不等式或互异或奇偶性（与真值一致）
        ineq_candidates: List[str] = []
        ineq_candidates.extend(['x_ge_y' if x >= y else 'x_le_y'])
        ineq_candidates.extend(['y_ge_z' if y >= z else 'y_le_z'])
        ineq_candidates.extend(['x_ge_z' if x >= z else 'x_le_z'])

        if x != y and y != z and x != z and random.choice([True, False]):
            ineq_candidates.append('all_distinct')

        parity_pool = []
        parity_pool.append('x_even' if x % 2 == 0 else 'x_odd')
        parity_pool.append('y_even' if y % 2 == 0 else 'y_odd')
        parity_pool.append('z_even' if z % 2 == 0 else 'z_odd')
        if random.choice([True, False]):
            ineq_candidates.append(random.choice(parity_pool))

        ineq_type = random.choice(ineq_candidates)
        eq_types.append(ineq_type); eq_params.append(None)
        text = _ineq_text(ineq_type)
        if text:
            texts.append(text)

        # 表达式构造（规模受控）：仅允许 (变量, 小常数) 或 (小常数, 变量)，小常数 ∈ {2,3,4}
        small_consts = [2, 3, 4]
        var_list = ['X', 'Y', 'Z']
        random.shuffle(var_list)

        # 至少 3 项，覆盖至少两个不同变量
        terms: List[Tuple[Union[int, str], Union[int, str]]] = []

        # 前两项覆盖两个不同变量
        for i in range(2):
            v = var_list[i]
            c = random.choice(small_consts)
            if random.choice([True, False]):
                terms.append((v, c))  # v^c - c^v
            else:
                terms.append((c, v))  # c^v - v^c

        # 第三项：可选第三个变量或复用前两个变量之一
        v3 = var_list[2]
        c3 = random.choice(small_consts)
        if random.choice([True, False]):
            terms.append((v3, c3))
        else:
            terms.append((c3, v3))

        # 20% 概率增加第 4 项，增强多样性
        if random.random() < 0.2:
            v_extra = random.choice(['X', 'Y', 'Z'])
            c_extra = random.choice(small_consts)
            if random.choice([True, False]):
                terms.append((v_extra, c_extra))
            else:
                terms.append((c_extra, v_extra))

        expr_text = " 加 ".join(_term_to_text(t) for t in terms)

        return {
            'x': x,
            'y': y,
            'z': z,
            'eq_types': eq_types,
            'params': eq_params,
            'texts': texts,
            'expr_terms': terms,
            'expr_text': expr_text
        }

    raise RuntimeError("failed to build a full-rank blueprint after retries")


def apply_eq(xv, yv, zv, eq_type: str, params: Any):
    """
    将约束类型与参数转换为 Z3 约束（BoolRef）。
    xv, yv, zv 为 Z3 IntRef。
    """
    if eq_type == 'xy_sum':
        s = params
        return xv + yv == s
    if eq_type == 'yz_diff':
        d = params
        return yv - zv == d
    if eq_type == 'zy_diff':
        d = params
        return zv - yv == d
    if eq_type == 'xz_diff':
        d = params
        return xv - zv == d
    if eq_type == 'xy_diff':
        d = params
        return xv - yv == d
    if eq_type == 'sum_pair_xz':
        sp = params
        return xv + zv == sp
    if eq_type == 'sum_pair_xy':
        sp = params
        return xv + yv == sp
    if eq_type == 'sum_pair_yz':
        sp = params
        return yv + zv == sp
    if eq_type == 'xz_weighted':
        a, b, c = params
        return a * xv + b * zv == c
    if eq_type == 'xy_weighted':
        a, b, c = params
        return a * xv + b * yv == c
    if eq_type == 'yz_weighted':
        a, b, c = params
        return a * yv + b * zv == c
    if eq_type == 'xyz_weighted':
        u, v, w, t = params
        return u * xv + v * yv + w * zv == t
    if eq_type == 'sum_xyz':
        t = params
        return xv + yv + zv == t
    if eq_type == 'x_ge_y':
        return xv >= yv
    if eq_type == 'x_le_y':
        return xv <= yv
    if eq_type == 'y_ge_z':
        return yv >= zv
    if eq_type == 'y_le_z':
        return yv <= zv
    if eq_type == 'x_ge_z':
        return xv >= zv
    if eq_type == 'x_le_z':
        return xv <= zv
    if eq_type == 'all_distinct':
        return And(xv != yv, yv != zv, xv != zv)
    if eq_type == 'x_even':
        return (xv % 2) == 0
    if eq_type == 'x_odd':
        return (xv % 2) == 1
    if eq_type == 'y_even':
        return (yv % 2) == 0
    if eq_type == 'y_odd':
        return (yv % 2) == 1
    if eq_type == 'z_even':
        return (zv % 2) == 0
    if eq_type == 'z_odd':
        return (zv % 2) == 1
    return BoolVal(True)


def gen_triple(min_val: int, max_val: int) -> List[int]:
    """
    备用函数：在闭区间 [min_val, max_val] 内随机生成一个三元组 [X, Y, Z]。
    """
    if not (isinstance(min_val, int) and isinstance(max_val, int)):
        raise TypeError("min_val and max_val must be integers")
    if min_val <= 0 or max_val <= 0 or min_val > max_val:
        raise ValueError("invalid range for gen_triple")
    return [random.randint(min_val, max_val) for _ in range(3)]