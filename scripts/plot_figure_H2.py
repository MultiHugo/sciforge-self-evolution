"""Render Fig. H2 and Fig. S1 from the archived trial and update evidence."""
import argparse
import atexit
import json
import os
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

if __name__ == "__main__" and "MPLCONFIGDIR" not in os.environ:
    cache = TemporaryDirectory(prefix="sciforge-mpl-")
    os.environ["MPLCONFIGDIR"] = cache.name
    atexit.register(cache.cleanup)

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle
from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TABLES = ROOT / "outputs/tables"
ROUND_LEDGER = ROOT / "provenance/public_rounds_T01_T05.json"
STAGES = ("round1", "no_feedback", "with_feedback")
DPI = 600
INK = "#192b37"
GRAY = "#50626e"
TEAL = "#11746e"
BLUE = "#245787"
FAIL = "#f5dfd0"
PASS = "#b1dcd3"
INVALID = "#e1e6e9"
RATE_MAP = LinearSegmentedColormap.from_list("acceptance", ["#f5f7f7", PASS])


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def data():
    h1 = load(TABLES / "table_H1_data.json")
    blind = load(TABLES / "blind_eval_summary.json")
    ledger = load(ROUND_LEDGER)
    baseline = ledger["baseline"]
    assert baseline["candidate_id"] == h1["baseline"]["package_sha256"]
    public = ledger["trials"]
    return h1, blind, baseline, public, load(TABLES / "table_H2_summary.json")


def percent_cell(ax, x, y, score, denominator, invalid=False):
    color = INVALID if invalid else RATE_MAP(score / denominator)
    ax.add_patch(Rectangle((x - .47, y - .44), .94, .88, facecolor=color, edgecolor="none"))
    label = f"{score}/{denominator}" + ("*" if invalid else "")
    ax.text(x, y, label, ha="center", va="center", fontweight="bold", fontsize=7.4)


def matrix(ax, row_labels, column_labels):
    ax.set(xlim=(-.5, len(column_labels) - .5),
           ylim=(len(row_labels) - .5, -.5))
    ax.set_xticks(range(len(column_labels)), column_labels)
    ax.set_yticks(range(len(row_labels)), row_labels)
    ax.xaxis.tick_top()
    ax.tick_params(axis="both", length=0, pad=3)
    ax.set_frame_on(False)


def trial_heatmap(ax, baseline, rounds, trial):
    scenarios = list(baseline["scenarios"])
    baseline_passes = {name: result["passed"] for name, result in baseline["scenarios"].items()}
    rows = [("Baseline", baseline_passes, baseline["public_passed"], False)]
    for stage, short in (("round1", "Round 1"), ("no_feedback", "NF"), ("with_feedback", "WF")):
        for index, row in enumerate(rounds[stage], 1):
            label = short if stage == "round1" else f"{short} {index}"
            invalid = (
                stage == "round1" and trial["round1"]["status"] == "no_compliant_submission"
            )
            rows.append((label, row["scenarios"], row["public_passed"], invalid))

    matrix(ax, [row[0] for row in rows], [*scenarios, "Passes"])
    for y, (_, scores, total, invalid) in enumerate(rows):
        assert sum(scores.values()) == total
        for x, scenario in enumerate(scenarios):
            passed = scores[scenario]
            color = INVALID if invalid else PASS if passed else FAIL
            ax.add_patch(Rectangle((x - .46, y - .43), .92, .86, color=color, lw=0))
            ax.text(x, y, "·" if invalid else "+" if passed else "−",
                    ha="center", va="center", fontsize=7.4, color=INK)
        percent_cell(ax, len(scenarios), y, total, len(scenarios), invalid)
    for y in (1.5, 4.5):
        ax.axhline(y, color="#a1adb2", lw=.55)


def endpoint_matrix(ax, h1, denominator):
    trials = h1["trials"]
    matrix(ax, list(trials), ["Base", "R1", "NF", "WF"])
    for y, trial in enumerate(trials.values()):
        percent_cell(ax, 0, y, h1["baseline"]["public_passed"], denominator)
        for x, stage in enumerate(STAGES, 1):
            endpoint = trial[stage]
            percent_cell(ax, x, y, endpoint["public_passed"], denominator,
                         endpoint["status"] == "no_compliant_submission")


def heading(fig, x, y, letter, title):
    fig.text(x, y, letter, fontsize=12, weight="bold", va="center")
    fig.text(x + .035, y, title, fontsize=9.2, weight="bold", va="center")


def key(fig, x, y):
    fig.text(x, y, "+  Pass", bbox={"facecolor": PASS, "edgecolor": "none", "pad": 1.8})
    fig.text(x + .081, y, "−  Fail", bbox={"facecolor": FAIL, "edgecolor": "none", "pad": 1.8})
    fig.text(x + .159, y, "·  No compliant submission",
             bbox={"facecolor": INVALID, "edgecolor": "none", "pad": 1.8})


def pair_axes(ax):
    ax.spines[["top", "right", "bottom"]].set_visible(False)
    ax.spines["left"].set_color("#89979e")
    ax.tick_params(axis="x", length=0)
    ax.tick_params(axis="y", length=2.2, color="#89979e")
    ax.grid(axis="y", color="#dce4e7", lw=.55)
    ax.set_axisbelow(True)


def hidden_panel(fig, ax, blind):
    base = blind["baseline"]
    denominator = len(base["hidden_scenarios"])
    colors = ["#24706f", "#ac5b2c", "#5777a4", "#795783", "#607042"]
    markers = ["o", "s", "^", "v", "P"]
    score_rows = []
    for index, (trial, endpoints) in enumerate(blind["trials"].items()):
        scores = [endpoints[stage]["hidden_passed"] for stage in STAGES]
        offset = (index - (len(blind["trials"]) - 1) / 2) * .069
        ax.plot([stage + offset for stage in (1, 2, 3)], scores, color=colors[index],
                marker=markers[index], ms=4, lw=.85, alpha=.85, label=trial)
        score_rows.append(scores)
    baseline_score = base["hidden_passed"]
    medians = [baseline_score, *(median(column) for column in zip(*score_rows))]
    ax.scatter(range(4), medians, marker="D", s=22, facecolor="white",
               edgecolor=INK, linewidth=.85, zorder=5, label="Median")
    ax.text(0, baseline_score + .26, f"{baseline_score}/{denominator}", ha="center", color=GRAY)
    top = max(max(row) for row in score_rows)
    ax.set(xlim=(-.26, 3.25), ylim=(-.32, top + .55), ylabel=f"Hidden passes (of {denominator})")
    ax.set_xticks(range(4), ["Baseline", "Round 1", "No feedback", "With feedback"])
    ax.set_yticks(range(top + 1))
    pair_axes(ax)
    ax.legend(loc="upper left", ncols=3, fontsize=6.5, frameon=False,
              handlelength=1.2, columnspacing=.8, borderpad=.1)
    for y, label, field in ((.074, "WF − NF", "paired_primary"),
                            (.043, "WF − R1", "paired_secondary")):
        row = blind[field]
        fig.text(.084, y, f"{label}   median {row['median']:+g}  ·  "
                 f"{row['improved']} improved / {row['tied']} tied / {row['declined']} declined")


def update_panel(fig, ax, h2):
    pairs = h2["figure_H2c"]["pairs"]
    colors = {"AB": BLUE, "BA": "#81919f"}
    for index, pair in enumerate(pairs):
        values = [pair[path]["readiness_ms"] / 1000 for path in ("A", "B")]
        offset = (index - (len(pairs) - 1) / 2) * .020
        ax.plot([offset, 1 + offset], values, "o-", lw=.65, ms=2.6,
                color=colors[pair["order"]], alpha=.60)
    ab = h2["ab"]
    for x, path in enumerate(("A", "B")):
        value = ab["paths"][path]["readiness_ms_complete_pairs"]["median"] / 1000
        ax.scatter(x, value, marker="D", s=26, facecolor="white",
                   edgecolor=INK, linewidth=.9, zorder=5)
        ax.annotate(f"{value:.3f} s", (x, value), xytext=(-7 if path == "A" else 0, 9),
                    textcoords="offset points", ha="center", color=INK, weight="bold")
    delta = ab["a_minus_b_readiness_ms"]["median"] / 1000
    ax.text(.94, .39, f"Paired median A − B\n{delta:.3f} s".replace("-", "−"),
            ha="right", va="center", transform=ax.transAxes, linespacing=1.4, color=GRAY)
    ax.set(xlim=(-.22, 1.22), ylim=(-1.5, 38), ylabel="Target version ready (s)")
    ax.set_xticks([0, 1], ["A · In-session activation", "B · Restart + load"])
    ax.set_yticks(range(0, 31, 10))
    pair_axes(ax)
    paths = [ab["paths"][path] for path in ("A", "B")]
    first = [f"{row['ui_first_correct_figure_ms_complete_pairs']['median'] / 1000:.3f} s" for row in paths]
    continuity = [f"{row['same_renderer_session_count']}/{row['denominator']}" for row in paths]
    assert all(row["same_renderer_session_count"] == row["same_pid_count"] for row in paths)
    rb = h2["rollback"]
    fig.text(.575, .095, f"First correct figure, median     {' vs '.join(first)}")
    fig.text(.575, .066, f"Same renderer session & PID     {' vs '.join(continuity)}")
    fig.text(.575, .037, f"Rollback     {rb['successes']}/{rb['denominator']} recovered  ·  "
             f"{rb['recovery_ms']['median'] / 1000:.3f} s median")


def save(fig, stem, output_dir):
    fig.set_dpi(DPI)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    bounds = fig.bbox.padded(-2)
    for label in fig.findobj(plt.Text):
        if label.get_visible() and label.get_text().strip():
            box = label.get_window_extent(renderer)
            assert bounds.contains(*box.min) and bounds.contains(*box.max), (
                f"{stem}: clipped text {label.get_text()!r} at {box.bounds}"
            )

    png = output_dir / f"{stem}.png"
    svg = output_dir / f"{stem}.svg"
    fig.savefig(png, dpi=DPI)
    fig.savefig(svg, metadata={"Date": None})
    expected = tuple(round(value * DPI) for value in fig.get_size_inches())
    with Image.open(png) as image:
        assert image.size == expected
        assert all(abs(value - DPI) < 1 for value in image.info["dpi"])
        rgb = image.convert("RGB")
        assert ImageChops.difference(rgb, Image.new("RGB", image.size, "white")).getbbox()
    with Image.open(png) as image:
        image.verify()
    root = ET.parse(svg).getroot()
    assert root.tag.endswith("}svg") and len(list(root)) > 1 and root.get("viewBox")
    print(f"{stem}: {expected[0]} × {expected[1]} px at {DPI} dpi; nonblank PNG, "
          "valid SVG and all text within canvas")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 7, "text.color": INK,
        "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
        "axes.linewidth": .6, "svg.fonttype": "path", "svg.hashsalt": "SciForge-Stage-D",
    })
    h1, blind, baseline, public, h2 = data()
    fig = plt.figure(figsize=(7.2, 6.65), facecolor="white")
    heading(fig, .035, .961, "a", "Per-round public acceptance")
    fig.text(.082, .909, "T02 · Scenario-level trajectory", weight="bold", fontsize=8)
    fig.text(.652, .909, "T01–T05 · Endpoint summary", weight="bold", fontsize=8)
    trial_heatmap(fig.add_axes([.085, .531, .48, .345]), baseline, public["T02"], h1["trials"]["T02"])
    endpoint_matrix(fig.add_axes([.654, .620, .311, .256]), h1, len(baseline["scenarios"]))
    fig.text(.654, .574, "R1  First round     NF  No feedback\nWF  With feedback", linespacing=1.5)
    fig.text(.654, .534, "* T03 R1 reached its token cap.", color=GRAY)
    key(fig, .084, .502)
    heading(fig, .035, .444, "b", "Paired hidden acceptance")
    heading(fig, .522, .444, "c", f"Same-package update · {h2['ab']['complete_pairs']} AB/BA pairs")
    hidden_panel(fig, fig.add_axes([.084, .172, .365, .238]), blind)
    update_panel(fig, fig.add_axes([.575, .172, .388, .238]), h2)
    save(fig, "figure_H2", args.output_dir)

    supplement = plt.figure(figsize=(7.2, 6.9), facecolor="white")
    supplement.text(.035, .965, "Public acceptance by trial and round", fontsize=11, weight="bold")
    for index, (trial, rounds) in enumerate(public.items()):
        x = .083 + (index % 2) * .478
        top = .880 - (index // 2) * .285
        supplement.text(x, top + .035, trial, fontsize=8.5, weight="bold")
        ax = supplement.add_axes([x, top - .216, .40, .216])
        trial_heatmap(ax, baseline, rounds, h1["trials"][trial])
    supplement.text(.561, .345, "R1  First round\nNF  No feedback\nWF  With feedback",
                    linespacing=1.6, va="top")
    supplement.text(.561, .213, "* T03 R1 reached its token cap.\n   The protocol assigns 0/8.",
                    color=GRAY, linespacing=1.6, va="top")
    key(supplement, .561, .102)
    save(supplement, "figure_S1_all_trials_heatmap", args.output_dir)


if __name__ == "__main__":
    main()
