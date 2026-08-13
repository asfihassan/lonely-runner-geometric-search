"""
patterns.py -- reproduces Table 5 of the report.

For every speed set with v_1 = 1 and v_n <= 2n, this program computes the
maximiser of the lower envelope (that is, the time realising kappa(V)) and the
pair of speeds that realises it. It then counts how often that pair satisfies
each of four candidate restrictions:

    1. the pair contains a speed greater than n
    2. the pair contains v_n
    3. the pair contains v_1 or v_n
    4. max(v_i, v_j) > n / 2
    5. gcd(v_i, v_j) = 1
    6. m = v_i + v_j > n
    7. the pair is adjacent in the sorted speed set

Six of the seven fail. The seventh, max(v_i, v_j) > n/2, holds for every
set with n <= 7 and first fails at n = 8. This program produces the counts reported in Table 5 and prints the
smallest counterexample to each restriction.

By Corollary 5.3 of the report, kappa(V) is attained either at a peak of a
single runner or at a crossing where one edge rises and the other falls.
Same-direction crossings cannot be maxima, so they are skipped here -- this is
the difference between this program and valid_intersections() in the other
scripts, which accepts every crossing on the lower envelope.

HOW TO RUN
----------
    python patterns.py

Takes about a minute to reach n = 7.
"""

import itertools
import time
from fractions import Fraction

MAX_N = 7


# ----------------------------------------------------------------------
# Mathematical core (shared with lrc.py)
# ----------------------------------------------------------------------

def height(speed, t):
    """Distance from speed*t to the nearest integer, i.e. ||t*v||."""
    x = speed * t
    frac = x - (x.numerator // x.denominator)
    return min(frac, 1 - frac)


def envelope_maximisers(speeds):
    """
    Returns (kappa, pairs) where pairs is the set of every speed pair that
    realises the maximum of the lower envelope.

    The realising pair is not unique, for two separate reasons. The maximum
    may be attained at several distinct times, and at any one of those times
    three or more runners may be active, in which case every rising/falling
    pair among them realises it. See Remark 5.4 of the report. A restriction
    is therefore counted as satisfied when SOME realising pair meets it,
    which is the reading that matters for restricting the Haralambis moduli.

    Only rising/falling crossings and peaks are examined, since by
    Corollary 5.3 no other breakpoint can be a maximum.
    """
    candidates = set()

    # Peaks of each runner.
    for speed in speeds:
        for k in range(speed):
            t = Fraction(2 * k + 1, 2 * speed)

            if Fraction(0) < t < Fraction(1):
                candidates.add(t)

    # Rising/falling crossings: t = l / (v_i + v_j).
    for first, second in itertools.combinations(speeds, 2):
        m = first + second

        for l in range(1, m):
            candidates.add(Fraction(l, m))

    kappa = None
    best_times = []

    for t in sorted(candidates):
        y = min(height(v, t) for v in speeds)

        if kappa is None or y > kappa:
            kappa = y
            best_times = [t]
        elif y == kappa:
            best_times.append(t)

    if kappa is None:
        return None

    pairs = set()

    for t in best_times:
        active = [v for v in speeds if height(v, t) == kappa]
        rising, falling = [], []

        for v in active:
            x = v * t
            frac = x - (x.numerator // x.denominator)

            if frac == Fraction(1, 2):
                pairs.add((v, v))
            elif frac < Fraction(1, 2):
                rising.append(v)
            else:
                falling.append(v)

        for a in rising:
            for b in falling:
                if (t * (a + b)).denominator == 1:
                    pairs.add(tuple(sorted((a, b))))

    return kappa, pairs


def enumerate_speed_sets(n):
    """Every increasing set with v_1 = 1 and v_n <= 2n."""
    for combo in itertools.combinations(range(2, 2 * n + 1), n - 1):
        yield (1,) + combo


# ----------------------------------------------------------------------
# The four candidate restrictions
# ----------------------------------------------------------------------

def contains_speed_above_n(pair, speeds, n):
    return any(v > n for v in pair)


def contains_last_speed(pair, speeds, n):
    return speeds[-1] in pair


def contains_first_or_last_speed(pair, speeds, n):
    return speeds[0] in pair or speeds[-1] in pair


def largest_exceeds_half_n(pair, speeds, n):
    return max(pair) * 2 > n


def coprime_pair(pair, speeds, n):
    from math import gcd
    if len(pair) < 2:
        return True
    return gcd(pair[0], pair[1]) == 1


def modulus_exceeds_n(pair, speeds, n):
    return sum(pair) > n


def adjacent_in_set(pair, speeds, n):
    if len(pair) < 2:
        return True
    i = speeds.index(pair[0])
    j = speeds.index(pair[1])
    return abs(i - j) == 1


RESTRICTIONS = [
    ("contains a speed > n", contains_speed_above_n),
    ("contains v_n", contains_last_speed),
    ("contains v_1 or v_n", contains_first_or_last_speed),
    ("max(v_i,v_j) > n/2", largest_exceeds_half_n),
    ("gcd(v_i,v_j) = 1", coprime_pair),
    ("m = v_i+v_j > n", modulus_exceeds_n),
    ("adjacent in V", adjacent_in_set),
]


# ----------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------

def main():
    labels = [label for label, _ in RESTRICTIONS]

    header = f"{'n':>3} {'sets':>7}"
    for label in labels:
        header += f" {label:>22}"
    print(header)
    print("-" * len(header))

    first_failure = {label: None for label in labels}

    for n in range(3, MAX_N + 1):
        start = time.time()
        total = 0
        satisfied = {label: 0 for label in labels}

        for speeds in enumerate_speed_sets(n):
            result = envelope_maximisers(speeds)

            if result is None:
                continue

            kappa, pairs = result
            total += 1

            for label, test in RESTRICTIONS:
                if any(test(p, speeds, n) for p in pairs):
                    satisfied[label] += 1
                elif first_failure[label] is None:
                    first_failure[label] = (speeds, sorted(pairs), kappa)

        row = f"{n:3d} {total:7d}"
        for label in labels:
            row += f" {satisfied[label]:22d}"
        print(row, f"  ({time.time() - start:.1f}s)", flush=True)

    print()
    print("Smallest counterexample to each restriction:")

    for label in labels:
        if first_failure[label] is None:
            print(f"  {label:22s}  none found")
        else:
            speeds, pairs, kappa = first_failure[label]
            print(f"  {label:22s}  V = {speeds}, kappa = {kappa}, "
                  f"pairs = {pairs}")


if __name__ == "__main__":
    main()
