"""Cloud masking utilities with OmniCloudMask support and GEE fallback."""

import os
import numpy as np

CLOUD_MASK_METHOD = os.environ.get("CLOUD_MASK_METHOD", "omnicloudmask").strip().lower()


def is_omnicloudmask_enabled() -> bool:
    """Return True when OmniCloudMask is configured as the masking method."""
    return CLOUD_MASK_METHOD == "omnicloudmask"


def predict_clear_mask(red_green_nir: np.ndarray) -> np.ndarray:
    """Run OmniCloudMask on a (3, H, W) [Red, Green, NIR] array.

    Returns a boolean mask where True indicates clear-sky pixels (class 0).
    Classes in OmniCloudMask:
      0 = clear, 1 = thick cloud, 2 = thin cloud, 3 = cloud shadow.
    """
    if red_green_nir.ndim != 3 or red_green_nir.shape[0] != 3:
        raise ValueError(
            f"Expected (3, H, W) [Red, Green, NIR] array, got shape {red_green_nir.shape}"
        )

    from omnicloudmask import predict_from_array

    prediction = predict_from_array(red_green_nir.astype(np.float32))
    # predict_from_array may return (1, H, W) or (H, W)
    if prediction.ndim == 3:
        prediction = prediction[0]
    return prediction == 0
