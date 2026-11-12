import os
import joblib
import pandas as pd


BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

MODEL_PATH = os.path.join(
    BASE_DIR,
    "trained_models",
    "student_performance_model.pkl"
)

model = joblib.load(MODEL_PATH)


def predict_academic_performance(input_data):
    input_df = pd.DataFrame([input_data])

    prediction = model.predict(input_df)[0]

    prediction = max(0, min(20, float(prediction)))

    return {
        "predicted_score": round(prediction, 2),
        "scale": "0-20",
        "model": "Random Forest Regressor"
    }