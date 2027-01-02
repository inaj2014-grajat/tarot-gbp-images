# Rainy night look: test on the 2 AM window still (2 Jan 2027)

A test, not a post. First 3 s before, last 8 s after. 0 Flow credits. Still: `instagram/2026-12-26-2am-replay-bubble-reel/tara-2am-window.jpg`.

Build: `python3 rain.py` (v.mp4), `python3 snd.py` (a.wav), then
`ffmpeg -i v.mp4 -i a.wav -af "volume=2.8dB,alimiter=limit=0.84:level=false" -c:v copy -c:a aac -b:a 192k -movflags +faststart -shortest test.mp4`

Measured: -16.1 LUFS, peak -3.4 dBFS. For a real reel set the level to the kit's -14 LUFS. Claude cannot hear it.
Limit: a still picture only. On a talking clip anyone crossing the window must be masked frame by frame.
