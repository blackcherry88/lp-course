"""Day 1 - the three-step recipe (variables, objective, constraints) as code.
x1 = thousand standard parcels/day, 
x2 = thousand oversize parcels/day. 
Contribution $3k and $5k per thousand.
"""

from scipy.optimize import linprog

c = [-3, -1]
A_ub = [[1, 0],
        [0, 2],
        [3, 2]]
b_ub = [4, 12, 18]

res = linprog(c, A_ub=A_ub, b_ub=b_ub, bounds=[(0, None), (0, None)],
              method='highs')

print("status   :", res.message)
print("x1, x2   :", res.x)
print("objective:", -res.fun, "(thousand $/day)")
print("slack    :", res.slack, " <- unused capacity on each constraint")