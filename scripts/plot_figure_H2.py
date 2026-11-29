"""Render Fig. H2 from the trial and timing records as PDF, SVG, and 600 dpi PNG."""

import argparse
from itertools import combinations
import json
from pathlib import Path
from statistics import median

import matplotlib
from matplotlib import font_manager

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.colors import to_hex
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
BLUSH = "#FDECE8"
GRAY = "#888888"
GREEN = "#278466"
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


def frame(ax):
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color(BLACK)
        spine.set_linewidth(1)
        spine.set_zorder(10)
    ax.tick_params(direction="in", top=True, right=True, length=3.8, width=.9,
                   colors=BLACK, pad=4)
    ax.set_axisbelow(True)


def acceptance(ax, trials, baseline):
    assert set(SCENARIOS) == baseline["scenarios"].keys()
    assert baseline["candidate_id"] == trials["baseline"]["package_sha256"]
    assert baseline["public_passed"] == trials["baseline"]["public_passed"]
    rows = [("Baseline plugin", {key: item["passed"] for key, item in baseline["scenarios"].items()},
             baseline["public_passed"])]
    for name, trial in sorted(trials["trials"].items()):
        endpoint = trial["with_feedback"]
        rows.append((name, endpoint["rounds"][-1]["public_scenarios"], endpoint["public_passed"]))

    # Prefer the Arial glyph for the check mark when that font is installed.
    check_font = next((font for font in ("Arial Unicode MS", "DejaVu Sans")
                       if any(face.name == font for face in font_manager.fontManager.ttflist)))
    for row, (_, verdicts, passed) in enumerate(rows):
        assert set(verdicts) == SCENARIOS.keys()
        assert sum(verdicts.values()) == passed
        for col, scenario in enumerate(SCENARIOS):
            yes = verdicts[scenario]
            ax.add_patch(Rectangle((col - .45, row - .41), .90, .82,
                                   facecolor=MINT if yes else BLUSH, linewidth=0))
            ax.text(col, row, "✓" if yes else "×", color=GREEN if yes else CORAL,
                    fontfamily=check_font if yes else "sans-serif",
                    fontsize=11, ha="center", va="center")

    ax.set(xlim=(-.5, len(SCENARIOS) - .5), ylim=(len(rows) - .5, -.5))
    ax.set_xticks(range(len(SCENARIOS)), list(SCENARIOS.values()), fontsize=8, linespacing=1.12)
    ax.set_yticks(range(len(rows)), [row[0] for row in rows])
    frame(ax)
    ax.tick_params(axis="x", labeltop=True, labelbottom=False)


def evolution(ax, trials):
    items = sorted(trials["trials"].items())
    positions = range(len(items))
    width = .32
    for stage, label, color, offset in (
        ("no_feedback", "No feedback", SLATE, -width),
        ("with_feedback", "Feedback-guided", TEAL, 0),
    ):
        ax.bar([x + offset for x in positions],
               [trial[stage]["public_passed"] for _, trial in items],
               width=width, align="edge", color=color, label=label, zorder=2)

    ax.set(xlim=(-.53, len(items) + .77), ylim=(0, 9.4), ylabel="Public passes")
    ax.set_xticks(positions, [name for name, _ in items])
    ax.set_yticks(range(0, 9, 2))
    frame(ax)
    ax.grid(axis="y", alpha=.2, color=GRAY, lw=.6)
    baseline = trials["baseline"]["public_passed"]
    ax.axhline(baseline, linestyle="--", color=GRAY, lw=.9, zorder=3)
    ax.annotate(f"Baseline ({baseline})", (1, baseline), xycoords=("axes fraction", "data"),
                xytext=(-7, 3), textcoords="offset points", ha="right", va="bottom", fontsize=8)
    ax.legend(loc="upper center", ncols=2, frameon=False, fontsize=8.2,
              handlelength=1.5, handletextpad=.5, columnspacing=1.4, borderaxespad=.8,
              borderpad=0)


def activation(ax, timings):
    ab, rollback = timings["ab"], timings["rollback"]
    pairs = timings["figure_H2c"]["pairs"]
    samples = [[pair[path]["readiness_ms"] / 1000 for pair in pairs] for path in ("A", "B")]
    samples.append([attempt["baseline_ready_ms"] / 1000 for attempt in rollback["attempts"]])
    assert len(pairs) == ab["complete_pairs"]
    assert len(samples[2]) == rollback["successes"]
    medians = [median(values) for values in samples]

    ax.bar(range(3), medians, width=.53, color=[SKY, NAVY, CORAL], zorder=2)
    for i, (values, value) in enumerate(zip(samples, medians, strict=True)):
        low, high = min(values), max(values)
        ax.errorbar(i, value, yerr=[[value - low], [high - value]], fmt="none",
                    ecolor=BLACK, elinewidth=.6, capsize=3, capthick=.6, zorder=4)
        ax.scatter([i + offset for offset in jitter(len(values))], values, s=4,
                   facecolors="white", edgecolors=BLACK, linewidths=.36, alpha=.72, zorder=3)
        ax.annotate(f"{value:.2f} s", (i, high), xytext=(0, 4), textcoords="offset points",
                    ha="center", va="bottom")

    bracket_y = 36.7
    ax.plot([0, 0, 1, 1], [36, bracket_y, bracket_y, 36], color=BLACK, lw=.75)
    paired_reduction = -median(pair["a_minus_b_readiness_ms"] for pair in pairs) / 1000
    ax.annotate(f"−{paired_reduction:.1f} s ({medians[1] / medians[0]:.0f}× faster)",
                (.5, bracket_y), xytext=(0, 3), textcoords="offset points", ha="center", va="bottom")
    ax.set(xlim=(-.55, 2.55), ylim=(0, 41), ylabel="Version readiness (s)")
    ax.set_xticks(range(3), ["In-session\nactivation", "Cold\nrestart", "Fault\nrollback"])
    ax.set_yticks(range(0, 40, 10))
    frame(ax)
    ax.grid(axis="y", alpha=.2, color=GRAY, lw=.6)


def jitter(count):
    if count < 2:
        return [0] * count
    # Interleave the positions so run order does not map to left-to-right order.
    ranks = [*range(0, count, 2), *range(1, count, 2)]
    return [.16 * (2 * rank / (count - 1) - 1) for rank in ranks]


def save(fig, out):
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    bounds = fig.bbox.padded(-2)
    text_boxes = []
    for label in fig.findobj(plt.Text):
        if not label.get_visible() or not label.get_text().strip():
            continue
        word = label.get_text()
        expected_color = {"✓": GREEN, "×": CORAL}.get(word, BLACK)
        assert to_hex(label.get_color()) == expected_color.lower(), word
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
        "font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"],
        "font.size": 9, "text.color": BLACK, "axes.labelcolor": BLACK,
        "xtick.color": BLACK, "ytick.color": BLACK, "axes.edgecolor": BLACK,
        "pdf.fonttype": 42, "svg.fonttype": "path", "svg.hashsalt": "sciforge-appendix-H2",
    })
    trials, baseline, timings = evidence()
    fig = plt.figure(figsize=(8.5, 5.85), facecolor="white")
    fig.text(.155, .945, "a  Public acceptance", fontsize=11.5, weight="bold", va="bottom")
    fig.text(.105, .515, "b  Autonomous evolution", fontsize=11.5, weight="bold", va="bottom")
    fig.text(.575, .515, "c  Activation and rollback", fontsize=11.5, weight="bold", va="bottom")
    acceptance(fig.add_axes([.155, .591, .795, .288]), trials, baseline)
    evolution(fig.add_axes([.105, .115, .375, .375]), trials)
    activation(fig.add_axes([.575, .115, .375, .375]), timings)
    save(fig, args.output_dir)
    plt.close(fig)


if __name__ == "__main__":
    main()
