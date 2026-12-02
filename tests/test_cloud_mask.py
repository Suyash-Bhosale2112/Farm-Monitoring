import sys
import types
import unittest
from unittest.mock import patch
import numpy as np

import cloud_mask
import pipeline


class CloudMaskTests(unittest.TestCase):
    def test_predict_clear_mask_filters_cloud_and_shadow_classes(self):
        fake_pred = np.array([[[0, 1], [2, 3]]], dtype=np.int64)
        fake_module = types.SimpleNamespace(predict_from_array=lambda arr: fake_pred)
        sample = np.zeros((3, 2, 2), dtype=np.float32)

        with patch.dict(sys.modules, {"omnicloudmask": fake_module}):
            mask = cloud_mask.predict_clear_mask(sample)

        expected = np.array([[True, False], [False, False]])
        np.testing.assert_array_equal(mask, expected)

    def test_predict_clear_mask_rejects_invalid_shape(self):
        with self.assertRaises(ValueError):
            cloud_mask.predict_clear_mask(np.zeros((2, 4, 4), dtype=np.float32))

    def test_index_palettes_are_distinct_and_valid_hex(self):
        for name, cfg in pipeline.INDEX_CONFIG.items():
            self.assertGreaterEqual(len(cfg["palette"]), 7, name)
            for color in cfg["palette"]:
                self.assertRegex(color, r"^#[0-9a-fA-F]{6}$")
        self.assertNotEqual(
            pipeline.INDEX_CONFIG["NDVI"]["palette"],
            pipeline.INDEX_CONFIG["NDRE"]["palette"],
        )
        self.assertNotEqual(
            pipeline.INDEX_CONFIG["NDVI"]["palette"],
            pipeline.INDEX_CONFIG["EVI"]["palette"],
        )


if __name__ == "__main__":
    unittest.main()
