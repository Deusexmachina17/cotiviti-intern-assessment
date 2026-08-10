"""
LLM-based clinical concept extraction -- the "present" era of clinical NLP.

Where `rules.py` matches surface strings, this asks Claude to read the note the
way a risk-adjustment coder does and return structured findings:

  * the ICD-10 code, constrained to the crosswalk vocabulary (a hallucinated
    code is caught and flagged, never silently scored)
  * the *verbatim* evidence span, so every code is auditable back to the note
  * the assertion status (present / negated / family / hypothetical / historical)
  * a MEAT assessment -- Monitor, Evaluate, Assess, Treat -- which is the
    documentation standard CMS auditors apply. A condition can be genuinely
    present and still not be codeable for the year if the note does not show
    the clinician acting on it. Rules cannot judge this; that is the point.

Provenance is tracked honestly. Results come from one of two places and the UI
always says which:

  live-api            a real call to the Claude API, made just now and cached
  authored-reference  a hand-authored fixture shipped with the repo so the demo
                      runs with no API key. These were written by the author to
                      match the schema -- they are NOT captured model output.

Set ANTHROPIC_API_KEY and pass --live to exercise the real path.
"""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from .hcc import CROSSWALK

REPO_ROOT = Path(__file__).resolve().parent.parent.parent


def _load_dotenv() -> None:
    """Read KEY=value lines from a .env file at the repo root into os.environ.

    Keeps the API key out of the repo and out of your shell profile. `.env` is
    gitignored -- never commit it, especially with a public repository.
    Existing environment variables always win, so an exported key overrides
    the file.
    """
    env_file = REPO_ROOT / ".env"
    if not env_file.exists():
        return
    for line in env_file.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip().strip("'\""))


_load_dotenv()

MODEL = os.environ.get("POC_MODEL", "claude-opus-5")
CACHE_DIR = Path(__file__).resolve().parent.parent / "data" / "cached"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

Assertion = Literal["present", "negated", "family_history", "hypothetical", "historical"]


# --------------------------------------------------------------------------
# Response schema -- the SDK validates Claude's output against this
# --------------------------------------------------------------------------
class Condition(BaseModel):
    icd10: str = Field(description="ICD-10-CM code from the supplied vocabulary only.")
    label: str = Field(description="Human-readable condition name.")
    evidence: str = Field(description="Verbatim quote from the note supporting this code.")
    assertion: Assertion = Field(description="Whether the condition is asserted of this patient now.")
    meat_monitor: bool = Field(description="Note shows signs, symptoms, or disease progression monitored.")
    meat_evaluate: bool = Field(description="Note shows test results, response to treatment, or exam findings evaluated.")
    meat_assess: bool = Field(description="Note shows the condition assessed -- ordering tests, discussion, review.")
    meat_treat: bool = Field(description="Note shows treatment -- medications, therapies, procedures.")
    reasoning: str = Field(description="One sentence on why this code and MEAT judgement.")


class Extraction(BaseModel):
    conditions: list[Condition]
    documentation_gaps: list[str] = Field(
        description="Conditions mentioned but not codeable, and what the clinician "
                    "would need to document to support them."
    )


@dataclass
class LlmFinding:
    """Flattened result with crosswalk validation applied."""
    icd10: str
    label: str
    evidence: str
    assertion: str
    meat: list[str]
    meat_supported: bool
    reasoning: str
    in_vocabulary: bool

    @property
    def codeable(self) -> bool:
        """Codeable for risk adjustment = asserted present AND MEAT-supported
        AND a real code. All three are required; rules only ever check the first."""
        return self.assertion == "present" and self.meat_supported and self.in_vocabulary


SYSTEM = """You are a certified risk-adjustment coding professional reviewing a \
clinical progress note for HCC capture.

For every condition mentioned in the note, return:
  - the ICD-10-CM code, chosen ONLY from the supplied vocabulary. If a condition \
has no matching code in the vocabulary, omit it rather than inventing a code.
  - a verbatim evidence span copied exactly from the note.
  - the assertion status. Use "negated" for explicitly ruled out, \
"family_history" for a relative's condition, "hypothetical" for conditional or \
screening language, "historical" for resolved past conditions, "present" only \
when the patient currently has it.
  - the four MEAT criteria as separate booleans. MEAT is what makes a condition \
codeable for the reporting year: the note must show the clinician Monitoring, \
Evaluating, Assessing, or Treating it. A condition listed only in a problem list \
or past history, with no action documented in this encounter, has NO MEAT support.

Be conservative. A code you cannot tie to a verbatim span is a code you should \
not return. Then list documentation gaps: conditions that are present but lack \
MEAT support, and what the clinician would need to add."""


def _cache_key(note: str, model: str) -> Path:
    digest = hashlib.sha256(f"{model}\x00{note}".encode()).hexdigest()[:16]
    return CACHE_DIR / f"{digest}.json"


def _vocabulary() -> str:
    return "\n".join(
        f"  {e.icd10:<9} {e.description}" for e in CROSSWALK.values()
    )


def extract(note: str, *, model: str = MODEL, live: bool = False) -> tuple[list[LlmFinding], list[str], str]:
    """Extract conditions from a note. Returns (findings, gaps, provenance).

    `provenance` is the fixture's own `_provenance` field ("live-api" or
    "authored-reference") so the UI can state where the numbers came from
    rather than implying every run hit the API.
    """
    cache_path = _cache_key(note, model)
    if not live and cache_path.exists():
        payload = json.loads(cache_path.read_text())
        return (
            _to_findings(payload),
            payload.get("documentation_gaps", []),
            payload.get("_provenance", "unknown"),
        )

    # Imported lazily so the offline/cached path needs no API key or SDK call.
    import anthropic

    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not set. Either create a .env file at the repo "
            "root containing ANTHROPIC_API_KEY=sk-ant-... or export it in your "
            "shell. Run without --live to use the offline fixtures instead."
        )

    client = anthropic.Anthropic()
    response = client.messages.parse(
        model=model,
        max_tokens=8000,
        system=SYSTEM,
        messages=[{
            "role": "user",
            "content": (
                f"ICD-10 vocabulary you may use:\n{_vocabulary()}\n\n"
                f"Clinical note:\n---\n{note}\n---"
            ),
        }],
        output_format=Extraction,
    )

    parsed: Extraction = response.parsed_output
    payload = parsed.model_dump()
    payload["_provenance"] = "live-api"
    payload["_model"] = model
    cache_path.write_text(json.dumps(payload, indent=2))
    return _to_findings(payload), payload["documentation_gaps"], "live-api"


def _to_findings(payload: dict) -> list[LlmFinding]:
    findings: list[LlmFinding] = []
    for c in payload["conditions"]:
        meat = [
            name for name, key in (
                ("Monitor", "meat_monitor"), ("Evaluate", "meat_evaluate"),
                ("Assess", "meat_assess"), ("Treat", "meat_treat"),
            ) if c.get(key)
        ]
        findings.append(LlmFinding(
            icd10=c["icd10"],
            label=c["label"],
            evidence=c["evidence"],
            assertion=c["assertion"],
            meat=meat,
            meat_supported=bool(meat),
            reasoning=c.get("reasoning", ""),
            in_vocabulary=c["icd10"] in CROSSWALK,   # guards against hallucinated codes
        ))
    return findings


if __name__ == "__main__":  # pragma: no cover
    sample = Path(__file__).resolve().parent.parent / "data" / "notes" / "note_01.txt"
    findings, gaps, source = extract(sample.read_text())
    print(f"[source: {source}]\n")
    for f in findings:
        flag = "" if f.in_vocabulary else "  <-- NOT IN VOCABULARY"
        print(f"{f.icd10:<8} {f.label:<38} {f.assertion:<14} MEAT={','.join(f.meat) or '-'}{flag}")
    print("\nDocumentation gaps:")
    for g in gaps:
        print(f"  - {g}")
