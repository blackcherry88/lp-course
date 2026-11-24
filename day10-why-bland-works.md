# Day 10 — Why Bland's rule never loops

All numbers below come from Beale's example in `day10-degeneracy.ipynb`:

```
max  z = 3/4 x1 - 150 x2 + 1/50 x3 - 6 x4
s.t.     1/4 x1 -  60 x2 - 1/25 x3 + 9 x4  <= 0
         1/2 x1 -  90 x2 - 1/50 x3 + 3 x4  <= 0
                                x3         <= 1        all x >= 0
```

---

## 0. Words used

| word | meaning |
|---|---|
| **slack** `s_i` | the room left in constraint *i*: `s_i = b_i - (left side)`. `s_i >= 0` means the constraint holds; `s_i = 0` means it is *tight*. |
| **index order** | the fixed list `x1, x2, x3, x4, s1, s2, s3`. "Earlier" or "lower" means further left in this list. |
| **basic / nonbasic** | each tableau picks one variable per row to solve for: these are the **basic** variables (3 here). All the others are **nonbasic** and are set to 0. |
| **basis** | the set of basic variables, e.g. `{s1, s2, s3}` at the start. |
| **vertex** | the point you get by setting the nonbasic variables to 0 and reading each basic variable from the RHS column. |
| **tableau row** | an equation: `basic var + sum(entry × nonbasic var) = RHS`. |
| **gain** of a variable | minus the number in the bottom row. The bottom row says `z = current z + sum(gain × nonbasic var)`. A positive gain means raising that variable raises z: the variable is **improving**. Basic variables always have gain 0. |
| **pivot** | one step of simplex: one nonbasic variable **enters** (we start raising it) and one basic variable **leaves** (it drops to 0 and becomes nonbasic). |
| **a** | the number in the entering variable's column, in a given row. |
| **ratio test / step** | how far the entering variable can rise before some basic variable hits 0: the smallest `RHS / a` over rows with `a > 0`. |
| **degenerate vertex** | a vertex where some basic variable is 0 (its RHS is 0). |
| **degenerate pivot** | a pivot whose step is 0: the basis changes but the point and z do not move. |
| **cycling (a loop)** | a run of pivots that returns to a basis seen before. Since the rule is deterministic, it then repeats forever. |
| **unbounded** | z can increase forever without breaking any constraint. |

---

## 1. One pivot, read as equations

This is Beale's tableau at iteration 4, with basis `{x3, x4, s3}`:

```
         x1      x2     x3  x4    s1     s2   s3 | RHS
x3   -125/2   10500     1   0     50   -150    0 |  0
x4     -1/4      40     0   1    1/3   -2/3    0 |  0
s3    125/2  -10500     0   0    -50    150    1 |  1
obj    -1/2     120     0   0     -1      1    0 |  0
```

Say x1 enters, and every other nonbasic variable (x2, s1, s2) stays at 0. Solving each row for its basic variable gives

```
x3 = 0 + 62.5 x1      grows
x4 = 0 + 0.25 x1      grows
s3 = 1 - 62.5 x1      shrinks, hits 0 at x1 = 0.016
z  = 0 + 0.5  x1      (gain of x1 = 1/2)
```

In general, for each row, **`basic = RHS - a × (entering)`**:

| sign of a | basic variable as the entering one rises | limits the step? |
|---|---|---|
| a > 0 | shrinks, hits 0 at `RHS / a` | **yes**: that's its ratio |
| a = 0 | stays the same | no |
| a < 0 | grows | no |

- Here only s3 limits x1, so the step is 0.016, **s3 leaves**, and z becomes 0.008.
- If *every* `a <= 0`, nothing ever limits the entering variable, z grows forever, and the LP is **unbounded**.

---

## 2. A loop can only happen when every step is 0

After each pivot, `new z = old z + gain × step`, where gain > 0 and step >= 0.

- If step > 0, z goes **strictly up**. The basis fully decides the point and z, so a basis with a smaller z can never come back.
- So a loop must consist entirely of **zero steps**: the method is stuck at one point and z stays constant.
- A zero step needs a row with `a > 0` and `RHS = 0`. That means a degenerate vertex.

There are only finitely many bases. Beale has 7 variables and 3 rows, so at most C(7,3) = 35. A rule that never repeats a basis must therefore stop within 35 pivots, either at the optimum (nothing is improving) or by detecting unboundedness. **"Never loops" is the same as "always finishes".**

---

## 3. Watch Dantzig's rule loop on Beale

- **Dantzig:** the variable with the largest gain enters. On a tie in the ratio test, the first row leaves.

| iter | basis | improving (gain) | enters | rows tied at ratio 0 | leaves |
|---|---|---|---|---|---|
| 0 | {s1, s2, s3} | x1 (3/4), x3 (1/50) | x1 | s1, s2 | s1 |
| 1 | {x1, s2, s3} | x2 (30), x3 (7/50) | x2 | s2 | s2 |
| 2 | {x1, x2, s3} | x3 (2/25) | x3 | x1, x2 | x1 |
| 3 | {x3, x2, s3} | x4 (3), s1 (2) | x4 | x2 | x2 |
| 4 | {x3, x4, s3} | x1 (1/2), **s1 (1)** | **s1** | x3, x4 | x3 |
| 5 | {s1, x4, s3} | x1 (7/4), **s2 (2)** | **s2** | x4 | x4 |
| 6 | {s1, s2, s3} | back to iter 0 | | | |

Every step was 0, z stayed at 0, and after 6 pivots the basis is the starting one again.

**Bland's rule:** the *lowest-index* improving variable enters. On a tie, the *lowest-index* basic variable leaves.

At iterations 0–3 Bland makes the same choices as Dantzig. They first differ at **iteration 4**: x1 and s1 are both improving, and Bland picks x1 because it comes first. Section 1 showed what happens next: s3 leaves with a real step of 0.016, and the loop is broken.

But that only shows Bland escapes *this* loop. The next section shows Bland can't loop on *any* LP.

---

## 4. Why Bland can never loop

**Plan:** suppose some LP did loop under Bland. We show that somewhere in that loop Bland would have made a different choice. That's a contradiction, so no such loop exists.

To make each step concrete, we run the same argument on Dantzig's real loop above. Every quantity is a real number, and at the end we see exactly which move Dantzig made that Bland would refuse.

### Step A — find the "last-in-line" loop member

A **loop member** is a variable that enters and leaves somewhere in the loop.

- In Dantzig's loop: x1, x2, x3, x4, s1, s2. (s3 is basic the whole time, so it's not a member.)
- Every loop member is nonbasic at some point, and the point never moves, so **every loop member equals 0 the whole time**.

Let **t** be the loop member that comes **last in index order**. Here **t = s2**.

### Step B — take two snapshots

- **Snapshot S:** the pivot where t **leaves**. Call the variable that enters there **e**.
  Here: iteration 1, where x2 enters and s2 leaves, so **e = x2**. e is also a loop member, so e comes *before* t.
- **Snapshot S′:** the later pivot where t **comes back in**.
  Here: iteration 5, where s2 enters.

### Step C — one test move, scored by both snapshots

**Key fact:** every tableau is the same equations, just rearranged. The bottom row is z rewritten by substituting the constraint equations, and substituting equals for equals doesn't change the value. So for **any** values that satisfy the equations (even negative ones), every tableau's z formula gives the same number.

**The test move:** start at S and raise e by 1, keeping S's other nonbasic variables at 0. From the x2 column at iteration 1, (−240, 30, 0):

| variable | change in the test move |
|---|---|
| x2 (= e) | +1 |
| x1 | +240 (its a is −240) |
| s2 (= t) | −30 (its a is +30) |
| s3 | 0 |

s2 goes negative here. That's fine, because the key fact only needs the equations to hold.

**Score by S:** z changes by the gain of x2 in S, which is **+30**.

**Score by S′:** in S′ (iteration 5), the gains are x1 = 7/4, x2 = −330, s2 = 2, and 0 for the variables in S′'s basis. Each moved variable contributes *gain in S′ × change*:

| variable | gain in S′ | change | contribution |
|---|---|---|---|
| x1 | 7/4 | +240 | **+420** |
| x2 (= e) | −330 | +1 | −330 |
| s2 (= t) | 2 | −30 | −60 |
| **total** | | | **+30** ✓ same as S |

### Step D — the total is positive, so someone must be paying for it

The total is always positive (it equals e's gain in S). Now look at where the positive part can come from, assuming the loop was made by Bland:

1. **t's contribution is always negative.** t has a positive gain in S′, because it enters there. And in the test move t goes *down*, because t's row was the leaving row at S, which needs a > 0. Here: 2 × (−30) = −60.
2. **e's contribution is ≤ 0 under Bland.** If e had a positive gain at S′, Bland would have chosen e instead of t, since e comes first. (Dantzig's loop also happens to satisfy this: −330.)
3. Variables that don't move contribute 0, and so do variables in S′'s basis (their gain is 0).

So some **other variable B must make a positive contribution**. B moves in the test move, so B is in S's basis. B has a nonzero gain in S′, so B is out of S′'s basis. That makes B a loop member, and since t is the last loop member, **B comes before t**.

A positive contribution `gain × change > 0` can happen in only two ways:

| case | what it means | what Bland would have done |
|---|---|---|
| **(a)** gain in S′ > 0 and B goes up | B is improving at S′ and comes before t | at S′, Bland enters **B, not t** |
| **(b)** gain in S′ < 0 and B goes down | B's row in S has a > 0. B is a loop member, so its RHS is 0 and its ratio is 0, tying t's row (also ratio 0) | at S, Bland removes **B, not t** |

Either way, Bland would not have made one of the two moves the loop needs (t leaving at S, or t entering at S′). **So Bland can't loop.** ∎

**In Dantzig's loop the culprit is B = x1, case (a).** At iteration 5, x1 was improving (gain 7/4) and comes before s2, but Dantzig picked s2 because 2 > 7/4. Bland would have picked x1, and the loop could not have closed there.

### Step E — so Bland always finishes

No basis ever repeats, and there are at most 35 bases. So Bland stops at the optimum or reports the LP as unbounded. In Beale it finishes in 6 pivots at x = (1/25, 0, 1, 0), z = 1/20.

---

## 5. The idea in one paragraph

The last-in-line loop member t has the lowest priority. A loop needs t to leave once and come back later. Scoring one test move with both snapshots shows that whenever both happen, some earlier variable had a better claim. Either it should have **entered instead of t** when t came back, or it should have **left instead of t** when t left. Bland's rule always honours the earlier claim, so the loop can never close.

## 6. The trade-off

Bland's rule guarantees the method finishes, but it ignores how large the gains are. It often takes more pivots than Dantzig, and in the worst case exponentially many. Real solvers usually prevent loops in other ways (small perturbations of b, or a lexicographic ratio test) and keep Bland-style choices as a fallback.
