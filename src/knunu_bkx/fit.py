import json
import logging
from pathlib import Path

import pyhf

from .model import load_model, width_token


log = logging.getLogger(__name__)
SM_ONLY_REFERENCE_WIDTH = 0.1


def fit_model(
    model,
    data,
    verbose_minuit=False,
    init_pars=None,
    fixed_params=None,
):
    pyhf.set_backend(
        "numpy",
        pyhf.optimize.minuit_optimizer(verbose=verbose_minuit, strategy=2),
    )

    best_fit, twice_nll, result = pyhf.infer.mle.fit(
        data + model.config.auxdata,
        model,
        init_pars=init_pars,
        fixed_params=fixed_params,
        return_uncertainties=True,
        return_fitted_val=True,
        return_result_obj=True,
    )

    corr = getattr(result, "corr", None)
    return {
        "best_fit": best_fit.tolist(),
        "twice_nll": float(twice_nll),
        "correlation_matrix": corr.tolist() if corr is not None else None,
    }


def sm_only_fit_inputs(model):
    init_pars = list(model.config.suggested_init())
    fixed_params = list(model.config.suggested_fixed())

    def fix(name, values):
        if name not in model.config.par_map:
            raise KeyError(f"Model has no {name} parameter")
        parameter_slice = model.config.par_slice(name)
        init_pars[parameter_slice] = values
        fixed_params[parameter_slice] = [True] * len(values)
        return values

    fixed_metadata = {
        "NPscale": fix("NPscale", [0.0]),
    }
    if "mass" in model.config.par_map:
        mass_slice = model.config.par_slice("mass")
        fixed_metadata["mass"] = fix(
            "mass", list(model.config.suggested_init()[mass_slice])
        )

    return init_pars, fixed_params, fixed_metadata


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


def fit_sm_only(model_path, output_dir, verbose_minuit=False):
    output_path = Path(output_dir) / "best_fit_sm.json"

    log.info("Loading %s for SM-only fit", model_path)
    model, data = load_model(model_path, SM_ONLY_REFERENCE_WIDTH)
    init_pars, fixed_params, fixed_metadata = sm_only_fit_inputs(model)
    results = fit_model(
        model,
        data,
        verbose_minuit=verbose_minuit,
        init_pars=init_pars,
        fixed_params=fixed_params,
    )
    results["metadata"] = {
        "model": str(Path(model_path)),
        "mode": "sm_only",
        "fixed_parameters": fixed_metadata,
        "reference_width": SM_ONLY_REFERENCE_WIDTH,
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as handle:
        json.dump(results, handle, indent=4)

    return output_path
