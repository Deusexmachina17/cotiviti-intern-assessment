"""Build Presentation.pptx — overview of the report and the POC."""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION

NAVY = RGBColor(0x10, 0x34, 0x60)
TEAL = RGBColor(0x00, 0x72, 0x80)
RUST = RGBColor(0xB0, 0x54, 0x20)
GREY = RGBColor(0x58, 0x60, 0x70)
LIGHT = RGBColor(0xF2, 0xF4, 0xF7)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREEN = RGBColor(0x00, 0x9E, 0x73)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
W, H = prs.slide_width, prs.slide_height


def slide():
    return prs.slides.add_slide(BLANK)


def rect(s, x, y, w, h, fill=None, line=None):
    from pptx.enum.shapes import MSO_SHAPE
    shp = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
    shp.shadow.inherit = False
    return shp


def text(s, x, y, w, h, runs, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.0):
    """runs: list of (text, size, bold, color) or list-of-lists for paragraphs."""
    tb = s.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    if runs and not isinstance(runs[0], list):
        runs = [runs]
    for i, para_runs in enumerate(runs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        p.space_after = Pt(6)
        for txt, size, bold, colour in para_runs:
            r = p.add_run()
            r.text = txt
            r.font.size = Pt(size)
            r.font.bold = bold
            r.font.color.rgb = colour
            r.font.name = "Calibri"
    return tb


def header(s, title, kicker=None):
    rect(s, 0, 0, W, Inches(0.11), fill=NAVY)
    y = Inches(0.42)
    if kicker:
        text(s, Inches(0.7), y, Inches(12), Inches(0.32),
             [(kicker.upper(), 12, True, TEAL)])
        y = Inches(0.78)
    text(s, Inches(0.7), y, Inches(12), Inches(0.7), [(title, 30, True, NAVY)])


def bullets(s, x, y, w, items, size=15, gap=0.62):
    for i, (lead, rest) in enumerate(items):
        yy = y + Inches(gap * i)
        rect(s, x, yy + Inches(0.09), Inches(0.06), Inches(0.19), fill=TEAL)
        runs = [(lead + " ", size, True, NAVY)]
        if rest:
            runs.append((rest, size, False, GREY))
        text(s, x + Inches(0.2), yy, w, Inches(gap), runs, spacing=0.95)


# ══════════════════════════════════════════════ 1  TITLE
s = slide()
rect(s, 0, 0, W, H, fill=NAVY)
rect(s, Inches(0.9), Inches(2.5), Inches(1.5), Inches(0.07), fill=TEAL)
text(s, Inches(0.9), Inches(2.75), Inches(11.5), Inches(1.6),
     [("Clinical Natural Language\nTechnology for Health Care", 44, True, WHITE)], spacing=1.05)
text(s, Inches(0.9), Inches(4.55), Inches(11), Inches(0.6),
     [("Past, Present, and Future Approaches — and What They Mean for Cotiviti", 19, False,
       RGBColor(0xBF, 0xD4, 0xE8))])
text(s, Inches(0.9), Inches(5.9), Inches(11), Inches(0.9),
     [[("Abdul Naafe", 16, True, WHITE)],
      [("Intern Assessment  ·  August 7, 2026", 13, False, RGBColor(0x9F, 0xB4, 0xCC))]])

# ══════════════════════════════════════════════ 2  CONCEPT
s = slide()
header(s, "One stack, five layers", "Defining the concept")
text(s, Inches(0.7), Inches(1.55), Inches(12), Inches(0.5),
     [("~80% of EHR content is unstructured narrative. A single chart may cross all five layers "
       "before it can be queried.", 15, False, GREY)])

LAYERS = [
    ("OCR /\nDocument AI", "Faxes, scans,\nhandwriting"),
    ("NLP", "Concepts, negation,\ncoding"),
    ("Computer\nVision", "Signal never\nwritten down"),
    ("LLM", "Reasoning\nover text"),
    ("LMM", "Text + image\ntogether"),
]
bw, gap0 = Inches(2.28), Inches(0.15)
x0 = Inches(0.7)
for i, (name, desc) in enumerate(LAYERS):
    x = x0 + i * (bw + gap0)
    rect(s, x, Inches(2.35), bw, Inches(1.75), fill=LIGHT)
    rect(s, x, Inches(2.35), bw, Inches(0.06), fill=TEAL)
    text(s, x + Inches(0.15), Inches(2.6), bw - Inches(0.3), Inches(0.8),
         [(name, 16, True, NAVY)], align=PP_ALIGN.CENTER)
    text(s, x + Inches(0.15), Inches(3.42), bw - Inches(0.3), Inches(0.6),
         [(desc, 11.5, False, GREY)], align=PP_ALIGN.CENTER)

text(s, Inches(0.7), Inches(4.55), Inches(12), Inches(0.4),
     [("Four eras — each dissolved the last bottleneck and created a new one", 17, True, NAVY)])
ERAS = [
    ("Symbolic", "1960s–2010", "rule authoring"),
    ("Statistical", "2006–2018", "feature engineering"),
    ("Transformers", "2018–2022", "labelled data"),
    ("Foundation models", "2022–", "evaluation & governance"),
]
ew = Inches(2.9)
for i, (name, yrs, bottleneck) in enumerate(ERAS):
    x = Inches(0.7) + i * (ew + Inches(0.15))
    rect(s, x, Inches(5.1), ew, Inches(1.35), fill=None, line=RGBColor(0xD5, 0xDB, 0xE3))
    text(s, x + Inches(0.15), Inches(5.22), ew - Inches(0.3), Inches(0.9),
         [[(name, 14.5, True, NAVY)],
          [(yrs, 11, False, GREY)],
          [("bottleneck: " + bottleneck, 11, False, RUST)]], spacing=0.95)

text(s, Inches(0.7), Inches(6.65), Inches(12), Inches(0.4),
     [("Today's bottleneck is not capability. It is knowing whether these systems work.",
       15, True, RUST)])

# ══════════════════════════════════════════════ 3  VALIDATION GAP
s = slide()
header(s, "Exam scores do not predict clinical performance", "Trend 1 · the validation gap")

cd = CategoryChartData()
cd.categories = ["Medical exams", "BRIDGE\n(real clinical tasks)"]
cd.add_series("Score (%)", (92, 44.8))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.8), Inches(1.75),
                        Inches(6.0), Inches(4.6), cd)
ch = gf.chart
ch.has_legend = False
ch.has_title = False
plot = ch.plots[0]
plot.gap_width = 90
plot.has_data_labels = True
dl = plot.data_labels
dl.font.size = Pt(20)
dl.font.bold = True
dl.font.color.rgb = NAVY
pts = plot.series[0].points
pts[0].format.fill.solid(); pts[0].format.fill.fore_color.rgb = TEAL
pts[1].format.fill.solid(); pts[1].format.fill.fore_color.rgb = RUST
va = ch.value_axis
va.maximum_scale, va.minimum_scale = 100.0, 0.0
va.has_major_gridlines = True
va.tick_labels.font.size = Pt(12)
ch.category_axis.tick_labels.font.size = Pt(13)

bullets(s, Inches(7.2), Inches(2.0), Inches(5.4), [
    ("95 LLMs", "evaluated on 87 tasks built from real clinical data"),
    ("9 languages,", "14 specialties, triage through billing"),
    ("Best model: 44.8%", "— fewer than half of ordinary clinical tasks"),
], size=16, gap=0.95)
rect(s, Inches(7.2), Inches(5.0), Inches(5.4), Inches(1.25), fill=LIGHT)
text(s, Inches(7.45), Inches(5.2), Inches(5.0), Inches(0.9),
     [("Benchmarks that look like exams reward recall under clean conditions. "
       "Real notes are fragmentary, contradictory, and often missing the answer.",
       13.5, False, GREY)])
text(s, Inches(0.8), Inches(6.6), Inches(12), Inches(0.4),
     [("Wu et al., 2026 · Nature Biomedical Engineering", 11, False, GREY)])

# ══════════════════════════════════════════════ 4  THE INVERSION
s = slide()
header(s, "General-purpose models now beat clinical AI products", "Trend 2 · the inversion")

rect(s, Inches(0.7), Inches(1.7), Inches(5.9), Inches(2.5), fill=LIGHT)
text(s, Inches(1.0), Inches(1.95), Inches(5.3), Inches(2.0),
     [[("Specialized clinical AI", 18, True, GREY)],
      [("OpenEvidence · UpToDate Expert AI", 13.5, False, GREY)],
      [("Performed comparably to Google's AI Overview "
        "on real physician questions.", 14, False, GREY)]], spacing=1.05)

rect(s, Inches(6.75), Inches(1.7), Inches(5.9), Inches(2.5), fill=NAVY)
text(s, Inches(7.05), Inches(1.95), Inches(5.3), Inches(2.0),
     [[("General-purpose frontier models", 18, True, WHITE)],
      [("GPT-5.2 · Gemini 3.1 Pro · Claude Opus 4.6", 13.5, False, RGBColor(0xBF, 0xD4, 0xE8))],
      [("Won all three evaluations. Clinicians preferred their answers.",
        14, False, WHITE)]], spacing=1.05)

bullets(s, Inches(0.7), Inches(4.5), Inches(12), [
    ("Design:", "500 MedQA + 500 HealthBench + 100 real physician queries; "
                "12 clinicians, blinded, 1,800 annotations"),
    ("Implication:", "the model layer is commoditizing — durable advantage moves to data, "
                     "workflow, and grounding"),
    ("Uncomfortable corollary:", "the better-performing systems are the ones facing the least "
                                 "regulatory oversight"),
], size=15.5, gap=0.68)
text(s, Inches(0.7), Inches(6.75), Inches(12), Inches(0.4),
     [("Vishwanath et al., 2026 · Nature Medicine", 11, False, GREY)])

# ══════════════════════════════════════════════ 5  WHERE IT WORKS
s = slide()
header(s, "Deployment succeeds where a human checks every output", "Trend 3 · what is actually in production")

COLS = [
    ("Ambient documentation", "Randomized trials", "Deployed at scale", GREEN),
    ("Information extraction", "Retrospective, single-site", "Mature, weakly validated", TEAL),
    ("Automated ICD coding", "35 studies · 3 externally validated", "Strong common, weak rare", RUST),
    ("Clinical decision support", "Benchmarks only", "44.8% on real tasks", RUST),
]
cw = Inches(2.95)
for i, (name, evidence, status, colour) in enumerate(COLS):
    x = Inches(0.7) + i * (cw + Inches(0.16))
    rect(s, x, Inches(1.85), cw, Inches(2.65), fill=LIGHT)
    rect(s, x, Inches(1.85), cw, Inches(0.09), fill=colour)
    text(s, x + Inches(0.2), Inches(2.1), cw - Inches(0.4), Inches(2.2),
         [[(name, 15.5, True, NAVY)],
          [("Evidence", 10.5, True, colour)],
          [(evidence, 12.5, False, GREY)],
          [("Status", 10.5, True, colour)],
          [(status, 12.5, False, GREY)]], spacing=0.95)

rect(s, Inches(0.7), Inches(4.85), Inches(11.95), Inches(1.5), fill=NAVY)
text(s, Inches(1.05), Inches(5.1), Inches(11.3), Inches(1.1),
     [[("The pattern:", 17, True, WHITE),
       ("  a constrained task, an available ground truth, and a clinician reviewing every "
        "output before it takes effect.", 17, False, RGBColor(0xD8, 0xE4, 0xF0))],
      [("Ambient scribing has all three — which is why it has randomized evidence while "
        "decision support has benchmarks.", 13.5, False, RGBColor(0x9F, 0xB4, 0xCC))]],
     spacing=1.05)

# ══════════════════════════════════════════════ 6  OPPORTUNITIES / THREATS
s = slide()
header(s, "Opportunities and threats for Cotiviti", "Strategic read")

rect(s, Inches(0.7), Inches(1.7), Inches(5.9), Inches(4.9), fill=None,
     line=RGBColor(0xD5, 0xDB, 0xE3))
rect(s, Inches(0.7), Inches(1.7), Inches(5.9), Inches(0.5), fill=GREEN)
text(s, Inches(0.95), Inches(1.78), Inches(5.4), Inches(0.4),
     [("OPPORTUNITIES", 15, True, WHITE)])
bullets(s, Inches(0.95), Inches(2.4), Inches(5.4), [
    ("Grounding is the moat.", "Frontier models know the literature, not your members, "
                               "contracts, or coding patterns."),
    ("Documentation integrity.", "MEAT judgement needs reading — serves payment integrity "
                                 "and risk-adjustment accuracy at once."),
    ("The document front door.", "Record retrieval is a cost center; OCR fails on handwriting."),
    ("Evaluation as a product.", "A payer-grade harness is a procurement differentiator."),
], size=13.5, gap=1.02)

rect(s, Inches(6.75), Inches(1.7), Inches(5.9), Inches(4.9), fill=None,
     line=RGBColor(0xD5, 0xDB, 0xE3))
rect(s, Inches(6.75), Inches(1.7), Inches(5.9), Inches(0.5), fill=RUST)
text(s, Inches(7.0), Inches(1.78), Inches(5.4), Inches(0.4),
     [("THREATS", 15, True, WHITE)])
bullets(s, Inches(7.0), Inches(2.4), Inches(5.4), [
    ("Commoditization cuts both ways.", "\"We have a clinical model\" is no longer a pitch."),
    ("Regulatory divergence.", "Unregulated in the US under the Cures Act CDS exemption; "
                              "high-risk under the EU AI Act."),
    ("Bias propagation.", "Stigmatizing language skews LLM decisions — automating it scales "
                          "disparities."),
    ("Weak external validation.", "3 of 35 coding studies validated off-site. Treat all claims "
                                  "as upper bounds."),
], size=13.5, gap=1.02)

# ══════════════════════════════════════════════ 7  POC ARCHITECTURE
s = slide()
header(s, "HCC Risk-Adjustment Coding Assistant", "Proof of concept · what I built")
text(s, Inches(0.7), Inches(1.5), Inches(12), Inches(0.4),
     [("Same synthetic note, two pipelines, one crosswalk — then measure the gap between them.",
       15, False, GREY)])

STEPS = [
    ("Clinical note", "3 synthetic charts\nno PHI", GREY),
    ("Rule pipeline", "regex NER +\nNegEx / ConText", RUST),
    ("LLM pipeline", "Claude: evidence\nspans + MEAT", TEAL),
    ("HCC crosswalk", "ICD-10 → HCC\n→ RAF weight", NAVY),
    ("Comparison", "unsupported RAF\n+ doc gaps", GREEN),
]
bw2 = Inches(2.28)
for i, (name, desc, colour) in enumerate(STEPS):
    x = Inches(0.7) + i * (bw2 + Inches(0.16))
    rect(s, x, Inches(2.15), bw2, Inches(1.6), fill=LIGHT)
    rect(s, x, Inches(2.15), bw2, Inches(0.07), fill=colour)
    text(s, x + Inches(0.13), Inches(2.38), bw2 - Inches(0.26), Inches(1.2),
         [[(name, 14.5, True, NAVY)], [(desc, 11.5, False, GREY)]],
         align=PP_ALIGN.CENTER, spacing=0.95)
    if i < len(STEPS) - 1:
        text(s, x + bw2, Inches(2.72), Inches(0.16), Inches(0.4),
             [("›", 20, True, GREY)], align=PP_ALIGN.CENTER)

rect(s, Inches(0.7), Inches(4.1), Inches(11.95), Inches(1.15), fill=NAVY)
text(s, Inches(1.05), Inches(4.28), Inches(11.3), Inches(0.85),
     [[("A code is codeable only if all three hold:", 16, True, WHITE),
       ("  asserted present  ·  MEAT-supported  ·  a real code in the vocabulary",
        16, False, RGBColor(0xD8, 0xE4, 0xF0))],
      [("The rule engine can only ever check the first. That is the whole story.",
        13.5, False, RGBColor(0x9F, 0xB4, 0xCC))]], spacing=1.05)

bullets(s, Inches(0.7), Inches(5.5), Inches(12), [
    ("MEAT =", "Monitor, Evaluate, Assess, Treat — the CMS documentation standard. "
               "A condition on the problem list with no action documented is real, and not codeable."),
    ("Grounded output:", "codes constrained to the crosswalk vocabulary; anything outside it is "
                         "flagged, not scored."),
], size=14, gap=0.62)

# ══════════════════════════════════════════════ 8  POC RESULT
s = slide()
header(s, "42% of rule-derived RAF is not supported by the notes", "Proof of concept · result")

cd = CategoryChartData()
cd.categories = ["Note 1\ndiabetes / CKD", "Note 2\ncardiology", "Note 3\nED, adversarial"]
cd.add_series("Rule pipeline", (0.809, 0.729, 0.384))
cd.add_series("LLM + MEAT", (0.386, 0.729, 0.000))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.8), Inches(1.7),
                        Inches(7.0), Inches(4.3), cd)
ch = gf.chart
ch.has_title = False
ch.has_legend = True
ch.legend.position = XL_LEGEND_POSITION.TOP
ch.legend.include_in_layout = False
ch.legend.font.size = Pt(13)
plot = ch.plots[0]
plot.gap_width = 80
plot.has_data_labels = True
plot.data_labels.font.size = Pt(12)
plot.data_labels.font.bold = True
plot.data_labels.font.color.rgb = GREY
ch.series[0].format.fill.solid(); ch.series[0].format.fill.fore_color.rgb = RUST
ch.series[1].format.fill.solid(); ch.series[1].format.fill.fore_color.rgb = TEAL
ch.value_axis.tick_labels.font.size = Pt(11)
ch.category_axis.tick_labels.font.size = Pt(12)

rect(s, Inches(8.2), Inches(1.85), Inches(4.45), Inches(1.7), fill=RUST)
text(s, Inches(8.5), Inches(2.0), Inches(3.9), Inches(1.4),
     [[("+0.807 RAF", 32, True, WHITE)],
      [("unsupported across 3 charts — 42% of the rule-based total",
        14, False, RGBColor(0xF6, 0xDC, 0xCE))]], spacing=1.0)

bullets(s, Inches(8.2), Inches(3.9), Inches(4.5), [
    ("Note 1:", "rheumatoid arthritis on the problem list, no MEAT documented"),
    ("Note 2:", "pipelines agree — but LLM flags a specificity gap worth 0.192 RAF"),
    ("Note 3:", "every finding negated or family history. Rules still submit 0.384"),
], size=13.5, gap=0.92)
text(s, Inches(0.8), Inches(6.3), Inches(12), Inches(0.5),
     [("Illustrative CMS-HCC V28-style weights on 3 synthetic charts. "
       "Not a validation study — see repo README for stated limitations.", 11.5, False, GREY)])

# ══════════════════════════════════════════════ 9  RECOMMENDATIONS
s = slide()
header(s, "Three options for Cotiviti", "Recommendations")

RECS = [
    ("1", "Build a MEAT-aware documentation integrity service",
     "6–12 months · moderate build on existing chart-review assets",
     "Defends against revenue leakage and audit recovery exposure", GREEN),
    ("2", "Stand up a payer-grade evaluation harness",
     "1–2 quarters · low cost, mostly internal effort",
     "Defends against buying on benchmark claims that fail on real charts", TEAL),
    ("3", "Commit to a two-tier model architecture",
     "12–24 months · infrastructure and MLOps investment",
     "Defends against PHI exposure, cost volatility, vendor lock-in", NAVY),
]
for i, (num, title, horizon, defends, colour) in enumerate(RECS):
    y = Inches(1.75) + i * Inches(1.42)
    rect(s, Inches(0.7), y, Inches(11.95), Inches(1.25), fill=LIGHT)
    rect(s, Inches(0.7), y, Inches(0.1), Inches(1.25), fill=colour)
    text(s, Inches(1.0), y + Inches(0.22), Inches(0.7), Inches(0.8),
         [(num, 34, True, colour)])
    text(s, Inches(1.75), y + Inches(0.16), Inches(10.6), Inches(1.0),
         [[(title, 18, True, NAVY)],
          [(horizon, 12.5, False, GREY), ("     ", 12.5, False, GREY),
           (defends, 12.5, False, colour)]], spacing=1.05)

rect(s, Inches(0.7), Inches(6.05), Inches(11.95), Inches(0.85), fill=NAVY)
text(s, Inches(1.05), Inches(6.22), Inches(11.3), Inches(0.6),
     [[("Sequence matters: ", 15.5, True, WHITE),
       ("start with #2. Without it, Cotiviti cannot tell whether #1 works.",
        15.5, False, RGBColor(0xD8, 0xE4, 0xF0))]])

# ══════════════════════════════════════════════ 10  CLOSE
s = slide()
rect(s, 0, 0, W, H, fill=NAVY)
rect(s, Inches(0.9), Inches(1.9), Inches(1.5), Inches(0.07), fill=TEAL)
text(s, Inches(0.9), Inches(2.2), Inches(11.5), Inches(2.2),
     [[("The models are no longer the differentiator.", 34, True, WHITE)],
      [("The benchmarks no longer predict clinical performance.", 34, True,
        RGBColor(0xBF, 0xD4, 0xE8))]], spacing=1.1)
text(s, Inches(0.9), Inches(4.5), Inches(11.5), Inches(1.2),
     [("Both facts favor an incumbent with proprietary data, deep coding expertise, and direct "
       "access to payer workflow. Cotiviti's advantage is in grounding, evaluating, and "
       "operationalizing models others build — not in building them.",
       17, False, RGBColor(0xD8, 0xE4, 0xF0))], spacing=1.15)
text(s, Inches(0.9), Inches(6.2), Inches(11.5), Inches(0.6),
     [[("Abdul Naafe", 15, True, WHITE)],
      [("Report · POC · repository included in submission", 12.5, False,
        RGBColor(0x9F, 0xB4, 0xCC))]])

prs.save("Presentation.pptx")
print(f"Wrote Presentation.pptx ({len(prs.slides.__iter__.__self__._sldIdLst)} slides)")
