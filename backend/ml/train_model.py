
from pathlib import Path
import json

import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor, ExtraTreesRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = (
    BASE_DIR
    / "datasets"
    / "processed"
    / "cleaned_student_performance.csv"
)

MODEL_DIR = BASE_DIR / "trained_models"
REPORT_DIR = BASE_DIR / "datasets" / "processed"

MODEL_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. LOAD DATASET
# --------------------------------------------------

def load_dataset():

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            "Cleaned dataset not found. "
            "Run preprocessing.py first."
        )

    df = pd.read_csv(DATA_FILE)

    print("\nDataset loaded successfully!")
    print("Dataset shape:", df.shape)

    return df


# --------------------------------------------------
# 3. PREPARE FEATURES AND TARGET
# --------------------------------------------------

def prepare_data(df):

    target = "G3"

    if target not in df.columns:
        raise ValueError("Target column G3 is missing.")

    # Remove rows without target values
    df = df.dropna(subset=[target]).copy()

    # Exclude G1 and G2 to create an early prediction model.
    # Exclude G3 because it is the target.
    excluded_columns = ["G1", "G2", "G3"]

    feature_columns = [
        column
        for column in df.columns
        if column not in excluded_columns
    ]

    X = df[feature_columns].copy()
    y = df[target].copy()

    print("\nFeatures used:")
    print(feature_columns)

    print("\nTarget:", target)

    return X, y, feature_columns


# --------------------------------------------------
# 4. BUILD PREPROCESSING PIPELINE
# --------------------------------------------------

def create_preprocessor(X):

    numeric_features = X.select_dtypes(
        include=["number"]
    ).columns.tolist()

    categorical_features = X.select_dtypes(
        exclude=["number"]
    ).columns.tolist()

    numeric_pipeline = Pipeline(
        steps=[
            (
                "imputer",
                SimpleImputer(strategy="median")
            ),
            (
                "scaler",
                StandardScaler()
            )
        ]
    )

    categorical_pipeline = Pipeline(
        steps=[
            (
                "imputer",
                SimpleImputer(strategy="most_frequent")
            ),
            (
                "encoder",
                OneHotEncoder(handle_unknown="ignore")
            )
        ]
    )

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "numeric",
                numeric_pipeline,
                numeric_features
            ),
            (
                "categorical",
                categorical_pipeline,
                categorical_features
            )
        ]
    )

    return preprocessor


# --------------------------------------------------
# 5. DEFINE MACHINE LEARNING MODELS
# --------------------------------------------------

def get_models():

    models = {

        "Linear Regression": LinearRegression(),

        "Random Forest": RandomForestRegressor(
            n_estimators=300,
            random_state=42,
            max_depth=None,
            min_samples_split=4,
            min_samples_leaf=2,
            n_jobs=-1
        ),

        "Extra Trees": ExtraTreesRegressor(
            n_estimators=300,
            random_state=42,
            min_samples_split=4,
            min_samples_leaf=2,
            n_jobs=-1
        ),

        "Dummy Regressor": DummyRegressor(
            strategy="mean"
        )
    }

    return models


# --------------------------------------------------
# 6. EVALUATE MODELS
# --------------------------------------------------

def evaluate_models(X_train, X_test, y_train, y_test):

    results = []
    trained_pipelines = {}

    models = get_models()

    for model_name, model in models.items():

        print("\nTraining:", model_name)

        pipeline = Pipeline(
            steps=[
                (
                    "preprocessor",
                    create_preprocessor(X_train)
                ),
                (
                    "model",
                    model
                )
            ]
        )

        pipeline.fit(X_train, y_train)

        predictions = pipeline.predict(X_test)

        mae = mean_absolute_error(
            y_test,
            predictions
        )

        rmse = np.sqrt(
            mean_squared_error(
                y_test,
                predictions
            )
        )

        r2 = r2_score(
            y_test,
            predictions
        )

        results.append({
            "Model": model_name,
            "MAE": round(float(mae), 4),
            "RMSE": round(float(rmse), 4),
            "R2": round(float(r2), 4)
        })

        trained_pipelines[model_name] = pipeline

        print("MAE:", round(mae, 4))
        print("RMSE:", round(rmse, 4))
        print("R2:", round(r2, 4))

    return results, trained_pipelines


# --------------------------------------------------
# 7. SAVE BEST MODEL AND REPORT
# --------------------------------------------------

def save_results(
    results,
    trained_pipelines,
    feature_columns,
    X_train,
    X_test,
    y_test
):

    results_df = pd.DataFrame(results)

    # Select model with the lowest MAE.
    # Dummy Regressor is retained for comparison,
    # but cannot be selected as the final model.
    eligible_results = results_df[
        results_df["Model"] != "Dummy Regressor"
    ]

    best_row = eligible_results.sort_values(
        by="MAE"
    ).iloc[0]

    best_model_name = best_row["Model"]

    best_model = trained_pipelines[
        best_model_name
    ]

    model_path = (
        MODEL_DIR / "student_performance_model.pkl"
    )

    joblib.dump(
        best_model,
        model_path
    )

    # Save model metadata
    metadata = {
        "model_name": best_model_name,
        "target": "G3",
        "features": feature_columns,
        "excluded_features": ["G1", "G2"],
        "training_records": len(X_train),
        "testing_records": len(X_test),
        "evaluation": best_row.to_dict()
    }

    metadata_path = (
        MODEL_DIR / "model_metadata.json"
    )

    with open(
        metadata_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            metadata,
            file,
            indent=4
        )

    # Save comparison report
    report_path = (
        REPORT_DIR / "model_comparison.csv"
    )

    results_df.to_csv(
        report_path,
        index=False
    )

    print("\n" + "=" * 50)
    print("MODEL TRAINING COMPLETED")
    print("=" * 50)

    print("\nModel comparison:")
    print(results_df.to_string(index=False))

    print("\nSelected model:", best_model_name)

    print("\nSaved model:", model_path)
    print("Saved metadata:", metadata_path)
    print("Saved comparison:", report_path)


# --------------------------------------------------
# 8. MAIN EXECUTION
# --------------------------------------------------

def main():

    print("\nSMART ACADEMIC TWIN")
    print("ACADEMIC PERFORMANCE MODEL TRAINING")

    df = load_dataset()

    X, y, feature_columns = prepare_data(df)

    # Hold out test records for final evaluation.
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42
    )

    print("\nTraining records:", len(X_train))
    print("Testing records:", len(X_test))

    results, trained_pipelines = evaluate_models(
        X_train,
        X_test,
        y_train,
        y_test
    )

    save_results(
        results,
        trained_pipelines,
        feature_columns,
        X_train,
        X_test,
        y_test
    )


if __name__ == "__main__":
    main()
