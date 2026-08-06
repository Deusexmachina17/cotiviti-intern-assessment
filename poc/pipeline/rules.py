"""
Rule-based clinical concept extraction -- the "past" era of clinical NLP.

Implements a compact version of the two algorithms that defined pre-neural
clinical NLP:

  * NegEx  (Chapman et al., 2001) -- negation detection via trigger terms with
    a bounded scope window and termination terms.
  * ConText (Harkema et al., 2009) -- extends NegEx with *experiencer*
    (patient vs. family member) and *temporality* (current vs. historical /
    hypothetical) assertion axes.

This is deliberately ~200 lines of regex and word-window logic. That is the
point: it is fully auditable, deterministic, and needs no training data --
the properties that kept rule systems in production for thirty years -- and it
is also brittle in exactly the ways the demo is built to show.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field, asdict
from typing import Iterable

# ---------------------------------------------------------------------------
# Condition lexicon: surface form -> (ICD-10-CM code, canonical label)
#
# A production system would map against SNOMED CT / UMLS with several hundred
# thousand terms. This hand-built lexicon covers the conditions that appear in
# the demo notes and is intentionally small enough to read in one screen.
# ---------------------------------------------------------------------------
CONDITION_LEXICON: dict[str, tuple[str, str]] = {
    # Diabetes
    "type 2 diabetes":                  ("E11.9",  "Type 2 diabetes mellitus"),
    "type ii diabetes":                 ("E11.9",  "Type 2 diabetes mellitus"),
    "t2dm":                             ("E11.9",  "Type 2 diabetes mellitus"),
    "diabetes mellitus":                ("E11.9",  "Type 2 diabetes mellitus"),
    "diabetic neuropathy":              ("E11.40", "Type 2 diabetes with neuropathy"),
    "diabetic nephropathy":             ("E11.21", "Type 2 diabetes with nephropathy"),
    # Renal
    "chronic kidney disease stage 3":   ("N18.30", "CKD, stage 3 unspecified"),
    "ckd stage 3":                      ("N18.30", "CKD, stage 3 unspecified"),
    "chronic kidney disease stage 4":   ("N18.4",  "CKD, stage 4"),
    "ckd stage 4":                      ("N18.4",  "CKD, stage 4"),
    "end stage renal disease":          ("N18.6",  "End stage renal disease"),
    "esrd":                             ("N18.6",  "End stage renal disease"),
    # Cardiac
    "chronic systolic heart failure":   ("I50.22", "Chronic systolic heart failure"),
    "chronic diastolic heart failure":  ("I50.32", "Chronic diastolic heart failure"),
    "congestive heart failure":         ("I50.9",  "Heart failure, unspecified"),
    "chf":                              ("I50.9",  "Heart failure, unspecified"),
    "atrial fibrillation":              ("I48.91", "Atrial fibrillation, unspecified"),
    "coronary artery disease":          ("I25.10", "Atherosclerotic heart disease"),
    "cad":                              ("I25.10", "Atherosclerotic heart disease"),
    "myocardial infarction":            ("I21.9",  "Acute myocardial infarction"),
    # Respiratory
    "copd":                             ("J44.9",  "COPD, unspecified"),
    "chronic obstructive pulmonary disease": ("J44.9", "COPD, unspecified"),
    "asthma":                           ("J45.909", "Asthma, unspecified"),
    "pneumonia":                        ("J18.9",  "Pneumonia, unspecified organism"),
    # Behavioral health
    "major depressive disorder":        ("F32.9",  "Major depressive disorder"),
    "major depression":                 ("F32.9",  "Major depressive disorder"),
    "bipolar disorder":                 ("F31.9",  "Bipolar disorder, unspecified"),
    # Other chronic
    "morbid obesity":                   ("E66.01", "Morbid (severe) obesity"),
    "hypertension":                     ("I10",    "Essential hypertension"),
    "hyperlipidemia":                   ("E78.5",  "Hyperlipidemia, unspecified"),
    "peripheral vascular disease":      ("I73.9",  "Peripheral vascular disease"),
    "rheumatoid arthritis":             ("M06.9",  "Rheumatoid arthritis"),
    "cirrhosis":                        ("K74.60", "Cirrhosis of liver"),
}

# ---------------------------------------------------------------------------
# NegEx / ConText trigger sets
# ---------------------------------------------------------------------------

# Phrases that look like negation but are not -- checked first so they do not
# fire the negation rule. This is NegEx's "pseudo-negation" list.
PSEUDO_NEGATION = [
    "no increase", "no change", "not able to rule out", "no significant change",
    "cannot be excluded", "not necessarily", "no further",
]

# Negation triggers that scope FORWARD from the trigger.
PRE_NEGATION = [
    "no evidence of", "no signs of", "no history of", "not consistent with",
    "denies", "denied", "rules out", "ruled out", "free of", "negative for",
    "without evidence of", "without any evidence of", "no complaints of",
    "no longer", "resolved", "without", "no", "not",
]

# Negation triggers that scope BACKWARD toward the start of the segment.
POST_NEGATION = ["is ruled out", "are ruled out", "was ruled out", "unlikely", "declined"]

# Terms that stop a negation scope early (NegEx termination terms).
TERMINATION = [
    "but", "however", "although", "though", "aside from", "except",
    "apart from", "secondary to", "as well as", "which", "still", "yet",
]

# ConText: experiencer axis -- the finding belongs to someone else.
FAMILY_TRIGGERS = [
    "family history", "father", "mother", "brother", "sister", "son",
    "daughter", "parents", "sibling", "maternal", "paternal", "grandmother",
    "grandfather", "fh of",
]

# ConText: temporality axis -- the finding is conditional or not current.
HYPOTHETICAL_TRIGGERS = [
    "if", "should", "in case of", "return if", "call if", "risk of",
    "rule out", "r/o", "possible", "possibly", "suspected", "concern for",
    "differential includes", "consider", "screen for", "monitor for",
    "at risk for", "prophylaxis", "to prevent", "counseled on", "educated on",
]

HISTORICAL_TRIGGERS = ["history of", "h/o", "hx of", "status post", "s/p", "previously", "past medical history"]

SCOPE_WINDOW = 6  # tokens; NegEx's original heuristic


@dataclass
class RuleFinding:
    """One condition mention located by the rule engine."""
    text: str
    icd10: str
    label: str
    start: int
    end: int
    negated: bool = False
    family: bool = False
    hypothetical: bool = False
    historical: bool = False
    sentence: str = ""
    triggers: list[str] = field(default_factory=list)

    @property
    def assertion(self) -> str:
        """Collapse the assertion axes into a single status label."""
        if self.negated:
            return "negated"
        if self.family:
            return "family_history"
        if self.hypothetical:
            return "hypothetical"
        if self.historical:
            return "historical"
        return "present"

    @property
    def codeable(self) -> bool:
        """Only conditions asserted as present in the patient are codeable."""
        return self.assertion == "present"

    def to_dict(self) -> dict:
        d = asdict(self)
        d["assertion"] = self.assertion
        d["codeable"] = self.codeable
        return d


def split_sentences(text: str) -> list[tuple[str, int]]:
    """Naive sentence splitter that also breaks on newlines and bullets.

    Clinical notes are not prose -- they are fragments, headers, and lists --
    so line breaks carry as much boundary information as periods do.
    """
    spans: list[tuple[str, int]] = []
    for chunk in re.finditer(r"[^\n\r]+", text):
        line, base = chunk.group(), chunk.start()
        for sent in re.finditer(r"[^.;]+[.;]?", line):
            s = sent.group().strip()
            if s:
                spans.append((s, base + sent.start()))
    return spans


def _tokens_with_offsets(sentence: str) -> list[tuple[str, int]]:
    return [(m.group().lower(), m.start()) for m in re.finditer(r"[A-Za-z0-9/']+", sentence)]


def _phrase_hits(sentence_lower: str, phrases: Iterable[str]) -> list[tuple[str, int]]:
    """Locate any of `phrases` in the sentence, longest-first to avoid
    'no' shadowing 'no evidence of'."""
    hits = []
    for p in sorted(phrases, key=len, reverse=True):
        for m in re.finditer(r"\b" + re.escape(p) + r"\b", sentence_lower):
            hits.append((p, m.start()))
    return hits


def _in_forward_scope(trigger_pos: int, target_pos: int, sentence_lower: str) -> bool:
    """True if target falls inside the trigger's forward window, with the
    window truncated at the first termination term."""
    if target_pos <= trigger_pos:
        return False
    span = sentence_lower[trigger_pos:target_pos]
    for term in TERMINATION:
        if re.search(r"\b" + re.escape(term) + r"\b", span):
            return False
    n_tokens = len(re.findall(r"[A-Za-z0-9/']+", span))
    return n_tokens <= SCOPE_WINDOW


def extract(text: str) -> list[RuleFinding]:
    """Run the full rule pipeline over a clinical note."""
    findings: list[RuleFinding] = []

    for sentence, base in split_sentences(text):
        low = sentence.lower()

        # Mask pseudo-negations so they cannot trigger the negation rule.
        masked = low
        for pn in PSEUDO_NEGATION:
            masked = masked.replace(pn, "#" * len(pn))

        neg_hits = _phrase_hits(masked, PRE_NEGATION)
        post_neg_hits = _phrase_hits(masked, POST_NEGATION)
        fam_hits = _phrase_hits(low, FAMILY_TRIGGERS)
        hyp_hits = _phrase_hits(low, HYPOTHETICAL_TRIGGERS)
        hist_hits = _phrase_hits(low, HISTORICAL_TRIGGERS)

        # Match conditions longest-first so "chronic kidney disease stage 4"
        # wins over a hypothetical shorter entry.
        for surface in sorted(CONDITION_LEXICON, key=len, reverse=True):
            icd10, label = CONDITION_LEXICON[surface]
            for m in re.finditer(r"\b" + re.escape(surface) + r"\b", low):
                pos = m.start()

                # Skip if this span is already covered by a longer match.
                if any(f.sentence == sentence and f.start <= base + pos < f.end
                       for f in findings):
                    continue

                trig: list[str] = []
                negated = any(_in_forward_scope(tp, pos, masked) for _, tp in neg_hits)
                if negated:
                    trig += [t for t, tp in neg_hits if _in_forward_scope(tp, pos, masked)]

                # Backward-scoping negation ("... pneumonia was ruled out")
                for t, tp in post_neg_hits:
                    if tp > pos and _in_forward_scope(pos, tp, masked):
                        negated, _ = True, trig.append(t)

                family = any(fp < pos for _, fp in fam_hits)
                if family:
                    trig += [t for t, fp in fam_hits if fp < pos]

                hypothetical = any(_in_forward_scope(hp, pos, low) or hp < pos
                                   for _, hp in hyp_hits)
                if hypothetical:
                    trig += [t for t, hp in hyp_hits if _in_forward_scope(hp, pos, low) or hp < pos]

                historical = any(hp < pos for _, hp in hist_hits)
                if historical:
                    trig += [t for t, hp in hist_hits if hp < pos]

                findings.append(RuleFinding(
                    text=sentence[pos:pos + len(surface)],
                    icd10=icd10,
                    label=label,
                    start=base + pos,
                    end=base + pos + len(surface),
                    negated=negated,
                    family=family,
                    hypothetical=hypothetical,
                    historical=historical,
                    sentence=sentence.strip(),
                    triggers=sorted(set(trig)),
                ))

    findings.sort(key=lambda f: f.start)
    return findings


if __name__ == "__main__":  # pragma: no cover
    demo = (
        "Patient denies chest pain. No evidence of pneumonia on imaging.\n"
        "Family history of type 2 diabetes in mother.\n"
        "Assessment: CKD stage 4, stable. Continue losartan.\n"
        "Return if symptoms of CHF develop."
    )
    for f in extract(demo):
        print(f"{f.icd10:<8} {f.label:<38} {f.assertion:<15} {f.triggers}")
