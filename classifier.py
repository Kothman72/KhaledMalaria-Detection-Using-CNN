import math

import numpy as np
import tensorflow as tf


def predict_image(model, image):
    """Apply the notebook's inference preprocessing and binary class mapping."""
    height, width = model.input_shape[1:3]
    if height is None or width is None or model.input_shape[-1] != 3:
        raise ValueError("The model must accept fixed-size RGB images.")

    pixels = tf.convert_to_tensor(np.asarray(image.convert("RGB")), dtype=tf.float32)
    pixels = tf.image.resize(pixels, (height, width))
    prediction = np.asarray(model(tf.expand_dims(pixels, 0), training=False))
    if prediction.shape != (1, 1):
        raise ValueError("The model must produce one binary score per image.")
    uninfected_score = float(prediction[0, 0])
    if not math.isfinite(uninfected_score) or not 0 <= uninfected_score <= 1:
        raise ValueError("The model returned an invalid probability.")

    label = "Uninfected" if uninfected_score >= 0.5 else "Parasite"
    return label, 1 - uninfected_score, uninfected_score
