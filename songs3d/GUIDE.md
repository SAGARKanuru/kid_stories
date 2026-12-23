# 3D songs: one full video + one Short a day (English)

Each day is one new, original song in `songs3d/<YYYY-MM-DD>/`: `song.py`, `scene.js`, `episode.json`. The full video is widescreen (about 1:50-2:10, 55-65 bars). The Short is the best 16-24 bars of the same song, drawn again upright from the same scene.

Model episode: `2026-12-23` (its Short was made separately; later Shorts come from `episode.json` "short": {"from_bar", "bars"}).

## Make one
1. `cd songs3d/engine && npm i`, then `pip install --break-system-packages pyworld kokoro-onnx soundfile sherpa-onnx numba scipy playwright pillow`.
2. **Idea.** Read the `episode.json` titles of all earlier days. Pick a new topic and a new visual idea: bath time, tidy up, vehicles, weather, shapes, feelings, opposites, bedtime, brushing teeth, trying food, farm, sea, space, counting, sharing, seasons, festivals. Do not repeat a topic within 14 days, or reuse the egg hatching. The song needs a story with a question, a surprise and a happy ending.
3. **song.py.** Read the header of `engine/song.py`. 120 bpm, 1 bar = 2 s. Use `s.sing(bar, "Lit-tle duck-ling ...", notes, color)`: 5-8 syllables a line, simple rhymes, a chorus that returns 2-3 times. New melody each day; change `key` (-3..3), `style` (ukulele, marimba, piano) and chords. All words and tunes are original: never use or imitate an existing song, and no nursery rhyme melodies.
4. `python engine/check_song.py <day>`: "voc.wav match" must be 0.75 or more. Reword lines it mishears (avoid many consonants together).
5. **scene.js.** Import from `../engine/kit.js` (read it: meadow themes, five babies, ball/mat/decal/rig/arm/eyesOn for new characters and props, hopTo, pose, sung, confetti, setCam). Build NEW props and at least one new character or object for the topic. Everything is a pure function of `t` in `world(t)`. Change shot every 2-4 bars; big faces; something funny every 8 bars. It must work both WIDE (video) and upright (Short: about 2.9 units wide at the origin from z = 6): use `WIDE` for positions. Captions: bottom in the video, top fifth in the Short, so keep faces clear of them.
6. `python engine/render.py <day> stills video ...` (at least 20 times across the song) and `stills short ...` (at least 12 in the Short's range). LOOK at build/stills.jpg each time. Fix black edges, hidden faces, objects passing through each other, wrong colours for colour words, unreadable captions.
7. **episode.json**: {"topic", "idea", "short": {"from_bar", "bars", "title" (ends with #shorts), "description", "tags"}, "video": {"title", "description", "tags"}}. Titles at most 95 characters, English, honest. No other channel's or show's names.
8. `python engine/render.py <day> video` then `... short`. Together about 75-90 minutes. Each command stops at its timeout, and running it again continues; keep doing that until it prints READY. Check 6 frames of each finished file.
9. `python engine/thumb.py <day> <seconds> "2-3 WORDS"`; look at it.
10. `python engine/publish.py <day>`, then check that the "Upload 3D songs" run succeeded and wrote `upload.json`.

## Never
- Publish if a check fails and cannot be fixed. No video that day is better than a broken one.
- Known characters, brands, real people, other channels' looks, scary or unsafe behaviour (no climbing, fire, roads without a grown-up).
- Change `config.yaml`, the Hindi folders (`minis`, `chapters`, `compilations`, `episodes`) or their workflows. Uploads there are off on purpose.
