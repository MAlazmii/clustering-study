# Clustering Study

On the separated synthetic datasets, the median adjusted Rand index (ARI) was
1.0. Some k-means runs still found poor partitions. I kept every fit so those
runs stay visible.

The NumPy study compares random-start k-means, k-means++ and bisecting k-means
on three geometries. It records 225 fits, checks 150 against scikit-learn using
the same initial centres, and plots the saved results. The experiment generates
its own datasets locally.

[Clustering algorithms](clustering_study/core.py) · [Experiment runner](clustering_study/experiment.py) · [Tests](tests/) · [Validation summary](docs/validation.md)

<picture>
  <source media="(max-width: 767px)" srcset="docs/images/overlapping-kmeans-mobile.png">
  <img src="docs/images/overlapping-kmeans.png" alt="The same 600 overlapping synthetic points colored by generating group and k-means++ assignment. This fit had an adjusted Rand index of 0.714.">
</picture>

The plot uses dataset seed 11 and initialization seed 101. Colors pair fitted
clusters with the generating groups by best agreement. Crosses mark fitted
centers. [Stable release v0.1.0](https://github.com/MAlazmii/clustering-study/releases/tag/v0.1.0).

## What the recorded run shows

<details>
<summary>Compare the three synthetic geometries</summary>

![Generating groups above learned k-means++ assignments across three fixed-seed datasets, with matched axes within each column](docs/images/geometry-gallery.png)

Each column compares the same points at the same coordinate scale using the first
declared dataset and initialization seeds (11 and 101).

</details>

![Adjusted Rand and silhouette scores from all 225 fits across three generated geometries](docs/images/quality-overview.png)

Each panel contains 25 fits per method (five dataset seeds × five initialization
seeds). Dots show every fit, thick bars show the interquartile range, dark marks
show the median, and thin lines show the minimum–maximum range. Ranges describe
the observed synthetic-data fits. Repetitions share datasets.

| Geometry | Random start: median ARI | k-means++: median ARI | Bisecting: median ARI |
|---|---:|---:|---:|
| Separated | 1.000 | 1.000 | 1.000 |
| Overlapping | 0.718 | 0.727 | 0.574 |
| Stretched | 0.852 | 0.852 | 0.605 |

The overlapping and stretched cases show another limit: clusters that look
coherent can still disagree with the groups used to generate the points.
These comparisons apply to the three synthetic geometries in this experiment.

See [methods and limits](docs/methods.md), [validation status](docs/validation.md),
and the [complete result record](results/published/study.json).
All 225 fits converged; all 150 identical-start library checks matched the
custom partitions. A second full run reproduced every numerical field exactly
in the same environment; timings are excluded from that equality claim.

## Quick start

Tested locally with Python 3.11. Use a separate environment:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
LOKY_MAX_CPU_COUNT=1 MPLCONFIGDIR=/tmp/clustering-mpl python -m pytest --rootdir=. -q
python - <<'PY'
from clustering_study.core import kmeans
r = kmeans([[0.], [2.], [8.], [10.]], 2, initial=[[0.], [10.]])
print(r.centers.ravel().tolist(), r.inertia, r.converged)
PY
```

Expected: `[1.0, 9.0] 4.0 True`. The numerical core needs NumPy; the full study
uses the pinned evaluation and plotting dependencies in `requirements.txt`.

## Reproduce the study and figures

### Render the README figures

After installing `requirements.txt`, run:

```sh
python scripts/render_readme_figures.py figures-readme
```

This reads the [published study](results/published/study.json) and writes
`overlapping-kmeans.png` and `overlapping-kmeans-mobile.png` to a new directory.
It verifies the saved dataset hash and the fit's nearest-centre assignments.

### Rerun the experiment

Run from this repository's root, after committing your intended source changes:

```sh
LOKY_MAX_CPU_COUNT=1 MPLCONFIGDIR=/tmp/clustering-mpl python -m clustering_study.experiment run results/my-study
LOKY_MAX_CPU_COUNT=1 MPLCONFIGDIR=/tmp/clustering-mpl python -m clustering_study.experiment verify results/my-study
LOKY_MAX_CPU_COUNT=1 MPLCONFIGDIR=/tmp/clustering-mpl python scripts/plot_results.py results/my-study figures-my-study
```

To compare a second full run, use
`python scripts/compare_runs.py results/my-study results/my-study-repeat`.
The comparison verifies both records, then checks inputs and every numerical
fit field while excluding elapsed times.

Both output directories must be new. A Git checkout is required for source
provenance; an extracted source ZIP alone cannot supply the commit identity.
The runner stores whether the checkout was clean. Only a clean run should be
curated for publication. Verification reruns the algorithms and library checks,
checks source and input hashes, recomputes metrics and rejects incomplete
records. This verifies the numerical results and recorded hashes. Elapsed
times are retained for reference and are not independently reproduced.

The experiment runs 225 custom fits and 150 identical-start scikit-learn reference
fits. Verification replays them. Library thread pools are limited to one; no cloud
or GPU calls occur. The default study uses 600 points and k=3.

The geometry gallery always uses the first declared dataset and initialization
seeds. The quality figure includes every planned fit.

## Numerical contract

`kmeans(X, k, seed=0, init='plus', initial=None, max_iter=300)` returns centres,
nearest-centre labels, inertia, iteration count, convergence and update history.
`bisect(X, k, seed=0, max_iter=300)` returns hierarchical leaf membership;
its labels need not be globally nearest to the final leaf centres.

Inputs must be finite real matrices with 1–10,000 rows, 1–64 features and
1 ≤ k ≤ min(64, distinct observations). Coordinates must be zero or have
magnitude between 1e-100 and 1e6. Unsupported scales fail explicitly to avoid
squared-distance underflow. Seeds are integers 0…2³²−1; iteration limits 1…10,000.
Booleans are not accepted as integer parameters. Inputs and global random state
are preserved. See [the precise algorithm](docs/methods.md).

## Validation and scope

Local tests cover analytical expectations, library agreement, duplicates, empty
clusters, invalid inputs, iteration exhaustion, reproducibility, saved-record
corruption and interrupted completion. The [Linux CPU workflow](https://github.com/MAlazmii/clustering-study/actions/workflows/checks.yml)
runs the tests, two complete studies, numerical comparison and figure generation
on Ubuntu 24.04 with Python 3.11. Inspect the run for the exact commit you intend
to use; the committed study remains the original Mac measurement record.

This educational implementation is designed for small reproducible studies. It
is not a scalable production estimator, a GPU benchmark, or a model trained on
real-world data. Silhouette evaluation uses pairwise distances; the study runner
therefore caps datasets at 2,000 points.

## Ownership and contribution

[MIT license](LICENSE). The algorithms and runner are independently written from
mathematical definitions. Original coursework, assignment PDFs, provided datasets
and recovered supercomputer archives are not copied or modified. Library
implementations are used as dependencies and references under their own licenses.
See [provenance](docs/provenance.md) and [contributing](CONTRIBUTING.md).
