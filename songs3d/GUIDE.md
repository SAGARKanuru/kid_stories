# 3D songs: one full video + three Shorts a day (English)

Each day is one new, original song in `songs3d/<YYYY-MM-DD>/`: `song.py`, `scene.js`, `episode.json`. The full video is widescreen (about 1:50-2:10, 55-65 bars). The Shorts are different 8-12 bar parts (16-24 seconds) of the same song, drawn again upright from the same scene.

Model episode: `2026-12-23` (its Short was made separately; later Shorts come from `episode.json` "short": {"from_bar", "bars"}).

## Growth rules (agreed with the owner on 2027-01-01; they win over anything below)
- **Regular cast:** Pip the hedgehog (kind, hopeful), Fox (bold, silly) and Monkey (clumsy, funny) star in EVERY song. Import them from `engine/cast.js`; never change their look or names. Add one NEW guest character or object a day. Put Pip (or the day's funniest face) in the thumbnail.
- **Learning topic first:** each song teaches one thing parents search for: body parts, colours, ABC and first letters, animal sounds, numbers, shapes, opposites, feelings, good manners, healthy habits, safety, vehicles, food. Name it in the title.
- **Shorts of 8-12 bars, three a day**, so the channel has one every morning, lunch time and evening: `short` goes out the same evening with the full video (19:00 IST), `short2` the next morning (08:00), `short3` the next day at lunch time (13:00). Times are in settings.json. Make `short` the strongest. Plan them while writing the song: each is a complete little game on its own (question in the first 2 seconds, a wait or two wrong guesses, the answer at the end) that makes sense without the rest of the story and loops back to its start. Good forms: "Which one...?", "Yes or no?", "Who is it?", "Find the...". The three must not overlap.
- **Titles of Shorts:** the question itself, short, one or two emoji, ending in #shorts; a different title for each.
- **Clear voice:** every word must be easy for a small child to catch. Use short, common words with open vowels, at most 7 syllables a line, and real gaps between lines. Keep big sounds (pop, boing, crash) off the sung words: put them in the gaps or on a big one-word line. If a line scores under 0.6 in the mix, reword it or move the sound effect; names must be heard right.
- **Subscribe line:** `settings.json` "subscribe_line" is added to every description by upload.py. Don't write another. Speak to parents, never pressure children.
- **Learn from the numbers:** `stats.json` has daily views of every 3D song and the subscribers. Read it before choosing an idea and do more of what worked. Every Monday write 5-10 lines in `LEARNINGS.md`: best and worst three by views in their first 3 days, what they share, what to try this week. Compare Shorts with Shorts and videos with videos of the same age; say when the numbers are too small to mean anything.
- These are songs for small children, so `made_for_kids` in settings.json stays true.

## Make one
1. `cd songs3d/engine && npm i`, then `pip install --break-system-packages pyworld kokoro-onnx soundfile sherpa-onnx numba scipy playwright pillow`.
2. **Idea.** Read the `episode.json` titles of all earlier days. Pick a new topic and a new visual idea: bath time, tidy up, vehicles, weather, shapes, feelings, opposites, bedtime, brushing teeth, trying food, farm, sea, space, counting, sharing, seasons, festivals. Do not repeat a topic within 14 days, or reuse the egg hatching. The song needs a story with a question, a surprise and a happy ending.
3. **song.py.** Read the header of `engine/song.py`. 120 bpm, 1 bar = 2 s. Use `s.sing(bar, "Lit-tle duck-ling ...", notes, color)`: 5-8 syllables a line, simple rhymes, a chorus that returns 2-3 times. New melody each day; change `key` (-3..3), `style` (ukulele, marimba, piano) and chords. All words and tunes are original: never use or imitate an existing song, and no nursery rhyme melodies.
4. `python engine/check_song.py <day>`: "voc.wav match" must be 0.80 or more and "mix.wav match" (with the music) 0.70 or more: the owner asked for a clearer voice on 2027-01-02. Reword lines it mishears (avoid many consonants together).
5. **scene.js.** Import from `../engine/kit.js` (read it: meadow themes, five babies, ball/mat/decal/rig/arm/eyesOn for new characters and props, hopTo, pose, sung, confetti, setCam). Build NEW props and at least one new character or object for the topic. Everything is a pure function of `t` in `world(t)`. Change shot every 2-4 bars; big faces; something funny every 8 bars. It must work both WIDE (video) and upright (Short: about 2.9 units wide at the origin from z = 6): use `WIDE` for positions. Captions: bottom in the video, top fifth in the Short, so keep faces clear of them.
6. `python engine/render.py <day> stills video ...` (at least 20 times across the song) and `stills short ...` (at least 8 in each Short's range; upright cameras are needed for every Short). LOOK at build/stills.jpg each time. Fix black edges, hidden faces, objects passing through each other, wrong colours for colour words, unreadable captions.
7. **episode.json**: {"topic", "idea", "short": {"from_bar", "bars", "title" (ends with #shorts), "description", "tags"}, "short2": {same keys}, "short3": {same keys}, "video": {"title", "description", "tags"}}. Titles at most 95 characters, English, honest. No other channel's or show's names.
8. `python engine/render.py <day> video` then `... short`, `... short2` and `... short3`. Together about 2 to 2.5 hours. Each command stops at its timeout, and running it again continues; keep doing that until it prints READY. Check 6 frames of each finished file.
9. `python engine/thumb.py <day> <seconds> "2-3 WORDS"`; look at it.
10. `python engine/publish.py <day>`, then check that the "Upload 3D songs" run succeeded and wrote `upload.json`.

## Never
- Publish if a check fails and cannot be fixed. No video that day is better than a broken one.
- Known characters, brands, real people, other channels' looks, scary or unsafe behaviour (no climbing, fire, roads without a grown-up).
- Change `config.yaml`, the Hindi folders (`minis`, `chapters`, `compilations`, `episodes`) or their workflows. Uploads there are off on purpose.
