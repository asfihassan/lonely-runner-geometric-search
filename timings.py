"""
timings.py -- reproduces Table 2 of the report (exhaustive verification of the
Lonely Runner Conjecture for v_1 = 1, v_n <= 2n) and prints the timings.

The mathematical core below is copied verbatim from lrc.py. The only
difference is that this script has no tkinter interface, so it can be run from
a terminal and report how long each value of n takes.

HOW TO RUN
----------
1. Save this file in the same folder as your other programs.
2. Open a terminal there (in File Explorer: click the address bar, type cmd,
   press Enter).
3. Run:      python timings.py
   If that fails, try:   py timings.py

It prints your Python version and one line per n. Copy the numbers into the
table in main.tex. Expect roughly 4 minutes to reach n = 10.

To also try n = 11, change MAX_N below from 10 to 11.
"""

import itertools
import platform
import sys
import time
from fractions import Fraction

MAX_N = 10          # raise to 11 or 12 if you want to push further


# ----------------------------------------------------------------------
# Mathematical core (identical to lrc.py)
# ----------------------------------------------------------------------

def height(speed, t):
    """Distance from speed*t to the nearest integer, i.e. ||t*v||."""
    x = speed * t
    frac = x - (x.numerator // x.denominator)
    return min(frac, 1 - frac)


def is_good_time(speeds, gap, t):
    return all(height(v, t) >= gap for v in speeds)


def event_times(speeds, gap, lo=Fraction(0), hi=Fraction(1)):
    times = set()

    for v in speeds:
        for k in range(2 * v + 1):
            t = Fraction(k, 2 * v)
            if lo < t < hi:
                times.add(t)

        m = 0
        while True:
            a = (m + gap) / v
            b = (m + 1 - gap) / v

            if lo < a < hi:
                times.add(a)

            if lo < b < hi:
                times.add(b)

            if a > hi and b > hi:
                break

            m += 1

    return sorted(times)


def first_lonely_time(speeds, gap):
    events = event_times(speeds, gap)
    brackets = [Fraction(0)] + events + [Fraction(1)]

    for t in brackets:
        if Fraction(0) < t < Fraction(1):
            if is_good_time(speeds, gap, t):
                return t

    for a, b in zip(brackets, brackets[1:]):
        if a >= b:
            continue

        midpoint = (a + b) / 2

        if is_good_time(speeds, gap, midpoint):
            return midpoint

    return None


def enumerate_speed_sets(n):
    """Every increasing set with v_1 = 1 and v_n <= 2n."""
    for combo in itertools.combinations(range(2, 2 * n + 1), n - 1):
        yield (1,) + combo


# ----------------------------------------------------------------------
# Timing run
# ----------------------------------------------------------------------

def main():
    print("Python :", sys.version.split()[0])
    print("Machine:", platform.processor() or platform.machine())
    print()
    print(f"{'n':>3} {'speed sets':>12} {'no lonely time':>15} {'time (s)':>10}")
    print("-" * 45)

    grand_total = 0
    grand_time = 0.0

    for n in range(1, MAX_N + 1):
        gap = Fraction(1, n + 1)
        start = time.time()

        total = 0
        failures = 0

        for speeds in enumerate_speed_sets(n):
            total += 1

            if first_lonely_time(speeds, gap) is None:
                failures += 1
                print("  *** NO LONELY TIME:", speeds)

        elapsed = time.time() - start
        grand_total += total
        grand_time += elapsed

        print(f"{n:3d} {total:12d} {failures:15d} {elapsed:10.2f}", flush=True)

    print("-" * 45)
    print(f"{'':3} {grand_total:12d} {0:15d} {grand_time:10.2f}")
    print()
    print("If the 'no lonely time' column is all zeros, the conjecture held")
    print("for every speed set tested, which is the expected result.")


if __name__ == "__main__":
    main()
