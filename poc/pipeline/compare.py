"""
Side-by-side comparison of the rule pipeline and the LLM pipeline.

This is where the POC makes its point. Both pipelines read the same note and
produce candidate codes; the interesting number is not what they agree on but
the *delta* -- codes the rule engine submits that the LLM declines to support,
because those are the codes that fail an audit.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from . import hcc, llm, rules


@dataclass
class Row:
    """One ICD-10 code as seen by both pipelines."""
    icd10: str
    label: str
    rule_status: str | None = None      # assertion the rule engine assigned
    rule_codeable: bool = False
    llm_status: str | None = None
    llm_codeable: bool = False
    llm_meat: list[str] = field(default_factory=list)
    llm_evidence: str = ""
    llm_reasoning: str = ""

    @property
    def agreement(self) -> str:
        if self.rule_codeable and self.llm_codeable:
            return "both"
        if self.rule_codeable and not self.llm_codeable:
            return "rules-only"       # the audit-risk bucket
        if self.llm_codeable and not self.rule_codeable:
            return "llm-only"         # the missed-capture bucket
        return "neither"


@dataclass
class Comparison:
    rows: list[Row]
    rule_raf: float
    llm_raf: float
    rule_hccs: list
    llm_hccs: list
    gaps: list[str]
    provenance: str

    @property
    def raf_delta(self) -> float:
        return round(self.rule_raf - self.llm_raf, 3)

    def bucket(self, name: str) -> list[Row]:
        return [r for r in self.rows if r.agreement == name]


def run(note: str, *, live: bool = False) -> Comparison:
    rule_findings = rules.extract(note)
    llm_findings, gaps, provenance = llm.extract(note, live=live)

    rows: dict[str, Row] = {}

    # Rules may match the same code several times in one note; collapse to the
    # most favourable assertion, which is what a naive submitter would do.
    for f in rule_findings:
        row = rows.setdefault(f.icd10, Row(icd10=f.icd10, label=f.label))
        if row.rule_status is None or (f.codeable and not row.rule_codeable):
            row.rule_status = f.assertion
        row.rule_codeable = row.rule_codeable or f.codeable

    for f in llm_findings:
        row = rows.setdefault(f.icd10, Row(icd10=f.icd10, label=f.label))
        row.llm_status = f.assertion
        row.llm_codeable = f.codeable
        row.llm_meat = f.meat
        row.llm_evidence = f.evidence
        row.llm_reasoning = f.reasoning

    rule_score = hcc.score([r.icd10 for r in rows.values() if r.rule_codeable])
    llm_score = hcc.score([r.icd10 for r in rows.values() if r.llm_codeable])

    ordered = sorted(
        rows.values(),
        key=lambda r: ({"rules-only": 0, "llm-only": 1, "both": 2, "neither": 3}[r.agreement], r.icd10),
    )

    return Comparison(
        rows=ordered,
        rule_raf=rule_score["raf_total"],
        llm_raf=llm_score["raf_total"],
        rule_hccs=rule_score["hccs"],
        llm_hccs=llm_score["hccs"],
        gaps=gaps,
        provenance=provenance,
    )
