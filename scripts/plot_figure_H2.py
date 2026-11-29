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
from matplotlib.ticker import NullLocator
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
BLUSH = "#FDECE8"
GRAY = "#888888"

STAGES = ("round1", "no_feedback", "with_feedback")
STAGE_LABELS = ("Round 1", "No feedback", "Feedback-guided")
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
        spine.set_linewidth(1)
        spine.set_zorder(10)
    ax.tick_params(direction="in", top=True, right=True, length=3.8, width=.9,
                   colors=BLACK, pad=4)
    ax.set_axisbelow(True)


def legend(ax, handles, labels, *, loc, ncols=1, bbox_to_anchor=None):
    ax.legend(handles, labels, ncols=ncols, loc=loc, bbox_to_anchor=bbox_to_anchor,
              frameon=False, fontsize=7.5,
              handlelength=1.5, columnspacing=1, handletextpad=.5, borderaxespad=.85,
              borderpad=0, labelspacing=.55)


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
            ax.text(col, row, "✓" if yes else "×", fontfamily="DejaVu Sans",
                    weight="bold", fontsize=9.5,
                    ha="center", va="center")
        ax.text(len(SCENARIOS), row, f"{passed}/{len(SCENARIOS)}", ha="center", va="center")

    labels = [*SCENARIOS.values(), "Passes"]
    ax.set(xlim=(-.5, len(SCENARIOS) + .5), ylim=(len(rows) - .32, -.68))
    ax.set_xticks(range(len(labels)), labels, fontsize=7.2, linespacing=1.15)
    ax.set_yticks(range(len(rows)), [row[0] for row in rows])
    frame(ax)
    ax.tick_params(axis="x", labeltop=True, labelbottom=False)
    ax.axhline(.5, color=SLATE, lw=.6, dashes=(2, 2))

    t02 = trials["trials"]["T02"]
    scores = [t02["round1"]["public_passed"],
              *(row["public_passed"] for row in t02["with_feedback"]["rounds"])]
    trajectory = " → ".join(f"{score}/{len(SCENARIOS)}" for score in scores)
    fig.text(.157, .778, f"T02   {trajectory}", va="center")


def evolution(ax, cost, trials):
    items = sorted(trials["trials"].items())
    positions = [[], [], []]
    for i, (_, trial) in enumerate(items):
        scores = [trial[stage]["public_passed"] for stage in STAGES]
        x = [i] * len(STAGES)
        for score in set(scores):
            tied = [j for j, value in enumerate(scores) if value == score]
            for offset, j in enumerate(tied):
                x[j] += (offset - (len(tied) - 1) / 2) * .18
        for series, point in zip(positions, zip(x, scores, strict=True), strict=True):
            series.append(point)
        ax.plot(x[1:], scores[1:], color=SLATE, lw=.8, zorder=2)
        if trial["round1"]["status"] == "no_compliant_submission":
            ax.annotate("*", (x[0], scores[0]), xytext=(7, 0), textcoords="offset points",
                        fontsize=9, va="center")

        no_feedback, guided = [trial[stage]["output_tokens"] for stage in STAGES[1:]]
        cost.barh(i - .16, no_feedback / 1000, height=.27, color=SLATE)
        cost.barh(i + .16, guided / 1000, height=.27, color=TEAL)
        cost.text(max(no_feedback, guided) / 1000 + .9, i, f"{guided / no_feedback:.1f}×",
                  va="center")

    round1, unguided, guided = (tuple(zip(*series, strict=True)) for series in positions)
    handles = [
        ax.scatter(*round1, marker="o", s=46, facecolor="white", edgecolor="#555555",
                   lw=1.2, zorder=3),
        ax.scatter(*unguided, marker="o", s=52, color=SLATE, linewidths=0, zorder=3),
        ax.scatter(*guided, marker="o", s=52, color=TEAL, linewidths=0, zorder=3),
    ]
    ax.set(xlim=(-.46, len(items) - .54), ylim=(-.6, 8.8), ylabel="Public passes")
    ax.set_xticks(range(len(items)), [name for name, _ in items])
    ax.set_yticks(range(0, 9, 2))
    frame(ax)
    ax.grid(axis="y", alpha=.2, color=GRAY, lw=.6)
    ax.axhline(trials["baseline"]["public_passed"], linestyle="--", color=GRAY, lw=1)
    ax.annotate(f'Baseline ({trials["baseline"]["public_passed"]})',
                (.97, trials["baseline"]["public_passed"]), xycoords=("axes fraction", "data"),
                xytext=(0, 3), textcoords="offset points", ha="right", va="bottom", fontsize=7.5)
    legend(ax, handles, STAGE_LABELS, loc="lower right", bbox_to_anchor=(1, .06))

    cost.set(xlim=(0, 56), ylim=(len(items) - .5, -1.36),
             xlabel="Follow-up output tokens (thousands)")
    cost.set_xticks(range(0, 51, 10))
    cost.set_yticks(range(len(items)), [name for name, _ in items])
    frame(cost)
    cost.grid(axis="x", alpha=.2, color=GRAY, lw=.6)
    legend(cost, [Rectangle((0, 0), 1, 1, color=color) for color in (SLATE, TEAL)],
           STAGE_LABELS[1:], loc="upper right", ncols=2)


def activation(ax, metrics, timings):
    ab, rollback = timings["ab"], timings["rollback"]
    pairs = timings["figure_H2c"]["pairs"]
    ready = [ab["paths"][path]["readiness_ms_complete_pairs"]["median"] for path in ("A", "B")]
    verified = [ab["paths"][path]["ui_first_correct_figure_ms_complete_pairs"]["median"]
                for path in ("A", "B")]
    fault_times = [attempt["baseline_ready_ms"] / 1000 for attempt in rollback["attempts"]]
    assert len(pairs) == ab["complete_pairs"]
    assert len(fault_times) == rollback["successes"]

    for offset, pair in zip(jitter(len(pairs)), pairs, strict=True):
        values = [pair[path]["readiness_ms"] / 1000 for path in ("A", "B")]
        ax.plot([offset, 1 + offset], values, color=SLATE, lw=.6, alpha=.3, zorder=2)
        ax.scatter([offset, 1 + offset], values, c=[SKY, NAVY], s=8, linewidths=0, zorder=5)
    ax.scatter([2 + offset for offset in jitter(len(fault_times))], fault_times,
               c=CORAL, s=8, linewidths=0, zorder=5)
    ready = [ms / 1000 for ms in ready] + [median(fault_times)]
    verified = [ms / 1000 for ms in verified] + [rollback["recovery_ms"]["median"] / 1000]
    for i, value in enumerate(ready):
        ax.plot([i - .16, i + .16], [value, value], color=BLACK, lw=2.2,
                solid_capstyle="butt", zorder=4)
        label_offset = (-5, 10) if i == 0 else (0, 8)
        ax.annotate(f"{value:.2f} s", (i, value), xytext=label_offset, textcoords="offset points",
                    ha="center", va="bottom")
    paired_reduction = -median(pair["a_minus_b_readiness_ms"] for pair in pairs) / 1000
    ax.text(.92, 4.2, f"−{paired_reduction:.1f} s ({ready[1] / ready[0]:.0f}× faster)",
            ha="center", va="center", fontsize=7.5)

    labels = ["In-session\nactivation", "Cold\nrestart", "Fault\nrollback"]
    ax.set_yscale("log")
    ax.set(xlim=(-.38, 2.38), ylim=(.45, 65), ylabel="Version readiness (s)")
    ax.set_xticks(range(3), labels)
    ticks = [.5, 1, 2, 5, 10, 30, 50]
    ax.set_yticks(ticks, [f"{tick:g}" for tick in ticks])
    ax.yaxis.set_minor_locator(NullLocator())
    frame(ax)
    ax.grid(axis="y", alpha=.2, color=GRAY, lw=.6)
    legend(ax, [Line2D([], [], color=SLATE, lw=.6, alpha=.3),
                Line2D([], [], color=BLACK, lw=2.2, solid_capstyle="butt")],
           ["Paired runs", "Median"], loc="upper left")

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


def jitter(count):
    if count < 2:
        return [0] * count
    # Interleave the positions so run order does not map to left-to-right order.
    ranks = [*range(0, count, 2), *range(1, count, 2)]
    return [.08 * (2 * rank / (count - 1) - 1) for rank in ranks]


def save(fig, out):
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    bounds = fig.bbox.padded(-2)
    text_boxes = []
    for label in fig.findobj(plt.Text):
        if not label.get_visible() or not label.get_text().strip():
            continue
        word = label.get_text()
        assert to_hex(label.get_color()) == BLACK, word
        box = label.get_window_extent(renderer)
        assert bounds.contains(*box.min) and bounds.contains(*box.max), f"Clipping: {word!r}"
        text_boxes.append((word, box))
    for (left, a), (right, b) in combinations(text_boxes, 2):
        assert not a.overlaps(b), f"Overlapping labels: {left!r}, {right!r}"
    for ax in fig.axes:
        assert all(spine.get_visible() and spine.get_linewidth() == 1
                   and to_hex(spine.get_edgecolor()) == BLACK for spine in ax.spines.values())
        key = ax.get_legend()
        if key is not None:
            box = key.get_window_extent(renderer)
            interior = ax.bbox.padded(-2)
            assert interior.contains(*box.min) and interior.contains(*box.max), "Legend crosses frame"

    out.mkdir(parents=True, exist_ok=True)
    # Use identical physical bounds and 0.12-inch padding for all three backends.
    export_bounds = fig.bbox_inches.padded(.12)
    fig.savefig(out / "figure_H2.pdf", bbox_inches=export_bounds,
                metadata={"CreationDate": None, "ModDate": None})
    svg = out / "figure_H2.svg"
    fig.savefig(svg, bbox_inches=export_bounds, metadata={"Date": None})
    svg.write_text(
        "\n".join(line.rstrip() for line in svg.read_text(encoding="utf-8").splitlines()) + "\n",
        encoding="utf-8",
    )
    png = out / "figure_H2.png"
    fig.savefig(png, dpi=DPI, bbox_inches=export_bounds)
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
    fig = plt.figure(figsize=(8.5, 8.4), facecolor="white")
    heading(fig, .985, "a", "Public acceptance")
    acceptance(fig, fig.add_axes([.157, .802, .803, .132]), trials, baseline)
    heading(fig, .733, "b", "Evolution score and cost")
    evolution(fig.add_axes([.105, .447, .400, .252]),
              fig.add_axes([.580, .447, .380, .252]), trials)
    heading(fig, .389, "c", "Activation and rollback")
    activation(fig.add_axes([.105, .102, .400, .241]),
               fig.add_axes([.580, .102, .380, .241]), timings)
    save(fig, args.output_dir)
    plt.close(fig)


if __name__ == "__main__":
    main()
