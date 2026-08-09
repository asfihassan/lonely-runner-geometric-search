import tkinter as tk
from fractions import Fraction

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import (
    FigureCanvasTkAgg,
    NavigationToolbar2Tk
)
from matplotlib.lines import Line2D

colors = [
    "#1f77b4",
    "#d62728",
    "#2ca02c",
    "#9467bd",
    "#ff7f0e",
    "#17becf",
    "#e377c2",
    "#8c564b",
    "#bcbd22",
    "#7f7f7f",
    "#003f5c",
    "#ffa600",
    "#665191",
    "#00a878",
    "#c1121f",
    "#4361ee",
    "#f72585",
    "#4d908e",
    "#f9844a",
    "#577590"
]

line_length = 1
maximum_distance = line_length / 2
tolerance = 1e-9

root = tk.Tk()
root.title("Lonely Runner Conjecture")
root.state("zoomed")

top = tk.Frame(root)
top.pack(fill="x")

tk.Label(top, text="n").pack(side="left")

n_entry = tk.Entry(top, width=6)
n_entry.pack(side="left", padx=5)

tk.Label(top, text="values").pack(side="left")

values_entry = tk.Entry(top, width=40)
values_entry.pack(side="left", padx=5)

coordinates_label = tk.Label(
    root,
    text="Valid intersection coordinates: N/A",
    anchor="w",
    justify="left",
    wraplength=1600
)
coordinates_label.pack(fill="x", padx=10, pady=4)

graph_frame = tk.Frame(root)
graph_frame.pack(fill="both", expand=True)

fig = Figure()

fig.subplots_adjust(
    top=0.80,
    right=0.96,
    left=0.08,
    bottom=0.10
)

ax = fig.add_subplot(111)

canvas = FigureCanvasTkAgg(fig, graph_frame)
canvas.get_tk_widget().pack(
    side="top",
    fill="both",
    expand=True
)

toolbar_frame = tk.Frame(graph_frame)
toolbar_frame.pack(side="bottom", fill="x")

toolbar = NavigationToolbar2Tk(
    canvas,
    toolbar_frame,
    pack_toolbar=False
)
toolbar.update()
toolbar.pack(side="left", fill="x")


def find_intersection(segment1, segment2):
    x1, y1, x2, y2 = segment1
    x3, y3, x4, y4 = segment2

    denominator = (
        (x1 - x2) * (y3 - y4)
        - (y1 - y2) * (x3 - x4)
    )

    if abs(denominator) < tolerance:
        return None

    t = (
        (x1 - x3) * (y3 - y4)
        - (y1 - y3) * (x3 - x4)
    ) / denominator

    u = -(
        (x1 - x2) * (y1 - y3)
        - (y1 - y2) * (x1 - x3)
    ) / denominator

    if (
        -tolerance <= t <= 1 + tolerance
        and -tolerance <= u <= 1 + tolerance
    ):
        intersection_x = x1 + t * (x2 - x1)
        intersection_y = y1 + t * (y2 - y1)

        return intersection_x, intersection_y

    return None


def runner_distance_at_time(speed, time):
    position = speed * time
    fractional_part = position % 1

    return min(
        fractional_part,
        1 - fractional_part
    )


def vertical_path_is_clear(
    intersection_x,
    intersection_y,
    values
):
    for speed in values:
        runner_height = runner_distance_at_time(
            speed,
            intersection_x
        )

        if runner_height < intersection_y - tolerance:
            return False

    return True


def create_fraction_text(value):
    fraction_estimate = Fraction(
        value
    ).limit_denominator(1000)

    return (
        f"{fraction_estimate.numerator}"
        f"/{fraction_estimate.denominator}"
    )


def add_legend(
    loneliness_text,
    greatest_loneliness_text,
    speed_handles=None
):
    loneliness_legend_line = Line2D(
        [0],
        [0],
        color="magenta",
        linestyle="--",
        linewidth=2,
        label=loneliness_text
    )

    greatest_legend_line = Line2D(
        [0],
        [0],
        color="darkorange",
        linestyle=":",
        linewidth=2.5,
        label=greatest_loneliness_text
    )

    handles = []

    if speed_handles:
        handles.extend(speed_handles)

    handles.extend(
        [
            loneliness_legend_line,
            greatest_legend_line
        ]
    )

    number_of_columns = 2

    if speed_handles and len(speed_handles) >= 8:
        number_of_columns = 3

    ax.legend(
        handles=handles,
        loc="lower right",
        bbox_to_anchor=(1.0, 1.02),
        borderaxespad=0,
        frameon=True,
        fancybox=True,
        framealpha=1,
        fontsize=9,
        ncol=number_of_columns
    )


def display_coordinates(valid_intersection_points):
    if not valid_intersection_points:
        coordinates_label.config(
            text="Valid intersection coordinates: N/A"
        )
        return

    sorted_points = sorted(
        valid_intersection_points,
        key=lambda point: (point[0], point[1])
    )

    coordinate_text = ", ".join(
        (
            f"({point[0]:.4f}, {point[1]:.4f})"
            f" = ({create_fraction_text(point[0])}, "
            f"{create_fraction_text(point[1])})"
        )
        for point in sorted_points
    )

    coordinates_label.config(
        text=(
            "Valid intersection coordinates: "
            + coordinate_text
        )
    )


def zoom_in():
    x_left, x_right = ax.get_xlim()
    y_bottom, y_top = ax.get_ylim()

    x_center = (x_left + x_right) / 2
    y_center = (y_bottom + y_top) / 2

    x_half_width = (x_right - x_left) * 0.4
    y_half_height = (y_top - y_bottom) * 0.4

    ax.set_xlim(
        x_center - x_half_width,
        x_center + x_half_width
    )

    ax.set_ylim(
        y_center - y_half_height,
        y_center + y_half_height
    )

    canvas.draw_idle()


def zoom_out():
    x_left, x_right = ax.get_xlim()
    y_bottom, y_top = ax.get_ylim()

    x_center = (x_left + x_right) / 2
    y_center = (y_bottom + y_top) / 2

    x_half_width = (x_right - x_left) * 0.625
    y_half_height = (y_top - y_bottom) * 0.625

    new_x_left = max(
        0,
        x_center - x_half_width
    )

    new_x_right = min(
        line_length,
        x_center + x_half_width
    )

    new_y_bottom = max(
        0,
        y_center - y_half_height
    )

    new_y_top = min(
        maximum_distance + 0.05,
        y_center + y_half_height
    )

    ax.set_xlim(
        new_x_left,
        new_x_right
    )

    ax.set_ylim(
        new_y_bottom,
        new_y_top
    )

    canvas.draw_idle()


def reset_zoom():
    ax.set_xlim(0, line_length)
    ax.set_ylim(0, maximum_distance + 0.05)
    canvas.draw_idle()


def mouse_scroll(event):
    if event.inaxes != ax:
        return

    x_left, x_right = ax.get_xlim()
    y_bottom, y_top = ax.get_ylim()

    x_position = event.xdata
    y_position = event.ydata

    if x_position is None or y_position is None:
        return

    if event.button == "up":
        scale_factor = 0.8
    elif event.button == "down":
        scale_factor = 1.25
    else:
        return

    new_width = (
        x_right - x_left
    ) * scale_factor

    new_height = (
        y_top - y_bottom
    ) * scale_factor

    relative_x = (
        x_position - x_left
    ) / (
        x_right - x_left
    )

    relative_y = (
        y_position - y_bottom
    ) / (
        y_top - y_bottom
    )

    new_x_left = (
        x_position
        - new_width * relative_x
    )

    new_x_right = (
        x_position
        + new_width * (1 - relative_x)
    )

    new_y_bottom = (
        y_position
        - new_height * relative_y
    )

    new_y_top = (
        y_position
        + new_height * (1 - relative_y)
    )

    if scale_factor > 1:
        new_x_left = max(
            0,
            new_x_left
        )

        new_x_right = min(
            line_length,
            new_x_right
        )

        new_y_bottom = max(
            0,
            new_y_bottom
        )

        new_y_top = min(
            maximum_distance + 0.05,
            new_y_top
        )

    ax.set_xlim(
        new_x_left,
        new_x_right
    )

    ax.set_ylim(
        new_y_bottom,
        new_y_top
    )

    canvas.draw_idle()


def draw():
    try:
        n = int(n_entry.get())

        values = list(
            map(
                int,
                values_entry.get().split()
            )
        )
    except ValueError:
        return

    if n <= 0:
        return

    if len(values) != n:
        return

    if any(speed <= 0 for speed in values):
        return

    ax.clear()

    segments = []
    speed_handles = []

    for runner_index, speed in enumerate(values):
        color = colors[
            runner_index % len(colors)
        ]

        speed_handles.append(
            Line2D(
                [0],
                [0],
                color=color,
                linewidth=2,
                label=(
                    f"Runner {runner_index + 1}: "
                    f"speed {speed}"
                )
            )
        )

        triangle_base = line_length / speed

        for triangle_index in range(speed):
            base_left_x = (
                triangle_index * triangle_base
            )

            base_right_x = (
                triangle_index + 1
            ) * triangle_base

            top_vertex_x = (
                base_left_x + base_right_x
            ) / 2

            rising_segment = (
                base_left_x,
                0,
                top_vertex_x,
                maximum_distance
            )

            falling_segment = (
                top_vertex_x,
                maximum_distance,
                base_right_x,
                0
            )

            segments.append(
                (
                    rising_segment,
                    runner_index
                )
            )

            segments.append(
                (
                    falling_segment,
                    runner_index
                )
            )

            ax.plot(
                [
                    base_left_x,
                    top_vertex_x,
                    base_right_x
                ],
                [
                    0,
                    maximum_distance,
                    0
                ],
                color=color,
                linewidth=1.6
            )

    loneliness = 1 / (n + 1)
    loneliness_fraction = f"1/{n + 1}"

    valid_intersection_points = set()

    for first_index in range(len(segments)):
        segment1, runner1 = segments[first_index]

        for second_index in range(
            first_index + 1,
            len(segments)
        ):
            segment2, runner2 = segments[second_index]

            if runner1 == runner2:
                continue

            point = find_intersection(
                segment1,
                segment2
            )

            if point is None:
                continue

            intersection_x, intersection_y = point

            if intersection_y < loneliness - tolerance:
                continue

            if not vertical_path_is_clear(
                intersection_x,
                intersection_y,
                values
            ):
                continue

            rounded_point = (
                round(intersection_x, 8),
                round(intersection_y, 8)
            )

            valid_intersection_points.add(
                rounded_point
            )

    display_coordinates(
        valid_intersection_points
    )

    greatest_loneliness_text = (
        "Greatest loneliness value: N/A"
    )

    if valid_intersection_points:
        intersection_x_values = [
            point[0]
            for point in valid_intersection_points
        ]

        intersection_y_values = [
            point[1]
            for point in valid_intersection_points
        ]

        ax.scatter(
            intersection_x_values,
            intersection_y_values,
            color="black",
            s=30,
            zorder=5
        )

        for point in sorted(valid_intersection_points):
            ax.annotate(
                f"({point[0]:.3f}, {point[1]:.3f})",
                xy=point,
                xytext=(6, 7),
                textcoords="offset points",
                fontsize=8,
                zorder=6
            )

        greatest_loneliness_value = max(
            point[1]
            for point in valid_intersection_points
        )

        fraction_text = create_fraction_text(
            greatest_loneliness_value
        )

        if abs(
            greatest_loneliness_value - loneliness
        ) <= tolerance:
            greatest_loneliness_text = (
                "Greatest loneliness value: "
                f"1/(n+1) = {loneliness_fraction} "
                f"≈ {loneliness:.4f}"
            )

        elif greatest_loneliness_value > (
            loneliness + tolerance
        ):
            ax.axhline(
                y=greatest_loneliness_value,
                color="darkorange",
                linestyle=":",
                linewidth=2.5,
                zorder=4
            )

            greatest_loneliness_text = (
                "Greatest loneliness value: "
                f"≈ {greatest_loneliness_value:.4f} "
                f"or {fraction_text}"
            )

    ax.plot(
        [0, line_length],
        [0, 0],
        color="black",
        linewidth=2
    )

    ax.plot(
        [0, line_length],
        [maximum_distance, maximum_distance],
        color="black",
        linewidth=2
    )

    ax.axhline(
        y=loneliness,
        color="magenta",
        linestyle="--",
        linewidth=2
    )

    loneliness_text = (
        "Lonely Runner bound: "
        f"1/(n+1) = {loneliness_fraction} "
        f"≈ {loneliness:.4f}"
    )

    add_legend(
        loneliness_text,
        greatest_loneliness_text,
        speed_handles
    )

    ax.set_xlim(0, line_length)
    ax.set_ylim(0, maximum_distance + 0.05)
    ax.set_aspect("equal", adjustable="box")

    ax.set_xlabel("Time")
    ax.set_ylabel("Distance to the nearest integer")

    toolbar.update()
    canvas.draw()


def reset():
    n_entry.delete(0, tk.END)
    values_entry.delete(0, tk.END)

    coordinates_label.config(
        text="Valid intersection coordinates: N/A"
    )

    ax.clear()

    add_legend(
        "Lonely Runner bound: N/A",
        "Greatest loneliness value: N/A"
    )

    ax.set_xlim(0, line_length)
    ax.set_ylim(0, maximum_distance + 0.05)
    ax.set_aspect("equal", adjustable="box")

    ax.set_xlabel("Time")
    ax.set_ylabel("Distance to the nearest integer")

    toolbar.update()
    canvas.draw()


tk.Button(
    top,
    text="Draw",
    command=draw
).pack(side="left", padx=5)

tk.Button(
    top,
    text="Reset",
    command=reset
).pack(side="left", padx=5)

tk.Button(
    top,
    text="Zoom In",
    command=zoom_in
).pack(side="left", padx=5)

tk.Button(
    top,
    text="Zoom Out",
    command=zoom_out
).pack(side="left", padx=5)

tk.Button(
    top,
    text="Reset Zoom",
    command=reset_zoom
).pack(side="left", padx=5)

canvas.mpl_connect(
    "scroll_event",
    mouse_scroll
)

reset()

root.mainloop()