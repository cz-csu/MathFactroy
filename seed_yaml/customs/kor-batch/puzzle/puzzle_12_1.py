# puzzle_12_5.py
# Custom operators for the generalized grid blackening puzzle.
# Ensure function names exactly match those referenced in YAML custom_operator.

from typing import List

def gen_weights(n: int, mode: int) -> List[int]:
    """
    Generate a strictly increasing positive integer weight sequence of length n.
    mode:
      0 -> linear weights: [1, 2, ..., n]
      1 -> square weights: [1^2, 2^2, ..., n^2]
      2 -> triangular weights: [1*(1+1)/2, 2*(2+1)/2, ..., n*(n+1)/2]
    """
    if n <= 0:
        return []
    if mode == 0:
        return [i for i in range(1, n + 1)]
    elif mode == 1:
        return [i * i for i in range(1, n + 1)]
    elif mode == 2:
        return [i * (i + 1) // 2 for i in range(1, n + 1)]
    # Fallback to linear if an unexpected mode is passed
    return [i for i in range(1, n + 1)]