"""
ChartProof -- Streamlit demo UI.

    streamlit run poc/app.py

Same pipeline as run.py, with a front end suited to a screenshare.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))

from pipeline import compare  # noqa: E402

NOTES = Path(__file__).resolve().parent / "data" / "notes"

st.set_page_config(page_title="ChartProof", page_icon="🩺", layout="wide")

st.title("🩺 ChartProof")
st.markdown("#### Does the note actually support the code?")
st.caption(
    "Proof of concept — Cotiviti intern assessment. Compares a 1990s-era rule pipeline "
    "(NegEx/ConText) against an LLM that also applies MEAT documentation criteria. "
    "All notes are synthetic; no PHI."
)

# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.header("Chart")
    choice = st.selectbox("Select note", sorted(p.name for p in NOTES.glob("*.txt")))
    live = st.toggle(
        "Live Claude API call",
        value=False,
        help="Off: uses the offline reference fixtures shipped with the repo. "
             "On: calls the Claude API (needs ANTHROPIC_API_KEY).",
    )
    st.divider()
    st.markdown(
        "**Pipeline**\n\n"
        "1. **Rule pipeline** — regex NER + NegEx/ConText assertion\n"
        "2. **LLM + MEAT pipeline** — a language model (Claude) extracts codes, "
        "evidence spans, and MEAT judgements\n"
        "3. Crosswalk — ICD-10 → CMS-HCC → RAF\n\n"
        "**Codeable** requires all three: asserted present, MEAT-supported, "
        "and a real code in the vocabulary."
    )

note = (NOTES / choice).read_text()

try:
    cmp = compare.run(note, live=live)
except Exception as exc:  # noqa: BLE001
    st.error(f"Extraction failed: `{type(exc).__name__}: {exc}`")
    st.info("If you enabled the live API toggle, check that ANTHROPIC_API_KEY is set.")
    st.stop()

badge = {"live-api": "🟢 real claude-opus-5 output",
         "authored-reference": "🟡 hand-authored reference fixture (not model output)"}
st.info(f"LLM result source: {badge.get(cmp.provenance, cmp.provenance)}")

# ---------------------------------------------------------------- scores
c1, c2, c3 = st.columns(3)
c1.metric("Rule pipeline RAF", f"{cmp.rule_raf:.3f}")
c2.metric("LLM + MEAT pipeline RAF", f"{cmp.llm_raf:.3f}")
c3.metric(
    "Unsupported RAF",
    f"{cmp.raf_delta:+.3f}",
    delta=f"{len(cmp.bucket('rules-only'))} codes at risk",
    delta_color="inverse",
)

risk = cmp.bucket("rules-only")
if risk:
    st.error(
        f"**{len(risk)} code(s) the rule pipeline would submit are not supported by the note.** "
        f"That is {cmp.raf_delta:.3f} RAF that would be recovered on audit."
    )
else:
    st.success("No unsupported codes — both pipelines agree on what this chart supports.")

# ---------------------------------------------------------------- table
st.subheader("Code-by-code comparison")

LABEL = {"rules-only": "⚠️ rules only (audit risk)", "llm-only": "➕ LLM only (missed capture)",
         "both": "✅ both agree", "neither": "— neither"}

df = pd.DataFrame([{
    "ICD-10": r.icd10,
    "Condition": r.label,
    "Rules": "CODE" if r.rule_codeable else (r.rule_status or "—"),
    "LLM": "CODE" if r.llm_codeable else (r.llm_status or "—"),
    "MEAT": ", ".join(r.llm_meat) or "—",
    "Verdict": LABEL[r.agreement],
} for r in cmp.rows])


def _shade(row):
    colour = {"⚠️ rules only (audit risk)": "background-color:#fde2e1",
              "➕ LLM only (missed capture)": "background-color:#fff4d6",
              "✅ both agree": "background-color:#e3f5e6"}.get(row["Verdict"], "")
    return [colour] * len(row)


st.dataframe(df.style.apply(_shade, axis=1), width="stretch", hide_index=True)

# ---------------------------------------------------------------- detail
left, right = st.columns(2)

with left:
    st.subheader("Evidence")
    st.caption("Every LLM code is tied to a verbatim span — that is what makes it auditable.")
    for r in cmp.rows:
        if not r.llm_evidence:
            continue
        icon = {"rules-only": "⚠️", "llm-only": "➕", "both": "✅"}.get(r.agreement, "—")
        with st.expander(f"{icon} {r.icd10} — {r.label}"):
            st.markdown(f"> {r.llm_evidence}")
            st.markdown(f"**Assertion:** `{r.llm_status}` &nbsp;&nbsp; "
                        f"**MEAT:** {', '.join(r.llm_meat) or 'none'}")
            if r.llm_reasoning:
                st.caption(r.llm_reasoning)

with right:
    st.subheader("Documentation gaps")
    st.caption("Revenue the chart could support if the clinician documented more.")
    for g in cmp.gaps:
        st.warning(g)

    st.subheader("HCC categories captured")
    if cmp.llm_hccs:
        st.dataframe(
            pd.DataFrame([{"HCC": e.hcc, "Category": e.hcc_label, "RAF": e.raf_weight}
                          for e in cmp.llm_hccs]),
            width="stretch", hide_index=True,
        )
    else:
        st.write("_None — this chart supports no risk-adjusting diagnoses._")

with st.expander("View source note"):
    st.text(note)

st.divider()
st.caption(
    "RAF weights are an illustrative 24-row subset mirroring the CMS-HCC V28 structure — "
    "not the official model files. See poc/README.md for stated limitations."
)
