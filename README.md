# Malaria cell classifier

An educational Streamlit app for exploring a malaria blood-cell classifier trained
in the [Kaggle notebook](https://www.kaggle.com/code/kothman72yahoocom/khaledmalaria-detection-using-cnn).
It is **not a medical device** and must not be used for diagnosis or treatment.

## About malaria

Malaria is an infectious disease caused by Plasmodium parasites and transmitted
through infected mosquitoes. Symptoms include fever, chills, headache, and
fatigue. Early diagnosis and treatment are essential to prevent severe
complications.

## Project flow

1. The notebook loads the malaria image dataset and creates training and
   validation sets. Its training images are resized to 64 × 64 RGB pixels.
2. An EfficientNetB0 backbone and binary classification head are trained in two
   stages. The best fine-tuning checkpoint by validation AUC is saved as
   `best_model.keras` in the Kaggle notebook output.
3. The app downloads that checkpoint from Kaggle when it is missing, then loads
   and caches it. Only load model files from a source you trust.
4. The user uploads a JPG or PNG blood-cell image. The app converts it to RGB
   and resizes it to the model's input size, keeping pixel values in the 0–255
   range; normalization is already part of EfficientNet.
5. The sigmoid output is the score for class 1, **Uninfected**. Class 0 is
   **Parasite**. The app applies the notebook's prediction threshold of 0.5 and
   displays both class scores. These scores are not clinical probabilities.

The notebook also computes an F1-based validation threshold, but its final
prediction example uses 0.5. Its evaluation of the in-memory model should not
be assumed to be the exact performance of the saved checkpoint.

## Run locally

Use Python 3.11–3.13 and install dependencies in a virtual environment:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The Kaggle checkpoint is not committed to the project. If it is not already
present beside `app.py`, the app offers a **Download model from Kaggle** button.
Use Kaggle's account settings to create an API token, then set it locally in an
untracked `.env` file:

```text
KAGGLE_API_TOKEN=your_kaggle_api_token
```

Alternatively, Kaggle's supported `KAGGLE_USERNAME` and `KAGGLE_KEY`
environment variables or local Kaggle credentials file can be used. The account
must have access to the notebook output. Never commit or share credentials.

## Deploy on Streamlit Community Cloud

1. Push the project files to a GitHub repository; do not commit `.env` or
   `.streamlit/secrets.toml`. The model is also ignored by Git.
2. Create an app on Streamlit Community Cloud with `app.py` as the entry point
   and `requirements.txt` in the repository root.
3. In the app's advanced settings, add the Kaggle token to **Secrets**:

   ```toml
   KAGGLE_API_TOKEN = "your_kaggle_api_token"
   ```

4. Deploy the app and use **Download model from Kaggle** on the first run. The
   model must remain published in the notebook's latest output. Streamlit Cloud
   storage is ephemeral, so the download may be needed again after a restart.
   The token is used server-side and must never be pasted into the app UI.