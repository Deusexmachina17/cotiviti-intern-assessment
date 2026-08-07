"""Build Report.docx — 2-page report + APA references on page 3."""

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.shared import Pt, Inches, RGBColor

NAVY = RGBColor(0x10, 0x34, 0x60)

doc = Document()

# ---- page + base style ---------------------------------------------------
for s in doc.sections:
    s.top_margin = s.bottom_margin = Inches(0.8)
    s.left_margin = s.right_margin = Inches(0.9)

normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(10.5)
pf = normal.paragraph_format
pf.line_spacing = 1.08
pf.space_after = Pt(5)


def h(text, size=11.5, space_before=8):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(size)
    r.font.color.rgb = NAVY
    return p


def body(text, space_after=5):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.add_run(text)
    return p


def bullet(label, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.left_indent = Inches(0.25)
    p.add_run(f"{label} ").bold = True
    p.add_run(text)
    return p


# ---- title block ---------------------------------------------------------
t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
t.paragraph_format.space_after = Pt(1)
r = t.add_run("Clinical Natural Language Technology for Health Care")
r.bold = True
r.font.size = Pt(15)
r.font.color.rgb = NAVY

sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
sub.paragraph_format.space_after = Pt(1)
r = sub.add_run("Past, Present, and Future Approaches — and What They Mean for Cotiviti")
r.italic = True
r.font.size = Pt(11)

byline = doc.add_paragraph()
byline.alignment = WD_ALIGN_PARAGRAPH.CENTER
byline.paragraph_format.space_after = Pt(9)
r = byline.add_run("Abdul Naafe  |  August 7, 2026")
r.font.size = Pt(9.5)

# ---- 1. concept ----------------------------------------------------------
h("1. Defining the Concept", space_before=0)
body(
    "Clinical natural language technology is the stack that converts unstructured clinical "
    "communication into computable data. It spans five layers: optical character recognition "
    "(OCR) and document AI, which digitize faxed, scanned, and handwritten records; natural "
    "language processing (NLP), which extracts coded concepts from narrative; computer vision, "
    "which captures clinical signal never written down; large language models (LLMs), which "
    "reason over text; and large multimodal models (LMMs), which process text and images "
    "jointly. The layers matter because roughly 80% of electronic health record content is "
    "unstructured narrative, and a single chart may traverse all five before it can be queried."
)
body(
    "The field has moved through four eras. Rule-based systems such as MedLEE, MetaMap, and "
    "cTAKES encoded clinical knowledge as hand-written grammars — auditable and deterministic, "
    "but brittle across institutions (Savova et al., 2010). Statistical learning replaced rule "
    "authoring with annotated corpora. Transformers replaced feature engineering with transfer "
    "learning. Foundation models removed the labelled-data requirement entirely. Each transition "
    "made the technology more capable and less legible."
)

# ---- 2. trends -----------------------------------------------------------
h("2. Relevant Trends")
bullet(
    "The validation gap is now measured.",
    "BRIDGE evaluated 95 LLMs on 87 tasks drawn from real clinical data across nine languages. "
    "The strongest model scored as high as 92 on standardized medical examinations and 44.8% on "
    "BRIDGE (Wu et al., 2026). Exam performance does not predict clinical performance.",
)
bullet(
    "General-purpose models have overtaken specialized clinical products.",
    "A Nature Medicine evaluation found GPT-5.2, Gemini 3.1 Pro, and Claude Opus 4.6 outperformed "
    "two commercial clinical AI tools across knowledge, alignment, and 100 real physician queries "
    "reviewed blind by 12 clinicians; clinicians preferred the general-purpose outputs "
    "(Vishwanath et al., 2026). The model layer is commoditizing.",
)
bullet(
    "Deployment concentrates where a human reviews every output.",
    "Ambient documentation has randomized evidence — a three-arm trial of 238 physicians found a "
    "9.5% reduction in note time for one product and improved burnout measures overall (Lukac et "
    "al., 2025). Autonomous decision support has benchmarks only.",
)
bullet(
    "Small, fine-tuned models are competitive inside the security perimeter.",
    "Open-weight models matched GPT-4o on structured extraction from free-text radiology reports "
    "(\"Privacy-Ensuring Open-Weights,\" 2025), making on-premises deployment a cost and privacy "
    "advantage rather than a compromise.",
)
bullet(
    "The applied evidence base is thin.",
    "A systematic review of 35 LLM-based ICD coding studies found macro-F1 of 0.70–0.96 on common "
    "codes but a median of 0.42 on rare codes — and only three studies validated outside the "
    "development institution (\"Automatic ICD Coding,\" 2025).",
)

# ---- 3. opportunities ----------------------------------------------------
h("3. Opportunities")
body(
    "The commoditization of the model layer is good news for Cotiviti, because it relocates "
    "durable advantage to exactly what Cotiviti already owns. Frontier models arrive knowing the "
    "medical literature and knowing nothing about a specific payer's members, contracts, claims "
    "history, or coding patterns. That grounding layer — proprietary longitudinal data plus "
    "domain expertise — is the scarce asset, and it is not reproducible by a model vendor."
)
bullet(
    "Documentation integrity.",
    "The MEAT standard (Monitor, Evaluate, Assess, Treat) determines whether a diagnosis is "
    "codeable, and judging it requires reading the note. The accompanying proof of concept shows "
    "a rule-based extractor generating 42% more RAF than the notes support, driven by negated "
    "findings, family history, and problem-list entries with no documented clinical action. "
    "Detecting that gap serves payment integrity and risk-adjustment accuracy simultaneously.",
)
bullet(
    "The document front door.",
    "Medical record retrieval is a core risk-adjustment cost center, and much of it arrives as "
    "scans and faxes. OCR exceeds 99% on clean typed text and degrades sharply on handwriting; "
    "confidence-aware routing at intake is an underinvested margin lever.",
)
bullet(
    "Evaluation as a product.",
    "Given the validation gap, a payer-grade evaluation harness built on real Cotiviti workflow "
    "tasks is both internal quality control and a procurement differentiator competitors cannot "
    "easily copy.",
)

# ---- 4. threats ----------------------------------------------------------
h("4. Threats")
bullet(
    "Commoditization cuts both ways.",
    "Any offering whose pitch is \"we have a clinical model\" is exposed. Cotiviti must be "
    "positioned as a data-and-workflow company that uses models, not as a model vendor.",
)
bullet(
    "Regulatory divergence.",
    "U.S. clinical decision support meeting the Cures Act criteria is unregulated, while the EU AI "
    "Act classifies the same capability as high-risk (European Parliament and Council, 2024). "
    "Agentic systems that act rather than advise fall outside the U.S. exemption entirely.",
)
bullet(
    "Bias propagation at scale.",
    "Stigmatizing language appears disproportionately in notes about marginalized patients and "
    "biases LLMs toward less aggressive management (\"Artificial Intolerance,\" 2026). Automating "
    "review without fairness auditing scales disparities and creates legal exposure.",
)
bullet(
    "Weak external validation.",
    "With 3 of 35 coding studies validated outside their development site, published performance "
    "should be treated as an upper bound — including Cotiviti's own.",
)

# ---- 5. recommendations --------------------------------------------------
h("5. Recommended Options for Cotiviti")
bullet(
    "1. Invest — build a MEAT-aware documentation integrity service (near term).",
    "Flag unsupported codes before submission and surface documentation gaps that would "
    "legitimately raise RAF. This sells to both sides of the same customer: accuracy for payers, "
    "audit defensibility for providers. The attached POC demonstrates the core mechanic end to end.",
)
bullet(
    "2. Position — stand up a payer-grade evaluation harness (near term).",
    "Benchmark candidate models on real Cotiviti tasks rather than medical exams, following the "
    "BRIDGE methodology. This is inexpensive, directly addresses the field's most credible "
    "criticism, and becomes a defensible claim in procurement.",
)
bullet(
    "3. Architect — commit to a deliberate two-tier model strategy (medium term).",
    "Fine-tuned small models on-premises for high-volume PHI extraction; frontier models under BAA "
    "for open-ended reasoning. This controls PHI exposure and cost, and avoids betting the roadmap "
    "on any single vendor in a commoditizing market.",
)
body(
    "Priority order matters. Recommendation 2 is the cheapest and should precede the others, "
    "because without it Cotiviti cannot tell whether Recommendation 1 works.",
    space_after=7,
)

# ---- decision table ------------------------------------------------------
ROWS = [
    ("Recommendation", "Horizon / effort", "What it defends against"),
    ("1. Documentation integrity service",
     "6–12 months; moderate build on existing chart-review assets",
     "Revenue leakage from missed capture, and recovery exposure from unsupported codes"),
    ("2. Payer-grade evaluation harness",
     "1–2 quarters; low cost, mostly internal effort",
     "Buying or building on benchmark claims that do not hold on real charts"),
    ("3. Two-tier model architecture",
     "12–24 months; infrastructure and MLOps investment",
     "PHI exposure, per-token cost volatility, and single-vendor lock-in"),
]

table = doc.add_table(rows=0, cols=3)
table.style = "Table Grid"
widths = (Inches(2.0), Inches(2.1), Inches(2.6))

for i, cells in enumerate(ROWS):
    row = table.add_row().cells
    for j, text in enumerate(cells):
        row[j].width = widths[j]
        para = row[j].paragraphs[0]
        para.paragraph_format.space_after = Pt(1)
        para.paragraph_format.space_before = Pt(1)
        run = para.add_run(text)
        run.font.size = Pt(8.5)
        if i == 0:
            run.bold = True
            run.font.color.rgb = NAVY

# ---- bottom line ---------------------------------------------------------
h("Bottom Line")
body(
    "The models are no longer the differentiator, and the benchmarks no longer predict clinical "
    "performance. Both facts favor an incumbent with proprietary data, deep coding expertise, and "
    "direct access to payer workflow. Cotiviti's advantage lies in grounding, evaluating, and "
    "operationalizing models others build — not in building them. The applications that succeed "
    "share one structure: a constrained task, an available ground truth, and a human reviewing "
    "every output before it takes effect. Documentation integrity fits that structure exactly, "
    "which is why it is the recommended first move.",
    space_after=0,
)

# ---- references (page 3) -------------------------------------------------
doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

rh = doc.add_paragraph()
rh.alignment = WD_ALIGN_PARAGRAPH.CENTER
rh.paragraph_format.space_after = Pt(8)
r = rh.add_run("References")
r.bold = True
r.font.size = Pt(13)
r.font.color.rgb = NAVY

REFS = [
    "Artificial intolerance: Stigmatizing language in clinical documentation skews large language "
    "model decision-making. (2026). arXiv. https://arxiv.org/abs/2605.17228",

    "Automatic ICD coding using large language models: A systematic review. (2025). medRxiv. "
    "https://doi.org/10.1101/2025.07.30.25330916",

    "Chapman, W. W., Bridewell, W., Hanbury, P., Cooper, G. F., & Buchanan, B. G. (2001). A simple "
    "algorithm for identifying negated findings and diseases in discharge summaries. Journal of "
    "Biomedical Informatics, 34(5), 301–310. https://doi.org/10.1006/jbin.2001.1029",

    "European Parliament and Council. (2024). Regulation (EU) 2024/1689 laying down harmonised "
    "rules on artificial intelligence (Artificial Intelligence Act). Official Journal of the "
    "European Union.",

    "Guo, Y., Wang, J., Hu, D., Tam, S., Gilman, C., Chow, E., Perret, D., Pandita, D., & Zheng, K. "
    "(2026). Evaluating ambient artificial intelligence documentation: Effects on work efficiency, "
    "documentation burden, and patient-centered care. Journal of the American Medical Informatics "
    "Association, 33(2), 273–282. https://doi.org/10.1093/jamia/ocaf180",

    "Haque, A., Milstein, A., & Fei-Fei, L. (2020). Illuminating the dark spaces of healthcare with "
    "ambient intelligence. Nature, 585(7824), 193–202. https://doi.org/10.1038/s41586-020-2669-y",

    "Harkema, H., Dowling, J. N., Thornblade, T., & Chapman, W. W. (2009). ConText: An algorithm "
    "for determining negation, experiencer, and temporal status from clinical reports. Journal of "
    "Biomedical Informatics, 42(5), 839–851. https://doi.org/10.1016/j.jbi.2009.05.002",

    "Lukac, P. J., Turner, W., Vangala, S., Chin, A. T., Khalili, J., Shih, Y.-C. T., Sarkisian, C., "
    "Cheng, E. M., & Mafi, J. N. (2025). A randomized clinical trial of two ambient artificial "
    "intelligence scribes: Measuring documentation efficiency and physician burnout [Preprint]. "
    "medRxiv. https://doi.org/10.1101/2025.07.10.25331333",

    "Privacy-ensuring open-weights large language models are competitive with closed-weights GPT-4o "
    "in extracting chest radiography findings from free-text reports. (2025). Radiology. "
    "https://doi.org/10.1148/radiol.240895",

    "Savova, G. K., Masanz, J. J., Ogren, P. V., Zheng, J., Sohn, S., Kipper-Schuler, K. C., & "
    "Chute, C. G. (2010). Mayo Clinical Text Analysis and Knowledge Extraction System (cTAKES): "
    "Architecture, component evaluation and applications. Journal of the American Medical "
    "Informatics Association, 17(5), 507–513. https://doi.org/10.1136/jamia.2009.001560",

    "U.S. Food and Drug Administration. (2025). Artificial intelligence-enabled device software "
    "functions: Lifecycle management and marketing submission recommendations (Draft guidance). "
    "Center for Devices and Radiological Health.",

    "Vishwanath, K., Alyakin, A., Ghosh, M., et al. (2026). General-purpose large language models "
    "outperform specialized clinical AI tools on medical benchmarks. Nature Medicine. "
    "https://doi.org/10.1038/s41591-026-04431-5",

    "Wu, J., Gu, B., Zhou, R., Xie, K., Snyder, D., et al. (2026). BRIDGE: Benchmarking large "
    "language models for understanding real-world clinical practice text. Nature Biomedical "
    "Engineering. https://doi.org/10.1038/s41551-026-01719-2",

    "Yang, L., Xu, S., Sellergren, A., et al. (2024). Advancing multimodal medical capabilities of "
    "Gemini. arXiv. https://arxiv.org/abs/2405.03162",
]

for ref in REFS:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.5)
    p.paragraph_format.first_line_indent = Inches(-0.5)   # APA hanging indent
    p.paragraph_format.space_after = Pt(7)
    p.paragraph_format.line_spacing = 1.0
    p.add_run(ref)

note = doc.add_paragraph()
note.paragraph_format.space_before = Pt(12)
r = note.add_run(
    "Note. Sources were identified through structured web and literature searching conducted on "
    "August 7, 2026. Primary records for the JAMIA, ambient-scribe trial, and BRIDGE citations "
    "were retrieved and verified directly. Where a publisher record was behind an authentication "
    "redirect, bibliographic details reflect the metadata available and author lists are "
    "abbreviated accordingly."
)
r.italic = True
r.font.size = Pt(9)

doc.save("Report.docx")
print("Wrote Report.docx")
