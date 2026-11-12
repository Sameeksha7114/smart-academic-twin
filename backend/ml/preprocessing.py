
from pathlib import Path
import json
import pandas as pd

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "datasets"
OUTPUT_DIR = DATASET_DIR / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MATH_FILE = DATASET_DIR / "student-mat.csv"
PORTUGUESE_FILE = DATASET_DIR / "student-por.csv"

REQUIRED_COLUMNS = [
    "G1",
    "G2",
    "G3",
    "studytime",
    "failures",
    "absences"
]


def load_student_file(file_path, subject_name):
    """Load one UCI student CSV file."""

    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {file_path}\n"
            "Check that the CSV file is inside backend/datasets."
        )

    # UCI files use semicolons as separators
    df = pd.read_csv(file_path, sep=";")

    # Remove extra spaces from column names
    df.columns = df.columns.str.strip()

    # Check important columns
    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"{file_path.name} is missing columns: "
            f"{missing_columns}"
        )

    # Add subject information
    df["subject"] = subject_name

    return df


def clean_student_data(df):
    """Clean a copy of the combined student data."""

    df = df.copy()

    original_rows = len(df)

    # Remove completely duplicated records
    duplicate_count = int(df.duplicated().sum())
    df = df.drop_duplicates().copy()

    # Convert numeric columns safely
    numeric_columns = [
        "age",
        "studytime",
        "failures",
        "absences",
        "G1",
        "G2",
        "G3"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # Identify missing values
    missing_before = {
        column: int(count)
        for column, count in df.isnull().sum().items()
    }

    # Remove records without the target grade
    df = df.dropna(subset=["G3"]).copy()

    # Keep valid final grades (0 to 20)
    df = df[
        df["G3"].between(0, 20)
    ].copy()

    # Fill missing numerical values with column medians
    for column in numeric_columns:
        if df[column].isnull().any():
            median_value = df[column].median()

            df[column] = df[column].fillna(
                median_value
            )

    # Fill missing categorical values
    categorical_columns = df.select_dtypes(
        include=["object"]
    ).columns

    for column in categorical_columns:
        df[column] = df[column].fillna(
            "Unknown"
        )

        df[column] = df[column].astype(str).str.strip()

    # Reset row numbering
    df = df.reset_index(drop=True)

    cleaning_info = {
        "original_rows": original_rows,
        "duplicates_removed": duplicate_count,
        "final_rows": len(df),
        "missing_values_before_cleaning": missing_before,
        "missing_values_after_cleaning": {
            column: int(count)
            for column, count in df.isnull().sum().items()
        }
    }

    return df, cleaning_info


def main():
    print("\nLoading student datasets...")

    math_df = load_student_file(
        MATH_FILE,
        "Mathematics"
    )

    portuguese_df = load_student_file(
        PORTUGUESE_FILE,
        "Portuguese"
    )

    print("Mathematics records:", len(math_df))
    print("Portuguese records:", len(portuguese_df))

    # Keep records as separate subject observations.
    combined_df = pd.concat(
        [math_df, portuguese_df],
        ignore_index=True
    )

    print("\nCombined dataset shape:", combined_df.shape)

    print("\nCleaning dataset...")

    cleaned_df, cleaning_info = clean_student_data(
        combined_df
    )

    # Save processed dataset
    output_file = (
        OUTPUT_DIR / "cleaned_student_performance.csv"
    )

    cleaned_df.to_csv(
        output_file,
        index=False
    )

    # Create a useful dataset summary
    summary = {
        "dataset_name": "UCI Student Performance",
        "subjects": {
            "Mathematics": len(math_df),
            "Portuguese": len(portuguese_df)
        },
        "combined_shape": list(combined_df.shape),
        "cleaned_shape": list(cleaned_df.shape),
        "columns": list(cleaned_df.columns),
        "target_column": "G3",
        "target_range": [
            float(cleaned_df["G3"].min()),
            float(cleaned_df["G3"].max())
        ],
        "subject_counts": {
            str(key): int(value)
            for key, value in
            cleaned_df["subject"].value_counts().items()
        },
        "cleaning": cleaning_info
    }

    report_file = OUTPUT_DIR / "dataset_report.json"

    with open(report_file, "w", encoding="utf-8") as file:
        json.dump(
            summary,
            file,
            indent=4
        )

    print("\nPreprocessing completed successfully!")

    print("\nFinal dataset shape:", cleaned_df.shape)

    print("\nSubject distribution:")
    print(cleaned_df["subject"].value_counts())

    print("\nMissing values after cleaning:")
    print(cleaned_df.isnull().sum())

    print("\nFinal grade statistics:")
    print(cleaned_df["G3"].describe())

    print("\nSaved files:")
    print(output_file)
    print(report_file)


if __name__ == "__main__":
    main()
