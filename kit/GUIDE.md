# TO THINK: daily Short kit
Style: 1080x1920, 30 fps, 45-60 s, flat 2D drawings with thick ink outlines, one bright background per scene, big Cairo 900 Arabic captions popping in word by word, yellow wipe between scenes. **No narration**: captions, original synth music and sound effects only.

## Make one
1. Work in a copy: `cp -r kit ~/day && cd ~/day`, then `npm i puppeteer-core @fontsource/cairo` and `pip install soundfile numpy`. Chrome is at /usr/bin/google-chrome.
2. Write `script.json` (10-15 short captions; no overlong lines), run `python3 timing.py`, aim for 45-60 s. First caption is a question that hooks in 2 s; include a 3 s countdown for the viewer to answer; end by asking for an answer in the comments.
3. `page.html` is the finished example (episode 1, the car). Keep the helpers (fs, rr, back, io, pr, caption, badge, wipe, fonts) and write NEW drawings and scenes in `draw(t)` for today's subject; scene times come from `K[id].s/.e`. Do not reuse the car.
4. Write `sfx.json`, run `python3 music.py <episode number>`.
5. Preview before the full render: `node render.js s 1,5,10,...` writes s_T.jpg stills. LOOK at every scene at full size: nothing overlapping, cut off or misspelled; keep important things inside x 60-930 and y 250-1500.
6. `bash build.sh to-think-NN-slug.mp4`, then look at frames of the finished file. Must stay under 100 MB.

## Title, description, hashtags (required for every video, never skipped)
The channel owner cares about these most, the hashtags above all. Spend real effort on them.
- **Title:** Arabic, ideally under 50 characters, a question that creates curiosity, strongest words first. It must match what the video shows. Write five, keep the best.
- **Description:** line 1 repeats the question with the 1-2 main search words; line 2 asks for the viewer's answer in the comments; then the hashtags.
- **Hashtags:** 5 in total, in the description, no spaces inside a tag (use _):
  1. exactly one for today's subject (e.g. #سفينة_ثيسيوس)
  2. two broad ones people really use for this kind of video (e.g. #ألغاز #هل_تعلم #ذكاء #فلسفة)
  3. one for the channel's niche (e.g. #أسئلة_تفكير)
  4. #Shorts
  The three most important come first: YouTube may show up to three beside the title. Look up on the web/YouTube that the broad ones are in use; vary them between days and never use one unrelated to the video (YouTube treats that and over-tagging as a violation).
- Also fill the upload's `tags` field with 5-10 plain Arabic search words, including common spellings.
- **Before uploading, check:** title present, description present, 5 hashtags inside the description, tags filled. If any is missing, do not upload until it is there.
- Write the title and hashtags used into the topics.md line. From the second week on, read which videos did best and prefer the hashtags and title style of those.
