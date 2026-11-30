"""Does today's data still support what the site says about the badge? Warns only; never blocks a deploy.

The site shows the frozen, dated numbers in site/badge_evidence.json (refresh them each quarter or when 05_model.py
changes). Each build recomputes them (data/processed/validation.json, from 05_model.py) and warns here if the badge's
evidence has weakened.

Usage: python scripts/12_check_evidence.py data/processed site/badge_evidence.json
"""
import json
import os
import sys
from pathlib import Path

now = json.loads((Path(sys.argv[1]) / "validation.json").read_text())
shown = json.loads(Path(sys.argv[2]).read_text())
ratio = now["complaints_badged"] / now["complaints_other"] if now["complaints_other"] else float("nan")
problems = []
if not ratio >= shown["warn_if_complaint_ratio_below"]:   # "not >=" also catches NaN
    problems.append(f"complaint ratio {ratio:.1f}x is below {shown['warn_if_complaint_ratio_below']}x")
if not now["fail_ci"][0] >= now["fail_all"]:
    problems.append(f"fail-rate CI low {now['fail_ci'][0]:.1%} is below the overall rate {now['fail_all']:.1%}")
line = (f"complaints {now['complaints_badged']:.2f} vs {now['complaints_other']:.2f} ({ratio:.1f}x), fail "
        f"{now['fail_badged']:.1%} [{now['fail_ci'][0]:.1%}, {now['fail_ci'][1]:.1%}] vs {now['fail_all']:.1%}, "
        f"n={now['n_badged_canvassed']}")
print("badge evidence:", "WEAK" if problems else "ok", "|", line)
for p in problems:
    print(f"::warning title=Badge evidence weakened::{p}. Review the badge text.")
if os.environ.get("GITHUB_STEP_SUMMARY"):
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
        f.write(f"### Badge evidence: {'**weakened**: ' + '; '.join(problems) if problems else 'ok'}\n{line}\n")
