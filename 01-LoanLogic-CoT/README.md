# LoanLogic | Working capital under stress

[Day overview](../)  /  [Scenario results](scenarios.csv)  /  [Python calculator](credit.py)

## Problem

A synthetic textile exporter with ₹18 crore in revenue seeks ₹2.50 crore in working capital. One overseas buyer accounts for 40% of sales, and demand peaks from August to November. How much room is there before the case policy limits are breached?

## Method

All amounts are in ₹ crore. Assume a full-year draw at 10%, interest only on the new facility in year one. Hold EBITDA at 2.16, existing debt at 4.00, annual interest at 0.62 and scheduled principal at 0.80. For a draw of D, annual interest becomes 0.62 + 0.10 × D.

| Test | Case formula | Policy | Existing | Full draw |
| --- | --- | ---: | ---: | ---: |
| Current ratio | 6.20 ÷ 4.90 before borrowing | ≥ 1.25× | 1.27× | Unknown |
| Debt service coverage | 2.16 ÷ (interest + 0.80) | ≥ 1.30× | 1.52× | **1.29×** |
| Debt / EBITDA | (4.00 + D) ÷ 2.16 | ≤ 3.50× | 1.85× | 3.01× |
| Interest coverage | 2.16 ÷ interest | ≥ 2.50× | 3.48× | **2.48×** |

## Results

The full draw adds ₹0.25 crore of annual interest. Two tests fail. At ₹2.40 crore the three computable ratios pass, but the DSCR cushion is just 0.00120×. The post-draw current ratio depends on how the money is used and classified.

The DSCR requirement limits the draw to (2.16 ÷ 1.30 − 0.62 − 0.80) ÷ 0.10, which equals 157/65 crore. The largest draw in whole paise that passes is **₹2.415384615 crore** (₹2,41,53,846.15). One paisa more fails the DSCR test. The corresponding ceilings for interest coverage and leverage are ₹2.44 crore and ₹3.56 crore. DSCR binds first among the three known tests. This calculation alone cannot establish that the current ratio passes.

At ₹2.42 crore the DSCR is 2.16 ÷ 1.662 = 1.29964×. Rounding it to 1.30× before the comparison would reverse the verdict. The calculator tests the ratio before rounding. It shows more than five decimal places if rounding would hide a difference from the limit.

Run `python credit.py` from this directory. Use `python credit.py --draw 2.42` for a single scenario. Use nonnegative decimal amounts in crore, up to 12 whole digits and nine decimal places (one paisa). Omit thousands separators and exponents. The exercise uses a simplified EBITDA proxy. A credit review would also need receivables ageing, monthly cash flows and information on buyer concentration.

## What AI got wrong

The classroom example deliberately labels EBITDA ÷ interest as DSCR. That gives 3.48× before borrowing and omits scheduled principal. The correct case DSCR is 1.52×. This is a planted error. Independent model outputs have yet to be collected.

## Run the comparison

1. Use the [direct question](prompt_direct.md) as a short baseline. It supplies fewer facts, so differences may reflect missing information as well as prompt structure.
2. Give the same [structured prompt](prompt_structured_cot.md) to two tools in fresh chats. Paste the prompt alone. This page contains the reference answers.
3. Save both responses privately. Recalculate each ratio independently in a spreadsheet and enter one row per claim in the [audit sheet](audit_sheet.csv). Record numerical accuracy, formula accuracy and support from the case separately. Use Correct, Wrong number, Wrong formula or Unsupported claim for the verdict.
4. Explain the planted error separately. Write a 150-word credit memo in your own words with a recommendation, supporting figures, conditions and missing evidence. Keep any unredacted work private.
