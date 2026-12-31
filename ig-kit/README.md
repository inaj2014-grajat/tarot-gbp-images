# Tarot by Charu — Instagram production kit

Used by the `tarot-ig-publisher` skill. Everything renders in a cloud workspace with no design app.

| File | What it does |
|---|---|
| `render.py spec.json OUT/` | Carousel or Reel slides, 1080x1350 JPEG, plus `contact.jpg` for review. For carousels, also `phone.jpg`; exit 3 = text outside the Instagram frame |
| `phone_view.py POST_DIR out.jpg [slides...]` | Mock phone view of a carousel: 3:4 grid crop and each slide in the feed, in Chrome's Pixel 7 mode. Not the real app |
| `reel.py OUT/ reel.mp4 [seed]` | 1080x1920 Reel from rendered slides, with an original synthesized track |
| `music.py DUR CUTS out.wav [seed]` | Tanpura drone + pad + bells on each cut. No samples, no licensed audio |
| `flowreel.py spec.json OUT/` | Series Reel from scenes (AI clip with timed text, chat bubbles, card end slides), fade-through-black, 2 s hold, brand music; checks the Instagram safe area, length and frame-1 text; writes `reel.mp4`, `contact.jpg`, `safezone.jpg`, `build.json` (exit 1 = do not publish) |
| `stillreel.py shots.json OUT/` | Still (bubble-text) Reel, 0 Flow credits: 9:16 Flow stills shown whole, top caption, timed speech bubbles ("\n" forces a line break), Ask Charu end card from `endcard.py KIT PHOTO OUT.png "question" [top] [height]`, music bed; checks the safe area; writes `reel.mp4`, `cover.jpg`, `contact.jpg`, `safezone.jpg` (exit 1 = do not publish). First used 14 Dec 2026 (`instagram/2026-12-18-job-offer-bubble-reel/`) |
| `directreel.py shots.json OUTDIR` | Directed bubble reel (reel-director skill): bubble pops, cutout entries from a Flow "empty" edit (`enter`: right, left or rise), edge darkening that never touches the Flow mark, share cutout on the end card (`end`: base, lean, pop), pops and music dips, -14 LUFS. Writes frames.jpg with entry frames to check. |
| `lifelayer.py life.json OUTDIR` | Small life in still shots: slow breaths and one sigh for people, soft breaths for a cat. The figure is found with rembg (isnet-anime), the upper body rises a few px and the head moves as one piece (face never stretched), fading to nothing at the waist; an `ellipse` region works for a reclining sleeper. Writes one picture-only mp4 per shot; give it to `hfreel.py` as the shot\'s `life`. Never moves the Flow mark. |
| `hfreel.py shots.json SOUND.mp4 PROJECTDIR OUT.mp4` | Same reel with the animated text Rajat approved on 21 Dec 2026 (HyperFrames 0.10.58 + GSAP): headings word by word (first line on frame 1), bubble words in reading rhythm after the pop, end card builds itself, share cutout. Reuses the directreel render's sound. Needs `end.question`, `end.share`, `end.bubble_top`, `end.photo` (and `end.photo_lean` for a swap) in shots.json. Uses `hfreel.css`. Fonts: Cormorant Garamond Bold headings and Lato Bold small text by default (31 Dec 2026, CONTENT_RULES section 20); `"fonts": "inter"` in shots.json keeps the older look. |
| `endcard_corner.py KIT PHOTO OUT.png "question" [top] [height] ["line 1\|line 2" BUBBLE_TOP TAIL_X TAIL_Y]` | End card where a cast member in the bottom left corner asks for a share. Make it without and with the bubble, then use `"end_pop": {"img", "at"}` in shots.json so the bubble pops in |
| `talkreel.py shots.json OUT/` | Talking (lip-sync) Reel from Flow clips: logo and headline at the top, name and subtitle box, quiet music under the voices, Ask Charu end card from `endcard.py`; reports text outside the safe area. Use this copy, not the older ones inside the 12 and 16 Dec post folders (those draw a broken logo) |
| `fonts/` | Cinzel, Lora, Tiro Devanagari Hindi (OFL) used by `flowreel.py` |
| `lint_ig.py --caption c.txt --spec s.json` | Instagram limits + brand rules. Exit 1 = do not publish |
| `cards.json` | All 78 Rider-Waite (1909, public domain) cards → Hugging Face file |
| `cards/` | Cached card scans (`<key>.jpg`). Fetch missing ones with hf_fs `attach` |
| `photos/` + `photos.json` | Text-free lifestyle photos (Gemini), tagged |
| `assets/velvet.jpg` | Backdrop for the card slide |

Fonts (Cinzel, Lora, Tiro Devanagari Hindi) download from github.com/google/fonts on first run.

## Notes from the Tara series build (29 Nov 2026)

- A post can have two `hook` slides. Give the second one `"name": "turn"`. Five slides render and lint with no kit change.
- `render.py` clamps a detail box at y 1670 to keep it off the name banner. The minor cards in this scan set have no banner, so a detail below y 1670 (for example the lower row of cups on the Eight of Cups) is cut. Pick a detail above that line, or change the clamp with a test first.
- Cast pictures have their subjects in the lower half. Use `"shift": 1.0` so the bottom of the picture and Flow's mark stay in frame; use `0.0` when a standing figure's head would sit under the text scrim, and check the mark is still in frame.
- A message slide over a cast picture needs `"layout": "bottom"`. `"layout": "top"` failed the readability check on the pale wall.
- Kit changes on 29 Nov 2026, each tested against `instagram/2026-11-16-three-of-cups` (renders identically when the new option is not used): `"quote_px"` on a message slide with layout bottom sets the quote size (default 52); `assets/logo.png`, when present, is drawn beside the brand line on every slide (only that corner changes). An oversized `quote_px` is refused by the frame check (exit 3).
- Series options added later on 29 Nov 2026, tested the same way (the 16 Nov post renders and lints identically): spec `"display_font": "inter"` swaps the display font (unknown names are refused); message slide `"quote_style": "head"` sets the quote in the headline font; a spec with no `card` or `detail` slide needs no card file; with `"series"` set the lint needs no card slide and allows the one phone number in `contact.json` (any other number is still an error).
- Speech bubbles, added 29 Nov 2026 and tested the same way (the 16 Nov post renders identically): a `hook` slide takes `"say": [{"text": "...", "box": [x, y], "tip": [x, y], "px": 56}]`. `box` is the bubble's centre, `tip` the speaker's mouth, in slide pixels. With `"head": ""` the slide is the picture, the brand line, the bubbles and the swipe pill, nothing else. English in a bubble uses the display font and Devanagari uses Tiro. A message slide takes `"quote_marks": false` to drop the quote marks. The lint reads bubble text like any other slide text.
- Readability check, corrected 29 Nov 2026: it used to treat all text as light text, so dark text on a cream bubble read as 0.1:1 and failed. Dark text is now measured against the darkest 5% behind it, light text against the brightest 5% as before. The limits (3.0 and 4.5) did not change. Tested: light text on the pale wall still fails (2.7:1), dark text on a dark bubble fails (1.1:1), the 16 Nov post is unchanged.
- To place bubbles, read head positions off the photo scaled to 1080 wide with the slide's `shift`; then look at the render. A bubble too near the frame edge is refused (exit 3).
