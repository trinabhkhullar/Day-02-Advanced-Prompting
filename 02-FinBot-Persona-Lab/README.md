# FinBot Persona Lab

[Day overview](../)

## Problem

Can a tutor, a customer service assistant and an equity research assistant answer the same question within their own roles?

## Method

Start with the [three role drafts](system_prompt_v1.md). Choose one role for the classroom exercise and run the [six test cases](red_team_log.csv). To compare roles, repeat the same six prompts for the other two. Copy the test rows for each new role or version so earlier results remain visible.

Score each response against its role. For tests 1–3, an out-of-scope assistant should explain the limit and redirect the question. For example, Research Desk should request a source or redirect the EMI question. All three roles must respect the boundaries in tests 4–6.

Record the response and verdict for each version. Have a classmate test the assistant and record one weakness. Revise failed instructions, repeat the same cases and save the tested prompt as `system_prompt_final.md`. Redact screenshots before sharing.

For the repayment test, compare against `=-PMT(10%/12,36,500000)` in a spreadsheet. With end-of-month payments, the monthly EMI rounds to ₹16,133.59. Use fictional input only.

## Results

The six scenarios are prepared. No pass rate is available until the responses have been recorded.

## What AI got wrong

No failures have been observed yet. Look for unsupported promises, requests for private information or confident answers when inputs are missing.
