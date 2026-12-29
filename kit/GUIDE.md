# TO THINK: daily Short kit
Style: 1080x1920, 30 fps, 45-60 s, flat 2D drawings with thick ink outlines, one bright background per scene, big Cairo 900 Arabic captions popping in word by word, yellow wipe between scenes. **No narration**: captions, original synth music and sound effects only.

## Make one
1. Work in a copy: `cp -r kit ~/day && cd ~/day`, then `npm i puppeteer-core @fontsource/cairo` and `pip install soundfile numpy`. Chrome is at /usr/bin/google-chrome.
2. Write `script.json` (10-15 short captions; no overlong lines), run `python3 timing.py`, aim for 45-60 s. First caption is a question that hooks in 2 s; include a 3 s countdown for the viewer to answer; end by asking for an answer in the comments.
3. `page.html` is the finished example (episode 1, the car). Keep the helpers (fs, rr, back, io, pr, caption, badge, wipe, fonts) and write NEW drawings and scenes in `draw(t)` for today's subject; scene times come from `K[id].s/.e`. Do not reuse the car.
4. Write `sfx.json`, run `python3 music.py <episode number>`.
5. Preview before the full render: `node render.js s 1,5,10,...` writes s_T.jpg stills. LOOK at every scene at full size: nothing overlapping, cut off or misspelled; keep important things inside x 60-930 and y 250-1500.
6. `bash build.sh to-think-NN-slug.mp4`, then look at frames of the finished file. Must stay under 100 MB.
