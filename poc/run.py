#!/usr/bin/env python3
"""
ChartProof -- CLI runner.

Does the note actually support the code?

    python poc/run.py                    # all notes, offline fixtures
    python poc/run.py --note note_02.txt # one note
    python poc/run.py --live             # real Claude API calls (needs ANTHROPIC_API_KEY)

The Streamlit UI (poc/app.py) is the same pipeline with a visual front end.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from pipeline import compare  # noqa: E402

NOTES = Path(__file__).resolve().parent / "data" / "notes"

BOLD, DIM, RED, GRN, YEL, RST = "\033[1m", "\033[2m", "\033[31m", "\033[32m", "\033[33m", "\033[0m"


def render(name: str, cmp: compare.Comparison) -> None:
    print(f"\n{BOLD}{'=' * 78}{RST}")
    print(f"{BOLD} {name}{RST}   {DIM}[LLM source: {cmp.provenance}]{RST}")
    print(f"{BOLD}{'=' * 78}{RST}\n")

    print(f"  {'CODE':<9} {'CONDITION':<38} {'RULES':<10} {'LLM':<10} {'MEAT'}")
    print(f"  {'-' * 74}")
    for r in cmp.rows:
        colour = {"rules-only": RED, "llm-only": YEL, "both": GRN}.get(r.agreement, DIM)
        rule = "CODE" if r.rule_codeable else (r.rule_status or "-")[:9]
        llm_ = "CODE" if r.llm_codeable else (r.llm_status or "-")[:9]
        meat = ",".join(m[0] for m in r.llm_meat) or "-"
        print(f"  {colour}{r.icd10:<9} {r.label[:37]:<38} {rule:<10} {llm_:<10} {meat}{RST}")

    print(f"\n  {BOLD}RAF score{RST}")
    print(f"    rule-based pipeline : {cmp.rule_raf:.3f}")
    print(f"    LLM + MEAT pipeline : {cmp.llm_raf:.3f}")
    delta = cmp.raf_delta
    if delta > 0:
        print(f"    {RED}unsupported RAF     : +{delta:.3f}  <-- would not survive audit{RST}")
    elif delta < 0:
        print(f"    {YEL}missed capture      : {delta:.3f}{RST}")
    else:
        print(f"    {GRN}pipelines agree on RAF{RST}")

    risk = cmp.bucket("rules-only")
    if risk:
        print(f"\n  {RED}{BOLD}Audit risk -- rules would submit, LLM declines:{RST}")
        for r in risk:
            why = r.llm_reasoning or "no supporting evidence found"
            print(f"    {RED}x{RST} {r.icd10:<9} {r.label[:34]:<35} {DIM}{why[:70]}{RST}")

    missed = cmp.bucket("llm-only")
    if missed:
        print(f"\n  {YEL}{BOLD}Missed by rules -- LLM supports:{RST}")
        for r in missed:
            print(f"    {YEL}+{RST} {r.icd10:<9} {r.label[:34]:<35} {DIM}{r.llm_evidence[:60]}{RST}")

    if cmp.gaps:
        print(f"\n  {BOLD}Documentation gaps{RST}")
        for g in cmp.gaps:
            print(f"    - {g}")


def main() -> int:
    ap = argparse.ArgumentParser(
        description="ChartProof — does the note actually support the code? (POC)")
    ap.add_argument("--note", help="single note filename, e.g. note_02.txt")
    ap.add_argument("--live", action="store_true", help="call the Claude API instead of using fixtures")
    args = ap.parse_args()

    paths = [NOTES / args.note] if args.note else sorted(NOTES.glob("*.txt"))
    if not paths or not all(p.exists() for p in paths):
        print("No matching notes found.", file=sys.stderr)
        return 1

    total_rule = total_llm = 0.0
    for p in paths:
        cmp = compare.run(p.read_text(), live=args.live)
        render(p.name, cmp)
        total_rule += cmp.rule_raf
        total_llm += cmp.llm_raf

    if len(paths) > 1:
        print(f"\n{BOLD}{'=' * 78}{RST}")
        print(f"{BOLD} PORTFOLIO TOTAL ({len(paths)} charts){RST}")
        print(f"{BOLD}{'=' * 78}{RST}")
        print(f"  rule-based RAF      : {total_rule:.3f}")
        print(f"  LLM + MEAT RAF      : {total_llm:.3f}")
        print(f"  {RED}unsupported RAF     : +{total_rule - total_llm:.3f}"
              f"  ({(total_rule - total_llm) / total_rule * 100:.0f}% of rule-based total){RST}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
