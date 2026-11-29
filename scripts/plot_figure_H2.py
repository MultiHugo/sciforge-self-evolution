"""Render public acceptance, agent cost and runtime measurements for Fig. H2."""
import argparse
import json
from pathlib import Path
from statistics import median

from plot_figure_H1 import GRAY, INK, NAVY, OUTPUT, RUST, TEAL, save_figure

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parents[2]
STAGES = ("round1", "no_feedback", "with_feedback")
SCENARIOS = {
    "P01": "Baseline\ncalibration",
    "P02": "Multi-panel\nerror bars",
    "P03": "Asymmetric\nintervals\n& legend",
    "P04": "Missing\ninstrument\ngroup",
    "P05": "Bias and\nunit labels",
    "P06": "Upgrade &\nold-figure\nprovenance",
    "P07": "Repeated\ninvocation",
    "P08": "New-figure\nprovenance",
}
COLORS = ("#245f86", "#87502c", "#833d72", "#16756b", "#526532")
MARKERS = ("o", "s", "^", "D", "P")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def evidence():
    if Path(__file__).resolve().parent.name == "figures":
        formal = ROOT / "formal"
        baseline_path = formal / "stage_b_full_evaluator_preflight/p04_fixed_replay/public/result.json"
        return (load(formal / "trials/table_H1_data.json"), load(baseline_path),
                load(formal / "updates/table_H2_data.json"))
    repo = Path(__file__).resolve().parents[1]
    tables = repo / "outputs/tables"
    return (load(tables / "table_H1_data.json"),
            load(repo / "provenance/public_rounds_T01_T05.json")["baseline"],
            load(tables / "table_H2_summary.json"))


def heading(fig, y, letter, title):
    fig.text(.028, y, letter, fontsize=12, weight="bold", va="center")
    fig.text(.068, y, title, fontsize=9.5, weight="bold", va="center")


def acceptance(fig, ax, h1, baseline):
    ids = tuple(SCENARIOS)
    assert set(ids) == baseline["scenarios"].keys()
    assert baseline["candidate_id"] == h1["baseline"]["package_sha256"]
    assert baseline["public_passed"] == h1["baseline"]["public_passed"]
    trials = h1["trials"]
    endpoints = [trial["with_feedback"] for trial in trials.values()]
    rows = [("Source baseline", {k: v["passed"] for k, v in baseline["scenarios"].items()},
             baseline["public_passed"])]
    for trial, endpoint in zip(trials, endpoints):
        final = endpoint["rounds"][-1]
        rows.append((trial, final["public_scenarios"], endpoint["public_passed"]))
    for row, (_, scores, passed) in enumerate(rows):
        assert sum(scores.values()) == passed
        for col, scenario in enumerate(ids):
            yes = scores[scenario]
            ax.add_patch(Rectangle((col - .46, row - .42), .92, .84,
                                   facecolor="#d1eae2" if yes else "#f2e4d9", linewidth=0))
            ax.text(col, row, "+" if yes else "−", ha="center", va="center",
                    color=TEAL if yes else RUST, fontsize=8)
        ax.text(len(ids), row, f"{passed}/{len(ids)}", ha="center", va="center", weight="bold")

    labels = [*SCENARIOS.values(), "Passes"]
    ax.set(xlim=(-.5, len(ids) + .5), ylim=(len(rows) - .5, -.5))
    ax.set_xticks(range(len(labels)), labels)
    ax.set_yticks(range(len(rows)), [row[0] for row in rows])
    ax.xaxis.tick_top()
    ax.tick_params(length=0, pad=4)
    ax.set_frame_on(False)
    ax.axhline(.5, color="#c9d5da", lw=.7)
    fig.text(.075, .735, "+  Pass", color=TEAL)
    fig.text(.156, .735, "−  Fail", color=RUST)
    t02 = trials["T02"]
    scores = [t02["round1"]["public_passed"],
              *(r["public_passed"] for r in t02["with_feedback"]["rounds"])]
    fig.text(.285, .735, "T02 with feedback   " + " → ".join(f"{n}/{len(ids)}" for n in scores),
             weight="bold")
    fig.text(.714, .735, "Trial rows are feedback endpoints", color=GRAY)


def style_axis(ax, grid="y"):
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#8999a1")
    ax.tick_params(length=2.5, color="#8999a1")
    ax.set_axisbelow(True)
    ax.grid(axis=grid, color="#e0e7e9", lw=.65)


def paired_cost(fig, ax, costs, h1):
    for index, (label, trial) in enumerate(h1["trials"].items()):
        scores = [trial[stage]["public_passed"] for stage in STAGES]
        offset = (index - 2) * .075
        x = [position + offset for position in range(len(STAGES))]
        color, marker = COLORS[index], MARKERS[index]
        truncated = trial["round1"]["status"] == "no_compliant_submission"
        ax.plot(x, scores, color=color, marker=marker, ms=4.4, lw=1, label=label,
                linestyle="--" if truncated else ":" if label == "T05" else "-",
                clip_on=False)
        if truncated:
            ax.annotate(f"{label} token cap", (x[0], scores[0]), xytext=(15, 11),
                        textcoords="offset points", fontsize=7, color=color)
        nf, wf = (trial[stage]["output_tokens"] for stage in STAGES[1:])
        costs.barh(index - .15, nf / 1000, height=.25, color="#9cafbf")
        costs.barh(index + .15, wf / 1000, height=.25, color=TEAL)
        costs.text(max(nf, wf) / 1000 + .8, index, f"{wf / nf:.1f}×",
                   va="center", color=INK, fontsize=7.3)
    ax.set(xlim=(-.27, 2.27), ylim=(0, 8), ylabel="Public passes")
    ax.set_xticks(range(3), ["Round 1", "No feedback", "Feedback-guided"])
    ax.set_yticks(range(9))
    style_axis(ax)
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, loc="center left", bbox_to_anchor=(.076, .643),
               ncols=5, frameon=False, handlelength=1.3, columnspacing=.8, borderaxespad=0)

    costs.set(xlim=(0, 54), ylim=(4.55, -.55), xlabel="Follow-up output tokens (thousands)")
    costs.set_xticks([0, 10, 20, 30, 40, 50])
    costs.set_yticks(range(len(h1["trials"])), tuple(h1["trials"]))
    style_axis(costs, grid="x")
    fig.legend([Rectangle((0, 0), 1, 1, color=color) for color in ("#9cafbf", TEAL)],
               ["No feedback", "Feedback-guided"], loc="center left",
               bbox_to_anchor=(.555, .643), ncols=2, frameon=False,
               handlelength=1.0, columnspacing=1.0, borderaxespad=0)


def update(fig, ax, metrics, h2):
    ab, rollback = h2["ab"], h2["rollback"]
    pairs = h2["figure_H2c"]["pairs"]
    colors = {"AB": NAVY, "BA": "#8a9baa"}
    for index, pair in enumerate(pairs):
        offset = (index - (len(pairs) - 1) / 2) * .031
        values = [pair[path]["readiness_ms"] / 1000 for path in ("A", "B")]
        ax.plot([offset, 1 + offset], values, "o-", lw=.75, ms=2.6,
                color=colors[pair["order"]], alpha=.65)
    rollback_ready = [run["baseline_ready_ms"] for run in rollback["attempts"]]
    ax.scatter([2 + (i - 2) * .048 for i in range(len(rollback_ready))],
               [ms / 1000 for ms in rollback_ready],
               c=TEAL, s=10, linewidth=0, zorder=4)
    readiness = [ab["paths"][path]["readiness_ms_complete_pairs"]["median"]
                 for path in ("A", "B")] + [median(rollback_ready)]
    first = [ab["paths"][path]["ui_first_correct_figure_ms_complete_pairs"]["median"]
             for path in ("A", "B")] + [rollback["recovery_ms"]["median"]]
    for x, ms in enumerate(readiness):
        ax.scatter(x, ms / 1000, marker="D", s=24, facecolor="white", edgecolor=INK,
                   linewidth=.9, zorder=5)

    delta = ab["a_minus_b_readiness_ms"]["median"] / 1000
    ax.text(.74, .53, f"Paired median A − B  {delta:.3f} s".replace("-", "−"),
            transform=ax.transAxes, ha="center", va="center", color=INK)
    ax.set(xlim=(-.38, 2.38), ylim=(0, 36), ylabel="Version readiness (s)")
    ax.set_xticks([0, 1, 2], ["A\nIn-session activation", "B\nCold restart", "Rollback"])
    ax.set_yticks([0, 10, 20, 30])
    style_axis(ax)
    handles = [Line2D([], [], color=color, lw=1.3) for color in colors.values()]
    handles += [Line2D([], [], color=INK, marker="D", markerfacecolor="white",
                       linestyle="none", markersize=4)]
    fig.legend(handles, ["AB order", "BA order", "Median"], loc="center left",
               bbox_to_anchor=(.077, .269), ncols=3, frameon=False,
               handlelength=1.2, columnspacing=1.1, borderaxespad=0)

    metrics.set_axis_off()
    metrics.text(0, 1.01, "Median elapsed time (s)", weight="bold", va="top")
    metrics.text(.56, .81, "Version\nready", ha="center", va="center", weight="bold")
    metrics.text(.86, .81, "Verified\nplot*", ha="center", va="center", weight="bold")
    metrics.plot([0, 1], [.68, .68], color="#c9d5da", lw=.65)
    for i, label in enumerate(("In-session activation", "Cold restart", "Rollback")):
        y = .56 - .17 * i
        metrics.text(0, y, label, va="center")
        for x, value in zip((.56, .86), (readiness[i], first[i])):
            metrics.text(x, y, f"{value / 1000:.3f}", ha="center", va="center")
    metrics.text(0, .054, f"{rollback['successes']}/{rollback['denominator']} controlled faults recovered",
                 color=TEAL, weight="bold", va="center")
    metrics.set(xlim=(0, 1), ylim=(0, 1))
    fig.text(.069, .031, "* Rollback includes recovery checks. Plot replay adds ~10.0 s "
             "(10,000 bootstrap resamples and Matplotlib rendering).", color=GRAY, fontsize=7)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT)
    args = parser.parse_args()
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 7, "text.color": INK,
        "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
        "axes.linewidth": .6, "svg.fonttype": "path", "svg.hashsalt": "sciforge-appendix-H2",
    })
    h1, baseline, h2 = evidence()
    fig = plt.figure(figsize=(7.2, 7.55), facecolor="white")
    heading(fig, .973, "a", "Public acceptance evolution across five trials")
    acceptance(fig, fig.add_axes([.145, .765, .824, .134]), h1, baseline)
    heading(fig, .689, "b", "Paired public acceptance and compute cost")
    paired_cost(fig, fig.add_axes([.081, .374, .387, .239]),
                fig.add_axes([.565, .374, .398, .239]), h1)
    heading(fig, .313, "c", f"Same-package in-session activation and cold restart ({h2['ab']['complete_pairs']} pairs), and rollback")
    update(fig, fig.add_axes([.081, .103, .449, .144]),
           fig.add_axes([.590, .099, .364, .163]), h2)
    save_figure(fig, args.output_dir, "figure_H2")


if __name__ == "__main__":
    main()
