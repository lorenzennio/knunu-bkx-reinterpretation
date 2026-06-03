#!/usr/bin/env python
import argparse
import logging
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

SUPPORTED_WIDTHS = (0.1, 0.5)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Fit the serialized BKX SM model for Gamma_X=0.1 and/or 0.5 GeV."
    )
    parser.add_argument(
        "--model",
        type=Path,
        default=ROOT / "models" / "knunu_model_bkx.json",
        help="Serialized redist/pyhf BKX SM model.",
    )
    parser.add_argument(
        "--width",
        dest="widths",
        action="append",
        type=float,
        choices=tuple(SUPPORTED_WIDTHS),
        help="Width to fit. Repeat to fit multiple widths. Defaults to both.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "results" / "best_fit",
        help="Directory for best-fit JSON files.",
    )
    parser.add_argument(
        "--verbose-minuit",
        action="store_true",
        help="Print Minuit optimizer output.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    widths = args.widths if args.widths is not None else list(SUPPORTED_WIDTHS)
    from knunu_bkx.fit import fit_width

    for width in widths:
        output_path = fit_width(
            args.model,
            width,
            args.output_dir,
            verbose_minuit=args.verbose_minuit,
        )
        print(f"Saved {output_path}")


if __name__ == "__main__":
    main()
