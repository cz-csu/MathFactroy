# operation_16_5.py

from typing import Union
import math


def compute_f_box_g(op_alpha: Union[int, float],
                    op_beta: Union[int, float],
                    a6: Union[int, float],
                    k: int,
                    x: Union[int, float]) -> float:
    """
    Compute:
        f(x) = ln(1 + a x^k)
        g(x) = x^x  (x > 0)
        f□g = α f'(x) + β g'(x)
    """
    if not isinstance(k, int):
        raise TypeError('k must be an integer')
    if not isinstance(op_alpha, (int, float)) or not isinstance(op_beta, (int, float)):
        raise TypeError('op_alpha and op_beta must be numeric')
    if not isinstance(a6, (int, float)):
        raise TypeError('a6 must be numeric')
    if not isinstance(x, (int, float)):
        raise TypeError('x must be numeric')

    if k < 1:
        raise ValueError('k must be >= 1')
    if x <= 0:
        raise ValueError('x must be > 0')
    a6 = float(a6)
    denom = 1.0 + a6 * (x ** k)
    if denom <= 0.0:
        raise ValueError('1 + a * x^k must be > 0')

    f_prime = (a6 * k * (x ** (k - 1))) / denom
    g_prime = (x ** x) * (math.log(x) + 1.0)

    return float(op_alpha) * f_prime + float(op_beta) * g_prime


def compute_combo(alpha: Union[int, float],
                  beta: Union[int, float],
                  gamma: Union[int, float],
                  s_f: bool,
                  s_g: bool,
                  s_h: bool,
                  a6: Union[int, float],
                  k: int,
                  x: Union[int, float],
                  h_is_pow: bool,
                  h_is_exp: bool,
                  p: int,
                  c: Union[int, float]) -> float:
    """
    Compute the custom combined derivative value at x:
        f(x) = ln(1 + a x^k)
        g(x) = x^x
        h(x) = x^p    (if h_is_pow)    OR    h(x) = e^(c x) (if h_is_exp)

    Combined operator (selected terms only):
        F□G□H = sum( weight(term) * derivative(term) )
    """
    # Basic checks
    if x <= 0:
        raise ValueError('x must be > 0')
    if not (isinstance(k, int) and k >= 1):
        raise ValueError('k must be a positive integer')
    denom = 1.0 + float(a6) * (x ** k)
    if denom <= 0.0:
        raise ValueError('1 + a * x^k must be > 0')

    # h selection must be exactly one
    if (h_is_pow and h_is_exp) or ((not h_is_pow) and (not h_is_exp)):
        raise ValueError('h selection must be exactly one of power or exponential')

    # Derivatives
    f_prime = (float(a6) * k * (x ** (k - 1))) / denom
    g_prime = (x ** x) * (math.log(x) + 1.0)
    if h_is_pow:
        if not isinstance(p, int) or p < 1:
            raise ValueError('p must be a positive integer for power-form h')
        h_prime = p * (x ** (p - 1))
    else:
        # h_is_exp
        h_prime = float(c) * math.exp(float(c) * x)

    # Combine selected terms
    result = 0.0
    if s_f:
        result += float(alpha) * f_prime
    if s_g:
        result += float(beta) * g_prime
    if s_h:
        result += float(gamma) * h_prime

    return float(result)


def format_to_6(value: Union[int, float, str]) -> str:
    """
    Format numeric value to a string with exactly 6 decimal places.
    If value is a string that can be parsed as float, it will be formatted;
    otherwise it's returned as-is.
    """
    try:
        v = float(value)
        return f'{v:.6f}'
    except Exception:
        return str(value)