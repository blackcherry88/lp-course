"""Day 0 - environment doctor. Solves the same tiny LP with every package you installed.
max 3x + 5y  s.t.  x <= 4,  2y <= 12,  3x + 2y <= 18,  x, y >= 0      (optimum: 36 at x=2, y=6)
"""
import sys
print("python", sys.version.split()[0])

def scipy_highs():
    from scipy.optimize import linprog
    r = linprog([-3, -5], A_ub=[[1, 0], [0, 2], [3, 2]], b_ub=[4, 12, 18])   # linprog minimises
    return -r.fun

def highspy_():
    import highspy
    h = highspy.Highs(); h.setOptionValue("output_flag", False)
    x = h.addVariable(lb=0); y = h.addVariable(lb=0)
    h.addConstr(x <= 4); h.addConstr(2*y <= 12); h.addConstr(3*x + 2*y <= 18)
    h.maximize(3*x + 5*y)
    return h.getInfo().objective_function_value

def pulp_():
    import pulp                                   # PuLP 4.x API (3.x used LpVariable(...) instead of add_variable)
    m = pulp.LpProblem("wyndor", pulp.LpMaximize)
    x = m.add_variable("x", 0); y = m.add_variable("y", 0)
    m += 3*x + 5*y
    m += x <= 4; m += 2*y <= 12; m += 3*x + 2*y <= 18
    m.solve(pulp.HiGHS(msg=False))
    return pulp.value(m.objective)

def ortools_():
    from ortools.linear_solver import pywraplp
    s = pywraplp.Solver.CreateSolver("GLOP")
    x = s.NumVar(0, s.infinity(), "x"); y = s.NumVar(0, s.infinity(), "y")
    s.Add(x <= 4); s.Add(2*y <= 12); s.Add(3*x + 2*y <= 18)
    s.Maximize(3*x + 5*y); s.Solve()
    return s.Objective().Value()

def cvxpy_():
    import cvxpy as cp
    x = cp.Variable(2, nonneg=True)
    p = cp.Problem(cp.Maximize(3*x[0] + 5*x[1]), [x[0] <= 4, 2*x[1] <= 12, 3*x[0] + 2*x[1] <= 18])
    p.solve(solver=cp.HIGHS)
    return p.value

def pyomo_():
    import pyomo.environ as pyo
    m = pyo.ConcreteModel()
    m.x = pyo.Var(domain=pyo.NonNegativeReals); m.y = pyo.Var(domain=pyo.NonNegativeReals)
    m.obj = pyo.Objective(expr=3*m.x + 5*m.y, sense=pyo.maximize)
    m.c1 = pyo.Constraint(expr=m.x <= 4); m.c2 = pyo.Constraint(expr=2*m.y <= 12)
    m.c3 = pyo.Constraint(expr=3*m.x + 2*m.y <= 18)
    pyo.SolverFactory("appsi_highs").solve(m)
    return pyo.value(m.obj)

def gurobi_():
    import gurobipy as gp
    from gurobipy import GRB
    with gp.Env(params={"OutputFlag": 0}) as env, gp.Model(env=env) as m:
        x = m.addVar(name="x"); y = m.addVar(name="y")
        m.addConstr(x <= 4); m.addConstr(2*y <= 12); m.addConstr(3*x + 2*y <= 18)
        m.setObjective(3*x + 5*y, GRB.MAXIMIZE); m.optimize()
        return m.ObjVal

for name, fn in [("scipy", scipy_highs), ("highspy", highspy_), ("pulp", pulp_), ("ortools", ortools_),
                 ("cvxpy", cvxpy_), ("pyomo", pyomo_), ("gurobipy", gurobi_)]:
    try:
        print(f"{name:<9} OK        objective = {fn():.1f}")
    except ImportError as e:
        print(f"{name:<9} MISSING   ({e.name}) -> pip install it")
    except Exception as e:
        print(f"{name:<9} ERROR     {type(e).__name__}: {str(e)[:70]}")
