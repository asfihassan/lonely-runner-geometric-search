import tkinter as tk
from tkinter import ttk, messagebox
import itertools
from fractions import Fraction


# ------------------------------------------------------------
# LONELY RUNNER MATHEMATICAL FUNCTIONS
# ------------------------------------------------------------

def height(speed, t):
    """
    Returns the distance of speed * t to the nearest integer.

    This is:
        ||speed * t||

    The answer is always between 0 and 1/2.
    """
    x = speed * t
    frac = x - (x.numerator // x.denominator)
    return min(frac, 1 - frac)


def is_good_time(speeds, gap, t):
    """
    A time is good when every runner is at least gap away
    from the stationary starting point.
    """
    return all(height(speed, t) >= gap for speed in speeds)


def event_times(
    speeds,
    gap,
    lo=Fraction(0),
    hi=Fraction(1),
):
    """
    Produces the important times where the status of the runners
    can change.

    These include:
    1. Peaks and endpoints of each runner graph.
    2. Times when a runner reaches exactly the loneliness bound.
    """
    times = set()

    for speed in speeds:
        # Add graph endpoints and peaks.
        for k in range(2 * speed + 1):
            t = Fraction(k, 2 * speed)

            if lo < t < hi:
                times.add(t)

        # Add times where the runner is exactly gap away
        # from an integer.
        m = 0

        while True:
            a = Fraction(m, speed) + Fraction(gap, speed)
            b = Fraction(m + 1, speed) - Fraction(gap, speed)

            if lo < a < hi:
                times.add(a)

            if lo < b < hi:
                times.add(b)

            if a > hi and b > hi:
                break

            m += 1

    return sorted(times)


def find_first_good_time(speeds, gap):
    """
    Searches all relevant exact event times and all intervals
    between consecutive event times.

    Returns the first good time that is found.

    Returns None if no good time exists.
    """
    events = event_times(speeds, gap)

    brackets = (
        [Fraction(0)]
        + events
        + [Fraction(1)]
    )

    # First test every exact event time.
    for t in brackets:
        if Fraction(0) < t < Fraction(1):
            if is_good_time(speeds, gap, t):
                return t

    # Then test the midpoint of every interval.
    for left, right in zip(
        brackets,
        brackets[1:],
    ):
        if left >= right:
            continue

        midpoint = (left + right) / 2

        if is_good_time(speeds, gap, midpoint):
            return midpoint

    return None


def lonely_time_exists(speeds, gap):
    """
    Returns True exactly when the LRC loneliness condition
    is satisfied for the speed set.
    """
    return find_first_good_time(speeds, gap) is not None


# ------------------------------------------------------------
# GRAPH SEGMENTS AND INTERSECTIONS
# ------------------------------------------------------------

def graph_segments(speeds):
    """
    Converts every runner graph into exact linear segments.

    Each segment stores:
        left endpoint
        right endpoint
        slope
        intercept
        runner index
        runner speed
    """
    segments = []

    for runner_index, speed in enumerate(speeds):
        for k in range(speed):
            left = Fraction(k, speed)
            peak = Fraction(2 * k + 1, 2 * speed)
            right = Fraction(k + 1, speed)

            # Increasing part of the triangle.
            segments.append(
                (
                    left,
                    peak,
                    Fraction(speed),
                    Fraction(-k),
                    runner_index,
                    speed,
                )
            )

            # Decreasing part of the triangle.
            segments.append(
                (
                    peak,
                    right,
                    Fraction(-speed),
                    Fraction(k + 1),
                    runner_index,
                    speed,
                )
            )

    return segments


def segment_intersection(segment1, segment2):
    """
    Finds the exact intersection of two graph segments.

    Returns:
        (t, y, runner1, runner2)

    Returns None when the segments do not intersect properly.
    """
    (
        left1,
        right1,
        slope1,
        intercept1,
        runner1,
        speed1,
    ) = segment1

    (
        left2,
        right2,
        slope2,
        intercept2,
        runner2,
        speed2,
    ) = segment2

    # Do not intersect two segments belonging to the same runner.
    if runner1 == runner2:
        return None

    # Parallel segments do not have one unique intersection.
    if slope1 == slope2:
        return None

    t = (
        intercept2 - intercept1
    ) / (
        slope1 - slope2
    )

    if not (
        left1 <= t <= right1
        and left2 <= t <= right2
        and Fraction(0) < t < Fraction(1)
    ):
        return None

    y = slope1 * t + intercept1

    return (
        t,
        y,
        runner1,
        runner2,
    )


def valid_intersections(speeds, gap):
    """
    Finds valid lower-envelope intersections.

    An intersection is accepted only when:

    1. Its height is at least 1/(n+1).
    2. Every runner is at least as high as the intersection.

    Therefore, the intersection represents a valid good time.
    """
    segments = graph_segments(speeds)
    points = set()

    for first_index in range(len(segments)):
        for second_index in range(
            first_index + 1,
            len(segments),
        ):
            result = segment_intersection(
                segments[first_index],
                segments[second_index],
            )

            if result is None:
                continue

            (
                t,
                y,
                runner1,
                runner2,
            ) = result

            # The intersection must meet the LRC bound.
            if y < gap:
                continue

            # No other runner may lie below this intersection.
            if not all(
                height(speed, t) >= y
                for speed in speeds
            ):
                continue

            points.add(
                (
                    t,
                    y,
                    runner1,
                    runner2,
                )
            )

    return sorted(
        points,
        key=lambda point: (
            point[0],
            point[1],
            point[2],
            point[3],
        ),
    )


# ------------------------------------------------------------
# ANALYZE ONE SPEED SET
# ------------------------------------------------------------

def analyze(speeds):
    """
    Analyzes one speed set.

    Every speed set generated by this program contains:
        speed 1
        speed 2

    The hypothesis succeeds when there is a valid intersection
    involving either:
        the runner with speed 1
    or:
        the runner with speed 2
    """
    n = len(speeds)
    gap = Fraction(1, n + 1)

    first_good_time = find_first_good_time(
        speeds,
        gap,
    )

    has_good = first_good_time is not None

    intersections = valid_intersections(
        speeds,
        gap,
    )

    first_intersection = (
        intersections[0]
        if intersections
        else None
    )

    # Because every set starts with (1, 2), these should be:
    # speed1_index = 0
    # speed2_index = 1
    #
    # We still locate them explicitly for safety.
    speed1_index = speeds.index(1)
    speed2_index = speeds.index(2)

    speed1_or_speed2_intersections = []

    for point in intersections:
        (
            t,
            y,
            runner_a,
            runner_b,
        ) = point

        involves_speed1 = (
            runner_a == speed1_index
            or runner_b == speed1_index
        )

        involves_speed2 = (
            runner_a == speed2_index
            or runner_b == speed2_index
        )

        if involves_speed1 or involves_speed2:
            speed1_or_speed2_intersections.append(point)

    first_speed1_or_speed2_intersection = (
        speed1_or_speed2_intersections[0]
        if speed1_or_speed2_intersections
        else None
    )

    good_t = (
        first_intersection[0]
        if first_intersection is not None
        else first_good_time
    )

    good_h = (
        first_intersection[1]
        if first_intersection is not None
        else (
            min(
                height(speed, first_good_time)
                for speed in speeds
            )
            if first_good_time is not None
            else None
        )
    )

    edge12_t = (
        first_speed1_or_speed2_intersection[0]
        if first_speed1_or_speed2_intersection is not None
        else None
    )

    edge12_h = (
        first_speed1_or_speed2_intersection[1]
        if first_speed1_or_speed2_intersection is not None
        else None
    )

    involved_speeds = None

    if first_speed1_or_speed2_intersection is not None:
        (
            intersection_t,
            intersection_y,
            runner_a,
            runner_b,
        ) = first_speed1_or_speed2_intersection

        involved_speeds = (
            speeds[runner_a],
            speeds[runner_b],
        )

    has_edge12 = (
        first_speed1_or_speed2_intersection
        is not None
    )

    return {
        "speeds": speeds,
        "gap": gap,
        "has_good": has_good,
        "has_intersection": first_intersection is not None,
        "good_t": good_t,
        "good_h": good_h,
        "has_edge12": has_edge12,
        "edge12_t": edge12_t,
        "edge12_h": edge12_h,
        "edge12_pair": involved_speeds,

        # LRC counterexample:
        # No good time exists.
        "cx_lrc": not has_good,

        # Hypothesis counterexample:
        # A good time exists, but no valid lower-envelope
        # intersection involves speed 1 or speed 2.
        "cx_hyp": has_good and not has_edge12,
    }


# ------------------------------------------------------------
# GENERATE SPEED SETS
# ------------------------------------------------------------

def enumerate_speed_sets(
    n,
    last_equals_2n_minus_3,
):
    """
    Generates every increasing n-speed set satisfying:

        v_1 = 1
        v_2 = 2
        v_n <= 2n - 3

    Exact mode:
        v_n = 2n - 3

    At-most mode:
        v_n <= 2n - 3

    IMPORTANT:
    Speed 1 and speed 2 are placed into every set before any
    combinations are generated. Therefore, a set such as
    (1, 3, 4, 5) can never appear.
    """
    upper = 2 * n - 3

    # For distinct speeds 1 and 2 to appear, n must be at least 3
    # under this particular upper-bound condition.
    if n < 3:
        return

    if upper < 3:
        return

    if last_equals_2n_minus_3:
        # The set must begin with 1 and 2 and end with upper.
        #
        # We need n - 3 additional speeds strictly between
        # speed 2 and the maximum speed.
        middle_count = n - 3

        for middle_speeds in itertools.combinations(
            range(3, upper),
            middle_count,
        ):
            yield (
                (1, 2)
                + middle_speeds
                + (upper,)
            )

    else:
        # The set must begin with 1 and 2.
        #
        # Choose the remaining n - 2 speeds from:
        #     3, 4, ..., 2n - 3
        remaining_count = n - 2

        for remaining_speeds in itertools.combinations(
            range(3, upper + 1),
            remaining_count,
        ):
            yield (
                (1, 2)
                + remaining_speeds
            )


# ------------------------------------------------------------
# TKINTER WINDOW
# ------------------------------------------------------------

root = tk.Tk()

root.title(
    "Lonely Runner — Exhaustive Speed-1-or-Speed-2 "
    "Intersection Search"
)

try:
    root.state("zoomed")
except tk.TclError:
    root.geometry("1500x800")


# ------------------------------------------------------------
# TOP INPUT AREA
# ------------------------------------------------------------

top = tk.Frame(root)

top.pack(
    fill="x",
    padx=10,
    pady=8,
)

tk.Label(
    top,
    text="n (runners)",
).pack(
    side="left",
)

n_entry = tk.Entry(
    top,
    width=6,
)

n_entry.pack(
    side="left",
    padx=5,
)

n_entry.insert(
    0,
    "4",
)

mode_var = tk.StringVar(
    value="leq",
)

tk.Label(
    top,
    text="   last runner speed:",
).pack(
    side="left",
)

tk.Radiobutton(
    top,
    text="v_n = 2n-3",
    variable=mode_var,
    value="eq",
).pack(
    side="left",
)

tk.Radiobutton(
    top,
    text="all v_n ≤ 2n-3",
    variable=mode_var,
    value="leq",
).pack(
    side="left",
)


# ------------------------------------------------------------
# SUMMARY LABEL
# ------------------------------------------------------------

summary = tk.Label(
    root,
    text="",
    anchor="w",
    justify="left",
    font=(
        "TkDefaultFont",
        10,
        "bold",
    ),
)

summary.pack(
    fill="x",
    padx=10,
    pady=4,
)


# ------------------------------------------------------------
# RESULTS TABLE
# ------------------------------------------------------------

table_frame = tk.Frame(root)

table_frame.pack(
    fill="both",
    expand=True,
    padx=10,
    pady=6,
)

columns = (
    "speeds",
    "gap",
    "good_time",
    "good_t",
    "good_h",
    "edge12",
    "edge12_t",
    "edge12_h",
    "edge12_pair",
    "verdict",
)

headings = {
    "speeds": "Speeds",
    "gap": "1/(n+1)",
    "good_time": "Lonely time exists?",
    "good_t": "First valid time t",
    "good_h": "Minimum height",
    "edge12": "Speed-1 or speed-2 intersection?",
    "edge12_t": "First speed-1/2 t",
    "edge12_h": "Intersection height",
    "edge12_pair": "Intersecting speeds",
    "verdict": "Verdict",
}

widths = {
    "speeds": 210,
    "gap": 80,
    "good_time": 130,
    "good_t": 145,
    "good_h": 125,
    "edge12": 210,
    "edge12_t": 145,
    "edge12_h": 125,
    "edge12_pair": 140,
    "verdict": 390,
}

tree = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    height=25,
)

for column in columns:
    tree.heading(
        column,
        text=headings[column],
    )

    tree.column(
        column,
        width=widths[column],
        anchor="w",
    )

vertical_scrollbar = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=tree.yview,
)

horizontal_scrollbar = ttk.Scrollbar(
    table_frame,
    orient="horizontal",
    command=tree.xview,
)

tree.configure(
    yscrollcommand=vertical_scrollbar.set,
    xscrollcommand=horizontal_scrollbar.set,
)

tree.grid(
    row=0,
    column=0,
    sticky="nsew",
)

vertical_scrollbar.grid(
    row=0,
    column=1,
    sticky="ns",
)

horizontal_scrollbar.grid(
    row=1,
    column=0,
    sticky="ew",
)

table_frame.rowconfigure(
    0,
    weight=1,
)

table_frame.columnconfigure(
    0,
    weight=1,
)


# ------------------------------------------------------------
# TABLE ROW COLOURS
# ------------------------------------------------------------

tree.tag_configure(
    "cx_hyp",
    background="#ffd6d6",
)

tree.tag_configure(
    "cx_lrc",
    background="#ff9a9a",
)

tree.tag_configure(
    "ok",
    background="#e8f5e9",
)


# ------------------------------------------------------------
# RUN SEARCH
# ------------------------------------------------------------

def run_search():
    try:
        n = int(n_entry.get())

    except ValueError:
        messagebox.showerror(
            "Input error",
            "n must be an integer.",
        )
        return

    if n < 3:
        messagebox.showerror(
            "Input error",
            (
                "n must be at least 3 because every tested set "
                "must contain the distinct speeds 1 and 2 while "
                "also satisfying v_n ≤ 2n-3."
            ),
        )
        return

    last_equals_2n_minus_3 = (
        mode_var.get() == "eq"
    )

    # Remove old rows before starting a new search.
    for row in tree.get_children():
        tree.delete(row)

    total = 0
    lrc_fail = 0
    hypothesis_fail = 0

    generated_sets = enumerate_speed_sets(
        n,
        last_equals_2n_minus_3,
    )

    for speeds in generated_sets:
        # Defensive check:
        # Never allow a generated set that does not start with 1, 2.
        if len(speeds) < 2:
            continue

        if speeds[0] != 1 or speeds[1] != 2:
            continue

        total += 1

        result = analyze(speeds)

        if result["cx_lrc"]:
            lrc_fail += 1

            verdict = (
                "COUNTEREXAMPLE TO LRC: "
                "no good time exists"
            )

            tag = "cx_lrc"

        elif result["cx_hyp"]:
            hypothesis_fail += 1

            verdict = (
                "Lonely time exists, but no valid intersection "
                "involving the speed-1 runner or speed-2 runner"
            )

            tag = "cx_hyp"

        else:
            verdict = (
                "Valid intersection involving the speed-1 runner "
                "or speed-2 runner found"
            )

            tag = "ok"

        speed_text = " ".join(
            map(
                str,
                result["speeds"],
            )
        )

        good_t_text = (
            str(result["good_t"])
            if result["good_t"] is not None
            else ""
        )

        good_h_text = (
            str(result["good_h"])
            if result["good_h"] is not None
            else ""
        )

        edge12_t_text = (
            str(result["edge12_t"])
            if result["edge12_t"] is not None
            else ""
        )

        edge12_h_text = (
            str(result["edge12_h"])
            if result["edge12_h"] is not None
            else ""
        )

        edge12_pair_text = (
            " and ".join(
                map(
                    str,
                    result["edge12_pair"],
                )
            )
            if result["edge12_pair"] is not None
            else ""
        )

        tree.insert(
            "",
            "end",
            values=(
                speed_text,
                str(result["gap"]),
                (
                    "yes"
                    if result["has_good"]
                    else "no"
                ),
                good_t_text,
                good_h_text,
                (
                    "yes"
                    if result["has_edge12"]
                    else "no"
                ),
                edge12_t_text,
                edge12_h_text,
                edge12_pair_text,
                verdict,
            ),
            tags=(tag,),
        )

    mode_text = (
        "v_n = 2n-3"
        if last_equals_2n_minus_3
        else "v_n ≤ 2n-3"
    )

    if total == 0:
        conclusion = (
            "No valid speed sets exist for these conditions."
        )

    elif lrc_fail > 0:
        conclusion = (
            f"{lrc_fail} LRC counterexample(s) found"
        )

        if hypothesis_fail > 0:
            conclusion += (
                f"; hypothesis also fails in "
                f"{hypothesis_fail} case(s)."
            )
        else:
            conclusion += "."

    elif hypothesis_fail > 0:
        conclusion = (
            f"HYPOTHESIS FAILS in "
            f"{hypothesis_fail} case(s)."
        )

    else:
        conclusion = (
            "HYPOTHESIS HOLDS: every tested set has a valid "
            "intersection involving speed 1 or speed 2."
        )

    summary.config(
        text=(
            f"n = {n}   "
            f"mode: {mode_text}   "
            f"required speeds: v₁ = 1 and v₂ = 2   |   "
            f"cases: {total}   |   "
            f"{conclusion}"
        )
    )


# ------------------------------------------------------------
# CLEAR RESULTS
# ------------------------------------------------------------

def clear_all():
    for row in tree.get_children():
        tree.delete(row)

    summary.config(
        text="",
    )


# ------------------------------------------------------------
# BUTTONS
# ------------------------------------------------------------

tk.Button(
    top,
    text="Run",
    command=run_search,
).pack(
    side="left",
    padx=12,
)

tk.Button(
    top,
    text="Clear",
    command=clear_all,
).pack(
    side="left",
    padx=4,
)


# ------------------------------------------------------------
# START PROGRAM
# ------------------------------------------------------------

root.mainloop()