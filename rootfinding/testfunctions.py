"""Parameterized test-function family for controlled stress-testing.

Objective 4 of the project proposal asks for parameterized functions that
vary concavity direction, curvature strength, and root position within a
fixed interval, so every method can be measured under the same controlled
conditions rather than on an ad hoc set of named problems.

Each generated case uses

    f(x; r, c)  = (x - r) * exp(c * (x - r))
    f'(x; r, c) = exp(c * (x - r)) * (1 + c * (x - r))

`r` is the exact root, placed at a chosen fraction of a fixed outer
interval. `c` controls curvature around the root: since exp(.) is always
positive, f keeps the sign of (x - r) everywhere, so every case has an
exact, guaranteed sign-changing bracket at the outer interval's endpoints
regardless of r or c (no even-multiplicity ambiguity, unlike a bare
polynomial like (x-r)**2). c > 0 bends the function increasingly steeply
above the root and gently below it (and vice versa for c < 0); |c| scales
how strong that curvature is.
"""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class TestCase:
    label: str
    a: float
    b: float
    root: float
    curvature: float

    @property
    def f(self):
        r, c = self.root, self.curvature
        return lambda x: (x - r) * math.exp(c * (x - r))

    @property
    def df(self):
        r, c = self.root, self.curvature
        return lambda x: math.exp(c * (x - r)) * (1 + c * (x - r))


ROOT_POSITIONS = {"left": 0.2, "center": 0.5, "right": 0.8}
CONCAVITY_SIGNS = {"up": 1.0, "down": -1.0}
CURVATURE_STRENGTHS = {"weak": 1.0, "strong": 4.0}


def generate_cases(interval=(-2.0, 2.0)):
    """Enumerate the full grid: root position x concavity sign x curvature strength."""
    lo, hi = interval
    width = hi - lo
    cases = []
    for pos_name, fraction in ROOT_POSITIONS.items():
        root = lo + fraction * width
        for sign_name, sign in CONCAVITY_SIGNS.items():
            for strength_name, magnitude in CURVATURE_STRENGTHS.items():
                label = f"root={pos_name},concavity={sign_name},curvature={strength_name}"
                cases.append(TestCase(label, lo, hi, root, sign * magnitude))
    return cases
