from pathlib import Path

from redist import modifier

from .theory import alt_pred, null_pred


SUPPORTED_WIDTHS = {
    0.1: "01",
    0.5: "05",
}


def width_token(width):
    try:
        return SUPPORTED_WIDTHS[float(width)]
    except KeyError as exc:
        supported = ", ".join(str(width) for width in SUPPORTED_WIDTHS)
        raise ValueError(f"Unsupported width {width}. Choose one of: {supported}") from exc


def load_model(model_path, width):
    model_path = Path(model_path)
    null = null_pred()
    alt = alt_pred(width=float(width))

    model, cmods, data_yields = modifier.load(
        model_path,
        alt.distribution,
        null.distribution,
        return_data=True,
        return_modifier=True,
        poi_name=None,
    )

    for cmod in cmods:
        cmod.allow_negative_weights = True

    return model, data_yields

