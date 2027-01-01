# Tara: "Is he breaking up with me?" (talking reel, "The message", final)

**In one sentence:** Tara dreads her boyfriend's "We need to talk"; it turns out to be good news, and she isn't happy.
**Engine:** Flow stills (Nano Banana 2.1), Omni 1.2 Flash clips, `ig-kit/hfreel.py`. **Length:** 17.25 s. **Theme:** Dil Ki Baat.
**Date:** Friday 8 January 2027, 7:30 PM IST. Rajat approved it on 1 January 2027: "This is good. Post it".

| Shot | Length | Words | Faces |
|---|---|---|---|
| 1 | 3.2 s | Him (text): We need to talk. / Tara: Is he breaking up with me? | Tara anxious, flatmate curious |
| 2 | 2.8 s | Flatmate: Did you two fight? / Tara: He's been too nice. | Tara puzzled and suspicious |
| 3 | 3.4 s | Flatmate: So ask him. / Tara: What if he says yes? | Tara scared, flatmate gentle |
| 4 | 4.95 s | Him (text): Can I meet your parents? / Flatmate: Isn't this what you wanted? / Tara: ...I thought so. | Tara blank, flatmate worried |
| 5 | 2.9 s | Do you really want this? / Ask Charu. / Call or WhatsApp 99108 40042 / Send this to a friend who's not sure. | Tara thoughtful, flatmate warm |

## Changes made in the edit
- "No." was cut from shot 2: Tara glared as if angry with her friend.
- A tear Flow drew on her cheek in shot 3 was painted out; stray sparkles on the table were cleared. Flow's own mark was left alone.

## Checks and limits
- `audit_reel.py` PASS, two warnings: shot 1 is about 0.5 s short on reading time; 17.25 s is over 17 s. `lint_ig.py` pass (only "no DM trigger", expected).
- -14 LUFS, peak -1.6 dBFS. HyperFrames' own check reported errors; the frames sampled looked right.
- Flattest line by pitch: "...I thought so." (3.9 semitones). Claude cannot hear audio; Rajat approved after being asked to listen.
- Flow credits: 54.

## Rebuild
`prep.py` (shots from the clips), `mix.py <ig-kit>` (sound), then `ig-kit/hfreel.py` with `shots.json`.
