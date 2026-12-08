from pathlib import Path
import re

import pandas as pd
from pandas.api.types import is_object_dtype, is_string_dtype


DATA_PATH = Path(__file__).resolve().parent / "data" / "open_dataset.xlsx"


def is_label_column(column: object) -> bool:
    normalized = re.sub(r"[^a-z0-9]+", "_", str(column).casefold()).strip("_")
    return bool({"target", "label"} & set(normalized.split("_")))


def is_text_column(data: pd.Series) -> bool:
    if is_string_dtype(data.dtype) or is_object_dtype(data.dtype):
        return data.map(lambda value: isinstance(value, str)).any()
    return False


def main() -> None:
    if not DATA_PATH.is_file():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

    # The worksheet has no header row; its first row is a text record.
    dataframe = pd.read_excel(DATA_PATH, header=None, engine="openpyxl")
    dataframe.columns = ["text", "row_number"]

    print(f"Dataset: {DATA_PATH}")
    print(f"\nShape: {dataframe.shape}")
    print("\nColumns:")
    print(dataframe.columns.tolist())
    print("\nInfo:")
    dataframe.info()
    print("\nFirst 25 rows:")
    print(dataframe.head(25).to_string(index=False))

    label_columns = [
        column for column in dataframe.columns if is_label_column(column)
    ]
    if label_columns:
        for column in label_columns:
            print(f"\nValue counts for {column!r}:")
            print(dataframe[column].value_counts(dropna=False).to_string())
    else:
        print("\nNo target/label column found.")

    text_columns = [
        column
        for column in dataframe.columns
        if "text" in str(column).casefold() and is_text_column(dataframe[column])
    ]
    if not text_columns:
        text_columns = [
            column for column in dataframe.columns if is_text_column(dataframe[column])
        ]

    if text_columns:
        text_column = text_columns[0]
        sample_columns = [text_column]
        sample_columns.extend(
            column for column in label_columns if column not in sample_columns
        )
        sample = dataframe[sample_columns].sample(
            n=min(10, len(dataframe)), random_state=42
        )
        print(f"\nRandom text sample ({text_column!r}; up to 10 rows):")
        with pd.option_context("display.max_colwidth", None, "display.width", None):
            print(sample.to_string(index=False))
    else:
        print("\nNo text column found for the masking review.")


if __name__ == "__main__":
    main()
