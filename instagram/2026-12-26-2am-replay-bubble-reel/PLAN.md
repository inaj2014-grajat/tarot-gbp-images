# 2 AM replay — bubble-text reel (still pictures), for Sat 26 Dec 2026
Status: BUILT 17 Dec 2026, waiting for Rajat's approval (Notion IG-22). Nothing is in Buffer. The end card was made with `endcard.py ... "What is really keeping you up?" 60 1936`, so Flow's mark shows whole. Rajat asked on 17 Dec 2026 (chat): "Create a static image reel with bubbles", "Come up with new pics", and chose Flow in Chrome for the pictures. Copy below is Claude's draft; Rajat has not approved it.
Replaces the talking-reel version of Notion row IG-22 (https://app.notion.com/p/43158192621181e19215f4b4814780c8). Update that row, do not add a new one.

## Pictures (Flow, project "Tarot cast - style stills", Nano Banana 2.1, 9:16, x1)
Use the cast sheet "Four characters and cat standing" as the reference. Check that 0 credits are charged. Download each at 1K Original size.
Common text: "One single illustration, one continuous frame, flat 2D gouache style matching the reference. Tara, about 30, Indian, shoulder-length dark hair, emerald kurta; grey and white cat. Bedroom at 2 AM, warm bedside lamp, dark window with city buildings. Upper half of the frame is plain dark wall. Calm, understated expressions. No text, letters, logos or screens."
1. tara-2am-blanket.jpg: Tara lying in bed, blanket pulled up to just under her wide-open eyes, staring at the ceiling, cat asleep on her stomach.
2. tara-2am-pillow.jpg: Tara sitting up in bed hugging a pillow over the top of her head, her face visible, mildly embarrassed; the cat beside her looks at her, unimpressed.
3. tara-2am-window.jpg: Tara sitting on the edge of the bed next to the window, quiet and thoughtful, a hint of a smile, cat beside her.

## Beats (about 16 s)
1. 3.4 s. Top: "2 AM." / "**Still replaying dinner.**" Bubble: The waiter said, ‘Enjoy your meal.’
2. 4.0 s. No top text. Bubbles: And I said, ‘You too.’ / Why am I like this?
3. 4.0 s. Top: "Just overthinking," / "**or something real?**" Bubbles: It's never really about the waiter. / So what is keeping me up?
4. End card 4.5 s on picture 3: "What is really keeping you up?" (ig-kit/endcard.py)

## Build
1. Save the stills here and in ig-kit/photos/ with tags in photos.json. Write shots.json like instagram/2026-12-18-job-offer-bubble-reel/shots.json, with box/tip set from the real pictures.
2. endcard.py, then stillreel.py, then lint_ig.py. Look at contact.jpg and safezone.jpg: each tail on the right speaker, no lone last word, logo showing.
3. Push, check the URLs, update row IG-22: title "2 AM replay bubble reel (Tara series 9)", new media, caption, spec and slides, Status Pending Approval (Rajat approved the talking version, not this one). Nothing goes to Buffer until he approves.

## Rev 3 (Rajat, 17 Dec 2026: "Needs more drama")
Claude's reading, not his words: show the awkward moment instead of only talking about it. Files: shots-r3.json, spec-r3.json, reel-r3.mp4.
1. 3.0 s Tara bolt upright, big shadow, startled cat. "What did I say to the waiter?"
2. 3.2 s Restaurant flashback. Top: "9 PM." / "The incident." Waiter: "Enjoy your meal." Tara: "You too."
3. 0.7 + 0.7 + 2.4 s Hard cuts with a drum hit each, like a TV serial: waiter, aunty, Tara frozen ("I can never come back here.").
4. 4.0 s Window beat, unchanged. 5. 4.4 s End card, unchanged.
stillreel.py gained "cut_in", "cut_out", "hit" and "dark_band" for this. Reels that do not use them build exactly as before (checked on rev 1).

## Rev 4 (Rajat, 17 Dec 2026: "Still replaying reads like replying")
Top line is now "2 AM." / "My brain is still at dinner." and the caption no longer says replaying or replay. Files: shots-r4.json, spec-r4.json, reel-r4.mp4. Everything else is rev 3.

## Rev 5 (Rajat, 17 Dec 2026: "But why she is sitting on a small table alone at dinner when the next shot has dadi")
New restaurant picture: Tara and Dadi at one table laid for both, same Dadi as the close-up. Files: shots-r5.json, spec-r5.json, reel-r5.mp4. Everything else is rev 4.

## Rev 6 (Rajat, 17 Dec 2026: "Just overthinking or something real ia not being read")
Window shot: the top line is 84 px (was 60) and alone for 2.1 s, then one bubble. "So what is keeping me up?" is dropped; the end card asks it. Shot is 4.8 s (was 4.0), reel 19.2 s. Files: shots-r6.json, spec-r6.json, reel-r6.mp4.

## Rev 7 (Rajat, 19 Dec 2026: "Ok change the 26th"; approved in chat)
New end card: Dadi leans in from the corner and says "Send this to your 2 AM overthinker." 1.9 s after "Ask Charu." shows. End card 5.1 s (was 4.4), reel 19.9 s. Files: shots-r7.json, spec-r7.json, reel-r7.mp4, dadi-corner.jpg. Everything else is rev 6.
