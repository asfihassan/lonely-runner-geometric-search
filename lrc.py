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

    lonely_t = first_lonely_time(speeds, gap)
    has_good = lonely_t is not None

    intersections = valid_intersections(speeds, gap)
    first_intersection = intersections[0] if intersections else None

    poi_t = (
        first_intersection[0]
        if first_intersection is not None
        else None
    )

    poi_h = (
        first_intersection[1]
        if first_intersection is not None
        else None
    )

    poi_runner1 = (
        first_intersection[2]
        if first_intersection is not None
        else None
    )

    poi_runner2 = (
        first_intersection[3]
        if first_intersection is not None
        else None
    )

    return {
        "speeds": speeds,
        "gap": gap,
        "has_good": has_good,
        "lonely_t": lonely_t,
        "has_poi": first_intersection is not None,
        "poi_t": poi_t,
        "poi_h": poi_h,
        "poi_runner1": poi_runner1,
        "poi_runner2": poi_runner2,
        "cx_lrc": not has_good,
    }


def enumerate_speed_sets(n):
    upper = 2 * n

    for combo in itertools.combinations(
        range(2, upper + 1),
        n - 1,
    ):
        yield (1,) + combo


root = tk.Tk()
root.title("Lonely Runner — Exhaustive LRC Search")
root.state("zoomed")

top = tk.Frame(root)
top.pack(fill="x", padx=10, pady=8)

tk.Label(
    top,
    text="n (runners)",
).pack(side="left")

n_entry = tk.Entry(
    top,
    width=6,
)
n_entry.pack(
    side="left",
    padx=5,
)
n_entry.insert(0, "4")

tk.Label(
    top,
    text="   v₁ = 1,  vₙ ≤ 2n",
    font=("TkDefaultFont", 10, "bold"),
).pack(side="left", padx=10)

summary = tk.Label(
    root,
    text="",
    anchor="w",
    justify="left",
    font=("TkDefaultFont", 10, "bold"),
)
summary.pack(
    fill="x",
    padx=10,
    pady=4,
)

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
    "lrc",
    "lonely_t",
    "valid_poi",
    "poi_t",
    "poi_h",
    "poi_runners",
    "verdict",
)

headings = {
    "speeds": "Speeds",
    "gap": "1/(n+1)",
    "lrc": "Conjecture holds?",
    "lonely_t": "First lonely time",
    "valid_poi": "Valid POI?",
    "poi_t": "First valid POI t",
    "poi_h": "POI height",
    "poi_runners": "POI runners",
    "verdict": "Verdict",
}

widths = {
    "speeds": 220,
    "gap": 90,
    "lrc": 140,
    "lonely_t": 150,
    "valid_poi": 110,
    "poi_t": 150,
    "poi_h": 130,
    "poi_runners": 150,
    "verdict": 230,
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

table_frame.rowconfigure(
    0,
    weight=1,
)

table_frame.columnconfigure(
    0,
    weight=1,
)

tree.tag_configure(
    "cx_lrc",
    background="#ff9a9a",
)

tree.tag_configure(
    "no_poi",
    background="#fff2cc",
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

    for row in tree.get_children():
        tree.delete(row)

    total = 0
    lrc_fail = 0
    no_poi = 0

    for speeds in enumerate_speed_sets(n):
        total += 1

        result = analyze(speeds)

        if result["cx_lrc"]:
            lrc_fail += 1
            verdict = "COUNTEREXAMPLE to LRC"
            tag = "cx_lrc"
        elif not result["has_poi"]:
            no_poi += 1
            verdict = "LRC holds, but no valid POI"
            tag = "no_poi"
        else:
            verdict = "LRC holds with valid POI"
            tag = "ok"

        if result["has_poi"]:
            r1 = result["poi_runner1"] + 1
            r2 = result["poi_runner2"] + 1

            v1 = speeds[result["poi_runner1"]]
            v2 = speeds[result["poi_runner2"]]

            poi_runners = (
                f"R{r1} (v={v1}), R{r2} (v={v2})"
            )
        else:
            poi_runners = ""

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
                    str(result["lonely_t"])
                    if result["lonely_t"] is not None
                    else ""
                ),
                "yes" if result["has_poi"] else "no",
                (
                    str(result["poi_t"])
                    if result["poi_t"] is not None
                    else ""
                ),
                (
                    str(result["poi_h"])
                    if result["poi_h"] is not None
                    else ""
                ),
                poi_runners,
                verdict,
            ),
            tags=(tag,),
        )

    if lrc_fail == 0:
        conclusion = (
            "LRC HOLDS for every tested speed set."
        )
    else:
        conclusion = (
            f"{lrc_fail} LRC counterexample(s) found."
        )

    summary.config(
        text=(
            f"n = {n}   |   "
            f"v₁ = 1, vₙ ≤ {2 * n}   |   "
            f"cases: {total}   |   "
            f"valid-POI missing: {no_poi}   |   "
            f"{conclusion}"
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