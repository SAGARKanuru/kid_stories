# Realistic Shorts (free, made by you in Dreamina / Google Flow)

Every morning the daily task writes `clips/<date>/PROMPTS.md` and `clips/<date>/short.json`.

**What you do (about 10 minutes):**

1. Open `clips/<date>/PROMPTS.md` on GitHub and copy prompt 1.
2. Paste it into **Dreamina → AI Video → Seedance 2.0** (or Google Flow / Veo). Choose **9:16** and **5 seconds**. Generate and download.
3. Do the same for each prompt. Name the files `1.mp4`, `2.mp4`, `3.mp4` … in prompt order.
   *Tip:* the characters look more alike from clip to clip if you use **image-to-video**: take a screenshot of clip 1 and give it as the reference image for the next clips.
4. In GitHub, open the `clips/<date>` folder → **Add file → Upload files** → drop all the clips → **Commit changes**.

That's it. GitHub Actions then adds the voices, captions, title, music and an end card, makes a 1080x1920 Short and uploads it to YouTube. The clips are removed from the repo after upload to keep it small.

* If you upload only some clips, it waits until all of them are there (you can add the rest later).
* Clips can have their own sound: it is kept, but quieter while a character speaks (`keep_clip_audio` in config.yaml).
* Each Short is **scheduled**: uploaded as private and YouTube makes it public at **7:00 PM India time** (the next free evening, one per day). Change `publish_at` in config.yaml, or set it to "" to publish right away.
* Uploads use `youtube.realistic` in `config.yaml`: public, **not** Made for Kids, AI-content disclosure on.
* You can also make your own folder any day: create `clips/<any-name>/short.json` (copy one from an earlier day) and upload clips next to it.
