# Cotiviti Intern Assessment — Abdul Naafe

**Topic:** Clinical Natural Language Technology for Health Care
**Focus areas:** Past, Present, & Future Approaches · NLP · OCR · Computer Vision · LLM · LMM

---

## Deliverables

| # | Deliverable | File |
|---|---|---|
| 1 | Written report (2 pages + APA references) | [`Report.docx`](Report.docx) |
| 2 | Hackathon proof of concept | [`poc/`](poc/) — see [`poc/README.md`](poc/README.md) |
| 3 | Slide presentation (10 slides) | [`Presentation.pptx`](Presentation.pptx) |
| 4 | Video walkthrough | [`Video.mp4`](Video.mp4) |
| 5 | Resume | [`Resume.pdf`](Resume.pdf) |
| — | NVIDIA certificate (supporting) | [`NVIDIA-Certificate.pdf`](NVIDIA-Certificate.pdf) — *Building LLM Applications With Prompt Engineering* |

Supplementary (not required, included for depth): [`supplementary/clinical-nlp-deep-research.pdf`](supplementary/clinical-nlp-deep-research.pdf) — a 21-page literature review with 47 sources that the 2-page report is distilled from.

---

## The argument in three findings

**1. Exam scores no longer predict clinical performance.** BRIDGE evaluated 95 LLMs on 87 tasks built from real clinical data across nine languages. The strongest model scores ~92 on standardized medical examinations and **44.8%** on BRIDGE.

**2. General-purpose models have overtaken specialized clinical products.** A 2026 *Nature Medicine* evaluation found GPT-5.2, Gemini 3.1 Pro, and Claude Opus 4.6 beat two commercial clinical AI tools across all three evaluations, including 100 real physician queries reviewed blind by 12 clinicians. The model layer is commoditizing.

**3. Deployment succeeds only where a human reviews every output.** Ambient documentation has randomized trial evidence. Autonomous clinical decision support has benchmarks.

Together these relocate durable advantage away from models and toward **grounding** — proprietary data, domain expertise, and workflow integration. That is Cotiviti's position, not a model vendor's.

---

## The proof of concept

**ChartProof** — *does the note actually support the code?*

Reads a clinical note and produces HCC-mapped diagnosis codes two ways, then measures the gap.

![POC result](docs/poc-result.png)

- **Rule pipeline** — regex NER + NegEx (Chapman 2001) and ConText (Harkema 2009). The pre-neural approach, ~200 lines, fully auditable.
- **LLM pipeline** — Claude returns each code with a verbatim evidence span, an assertion status, and a **MEAT** assessment (Monitor / Evaluate / Assess / Treat — the CMS documentation standard that decides whether a diagnosis is codeable at all).
- **Crosswalk** — ICD-10 → CMS-HCC → RAF weight.

On three synthetic charts, **42% of the RAF the rule pipeline would submit is not supported by the notes** — negated findings, family history, and problem-list entries with no documented clinical action. That is the payment-integrity and risk-adjustment-accuracy problem in one number.

### Run it

```bash
python3 -m venv .venv && .venv/bin/pip install -r poc/requirements.txt
```

```bash
.venv/bin/python poc/run.py
```

```bash
.venv/bin/streamlit run poc/app.py
```

Both run offline against cached results — which are **real `claude-opus-5` output**, captured from live API calls. `--live` makes fresh calls (needs `ANTHROPIC_API_KEY` in `.env`).

---

## Honesty notes

Things a reviewer should know without having to dig for them:

- **All clinical notes are synthetic.** Written for this demo, marked as such in their headers. No PHI anywhere in this repository.
- **The RAF weights are illustrative.** A 24-row teaching subset mirroring the CMS-HCC V28 *structure*, not the official model files. HCC hierarchies and demographic terms are not implemented.
- **The shipped LLM results are real Claude output**, captured from live API calls and cached so the demo runs instantly and offline. Each carries `_provenance: "live-api"` and the model ID, displayed in both the CLI and the UI. See [`poc/README.md`](poc/README.md#result-provenance).
- **n=3.** The 42% figure characterizes these three synthetic charts. It is a demonstration of a mechanism, not a validation study.
- Full limitations list: [`poc/README.md`](poc/README.md#stated-limitations).

---

## Repository layout

```
Report.docx                 2-page report + APA references (graded deliverable)
Presentation.pptx           10-slide deck
poc/
  run.py                    CLI runner
  app.py                    Streamlit UI
  build_fixtures.py         regenerates the offline reference fixtures
  pipeline/
    rules.py                NegEx / ConText rule engine
    llm.py                  Claude structured extraction + MEAT
    hcc.py                  ICD-10 → HCC → RAF crosswalk
    compare.py              side-by-side comparison
  data/
    notes/                  3 synthetic clinical notes
    hcc_crosswalk.csv       illustrative CMS-HCC V28-style subset
    cached/                 LLM result fixtures
supplementary/              21-page deep-research report (PDF + LaTeX source)
build_report.py             regenerates Report.docx
build_slides.py             regenerates Presentation.pptx
```

Both documents are generated from scripts, so they are reproducible and diffable rather than binary-only.

---

## Method

Research was conducted on 7 August 2026 via structured web and literature searching, with primary records retrieved and verified directly for the load-bearing citations (JAMIA ambient documentation study, the ambient-scribe RCT, and BRIDGE). Sources were weighted in three tiers: peer-reviewed primary studies and systematic reviews carry the substantive claims; preprints are used for recent results and flagged as such; industry and trade sources are used only for deployment context. Known limitations of the method — search-engine mediation, recency skew, English-language bias, and publication bias — are stated in the supplementary report's methods appendix.
