import logging
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading

from dotenv import dotenv_values
from PIL import Image, UnidentifiedImageError
import streamlit as st

from classifier import predict_image


ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "best_model.keras"
KERNEL = "kothman72yahoocom/khaledmalaria-detection-using-cnn"
LOGGER = logging.getLogger(__name__)

st.set_page_config(
    page_title="Malaria cell classifier",
    page_icon=":material/biotech:",
    layout="wide",
)


@st.cache_resource
def download_lock():
    return threading.Lock()


@st.cache_resource(max_entries=1)
def load_model(path, modified_ns):
    import tensorflow as tf

    return tf.keras.models.load_model(path, compile=False, safe_mode=True)


def failure_reason(result, env):
    output = f"{result.stdout or ''}\n{result.stderr or ''}".strip()
    if "Authentication required" in output or "401 Client Error" in output:
        if not env.get("KAGGLE_API_TOKEN") and not env.get("KAGGLE_KEY"):
            return "No Kaggle token was found. Add KAGGLE_API_TOKEN in the app's Secrets."
        return "Kaggle rejected the token. Put a current token in the app's Secrets."
    for key in ("KAGGLE_API_TOKEN", "KAGGLE_USERNAME", "KAGGLE_KEY"):
        if env.get(key):
            output = output.replace(env[key], "[hidden]")
    return output.splitlines()[-1] if output else "Kaggle gave no details."


def download_model():
    env = os.environ.copy()
    for key, value in dotenv_values(ROOT / ".env").items():
        if value is not None:
            env.setdefault(key, value)
    try:
        for key in ("KAGGLE_API_TOKEN", "KAGGLE_USERNAME", "KAGGLE_KEY"):
            if key in st.secrets and key not in env:
                env[key] = str(st.secrets[key])
    except FileNotFoundError:
        pass

    with download_lock():
        if MODEL_PATH.is_file():
            return
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            result = subprocess.run(
                [
                    sys.executable, "-m", "kaggle", "kernels", "output", KERNEL,
                    "--file-pattern", "^best_model[.]keras$", "--path", directory,
                    "--quiet",
                ],
                env=env,
                capture_output=True,
                text=True,
                timeout=300,
                check=False,
            )
            if result.returncode:
                raise RuntimeError(
                    f"Kaggle download failed (exit code {result.returncode}). "
                    f"{failure_reason(result, env)}"
                )
            downloaded = Path(directory) / MODEL_PATH.name
            if not downloaded.is_file():
                raise RuntimeError(
                    "The Kaggle notebook output did not contain best_model.keras. "
                    "Check that the checkpoint is published in its latest output."
                )
            os.replace(downloaded, MODEL_PATH)


st.title("Malaria cell classifier", icon=":material/biotech:")
st.caption("Explore a CNN classification of a single blood-cell image.")
st.warning(
    "Research and educational use only. This tool is not validated for clinical "
    "diagnosis and must not be used to make medical decisions.",
    icon=":material/warning:",
)

with st.sidebar:
    st.header("About")
    st.write("EfficientNetB0 classifies images as parasite or uninfected.")
    st.caption("Model input: RGB image, 64 × 64 pixels. Decision threshold: 0.5.")
    st.link_button(
        "View Kaggle notebook",
        "https://www.kaggle.com/code/kothman72yahoocom/khaledmalaria-detection-using-cnn",
        icon=":material/open_in_new:",
    )

if not MODEL_PATH.is_file():
    try:
        with st.spinner("Downloading the model from Kaggle..."):
            download_model()
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
        LOGGER.error("Model download failed: %s", exc)
        st.error(f"Could not download the model: {exc}")
        st.button("Try again", icon=":material/refresh:")
        st.stop()

image_column, result_column = st.columns(2, gap="large")
with image_column:
    st.subheader("1. Add a cell image")
    uploaded = st.file_uploader(
        "Upload a microscope image",
        type=["jpg", "jpeg", "png"],
        help="Choose a single blood-cell image in JPG or PNG format.",
    )
    image = None
    if uploaded is not None:
        try:
            with Image.open(uploaded) as source:
                image = source.convert("RGB")
            st.image(image, caption="Uploaded image", alt="Uploaded blood-cell image", width="stretch")
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
            st.error("This file could not be read as a valid image.")

with result_column:
    st.subheader("2. Review the result")
    st.write("Run the model to see its predicted class and scores.")
    if st.button(
        "Analyze image",
        type="primary",
        icon=":material/search:",
        disabled=image is None,
        width="stretch",
    ):
        try:
            with st.spinner("Analyzing the image..."):
                model = load_model(str(MODEL_PATH), MODEL_PATH.stat().st_mtime_ns)
                label, parasite_score, uninfected_score = predict_image(model, image)
            if label == "Parasite":
                st.warning("Model prediction: parasite", icon=":material/biotech:")
            else:
                st.info("Model prediction: uninfected", icon=":material/biotech:")
            st.metric("Parasite score", f"{parasite_score:.1%}")
            st.metric("Uninfected score", f"{uninfected_score:.1%}")
            st.caption(
                "Scores are model outputs, not a medical diagnosis or a guarantee "
                "of correctness."
            )
        except (OSError, ValueError, TypeError) as exc:
            LOGGER.exception("Image classification failed")
            st.error(f"Could not classify this image: {exc}")
