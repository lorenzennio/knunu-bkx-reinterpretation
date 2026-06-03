#!/usr/bin/env python3
"""Reproduce the two-width posterior sample plot from the original notebook."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path("/tmp") / "matplotlib-cache"))

import matplotlib

matplotlib.use("Agg")

import scipy.signal as scipy_signal

if not hasattr(scipy_signal, "gaussian"):
    from scipy.signal.windows import gaussian

    scipy_signal.gaussian = gaussian

import arviz as az
import corner
import matplotlib.lines as mlines
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.legend_handler import HandlerTuple
from redist import plot

plot.set_style()


DEFAULT_SAMPLE_DIR = Path("results/samples")
DEFAULT_OUTPUT = Path("plots/marginal-posterior.pdf")


def load_samples(sample_dir: Path):
    post_data_sm01 = az.from_json(sample_dir / "post_data_sm01.json")
    post_data_sm05 = az.from_json(sample_dir / "post_data_sm05.json")

    with (sample_dir / "MAP_sm01.json").open() as handle:
        map_values = json.load(handle)

    return post_data_sm01, post_data_sm05, map_values


def make_plot(post_data_sm01, post_data_sm05, map_values: dict, output: Path) -> None:
    labels = [r"$\mu_{X}$", r"$m_X~[\mathrm{GeV}]$", r"$\Gamma_X~[\mathrm{GeV}]$"]

    ranges = {
        "10": [(0, 28), (1.6, 3.2)],
        "05": [(0, 28), (1.6, 3.2)],
        "01": [(0, 28), (1.6, 3.2)],
    }

    fig = corner.corner(
        post_data_sm05.posterior,
        var_names=["NPscale", "mass"],
        bins=40,
        levels=(0.68, 0.95),
        range=ranges["10"],
        smooth=1.5,
        labels=labels,
        color="C0",
        plot_datapoints=False,
        hist_kwargs={"density": True},
        rotate_tick_labels=False,
    )

    fig = corner.corner(
        post_data_sm01.posterior,
        var_names=["NPscale", "mass"],
        bins=40,
        levels=(0.68, 0.95),
        range=ranges["10"],
        smooth=1.0,
        labels=labels,
        color="C2",
        plot_datapoints=False,
        hist_kwargs={"density": True},
        rotate_tick_labels=False,
        fig=fig,
    )

    ndim = 2
    axes = np.array(fig.axes).reshape((ndim, ndim))

    map_wcs = [map_values["NPscale"][0], map_values["mass"][0]]
    for i in range(ndim):
        ax = axes[i, i]
        ax.axvline(map_wcs[i], color="C1", label="Mode", linestyle="-.")

    corner.overplot_points(fig, [map_wcs] * len(labels), color="C1", label="MAP", marker="x")

    fig.legend(
        handles=[
            mlines.Line2D([], [], color="C0", label=r"$\Gamma_X = 0.5~\mathrm{GeV}$"),
            mlines.Line2D([], [], color="C2", label=r"$\Gamma_X = 0.1~\mathrm{GeV}$"),
            (fig.axes[0].get_legend_handles_labels()[0][0], fig.axes[2].get_legend_handles_labels()[0][0]),
        ],
        labels=[
            r"$\Gamma_X = 0.5~\mathrm{GeV}$",
            r"$\Gamma_X = 0.1~\mathrm{GeV}$",
            r"Mode $\Gamma_X = 0.1~\mathrm{GeV}$",
        ],
        loc="upper right",
        bbox_to_anchor=(1.05, 0.95),
        handler_map={tuple: HandlerTuple(ndivide=None)},
    )

    output.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output, bbox_inches="tight")
    plt.close(fig)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Reproduce the two-width posterior sample plot.")
    parser.add_argument("--sample-dir", type=Path, default=DEFAULT_SAMPLE_DIR)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    post_data_sm01, post_data_sm05, map_values = load_samples(args.sample_dir)
    make_plot(post_data_sm01, post_data_sm05, map_values, args.output)

    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
