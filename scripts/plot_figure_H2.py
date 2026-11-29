"""Render Fig. H2 from the trial and timing records as PDF, SVG, and 600 dpi PNG."""

import argparse
from itertools import combinations
import json
from pathlib import Path
from statistics import median

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.colors import to_hex
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
OUTPUT = HERE if HERE.name == "figures" else HERE.parent / "outputs/figures"
DPI = 600
BLACK = "#000000"
NAVY = "#3C5488"
SLATE = "#8491B4"
TEAL = "#2A9D8F"
SKY = "#4DBBD5"
CORAL = "#E64B35"
MINT = "#E6F5F0"
GREEN = "#1B8A6B"
BLUSH = "#FDECE8"
RED = "#DC4B3E"

STAGES = ("round1", "no_feedback", "with_feedback")
MARKERS = ("o", "s", "^", "D", "P")
SCENARIOS = {
    "P01": "Baseline\ncalibration",
    "P02": "Multi-panel\nerror bars",
    "P03": "Asymmetric\nintervals",
    "P04": "Missing\ninstrument",
    "P05": "Bias &\nunits",
    "P06": "Old-figure\nprovenance",
    "P07": "Repeated\ninvocation",
    "P08": "New-figure\nprovenance",
}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def evidence():
    if HERE.name == "figures":
        formal = HERE.parents[1] / "formal"
        return (
            load(formal / "trials/table_H1_data.json"),
            load(formal / "stage_b_full_evaluator_preflight/p04_fixed_replay/public/result.json"),
            load(formal / "updates/table_H2_data.json"),
        )
    repo = HERE.parent
    tables = repo / "outputs/tables"
    return (
        load(tables / "table_H1_data.json"),
        load(repo / "provenance/public_rounds_T01_T05.json")["baseline"],
        load(tables / "table_H2_summary.json"),
    )


def heading(fig, y, letter, title):
    fig.text(.027, y, letter, fontsize=11.5, weight="bold", va="center")
    fig.text(.063, y, title, fontsize=11.5, weight="bold", va="center")


def frame(ax):
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color(BLACK)
        spine.set_linewidth(.8)
        spine.set_zorder(10)
    ax.tick_params(length=3, width=.8, colors=BLACK, pad=4)


def legend(ax, handles, labels, ncols, *, handlelength=1.1, columnspacing=.9):
    ax.legend(handles, labels, ncols=ncols, loc="lower left", bbox_to_anchor=(0, 1.033),
              frameon=False, handlelength=handlelength, columnspacing=columnspacing,
              handletextpad=.4, borderaxespad=0, borderpad=0)


def acceptance(fig, ax, trials, baseline):
    assert set(SCENARIOS) == baseline["scenarios"].keys()
    assert baseline["candidate_id"] == trials["baseline"]["package_sha256"]
    assert baseline["public_passed"] == trials["baseline"]["public_passed"]
    rows = [("Source baseline", {key: item["passed"] for key, item in baseline["scenarios"].items()},
             baseline["public_passed"])]
    for name, trial in sorted(trials["trials"].items()):
        endpoint = trial["with_feedback"]
        rows.append((name, endpoint["rounds"][-1]["public_scenarios"], endpoint["public_passed"]))

    for row, (_, verdicts, passed) in enumerate(rows):
        assert set(verdicts) == SCENARIOS.keys()
        assert sum(verdicts.values()) == passed
        for col, scenario in enumerate(SCENARIOS):
            yes = verdicts[scenario]
            ax.add_patch(Rectangle((col - .45, row - .41), .90, .82,
                                   facecolor=MINT if yes else BLUSH, linewidth=0))
            ax.text(col, row, "✓" if yes else "×", color=GREEN if yes else RED,
                    fontfamily="DejaVu Sans", weight="bold", fontsize=9.5,
                    ha="center", va="center")
        ax.text(len(SCENARIOS), row, f"{passed}/{len(SCENARIOS)}", ha="center", va="center")

    labels = [*SCENARIOS.values(), "Passes"]
    ax.set(xlim=(-.5, len(SCENARIOS) + .5), ylim=(len(rows) - .5, -.5))
    ax.set_xticks(range(len(labels)), labels, fontsize=7.2, linespacing=1.15)
    ax.set_yticks(range(len(rows)), [row[0] for row in rows])
    ax.xaxis.tick_top()
    frame(ax)
    ax.tick_params(length=0)
    ax.axhline(.5, color=SLATE, lw=.6, dashes=(2, 2))

    t02 = trials["trials"]["T02"]
    scores = [t02["round1"]["public_passed"],
              *(row["public_passed"] for row in t02["with_feedback"]["rounds"])]
    trajectory = " → ".join(f"{score}/{len(SCENARIOS)}" for score in scores)
    fig.text(.148, .746, f"T02   {trajectory}", va="center")


def evolution(ax, cost, trials):
    items = sorted(trials["trials"].items())
    trial_handles = []
    for i, ((name, trial), marker) in enumerate(zip(items, MARKERS, strict=True)):
        x = [position + (i - 2) * .077 for position in range(len(STAGES))]
        scores = [trial[stage]["public_passed"] for stage in STAGES]
        stopped = trial["round1"]["status"] == "no_compliant_submission"
        ax.plot(x, scores, color=SLATE, lw=.8, linestyle="--" if stopped else "-", zorder=2)
        ax.scatter(x, scores, c=[NAVY, SLATE, TEAL], marker=marker, s=22,
                   linewidths=.35, edgecolors="white", zorder=3)
        if stopped:
            ax.annotate("*", (x[0], scores[0]), xytext=(8, 1), textcoords="offset points",
                        fontsize=9)
        trial_handles.append(Line2D([], [], marker=marker, linestyle="none", color=BLACK,
                                    markersize=4.3))

        no_feedback, guided = [trial[stage]["output_tokens"] for stage in STAGES[1:]]
        cost.barh(i - .16, no_feedback / 1000, height=.27, color=SLATE)
        cost.barh(i + .16, guided / 1000, height=.27, color=TEAL)
        cost.text(max(no_feedback, guided) / 1000 + .9, i, f"{guided / no_feedback:.1f}×",
                  va="center")

    ax.set(xlim=(-.31, 2.31), ylim=(-.55, 8.72), ylabel="Public passes")
    ax.set_xticks(range(3), ["Round 1", "No feedback", "Feedback-guided"])
    ax.set_yticks(range(0, 9, 2))
    frame(ax)
    legend(ax, trial_handles, [name for name, _ in items], len(items))

    cost.set(xlim=(0, 56), ylim=(len(items) - .5, -.5),
             xlabel="Follow-up output tokens (thousands)")
    cost.set_xticks(range(0, 51, 10))
    cost.set_yticks(range(len(items)), [name for name, _ in items])
    frame(cost)
    legend(cost, [Rectangle((0, 0), 1, 1, color=color) for color in (SLATE, TEAL)],
           ["No feedback", "Feedback-guided"], 2)


def activation(ax, metrics, timings):
    ab, rollback = timings["ab"], timings["rollback"]
    pairs = timings["figure_H2c"]["pairs"]
    ready = [ab["paths"][path]["readiness_ms_complete_pairs"]["median"] for path in ("A", "B")]
    verified = [ab["paths"][path]["ui_first_correct_figure_ms_complete_pairs"]["median"]
                for path in ("A", "B")]
    fault_times = [attempt["baseline_ready_ms"] / 1000 for attempt in rollback["attempts"]]
    for i, pair in enumerate(pairs):
        offset = (i - (len(pairs) - 1) / 2) * .025
        values = [pair[path]["readiness_ms"] / 1000 for path in ("A", "B")]
        ax.plot([offset, 1 + offset], values, color=SLATE, lw=.6, alpha=.55, zorder=1)
        ax.scatter([offset, 1 + offset], values, c=[SKY, NAVY], s=12, linewidths=0, zorder=3)
    assert len(pairs) == ab["complete_pairs"]
    assert len(fault_times) == rollback["successes"]
    ax.scatter([2 + (i - (len(fault_times) - 1) / 2) * .05
                for i in range(len(fault_times))], fault_times, c=CORAL, s=12, linewidths=0)
    ready = [ms / 1000 for ms in ready] + [median(fault_times)]
    verified = [ms / 1000 for ms in verified] + [rollback["recovery_ms"]["median"] / 1000]
    ax.scatter(range(3), ready, marker="D", s=23, facecolor="white", edgecolor=BLACK,
               linewidth=.8, zorder=4)

    labels = ["In-session\nactivation", "Cold\nrestart", "Fault\nrollback"]
    ax.set(xlim=(-.38, 2.38), ylim=(-1.6, 35.4), ylabel="Version readiness (s)")
    ax.set_xticks(range(3), labels)
    ax.set_yticks([0, 10, 20, 30])
    frame(ax)
    legend(ax, [Line2D([], [], color=SLATE, lw=1),
                Line2D([], [], color=BLACK, marker="D", markerfacecolor="white",
                       linestyle="none", markersize=4.2)],
           ["Paired runs", "Median"], 2, columnspacing=1.2)

    metrics.set(xlim=(0, 1), ylim=(0, 4))
    metrics.set_xticks([])
    metrics.set_yticks([])
    frame(metrics)
    x_ready, x_plot = .61, .83
    metrics.text(.07, 3.49, "Path", va="center", weight="bold")
    metrics.text(x_ready, 3.49, "Ready", ha="center", va="center", weight="bold")
    metrics.text(x_plot, 3.49, "Verified plot", ha="center", va="center", weight="bold")
    metrics.axhline(3, color=SLATE, lw=.6, dashes=(2, 2))
    for i, (label, color) in enumerate(zip(labels, (SKY, NAVY, CORAL), strict=True)):
        y = 2.5 - i
        metrics.add_patch(Rectangle((.066, y - .09), .040, .18, facecolor=color, linewidth=0))
        metrics.text(.132, y, label.replace("\n", " "), va="center")
        metrics.text(x_ready, y, f"{ready[i]:.2f} s", ha="center", va="center")
        metrics.text(x_plot, y, f"{verified[i]:.2f} s", ha="center", va="center")


def save(fig, out):
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    bounds = fig.bbox.padded(-2)
    text_boxes = []
    for label in fig.findobj(plt.Text):
        if not label.get_visible() or not label.get_text().strip():
            continue
        word = label.get_text()
        expected = {"✓": GREEN, "×": RED}.get(word, BLACK)
        assert to_hex(label.get_color()).lower() == expected.lower(), word
        box = label.get_window_extent(renderer)
        assert bounds.contains(*box.min) and bounds.contains(*box.max), f"Clipping: {word!r}"
        text_boxes.append((word, box))
    for (left, a), (right, b) in combinations(text_boxes, 2):
        assert not a.overlaps(b), f"Overlapping labels: {left!r}, {right!r}"
    for ax in fig.axes:
        assert all(spine.get_visible() and spine.get_linewidth() == .8
                   and to_hex(spine.get_edgecolor()) == BLACK for spine in ax.spines.values())

    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / "figure_H2.pdf", metadata={"CreationDate": None, "ModDate": None})
    svg = out / "figure_H2.svg"
    fig.savefig(svg, metadata={"Date": None})
    svg.write_text(
        "\n".join(line.rstrip() for line in svg.read_text(encoding="utf-8").splitlines()) + "\n",
        encoding="utf-8",
    )
    png = out / "figure_H2.png"
    fig.savefig(png, dpi=DPI)
    with Image.open(png) as raster:
        assert all(abs(dpi - DPI) < .1 for dpi in raster.info["dpi"])
        rgb = raster.convert("RGB")
        body = ImageChops.difference(rgb, Image.new("RGB", raster.size, "white")).getbbox()
        assert body and body[0] > 0 and body[1] > 0
        assert body[2] < raster.width and body[3] < raster.height
        print(f"{raster.width} × {raster.height} px at {DPI} dpi")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT)
    args = parser.parse_args()
    plt.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
        "font.size": 8, "text.color": BLACK, "axes.labelcolor": BLACK,
        "xtick.color": BLACK, "ytick.color": BLACK, "axes.edgecolor": BLACK,
        "pdf.fonttype": 42, "svg.fonttype": "path", "svg.hashsalt": "sciforge-appendix-H2",
    })
    trials, baseline, timings = evidence()
    fig = plt.figure(figsize=(7.2, 7.3), facecolor="white")
    heading(fig, .980, "a", "Public acceptance")
    acceptance(fig, fig.add_axes([.148, .772, .820, .142]), trials, baseline)
    heading(fig, .694, "b", "Evolution score and cost")
    evolution(fig.add_axes([.093, .400, .388, .227]),
              fig.add_axes([.571, .400, .397, .227]), trials)
    heading(fig, .302, "c", "Activation and rollback")
    activation(fig.add_axes([.093, .066, .388, .184]),
               fig.add_axes([.540, .066, .428, .184]), timings)
    save(fig, args.output_dir)
    plt.close(fig)


if __name__ == "__main__":
    main()
