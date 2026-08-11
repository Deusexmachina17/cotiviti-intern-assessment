# ChartProof — Proof of Concept

**Does the note actually support the code?**

Reads a clinical progress note and returns HCC-mapped diagnosis codes two ways:
a **rule-based pipeline** (the 1990s–2000s approach: regex NER + NegEx/ConText
assertion detection) and an **LLM pipeline** (Claude, extracting evidence spans
and applying MEAT documentation criteria). It then scores both against an
ICD-10 → CMS-HCC crosswalk and shows the RAF gap between them.

The gap is the point. On the three synthetic charts shipped here, **42% of the
RAF the rule pipeline would submit is not supported by the notes** — negated
findings, family history, and problem-list entries with no documented clinical
action.

## Run it

```bash
python3 -m venv .venv && .venv/bin/pip install -r poc/requirements.txt
```

```bash
.venv/bin/python poc/run.py
```

```bash
.venv/bin/streamlit run poc/app.py
```

Both run offline and instantly against cached results — which are **real
`claude-opus-5` output**, captured from live API calls. To make *fresh* calls, put
your key in a `.env` file at the repo root:

```bash
cp .env.example .env
```

Open `.env`, paste your key after the `=`, and save. Then:

```bash
.venv/bin/python poc/run.py --live
```

`.env` is gitignored and will never be committed. An exported `ANTHROPIC_API_KEY`
environment variable also works and takes precedence over the file.

## How it works

| Stage | File | What it does |
|---|---|---|
| 1. Rules | `pipeline/rules.py` | ~200 lines of regex + NegEx (Chapman 2001) and ConText (Harkema 2009). Assigns each condition mention an assertion: present / negated / family_history / hypothetical / historical. |
| 2. LLM | `pipeline/llm.py` | Claude returns structured findings via the SDK's `messages.parse()` — ICD-10 code, verbatim evidence span, assertion, and the four MEAT booleans. |
| 3. Crosswalk | `pipeline/hcc.py` | ICD-10 → CMS-HCC category → RAF weight, deduplicated by category. |
| 4. Compare | `pipeline/compare.py` | Joins both pipelines by code and buckets each into rules-only / llm-only / both / neither. |

A code is **codeable** only if all three hold: asserted present, MEAT-supported,
and present in the crosswalk vocabulary. The rule pipeline can only ever check the
first — which is exactly why it over-captures.

### MEAT

The documentation standard CMS auditors apply. A condition must be **M**onitored,
**E**valuated, **A**ssessed, or **T**reated in the encounter to be codeable for
the year. "Rheumatoid arthritis" sitting in a problem list with no action
documented is real, and is not codeable. No rule pipeline can judge this; it
requires reading the note.

### Grounding against hallucination

The LLM is given the crosswalk vocabulary and told to use only those codes. Any
code it returns outside that vocabulary is flagged `in_vocabulary=False` and
excluded from scoring rather than silently accepted.

## Result provenance

Every LLM result carries a `_provenance` field and the model ID, shown in both
the CLI and the UI:

- **`live-api`** — a real Claude API call, cached after the fact. **This is what
  ships in this repo**: all three notes in `data/cached/` are genuine
  `claude-opus-5` responses, so the demo runs offline and instantly while still
  showing real model output.
- **`authored-reference`** — hand-authored fixtures matching the response
  schema, used as a fallback when no API key is available. Regenerate with
  `python poc/build_fixtures.py` if you need the offline-only path.

Pass `--live` to make fresh calls and overwrite the cache.

## Stated limitations

This is a hackathon POC. It is deliberately not production code.

1. **The RAF weights are illustrative.** `data/hcc_crosswalk.csv` is a 24-row
   teaching subset mirroring the CMS-HCC V28 *structure*. The real model has
   ~9,500 mapped codes. Weights are representative, not authoritative.
2. **No HCC hierarchies.** Real CMS logic suppresses a lower-severity HCC when a
   higher one in the same hierarchy is present. This dedupes by category only,
   so a chart with both uncomplicated and complicated diabetes over-counts.
3. **No demographic or interaction terms.** A real RAF score includes age, sex,
   dual/institutional status, and disease-interaction coefficients.
4. **The condition lexicon is ~35 surface forms.** Production systems map
   against SNOMED CT / UMLS.
5. **The rule pipeline's context window is line-bounded.** Because it segments on
   newlines before sentences, a family-history trigger separated from its
   condition by a line wrap is missed — visible in `note_03.txt`, where "Father"
   ends one line and "had coronary artery disease" begins the next, so CAD is
   scored as present. This is a faithful reproduction of how NegEx/ConText
   behave on wrapped clinical text, not a contrived example.
6. **n=3 synthetic notes.** No validation, no inter-rater comparison, no
   ground-truth annotation. The 42% figure characterizes these three charts and
   nothing more.

## Data

All three notes in `data/notes/` are synthetic, written for this demo, and
marked as such in their headers. No PHI is present anywhere in this repository.
