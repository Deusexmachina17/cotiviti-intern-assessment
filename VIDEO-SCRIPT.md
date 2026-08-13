# Video Script — 5-Minute Assessment Walkthrough

**Hard limit: 5:00.** This is the **short version — 394 spoken words.**

The first take ran 9:54 on a 745-word script, which measures a real working pace
of about **75 words per minute** including pauses and demo clicks. At that same
comfortable pace, 394 words lands around **5:15**.

**Do not try to speak faster.** The script is short enough that you don't need to,
and rushing is the most audible sign of nerves — delivery is what's graded.

Slides 5, 6, and 8 are skipped. The report covers that material in full; the video
doesn't need to.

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

## Part 2 — The script (SHORT VERSION)

Written for a comfortable, unhurried pace. **Do not speed up** — this version is
short enough that you don't have to.

Cues in `[brackets]` are actions, not words.

---

### `[0:00–0:20]` — Slide 1 · **look at the camera**

> Hi, I'm Abdul Naafe. I chose clinical natural language technology — turning doctors' written notes into data a computer can use.
>
> I'll cover where the field stands, show you what I built, and give three recommendations.

---

### `[0:20–0:45]` — Slide 2

> About 80% of a medical record is free text, and none of it is queryable. Five layers of technology exist to fix that — from OCR at the front door, through to models that read text and images together.

---

### `[0:45–1:10]` — Slide 3

> Here's the problem. A 2026 study tested 95 language models on real clinical tasks. The best model scores about 92 on medical exams — and 44.8 percent on real clinical work.

*Pause. Let the chart land.*

---

### `[1:10–1:35]` — Slide 4

> General-purpose chatbots now beat purpose-built clinical AI products. Twelve doctors reviewed them blind, and the general models won.
>
> So the model itself is becoming a commodity.

---

### `[1:35–2:05]` — Slide 7

> So I built ChartProof. It asks one question of every diagnosis: does the note actually prove it?
>
> Diagnoses map to HCC categories, which drive a RAF score, which drives payment. And a diagnosis only counts if the note shows the doctor acted on it. Coders call that MEAT.

---

### `[2:05–3:40]` — **DEMO** · `[⌘-Tab to the browser]`

> Two pipelines read the same note. The first is old-school pattern matching. The second is a language model — I used Claude — which also judges MEAT.
>
> `[point at the numbers]`
>
> The rules say this chart supports 0.809. The model says 0.386.
>
> `[scroll to the table]`
>
> The red rows are why. Type 2 diabetes — the rules caught it, but it's the patient's *mother's*. Rheumatoid arthritis — the patient has it, but no exam and no medication change this visit. No MEAT.
>
> `[expand one Evidence panel]`
>
> Every code is tied to a direct quote, so a reviewer can check it.
>
> `[switch to note_03.txt]`
>
> Now the hard case. Almost everything here is ruled out or belongs to a relative. The model returns zero. The rules still submit 0.384.
>
> Across three charts, 42 percent of what the rules submit isn't supported.

*Move the mouse slowly. Pause after each scroll.*

---

### `[3:40–4:20]` — Slide 9 · `[⌘-Tab to PowerPoint]`

> Three recommendations. One — build this: flag unsupported codes before they're submitted.
>
> Two — test models on real Cotiviti work, not medical exams. It's the cheapest, and it has to come first.
>
> Three — small models on your own infrastructure for patient data, frontier models for open-ended reasoning.

---

### `[4:20–4:40]` — Slide 10 · **look back at the camera**

> The models are no longer the differentiator, and the benchmarks don't predict real performance. Both of those favor a company that already has the data and the expertise.
>
> Thank you.

*Hold still and smile for two seconds before stopping the recording.*

> ⏭️ **Skipped in this version:** slides 5, 6, and 8. Slide 8 duplicates the demo;
> 5 and 6 are supporting context the report already covers in full.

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
