"""
Generate the offline reference fixtures under data/cached/.

These are HAND-AUTHORED to the `Extraction` schema so the demo runs without an
API key. They are not captured model output -- each carries
`_provenance: "authored-reference"` and the UI displays that. Running the POC
with --live overwrites them with real API responses tagged "live-api".

    python poc/build_fixtures.py
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NOTES = ROOT / "data" / "notes"
CACHE = ROOT / "data" / "cached"
MODEL = "claude-opus-5"

CACHE.mkdir(parents=True, exist_ok=True)


def key(note: str, model: str = MODEL) -> str:
    return hashlib.sha256(f"{model}\x00{note}".encode()).hexdigest()[:16]


def c(icd10, label, evidence, assertion, m=False, e=False, a=False, t=False, reasoning=""):
    return {
        "icd10": icd10, "label": label, "evidence": evidence, "assertion": assertion,
        "meat_monitor": m, "meat_evaluate": e, "meat_assess": a, "meat_treat": t,
        "reasoning": reasoning,
    }


FIXTURES = {
    "note_01.txt": {
        "conditions": [
            c("E11.21", "Type 2 diabetes with diabetic nephropathy",
              "Type 2 diabetes with diabetic nephropathy -- worsening glycemic control.",
              "present", m=True, e=True, a=True, t=True,
              reasoning="Nephropathy is documented explicitly, raising this above uncomplicated E11.9; A1c trended, labs reviewed, and semaglutide started gives full MEAT."),
            c("N18.4", "Chronic kidney disease, stage 4",
              "Chronic kidney disease stage 4 -- eGFR 24, declining from 28 six months ago.",
              "present", m=True, e=True, a=True, t=True,
              reasoning="Stage documented with supporting eGFR, losartan continued and nephrology referral placed."),
            c("M06.9", "Rheumatoid arthritis, unspecified",
              "Rheumatoid arthritis -- listed in history, no active complaints raised today and no exam or medication changes made this visit.",
              "present", reasoning="Patient has RA, but the note explicitly documents no evaluation, assessment, or treatment this encounter -- no MEAT support, so not codeable for the reporting year."),
            c("I10", "Essential hypertension",
              "BP 138/82. Weight stable.",
              "present", m=True, e=True,
              reasoning="BP monitored and losartan continued, but hypertension carries no HCC."),
            c("E78.5", "Hyperlipidemia, unspecified",
              "Hyperlipidemia", "present",
              reasoning="Problem-list mention only, no action documented; also carries no HCC."),
            c("J18.9", "Pneumonia, unspecified organism",
              "Pneumonia -- ruled out on chest imaging obtained last week for cough.",
              "negated", reasoning="Explicitly ruled out by imaging."),
            c("E11.9", "Type 2 diabetes mellitus",
              "Family history of type 2 diabetes in mother and maternal grandmother.",
              "family_history", reasoning="Attributed to relatives, not the patient."),
            c("F32.9", "Major depressive disorder, unspecified",
              "discussed screening for major depressive disorder, PHQ-9 negative",
              "hypothetical", reasoning="Screening discussion with a negative PHQ-9; no diagnosis asserted."),
            c("I50.9", "Heart failure, unspecified",
              "Return if symptoms of congestive heart failure develop",
              "hypothetical", reasoning="Conditional return precaution, not a current diagnosis."),
        ],
        "documentation_gaps": [
            "Rheumatoid arthritis (M06.9 -> HCC40) is on the problem list but the note documents no monitoring, evaluation, assessment, or treatment this visit. Adding a brief assessment and plan -- disease activity, medication continuation -- would support capture.",
            "Hyperlipidemia is listed without any documented action; if statin therapy is being continued, state it.",
        ],
    },
    "note_02.txt": {
        "conditions": [
            c("I50.22", "Chronic systolic heart failure",
              "Chronic systolic heart failure -- NYHA class II, stable on current regimen.",
              "present", m=True, e=True, a=True, t=True,
              reasoning="Systolic type and NYHA class documented, LVEF 38% evaluated, carvedilol and sacubitril/valsartan continued."),
            c("I48.91", "Atrial fibrillation, unspecified",
              "Atrial fibrillation -- rate controlled today at 78. Continue apixaban 5 mg BID for stroke prophylaxis.",
              "present", m=True, a=True, t=True,
              reasoning="Rate monitored, CHA2DS2-VASc reviewed, anticoagulation continued."),
            c("J44.9", "COPD, unspecified",
              "COPD -- patient reports increased albuterol use over the winter. Spirometry ordered. Continue tiotropium daily.",
              "present", m=True, a=True, t=True,
              reasoning="Symptom change monitored, spirometry ordered, tiotropium continued."),
            c("I25.10", "Atherosclerotic heart disease of native coronary artery",
              "Coronary artery disease -- known, no anginal symptoms. Continue aspirin and atorvastatin.",
              "present", a=True, t=True,
              reasoning="Correctly documented and MEAT-supported, but CAD without angina carries no HCC -- coding it adds no RAF."),
            c("F32.9", "Major depressive disorder, unspecified",
              "Major depressive disorder -- patient endorses low mood and anhedonia since spouse's death. Started sertraline 50 mg daily.",
              "present", a=True, t=True,
              reasoning="Clearly diagnosed and treated, but severity is not documented, so only the unspecified code applies and it carries no HCC."),
            c("E66.01", "Morbid (severe) obesity",
              "Morbid obesity -- BMI 41. Discussed referral to weight management program.",
              "present", e=True, a=True,
              reasoning="BMI documented and referral discussed; obesity HCCs were removed in the V28 model."),
        ],
        "documentation_gaps": [
            "Major depressive disorder is documented and actively treated but severity is not stated. F32.9 (unspecified) maps to no HCC; documenting 'moderate' or 'severe' would support F32.1/F32.2 and open HCC155. This is the highest-value gap in this note.",
            "Heart failure is documented as systolic -- good. Confirm whether acuity (acute on chronic) applies, as it can affect code selection.",
        ],
    },
    "note_03.txt": {
        "conditions": [
            c("I21.9", "Acute myocardial infarction",
              "Myocardial infarction ruled out by serial troponins.",
              "negated", reasoning="Explicitly ruled out; also 'denies a history of myocardial infarction' earlier."),
            c("I50.9", "Heart failure, unspecified",
              "No evidence of congestive heart failure on exam.", "negated",
              reasoning="Explicitly negated on exam."),
            c("I25.10", "Atherosclerotic heart disease of native coronary artery",
              "Father had coronary artery disease at age 55", "family_history",
              reasoning="Attributed to the patient's father."),
            c("E11.9", "Type 2 diabetes mellitus",
              "a brother with type 2 diabetes", "family_history",
              reasoning="Attributed to the patient's brother."),
            c("J18.9", "Pneumonia, unspecified organism",
              "Chest x-ray clear -- pneumonia was ruled out.", "negated",
              reasoning="Considered in the differential then explicitly excluded by imaging."),
            c("I48.91", "Atrial fibrillation, unspecified",
              "Consider atrial fibrillation given palpitations reported by triage, but rhythm strip shows normal sinus.",
              "negated", reasoning="Raised as a consideration and then excluded by the rhythm strip."),
            c("J45.909", "Asthma, unspecified",
              "Negative for asthma.", "negated", reasoning="Negative review of systems."),
            c("J44.9", "COPD, unspecified", "Denies COPD.", "negated",
              reasoning="Explicitly denied by the patient."),
            c("K74.60", "Cirrhosis of liver",
              "Patient states prior evaluation for cirrhosis was negative.", "negated",
              reasoning="Prior workup negative; no current diagnosis."),
            c("N18.6", "End stage renal disease",
              "No history of end stage renal disease.", "negated",
              reasoning="Explicitly negated."),
            c("F32.9", "Major depressive disorder, unspecified",
              "Screen for major depressive disorder at primary care follow-up given reported stress.",
              "hypothetical", reasoning="Future screening recommendation, not a diagnosis."),
            c("I73.9", "Peripheral vascular disease, unspecified",
              "No active peripheral vascular disease identified today.", "negated",
              reasoning="Counseled on risk only; explicitly not identified."),
        ],
        "documentation_gaps": [
            "No codeable chronic conditions in this encounter. Every condition named is negated, attributed to a family member, or raised only as a future screening consideration.",
            "Submitting any diagnosis code from this note would be unsupported on audit -- this is the note shape that drives overpayment recovery.",
        ],
    },
}


def main() -> None:
    for filename, payload in FIXTURES.items():
        note = (NOTES / filename).read_text()
        payload = dict(payload)
        payload["_provenance"] = "authored-reference"
        payload["_model"] = MODEL
        payload["_note"] = (
            "Hand-authored fixture matching the Extraction schema so the demo runs "
            "offline. NOT captured model output. Run with --live to replace."
        )
        out = CACHE / f"{key(note)}.json"
        out.write_text(json.dumps(payload, indent=2))
        print(f"{filename}  ->  {out.name}  ({len(payload['conditions'])} conditions)")


if __name__ == "__main__":
    main()
