# lonely-runner-geometric-search

Software for a geometric approach to the Lonely Runner Conjecture: an
interactive visualiser of runner distance functions, and exhaustive search
tools for speed sets with `v₁ = 1` and `vₙ ≤ 2n`.

Developed during an NSERC Undergraduate Student Research Award at the
University of Windsor, Summer 2026, by **Asfi Hassan** under the supervision of
**Dr. Ahmed Biniaz**.

---

## The problem

Consider `n + 1` runners on a circular track of unit circumference. They start
together at time `0` and run at pairwise distinct constant speeds. A runner is
**lonely** at time `t` if every other runner is at distance at least `1/(n+1)`
along the track. The Lonely Runner Conjecture asserts that every runner is
lonely at some time.

Fixing one runner at speed `0` and taking the remaining speeds to be distinct
positive integers, the conjecture becomes: for every set
`V = {v₁ < v₂ < ... < vₙ}` of positive integers there exists `t` with

```
min ‖t·vᵢ‖  ≥  1/(n+1)
 i
```

where `‖x‖` is the distance from `x` to the nearest integer.

This project studies the case `v₁ = 1` with `vₙ ≤ 2n`, which is the only
remaining case of a question posed by Tao: if `v₁ ≥ 2` then `vₙ ≤ 2n ≤ n·v₁`,
and the conjecture already follows from the classical bound
`vₙ ≤ n·v₁ ⟹ κ(V) ≥ 1/(n+1)`.

## Notation

**`n` is the number of moving runners**, so `n = |V|` and the total number of
runners is `n + 1`. The relevant bound is always `1/(n+1)`.

Some of the literature counts runners the other way (`k + 1` runners with `k`
nonzero speeds, so their `k` equals this `n`). A paper titled "*N* lonely
runners" settles the case `n = N − 1`. Every script and output in this
repository uses the moving-runner convention without exception.

## The geometric picture

Plotting time on the horizontal axis and `‖t·v‖` on the vertical axis draws
runner `v` as a sawtooth: `v` isosceles triangles of base `1/v` and height
`1/2`. Superimposing all runners, `min ‖t·vᵢ‖` is the **lower envelope** of the
arrangement, and the conjecture says the envelope rises to at least `1/(n+1)`
somewhere.

The envelope is piecewise linear, so its maximum occurs at a breakpoint: either
a peak of a single sawtooth, or a crossing of two of them. This makes the
search finite and exact. Every maximising crossing has the form
`ℓ/(vᵢ + vⱼ)`, which recovers geometrically the modular characterisation of `κ`
due to Haralambis.

A crossing is a **valid lonely intersection** when it sits at height at least
`1/(n+1)` and no runner lies below it — that is, when it lies on the lower
envelope rather than merely in the arrangement.

## Scripts

| Script | Purpose |
|---|---|
| `LRCgraph.py` | Interactive visualiser. Enter `n` and a list of speeds; draws the sawtooths, the bound `1/(n+1)`, all valid lonely intersections with exact coordinates, and the greatest loneliness value. Zoom and cursor readout included. |
| `lrc.py` | Exhaustive verification of the conjecture over every set with `v₁ = 1`, `vₙ ≤ 2n`. |
| `LRCtable.py` | Tests hypothesis **H1**: does some valid lonely intersection always involve the speed-1 runner? |
| `LRCtable2.py` | Tests hypothesis **H2**: with `1, 2 ∈ V` and `vₙ ≤ 2n−3`, does some valid lonely intersection always involve the speed-1 or speed-2 runner? |
| `patterns.py` | Computes every pair realising `κ(V)` for each admissible speed set and tests seven candidate restrictions on them. Six of the seven fail. |
| `timings.py` | Headless version of `lrc.py` that prints the verification table with wall-clock timings. |

The four GUI programs use `tkinter`, and `LRCgraph.py` additionally uses
`matplotlib`. `patterns.py` and `timings.py` run in the terminal and use only
the standard library.

`patterns.py` differs from the other search tools in one respect worth
knowing. `LRCtable.py` and `LRCtable2.py` ask whether *some* valid lonely
intersection has a given property, so they accept every crossing lying on the
lower envelope. `patterns.py` asks about the *highest* intersection, the one
realising `κ(V)`, and so considers only rising/falling crossings and peaks,
since no other breakpoint can be a maximum.

## Exact arithmetic

Every computation runs over the rationals via Python's `fractions.Fraction`.
There is no floating-point comparison anywhere in the search, and this is a
correctness requirement rather than an optimisation: on the arithmetic
progression `V = {1, 2, ..., n}` the bound is **tight**, with
`κ(V) = 1/(n+1)` exactly, so any tolerance would misclassify precisely the
hardest instance.

## Running

Requires Python 3 and, for the visualiser, `matplotlib`.

```bash
pip install matplotlib      # only needed for LRCgraph.py

python LRCgraph.py          # visualiser
python lrc.py               # verification (GUI)
python LRCtable.py          # hypothesis H1 (GUI)
python LRCtable2.py         # hypothesis H2 (GUI)
python patterns.py          # maximiser pair restrictions (terminal)
python timings.py           # verification with timings (terminal)
```

In the GUI tools, enter `n`, choose a mode where offered, and press **Run**.
Rows are colour-coded: green satisfies the hypothesis under test, red is a
counterexample to it.

## Results

The conjecture was reverified for all **125,476** speed sets with `v₁ = 1` and
`vₙ ≤ 2n` for `n ≤ 10`, with no failures. This reproduces results already known
in the literature (the conjecture is settled for `n ≤ 12`) and serves as
validation of the implementation, since it arrives at them by a different
route.

Both geometric hypotheses are **false**:

| Hypothesis | Smallest counterexample | `n` | `1/(n+1)` | witness `t` | `κ(V)` | realising pair |
|---|---|---|---|---|---|---|
| H1 | `{1, 3, 4}` | 3 | 1/4 | 3/7 | 2/7 | (3, 4) |
| H2, `vₙ < 2n−3` | `{1, 2, 4, 5, 6}` | 5 | 1/6 | 3/10 | 1/5 | (4, 6) |
| H2, `vₙ = 2n−3` | `{1, 2, 5, 6, 7, 8, 11}` | 7 | 1/8 | 3/13 | 2/13 | (5, 8) |

**None of these contradicts the Lonely Runner Conjecture.** Each set has a
lonely time; what fails is the stronger geometric property that the lonely time
is witnessed by an intersection involving a particular slow runner. The failure
rate is stable at roughly 8–12% and does not diminish as `n` grows.

Seven natural descriptions of the pair `(vᵢ, vⱼ)` realising `κ(V)` were also
tested exhaustively. The realising pair is **not unique** — the maximum may be
attained at several times, and at any one time three or more runners may be
active — so a restriction counts as satisfied when *some* realising pair meets
it. **Six of the seven fail:**

| Restriction on the realising pair | Smallest failure | pairs there | `κ(V)` |
|---|---|---|---|
| contains a speed `> n` | `{1, 2, 3}` | (1, 3) | 1/4 |
| contains `vₙ` | `{1, 2, 3, 6}` | (1, 3) | 1/4 |
| contains `v₁` or `vₙ` | `{1, 3, 4, 6}` | (3, 4) | 2/7 |
| `gcd(vᵢ, vⱼ) = 1` | `{1, 3, 6}` | (3, 6) | 1/3 |
| `vᵢ + vⱼ > n` | `{1, 2, 3, 6}` | (1, 3) | 1/4 |
| adjacent in `V` | `{1, 2, 3}` | (1, 3) | 1/4 |
| `max(vᵢ, vⱼ) > n/2` | **none for `n ≤ 7`** | — | — |

Two of these matter. The coprimality failure means the pairings produced by
the coprime-matching argument of Bohman and Peng are not in general the pairs
that realise `κ(V)`.

And the size condition `max(vᵢ, vⱼ) > n/2` holds for **every** speed set with
`n ≤ 7`, all 2349 of them. It first fails at `n = 8`, on
`V = {1, 2, 3, 4, 7, 8, 12, 13}` where `κ = 1/5` at `t = 1/5` is realised only
by `(1, 4)` and `max = 4 = n/2` exactly. So it fails by an equality alone,
and whether the weakened `max(vᵢ, vⱼ) ≥ n/2` survives is open.

## Reproducing the paper's tables

| Table | Script |
|---|---|
| Verification and timings | `lrc.py`, `timings.py` |
| H1 failure counts | `LRCtable.py` |
| H2 failure counts | `LRCtable2.py` |
| Counterexample summary | `LRCgraph.py`, per speed set |
| Realising-pair restrictions | `patterns.py` |

## References

- G. Perarnau and O. Serra, *The Lonely Runner Conjecture turns 60*, Computer Science Review **58** (2025), 100798.
- T. Tao, *Some remarks on the lonely runner conjecture*, Contributions to Discrete Mathematics **13** (2018), no. 2, 1–31.
- T. Bohman and F. Peng, *Coprime mappings and lonely runners*, arXiv:2109.09860.
- R. K. Pandey, *A note on the Lonely Runner Conjecture*, Journal of Integer Sequences **12** (2009).
- M. Rosenfeld, *The lonely runner conjecture holds for eight runners*, arXiv:2509.14111.

## License

MIT.
