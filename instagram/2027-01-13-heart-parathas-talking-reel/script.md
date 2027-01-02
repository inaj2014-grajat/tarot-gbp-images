# The heart parathas (talking reel, built, waiting for Rajat's approval)

**Planned date:** Wed 13 January 2027, 7:30 PM IST. **Theme:** Dil Ki Baat. **Length:** 17.1 s. Not scheduled.
**In one sentence:** Tara says he is just a friend, until he asks her to pack one extra for his girlfriend.

| Shot | Time | Lines | Faces | Cut and sound |
|---|---|---|---|---|
| 1 | 0-2.85 s | Meera: Just a friend? (headline card, frame 1) / Tara: Obviously. | Meera teasing, never stern; Tara too innocent, small closed smile | Slow push towards the heart; kitchen room tone, lid scrape |
| 2 | 2.85-6.85 s | Meera: Then why heart-shaped parathas? / Tara: That's how they turn out. | Tara breezy, bluffing, not worried; Meera holds back a laugh | 0.25 s dissolve, lid clink carries over; camera holds |
| 3 | 6.85-10.1 s | Kabir (text): Pack one extra? / My girlfriend's joining. | Warm smile, then it falls. No tears | Buzz starts before the picture; music fades under line 2; no cut |
| 4 | 10.1-14.15 s | Meera: Does he know how you feel? / Tara: ...I only found out now. | Meera kind and concerned; Tara surprised at herself | 0.45 s dissolve; a breath, then soft piano |
| End | 14.15-17.05 s | Should you say something? / Ask Charu. / Send this to the friend who packs for two. | Tara thoughtful, hopeful; Meera warm | 0.4 s dissolve |

Headline: Cormorant Garamond Bold on the big card, 153 px, one line (`"serif": true` on the card in shots.json). Kabir's two texts share one card (`"then"`).
Pictures: Flow project "Tarot cast - style stills", item "Two women sharing parathas" (versions: heart opening, wide with two-burner stove and wide tiffin, phone sad, phone smile, close-up with hand on shoulder, end card, end card lean-in). 0 credits.
Clips: shots 1 (4 s), 2 (5 s) and 4 (5 s), Omni 1.2 Flash 720p, 42 credits, no retries. Shot 3 is free: the two phone stills line up, so her face changes in the edit.
Cleaned in prep.py: shot 2's stray sparkles and third hand, shot 1's opening blink. The Flow mark is untouched.
Flattest line by measured pitch: "Then why heart-shaped parathas?"
Build: prep.py, mix.py ../../ig-kit, then hfreel.py shots.json sound.wav PROJECTDIR reel.mp4.
