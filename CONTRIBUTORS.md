# Contributors

Originally a five-way split of the paper-reproduction project (Portions
1-5: classical -> base -> improved -> solver -> CLI/tests). Portions 6-7
were added afterward to implement the project proposal's own extensions
("Beyond Hard Selection: Adaptive Blending of Root-Finding Methods":
Objectives 3-4) on top of that foundation; see the push order in the git
log for the full dependency chain.

## Portion 1 — Bisection & False Position
**Name:** [Fill in]
**File:** `rootfinding/classical.py`
**What was done:** Implemented the classical bisection and false-position
(regula falsi) primitives — `opposite`, `bracket`, and `false_position` —
used as the foundation for the blended base algorithm. Verified against
`tests/test_solver.py::PaperAlgorithmTests::test_classical_reference_counts`,
which checks bisection converges in exactly 19 iterations and
false-position in exactly 15 on `x**2-x-2` over `[1,4]` (tol=1e-5).

## Portion 2 — Base Blended Algorithm (2019 paper)
**Name:** [Fill in]
**File:** `rootfinding/base.py`
**What was done:** Implemented `candidates_for` and `select_and_intersect`,
reproducing Sabharwal (2019) Algorithm 3: generating the midpoint and
false-position candidates each iteration, selecting the smaller-residual
one, and intersecting both candidate brackets. Verified against the
worked example in `test_base_worked_example` (root=2 in 2 iterations on
`x**2-x-2` over `[1,4]`) and the bracket invariants checked across all 13
built-in problems in `test_examples_and_bracket_invariants`.

## Portion 3 — Improved Newton Hybrid (2021 paper)
**Name:** [Fill in]
**File:** `rootfinding/improved.py`
**What was done:** Implemented `newton_step`, reproducing Sabharwal (2021)
Appendix B: one Newton-Raphson step per iteration from the tightened left
endpoint, accepted only if it strictly improves both endpoint residuals
and lies inside the open bracket; unusable derivatives are skipped without
losing the bracket. Verified against
`test_improvement_appendix_first_iteration` (first-iteration Newton value
2.125 on the same worked example) and `test_bad_derivatives_fall_back`
(zero/NaN/tiny/division-error derivatives all fall back safely).

## Portion 4 — Stopping Criteria, Iteration Control & Expression Parsing
**Name:** [Fill in]
**Files:** `rootfinding/solver.py`, `rootfinding/expressions.py`
**What was done:** Wrote the orchestration in `solve()` — input validation,
function-evaluation caching, the iteration loop wiring `base.py` and
`improved.py` together, the four stopping rules (`paper`, `residual`,
`step-residual`, `bracket-residual`), and termination handling (exact
roots, floating-point exhaustion, iteration cap). Also wrote the
restricted AST-based expression compiler in `expressions.py` (no `eval`,
depth/length limits, whitelisted operators/functions). Verified against
the full `PaperAlgorithmTests` and `ExpressionTests` suites — this is the
integration point, so it's also responsible for confirming
`python -m unittest discover -s tests -v` passes before this portion's push.

## Portion 5 — CLI, Benchmark & Results
**Name:** [Fill in]
**Files:** `main.py`, `rootfinding/problems.py`, `tests/test_cli.py`, `examples/`
**What was done:** Built the `argparse`-based CLI (`--mode`, `--example`,
`--function`, `--stop`, `--trace`, `--output-dir`, `--benchmark`), the
`results.json`/`iterations.csv` export logic, and the 13 built-in
benchmark problems with their corrected brackets (e.g. `quadratic3` and
`exponential`, where the original paper intervals didn't sign-change).
Verified via `tests/test_cli.py` and by running
`python main.py --benchmark --mode both --stop residual` and confirming
all 26 base/improved runs converge.

## Portion 6 — Adaptive Blend Extensions (Objective 3)
**Name:** [Fill in]
**Files:** `rootfinding/adaptive.py`, plus wiring in `rootfinding/solver.py`
(new `weights` field on `Step`, the `adaptive`/`safeguarded` methods, the
`step-residual` stopping default for `safeguarded`) and `main.py`
(`--mode adaptive/safeguarded/extended`, `--mode all` now covers six
methods).
**What was done:** Implemented `adaptive_step` (Extension A: a
residual-weighted blend of the midpoint and false-position candidates,
replacing base's hard selection) and `safeguarded_step` (Extension B: the
same blend with a third Newton candidate, generated in parallel from the
same bracket rather than sequentially like `improved.py`, included only
when safe). Both reuse `base.select_and_intersect` for their bracket
update — an early version that bracketed only the blended point stagnated
on strongly asymmetric functions (caught during Portion 7's stress
testing); reusing the base intersection guarantees the same bisection-rate
contraction regardless of how skewed the weights are. Verified against
`tests/test_adaptive.py`: hand-calculated first-iteration values (`23/12`
for adaptive, `473/227` for safeguarded, both on the Portion 2 worked
example), convergence and bracket invariants across all 13 built-in
problems, and that safeguarded's fallback exactly matches adaptive's
output when the derivative is unsafe.

## Portion 7 — Controlled Stress-Test & Proposal Charts (Objective 4)
**Name:** [Fill in]
**Files:** `rootfinding/testfunctions.py`, `stress_test.py`,
`plot_results.py`, `examples/plots/`
**What was done:** Built the parameterized test-function family
`f(x;r,c) = (x-r)*exp(c*(x-r))` (guaranteed sign-changing bracket for any
root position `r` and curvature `c`, unlike a bare even-degree
polynomial), varying root position (left/center/right), concavity sign,
and curvature strength (weak/strong) into a 12-case grid. `stress_test.py`
runs every method (classical, base, improved, and Portion 6's adaptive/
safeguarded) over that grid and reports success rate, mean iterations,
actual `Nf`/`Nf'`, work `Nf + lambda*Nf'`, bracket contraction, and
runtime, with JSON/CSV export. `plot_results.py` (needs matplotlib, unlike
the rest of the project) turns that data plus the Portion 5 benchmark into
six PNG charts for the proposal/slides. Verified via
`tests/test_stresstest.py` and by inspecting the generated charts: false
position is the only method that fails to converge on this grid (a known,
expected classical pathology under strong asymmetric curvature, not a
bug) while bisection/base/improved/adaptive/safeguarded all reach 100%
success.

---

## Verification checklist (run by whoever pushes each portion)

```bash
python -m unittest discover -s tests -v
python main.py --benchmark --mode all --stop residual
python stress_test.py --tol 1e-8
```

The first two commands must succeed (exit code 0, `OK` status on
convergence-checked rows) before pushing. `stress_test.py` is expected to
exit `1` (see Portion 7) — check its printed success-rate table instead:
every method except `false-position` should read 100%.
