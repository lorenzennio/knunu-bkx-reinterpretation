import json
import logging
from pathlib import Path

import numpy as np
import pyhf

from .model import load_model, width_token


log = logging.getLogger(__name__)


def best_fit_by_parameter(best_fit, parameter_names):
    best_fit = np.asarray(best_fit)
    parameter_names = list(parameter_names)

    if best_fit.shape[0] != len(parameter_names):
        raise ValueError(
            f"Best-fit result has {best_fit.shape[0]} entries, "
            f"but model has {len(parameter_names)} parameters"
        )

    if best_fit.ndim == 1:
        return {
            name: {"value": float(value)}
            for name, value in zip(parameter_names, best_fit)
        }

    if best_fit.ndim == 2 and best_fit.shape[1] == 2:
        return {
            name: {
                "value": float(value),
                "uncertainty": float(uncertainty),
            }
            for name, (value, uncertainty) in zip(parameter_names, best_fit)
        }

    raise ValueError(f"Unsupported best-fit result shape: {best_fit.shape}")


def fit_model(model, data, verbose_minuit=False):
    pyhf.set_backend(
        "numpy",
        pyhf.optimize.minuit_optimizer(verbose=verbose_minuit, strategy=2),
    )

    best_fit, twice_nll, result = pyhf.infer.mle.fit(
        data + model.config.auxdata,
        model,
        return_uncertainties=True,
        return_fitted_val=True,
        return_result_obj=True,
    )

    corr = getattr(result, "corr", None)
    parameter_names = model.config.par_names
    return {
        "best_fit": best_fit_by_parameter(best_fit, parameter_names),
        "parameter_order": list(parameter_names),
        "twice_nll": float(twice_nll),
        "correlation_matrix": corr.tolist() if corr is not None else None,
    }


def fit_width(model_path, width, output_dir, verbose_minuit=False):
    token = width_token(width)
    output_path = Path(output_dir) / f"best_fit_{token}.json"

    log.info("Loading %s with Gamma_X=%s GeV", model_path, width)
    model, data = load_model(model_path, width)
    results = fit_model(model, data, verbose_minuit=verbose_minuit)
    results["metadata"] = {
        "model": str(Path(model_path)),
        "width": float(width),
        "mode": f"sm{token}",
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as handle:
        json.dump(results, handle, indent=4)

    return output_path
