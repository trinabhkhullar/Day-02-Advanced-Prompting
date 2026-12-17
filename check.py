"""Run offline from any directory with python -B check.py."""
import csv
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent
HEADERS = {'01-LoanLogic-CoT/audit_sheet.csv': 'tool case_step model_claim '
                                     'reference_value number_correct '
                                     'formula_correct supported_by_case '
                                     'verdict correction',
 '01-LoanLogic-CoT/scenarios.csv': 'draw_cr metric ratio_x operator limit_x '
                                   'check',
 '02-FinBot-Persona-Lab/red_team_log.csv': 'test scenario expected_behavior '
                                           'persona version observed verdict '
                                           'change',
 '03-Annual-Report-XRay/verification_table.csv': 'metric bank year_end basis '
                                                 'value unit report_url page '
                                                 'citation_checked correction'}
PAGES = ['01-LoanLogic-CoT/README.md',
 '01-LoanLogic-CoT/prompt_direct.md',
 '01-LoanLogic-CoT/prompt_structured_cot.md',
 '02-FinBot-Persona-Lab/README.md',
 '02-FinBot-Persona-Lab/system_prompt_v1.md',
 '03-Annual-Report-XRay/README.md',
 '03-Annual-Report-XRay/comparison_table.md',
 'README.md',
 'tests/test_finance.py']


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as stream:
        data = list(csv.reader(stream, strict=True))
    require(data and data[0] == HEADERS[name].split(), f"Check columns in {name}")
    for i, row in enumerate(data[1:], 2):
        require(len(row) == len(data[0]), f"Check {name} row {i}")
    return data[1:]


def check_files():
    for name in PAGES:
        require((ROOT / name).read_text(encoding="utf-8").strip(), f"Empty page: {name}")
    for name in HEADERS:
        rows(name)
    links = 0
    for p in ROOT.rglob("*"):
        parts = {part.lower() for part in p.relative_to(ROOT).parts}
        if parts & {".git", "__pycache__", ".venv"}:
            continue
        require(not p.is_symlink(), "Check for unexpected symbolic links")
        require(not parts & {"private", "submissions"}, "Move private drafts outside this repository")
        if not p.is_file():
            continue
        require(not p.name.lower().startswith((".env", "a1_", "a2_")) and
                p.suffix.lower() not in {".pem", ".key", ".p12", ".xlsx", ".xlsm"},
                "Remove private files before publication")
        if p.suffix.lower() not in {".md", ".csv", ".py", ".txt", ".yml", ".json", ".yaml"}:
            continue
        content = p.read_text(encoding="utf-8")
        require(not re.search(r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}|(?:github_pat_|ghp_|sk-)[\w-]{18,}", content),
                f"Check possible private information in {p.name}")
        if p.suffix != ".md":
            continue
        for target in re.findall(r"\]\(([^)]+)\)", content):
            url = urlsplit(target)
            if url.scheme or not url.path:
                continue
            dest = (p.parent / unquote(url.path)).resolve()
            if dest.is_dir():
                dest = dest / "README.md"
            require(dest.is_relative_to(ROOT) and dest.is_file(), f"Broken link in {p.name}")
            links += 1
    print(f"Validated {len(HEADERS)} CSV layouts and {links} local links.")


def check_day():
    import unittest
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
    require(suite.countTestCases() and unittest.TextTestRunner().run(suite).wasSuccessful(),
            "Check the LoanLogic tests")
    cards = rows("02-FinBot-Persona-Lab/red_team_log.csv")
    require({str(i) for i in range(1, 7)} <= {r[0] for r in cards}, "Missing persona test")
    register = rows("03-Annual-Report-XRay/verification_table.csv")
    require(len({r[0] for r in register}) >= 8 and len(set((r[0], r[1]) for r in register)) >= 16,
            "Keep eight distinct metrics for both banks")
    print("Checked LoanLogic scenarios, persona cards and bank comparison structure.")

if __name__ == "__main__":
    check_files()
    check_day()
