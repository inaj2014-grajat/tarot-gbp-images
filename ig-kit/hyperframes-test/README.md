# HyperFrames test, 21 Dec 2026

The 25 Dec "work chaos" reel (r2), rebuilt with HyperFrames 0.10.58 to compare against `directreel.py`.
Same pictures, cutouts and sound. Only the text, bubbles, motion and fades are written in HTML/GSAP (`index-25dec.html`).
The assets (pictures, cutout PNGs, audio) were prepared with Python first; HyperFrames does not cut people out or make the music.

Result: frames match the current build closely; render 26 s versus 38 s for directreel.py on the cloud workspace; `hyperframes check` passed
(warnings: TikTok right-edge safe zone on one bubble, and the 22 px brand chip below its 28 px type floor, both also true of the current build).
Run: `npx hyperframes render -o renders/x.mp4 --fps 24 --crf 19` (Windows: npx.cmd), Node 22+, FFmpeg. Telemetry: `npx hyperframes telemetry disable`.

## Test 2: animated text (21 Dec 2026, Rajat: "Try it")
`index-25dec-kinetic.html`: headings come in word by word (first line on frame 1), bubble words appear in reading rhythm after the pop,
the end card builds itself (question word by word, "Ask Charu." letter by letter, button rises and pulses once), then the share cutout.
Render 33 s, -13.7 LUFS, `check` passed (warnings: TikTok/YouTube safe zones, sub-composition structure). Output: instagram/2026-12-25-work-chaos-2026-bubble-reel/reel-hf-kinetic.mp4. Not scheduled.
