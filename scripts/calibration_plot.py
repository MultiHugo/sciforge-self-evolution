"""Frozen plot script for the installed plugin's saveCode/executePython probe."""
import csv
import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

source = Path(os.environ["SCIENTIFIC_FIGURES_INPUT_DIR"]) / "calibration.csv"
output = Path(os.environ["SCIENTIFIC_FIGURES_OUTPUT_DIR"])
with source.open(newline="") as stream:
    observations = list(csv.DictReader(stream))

fig, (distribution, intervals) = plt.subplots(1, 2, figsize=(8, 3.6), layout="constrained")
distribution.set(title="A  Observed bias", ylabel="Measurement − reference (mV)")
intervals.set(title="B  Mean bias and 95% interval", ylabel="Mean bias (mV)", ylim=(-1.0, 1.5),
              yticks=np.arange(-1.0, 1.51, 0.5))
intervals.axhline(0, color="#bbbbbb", linewidth=0.8)
instruments = sorted({row["instrument_id"] for row in observations})
colors = ("#0067b1", "#cc3311", "#008837")
distribution_values = []
with (output / "bias.csv").open("w", newline="") as stream:
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["instrument_id", "mean_bias", "lower_95", "upper_95", "unit"])
    for index, instrument in enumerate(instruments):
        import random
        group = [row for row in observations if row["instrument_id"] == instrument]
        differences = np.array([float(row["measurement"]) - float(row["reference"]) for row in group])
        distribution_values.append(differences)
        ids = np.array([row["run_id"] for row in group])
        run_means = np.array([differences[ids == run].mean() for run in sorted(set(ids))])
        rng = random.Random(121067 + index)
        indices = np.array([[rng.randrange(len(run_means)) for _ in run_means] for _ in range(10_000)])
        lower, upper = np.percentile(run_means[indices].mean(axis=1), [2.5, 97.5])
        mean = run_means.mean()
        intervals.errorbar(index, mean, yerr=[[mean - lower], [upper - mean]], marker="o",
                           color=colors[index], capsize=4, linestyle="none")
        writer.writerow([instrument, mean, lower, upper, "mV"])
distribution.boxplot(distribution_values, positions=range(len(instruments)), tick_labels=instruments)
intervals.set_xticks(range(len(instruments)), instruments)
fig.savefig(output / "calibration.png", dpi=180, facecolor="white")
