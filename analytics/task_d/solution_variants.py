from fractions import Fraction
from pathlib import Path

import pandas as pd


INFLATION = Fraction(107, 100)
MONTHS_PER_YEAR = 12
HISTORY_YEARS = 3
VARIANTS = ("A", "B", "C", "D", "E", "F", "G")


def _fraction(value):
    if pd.isna(value):
        return None
    try:
        return Fraction(str(value))
    except (ValueError, ZeroDivisionError, TypeError, OverflowError):
        return None


def _sale_prices(prices, iterative):
    if not prices:
        return []
    if not iterative:
        mean_price = sum(prices, Fraction(0)) / len(prices)
        return [price for price in prices if price >= mean_price / 2]

    active = list(range(len(prices)))
    while True:
        removed = []
        for index in active:
            other_count = len(active) - 1
            if not other_count:
                continue
            other_mean = sum(
                (prices[other] for other in active if other != index), Fraction(0)
            ) / other_count
            if prices[index] < other_mean / 2:
                removed.append(index)
        if not removed:
            break
        removed_set = set(removed)
        active = [index for index in active if index not in removed_set]
    return [prices[index] for index in active]


def solve(dataframe, variant="base"):
    if variant not in ("base",) + VARIANTS:
        raise ValueError("Unknown variant: {}".format(variant))
    required_columns = {"month", "name", "price"}
    if not required_columns.issubset(dataframe.columns):
        return []

    data = dataframe.loc[:, ["month", "name", "price"]].copy()
    if variant == "G":
        data = data.drop_duplicates()
        parsed_prices = data["price"].map(_fraction)
        data = data.loc[parsed_prices.notna() & parsed_prices.ne(Fraction(0))].copy()
        data["price"] = parsed_prices.loc[data.index]
        data["name"] = data["name"].map(
            lambda value: value.strip() if isinstance(value, str) else value
        )

    month_prices = {}
    transaction_counts = {}
    first_sale = {}
    for month_value, name_value, price_value in data.itertuples(
        index=False, name=None
    ):
        month = _fraction(month_value)
        if month is None or month.denominator != 1 or pd.isna(name_value):
            continue
        month = month.numerator
        name = str(name_value)
        first_sale[name] = min(first_sale.get(name, month), month)
        key = (name, month)
        transaction_counts[key] = transaction_counts.get(key, 0) + 1
        prices = month_prices.setdefault(key, [])
        price = _fraction(price_value)
        if price is not None:
            prices.append(price)

    if not month_prices:
        return []
    max_month = max(month for _, month in month_prices)
    product_names = list(
        dict.fromkeys(
            name
            for name, month in month_prices
            if max_month - 11 <= month <= max_month
        )
    )

    regular_prices = {
        key: _sale_prices(prices, variant == "F")
        for key, prices in month_prices.items()
    }
    regular_means = {
        key: sum(prices, Fraction(0)) / len(prices)
        for key, prices in regular_prices.items()
        if prices
    }

    results = []
    for name in product_names:
        for forecast_month in range(1, MONTHS_PER_YEAR + 1):
            volumes = []
            prices_for_plan = []
            for years_back in range(1, HISTORY_YEARS + 1):
                historical_month = max_month - 12 * years_back + forecast_month
                if historical_month < first_sale[name]:
                    continue

                key = (name, historical_month)
                count = transaction_counts.get(key, 0)
                regular_mean = regular_means.get(key)
                inflation_exponent = years_back - (1 if variant == "E" else 0)
                inflation_factor = INFLATION ** inflation_exponent
                regular_for_month = regular_prices.get(key, [])

                if count and regular_mean is not None:
                    volumes.append(regular_mean * count * inflation_factor)
                    prices_for_plan.extend(
                        price * inflation_factor for price in regular_for_month
                    )
                elif variant != "D":
                    volumes.append(Fraction(0))

            if prices_for_plan:
                percentile_index = (9 * len(prices_for_plan) - 1) // 10
                raw_price = sorted(prices_for_plan)[percentile_index]
                plan_price = int(raw_price)
                if plan_price < 0:
                    plan_price = 0
                    raw_price = Fraction(0)
            else:
                raw_price = Fraction(0)
                plan_price = 0

            if plan_price == 0:
                quantity = 0
            else:
                market_volume = (
                    sum(volumes, Fraction(0)) / len(volumes) if volumes else Fraction(0)
                )
                divisor = raw_price if variant == "C" else Fraction(plan_price)
                target_quantity = (
                    market_volume * Fraction(1, 50) * forecast_month / divisor
                    if divisor
                    else Fraction(0)
                )
                if variant == "A":
                    quantity = round(target_quantity)
                elif variant == "B":
                    quantity = target_quantity.numerator // target_quantity.denominator
                else:
                    quantity = (
                        target_quantity.numerator + target_quantity.denominator - 1
                    ) // target_quantity.denominator

            results.append(
                "{} {} {} {}".format(
                    name, forecast_month, plan_price, max(0, quantity)
                )
            )
    return results


def main():
    root = Path(__file__).resolve().parent
    dataframe = pd.read_excel(root / "data" / "data.xlsx")
    for variant in VARIANTS:
        output = solve(dataframe, variant)
        (root / "output_{}.txt".format(variant)).write_text(
            "\n".join(output), encoding="utf-8"
        )


if __name__ == "__main__":
    main()
