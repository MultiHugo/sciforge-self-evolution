"""Read-only verifier for SciForge plot evidence. See the repository README for public reproduction steps."""
import argparse
import csv
import hashlib
import json
import math
import platform
from pathlib import Path
import re
from statistics import median
from tempfile import TemporaryDirectory

import numpy as np
import PIL
from PIL import Image, ImageDraw

from reference import generate, reference

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ("mean_bias", "lower_95", "upper_95")
COLORS = {"I-A": (0, 103, 177), "I-B": (204, 51, 17), "I-C": (0, 136, 55)}
NATIVE = [(0, 114, 178), (213, 94, 0), (0, 158, 115), (204, 121, 167)]
FRACTION = 0.015


def read_json(path):
    return json.loads(path.read_bytes())


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def runs(values):
    # Phase 0 check_calibration.py: contiguous foreground strokes.
    values = np.asarray(values)
    return [group for group in np.split(values, np.flatnonzero(np.diff(values) > 1) + 1)
            if len(group)]


def centers(mask):
    return np.array([group.mean() for group in runs(np.flatnonzero(mask))])


def require(condition, message):
    if not condition:
        raise ValueError(message)


def pixels(path):
    with Image.open(path) as image:
        require(image.format == "PNG", "expected actual PNG")
        return np.asarray(image.convert("RGB"), dtype=np.int16)


def linear_scale(positions, values, direction):
    require(len(positions) == len(values) >= 2 and np.isfinite(values).all(),
            f"tick count/value mismatch: observed pixels {positions.tolist()}, values {values}")
    slope, intercept = np.polyfit(positions, values, 1)
    require(slope * direction > 0 and np.max(np.abs(slope * positions + intercept - values))
            <= 2 * abs(slope), "tick strokes do not support a linear axis")
    return slope, intercept


def axis(rgb, spec):
    """Find spines and tick strokes in a panel crop, as in the Phase 0 checkers."""
    height, width = rgb.shape[:2]
    left, top, right, bottom = spec.get("region", [0, 0, 1, 1])
    require(0 <= left < right <= 1 and 0 <= top < bottom <= 1, "invalid panel region")
    crop = rgb[round(top * height):round(bottom * height), round(left * width):round(right * width)]
    dark = crop.max(axis=2) < 75
    xs = runs(np.flatnonzero(dark.sum(axis=0) > dark.shape[0] * 0.55))
    require(len(xs) in (1, 2), "could not locate panel spines")
    x0 = int(xs[0][0])
    spine = max(runs(np.flatnonzero(dark[:, x0])), key=len)
    y0, y1 = int(spine[0]), int(spine[-1])
    x1 = int(xs[-1][0]) if len(xs) == 2 else int(
        max(runs(np.flatnonzero(dark[y1, x0:])), key=len)[-1]) + x0
    require(x0 >= 8 and y1 + 8 <= dark.shape[0] and x1 > x0 + 20, "cropped or short axes")
    yt = centers(dark[y0:y1 + 1, x0 - 7:x0 - 2].all(axis=1)) + y0
    xt = centers(dark[y1 + 3:y1 + 8, x0:x1 + 1].all(axis=0)) + x0
    ys, yi = linear_scale(yt, spec["y_ticks"], -1)
    return crop, (x0, y0, x1, y1), xt, (ys, yi)


def rows(path):
    with path.open(newline="") as stream:
        reader = csv.DictReader(stream)
        require(reader.fieldnames == ["instrument_id", *FIELDS, "unit"], "unexpected bias CSV schema")
        result = {}
        for row in reader:
            name = row["instrument_id"]
            require(name and name not in result and None not in row, "duplicate/malformed bias row")
            result[name] = row
        return result


def range_compare(failures, label, measured, expected, tolerance):
    if not math.isfinite(measured) or abs(measured - expected) > tolerance:
        failures.append(f"{label}: observed {measured:.6g}, expected {expected:.6g} ± {tolerance:.6g}")


def color_mask(rgb, color, tolerance):
    return np.max(np.abs(rgb - color), axis=2) < tolerance


def calibration(image, table, reference, source, specs):
    expected, observed = rows(reference), rows(table)
    failures = []
    require(set(expected) == set(observed), "unexpected instrument IDs")
    biases = {name: [] for name in expected}
    with source.open(newline="") as stream:
        for row in csv.DictReader(stream):
            name, run = row.get("instrument_id"), row.get("run_id")
            try:
                value = float(row["measurement"]) - float(row["reference"])
            except (TypeError, ValueError):
                continue
            if name and run and math.isfinite(value):
                require(name in biases, f"valid instrument missing from reference: {name}")
                biases[name].append(value)
    require(all(biases.values()), "reference group has no valid observations")
    measurements = {"A": {}, "B": {}}
    for name, row in expected.items():
        if row["unit"] != observed[name]["unit"]:
            failures.append(f"{name}: table unit")
        for field in FIELDS:
            if not np.isclose(float(observed[name][field]), float(row[field]), atol=1e-8, rtol=1e-6):
                failures.append(f"{name}: table {field}")
    rgb = pixels(image)
    for panel in ("A", "B"):
        spec = specs[panel]
        crop, (x0, y0, x1, y1), xt, (slope, intercept) = axis(rgb, spec)
        order = spec["instruments"]
        require(len(xt) == len(order) == len(expected) and set(order) == set(expected),
                f"{panel}: category tick count/labels disagree with reference")
        tolerance = FRACTION * abs(slope) * (y1 - y0)
        plot = crop[y0 + 1:y1, x0 + 1:x1]
        for name, x in zip(order, xt):
            center = round(x) - x0 - 1
            half = max(8, (x1 - x0) // (4 * len(order)))
            start, end = max(0, center - half), min(plot.shape[1], center + half + 1)
            local = plot[:, start:end]
            if panel == "A":
                # Measure the box edges and median, and the Tukey whisker caps.
                median_widths = color_mask(local, (255, 127, 14), 25).sum(axis=1)
                box_width = int(median_widths.max())
                require(box_width >= 8, f"{name}: box median missing")
                median_rows = np.flatnonzero(median_widths >= box_width * 0.8)
                dark = local.max(axis=2) < 75
                widths = dark.sum(axis=1)
                # Exclude any full-panel strokes from thick axis spines.
                spines = (plot.max(axis=2) < 75).mean(axis=1) > 0.9
                edges = centers((widths >= box_width * 0.8) & ~spines)
                caps = runs(np.flatnonzero(
                    (widths >= box_width * 0.35) & (widths < box_width * 0.8) & ~spines))
                require(len(median_rows) and len(edges) == 2,
                        f"{name}: cannot locate box/median/whiskers")
                # Follow the dark stroke at the category center from each box edge.
                # The outlines of detached flier markers can also satisfy the cap width.
                stem = dark[:, max(0, center - start - 1):center - start + 2].any(axis=1) & ~spines
                strokes = runs(np.flatnonzero(stem))
                whiskers = []
                for edge, direction in zip(edges, (-1, 1)):
                    stroke = next((group for group in strokes
                                   if group[0] <= round(edge) <= group[-1]), None)
                    require(stroke is not None, f"{name}: whisker is disconnected from box")
                    tip = stroke[0] if direction < 0 else stroke[-1]
                    # A flier may touch the far side of a cap. Stop at the first
                    # cap encountered on the shaft, even if dark pixels continue.
                    search = reversed(caps) if direction < 0 else iter(caps)
                    cap = next((group for group in search
                                if stroke[0] <= group.mean() <= stroke[-1]
                                and direction * (group.mean() - edge) > 0), None)
                    require(cap is not None or abs(tip - edge) <= 2,
                            f"{name}: missing cap at attached whisker endpoint")
                    whiskers.append(cap.mean() if cap is not None else edge)
                q1, median, q3 = np.percentile(biases[name], [25, 50, 75])
                spread = 1.5 * (q3 - q1)
                inside = [v for v in biases[name] if q1 - spread <= v <= q3 + spread]
                marks = [whiskers[1], edges[-1], median_rows.mean(), edges[0], whiskers[0]]
                targets = [min(inside), q1, median, q3, max(inside)]
                names = ["whisker_low", "q1", "median", "q3", "whisker_high"]
            else:
                mask = color_mask(local, COLORS[name], 14)
                yy, xx = np.nonzero(mask)
                if not len(yy) or abs(float(np.median(xx)) + start - center) > 3:
                    failures.append(f"{name}: PNG mark missing at category tick")
                    continue
                mid = np.arange(yy.min() + 4, yy.max() - 3)
                # A one-run group can have a zero-width interval at the point.
                if len(mid):
                    widths = mask.sum(axis=1)
                    mean = mid[widths[mid] == widths[mid].max()].mean()
                else:
                    mean = yy.mean()
                marks = [mean, yy.max(), yy.min()]
                targets = [float(expected[name][field]) for field in FIELDS]
                names = FIELDS
            measured = slope * (np.asarray(marks) + y0 + 1) + intercept
            measurements[panel][name] = dict(zip(names, map(float, measured)))
            for field, value, target in zip(names, measured, targets):
                range_compare(failures, f"{name}: PNG {field}", value, target, tolerance)
    return {"status": "fail" if failures else "pass", "failures": failures, "measured": measurements}


def line_points(series):
    y = np.asarray(series["y"], dtype=float)
    x = np.asarray(series["x"], dtype=float)
    error = np.asarray(series["error"], dtype=float)
    require(y.ndim == 1 and len(y) > 0 and x.shape == y.shape and
            error.shape in (y.shape, (2, len(y))), "invalid line coordinate/error shape")
    require(np.isfinite(x).all() and np.isfinite(y).all() and
            np.isfinite(error).all() and (error >= 0).all(), "invalid line coordinate/error values")
    down, up = (error, error) if error.ndim == 1 else error
    return zip(x, y, y - down, y + up)


def native(rgb, request, specs):
    is_single = request["template"] == "line"
    require(is_single or request["template"] == "multi-panel", "unknown native template")
    panels = [request] if is_single else request["data"]["panels"]
    line_indices = {i for i, panel in enumerate(panels) if panel["template"] == "line"}
    require(line_indices and {spec["panel"] for spec in specs} == line_indices
            and len(specs) == len(line_indices), "line panel coverage mismatch")
    failures, measured = [], []
    for spec in specs:
        idx = spec["panel"]
        crop, (x0, y0, x1, y1), xt, (ys, yi) = axis(rgb, spec)
        xs, xi = linear_scale(xt, spec["x_ticks"], 1)
        tolerance = FRACTION * abs(ys) * (y1 - y0)
        series_list = panels[idx]["data"]["series"]
        palette = spec.get("colors", NATIVE)
        used_colors = [tuple(color) for color in palette[:len(series_list)]]
        require(len(series_list) and len(used_colors) == len(set(used_colors)) == len(series_list),
                "insufficient distinct series colors")
        for series, color in zip(series_list, palette):
            mask = color_mask(crop, color, 22)
            for x, y, low, high in line_points(series):
                px, py = round((x - xi) / xs), round((y - yi) / ys)
                label = f"panel {idx} {series['name']} x={x:g}"
                # Scan the three central columns. Select the contiguous run that
                # overlaps the expected point to reject isolated legend glyphs.
                if not x0 + 2 <= px <= x1 - 2 or not y0 <= py <= y1:
                    failures.append(f"{label}: point outside detected axes")
                    continue
                columns = mask[y0:y1 + 1, px - 1:px + 2]
                spans = runs(np.flatnonzero(columns.sum(axis=1) >= 2) + y0)
                span = next((g for g in spans if g[0] - 2 <= py <= g[-1] + 2), None)
                if span is None:
                    failures.append(f"{label}: no colored mark at expected point")
                    continue
                lower, upper = ys * span[-1] + yi, ys * span[0] + yi
                measured.append({"panel": idx, "series": series["name"], "x": float(x),
                                 "lower": float(lower), "upper": float(upper), "pixels": len(span)})
                range_compare(failures, label + " PNG lower", lower, low, tolerance)
                range_compare(failures, label + " PNG upper", upper, high, tolerance)
                if high - low > 2 * tolerance and len(span) * abs(ys) <= tolerance:
                    failures.append(f"{label}: nonzero interval lacks a resolved vertical stem")
    return {"status": "fail" if failures else "pass", "failures": failures, "measured": measured}


def descriptor(path, relative):
    return {"path": relative, "sha256": sha(path), "byteLength": path.stat().st_size}


def same_blob(record, path, relative):
    require(all(record.get(key) == value for key, value in descriptor(path, relative).items()),
            f"trace digest/size/path mismatch for {relative}")


def trace(image, table, source, run_file, code_file, revision_file, kind, filename):
    run, code, rev = map(read_json, (run_file, code_file, revision_file))
    run_id, code_id = run["runId"], code["codeRevisionId"]
    execution = rev["execution"]
    doc_path = rev["image"]["path"].split("/")
    require(all(re.fullmatch(r"[\w.-]+", value) and value not in (".", "..")
                for value in (run_id, code_id, rev["revisionId"], filename)), "invalid trace identifier")
    require(run["status"] == "completed" and run["exitCode"] == 0, "execution did not complete")
    require(run_id == execution["runId"] and code_id == run["codeRevisionId"]
            == execution["codeRevisionId"], "run/code revision IDs disagree")
    require(len(doc_path) == 4 and doc_path[0] == "documents" and
            doc_path[1] not in ("", ".", "..") and doc_path[2:] == ["images", rev["revisionId"] + ".png"]
            and rev["format"] == "png" and rev["originalFilename"] == filename,
            "invalid publication image revision/path")
    run_root = f"runs/{run_id}"
    code_root = f"codes/{code_id}"
    same_blob(run["code"], code_file, f"{code_root}/code.json")
    same_blob(execution["run"], run_file, f"{run_root}/run.json")
    same_blob(execution["output"], image, f"{run_root}/outputs/{filename}")
    same_blob(rev["image"], image, "/".join(doc_path))
    outputs = {output["path"]: output for output in run["outputs"]}
    require(len(outputs) == len(run["outputs"]), "duplicate runtime outputs")
    same_blob(outputs[f"{run_root}/outputs/{filename}"], image, f"{run_root}/outputs/{filename}")
    if table is not None:
        same_blob(outputs[f"{run_root}/outputs/bias.csv"], table, f"{run_root}/outputs/bias.csv")
    if kind == "calibration":
        matches = [item["snapshot"] for item in code["inputs"] if item["originalPath"] == source.name]
        require(len(matches) == 1, "missing or duplicate expected input snapshot")
        same_blob(matches[0], source, f"{code_root}/inputs/{source.name}")
    else:
        require(code["parameters"]["_scientificRequest"] == read_json(source),
                "native request differs from saved request")
    return {"run_id": run_id, "code_revision_id": code_id, "document_id": doc_path[1],
            "revision_id": rev["revisionId"], "input_sha256": sha(source),
            "run_sha256": sha(run_file), "code_sha256": sha(code_file),
            "revision_sha256": sha(revision_file), "image_sha256": sha(image),
            "table_sha256": sha(table) if table is not None else None}


def validate_runtime(binding, receipt, package):
    require(receipt["binding"] == binding, "runtime receipt does not match captured artifacts")
    source_commit = receipt["source_commit"]
    require(re.fullmatch(r"[0-9a-f]{40}", source_commit) and
            receipt["package_sha256"] == sha(package), "invalid source commit or package hash")
    loaded, invoked = receipt["loaded"], receipt["invoked"]
    for key in ("version", "generation", "pid", "conversation_id", "package_sha256"):
        require(loaded[key] == invoked[key], f"loaded and invoked {key} disagree")
    require(loaded["package_sha256"] == receipt["package_sha256"] and
            all(isinstance(loaded[key], str) and loaded[key].strip() for key in ("version", "conversation_id")) and
            all(type(loaded[key]) is int and loaded[key] > 0 for key in ("pid", "generation")) and
            isinstance(invoked["task_id"], str) and invoked["task_id"].strip() and
            invoked["run_id"] == binding["run_id"], "invalid runtime identity or run binding")
    return {"source_commit": source_commit, "task_id": invoked["task_id"], **loaded}


def runtime_binding(binding, receipt_file, pinned_sha, package):
    raw = receipt_file.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == pinned_sha, "independent runtime receipt hash mismatch")
    return validate_runtime(binding, json.loads(raw), package)


def checked(function, *args, **kwargs):
    try:
        return function(*args, **kwargs)
    except (ValueError, KeyError, TypeError, AttributeError, IndexError, OSError, OverflowError, np.linalg.LinAlgError) as error:
        return {"status": "undetermined", "failures": [str(error)]}


def checked_trace(*args, **kwargs):
    try:
        return {"status": "pass", "binding": trace(*args, **kwargs)}
    except (ValueError, KeyError, TypeError, AttributeError, IndexError, OSError, OverflowError) as error:
        return {"status": "fail", "failures": [str(error)]}


def check_ledgers():
    tables = ROOT / "outputs/tables"
    h1 = read_json(tables / "table_H1_data.json")
    h2 = read_json(tables / "table_H2_summary.json")
    blind = read_json(tables / "blind_eval_summary.json")
    rounds = read_json(ROOT / "provenance/public_rounds_T01_T05.json")
    stages = ("round1", "no_feedback", "with_feedback")
    require(list(rounds["trials"]) == [f"T{i:02d}" for i in range(1, 6)], "expected five trials")
    require(sum(row["passed"] for row in rounds["baseline"]["scenarios"].values())
            == h1["baseline"]["public_passed"] == 5, "public baseline mismatch")
    require(blind["baseline"]["hidden_passed"] == sum(blind["baseline"]["hidden_scenarios"].values()),
            "blind baseline mismatch")
    primary, secondary = [], []
    for trial, branches in rounds["trials"].items():
        for stage, count in zip(stages, (1, 3, 3)):
            submissions = branches[stage]
            endpoint = blind["trials"][trial][stage]
            h1_endpoint = h1["trials"][trial][stage]
            require(len(submissions) == count and all(
                len(row["scenarios"]) == 8 and sum(row["scenarios"].values()) == row["public_passed"]
                for row in submissions
            ), f"{trial} {stage} round ledger mismatch")
            require(submissions[-1]["public_passed"] == h1_endpoint["public_passed"]
                    == endpoint["public_passed"], f"{trial} {stage} public endpoint mismatch")
            require(len(endpoint["hidden_scenarios"]) == 12
                    and sum(endpoint["hidden_scenarios"].values())
                    == endpoint["hidden_passed"] == h1_endpoint["hidden_passed"],
                    f"{trial} {stage} blind endpoint mismatch")
        first, no_feedback, feedback = (blind["trials"][trial][stage]["hidden_passed"]
                                        for stage in stages)
        primary.append(feedback - no_feedback)
        secondary.append(feedback - first)
    for key, gains in (("paired_primary", primary), ("paired_secondary", secondary)):
        actual = {"median": median(gains), "range": [min(gains), max(gains)],
                  "improved": sum(value > 0 for value in gains),
                  "tied": gains.count(0), "declined": sum(value < 0 for value in gains)}
        require(h1[key] == blind[key] == actual, f"{key} mismatch")

    ab, rb = h2["ab"], h2["rollback"]
    pairs = h2["figure_H2c"]["pairs"]
    require(len(pairs) == ab["complete_pairs"] == 10
            and [row["order"] for row in pairs] == ab["pair_order"]
            and ab["pair_order"].count("AB") == ab["pair_order"].count("BA") == 5,
            "activation order mismatch")
    attempts = {(row["pair"], row["path"]): row for row in ab["attempts"]}
    require(len(attempts) == len(ab["attempts"]) == 20, "activation attempt count mismatch")
    for path in ("A", "B"):
        subset = [attempts[pair["pair"], path] for pair in pairs]
        for metric, field in (("readiness_ms", "ready_ms"),
                              ("ui_first_correct_figure_ms", "ui_first_correct_figure_ms")):
            values = [row[field] for row in subset]
            require(values == [pair[path][metric] for pair in pairs], f"path {path} values mismatch")
            check_summary(values, ab["paths"][path][f"{metric}_complete_pairs"])
        for field in ("same_pid", "same_renderer_session", "session_retained"):
            require(sum(row[field] for row in subset) == ab["paths"][path][f"{field}_count"],
                    f"path {path} {field} mismatch")
    for metric in ("readiness_ms", "ui_first_correct_figure_ms"):
        check_summary([pair["A"][metric] - pair["B"][metric] for pair in pairs],
                      ab[f"a_minus_b_{metric}"])
    require(len(rb["attempts"]) == rb["denominator"] == 5
            and sum(row["success"] for row in rb["attempts"]) == rb["successes"] == 5,
            "rollback attempt count mismatch")
    check_summary([row["recovery_ms"] for row in rb["attempts"]], rb["recovery_ms"])
    require(sha(ROOT / "provenance/T02_winning_candidate_source.patch")
            == ab["approval"]["source_diff_sha256"], "selected candidate patch mismatch")
    return {"trials": len(rounds["trials"]), "paired_activations": len(pairs),
            "rollbacks": len(rb["attempts"])}


def check_summary(values, summary):
    require(len(values) == summary["n"] and all(
        math.isclose(value, recorded, abs_tol=1e-8)
        for value, recorded in zip((min(values), median(values), max(values)),
                                   (summary["range"][0], summary["median"], summary["range"][1]))
    ), "timing summary mismatch")


def selfcheck():
    fixtures = ROOT / "scripts/fixtures"
    outputs = ROOT / "outputs"
    source = ROOT / "scripts/calibration.csv"
    axes = read_json(fixtures / "phase0_axes.json")
    with TemporaryDirectory(prefix="sciforge-reference-") as temp:
        directory = Path(temp)
        generate(directory)
        reference(directory)
        require(sha(source) == sha(directory / "calibration.csv"), "synthetic input mismatch")
        result = {"calibration": checked(calibration, outputs / "phase0_calibration_baseline.png",
                                         fixtures / "phase0_bias.csv", directory / "reference.csv",
                                         source, axes["calibration"])}
    for kind in ("single", "panel"):
        request = read_json(fixtures / f"native-{kind}.json")
        result[kind] = checked(lambda: native(pixels(outputs / f"phase0_native_{kind}.png"),
                                             request, axes[kind]))
    controls = synthetic_controls()
    ok = (result["calibration"]["status"] == result["single"]["status"] == "pass"
          and result["panel"]["status"] == "fail"
          and sum("PNG" in message for message in result["panel"]["failures"]) == 4
          and controls["ok"])
    return {"ok": ok, "cases": result, "synthetic_controls": controls, "ledgers": check_ledgers(),
            "environment": {"python": platform.python_version(), "numpy": np.__version__,
                            "pillow": PIL.__version__}}


def synthetic_controls():
    request = {"template": "multi-panel", "data": {"panels": [
        {"template": "line", "data": {"series": [
            {"name": "A", "x": [1, 2], "y": [-0.6, 0.1], "error": [[0.3, 0.1], [0.1, 0.2]]},
            {"name": "B", "x": [1, 2], "y": [0.4, -0.4], "error": [[0.1, 0.2], [0.3, 0.1]]},
        ]}},
    ]}}
    spec = [{"panel": 0, "x_ticks": [1, 2], "y_ticks": [1, 0, -1]}]
    img = Image.new("RGB", (420, 330), "white")
    draw = ImageDraw.Draw(img)
    draw.line((50, 10, 50, 290), fill="black", width=2)
    draw.line((50, 290, 410, 290), fill="black", width=2)
    for y in (40, 150, 260):
        draw.line((41, y, 50, y), fill="black", width=2)
    for x in (90, 350):
        draw.line((x, 290, x, 300), fill="black", width=2)
    for series, color in zip(request["data"]["panels"][0]["data"]["series"], NATIVE):
        for x, y, low, high in line_points(series):
            px = round(90 + (x - 1) * 260)
            py, p_low, p_high = [round(150 - 110 * value) for value in (y, low, high)]
            draw.line((px, p_low, px, p_high), fill=color, width=3)
            draw.ellipse((px - 4, py - 4, px + 4, py + 4), fill=color)
    request["data"]["panels"].append(request["data"]["panels"][0])
    axes = [dict(spec[0], region=[0, 0, 0.5, 1]),
            dict(spec[0], panel=1, region=[0.5, 0, 1, 1])]
    combined = Image.new("RGB", (840, 330))
    combined.paste(img, (0, 0))
    combined.paste(img, (420, 0))
    good = native(np.asarray(combined, dtype=np.int16), request, axes)
    draw.line((88, 230, 92, 257), fill="white", width=5)
    combined.paste(img, (0, 0))
    bad = native(np.asarray(combined, dtype=np.int16), request, axes)
    isolated_failure = len(bad["failures"]) == 1 and bad["failures"][0].startswith("panel 0 A x=1 PNG lower")
    return {"ok": good["status"] == "pass" and bad["status"] == "fail" and isolated_failure,
            "asymmetric_two_series": good, "removed_lower_segment": bad}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("selfcheck")
    for kind in ("calibration", "native"):
        cmd = sub.add_parser(kind)
        for name in ("image", "source", "axes"):
            cmd.add_argument("--" + name, required=True, type=Path)
        if kind == "calibration":
            for name in ("table", "reference"):
                cmd.add_argument("--" + name, required=True, type=Path)
        for name in ("run", "code", "revision", "receipt", "package"):
            cmd.add_argument("--" + name, required=True, type=Path)
        cmd.add_argument("--receipt-sha256", required=True)
        cmd.add_argument("--output-name", default="figure.png" if kind == "native" else "calibration.png")
    args = parser.parse_args()
    kind = args.command
    if kind == "selfcheck":
        result = selfcheck()
    else:
        table = getattr(args, "table", None)
        if kind == "calibration":
            plot = checked(lambda: calibration(args.image, table, args.reference, args.source, read_json(args.axes)))
        else:
            plot = checked(lambda: native(pixels(args.image), read_json(args.source), read_json(args.axes)))
        provenance = checked_trace(args.image, table, args.source, args.run, args.code, args.revision,
                                   kind, args.output_name)
        if provenance["status"] == "pass":
            try:
                provenance["runtime"] = runtime_binding(provenance["binding"], args.receipt,
                                                        args.receipt_sha256, args.package)
            except (ValueError, KeyError, TypeError, AttributeError, OSError) as error:
                provenance.update(status="fail", failures=[str(error)])
        result = {"ok": plot["status"] == provenance["status"] == "pass",
                  "plot": plot, "trace": provenance}
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
