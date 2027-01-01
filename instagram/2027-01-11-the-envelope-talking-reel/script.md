# The envelope (talking reel, rev 3, waiting for Rajat's approval)

**Planned date:** Mon 11 January 2027, 7:30 PM IST. **Theme:** Office Life. **Length:** 15.75 s. **Flow credits:** 54 (3 + 6 + 4 + 5 s).
**In one sentence:** Tara is about to hand in her resignation; her boss resigns first and gives her his job.

| Shot | Length | Line | Faces |
|---|---|---|---|
| 1 | 1.8 s | Colleague, whispering: Does the boss know? (big card, close-up, frame 1) | he is shocked, she is proud |
| 2 | 4.6 s | Tara: The minute he walks in. / Colleague: What will you say? / Tara: That I quit. I deserve better. | she is brave, he is worried |
| 3 | 2.85 s | Boss: I've resigned. You're the new boss. | he is warm, she is stunned and hides the envelope |
| 4 | 3.6 s | Colleague: So... you still quitting? / Tara: ...Ask me tomorrow. | he is worried, she is torn |
| 5 | 2.9 s | Should you stay? / Ask Charu. / Call or WhatsApp 99108 40042 / Send this to a friend with a letter in her drafts. | colleague leans in |

## Rajat's changes
- "I want you in my chair needs to change to something else. Are you resigning needs to be something more impactful for attention". He said "Ok" to "Does the boss know?" and "I've resigned. You're the new boss."
- "Update the pics etc as per latest standards": close-up opening and close-up shot 4.
- Rev 2: "1st animation. Tara seems to have a expression which doesn't continue in 2nd frame". Shot 1 ended on a calm smile, shot 2 began wide-eyed. That first second (and the words "He will,") is cut; her voice now starts under the end of shot 1.
- Rev 3: "Nope. She seems to be sighing towards the end of 1st animation after colleague speaks". After his line she closed her eyes slowly and lifted her head. That part is cut, she keeps her small smile, and the shot ends sooner. Shot 2 now starts with her eyes open.

## Made in the edit
- The boss said his second sentence twice in the clip; the repeat is cut.
- Shot 4's first line is spoken very fast. "So... are you still quitting?" was asked for; the recogniser's best match is "you still quitting", so the bubble follows that.
- Stray sparkles and a tear-like mark painted out; Flow's own mark untouched.

## Checks
`audit_reel.py` PASS, two warnings (reading time: shot 1 about 0.2 s short, shot 2 about 0.4 s short). `lint_ig.py` pass. -14 LUFS. Claude cannot hear audio.

## Rebuild
`prep.py`, then `mix.py KIT`, then `ig-kit/hfreel.py`.
