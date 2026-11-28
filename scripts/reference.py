"""Generate public synthetic probe observations and a cluster-bootstrap reference."""
import argparse
import csv
from collections import defaultdict
from math import fsum
from pathlib import Path
import random
from statistics import quantiles

GENERATE_SEED = 81427
BOOTSTRAP_SEED = 121067
DRAWS = 10_000


def generate(output_dir):
    rng = random.Random(GENERATE_SEED)
    with (output_dir / "calibration.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["instrument_id", "run_id", "reference", "measurement"])
        for instrument, bias in zip(("I-A", "I-B", "I-C"), (-0.75, 0.2, 0.65)):
            for run in range(8):
                run_bias = rng.gauss(0, 0.18) + (0.50 if run == 6 else 0)
                for point in range(40):
                    reference = 20.0 + point * 0.25
                    measurement = reference + bias + run_bias + rng.gauss(0, 0.10)
                    writer.writerow([instrument, f"R{run + 1:02d}", f"{reference:.2f}", f"{measurement:.8f}"])


def reference(output_dir):
    samples = defaultdict(lambda: defaultdict(list))
    with (output_dir / "calibration.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            samples[row["instrument_id"]][row["run_id"]].append(
                float(row["measurement"]) - float(row["reference"]))
    with (output_dir / "reference.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["instrument_id", "mean_bias", "lower_95", "upper_95", "unit"])
        for idx, (instrument, runs) in enumerate(sorted(samples.items())):
            means = tuple(fsum(values) / len(values) for _, values in sorted(runs.items()))
            rng = random.Random(BOOTSTRAP_SEED + idx)
            if len(means) > 1:
                draws = [fsum(means[rng.randrange(len(means))] for _ in means) / len(means) for _ in range(DRAWS)]
                q = quantiles(draws, n=40, method="inclusive")
                low, high = q[0], q[-1]
            else:
                low = high = means[0]
            writer.writerow([instrument, fsum(means) / len(means), low, high, "mV"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    generate(args.output_dir)
    reference(args.output_dir)
