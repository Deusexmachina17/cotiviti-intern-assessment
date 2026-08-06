"""
ICD-10-CM -> CMS-HCC crosswalk and RAF scoring.

    !! ILLUSTRATIVE DATA -- NOT FOR PRODUCTION USE !!

    `data/hcc_crosswalk.csv` is a 24-row teaching subset built to mirror the
    *structure* of the CMS-HCC V28 model (code -> HCC category -> coefficient).
    The weights are representative, not authoritative. A production system
    loads the official CMS model files, which contain roughly 9,500 mapped
    diagnosis codes, and applies the full demographic and interaction terms
    that this module omits.

Why this layer matters to the demo: extracting a condition is only half the
job. Risk adjustment pays on the *category*, so two notes describing the same
patient can carry materially different RAF scores purely on documentation
specificity -- "major depressive disorder" maps nowhere, while "major
depressive disorder, moderate" opens HCC155. That gap is the commercial
problem this POC is pointing at.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "hcc_crosswalk.csv"


@dataclass(frozen=True)
class HccEntry:
    icd10: str
    description: str
    hcc: str
    hcc_label: str
    raf_weight: float
    notes: str

    @property
    def risk_adjusting(self) -> bool:
        return self.hcc != "NONE"


def load_crosswalk(path: Path = DATA) -> dict[str, HccEntry]:
    table: dict[str, HccEntry] = {}
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            table[row["icd10"]] = HccEntry(
                icd10=row["icd10"],
                description=row["description"],
                hcc=row["hcc"],
                hcc_label=row["hcc_label"],
                raf_weight=float(row["raf_weight"]),
                notes=row["notes"],
            )
    return table


CROSSWALK = load_crosswalk()


def lookup(icd10: str) -> HccEntry | None:
    return CROSSWALK.get(icd10)


def score(icd10_codes: list[str]) -> dict:
    """Compute an illustrative RAF contribution for a set of codes.

    Each HCC category counts once no matter how many codes map into it --
    this is the real CMS rule and a frequent source of naive over-counting.
    """
    seen: dict[str, HccEntry] = {}
    unmapped: list[str] = []
    non_adjusting: list[HccEntry] = []

    for code in icd10_codes:
        entry = lookup(code)
        if entry is None:
            unmapped.append(code)
            continue
        if not entry.risk_adjusting:
            non_adjusting.append(entry)
            continue
        seen.setdefault(entry.hcc, entry)  # dedupe by category

    return {
        "hccs": list(seen.values()),
        "raf_total": round(sum(e.raf_weight for e in seen.values()), 3),
        "non_adjusting": non_adjusting,
        "unmapped": unmapped,
    }


if __name__ == "__main__":  # pragma: no cover
    result = score(["E11.21", "E11.40", "N18.4", "I25.10", "I50.32", "Z99.9"])
    print(f"RAF total: {result['raf_total']}")
    for e in result["hccs"]:
        print(f"  + {e.hcc:<8} {e.hcc_label:<55} {e.raf_weight:.3f}")
    for e in result["non_adjusting"]:
        print(f"  . {e.icd10:<8} {e.description:<55} no HCC")
    print(f"  ? unmapped: {result['unmapped']}")
