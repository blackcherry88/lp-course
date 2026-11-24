"""A small, readable tableau simplex for learning.

Solves   max c·x   s.t.   A x <= b,  x >= 0,   with b >= 0
(so the all-slack basis x = 0 is a feasible starting vertex).

Tableau layout (m constraints, n variables):

        [ A | I | b ]      <- one row per constraint (slacks s1..sm)
        [-c | 0 | 0 ]      <- objective row: reduced costs, RHS = z

At the optimum every objective-row entry is >= 0, the RHS holds z, and
the entries under the slack columns are the shadow prices (dual values).
"""
import numpy as np

TOL = 1e-9


def _names(n, m):
    return [f"x{j + 1}" for j in range(n)] + [f"s{i + 1}" for i in range(m)]


def _format_tableau(T, basis, names, width=9):
    """Tableau as text: a header of column names, each row labelled by its basic variable."""
    def num(v):
        v = 0.0 if abs(v) < TOL else v          # print -0.0 / 1e-17 noise as 0
        return f" {v:>{width}.5g}"              # leading space keeps columns apart
    m = T.shape[0] - 1
    lines = [" " * 6 + "".join(f" {s:>{width}}" for s in names + ["RHS"])]
    for i in range(m + 1):
        label = names[basis[i]] if i < m else "obj"
        lines.append(f"{label:>5} " + "".join(num(v) for v in T[i]))
    return "\n".join(lines)


def _pivot(T, r, k):
    """Make column k a unit vector with its 1 in row r (Gauss-Jordan step)."""
    T[r] /= T[r, k]
    for i in range(T.shape[0]):
        if i != r:
            T[i] -= T[i, k] * T[r]


def simplex(c, A, b, verbose=True, max_iter=100, rule="dantzig"):
    """Run the primal simplex method.

    rule : pivoting rule
        "dantzig" - entering = most negative reduced cost; leaving = first row
                    with the minimum ratio. Fast in practice, but can cycle on
                    degenerate LPs.
        "bland"   - entering = lowest-index variable with a negative reduced
                    cost; leaving = among rows tied at the minimum ratio, the
                    one whose basic variable has the lowest index. Never cycles.

    Inputs (Day 1 LP as the example):
        c : objective coefficients, length n          c = [3, 5]       -> max 3 x1 + 5 x2
        A : constraint coefficients, shape (m, n)     A = [[1, 0],     -> x1         <= 4
                                                           [0, 2],     ->      2 x2  <= 12
                                                           [3, 2]]     -> 3 x1 + 2 x2 <= 18
        b : right-hand sides, length m                b = [4, 12, 18]

    Returns (x, z, T): optimal x, optimal objective value z, final tableau T.
    Raises ValueError if b has a negative entry or the LP is unbounded.
    """
    c = np.asarray(c, float)
    A = np.asarray(A, float)
    b = np.asarray(b, float)
    m, n = A.shape                  # m = number of constraints, n = number of variables
    if rule not in ("dantzig", "bland"):
        raise ValueError(f"unknown rule {rule!r}; use 'dantzig' or 'bland'")
    if (b < 0).any():
        raise ValueError("this simple version needs b >= 0 (x = 0 must be feasible)")

    # Build the starting tableau, (m + 1) rows x (n + m + 1) columns.
    # For the Day 1 LP (m = 3, n = 2):
    #
    #            x1   x2 | s1  s2  s3 | RHS
    #          [  1    0 |  1   0   0 |   4 ]   <- row 0: A[0] | I[0] | b[0]
    #          [  0    2 |  0   1   0 |  12 ]   <- row 1: A[1] | I[1] | b[1]
    #          [  3    2 |  0   0   1 |  18 ]   <- row 2: A[2] | I[2] | b[2]
    #          [ -3   -5 |  0   0   0 |   0 ]   <- last row: -c | 0 | z
    #             \__A__/   \___I___/    b
    T = np.zeros((m + 1, n + m + 1))
    T[:m, :n] = A                   # top-left block: A, one row per constraint
    T[:m, n:n + m] = np.eye(m)      # top-middle block: identity, one slack per constraint
    T[:m, -1] = b                   # top of last column: b (the RHS)
    T[-1, :n] = -c                  # bottom row: -c, so "negative entry" = "can still improve"
                                    # bottom-right corner T[-1, -1] holds z (starts at 0)
    basis = list(range(n, n + m))   # start with all slacks basic: x = 0, s = b
    names = _names(n, m)

    # After pivots the blocks no longer hold the original A, I, b, -c, but the
    # *positions* keep their meaning:
    #   T[:m, -1]   last column  = current values of the basic variables (was b)
    #   T[-1, :-1]  bottom row   = reduced costs (was -c); under slacks = shadow prices
    #   T[-1, -1]   corner       = current objective value z

    def vertex():
        x = np.zeros(n + m)
        x[basis] = T[:m, -1]        # basic variables read their value from the RHS column
        return x[:n]                # nonbasic ones stay 0; return only x1..xn, drop slacks

    for it in range(max_iter):
        if verbose:
            print(f"iter {it}: x = {vertex()}, z = {T[-1, -1]:g}")
            print(_format_tableau(T, basis, names))

        # 1. Entering variable: a column with a negative entry in the bottom (-c) row.
        improving = np.flatnonzero(T[-1, :-1] < -TOL)
        if improving.size == 0:
            break  # no improving direction -> optimal
        if rule == "bland":
            k = int(improving[0])               # lowest index among improving columns
        else:
            k = int(np.argmin(T[-1, :-1]))      # Dantzig: most negative reduced cost

        # 2. Leaving variable: minimum ratio test over rows with a positive entry.
        #    ratio = RHS (current b) / entering column (current A or slack column).
        col = T[:m, k]
        ratios = np.full(m, np.inf)
        pos = col > TOL
        ratios[pos] = T[:m, -1][pos] / col[pos]
        if np.isinf(ratios).all():
            raise ValueError(f"LP is unbounded: {names[k]} can increase forever")
        if rule == "bland":
            # Among rows tied at the minimum ratio, pick the lowest-index basic variable.
            ties = np.flatnonzero(np.isclose(ratios, ratios.min(), rtol=0, atol=TOL))
            r = int(min(ties, key=lambda i: basis[i]))
        else:
            r = int(np.argmin(ratios))          # first row with the minimum ratio

        if verbose:
            note = "  [degenerate: vertex does not move]" if ratios[r] <= TOL else ""
            print(f"   pivot: {names[k]} enters, {names[basis[r]]} leaves "
                  f"(ratio {ratios[r]:g}){note}")

        # 3. Pivot.
        _pivot(T, r, k)
        basis[r] = k
    else:
        raise RuntimeError(f"no optimum after {max_iter} iterations (cycling?)")

    return vertex(), T[-1, -1], T
