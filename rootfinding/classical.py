"""Bisection and false-position primitives.

Background classical methods from the 2019 paper (Sabharwal, *Blended Root
Finding Algorithm Outperforms Bisection and Regula Falsi Algorithms*). See
ALGORITHMS.md for source locations. These primitives are also the building
blocks the blended base algorithm in base.py reuses.
"""


def opposite(x, y):
    # Do not multiply function values: that can overflow or underflow.
    return (x < 0 < y) or (y < 0 < x)


def bracket(a, b, fa, fb, x, fx):
    if fx == 0:
        return x, x, fx, fx
    if opposite(fa, fx):
        return a, x, fa, fx
    return x, b, fx, fb


def false_position(a, b, fa, fb):
    # Equivalent to a - f(a)*(b-a)/(f(b)-f(a)), scaled against overflow.
    scale = max(abs(fa), abs(fb))
    left, right = abs(fa) / scale, abs(fb) / scale
    weight = left / (left + right)
    return min(b, max(a, (1 - weight) * a + weight * b))
