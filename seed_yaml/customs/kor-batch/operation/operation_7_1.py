# operation_7_5.py
# 自定义算子文件：用于采样、规则描述、计算与校验（直接计算类）
import random
from typing import Optional, Dict, Any, Tuple


def _round(x: float, ndigits: int = 2) -> float:
    return float(f'{x:.{ndigits}f}')


def format_num(x: float, decimals: int = 2) -> str:
    """将数值格式化为固定小数位的字符串"""
    fmt = f'{{:.{decimals}f}}'
    return fmt.format(x)


def sample_return(lo: float = -5.0, hi: float = 12.0, decimals: int = 2) -> float:
    """采样资产日收益，单位为百分比数值，如3.25表示3.25%"""
    val = random.uniform(lo, hi)
    return _round(val, decimals)


def sample_weight(lo: float = 0.30, hi: float = 0.70, decimals: int = 2) -> float:
    """采样融合权重p，限定在[0.30, 0.70]以保证两资产共同影响"""
    p = random.uniform(lo, hi)
    return _round(p, decimals)


def sample_a_coef() -> float:
    """采样线性系数a，排除0，避免退化"""
    choices = [0.30, 0.50, 0.80, 1.00, 1.20, 1.50]
    return random.choice(choices)


def sample_fee_base(lo: float = -2.0, hi: float = 2.5, decimals: int = 2) -> float:
    """采样基础手续费（第一问对应的f）"""
    f = random.uniform(lo, hi)
    return _round(f, decimals)


def sample_delta(lo: float = 0.10, hi: float = 0.80, decimals: int = 2) -> float:
    """采样两问之间的手续费差额delta（正数）"""
    d = random.uniform(lo, hi)
    return _round(d, decimals)


# --------- 规则模板采样与描述 ---------
def _resample_nonzero(rand_fun, decimals: int) -> float:
    """辅助：确保采样后不为0"""
    last = 0.0
    for _ in range(10):
        v = rand_fun()
        last = v
        if _round(v, decimals) != 0.0:
            return _round(v, decimals)
    return _round(last, decimals)


def sample_fusion_mode() -> Dict[str, Any]:
    """
    采样融合规则模板及其参数，避免明显退化参数
    返回字典：
    {'id': 'weighted'}
    {'id': 'biased_weighted', 'bias': k}
    {'id': 'tilted_weighted', 'tilt': t}
    {'id': 'clipped_weighted'}
    """
    modes = ['weighted', 'biased_weighted', 'tilted_weighted', 'clipped_weighted']
    m = random.choice(modes)
    if m == 'weighted':
        return {'id': 'weighted'}
    elif m == 'biased_weighted':
        # 避免偏置精确为0
        def rf(): return random.uniform(-1.0, 1.0)
        bias = _resample_nonzero(rf, 2)
        return {'id': 'biased_weighted', 'bias': bias}
    elif m == 'tilted_weighted':
        # 避免倾斜系数为0
        def rf(): return random.uniform(0.05, 0.50)
        tilt = _resample_nonzero(rf, 2)
        return {'id': 'tilted_weighted', 'tilt': tilt}
    else:
        return {'id': 'clipped_weighted'}


def sample_transform_mode() -> Dict[str, Any]:
    """
    采样变换规则模板及其参数，避免明显退化参数
    返回字典：
    {'id': 'linear'}
    {'id': 'affine_extra', 'extra': s}
    {'id': 'clip_input'}
    {'id': 'scale_input', 'scale': r}
    """
    modes = ['linear', 'affine_extra', 'clip_input', 'scale_input']
    m = random.choice(modes)
    if m == 'linear':
        return {'id': 'linear'}
    elif m == 'affine_extra':
        extra = _round(random.uniform(-1.00, 1.00), 2)
        return {'id': 'affine_extra', 'extra': extra}
    elif m == 'clip_input':
        return {'id': 'clip_input'}
    else:
        # 避免比例为1.00
        def rf(): return random.uniform(0.90, 1.10)
        scale = _resample_nonzero(rf, 2)
        if abs(scale - 1.00) < 1e-9:
            scale = 1.05
        return {'id': 'scale_input', 'scale': scale}


def describe_fusion(mode: Dict[str, Any], decimals: int = 2) -> str:
    """生成融合规则的中文描述，使用明确公式表述"""
    mid = mode.get('id', 'weighted')
    if mid == 'weighted':
        return '加权融合 x等于p乘以A加上一减p乘以B'
    elif mid == 'biased_weighted':
        bias = mode.get('bias', 0.0)
        return f'加权融合并包含偏置项 x等于p乘以A加上一减p乘以B再加上常数k 当前k为 {format_num(bias, decimals)}'
    elif mid == 'tilted_weighted':
        tilt = mode.get('tilt', 0.0)
        return f'在加权基础上加入倾斜项 x等于p乘以A加上一减p乘以B再加上t乘以括号A减B 当前t为 {format_num(tilt, decimals)}'
    else:
        return '加权融合并进行截断 若加权结果小于A与B中的较小值则取较小值若大于较大值则取较大值'


def describe_transform(mode: Dict[str, Any], decimals: int = 2) -> str:
    """生成变换规则的中文描述，使用明确公式表述"""
    mid = mode.get('id', 'linear')
    if mid == 'linear':
        return '线性变换 y等于a乘以x加上f'
    elif mid == 'affine_extra':
        extra = mode.get('extra', 0.0)
        return f'仿射变换 y等于a乘以x加上f再加上常数s 当前s为 {format_num(extra, decimals)}'
    elif mid == 'clip_input':
        return '输入截断 先将x截断到由A与B两者较小值与较大值构成的闭区间再代入y等于a乘以x加上f'
    else:
        scale = mode.get('scale', 1.0)
        return f'比例调整 先将x乘以比例系数s再代入y等于a乘以x加上f 当前s为 {format_num(scale, decimals)}'


# --------- 计算核心：融合与变换 ---------
def compute_fused_weighted(a: float, b: float, p: float) -> float:
    """基础加权融合：x = p*a + (1-p)*b"""
    return p * a + (1.0 - p) * b


def compute_fused_general(a: float, b: float, p: float, fusion_mode: Dict[str, Any]) -> float:
    """通用融合：根据融合规则模板计算x"""
    x = compute_fused_weighted(a, b, p)
    mid = fusion_mode.get('id', 'weighted')
    if mid == 'weighted':
        return x
    elif mid == 'biased_weighted':
        bias = float(fusion_mode.get('bias', 0.0))
        return x + bias
    elif mid == 'tilted_weighted':
        tilt = float(fusion_mode.get('tilt', 0.0))
        diff = a - b
        return x + tilt * diff
    else:
        lo = min(a, b)
        hi = max(a, b)
        if x < lo:
            return lo
        if x > hi:
            return hi
        return x


def _transform_components(a_coef: float, x: float, a: float, b: float, tmode: Dict[str, Any]) -> Tuple[float, float]:
    """
    将变换拆解为 y = a_coef * trans_x + f + other
    返回 (trans_x, other)
    - linear: trans_x = x, other = 0
    - affine_extra: trans_x = x, other = s
    - clip_input: trans_x = clip(x, [min(A,B), max(A,B)]), other = 0
    - scale_input: trans_x = x * r, other = 0
    """
    mid = tmode.get('id', 'linear')
    if mid == 'linear':
        return x, 0.0
    elif mid == 'affine_extra':
        s = float(tmode.get('extra', 0.0))
        return x, s
    elif mid == 'clip_input':
        lo = min(a, b)
        hi = max(a, b)
        trans_x = x
        if trans_x < lo:
            trans_x = lo
        if trans_x > hi:
            trans_x = hi
        return trans_x, 0.0
    else:
        r = float(tmode.get('scale', 1.0))
        return x * r, 0.0


def target_from_fee_full(
    a: float, b: float, p: float, a_coef: float, fee: float,
    fusion_mode: Dict[str, Any], tmode: Dict[str, Any], decimals: int = 2
) -> float:
    """
    根据完整口径计算 y：
    1. x = compute_fused_general(a, b, p, fusion_mode)
    2. (trans_x, other) = _transform_components(a_coef, x, a, b, tmode)
    3. y = a_coef * trans_x + fee + other
    4. 四舍五入到 decimals 位
    """
    x = compute_fused_general(a, b, p, fusion_mode)
    trans_x, other = _transform_components(a_coef, x, a, b, tmode)
    y = a_coef * trans_x + fee + other
    return _round(y, decimals)


def fee_from_target_general(
    a: float, b: float, target: float, a_coef: float, p: float,
    fusion_mode: Dict[str, Any], tmode: Dict[str, Any], decimals: int = 2
) -> float:
    """
    通用接口：已知A、B、目标输出、系数a、权重p、融合规则与变换规则，反推手续费f。
    通过分解 y = a_coef * trans_x + f + other 得到 f = target - a_coef*trans_x - other
    """
    x = compute_fused_general(a, b, p, fusion_mode)
    trans_x, other = _transform_components(a_coef, x, a, b, tmode)
    f = target - a_coef * trans_x - other
    return _round(f, decimals)


def assert_fee_general(
    a: float, b: float, p: float, a_coef: float, target: float, fee: float,
    fusion_mode: Dict[str, Any], tmode: Dict[str, Any], round_digits: int, tol: float = None
) -> bool:
    """通用校验：根据融合与变换模板重算y，与target比对，容差与保留位数对齐"""
    if tol is None:
        tol = 0.5 * (10 ** (-round_digits))
    x = compute_fused_general(a, b, p, fusion_mode)
    trans_x, other = _transform_components(a_coef, x, a, b, tmode)
    y = a_coef * trans_x + fee + other
    return abs(y - target) <= tol


def assert_unique_fee_general(
    a: float, b: float, p: float, a_coef: float, target: float, fee: float,
    fusion_mode: Dict[str, Any], tmode: Dict[str, Any], round_digits: int
) -> bool:
    """
    唯一性校验：在fee邻域以步长step = 10^(-round_digits)枚举有限候选，
    验证仅有一个fee能使未四舍五入的y与给定target一致。
    """
    step = 10 ** (-round_digits)
    x = compute_fused_general(a, b, p, fusion_mode)
    trans_x, other = _transform_components(a_coef, x, a, b, tmode)
    strict_tol = step / 2.0
    count = 0
    for k in range(-200, 201):
        cand = _round(fee + k * step, round_digits)
        ycand = a_coef * trans_x + cand + other
        if abs(ycand - target) <= strict_tol:
            count += 1
            if count > 1:
                return False
    return count == 1


def fee_diff_general(
    a: float, b: float, target1: float, target2: float, a_coef: float, p: float,
    fusion_mode: Dict[str, Any], tmode: Dict[str, Any], decimals: int = 2
) -> float:
    """计算两次目标对应手续费的差值（第二问减第一问），按decimals四舍五入"""
    f1 = fee_from_target_general(a, b, target1, a_coef, p, fusion_mode, tmode, decimals)
    f2 = fee_from_target_general(a, b, target2, a_coef, p, fusion_mode, tmode, decimals)
    return _round(f2 - f1, decimals)


def fee_diff_abs_general(
    a: float, b: float, target1: float, target2: float, a_coef: float, p: float,
    fusion_mode: Dict[str, Any], tmode: Dict[str, Any], decimals: int = 2
) -> float:
    """计算两次目标对应手续费差值的正数"""
    diff = fee_diff_general(a, b, target1, target2, a_coef, p, fusion_mode, tmode, decimals)
    return _round(abs(diff), decimals)


def assert_fee_delta_general(
    a: float, b: float, p: float, a_coef: float,
    target1: float, target2: float, delta_fee: float,
    fusion_mode: Dict[str, Any], tmode: Dict[str, Any], round_digits: int, tol: float = None
) -> bool:
    """校验两问手续费差额是否等于设定的delta，按round_digits对齐精度"""
    if tol is None:
        tol = 0.5 * (10 ** (-round_digits))
    diff_abs = fee_diff_abs_general(a, b, target1, target2, a_coef, p, fusion_mode, tmode, round_digits)
    return abs(diff_abs - delta_fee) <= tol