"""Render the Appendix H runtime workflow as vector PDF, SVG, and 600 dpi PNG."""
import argparse
from itertools import combinations
from pathlib import Path
import xml.etree.ElementTree as ET

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from PIL import Image, ImageChops

INK = "#162d3b"
NAVY = "#285779"
TEAL = "#15756e"
GRAY = "#52636f"
RUST = "#99502f"
DPI = 600
HERE = Path(__file__).resolve().parent
OUTPUT = HERE if HERE.name == "figures" else HERE.parent / "outputs/figures"


def save_figure(fig, output_dir, stem):
    """Write the publication formats and validate the layout, PNG, and SVG."""
    output_dir.mkdir(parents=True, exist_ok=True)
    fig.set_dpi(DPI)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    bounds = fig.bbox.padded(-2)
    text_boxes = []
    for label in fig.findobj(plt.Text):
        if label.get_visible() and label.get_text().strip():
            box = label.get_window_extent(renderer)
            assert bounds.contains(*box.min) and bounds.contains(*box.max), label.get_text()
            text_boxes.append((label.get_text(), box))
    for (left, a), (right, b) in combinations(text_boxes, 2):
        assert not a.overlaps(b), f"Overlapping labels: {left!r} and {right!r}"

    png = output_dir / f"{stem}.png"
    svg = output_dir / f"{stem}.svg"
    fig.savefig(png, dpi=DPI)
    fig.savefig(svg, metadata={"Date": None})
    # Embed TrueType fonts for inclusion in LaTeX manuscripts.
    with plt.rc_context({"pdf.fonttype": 42}):
        fig.savefig(output_dir / f"{stem}.pdf",
                    metadata={"CreationDate": None, "ModDate": None})
    svg_text = svg.read_text(encoding="utf-8")
    svg.write_text("\n".join(line.rstrip() for line in svg_text.splitlines()) + "\n",
                   encoding="utf-8")
    with Image.open(png) as image:
        assert all(abs(value - DPI) < .1 for value in image.info["dpi"])
        rgb = image.convert("RGB")
        assert ImageChops.difference(rgb, Image.new("RGB", image.size, "white")).getbbox()
        print(f"{stem}: {image.width} × {image.height} px at {DPI} dpi")
    with Image.open(png) as image:
        image.verify()
    root = ET.parse(svg).getroot()
    assert root.tag == "{http://www.w3.org/2000/svg}svg" and root.get("viewBox")
    assert root.findall(".//{http://www.w3.org/2000/svg}path")
    assert not root.findall(".//{http://www.w3.org/2000/svg}image")
    plt.close(fig)


def workflow():
    fig = plt.figure(figsize=(7.2, 3.86), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 7.2), ylim=(0, 3.86))
    ax.set_axis_off()

    def box(x, y, title, detail, color=NAVY, fill="#eff5fa"):
        ax.add_patch(FancyBboxPatch(
            (x, y), 2.02, .63, boxstyle="round,pad=0.025,rounding_size=0.08",
            facecolor=fill, edgecolor=color, linewidth=.8,
        ))
        ax.text(x + 1.01, y + .467, title, ha="center", va="center",
                fontsize=8.3, weight="bold", color=color)
        ax.text(x + 1.01, y + .224, detail, ha="center", va="center",
                fontsize=7.5, color=INK, linespacing=1.28)

    def arrow(start, end, color=GRAY, style="-"):
        ax.add_patch(FancyArrowPatch(
            start, end, arrowstyle="-|>", mutation_scale=9, linewidth=1,
            color=color, linestyle=style, shrinkA=0, shrinkB=0,
        ))

    left, center, right = .23, 2.59, 4.95
    upper, lower = 2.72, 1.43
    box(left, upper, "Research task", "A plotting defect emerges\nin the active session")
    box(center, upper, "Agent revision", "Edit plugin source and\nbuild the candidate locally")
    box(right, upper, "Independent acceptance", "Run automated checks on\nthe candidate", TEAL, "#eaf5f2")
    box(right, lower, "Human approval", "Authorize the package\nafter trusted signing")
    box(center, lower, "In-session activation", "Verify the signed package\nand advance the runtime version")
    box(left, lower, "Rerun the research task", "Use the active plugin and\ncomplete artifact provenance", TEAL, "#eaf5f2")
    box(center, .19, "Automatic rollback", "Block the failed activation\nand restore the stable version", RUST, "#fbf1eb")

    for start, end in (
        ((2.28, 3.035), (2.55, 3.035)), ((4.64, 3.035), (4.91, 3.035)),
        ((5.96, 2.68), (5.96, 2.10)), ((4.91, 1.745), (4.65, 1.745)),
        ((2.55, 1.745), (2.29, 1.745)),
    ):
        arrow(start, end)
    ax.text(6.07, 2.38, "Checks pass", va="center", color=TEAL, fontsize=7.6)

    ax.plot([5.96, 5.96, 3.60], [3.38, 3.58, 3.58], color=RUST, lw=1, ls="--")
    arrow((3.60, 3.58), (3.60, 3.38), RUST, "--")
    ax.text(4.78, 3.64, "Failed checks return a counterexample", ha="center",
            va="bottom", fontsize=7.5, color=RUST)
    arrow((3.60, 1.39), (3.60, .86), RUST, "--")
    ax.text(3.72, 1.15, "Activation fails", va="center", color=RUST, fontsize=7.5)
    ax.plot([2.55, 1.24], [.505, .505], color=RUST, lw=1, ls="--")
    arrow((1.24, .505), (1.24, 1.39), RUST, "--")
    ax.text(1.34, .77, "Stable version ready", va="center", color=RUST, fontsize=7.5)
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT)
    args = parser.parse_args()
    plt.rcParams.update({"font.family": "DejaVu Sans", "svg.fonttype": "path",
                         "svg.hashsalt": "sciforge-appendix-H1"})
    save_figure(workflow(), args.output_dir, "figure_H1")


if __name__ == "__main__":
    main()
