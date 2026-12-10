"""Render the README figures from the checked-in synthetic clustering study."""

import argparse
import hashlib
import itertools
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


STUDY_DIR = Path(__file__).resolve().parents[1] / "results" / "published"


def clustering_case(study_dir):
    study = json.loads((study_dir / "study.json").read_text(encoding="utf-8"))
    dataset = next(row for row in study["datasets"] if (row["case"], row["seed"]) == ("overlap", 11))
    run = next(row for row in study["runs"] if
               (row["case"], row["dataset_seed"], row["init_seed"], row["method"]) == ("overlap", 11, 101, "plus"))
    dataset_path = study_dir / dataset["file"]
    if hashlib.sha256(dataset_path.read_bytes()).hexdigest() != dataset["sha256"]:
        raise ValueError("Dataset hash disagrees with the study record")
    with np.load(dataset_path, allow_pickle=False) as values:
        points, groups = values["x"], values["y"]
    assignments, centers = np.asarray(run["labels"]), np.asarray(run["centers"])
    if (
        points.shape != (600, 2)
        or groups.shape != (600,)
        or centers.shape != (3, 2)
        or not run["converged"]
    ):
        raise ValueError("Expected the saved, converged fit on 600 points")
    if not np.all(np.isfinite(points)) or not np.all(np.isfinite(centers)):
        raise ValueError("Expected finite point and centre coordinates")
    nearest = np.argmin(np.sum((points[:, None, :] - centers[None, :, :]) ** 2, axis=2), axis=1)
    if not np.array_equal(assignments, nearest):
        raise ValueError("Saved assignments do not match the fitted centres")

    # Match the fitted colours to generating groups without changing any assignments.
    order = max(itertools.permutations(range(3)),
                key=lambda perm: np.count_nonzero(np.asarray(perm)[assignments] == groups))
    return points, groups, np.asarray(order)[assignments], centers, run["ari"]


def draw_wide(data, output):
    points, groups, assignments, centers, ari = data
    background, ink, muted = "#fbf3e7", "#312924", "#635449"
    colors = np.array(["#00796e", "#b64731", "#7255a0"])
    figure = plt.figure(figsize=(10, 5.4), dpi=100, facecolor=background)
    figure.text(.046, .855, "Clustering overlapping points", color=ink,
                fontfamily="DejaVu Serif", fontsize=31, weight="bold")
    figure.text(.048, .775, "600 synthetic points  ·  same coordinates in both panels",
                color=muted, fontsize=16)

    for left, label, colors_by_point in [(.104, "Generating groups", colors[groups]),
                                         (.566, "k-means++ assignments", colors[assignments])]:
        axes = figure.add_axes([left, .171, .331, .52], facecolor=background)
        axes.scatter(*points.T, c=colors_by_point, s=17, alpha=.72, linewidths=0, zorder=2)
        if left > .5:
            axes.scatter(*centers.T, marker="x", s=80, c=ink, linewidths=2.4, zorder=3)
        axes.set_aspect("equal", adjustable="box")
        axes.set_xlim(-11, 11)
        axes.set_ylim(-10, 10)
        axes.set_xticks([-10, -5, 0, 5, 10])
        axes.set_yticks([-10, -5, 0, 5, 10])
        axes.set_title(label, color=ink, fontsize=17, pad=9)
        axes.tick_params(colors=muted, labelsize=12, length=2.5)
        axes.grid(color="#e5d8c8", linewidth=.8)
        for side in ("right", "top"):
            axes.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            axes.spines[side].set_color("#a68e79")

    figure.text(.048, .055, f"Adjusted Rand index {ari:.3f}  ·  × marks a fitted centre",
                color=muted, fontsize=16)
    figure.savefig(output, facecolor=background, metadata={"Software": None})
    plt.close(figure)


def draw_mobile(data, output):
    points, groups, assignments, centers, ari = data
    background, ink, muted = "#fbf3e7", "#302720", "#625449"
    colors = np.asarray(["#08796f", "#b9432b", "#7350a0"])
    figure = plt.figure(figsize=(7.2, 5.3), dpi=100, facecolor=background)
    figure.text(.058, .892, "Clustering overlapping points", color=ink, fontsize=27,
                fontfamily="DejaVu Serif", weight="bold")
    figure.text(.061, .817, "600 synthetic points · Same positions and scale",
                color=muted, fontsize=17)

    for left, label, point_groups in ((.058, "Generating groups", groups),
                                      (.521, "k-means++ fit", assignments)):
        axes = figure.add_axes([left, .160, .420, .525], facecolor=background)
        axes.set_title(label, loc="center", color=ink, fontsize=19, pad=12, weight="semibold")
        axes.scatter(*points.T, c=colors[point_groups], s=14, alpha=.75, linewidths=0, zorder=2)
        if left > .5:
            axes.scatter(*centers.T, marker="x", s=94, c=ink, linewidths=2.2, zorder=3)
        axes.axhline(0, linewidth=.8, color="#d8cab7", zorder=0)
        axes.axvline(0, linewidth=.8, color="#d8cab7", zorder=0)
        axes.set_xlim(-11, 11)
        axes.set_ylim(-10, 10)
        axes.set_aspect("equal", adjustable="box")
        axes.set_xticks([])
        axes.set_yticks([])
        for spine in axes.spines.values():
            spine.set_color("#d8cab7")

    figure.text(.061, .054, f"Adjusted Rand index {ari:.3f}   ·   × fitted centre",
                color=ink, fontsize=17)
    figure.savefig(output, metadata={"Software": None})
    plt.close(figure)


def draw_readme(data, output):
    points, groups, assignments, centers, ari = data
    paper, ink, muted = "#faf7ee", "#302923", "#585045"
    colors = np.asarray(["#09756b", "#ae432c", "#695093"])
    figure = plt.figure(figsize=(9, 6.75), dpi=100, facecolor=paper)
    figure.text(.075, .895, "Clustering overlapping points", color=ink,
                fontsize=31, fontfamily="DejaVu Serif", weight="bold")
    figure.text(.077, .818, "600 synthetic points · Same coordinates and scale",
                color=muted, fontsize=20)

    for left, label, point_groups, show_centers in (
        (.073, "Generating groups", groups, False),
        (.530, "k-means++ fit", assignments, True),
    ):
        axes = figure.add_axes([left, .205, .400, .533], facecolor=paper)
        axes.set_title(label, loc="left", color=ink, fontsize=22, pad=12, weight="semibold")
        axes.scatter(*points.T, c=colors[point_groups], s=20, alpha=.75, linewidths=0, zorder=2)
        if show_centers:
            axes.scatter(*centers.T, marker="x", s=105, c=ink, linewidths=2.5, zorder=3)
        axes.axhline(0, linewidth=.9, color="#d7cbbc", zorder=0)
        axes.axvline(0, linewidth=.9, color="#d7cbbc", zorder=0)
        axes.set_xlim(-11, 11)
        axes.set_ylim(-11, 11)
        axes.set_aspect("equal", adjustable="box")
        axes.set_xticks([])
        axes.set_yticks([])
        for spine in axes.spines.values():
            spine.set_color("#c8bcab")

    figure.text(.077, .092, f"Adjusted Rand index {ari:.3f}  ·  × fitted centre",
                color=ink, fontsize=22)
    figure.savefig(output, facecolor=paper, metadata={"Software": None})
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_directory", type=Path, help="New directory for the three PNGs")
    args = parser.parse_args()
    data = clustering_case(STUDY_DIR)
    try:
        args.output_directory.mkdir(parents=True)
    except FileExistsError:
        parser.error(f"output directory already exists: {args.output_directory}")
    with plt.style.context("default"):
        draw_wide(data, args.output_directory / "overlapping-kmeans.png")
        draw_mobile(data, args.output_directory / "overlapping-kmeans-mobile.png")
        draw_readme(data, args.output_directory / "kmeans-readme.png")


if __name__ == "__main__":
    main()
