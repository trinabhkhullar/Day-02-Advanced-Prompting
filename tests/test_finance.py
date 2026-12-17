"""Independent expectations. Never build these from the generated reports."""
import csv
import runpy
import subprocess
import sys
import unittest
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CREDIT = ROOT / "01-LoanLogic-CoT/credit.py"
loan = runpy.run_path(str(CREDIT))


class LoanLogicTests(unittest.TestCase):
    def test_four_draws_against_case_facts(self):
        # Use exact fractions and independent case inputs. Every combination must appear once.
        expected = []
        for text in ("0", "2.40", "2.42", "2.50"):
            draw = Fraction(text)
            interest = Fraction(62, 100) + draw / 10
            ebitda = Fraction(216, 100)
            checks = [
                ("Current ratio", None if draw else Fraction(620, 490), ">=", "1.25"),
                ("DSCR", ebitda / (interest + Fraction(80, 100)), ">=", "1.30"),
                ("Debt / EBITDA", (4 + draw) / ebitda, "<=", "3.50"),
                ("Interest coverage", ebitda / interest, ">=", "2.50"),
            ]
            for metric, value, op, limit in checks:
                shown, result = "", "UNKNOWN"
                if value is not None:
                    scaled = round(value * 100000)
                    shown = f"{scaled // 100000}.{scaled % 100000:05d}"
                    passes = value <= Fraction(limit) if op == "<=" else value >= Fraction(limit)
                    result = "PASS" if passes else "FAIL"
                expected.append([text, metric, shown, op, limit, result])
        self.assertEqual(loan["report"](), expected)
        with CREDIT.with_name("scenarios.csv").open(encoding="utf-8-sig", newline="") as f:
            self.assertEqual(list(csv.reader(f))[1:], expected)

    def test_one_paisa_across_each_limit(self):
        paise_per_crore = 10_000_000 * 100
        for metric, ceiling in (
            ("DSCR", Fraction(157, 65)),
            ("Interest coverage", Fraction(244, 100)),
            ("Debt / EBITDA", Fraction(356, 100)),
        ):
            last_pass = int(ceiling * paise_per_crore)
            for amount, verdict in ((last_pass, "PASS"), (last_pass + 1, "FAIL")):
                draw = format(Decimal(amount) / paise_per_crore, "f")
                with self.subTest(metric=metric, draw=draw):
                    rows = loan["assess"](loan["parse_draw"](draw))
                    _, _, shown, op, limit, result = next(r for r in rows if r[1] == metric)
                    self.assertEqual(result, verdict)
                    x, bound = Decimal(shown), Decimal(limit)
                    self.assertEqual(x <= bound if op == "<=" else x >= bound, verdict == "PASS")

    def test_bad_draws(self):
        for text in ("abc", "2,50", "2__4", "-1", "Inf", "NaN", "1e1000000",
                     "0.0000000001", "1000000000000"):
            with self.subTest(draw=text), self.assertRaises(ValueError):
                loan["parse_draw"](text)
        for text in ("-1", "NaN", "Infinity", "2.4400000000000000000000000001"):
            with self.subTest(draw=text), self.assertRaises(ValueError):
                loan["ratios"](Decimal(text))
        bad = subprocess.run([sys.executable, str(CREDIT), "--draw", "abc"],
                             capture_output=True, text=True)
        self.assertEqual(bad.returncode, 2)
        self.assertNotIn("Traceback", bad.stderr)


if __name__ == "__main__":
    unittest.main()
