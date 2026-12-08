# Задача C: проверка гипотезы о фазах производства: парный t-критерий Стьюдента (scipy.stats.ttest_rel) по срезам worker/day/phase.
# Автор: MikR6349880. Yandex Cup 2026, пробный тур «Аналитика» (чемпионат перенесён на 2027).
# Запуск: python3 solution.py < input.txt
import io
import sys

import numpy as np
import pandas as pd
from scipy.stats import ttest_rel


FINAL_PHASE = "шлифовка и полировка"
SKETCH_PHASE = "эскиз"
DEMONSTRATION = "демонстрация"
TASK_SETUP = "постановка задачи"


def extract_features(dataframe):
    required_columns = {
        "day",
        "worker_id",
        "order_id",
        "phase",
        "activity",
        "res",
        "pay",
    }
    missing_columns = required_columns.difference(dataframe.columns)
    if missing_columns:
        return np.empty((0, 4), dtype=float)

    dataframe = dataframe.copy()
    for column in ("phase", "activity", "res"):
        dataframe[column] = (
            dataframe[column].fillna("").astype(str).str.strip().str.casefold()
        )

    if pd.api.types.is_numeric_dtype(dataframe["day"]):
        dataframe["_day"] = pd.to_numeric(dataframe["day"], errors="coerce")
    else:
        dates = pd.to_datetime(dataframe["day"], errors="coerce", utc=True)
        epoch = pd.Timestamp("1970-01-01", tz="UTC")
        dataframe["_day"] = (dates - epoch).dt.total_seconds() / 86_400

    dataframe["_pay"] = pd.to_numeric(dataframe["pay"], errors="coerce").fillna(0.0)
    features = []

    for _, order in dataframe.groupby("order_id", sort=False):
        if (order["res"] == "stop").any():
            continue

        dated_order = order.dropna(subset=["_day"])
        if dated_order.empty:
            continue

        final_demonstrations = dated_order[
            (dated_order["phase"] == FINAL_PHASE)
            & (dated_order["activity"] == DEMONSTRATION)
        ]
        if final_demonstrations.empty:
            continue
        last_final_demo = final_demonstrations.sort_values(
            "_day", kind="mergesort"
        ).iloc[-1]
        if last_final_demo["res"] != "success":
            continue

        sketch = dated_order[dated_order["phase"] == SKETCH_PHASE]
        if sketch.empty:
            continue

        total_duration = dated_order["_day"].max() - dated_order["_day"].min()
        sketch_duration = sketch["_day"].max() - sketch["_day"].min()
        remake_count = (
            (sketch["activity"] == DEMONSTRATION) & (sketch["res"] == "remake")
        ).sum()

        successful_sketch_demo_pay = sketch.loc[
            (sketch["activity"] == DEMONSTRATION) & (sketch["res"] == "success"),
            "_pay",
        ].sum()
        sketch_setup_pay = sketch.loc[
            sketch["activity"] == TASK_SETUP, "_pay"
        ].sum()
        pay_difference = successful_sketch_demo_pay - sketch_setup_pay

        features.append(
            (
                total_duration / 365.0,
                sketch_duration / 365.0,
                remake_count / 10.0,
                pay_difference / 1000.0,
            )
        )

    return np.asarray(features, dtype=float)


def main():
    input_text = sys.stdin.read()
    first_line, separator, csv_text = input_text.partition("\n")
    try:
        coefficients = np.asarray(
            [float(value) for value in first_line.split()], dtype=float
        )
    except (TypeError, ValueError, OverflowError):
        print("YES")
        return
    if coefficients.size != 4 or not np.isfinite(coefficients).all():
        print("YES")
        return
    if not separator or not csv_text.strip():
        print("YES")
        return

    try:
        dataframe = pd.read_csv(io.StringIO(csv_text))
    except (pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeError, ValueError):
        print("YES")
        return

    try:
        feature_rows = extract_features(dataframe)
    except (KeyError, TypeError, ValueError, OverflowError, pd.errors.ParserError):
        print("YES")
        return
    if len(feature_rows) < 2:
        print("YES")
        return

    y_real = feature_rows[:, 0]
    design = np.column_stack((np.ones(len(feature_rows)), feature_rows[:, 1:]))
    y_model = design @ coefficients
    if not np.isfinite(y_real).all() or not np.isfinite(y_model).all():
        print("YES")
        return

    try:
        _, p_value = ttest_rel(y_real, y_model)
    except (TypeError, ValueError, FloatingPointError):
        print("YES")
        return

    if p_value >= 0.1 or (
        np.isnan(p_value)
        and np.allclose(y_real, y_model, rtol=1e-12, atol=1e-12)
    ):
        print("YES")
        return

    candidates = []
    for coefficient_index in range(4):
        feature = design[:, coefficient_index]
        denominator = np.dot(feature, feature)
        candidate_coefficients = coefficients.copy()
        if denominator > 0:
            residual_without_coefficient = y_real - (
                y_model - coefficients[coefficient_index] * feature
            )
            candidate_coefficients[coefficient_index] = (
                np.dot(feature, residual_without_coefficient) / denominator
            )
        candidate_model = design @ candidate_coefficients
        mse = np.mean((y_real - candidate_model) ** 2)
        candidates.append((mse, coefficient_index, candidate_coefficients))

    _, coefficient_index, best_coefficients = min(candidates, key=lambda item: item[0])
    names = ("A", "B", "C", "D")
    new_value = best_coefficients[coefficient_index]
    if not np.isfinite(new_value):
        print("YES")
        return
    print(f"{names[coefficient_index]} {new_value:.10g}")


if __name__ == "__main__":
    main()
