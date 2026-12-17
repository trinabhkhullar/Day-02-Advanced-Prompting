"""Synthetic exporter case. All amounts are in INR crore, rates are annual."""
import argparse
import csv
import re
from decimal import Decimal as D, localcontext
from pathlib import Path

EBITDA = D("2.16")
INTEREST = D("0.62")
PRINCIPAL = D("0.80")
DEBT = D("4.00")
ASSETS = D("6.20")
LIABILITIES = D("4.90")
RATE = D("0.10")
SCENARIOS = ("0", "2.40", "2.42", "2.50")
HEADER = ["draw_cr", "metric", "ratio_x", "operator", "limit_x", "check"]


def parse_draw(text):
    """One paisa is 0.000000001 crore. Reject typos before Decimal can ignore them."""
    text = text.strip()
    if not re.fullmatch(r"(?:[0-9]{1,12}(?:\.[0-9]{0,9})?|\.[0-9]{1,9})", text):
        raise ValueError("Enter a nonnegative draw in crore with up to 12 whole digits "
                         "and 9 decimal places, e.g. 2.42. Omit commas and exponents.")
    return D(text)


def ratios(draw):
    if not isinstance(draw, D) or not draw.is_finite() or draw < 0 or draw >= D("1e12"):
        raise ValueError("Draw must be a finite, nonnegative Decimal below 10^12 crore.")
    with localcontext() as ctx:
        ctx.prec = 40
        if draw != draw.quantize(D("0.000000001")):
            raise ValueError("Use whole paise, at most 9 decimal places in crore.")
        interest = INTEREST + RATE * draw
        return {
            "Current ratio": (ASSETS / LIABILITIES if draw == 0 else None, ">=", D("1.25")),
            "DSCR": (EBITDA / (interest + PRINCIPAL), ">=", D("1.30")),
            "Debt / EBITDA": ((DEBT + draw) / EBITDA, "<=", D("3.50")),
            "Interest coverage": (EBITDA / interest, ">=", D("2.50")),
        }


def display_ratio(value, threshold):
    # Keep enough digits to show which side of a policy limit the value falls on.
    for places in (5, 8, 12):
        shown = f"{value:.{places}f}"
        if value == threshold or D(shown) != threshold:
            return shown
    return str(value)


def assess(draw):
    for metric, (value, op, threshold) in ratios(draw).items():
        if value is None:
            result, shown = "UNKNOWN", ""
        else:
            meets = value >= threshold if op == ">=" else value <= threshold
            result = "PASS" if meets else "FAIL"
            shown = display_ratio(value, threshold)
        yield [format(draw, "f"), metric, shown, op, str(threshold), result]


def report():
    return [row for draw in SCENARIOS for row in assess(parse_draw(draw))]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--draw", help="Test one full-year draw in INR crore, e.g. 2.42.")
    group.add_argument("--write", action="store_true", help="Update the scenario table.")
    args = parser.parse_args()
    try:
        rows = report() if args.draw is None else list(assess(parse_draw(args.draw)))
    except ValueError as err:
        parser.error(str(err))
    print(f"{'Draw (cr)':>12}  {'Metric':<19}  {'Ratio':>14}  Policy      Test")
    for amount, metric, value, op, level, result in rows:
        print(f"{amount:>12}  {metric:<19}  {value or 'n/a':>14}  {op} {level:<7}  {result}")
    if args.write:
        with Path(__file__).with_name("scenarios.csv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(HEADER)
            writer.writerows(rows)
