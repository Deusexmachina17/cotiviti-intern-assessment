# Video Script — 5-Minute Assessment Walkthrough

**Hard limit: 5:00.** The full script is **745 spoken words** — about **4:58** at a normal 150 words-per-minute pace.

**Cut the Trend 3 section (slide 5, marked ✂️)** for comfortable margin. It is written to be removed whole:

| Version | Words | Runtime @150 wpm |
|---|---|---|
| Full script, all slides | 745 | 4:58 — tight |
| **Without slide 5 (recommended)** | **698** | **4:39 ✅** |

**Before recording:** read it aloud once with a timer. Don't talk faster to fit the full version — rushing is the single most audible sign of nerves, and delivery is what's graded.

Every slide is accounted for. Slide 8 is deliberately skipped (marked ⏭️) because the live demo already shows its chart.

---

## Part 1 — Before you record

### Set the room up

- **Camera at eye level.** Stack books under the laptop if you need to. Shooting up your nose is the single most common self-recorded-video mistake.
- **Light in front of you, not behind.** Face a window or a lamp. A bright window *behind* you turns you into a silhouette.
- **Close the door, silence your phone**, and quit Slack/Mail/Messages so no notification banner appears mid-screenshare.
- **Plain background.** A wall is better than a messy room. Avoid virtual backgrounds — they flicker around your head and look cheap.
- Wear something plain and solid. No busy patterns; they shimmer on video.

### Set the screen up

1. **Open `Report.docx` in Microsoft Word** and confirm it is 2 pages plus references on page 3. I verified pagination through Pages; Word can differ by a line or two. If it spills to a 4th page, tell me and I'll tighten it.
2. **Open `Presentation.pptx` in PowerPoint**, press ⌘⇧⏎ to enter presenter mode once, and click through all 10 slides to confirm the charts render.
3. **Start the demo app** and leave it running before you hit record:
   ```bash
   cd ~/Desktop/cotiviti-intern-assessment && .venv/bin/streamlit run poc/app.py
   ```
4. **Leave the "Live Claude API call" toggle OFF — the badge will still be 🟢 green.** The cached results are genuine `claude-opus-5` output captured from real API calls, so the app reads them instantly *and* truthfully reports them as live-api. You get speed on camera without overstating anything.

   > Optional flourish: flip the toggle **on** for one note to make a fresh call live on camera (~15 seconds of loading). Only do this if your connection is reliable — the cached path already shows real model output.
5. **Set your display to 1920×1080** if possible, and bump the browser zoom to ~110% so text is readable in a compressed video.
6. **Arrange two windows only:** PowerPoint and the browser. Practice ⌘-Tab between them so the switch is quick and clean.

### Record with Zoom (you already have it)

Zoom is the easiest path because it captures your camera *and* the screenshare into a single MP4 — no editing, no format conversion.

1. Open Zoom → **New Meeting** (just you).
2. Turn the camera **on**. Check your framing: head and shoulders, eyes about a third down from the top.
3. Click **Share Screen** → share the **PowerPoint window** (not the whole desktop — that hides notifications).
4. Your camera thumbnail stays in the corner. Drag it somewhere that doesn't cover slide content.
5. Click **Record** → **Record on this Computer**.
6. Wait 3 seconds in silence, then start speaking. That silent margin makes trimming easy.
7. When you finish, stop recording and end the meeting. Zoom writes `zoom_0.mp4` to `~/Documents/Zoom/...`.
8. Rename it to `Video.mp4` and move it into the repo root.

> If Zoom gives you trouble, PowerPoint's own **Slide Show → Record Slide Show** can embed your camera and export MP4 — but it only records slides, not the browser. You would have to record the demo separately and stitch the two files, which needs `ffmpeg` (not currently installed). Use Zoom.

---

## Part 2 — The script

Cues in `[brackets]` are actions, not words to say. Everything else is spoken.

---

### `[0:00–0:18]` — Opening · Slide 1 · **look at the camera, not the screen**

> Hi, I'm Abdul Naafe. I chose clinical natural language technology — the systems that turn a doctor's written notes into data a computer can use.
>
> I'll cover where the field stands, show you a prototype I built, and finish with three recommendations.

*Delivery: smile, slow down. These two sentences set the tone for everything after.*

---

### `[0:18–0:48]` — The concept · **Slide 2**

> About 80% of a medical record is free text — notes, letters, reports — and none of it is queryable.
>
> Five layers of technology exist to fix that — from OCR at the front door, digitizing faxes and scans, through to multimodal models that read text and images together.
>
> The field moved through four eras to get here. Today's problem is different: it isn't that models can't do the work — it's that we can't tell whether they're doing it right.

*Delivery: gesture across the row of boxes on "five layers." Land hard on the last sentence — it's the thesis.*

---

### `[0:48–1:10]` — Trend 1 · **Slide 3**

> Here's the evidence. A 2026 study called BRIDGE tested 95 language models on 87 tasks built from real clinical data.
>
> The best model scores about 92 on medical licensing exams. On real clinical work, it got 44.8 percent.
>
> Exam scores don't predict clinical performance — and the industry still buys on exam scores.

*Delivery: pause a beat after "44.8 percent." Let the chart do the work.*

---

### `[1:10–1:35]` — Trend 2 · **Slide 4**

> Second finding, and this one's strategic. Nature Medicine put two purpose-built clinical AI products against three general-purpose chatbots, with twelve doctors reviewing blind.
>
> The general-purpose models won all three. The specialized products did about as well as a Google search summary.
>
> So the model itself is becoming a commodity. Whatever the durable advantage is here, it isn't the model.

---

### `[1:35–1:52]` — Trend 3 · **Slide 5** · ✂️ *cut this section entirely if you're running long*

> Third — where does this actually work today? AI that listens to a visit and drafts the doctor's note is proven in real hospital trials. AI that diagnoses on its own is not. The difference is that a doctor reads and signs every note before it counts.

---

### `[1:52–2:20]` — Setting up the demo · **Slide 7**

> So I built something with that shape. It's called ChartProof, and it asks one question of every diagnosis: does the note actually prove it?
>
> Quick vocabulary. A patient's diagnoses map to HCC categories, which drive a RAF score, which drives payment. And a diagnosis only counts if the note shows the doctor acted on it — monitored, evaluated, assessed, or treated it. Coders call that MEAT.
>
> My prototype reads a note two ways and compares them.

*Delivery: this is the one place you must be crisp — it's the setup that makes the demo land. Practice this paragraph twice as much as the others.*

---

### `[2:20–3:45]` — **LIVE DEMO** · `[⌘-Tab to the browser]`

> `[Note 1 already selected]`
>
> On the left I pick a chart — a diabetes and kidney-disease patient.
>
> Two pipelines ran on it. The first is the old approach — pattern matching, the way this was done in the nineties. The second sends the note to a language model — I used Claude — which reads it and judges MEAT.
>
> `[point at the green badge — it reads "real claude-opus-5 output"]`
>
> `[point at the three metrics]`
>
> The rule pipeline says this chart supports a RAF of 0.809. The model says 0.386. That gap is codes the rules would submit that the note doesn't support.
>
> `[scroll to the comparison table]`
>
> Red rows are the disagreements. Type 2 diabetes — the rules caught it, but it's the patient's *mother's*. Rheumatoid arthritis — the patient genuinely has it, but the note records no exam and no medication change this visit. No MEAT, so it isn't codeable this year.
>
> `[expand one Evidence panel]`
>
> Every code is tied to a direct quote, so a reviewer verifies it in seconds.
>
> `[point to Documentation gaps]`
>
> It flags the reverse problem too — where better documentation would legitimately raise the score.
>
> `[switch to note_03.txt]`
>
> Now the hard case — an emergency-department note where nearly everything is ruled out or belongs to a relative. The correct answer is zero.
>
> The model returns zero. The rule pipeline still submits 0.384 — a heart attack that was ruled out, and the *father's* coronary disease.
>
> Across three charts, 42 percent of what the rule pipeline submits isn't supported.

*Delivery: move the mouse slowly and deliberately — fast cursor movement is disorienting on video. Pause a full second after each scroll so the viewer's eye catches up.*

---

### `[3:45–3:57]` — Opportunities and threats · `[⌘-Tab to PowerPoint]` · **Slide 6**

> That sits inside a bigger picture. Cotiviti's opportunity is the data and coding expertise it already owns. The threat is that everyone now has the same AI — so the AI can't be the advantage.

*Delivery: don't read the boxes. Say those two sentences and move on — the slide is there for anyone who pauses the video.*

---

### `[3:57–4:24]` — Recommendations · **Slide 9**

> That leads to three recommendations.
>
> One — build this. A service that flags unsupported codes before submission and surfaces gaps where notes are too thin. It serves payment accuracy and audit defence at once.
>
> Two — an evaluation harness that tests models on real Cotiviti work, not medical exams. Cheapest of the three, and it comes first: without it you can't tell whether the first one works.
>
> Three — a two-tier architecture. Small models on your own infrastructure for high-volume patient data, frontier models for open-ended reasoning. That controls privacy and cost together.

---

> ⏭️ **Skip slide 8.** It shows the same 42% chart your live demo just produced — showing it twice wastes 25 seconds. Click straight past it from 7 to 9.

---

### `[4:24–4:38]` — Close · **Slide 10** · **look back at the camera**

> The through-line: models are no longer the differentiator, and benchmarks don't predict real performance.
>
> Both favor a company that already has the data and the coding expertise. Cotiviti's advantage is grounding and evaluating models — not building them.
>
> Thank you.

*Delivery: stop talking. Hold still and smile for two full seconds before stopping the recording. Don't trail off with "yeah, so… that's it."*

---

## Part 3 — Delivery notes

**Slow down.** Nerves add roughly 20% to your speaking rate. If you sound slightly too slow to yourself, you're at the right pace for a viewer.

**Read it once, then stop reading it.** Don't recite this word-for-word — eyes tracking across a script is visible and reads as unprepared. Learn the *beats* of each section and let the wording vary. The script exists to guarantee you cover everything in five minutes, not to be performed exactly.

**Look at the camera lens for the open and close.** Not at your own image, not at the slides. The middle sections can be screen-focused; the bookends are where you connect.

**Practice the demo twice before recording.** Every click, in order. The failure mode is clicking the wrong note and improvising.

**Don't apologize.** No "sorry, let me find that," no "this is a bit rough." If you fumble, pause, breathe, and restate the sentence cleanly. Nobody minds a two-second pause; everyone notices an apology.

**Do a 30-second test recording first.** Watch it back. Check three things: can you be heard clearly, is your face lit, is the on-screen text readable.

**Expect 3 or 4 takes.** That's normal. It is not a sign you're bad at this.

---

## Part 4 — Anticipated questions

Have short answers ready in case the interview follows up:

**"Are the LLM results real model output?"**
> Yes — all three are genuine `claude-opus-5` responses, captured from live API calls and cached so the demo runs instantly. Every result carries a provenance tag and the model ID, shown on screen. I built the schema so the offline path is distinguishable from the live one rather than blurring them.

**"Did you check the model against your own expectations?"**
> I did. I hand-authored reference extractions first, then ran the real model and compared. Both produced identical RAF scores on all three charts — 0.809 versus 0.386 on the first note, and zero codeable conditions on the adversarial one. That agreement is reassuring but it isn't validation; n is 3 and I wrote the notes myself.

**"Are the RAF weights real?"**
> No. It's a 24-row illustrative subset that mirrors the CMS-HCC V28 structure. The real model has around 9,500 mapped codes, plus hierarchies and demographic terms I didn't implement. The mechanism is the point, not the numbers.

**"Is 42% a real finding?"**
> It characterizes three synthetic charts I wrote. It demonstrates a mechanism — rules can't judge MEAT — not a validated rate. A real number would need annotated charts and external validation.

**"Why compare against rules? Nobody ships pure NegEx anymore."**
> Fair. It's the clearest way to isolate what the language model adds, and rule components still sit inside production pipelines for negation and sectioning. The same comparison would work against a fine-tuned BERT baseline — that would be the natural next step.

---

## Part 5 — After recording

1. Rename the file to `Video.mp4` and move it to the repo root.
2. **Watch it all the way through once.** Check audio, check that the runtime is under 5:00.
3. **Check the file size.** GitHub rejects files over 100 MB. If Zoom's output is large:
   ```bash
   brew install ffmpeg
   ffmpeg -i Video.mp4 -vcodec libx264 -crf 28 -preset slow Video-compressed.mp4
   ```
   Then replace the original with the compressed version.
4. Add `Resume.pdf` to the repo root.
5. Commit and push:
   ```bash
   cd ~/Desktop/cotiviti-intern-assessment && git add -A && git commit -m "Add video walkthrough and resume" && gh repo create cotiviti-intern-assessment --public --source=. --push
   ```
6. Share the repo with `jesus.hurtado@cotiviti.com`, then email the link with the required subject line.
