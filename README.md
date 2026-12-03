# Linear Programming, One Day at a Time

My notes and code from working through linear programming (LP) from first principles: formulating a model, solving it with several open-source and commercial solvers, and building a small simplex implementation to see how it works inside.

Each day is short and self-contained: one idea, a small runnable example, and a check against a production solver. Most lessons reuse the same 2-variable LP so you can watch one problem from many angles:

```
max  3x + 5y
s.t.   x        <= 4
           2y   <= 12
      3x + 2y   <= 18
       x, y >= 0                optimum: z = 36 at (x, y) = (2, 6)
```

## Contents

| Day | File | Topic |
|---|---|---|
| 0 | [day00-doctor.py](day00-doctor.py) | Environment check: solve the same LP with every installed package |
| 1 | [day01-first-lp.ipynb](day01-first-lp.ipynb) | The three-step recipe (variables, objective, constraints) with `scipy.optimize.linprog` |
| 2 | [day02-formula.ipynb](day02-formula.ipynb) | Formulating a word problem with named variables and constraints in `gurobipy` |
| 3 | [day03-vertices.ipynb](day03-vertices.ipynb) | The graphical method in code: the optimum is at a vertex |
| 4 | [day04-standard-form.ipynb](day04-standard-form.ipynb) | Standard form: slack and surplus variables, free-variable splitting |
| 5 | [day05-outcomes.ipynb](day05-outcomes.ipynb) | The four possible outcomes: unique optimum, multiple optima, infeasible, unbounded |
| 6 | [day06-five-apis.ipynb](day06-five-apis.ipynb) | One model in five modelling layers: PuLP, OR-Tools, CVXPY, Pyomo, gurobipy |
| 7 | [day07-diet.ipynb](day07-diet.ipynb) | Mini-project: a small version of Stigler's diet problem |
| 8 | [day08-bases.ipynb](day08-bases.ipynb) | Basic feasible solutions are the vertices |
| 9 | [day09-simplex.ipynb](day09-simplex.ipynb) | Tableau simplex: watching the method move from vertex to vertex |
| 10 | [day10-degeneracy.ipynb](day10-degeneracy.ipynb), [day10-why-bland-works.md](day10-why-bland-works.md) | Degeneracy, cycling on Beale's example, and why Bland's rule stops it |
| 11 | [day11-starting-point.ipynb](day11-starting-point.ipynb) | Phase 1: finding a feasible starting point with artificial variables |
| 12 | [day12-dual.ipynb](day12-dual.ipynb), [day12-duality.html](day12-duality.html) | Building the dual; weak duality |
| 13 | [day13-complementary.ipynb](day13-complementary.ipynb), [day13-farkas.html](day13-farkas.html) | Strong duality, complementary slackness, Farkas' lemma |
| 14 | [day14-sensitivity.ipynb](day14-sensitivity.ipynb) | Sensitivity analysis: shadow prices and the range where they hold |

Supporting code:

- [simplex_tableau.py](simplex_tableau.py): a small, readable tableau simplex (`max c·x` subject to `Ax <= b`, `x >= 0`, `b >= 0`) with Dantzig and Bland pivot rules and a verbose mode that prints every pivot. Used from Day 9 onward and checked against HiGHS.

The `.html` files are standalone visual explainers; open them in a browser.

This is a work in progress: the plan runs 30 days, continuing into network flows, integer programming, interior-point and first-order methods, and larger modelling exercises.

## Setup

Python 3.10+ is recommended (developed on 3.14).

```bash
python -m venv .venv
source .venv/bin/activate
pip install numpy scipy pandas jupyter highspy pulp ortools cvxpy pyomo gurobipy
python day00-doctor.py
```

`day00-doctor.py` should print `objective = 36.0` for every package. Any package that fails to import is reported as `MISSING`, and the other packages still run.

Notes:

- **gurobipy** from pip includes a free size-limited licence, which is large enough for every example here. It is used in Days 2, 6 and 13. Everything else uses only open-source solvers.
- **PuLP** examples use the 4.x API (`problem.add_variable(...)`). On PuLP 3.x, use `pulp.LpVariable(...)` instead.
- **Pyomo** uses the `appsi_highs` interface, so it needs `highspy` installed.

Then run the notebooks:

```bash
jupyter lab
```

## How the lessons are checked

The hand-built methods (vertex enumeration, basis enumeration, tableau simplex, Phase 1, dual construction) are compared with HiGHS through `scipy.optimize.linprog`. The simplex and duality notebooks (Days 9, 10, 12) use `assert`, so they stop with an error if the two results differ.

## References

- Bertsimas & Tsitsiklis, *Introduction to Linear Optimization*
- Vanderbei, *Linear Programming: Foundations and Extensions*
- Chvátal, *Linear Programming*
- Beale (1955), "Cycling in the dual simplex algorithm"
- Bland (1977), "New finite pivoting rules for the simplex method"
- [HiGHS documentation](https://ergo-code.github.io/HiGHS/)
