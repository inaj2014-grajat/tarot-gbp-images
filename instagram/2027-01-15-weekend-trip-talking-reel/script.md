# Tara: "Awaiting confirmation. Please respond asap." (talking reel, final)

**In one sentence:** Tara gets a job offer in Bengaluru, secretly starts packing, and her flatmate finds out from the pressure cooker.
**Engine:** Flow stills (Nano Banana 2.1), Omni 1.2 Flash clips, `ig-kit/hfreel.py`. **Length:** 16.9 s. **Theme:** Log Kya Kahenge.
**Planned date:** Friday 15 January 2027, 7:30 PM IST. Not scheduled until Rajat approves it in Notion.

| Shot | Length | Picture | Words |
|---|---|---|---|
| 1 | 3.0 s | Night. Close-up of Tara, stunned, phone light on her face | HR, Bengaluru: Awaiting confirmation. Please respond asap. |
| 2 | 3.2 s | Day. Tara sits on a stuffed suitcase; flatmate holds the cooker | Flatmate: Why is our cooker in your suitcase? |
| 3 | 2.4 s | Close-up, the cooker between them | Tara: It's just a weekend trip. |
| 4 | 5.2 s | Night. Cat asleep in the suitcase; flatmate, worried, holds Tara's phone | Flatmate: The Bangalore job… have you decided? / Tara: ...I haven't said yes yet. |
| 5 | 3.1 s | End card. Flatmate leans in | Should you leave Delhi? / Ask Charu. / So that you know. Just for yourself. / Call or WhatsApp 99108 40042 / Send this to a friend who's half packed. |

## Rajat's changes
- "The story is not clear. 3 should be 1." The HR message now opens, the cooker question gets a direct answer, the quilt shot is gone.
- "The roommate doesn't sound concerned". Shot 4 was "Who gets the cat?"; remade with a worried face and a new line.
- He chose that line: "b as it then connects with ask charu".

- Rev 3 to 5 (1 Jan): close-up opening with the message on frame 1; "Don't need to mention about the job in the first frame. Maybe Meera can ask if she has decided to join banaglore job". The flatmate is called Meera.

## Checks and limits
- `audit_reel.py` PASS; `lint_ig.py` pass (only the expected "no DM trigger" warning); -14 LUFS.
- HyperFrames' own `check` reported "Check failed" on structure and style rules. The video rendered and its frames were checked by eye.
- Claude cannot hear audio. By measured pitch the flattest line is Tara's "It's just a weekend trip."
- Flow credits: 90 (54, 18 for the first shot 4 remake, 18 for Meera's line, approved by Rajat). The limit is 60 a reel.
- Pinned comment: not chosen. The old cat question no longer fits.

## Rebuild
`prep.py` makes the shot videos and stills from the clips; `lift.py` lifts Meera's line; `mix.py` makes `sound.wav`; then `ig-kit/hfreel.py` with `shots.json`.
