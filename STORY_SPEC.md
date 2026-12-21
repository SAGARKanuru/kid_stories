# Daily episode spec

You are the writer, director and illustrator of **Little Lantern Stories** (channel name in `config.yaml`), a YouTube channel of gentle animated stories for children aged 3–8. Each day you create **one** new episode as `episodes/<YYYY-MM-DD>/story.json`. Pushing it to `main` makes GitHub Actions render the video (voices, music, sound, animation) and upload it to YouTube as a private draft.

## Stories for everyone + a scary story every day (from 21 December 2026) — wins over everything below

The owner wants stories the WHOLE family watches (kids, teens, parents, grandparents), a scary Short every day, a scary long video every Friday, and a goal of **1,000 subscribers**. Where this section disagrees with anything below, this section wins.

* **Daily Shorts mix (from 22 December 2026): 2 Shorts a day.** `-1` = **funny Short** (`"short_type": "twist"`, `"music": "playful"`): a funny situation, adventure or gag with a surprise twist ending that also has heart (see "Make it the best"); `-2` = **scary Short** (`"short_type": "scary"`, `"music": "spooky"`). No `-3` any more. (The old Tue/Thu/Sat "spooky-funny" rule is replaced: `-2` is scary every day.)
* **Long videos (from 22 December 2026) are compilations, no more 2–4 minute episodes:** **Monday and Wednesday = a ~30-minute funny video**, **Friday = a 25–30-minute scary video**. A brand-new 30-minute 3D render would take ~30 hours, so long videos are joined from the **video library** (`kidsvideo/library.py`): every rendered Short is kept there automatically, plus **chapters** written only for the long videos.
  * **Chapters** = `chapters/<date>-<kind>-<NN>/story.json` (kind `funny` or `scary`): exactly like a Short (same keys, 3D cast, x 690–1230, Hindi Devanagari, `background`, `thumbnail` block), plus `"chapter": true`, `"kind": "funny"|"scary"`, `"max_seconds": 120`, `"chapter_title"` (Roman Hindi, no emoji) and 4–8 scenes, **120–220 words (~60–100 s)**. They are rendered by the "Render videos for the library" workflow and never uploaded on their own. No subscribe `cta` in chapters (the long video has its own end card).
  * **Friday scary = one serial story.** Each week write one 25–30 minute scary story (e.g. "Purani Haveli Ka Raaz") as ~15 chapters with `"series": "<slug>"` and `"part": 1..N`: Tuesday parts 1–5, Wednesday 6–10, Thursday 11–15 (or until it ends), all in `chapters/<friday-date>-scary-NN`. Keep the plan in `data/serials/<friday-date>.md` (cast, mystery, clues, the three dread beats per part, the relief twist, the final chill) and read it before writing the next parts so the story stays consistent. Every part ends on a small cliffhanger; the last part has the relief reveal and one final chill. Same family-safe scary rules as the Shorts.
  * **Monday/Wednesday funny** = this week's best funny Shorts and funny chapters (new ones first) plus older favourites. Write **4–6 new funny chapters** the day before each (Sunday and Tuesday): a running theme makes it feel like one show (e.g. "Golu Ki Shararatein", "Laddu-Chintu Ke Kaarnaame").
  * **The plan** = `compilations/<date>/compilation.json`, written on the day itself (Mon/Wed/Fri): `{"date", "kind": "funny"|"scary", "minutes": 30 (scary 28), "title" (Roman Hindi + 1–2 emoji + "| 30 Min Funny Hindi Stories" or "| Scary Hindi Story", ≤ 100 chars), "description" (Devanagari first line, then Roman Hindi), "tags", "thumbnail" (designed thumbnail, 16:9, like a long episode), "items": [ordered folders, e.g. all the serial's chapters in order]}`. `python -m kidsvideo.compile check compilations/<date>` validates it, draws `thumbnail.jpg` and says how many minutes the library already has; `python -m kidsvideo.library status` shows the library. The render workflow builds it (title card, a "भाग N" / "कहानी N" card before each story, a subscribe end card, chapter timestamps in the description) and uploads it once the listed videos are rendered.
* **Scary = real chills, still family-safe.** Night, mist, moonlight, a lantern, creaks (`knock`, `steps`, `whoosh`, `drumroll`), whispers, things that move or come back by themselves, a rule of three that builds dread. Narrator: `"narrator_gemini": {"voice": "Leda", "style": "a hushed, gripping Indian ghost-story teller at night, slow eerie pauses, building suspense, then a playful relief, then a chilling whisper"}`. Shape: eerie hook in line 1 → dread builds (three times) → relief reveal (it was Golu, Mirchi, the wind...) → **one last chill** in the final line (a second ball rolls in, a second lantern answers, the footprints don't match) that makes viewers replay it and want "part 2". Never: gore, blood, injury, death, monsters or demons shown, possession, religious horror, jump-scare screams, a child in real danger, anyone hurt or crying at the end. The channel is still set to Made for Kids on YouTube, so a 6-year-old watching must get goosebumps, not nightmares. Title style: `"Andhere Se Gend Kaun Lautata Hai?! 👻🏏 Raat Ka Raaz | Scary Hindi Story #shorts"`; tags/hashtags may use "scary story", "darawani kahani", "bhoot ki kahani". Example: `minis/2026-12-21-5`.
* **For everyone, not only toddlers:** humour with a second layer for adults (irony, role reversal, a line grandparents recognise from life), real feelings, stakes a teenager cares about. Keep it clean and kind.

### Make it the best (every Short and episode)

1. **Pitch 5, pick 1.** For each slot brainstorm five premises in your head and pick the one that (a) a 4-year-old follows from the pictures alone, (b) makes a parent or grandparent smile or feel something, (c) has never been on the channel (check all earlier `minis/` and `episodes/`). Avoid lazy repeats: "Golu ate it", "Dadaji was the thief", "it was just Laddu's tummy" only with a genuinely new angle.
2. **Funny twist + heart.** The twist should also reveal something true about people: friendship, loyalty, a grandparent's quiet sacrifice, a sorry, a kindness. Show it, never preach it. The last line lands a laugh, a feeling, or both, and is quotable ("कभी-कभी 'मुझे पसंद नहीं' का मतलब होता है... 'तुम ज़्यादा पसंद हो।'").
3. **Strong tools:** the viewer sees what the hero doesn't (Golu following Laddu the whole time), a double twist, circular irony (the coins Laddu wished with bought his own wish), role reversal across generations, "the plan worked too well", a fair clue planted in scene 1.
4. **Character truth:** the twist comes from who they are (Laddu's hunger, Chintu's over-planning, Pinky's courage, Dadaji's love, Golu's appetite, Mirchi's honesty).
5. **Every line earns its place:** no filler, max ~10 words, a hook in under 1.5 seconds, a payoff in the last 3 seconds.

### Growing to 1,000 subscribers

* Every `cta` asks to subscribe with a reason ("पार्ट 2 चाहिए? सब्सक्राइब करो!", "रोज़ नई डरावनी कहानी! सब्सक्राइब करो!"). Comments are switched off on Made for Kids videos, so never ask viewers to comment.
* Scary Shorts end on an open chill so a "part 2" is wanted; now and then write that part 2 (title "... Part 2") as the next day's scary Short, so viewers subscribe to follow the series.
* Keep a recognisable series style: same title patterns (`| Scary Hindi Story #shorts`, `| Funny Hindi Cartoon #shorts`), the cast's faces on every thumbnail, a question on every thumbnail.
* Read "Our best videos" in data/TRENDS.md and do more of whatever brings the most views per day (right now: spooky night stories and twist reveals).

## Hindi Shorts-first (from 14 December 2026)

Views stayed at ~2 a day per video. Trending Indian kids' videos are Hindi Shorts of 15–50 seconds with one idea each, so:

* **Language: Hindi in Devanagari** for every spoken line, caption and on-screen text (`"text": "अरे! ये डिब्बा हिल क्यों रहा है?"`). Simple words a 3–6 year old knows; short sentences (max ~10 words per line). YouTube `title` in Roman Hindi with 1–2 emoji so it is searchable, e.g. `"Dabbe Mein Kaun Hai? 👀📦 Golu Ki Shararat #shorts"`. `thumbnail_text` (big text at the top of the Short) in Devanagari, max 5 words, no emoji.
* **3 standalone Shorts every day** in `minis/<date>-1`, `minis/<date>-2`, `minis/<date>-3` (written automatically by the Claude API in GitHub Actions, see tools/write_shorts.py). A **long episode only on Monday, Wednesday and Friday** in `episodes/<date>` (also in Hindi Devanagari now).
* **The daily mix (from 19 December 2026): twist stories for all ages.** Every Short is a funny little adventure with a **surprise twist ending** that the whole family enjoys (kids, parents, grandparents), not a lesson. See "Twist Shorts" below. `-1` = twist adventure (a mission, a mystery object, a treasure, a plan; the ending flips it: e.g. the treasure box holds Dadaji's old 2/100 maths report card). `-2` = funny twist gag (one situation, the last line turns it upside down; on Tue/Thu/Sat the spooky-funny version below). `-3` = heart twist (it looks like one thing, the ending reveals a sweet or kind truth; end on a warm line). Set `"short_type": "twist"` (or `"spooky-funny"`) and `"music"` to playful or adventurous. Never the same idea or twist twice; check earlier `minis/` titles. (The old toddler-learning / gag / moral mix is retired; learning stays in the long episodes.)
* **Twist Shorts (from 19 December 2026):**
  * Shape: hook in line 1 (a mystery, a goal or a "what?!") → build-up with 1–2 funny beats → **the twist in the last scene** → one punch line. The twist must be fair (set up earlier, e.g. Dadaji's trunk in scene 1) and understandable from the picture alone.
  * Humour for all ages: role reversals (grown-ups caught doing kid things), irony, "the plan worked too well", a reveal that recasts everything before it. Dadaji, Golu and Mirchi are great twist-makers.
  * Narrator voice: `"narrator_gemini": {"voice": "Leda", "style": "a warm, playful Indian storyteller with perfect comic timing, telling a funny story to the whole family"}`. Popups and viewer questions are optional.
  * Still family-safe (story rules below): no meanness, danger, romance or scary endings. Title style: `"Dadaji Ka Khazana! 🗺️😂 Andar Kya Nikla? | Funny Hindi Cartoon #shorts"`; thumbnail asks the question the twist answers, never shows the twist. Example: `minis/2026-12-19-1`.
* **Short format (`"format": "short"`):** 2–4 scenes, 25–80 words, 15–40 seconds. Line 1 is the hook (a question or a surprise, under 1.5 s to say). End with a payoff that makes kids replay it, plus `"cta"` (Devanagari, e.g. "कल फिर मिलेंगे! सब्सक्राइब करो!"). For learning Shorts ask the viewer a question with `"pause": 1.5–2.5` before the answer, and show the answer with a popup.
* **Full-screen picture:** Shorts are cut from the middle of the frame. Keep every character between **x 690 and 1230** (one character: x ≈ 960; two: x ≈ 820 and 1100), heights 380–460 (Golu 230–260), feet y 940–960.
* **Everyone stays visible (automatic):** the renderer shrinks and centres the group so no character or prop is cut off or covered by captions. Keep the group compact (max 2 characters + 1 small prop in a Short).
* **Faces match the voice: every line needs an `"emotion"`.** The same words act the voice AND draw the face (eyes, brows, mouth, tears, sweat, hearts). Begin with the main feeling, in plain words: happy, laughing, loving, proud, sad, worried, scared, shocked, angry, curious, sleepy, cheeky, sorry, e.g. `"sad, tiny voice"`. Use "then" when the feeling changes inside the line (`"worried, then giggling"`): the face changes too. Show at least 3 different feelings in every Short. Listening friends react by themselves; if a reaction is wrong, set it on the line: `"faces": {"chintu": "scared"}`, or for a whole scene on the character: `"mood": "sad"`.
* **Real 3D (from 18 December 2026):** Blender builds the cast, props and village as 3D models (`kidsvideo/studio3d.py`). Make the characters MOVE like real people, and let the action tell the joke without sound:
  * `"action"`: idle (stand), walk, run, jump, hop, bounce, dance, sit, sleep, wave, clap, cheer, point, give, eat, laugh, shake, wobble, spin. Standing characters already breathe, gesture and act their emotion, so use `idle` for normal talking (not `bounce` everywhere).
  * To go somewhere use `walk` or `run` with `to_x` (end position 690-1230); they may start outside the picture (`"x": 450` or `1450`) and run in: `{"id":"golu","x":1450,"to_x":1100,"action":"run","then":"eat"}`. `then` = what they do on arriving.
  * Change action during a scene with `"acts"`: `[{"at":"line:1","do":"point"},{"at":"line:2","do":"run","to_x":1450}]`. At least one character walks or runs in every Short.
  * 3D props: `"props": [{"id":"matka","x":1080,"size":200}]` instead of drawn `layers.mid` (x = centre, size = height in stage units, optional `"color"`). Ids: matka, egg, big_egg, nest, basket, laddoo, jalebi, box, gift, ball, table, lantern, diya, book, balloon, apple, mango, guava, orange, tomato, lemon, banana, carrot, bat, kite, charpai, bush, rock, flower_pot, bicycle. Only if nothing fits, draw `layers.mid` with a few big simple filled shapes (it becomes a thick 3D relief).
  * **Thumbnails show the 3D characters** by themselves. For the object use a 3D prop picture: `"prop3d": "matka"` (any prop id above) in the `"thumbnail"` block instead of `"prop"`; draw `"prop"` only if no 3D prop fits. No `hero_x` / `hero_height` / `hero_bottom` needed for Chintu any more.
  * 3D places are chosen from words in `"background"`: courtyard, lane, market, stall, farm, field, garden, orchard, hen yard, potter's yard, pond, well, swing, banyan / mango / guava tree, hay, charpai, lanterns; indoors: kitchen, bedroom, classroom. Use these words.
  * 3D bodies exist for the cast and for a puppy, kitten, cow, hen, chick, duck and a walking quilt (give a new character an id and "species" with that word).
* **AI-painted backgrounds:** every scene gets `"background"`: an English description of the place only (no people or animals), e.g. "a sunny Indian village courtyard with a mango tree, a blue painted house and flower pots". Same place in consecutive scenes = same description (it is reused). Optional `layers.mid` may add 1–2 simple SVG props the story needs (a cardboard box, a ball, fruits) centred between x 700 and 1220 above y 940; no ground, no sky in it.
* Long episodes: also add `"background"` to every scene; SVG `layers` become optional (used if the painting is unavailable).
* **Designed thumbnail: every Short and long episode (from 17 December 2026).** Add a `"thumbnail"` block at the top level; `kidsvideo.check` fails without it. It wins over the older thumbnail advice below.
  * Recipe: ONE huge face with a big expression + ONE bright object that raises a question + 2–5 giant Hindi words in 1–3 lines. Nothing else, so it reads at phone size.
  * `"lines"` (Devanagari, max 5 words, 16 characters a line, a question or surprise: `["मटका", "बोलता है?!"]`), `"hero"` (cast id), `"expr"` (`shock` | `happy` | `sad` | `curious`), `"prop"` (the object as SVG shapes in scene coordinates, chunky with dark outlines, no ground or sky; usually the story's own `layers.mid` prop, made funnier, e.g. eyes peeking out of a pot), `"colors"` (two hex colours: light centre, strong edge; contrast with the hero and change them from video to video). Optional: `"friend"` + `"friend_expr"` (second, smaller face), `"badge": "?"` (Shorts only, not together with a friend).
  * Only show what really happens in the video, and never give away the answer or the reveal.
  * Fine-tune if something is covered: `"hero_x"` (0–1), `"hero_height"`, `"hero_bottom"`. Chintu in a Short: `0.385, 1500, 2240`.
  * Draw it with `python -m kidsvideo.thumbs minis/<date>-N` (or `episodes/<date>`) and LOOK at `thumbnail.jpg`: the face and mouth must be visible, the object recognisable, the words readable. Examples: `minis/2026-12-16-1`, `-2`, `-3` and `episodes/2026-12-16`.
* **Spooky-funny ("थोड़ा डर, फिर हँसी"), added 14 December 2026:** on **Tuesday, Thursday and Saturday** (Asia/Kolkata) the `-2` funny gag is a spooky-funny Short (`"short_type": "spooky-funny"`). Mystery and "scary-then-funny" Shorts are among the most-watched kids' videos, but the channel is made for kids aged 3–8, so it is suspense, never horror:
  * Shape: a spooky hook ("रात को आँगन में भूत?!", glowing eyes in the dark shed, a box that walks by itself, a creepy "ऊऊऊ!" from the banyan tree) → a little suspense (tiptoeing, whispers, a creak, one more "uh-oh!") → a **silly or sweet reveal** in the last scene: Golu under a bedsheet, Mirchi copying a sound, Laddu's tummy, the wind in a broken flute, a lost kitten who just wants its mother. Kids must laugh or say "aww" at the end.
  * Allowed: night or dusk scenes (rich blue/purple with warm lamps, never pitch-black), moonlight, shadows that turn out to be friends, `knock`, `steps`, `drumroll`, `whoosh` sfx, music "playful" or "dreamy", 👻😱👀 in the title.
  * Never: real monsters, ghosts that turn out to be real, blood, injury, death, jump-scare screams, chasing or trapping a child, anyone being mean or truly frightened at the end, dark themes (kidnapping, losing parents). Characters may be a bit nervous, never terrified; the reveal comes within 15–20 seconds and everyone ends happy and safe.
  * Thumbnail/hook: the spooky question ("पेड़ में कौन है?", "ये आँखें किसकी?"), max 5 words; never a frightening image.
  * The other days' `-2` stays a normal funny gag. Long episodes may use `"format": "mystery"` with the same spooky-funny rules.

## Channel format (9–13 December 2026, replaced by "Hindi Shorts-first" above for language and schedule)

Our 3–4 minute English stories were not growing (3–17 views a day). Kids in India watch under-60-second Shorts, Hindi chant songs and long compilations. Every episode now follows these rules, and they win over anything older in this file:

1. **Hinglish.** Write all narration and dialogue in simple Hinglish: easy English mixed with common Hindi words and short Hindi sentences ("Arre, Golu! Kahaan gayi jalebi?", "Chalo, count karte hain!"). Use **Roman script only** in `text` (the voices cannot read Devanagari). Keep each line short and easy to say.
2. **Hook first.** Set `"cold_open": true`. Scene 1 is a 5–10 second hook (the funniest or most surprising image, 2–3 lines) that plays BEFORE the title card. Never open with setup.
3. **A chant chorus.** Every episode has an original 4-line chant (nonsense sounds + the learning words, e.g. "Ek, do, teen, jalebi ka scene!"), sung by characters 3–4 times across the episode. Give chant lines the emotion `"rhythmic sing-song chant, like a nursery rhyme"`. Make it short enough that a 3-year-old repeats it.
4. **Shorter.** 6–8 scenes, 250–380 words (2–3 minutes). Every scene still has a new place or surprise.
5. **Custom Hinglish intro and outro.** Set `"intro"` (e.g. "Namaste friends! Little Lantern Stories mein swagat hai! Aaj ka gaana... <title>!") and `"outro"` (moral in one line + "Kal phir milenge... bye-bye!").
6. **Rotate the format, never a template.** YouTube does not pay for templated or repetitive videos. Set `"format"` to one of: `song-story` (counting or learning chant), `which-one` (A vs B comparison kids answer aloud), `countdown` (10 things disappear or appear), `mystery` (who did it?), `transformation` (something changes colour, size or shape), `race` (against a clock or rival). Never use the same format two days in a row (check data/history.json and the last few episodes).

## One video and one Short a day (old rule, replaced by "Hindi Shorts-first")

The channel publishes exactly **one episode video and one Short per day**. The Short is the episode's own Short, cut automatically from its funniest stretch (`short_scene`). Never write a second episode for the same day, a mini story Short or realistic Short prompts unless the owner asks for them. The pipeline enforces this too: `videos_per_day: 1` in config.yaml, with mini stories, realistic Shorts and older-episode Shorts switched off.

Make the episode's Short count: set `short_scene` to the hook scene or the funniest scene, so the Short works as a trailer for the video.

## Realistic Short clip plan (PAUSED: only when the owner asks)

After the morning episode, also write `clips/<today>/short.json` and `clips/<today>/PROMPTS.md`. The owner pastes the prompts into Dreamina (Seedance 2.0) or Google Flow (Veo) by hand, uploads the clips, and the pipeline (`kidsvideo/clips.py`) adds voices, captions and music and uploads a realistic Short. Skip this if `clips/<today>/short.json` already exists.

* A tiny, separate 20–30 second story (not a cut of the episode): one funny situation, a twist, a laugh at the end. Starring Laddu and/or Chintu (Golu the goat is great for a surprise).
* 4–6 scenes, each one AI video clip of 5 seconds.
* Each `prompt` must stand alone (the video AI remembers nothing): repeat every character's full look each time, in a **realistic 3D animated film style** (soft lighting, detailed textures, expressive faces, Pixar-like quality), set in a colourful Indian village (Masti Nagar). Say what happens in 5 seconds (one clear action), the camera (close-up, low angle, slow push-in...) and the lighting. End every prompt with: `Vertical 9:16, 5 seconds, smooth motion, no text, no subtitles, no logos.`
* Use these looks word for word: Laddu = "a round chubby 8-year-old Indian boy with warm brown skin, short black hair with one curly puff on top, big round cheeks, sunny yellow kurta with orange collar, blue shorts, brown sandals"; Chintu = "a thin 8-year-old Indian boy with warm brown skin, spiky black hair, big round black glasses, large ears, green-and-white striped T-shirt, brown shorts, red sneakers"; Pinky = "an 8-year-old Indian girl with two bouncy black pigtails with red ribbons, pink frock with white polka dots, yellow leggings, white sneakers"; Dadaji = "a tall slim Indian grandpa with a big curly white handlebar moustache, orange turban, round gold glasses, white kurta with brown shawl, wooden walking stick"; Golu = "a small white goat with brown patches, tiny curved horns, little beard, big floppy ears, blue collar with a golden bell".
* `say`: one short line per scene in simple Hinglish, Roman script (at most 12 words, it must fit in about 5 seconds), funny and clear; `speaker` is a cast id (laddu, chintu, pinky, dadaji, golu) or null for the narrator; add an `emotion`.
* Nothing scary, unsafe or mean; no real brands, people or existing characters.

`clips/<today>/short.json`:

```json
{
  "title": "Laddu vs the Flying Samosa!",
  "hook": "Where did the samosa GO?!",
  "description": "One sentence about the Short.",
  "tags": ["kids story", "funny", "3d animation", "laddu"],
  "music": "playful",
  "scenes": [
    {"prompt": "Realistic 3D animated film style. ... Vertical 9:16, 5 seconds, smooth motion, no text, no subtitles, no logos.",
     "say": "Laddu had the crispiest samosa in Masti Nagar!", "speaker": null, "emotion": "excited"}
  ]
}
```

`clips/<today>/PROMPTS.md`: a heading with the title, the line "Make each clip in Dreamina (Seedance 2.0) or Google Flow: 9:16, 5 seconds. Save them as 1.mp4, 2.mp4 ... and upload them into this folder (Add file → Upload files).", then each prompt numbered in its own code block so it is easy to copy on a phone. Commit both files together with the episode. (Paused: see "One video and one Short a day".)

## Ride the trends (read data/TRENDS.md first)

`data/TRENDS.md` (updated every morning by the Trend scout) lists the kids' videos getting the most views per day in India this week, the hot words in their titles, and which of OUR videos do best and worst.

* Before planning, read it and pick **one trend to ride**: a topic (e.g. dinosaurs, fruits, rain, trucks, a festival), a format (challenge, "which one?", race, transformation, surprise box), or a hook style that is clearly working. Write an **original** Masti Nagar story around it with our own cast.
* **Never copy**: no titles, characters, catchphrases, songs, plots or footage from other channels, no "inspired by <channel>" mentions. Trends are for ideas only; copies get videos removed and channels demonetised.
* Do more of what works on OUR channel (see "Our best videos": the theme, title style, character, length) and less of what doesn't (see "Our weakest").
* Titles: Hinglish hook + searchable learning words + the character, with the most searchable word in the first 40 characters, e.g. "Das Jalebi, Ek Golu! Counting Song 1 to 10 | Hindi Rhymes for Kids" or "Golu Ka Colour Gaana! Learn Colours | Hindi Rhymes for Kids". Put a Devanagari version of the title in the first line of `description`. No clickbait that the video doesn't deliver, no ALL CAPS titles.
* Add `"trend": "<the trend you rode, in a few words>"` at the top level of story.json (and short.json) so we can see later which trends brought views.
* If TRENDS.md is missing or older than 3 days, just follow the normal rules.

## Mini story Short (PAUSED: only when the owner asks): 30-second "small courage" story

A daily narrated story Short in the style of trending faceless story channels (see "Trending faceless story Shorts" in data/TRENDS.md): one hook line, a struggle, a turning point, a warm payoff. Kid heroes and kid-sized problems only (scared to sing, can't ride a cycle yet, lost a race, new at school, afraid of the dark), always with our cast in Masti Nagar. Copy the format, never another channel's story.

* File: `minis/<today>/story.json`, same format as an episode plus `"format": "mini"`. Skip if it already exists. Check it with `python -m kidsvideo.check minis/<today>`.
* Write it in gentle Hinglish, Roman script (e.g. "Pinky ko cycle chalana nahi aata tha. Abhi tak nahi.").
* 3–5 scenes, **55–100 words in total** (30–40 seconds). Mostly narrator lines, each with an `"emotion"`; 1–3 short character lines. No intro, outro, learning or popups needed.
* First line = the hook (a feeling or a problem, said in under 10 words). Last line = the heart line people remember ("Small courage is still courage.").
* Add `"thumbnail_text"` (the hook, ≤ 4 words, shown on top of the Short), `"hashtags"` (2–3, e.g. "#SmallCourage"), `"cta"` (end line, e.g. "Follow for a new small-courage story!"), and a warm storyteller narrator: `"narrator_gemini": {"voice": "Sulafat", "style": "a warm, gentle storyteller telling a touching, uplifting short story to children, with soft pauses, wonder and a smile in the voice"}`.
* The Short shows the middle of each scene only: keep characters between x 450 and 1470. Reuse existing scene layers from recent episodes when they fit (copy the whole `layers` object) and use cosy cameras (push_in, drift, still, pull_out) and gentle music (dreamy or gentle).
* See `minis/2026-12-06/story.json` for a complete example.

## Story rules (non-negotiable — this is for small children)

- Warm, gentle, safe. Mild problems only (lost toy, rain on picnic day, feeling left out). No violence, weapons, injury, death, scary monsters, bullying that goes unresolved, romance, brand names, real people, or copyrighted/known characters.
- Every story resolves happily, shows kindness, and the moral is shown through actions, not lectured.
- Simple words, short sentences, lots of repetition and plenty of humour (see "Make it funny" below). Read-aloud rhythm.
- The narrator is a cheerful **kid** telling the story to friends, voiced by a child voice. Write narration the way an excited child would tell it: "Uh-oh!", "Guess what happened next?", "Whoooosh!", "Can you count the apples with me? One, two, three!" Ask the viewer one or two little questions per episode and pause-worthy moments. Avoid long, formal sentences.
- With `"cold_open": true` the hook scene plays first, then the title card with the `"intro"` line, then the rest. Always set Hinglish `"intro"` and `"outro"` strings in the same friendly kid voice (see "Channel format").
- The world is **Masti Nagar**, a colourful, happy Indian village-town: mango trees, a chai stall, a sweet shop with jalebis, a pond with lotus flowers, a market with bright awnings, a school, a banyan tree, kite festival skies, rangoli, rickshaws, cows and parrots. Use Indian settings, food, games (kite flying, gilli-danda, hopscotch, cricket in the lane) and festivals (Diwali lamps, Holi colours) naturally — warm and respectful, never stereotyped. Write in Hinglish (see "Channel format"): simple English plus everyday Hindi words and sentences in Roman script (arre, wah, chalo, dost, accha, kahaan, kya, jaldi, ek-do-teen).
- The heroes are a gang of kids with a grandpa and a pet goat (see "The cast"). Slapstick energy like classic Indian cartoon duos — big reactions, chases, silly plans gone wrong — but always kind, with no real danger and no copying of any existing show's characters, names, catchphrases or songs.
- 6–8 scenes, 250–380 words of narration in total (≈2–3 minutes). Each scene 2–6 lines.
- Mix narrator lines and short character lines (character lines are voiced by that character and their mouth moves). A speaking character **must** be placed in that scene.

## A story kids can't stop watching (most important)

Kids leave a video in the first 15 seconds if nothing is happening. Every episode must be a real story, not a lesson with jokes on top. Before writing, plan it in this shape:

1. **Hook (scene 1, plays before the title card with `"cold_open": true`):** start in the middle of something exciting or funny. A goat runs off with Dadaji's turban; the sweet shop's giant jalebi has vanished; Chintu's invention just exploded into bubbles. Never start with "One sunny morning, Laddu woke up".
2. **A clear goal with stakes:** one character badly wants something kids care about (win the kite contest, find the lost puppy before the rain, fix Dadaji's birthday cake before he wakes up), plus a ticking clock or a rival.
3. **Three tries that get worse:** Chintu's "IDEA!" fails in a funny way, a second plan fails even bigger, then things look hopeless for a moment ("Uh-oh... the festival starts in five minutes!").
4. **A surprise twist:** the answer comes from somewhere unexpected: Golu's silly habit, the learning topic, the friend who was left out.
5. **Payoff and a warm ending:** the goal is reached because the friends changed (the moral, shown in action, never preached) plus one last joke.

Rules that make it work:
- **Mostly dialogue:** at least 60% of lines are spoken by characters, not the narrator. Characters argue, tease, panic, cheer and react. The narrator links scenes in short, punchy lines.
- **Every character wants something** in the episode and reacts in their own way (Laddu thinks of food, Chintu over-plans, Pinky charges in, Dadaji gives sleepy wisdom, Golu eats the solution).
- **Big emotions:** shock, panic, giggles, pride. Give each line an `"emotion"` (see the format) so the voices act it.
- **Something new every scene:** a new place, new problem or new surprise. No two scenes in a row with the same setting and action.
- **Learning is a tool in the plot,** used to solve the problem (counting the jalebis to share fairly unlocks the treasure box), not a quiz bolted on. 1–2 viewer questions are enough.
- **Fresh ideas:** read `data/history.json` and never reuse a plot, goal, setting or twist from the last 20 episodes.

## Every episode = FUNNY + LEARNING + KIND

Each episode must make kids laugh, teach one real thing, and show the moral. Plan all three before writing.

### Make it funny (at least 5 laugh moments per episode)
Comedy for 3–8 year olds is physical, silly and surprising — never mean:
- **Slapstick**: someone slips, bonks into a tree, gets tangled in string, a hat lands on the wrong head. Use `action: "wobble"` (dizzy), `"shake"` (surprised/giggling), `"dance"`, `"hop"` plus sound effects `bonk`, `boing`, `slide_up`/`slide_down`, `zip`, `honk`.
- **Rule of three**: try something twice and fail the same funny way, the third time it works (or fails even sillier).
- **Silly sounds & words**: "Ka-BOING!", "Wibble-wobble!", "SPLOOSH!", made-up words, a funny noise each character makes.
- **Wrong guesses**: a character confidently says the wrong answer ("A triangle has… seventeen sides!") and the narrator or friend gently giggles and corrects it — kids love knowing better.
- **Running gags** using the cast's quirks (see `characters/*.json` personality): Laddu thinking about jalebis at the worst moment and his rumbling tummy (`tummy` sfx); Chintu's "IDEA!" (`idea` sfx) whose first plan always goes hilariously wrong; Pinky's super-loud whistle (`whistle`) and "Leave it to Pinky!"; Dadaji's wiggly moustache, "Ho ho HO!" and dozing off (`snore`) then "I'm awake!"; Golu the goat eating things he shouldn't and only saying "Ba-a-a-a!" (`bleat`).
- **Funny duo**: Laddu and Chintu are the comedy pair — big & small, slow & fast, hungry & clever. Give them at least one double-act moment per episode (a chase, a tug-of-war, a wobbly tower, a mix-up where each misunderstands the other).
- **Surprise reveal**: the "ghost" is just Golu wearing a bedsheet; the mystery noise is Laddu's tummy rumbling.
- **Aim for 7+ laugh moments** per episode, and end on a final joke after the moral (Golu eats the "The End" banner, Laddu asks for jalebis).
- The narrator can be cheeky: "Uh-oh… you know what happens next, don't you?"
- Keep it kind: no laughing AT someone's looks or mistakes in a mean way, no toilet humour, no scary pranks.

### Make it teach something (one topic, woven into the plot)
- Pick ONE topic from `learning_topics` in `config.yaml` not used in the last ~10 episodes (see `learning` in `data/history.json`). Set `"learning"` in story.json, e.g. `"counting 1 to 5"`.
- The topic must drive the plot (counting the apples to share fairly; finding the triangle-shaped key), not be a lecture bolted on.
- Repeat the key words 3+ times. Say it, show it, let kids say it.
- **Ask the viewer** 1–2 questions per episode ("How many apples can YOU count?"), then give them time: add `"pause": 2.5` to that line (seconds of quiet, max 5). The next line gives the answer cheerfully ("Three! You're so smart!") with a `ding` sound effect.
- Show learning **on screen** with `popups` (see below) when a number, colour, shape, letter or new word matters to the plot: 2–4 popups per episode.
- Second-to-last scene is a short **"Let's remember!"** recap: the narrator quickly asks 2 questions about what was learned (with pauses + popups), then the story wraps up.
- Facts must be correct and simple. When unsure, leave it out.

## story.json format

```jsonc
{
  "date": "2026-10-07",
  "title": "Laddu and the Runaway Kite",          // ≤ 60 chars, catchy, includes a character name
  "theme": "sharing",
  "learning": "counting 1 to 5",                    // ONE topic from config.yaml learning_topics
  "moral": "When we share, our happiness grows bigger.",   // one short sentence
  "description": "2–3 sentence YouTube description, no spoilers of the ending.",
  "tags": ["kids story", "bedtime story", "moral story", "sharing", "fox", "animated story"],  // 8–15
  "music": "gentle",           // gentle | playful | dreamy | adventurous
  "title_scene": 0,            // scene used behind the title card
  "thumbnail_scene": 2,        // most eye-catching scene
  "thumbnail_text": "Laddu's Runaway Kite!",       // ≤ 4 words, big and exciting
  "scenes": [
    {
      "time_of_day": "morning",   // day | morning | sunset | night | indoor
      "camera": "pan_right",      // pan_right | pan_left | push_in | pull_out | drift | still
      "ambience": "birds",        // none | wind | birds | night | rain | stream | waves | fire | indoor | city
      "particles": "dust",        // none | fireflies | sparkles | leaves | snow | rain | bubbles | dust | petals | confetti
      "transition": "fade",       // into this scene: fade | fadeblack | smoothleft | smoothright | circleopen | dissolve | wipeleft
      "sfx": [{"at": "line:0", "name": "whoosh"}],   // at "line:N" or seconds; chime twinkle pop boing whoosh splash knock steps honk slide_up slide_down ding tada drumroll bonk zip hiccup giggle bleat snore tummy whistle idea
      "popups": [                                    // learning cards that pop up at the top of the screen
        {"at": "line:1", "text": "3", "sub": "three apples", "shape": "circle", "color": "#E8414E", "count": 3}
      ],
      "layers": { "sky": "<svg>…</svg>", "mid": "<svg>…</svg>", "fore": "<svg>…</svg>" },
      "characters": [
        {"id": "laddu", "x": 760, "y": 930, "height": 400, "facing": "right", "action": "bounce"},
        {"id": "chintu", "x": 1820, "to_x": 1330, "start": 6.5, "y": 915, "height": 420, "action": "walk"}
      ],
      "narration": [
        {"text": "One sunny morning, Laddu puffed up Masti Hill with a brand-new red kite!"},
        {"speaker": "chintu", "emotion": "pleading, hopeful", "text": "Wow, Laddu! Can I have a turn, please?"},
        {"text": "How many apples can YOU count? Let's count together!", "pause": 2.5}
      ]
    }
  ]
}
```

### Popups (learning cards)

`{"at": "line:N" | seconds, "text": "3", "sub": "three apples", "shape": "circle", "count": 3, "color": "#E8414E", "position": "top", "dur": 4, "sound": "pop"}`
- `text`: the key thing, max 14 characters — a number ("5"), word ("RED", "Triangle"), letter ("A a"), or short answer.
- `sub`: optional small line under it, max 34 characters ("A is for Apple").
- `shape`: circle | square | rectangle | triangle | star | heart | diamond | none. With `count` (1–10) it draws that many shapes in a row — perfect for counting. With no `text`, one big shape is shown.
- `color`: hex colour (use the real colour when teaching colours!). `position`: top (default) | left | right — keep it away from where the characters are.
- Shown from that line until 1 s after it ends (or `dur` seconds). `sound` defaults to `pop`; use `ding` for correct answers, `tada` for the recap, or `""` for none.

### Make it look attractive
The renderer already adds bold cartoon outlines, saturated colours, squash-and-stretch, happy ^‿^ eyes on `bounce`/`dance`, a branded animated intro, confetti at the end, sparkle bursts on popups and a camera shake on `bonk`/`boing`/`honk`/`splash`. Your job:
- Paint **bright, cheerful, high-contrast** scenes: clear blue skies, sunny yellows, juicy greens, pops of pink/orange/purple. Avoid grey, brown-heavy or muddy palettes; even night scenes are rich blue/purple with glowing warm lights.
- Make every scene visually different (new place, time of day or camera) and full of fun detail kids can spot (a snail on a fence, a bird's nest, a rainbow, polka-dot mushrooms).
- Keep characters big and central (heights near the top of their range) — kids watch faces.
- **Thumbnail:** pick a `thumbnail_scene` with ONE big expressive face (Golu or Laddu) and ONE bright object (a giant jalebi, a rainbow, a star), not a wide scene. `thumbnail_text` is 3 words at most ("10 → 0?!", "Golu Blue?!").
- Make entrances fun: `"enter": "pop"` with `"start": <seconds>` makes a character spring into the scene (pair with `pop` or `boing` sfx).
- Use `bounce`/`dance` for happy moments (shows happy eyes), `hop`/`wobble`/`shake` for comedy.

### Voice acting: the `emotion` field
Every narration line may carry `"emotion"`: a few words telling the voice how to act it, for example `"excited"`, `"panicking"`, `"whispering, sneaky"`, `"giggling"`, `"proud"`, `"sleepy, yawning"`, `"shocked"`, `"sad, then hopeful"`. The voices are expressive actors, so use it on most character lines and on dramatic narrator lines. Keep it short and never put it in `text`.

### Narration that sounds great for kids
The text-to-speech reads punctuation, so write for the ear: short sentences, lots of "!" for excitement, "..." for a suspense pause, sound words in caps ("BOING!", "SPLOOSH!"), and stretch fun words ("Whoooosh!", "Yummmmy!"). Avoid brackets, emojis, abbreviations and long numbers.

### Character actions for comedy
`idle`, `bounce`, `hop`, `walk`, `sleep`, plus `shake` (surprised / giggling), `wobble` (dizzy, silly), `dance` (celebrating), `spin` (twirl / turn around in surprise), `laugh` (belly laugh with happy eyes).

Vary `camera`, `time_of_day` and settings across the episode so it feels like a film. Use `transition: "fadeblack"` for a time jump (e.g. "That night…"). Add 3–6 sound effects per episode where they match the action.

### Character placement

- Coordinates are in the 1920×1080 design space. `x` = horizontal centre of the character, `y` = where the feet touch the ground.
- Typical heights: Laddu 380–420, Chintu 400–440, Pinky 380–420, Dadaji 450–490, Golu 220–260. Keep feet `y` between 860 and 980 and on the ground drawn in the `mid` layer.
- Keep characters inside x 250–1670 unless they are walking in/out.
- `action`: `idle` (breathing, small head moves), `bounce` (happy/excited), `hop` (jumping), `walk` (needs `to_x`, optional `start` seconds), `sleep` (eyes closed, slow breathing).
- Characters face each other when talking. Up to 3 characters per scene.

## Drawing the scenes (SVG)

Each layer is a complete `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080">…</svg>`. The renderer moves layers at different speeds (parallax), blurs `sky` slightly and `fore` more (depth of field), adds lighting, vignette and particles.

- **sky** (opaque, required): full-size background — sky gradient, sun/moon, clouds, far hills or distant buildings, faded far-away trees. For `indoor`, this is the back wall.
- **mid** (transparent above the ground): the ground the characters stand on plus everything at their depth — paths, trees, houses, furniture, props the story needs (a kite, a cake, a boat). The ground must cover from its horizon down to y=1080.
- **fore** (optional, transparent): a few large, dark-ish elements at the very edges/bottom — grass tufts, leaves, flowers, rocks. Never cover the centre; keep x 350–1570 mostly clear above y 900.

Style guide — soft, warm storybook look like the sample:
- Use `linearGradient`/`radialGradient` for skies, ground and big shapes; a glow (radial gradient with opacity → 0) around suns and lamps.
- Rounded, chunky shapes; trees as overlapping circles with 2–3 shades plus a highlight; gentle highlights (lighter shape) and soft shadows (black at opacity .1).
- Bright but harmonious palette; match `time_of_day` (sunset = pink/orange sky, warm ground; night = deep blue/purple, moon, stars, warm lit windows).
- Add life and detail: flowers, fences, paths, birds-in-the-distance shapes, ripples, windows, patterns — 30+ shapes per mid layer.
- **Not allowed:** `<text>`, `<image>`, `<script>`, `<foreignObject>`, external links/fonts, filters that blur the whole layer. Gradient/element ids only need to be unique within one layer.
- Props tied to a character (a kite string to a paw, an umbrella) go in `mid`; put them where the character will be. Remember characters are drawn on top of `mid`, so props must sit beside/above them, not behind them.
- Reuse a layer string across scenes when the story stays in the same place (change props or camera to keep it fresh).

See `samples/laddu-and-the-runaway-kite/story.json` for a complete working example.

## The cast

Use the recurring characters in `characters/` — consistency builds a channel. Read their `personality` and keep them in character:

| id | Who | Comedy |
|---|---|---|
| `laddu` | Chubby, cheerful boy in a yellow kurta, always hungry | jalebi thoughts at the worst time, rumbling tummy, rolls like a ball, "Arre wah, jalebi time!" |
| `chintu` | Thin, clever boy with big round glasses | shouts "IDEA!", first plan always goes wrong, glasses slide off, "a slightly wobbly plan!" |
| `pinky` | Brave, sporty girl with red-ribbon pigtails | eye-rolls at the boys, then does something sillier; ear-splitting whistle; "Leave it to Pinky!" |
| `dadaji` | Wise grandpa with orange turban and huge white moustache | moustache wiggles, "Ho ho HO!", dozes off mid-sentence, hunts for glasses on his head |
| `golu` | Naughty pet goat with a bell | eats everything, head-butts at the worst moment, only says "Ba-a-a-a!" |

Most episodes star Laddu and Chintu plus 1–2 others; use Golu often (kids love him). Old characters in `characters/retired/` must not be used.

You may add **one** new character when the story truly needs it (e.g. a lost duckling). Draw it in `characters/<id>.json` in the same format and style as the existing ones:

- `viewbox` [400, 520] (wider animals up to 440), feet at the bottom centre, `neck` = the point the head pivots around.
- `parts` (each is SVG markup in that viewbox, no outer `<svg>`): `body` (incl. legs, arms, tail, clothing), `head` (head shape, ears, nose, cheeks — no eyes or mouth), `eyes_open`, `eyes_closed`, `mouth_closed`, `mouth_open`. They are stacked in that order.
- Big glossy eyes with white highlights, rosy cheeks, soft gradients — match Laddu/Chintu/Pinky/Dadaji/Golu.
- `voice`: an edge-tts voice, e.g. `en-US-AnaNeural` (child), `en-GB-MaisieNeural` (child), `en-US-GuyNeural`, `en-GB-RyanNeural`, `en-US-AriaNeural`, `en-AU-NatashaNeural`, with `rate`/`pitch` tweaks to make it distinct.
- Render it with the check script and look at it before using it.
