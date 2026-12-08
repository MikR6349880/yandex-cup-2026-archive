# Задача D: точный прогноз цен на дробях (fractions.Fraction): инфляция 107/100, доля месяца прогноза 1/50, история 3 года.
# Автор: MikR6349880. Yandex Cup 2026, пробный тур «Аналитика» (чемпионат перенесён на 2027).
# Запуск: python3 solution.py < input.txt
import sys
from fractions import Fraction

import pandas as pd


INFLATION = Fraction(107, 100)
FORECAST_MONTH_SHARE = Fraction(1, 50)
MONTHS_PER_YEAR = 12
HISTORY_YEARS = 3


def as_fraction(value):
    if pd.isna(value):
        return None
    try:
        return Fraction(str(value))
    except (ValueError, ZeroDivisionError, TypeError, OverflowError):
        return None


def solve(dataframe):
    required_columns = {"month", "name", "price"}
    if not required_columns.issubset(dataframe.columns):
        return []

    monthly_prices = {}
    transaction_counts = {}
    first_sale_month = {}
    for month_value, name_value, price_value in dataframe[
        ["month", "name", "price"]
    ].itertuples(index=False, name=None):
        month = as_fraction(month_value)
        if month is None or month.denominator != 1 or pd.isna(name_value):
            continue
        month = month.numerator
        name = str(name_value)
        first_sale_month[name] = min(first_sale_month.get(name, month), month)
        key = (name, month)
        prices = monthly_prices.setdefault(key, [])
        transaction_counts[key] = transaction_counts.get(key, 0) + 1
        price = as_fraction(price_value)
        if price is not None:
            prices.append(price)

    if not first_sale_month:
        return []

    max_month = max(month for _, month in monthly_prices) if monthly_prices else None
    if max_month is None:
        return []
    recent_start = max_month - (MONTHS_PER_YEAR - 1)
    product_names = list(
        dict.fromkeys(
            name
            for name, month in monthly_prices
            if recent_start <= month <= max_month
        )
    )
    if not product_names:
        return []

    regular_prices = {}
    for key, prices in monthly_prices.items():
        if not prices:
            continue
        mean_price = sum(prices, Fraction(0)) / len(prices)
        regular_prices[key] = [
            price for price in prices if price >= mean_price / 2
        ]
    regular_price_means = {
        key: sum(prices, Fraction(0)) / len(prices)
        for key, prices in regular_prices.items()
        if prices
    }

    results = []
    for name in product_names:
        for forecast_month in range(1, MONTHS_PER_YEAR + 1):
            inflated_market_volumes = []
            inflated_regular_prices = []

            for years_back in range(1, HISTORY_YEARS + 1):
                historical_month = (
                    max_month - MONTHS_PER_YEAR * years_back + forecast_month
                )
                if historical_month < first_sale_month[name]:
                    continue

                key = (name, historical_month)
                transaction_count = transaction_counts.get(key, 0)
                inflation_factor = INFLATION ** years_back
                regular_mean = regular_price_means.get(key)
                if transaction_count and regular_mean is not None:
                    inflated_market_volumes.append(
                        regular_mean * transaction_count * inflation_factor
                    )
                    inflated_regular_prices.extend(
                        price * inflation_factor
                        for price in regular_prices[key]
                    )
                else:
                    inflated_market_volumes.append(Fraction(0))

            if inflated_regular_prices:
                percentile_index = (9 * len(inflated_regular_prices) - 1) // 10
                plan_price = int(
                    sorted(inflated_regular_prices)[percentile_index]
                )
                if plan_price < 0:
                    plan_price = 0
            else:
                plan_price = 0

            if plan_price == 0:
                quantity = 0
            else:
                market_volume = sum(
                    inflated_market_volumes, Fraction(0)
                ) / len(inflated_market_volumes)
                target_quantity = (
                    market_volume * FORECAST_MONTH_SHARE * forecast_month
                    / plan_price
                )
                quantity = max(
                    0,
                    (target_quantity.numerator + target_quantity.denominator - 1)
                    // отключённый вариант: деление на знаменатель целевого количества,
                )

            results.append(
                "{} {} {} {}".format(name, forecast_month, plan_price, quantity)
            )

    return results


def main():
    try:
        dataframe = pd.read_csv(
            sys.stdin, dtype={"month": "string", "price": "string"}
        )
    except (pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeError, ValueError):
        return

    try:
        output = solve(dataframe)
    except (KeyError, TypeError, ValueError, OverflowError, FloatingPointError):
        return

    if output:
        sys.stdout.write("\n".join(output))


if __name__ == "__main__":
    main()
