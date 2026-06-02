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

Run both fits:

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

Outputs are written to:

```text
results/best_fit/best_fit_01.json
results/best_fit/best_fit_05.json
```
