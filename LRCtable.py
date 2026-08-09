import tkinter as tk
from tkinter import ttk, messagebox
import itertools
from fractions import Fraction


def height(speed, t):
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


def lonely_time_exists(speeds, gap):
    events = event_times(speeds, gap)
    brackets = [Fraction(0)] + events + [Fraction(1)]

    for t in brackets:
        if Fraction(0) < t < Fraction(1):
            if is_good_time(speeds, gap, t):
                return True

    for a, b in zip(brackets, brackets[1:]):
        if a >= b:
            continue

        midpoint = (a + b) / 2

        if is_good_time(speeds, gap, midpoint):
            return True

    return False


def graph_segments(speeds):
    segments = []

    for runner_index, speed in enumerate(speeds):
        for k in range(speed):
            left = Fraction(k, speed)
            peak = Fraction(2 * k + 1, 2 * speed)
            right = Fraction(k + 1, speed)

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
    left1, right1, slope1, intercept1, runner1, speed1 = segment1
    left2, right2, slope2, intercept2, runner2, speed2 = segment2

    if runner1 == runner2:
        return None

    if slope1 == slope2:
        return None

    t = (intercept2 - intercept1) / (slope1 - slope2)

    if not (
        left1 <= t <= right1
        and left2 <= t <= right2
        and Fraction(0) < t < Fraction(1)
    ):
        return None

    y = slope1 * t + intercept1

    return t, y, runner1, runner2


def valid_intersections(speeds, gap):
    segments = graph_segments(speeds)
    points = set()

    for first_index in range(len(segments)):
        for second_index in range(first_index + 1, len(segments)):
            result = segment_intersection(
                segments[first_index],
                segments[second_index],
            )

            if result is None:
                continue

            t, y, runner1, runner2 = result

            if y < gap:
                continue

            if not all(height(v, t) >= y for v in speeds):
                continue

            points.add((t, y, runner1, runner2))

    return sorted(
        points,
        key=lambda point: (
            point[0],
            point[1],
            point[2],
            point[3],
        ),
    )


def analyze(speeds):
    n = len(speeds)
    gap = Fraction(1, n + 1)

    has_good = lonely_time_exists(speeds, gap)
    intersections = valid_intersections(speeds, gap)

    first_intersection = intersections[0] if intersections else None

    speed1_intersections = [
        point
        for point in intersections
        if point[2] == 0 or point[3] == 0
    ]

    first_speed1_intersection = (
        speed1_intersections[0]
        if speed1_intersections
        else None
    )

    good_t = (
        first_intersection[0]
        if first_intersection is not None
        else None
    )

    good_h = (
        first_intersection[1]
        if first_intersection is not None
        else None
    )

    edge1_t = (
        first_speed1_intersection[0]
        if first_speed1_intersection is not None
        else None
    )

    edge1_h1 = (
        height(1, edge1_t)
        if edge1_t is not None
        else None
    )

    has_edge1 = first_speed1_intersection is not None

    return {
        "speeds": speeds,
        "gap": gap,
        "has_good": has_good,
        "has_intersection": first_intersection is not None,
        "good_t": good_t,
        "good_h": good_h,
        "has_edge1": has_edge1,
        "edge1_t": edge1_t,
        "edge1_h1": edge1_h1,
        "cx_lrc": not has_good,
        "cx_hyp": has_good and not has_edge1,
    }


def enumerate_speed_sets(n, last_equals_2n):
    upper = 2 * n

    if last_equals_2n:
        for combo in itertools.combinations(
            range(2, upper),
            n - 2,
        ):
            yield (1,) + combo + (upper,)
    else:
        for combo in itertools.combinations(
            range(2, upper + 1),
            n - 1,
        ):
            yield (1,) + combo


root = tk.Tk()
root.title("Lonely Runner — Exhaustive Speed-1 Intersection Search")
root.state("zoomed")

top = tk.Frame(root)
top.pack(fill="x", padx=10, pady=8)

tk.Label(top, text="n (runners)").pack(side="left")

n_entry = tk.Entry(top, width=6)
n_entry.pack(side="left", padx=5)
n_entry.insert(0, "4")

mode_var = tk.StringVar(value="leq")

tk.Label(
    top,
    text="   last runner speed:",
).pack(side="left")

tk.Radiobutton(
    top,
    text="v_n = 2n",
    variable=mode_var,
    value="eq",
).pack(side="left")

tk.Radiobutton(
    top,
    text="all v_n ≤ 2n",
    variable=mode_var,
    value="leq",
).pack(side="left")

summary = tk.Label(
    root,
    text="",
    anchor="w",
    justify="left",
    font=("TkDefaultFont", 10, "bold"),
)
summary.pack(fill="x", padx=10, pady=4)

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
    "edge1",
    "edge1_t",
    "edge1_h1",
    "verdict",
)

headings = {
    "speeds": "Speeds",
    "gap": "1/(n+1)",
    "good_time": "Lonely time exists?",
    "good_t": "First valid intersection t",
    "good_h": "Intersection height",
    "edge1": "Speed-1 intersection?",
    "edge1_t": "First speed-1 t",
    "edge1_h1": "Speed-1 height",
    "verdict": "Verdict",
}

widths = {
    "speeds": 220,
    "gap": 80,
    "good_time": 130,
    "good_t": 160,
    "good_h": 130,
    "edge1": 140,
    "edge1_t": 140,
    "edge1_h1": 130,
    "verdict": 240,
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

vsb = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=tree.yview,
)

hsb = ttk.Scrollbar(
    table_frame,
    orient="horizontal",
    command=tree.xview,
)

tree.configure(
    yscrollcommand=vsb.set,
    xscrollcommand=hsb.set,
)

tree.grid(
    row=0,
    column=0,
    sticky="nsew",
)

vsb.grid(
    row=0,
    column=1,
    sticky="ns",
)

hsb.grid(
    row=1,
    column=0,
    sticky="ew",
)

table_frame.rowconfigure(0, weight=1)
table_frame.columnconfigure(0, weight=1)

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


def run_search():
    try:
        n = int(n_entry.get())
    except ValueError:
        messagebox.showerror(
            "Input",
            "n must be an integer.",
        )
        return

    if n < 2:
        messagebox.showerror(
            "Input",
            "n must be at least 2.",
        )
        return

    last_equals_2n = mode_var.get() == "eq"

    for row in tree.get_children():
        tree.delete(row)

    total = 0
    lrc_fail = 0
    hyp_fail = 0

    for speeds in enumerate_speed_sets(
        n,
        last_equals_2n,
    ):
        total += 1
        result = analyze(speeds)

        if result["cx_lrc"]:
            lrc_fail += 1
            verdict = "COUNTEREXAMPLE to LRC"
            tag = "cx_lrc"
        elif result["cx_hyp"]:
            hyp_fail += 1
            verdict = "lonely, but no valid speed-1 intersection"
            tag = "cx_hyp"
        else:
            verdict = "first valid speed-1 intersection found"
            tag = "ok"

        tree.insert(
            "",
            "end",
            values=(
                " ".join(
                    map(
                        str,
                        result["speeds"],
                    )
                ),
                str(result["gap"]),
                "yes" if result["has_good"] else "no",
                (
                    str(result["good_t"])
                    if result["good_t"] is not None
                    else ""
                ),
                (
                    str(result["good_h"])
                    if result["good_h"] is not None
                    else ""
                ),
                "yes" if result["has_edge1"] else "no",
                (
                    str(result["edge1_t"])
                    if result["edge1_t"] is not None
                    else ""
                ),
                (
                    str(result["edge1_h1"])
                    if result["edge1_h1"] is not None
                    else ""
                ),
                verdict,
            ),
            tags=(tag,),
        )

    mode_text = (
        "v_n = 2n"
        if last_equals_2n
        else "v_n ≤ 2n"
    )

    if hyp_fail == 0 and lrc_fail == 0:
        conclusion = (
            "HYPOTHESIS HOLDS: every case has a valid "
            "intersection involving speed 1."
        )
    elif lrc_fail > 0:
        conclusion = (
            f"{lrc_fail} LRC counterexample(s) found."
        )
    else:
        conclusion = (
            f"HYPOTHESIS FAILS in {hyp_fail} case(s)."
        )

    summary.config(
        text=(
            f"n = {n}   mode: {mode_text}   "
            f"speeds 1 = v₁ < … < vₙ   |   "
            f"cases: {total}   |   {conclusion}"
        )
    )


def clear_all():
    for row in tree.get_children():
        tree.delete(row)

    summary.config(text="")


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

root.mainloop()