# operation_13_0.py
import random

def format_complex(a: int, b: int) -> str:
    """
    将实部a与虚部b格式化为字符串：a+bi
    约定：b<0时输出形如 a-{|b|}i，即直接拼接符号；不含空格，使用小写i
    """
    if b >= 0:
        return f"{a}+{b}i"
    return f"{a}{b}i"


def linear_combo_format(a1: int, b1: int, a2: int, b2: int, r: int, s: int, second_sign: int) -> str:
    """
    计算 r*(a1+ b1 i) + second_sign * s*(a2+ b2 i)，并以 a+bi 形式返回字符串
    second_sign 取值为 +1 或 -1
    """
    A = r * a1 + second_sign * s * a2
    B = r * b1 + second_sign * s * b2
    return format_complex(A, B)


def choose_sign() -> int:
    """
    随机返回 +1 或 -1
    """
    return 1 if random.random() < 0.5 else -1


def rand_nonzero_int(min_abs: int, max_abs: int) -> int:
    """
    在区间 [-max_abs, -min_abs] ∪ [min_abs, max_abs] 之间随机取一个非零整数
    """
    val = random.randint(min_abs, max_abs)
    return val if random.random() < 0.5 else -val


def gen_equations(coef_max: int, eq_num: int, a_true: int, b_true: int, c_true: int, d_true: int):
    """
    生成 eq_num 条同部线性复数方程，每条方程形如：
      s1*p1*Z1 + s2*p2*Z2 的实部之和等于 t_real
      s1*p1*Z1 + s2*p2*Z2 的虚部之和等于 t_imag
    其中 p1, p2 ∈ [1, coef_max]，s1, s2 ∈ {+1, -1}。
    至少前两条线索的系数矩阵可逆（保证唯一解）。
    返回列表，每项为字典：
      {
        'p1': int, 'p2': int,
        's1': int, 's2': int,
        't_real': int, 't_imag': int
      }
    """
    # 第一条线索
    p1 = random.randint(1, coef_max)
    p2 = random.randint(1, coef_max)
    s1 = choose_sign()
    s2 = choose_sign()
    t1_real = s1 * p1 * a_true + s2 * p2 * c_true
    t1_imag = s1 * p1 * b_true + s2 * p2 * d_true
    eqs = [{
        'p1': p1, 'p2': p2,
        's1': s1, 's2': s2,
        't_real': t1_real, 't_imag': t1_imag
    }]

    # 第二条线索，确保矩阵可逆：p1*q2 != p2*q1
    while True:
        q1 = random.randint(1, coef_max)
        q2 = random.randint(1, coef_max)
        if p1 * q2 != p2 * q1:
            break
    s1b = choose_sign()
    s2b = choose_sign()
    t2_real = s1b * q1 * a_true + s2b * q2 * c_true
    t2_imag = s1b * q1 * b_true + s2b * q2 * d_true
    eqs.append({
        'p1': q1, 'p2': q2,
        's1': s1b, 's2': s2b,
        't_real': t2_real, 't_imag': t2_imag
    })

    # 若需要第三条线索，则生成一致且冗余的约束（不与前两条重复）
    if eq_num >= 3:
        while True:
            r1 = random.randint(1, coef_max)
            r2 = random.randint(1, coef_max)
            # 避免与前两条完全重复的系数组合
            if not ((r1 == p1 and r2 == p2) or (r1 == q1 and r2 == q2)):
                break
        s1c = choose_sign()
        s2c = choose_sign()
        t3_real = s1c * r1 * a_true + s2c * r2 * c_true
        t3_imag = s1c * r1 * b_true + s2c * r2 * d_true
        eqs.append({
            'p1': r1, 'p2': r2,
            's1': s1c, 's2': s2c,
            't_real': t3_real, 't_imag': t3_imag
        })

    return eqs


def get_eq_desc(eq: dict) -> str:
    """
    根据单条同部线索的字典生成中文描述，无英文引号。
    输出两条：一条针对实部，一条针对虚部。均为整数等式，不追加 i。
    """
    def term(sign: int, coef: int, zname: str) -> str:
        return ('＋' if sign == 1 else '−') + str(coef) + '×' + zname

    left = term(eq.get('s1', 1), eq.get('p1', 1), 'Z1') + ' ' + term(eq.get('s2', 1), eq.get('p2', 1), 'Z2')
    real_line = left + ' 的实部之和等于 ' + str(eq.get('t_real', 0))
    imag_line = left + ' 的虚部之和等于 ' + str(eq.get('t_imag', 0))
    # 使用显式 \n 以避免解析误差
    return real_line + '\\n' + imag_line + '\\n'


def gen_mixed_equations(coef_max: int, mix_num: int, a_true: int, b_true: int, c_true: int, d_true: int):
    """
    生成 mix_num 条交叉线索，每条线索形如：
      m*Re(Z1) + s*n*Im(Z2) = T1
      m*Im(Z1) + s*n*Re(Z2) = T2
    返回列表，每项为字典：
      {
        'm': int, 'n': int, 's': int,
        't_mreal': int, 't_mimag': int
      }
    """
    eqs = []
    for _ in range(mix_num):
        m = random.randint(1, coef_max)
        n = random.randint(1, coef_max)
        s = choose_sign()
        t_mreal = m * a_true + s * n * d_true
        t_mimag = m * b_true + s * n * c_true
        eqs.append({
            'm': m, 'n': n, 's': s,
            't_mreal': t_mreal, 't_mimag': t_mimag
        })
    return eqs


def get_mix_desc(mix: dict) -> str:
    """
    根据单条交叉线索的字典生成中文描述，无英文引号。
    明确两条等式分别作用于实部与虚部，均为整数等式。
    """
    sgn = '＋' if mix.get('s', 1) == 1 else '−'
    part1 = str(mix.get('m', 1)) + '×' + 'Z1' + '的实部 与 ' + sgn + str(mix.get('n', 1)) + '×' + 'Z2' + '的虚部 之和等于 ' + str(mix.get('t_mreal', 0))
    part2 = str(mix.get('m', 1)) + '×' + 'Z1' + '的虚部 与 ' + sgn + str(mix.get('n', 1)) + '×' + 'Z2' + '的实部 之和等于 ' + str(mix.get('t_mimag', 0))
    return part1 + '\\n' + part2 + '\\n'


def parity_tag(x: int) -> int:
    """
    返回x的奇偶性标签：偶数为0，奇数为1
    """
    return 0 if (x % 2) == 0 else 1


def complex_op(*args, **kwargs):
    """
    兼容外部合成器的占位函数，避免 ImportError。
    题目未使用该函数，但需要存在以供外部导入。
    """
    return None


def sign_symbol(sign: int) -> str:
    """
    将 +1 或 -1 渲染为全角＋或−，用于题干展示
    """
    return '＋' if sign == 1 else '−'