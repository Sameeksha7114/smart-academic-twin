
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "datasets"

FILES = [
    "essential_skills.csv",
    "occupation_data.csv"
]


def inspect_file(filename):
    file_path = DATASET_DIR / filename

    print("\n" + "=" * 60)
    print("FILE:", filename)
    print("=" * 60)

    if not file_path.exists():
        print("File not found:", file_path)
        print("Please check the filename and datasets folder.")
        return

    try:
        df = pd.read_csv(
            file_path,
            sep=None,
            engine="python",
            encoding="utf-8-sig"
        )

        print("\nDataset shape:", df.shape)

        print("\nColumn names:")
        for column in df.columns:
            print("-", column)

        print("\nMissing values:")
        print(df.isnull().sum().to_string())

        print("\nFirst five records:")
        print(df.head().to_string(index=False))

    except Exception as error:
        print("Could not read this file:", error)


if __name__ == "__main__":
    for filename in FILES:
        inspect_file(filename)
