# Tarot by Charu — Instagram production kit

Used by the `tarot-ig-publisher` skill. Everything renders in a cloud workspace with no design app.

| File | What it does |
|---|---|
| `render.py spec.json OUT/` | Carousel or Reel slides, 1080x1350 JPEG, plus `contact.jpg` for review. For carousels, also `phone.jpg`; exit 3 = text outside the Instagram frame |
| `phone_view.py POST_DIR out.jpg [slides...]` | Mock phone view of a carousel: 3:4 grid crop and each slide in the feed, in Chrome's Pixel 7 mode. Not the real app |
| `reel.py OUT/ reel.mp4 [seed]` | 1080x1920 Reel from rendered slides, with an original synthesized track |
| `music.py DUR CUTS out.wav [seed]` | Tanpura drone + pad + bells on each cut. No samples, no licensed audio |
| `flowreel.py spec.json OUT/` | Series Reel from scenes (AI clip with timed text, chat bubbles, card end slides), fade-through-black, 2 s hold, brand music; checks the Instagram safe area, length and frame-1 text; writes `reel.mp4`, `contact.jpg`, `safezone.jpg`, `build.json` (exit 1 = do not publish) |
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
