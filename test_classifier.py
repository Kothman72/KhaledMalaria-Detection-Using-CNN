import unittest

import numpy as np
from PIL import Image

from classifier import predict_image


class FakeModel:
    input_shape = (None, 64, 64, 3)

    def __init__(self, prediction):
        self.prediction = prediction
        self.pixels = None

    def __call__(self, pixels, training):
        self.pixels = pixels.numpy()
        return np.array([[self.prediction]])


class ClassifierTests(unittest.TestCase):
    def test_preprocessing_and_parasite_mapping(self):
        model = FakeModel(0.2)
        image = Image.new("L", (10, 20), color=128)
        label, parasite, uninfected = predict_image(model, image)
        self.assertEqual(label, "Parasite")
        self.assertAlmostEqual(parasite, 0.8)
        self.assertAlmostEqual(uninfected, 0.2)
        self.assertEqual(model.pixels.shape, (1, 64, 64, 3))
        np.testing.assert_allclose(model.pixels, 128)

    def test_threshold_maps_to_uninfected(self):
        label, parasite, uninfected = predict_image(
            FakeModel(0.5), Image.new("RGB", (4, 4))
        )
        self.assertEqual(label, "Uninfected")
        self.assertEqual((parasite, uninfected), (0.5, 0.5))

    def test_invalid_probability_is_rejected(self):
        with self.assertRaises(ValueError):
            predict_image(FakeModel(float("nan")), Image.new("RGB", (4, 4)))


if __name__ == "__main__":
    unittest.main()
