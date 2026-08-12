# Video Editing with ffmpeg — Command Reference

Everything below is copy-paste. Run from anywhere; paths are absolute.

**Two shell variables to set once per Terminal session.** `SRC` is your raw
recording, `OUT` is the repo root:

```bash
SRC="$HOME/Documents/Zoom/2026-08-13 02.00.45 Abdul Naafe's Zoom Meeting/video1159309752.mp4"
OUT="$HOME/Desktop/cotiviti-intern-assessment"
```

If you re-record, point `SRC` at the new file instead — Zoom writes to a new
dated folder each time.

---

## 1. Inspect the file

```bash
ffprobe -v error -show_entries format=duration,size:stream=width,height,codec_name -of default=noprint_wrappers=1 "$SRC"
```

Duration is in seconds. Divide by 60 for minutes.

---

## 2. Trim to one continuous section (lossless, instant)

This is the command you want for a clean re-record — it copies the streams
without re-encoding, so there is **no quality loss and it finishes in about a
second**.

```bash
ffmpeg -ss 00:00:03 -to 00:04:45 -i "$SRC" -c copy "$OUT/Video.mp4"
```

- `-ss` — where to start (hours:minutes:seconds)
- `-to` — where to stop
- `-c copy` — no re-encoding

> **Caveat:** `-c copy` can only cut at keyframes, so your start may land up to
> ~2 seconds early. That is fine for trimming silence off the ends. If you need
> the cut exactly on the frame, drop `-c copy` and use
> `-c:v libx264 -crf 20 -c:a aac` instead — slower, still visually lossless.

---

## 3. Cut something out of the middle

Two steps: export the pieces you want to keep, then join them.

```bash
# Piece 1 — start to the interruption
ffmpeg -ss 00:00:03 -to 00:02:10 -i "$SRC" -c copy /tmp/part1.mp4

# Piece 2 — after the interruption to the end
ffmpeg -ss 00:02:38 -to 00:05:20 -i "$SRC" -c copy /tmp/part2.mp4

# Join them
printf "file '/tmp/part1.mp4'\nfile '/tmp/part2.mp4'\n" > /tmp/join.txt
ffmpeg -f concat -safe 0 -i /tmp/join.txt -c copy "$OUT/Video.mp4"
```

Add more pieces by repeating the pattern. The join is instant.

> The cut will be audible — speech jumps. Cut on a natural pause between
> sentences, never mid-word.

---

## 4. Compress for GitHub (only if over 100 MB)

GitHub rejects files above 100 MB. Check first:

```bash
ls -lh "$OUT/Video.mp4" | awk '{print $5}'
```

If it's too big:

```bash
ffmpeg -i "$OUT/Video.mp4" -vcodec libx264 -crf 28 -preset slow -acodec aac -b:a 128k "$OUT/Video-small.mp4"
mv "$OUT/Video-small.mp4" "$OUT/Video.mp4"
```

`-crf` controls quality: **23** is high quality/larger, **28** is a good balance,
**32** is visibly soft. Screen recordings compress very well because most of the
frame is static — a clean 5-minute take should land around 20 MB at crf 28.

---

## 5. Downscale if the text is still readable

Only if compression alone isn't enough. Halves the pixel count:

```bash
ffmpeg -i "$OUT/Video.mp4" -vf "scale=1280:-2" -c:v libx264 -crf 26 -c:a copy "$OUT/Video-720.mp4"
```

Check the result before keeping it — small on-screen text (your ICD-10 table)
is the first thing to become unreadable.

---

## 6. Verify before you ship

```bash
ffprobe -v error -show_entries format=duration,size -of default=noprint_wrappers=1 "$OUT/Video.mp4"
```

Confirm three things:

- **duration under 300 seconds** (the 5:00 limit)
- **size under 100 MB** (GitHub's limit)
- **it actually plays** — open it and watch the whole thing once

---

## Finding the good section in a long recording

If you're salvaging rather than re-recording, extract a frame every 2 minutes so
you can see what was on screen when:

```bash
mkdir -p /tmp/scan && ffmpeg -i "$SRC" -vf "fps=1/120,scale=640:-2" /tmp/scan/frame_%03d.jpg && open /tmp/scan
```

Each frame is 2 minutes apart — `frame_007.jpg` is at roughly 14:00. Find where
your presentation starts and ends, then use those timestamps in step 2.

For finer granularity around a specific spot, extract one frame every 10 seconds
from a window:

```bash
mkdir -p /tmp/fine && ffmpeg -ss 00:12:00 -to 00:20:00 -i "$SRC" -vf "fps=1/10,scale=640:-2" /tmp/fine/f_%03d.jpg && open /tmp/fine
```
