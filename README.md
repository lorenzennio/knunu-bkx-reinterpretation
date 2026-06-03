# BKX Reinterpretation

Minimal starting point for fitting the serialized BKX SM model at two fixed
widths:

- `Gamma_X = 0.1 GeV`
- `Gamma_X = 0.5 GeV`

The canonical model artifact is:

```text
models/knunu_model_bkx.json
```

## Environment

Use a plain virtual environment with Python 3.9 or newer:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -U pip
python -m pip install -e .
```

Or use pixi:

```bash
pixi install
```

## Fitting

Run all fits:

```bash
python scripts/fit.py
```

With pixi:

```bash
pixi run fit
```

Run one width:

```bash
python scripts/fit.py --width 0.1
python scripts/fit.py --width 0.5
```

Run only the SM-only hypothesis, fixing the BKX contribution to zero:

```bash
python scripts/fit.py --sm-only
```

Outputs are written to:

```text
results/best_fit/best_fit_01.json
results/best_fit/best_fit_05.json
results/best_fit/best_fit_sm.json
```

## Posterior Samples

Reproduce the two-width posterior sample plot from the copied ArviZ JSON files:

```bash
python scripts/plot_samples.py
```

With pixi:

```bash
pixi run plot-samples
```

The script reads:

```text
results/samples/post_data_sm01.json
results/samples/post_data_sm05.json
results/samples/MAP_sm01.json
```

and writes:

```text
plots/362fb-dm-SM_two_widths.pdf
```
