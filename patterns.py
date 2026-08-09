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

All four fail. This program produces the counts reported in Table 5 and prints
the smallest counterexample to each restriction.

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


def graph_segments(speeds):
    """
    Every runner graph as exact linear segments.

    Each segment stores:
        left endpoint, right endpoint, slope, intercept,
        runner index, runner speed, orientation
    """
    segments = []

    for runner_index, speed in enumerate(speeds):
        for k in range(speed):
            left = Fraction(k, speed)
            peak = Fraction(2 * k + 1, 2 * speed)
            right = Fraction(k + 1, speed)

            segments.append(
                (left, peak, Fraction(speed), Fraction(-k),
                 runner_index, speed, "rising")
            )

            segments.append(
                (peak, right, Fraction(-speed), Fraction(k + 1),
                 runner_index, speed, "falling")
            )

    return segments


def envelope_maximiser(speeds):
    """
    Returns (t, kappa, pair) where pair is the sorted tuple of speeds
    realising the maximum of the lower envelope.

    Only rising/falling crossings are considered, together with peaks,
    since by Corollary 5.3 no other breakpoint can be a maximum.
    """
    segments = graph_segments(speeds)
    best = None

    for first_index in range(len(segments)):
        for second_index in range(first_index + 1, len(segments)):
            (left1, right1, slope1, intercept1,
             runner1, speed1, kind1) = segments[first_index]

            (left2, right2, slope2, intercept2,
             runner2, speed2, kind2) = segments[second_index]

            if runner1 == runner2:
                continue

            # One edge must rise and the other fall.
            if {kind1, kind2} != {"rising", "falling"}:
                continue

            t = (intercept2 - intercept1) / (slope1 - slope2)

            if not (left1 <= t <= right1
                    and left2 <= t <= right2
                    and Fraction(0) < t < Fraction(1)):
                continue

            y = slope1 * t + intercept1

            # The crossing must lie on the lower envelope.
            if any(height(v, t) < y for v in speeds):
                continue

            if best is None or y > best[1]:
                best = (t, y, tuple(sorted((speed1, speed2))))

    # Peaks, for the rare case where the maximum is attained at one.
    for speed in speeds:
        for k in range(speed):
            t = Fraction(2 * k + 1, 2 * speed)

            if not (Fraction(0) < t < Fraction(1)):
                continue

            y = min(height(v, t) for v in speeds)

            if best is None or y > best[1]:
                best = (t, y, (speed,))

    return best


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


RESTRICTIONS = [
    ("contains a speed > n", contains_speed_above_n),
    ("contains v_n", contains_last_speed),
    ("contains v_1 or v_n", contains_first_or_last_speed),
    ("max(v_i,v_j) > n/2", largest_exceeds_half_n),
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
            result = envelope_maximiser(speeds)

            if result is None:
                continue

            t, kappa, pair = result
            total += 1

            for label, test in RESTRICTIONS:
                if test(pair, speeds, n):
                    satisfied[label] += 1
                elif first_failure[label] is None:
                    first_failure[label] = (speeds, pair, t, kappa)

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
            speeds, pair, t, kappa = first_failure[label]
            print(f"  {label:22s}  V = {speeds}, pair = {pair}, "
                  f"t = {t}, kappa = {kappa}")


if __name__ == "__main__":
    main()
