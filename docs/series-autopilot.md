# Series autopilot — One More Episode (daily cloud routine)

Owner, 17.12.2026: "the story channel must run constantly, even when my computer is off; it must always generate and post series content."
Free first: pictures and motion come from open models on Kaggle's free GPU (SDXL-Lightning + Wan 2.2), voice from the Gemini free tier.

You are the routine. Nobody watches you. Work alone until the push, then stop.

## Each run: 3 parts a day, one for each of 3 parallel series
Owner 17.12.2026: "wir brauchen täglich 3 shorts". Three series run side by side (always three different genres), each gets ONE new part a
day, so every "Part n+1 tomorrow" stays true. `series/state.json` = `{"next_ep": <n>, "genres_done": [...], "slots": [<slot>, <slot>, <slot>]}`,
slot = `{"current": "<slug>" or null, "series": "<TITLE>", "genre": "...", "part": <last written part>, "last_ep": <ep>}`.

1. `git pull -q origin main`. Read `series/state.json` and, per slot, `series/<slug>/bible.md` (premise, characters with fixed looks,
   season outline, what each published part revealed).
2. For each slot, look at its previous episode `<prev>` = `last_ep` (`gh issue list -R Mehrdadeshghi/YT --label review --state all` and
   `uploads/youtube_ome.json` if `gh` works; also `git log -- requests/series/<prev>.txt scripts/comic/ep<prev>`):
   - in `uploads/youtube_ome.json` or has a `Review #<prev>` issue → fine, write this slot's next part — UNLESS this series already has
     2 or more open `Review #…` issues (parts rendered ahead, owner 17.12.: "bis Ende der Woche vorbereiten"): then skip it today;
   - request pushed less than 10 h ago, no issue yet → still rendering: skip this slot today;
   - request older than 10 h, no issue, no ledger entry → the render failed: re-add `requests/series/<prev>.txt` (see step 5) instead of a
     new part. If it already failed twice (two re-adds in git log), simplify that part (3 shots, one `still`) before re-adding; never skip
     a part, the story must stay in order.
3. A slot with `current: null`, or whose finale is already in `uploads/youtube_ome.json` (not just written): start a NEW series there (see "New series"), genre different from
   the two other running series and from the last ended one.
4. Per part: write `series/<slug>/<ep>.json` (format below; `ep` = `next_ep`, then `next_ep + 1`), run
   `python3 scripts/series_ep.py series/<slug>/<ep>.json` and fix every error. Update the bible (one line: reveal + cliffhanger) and the slot.
5. Commit 1: everything except the request files (plus the deletion of any request file you re-trigger). Commit 2: ALL request files of
   today together (`echo <ep> > requests/series/<ep>.txt` for each new or re-triggered part). Push both at once: one push = one
   `series-episode.yml` run that draws + animates all of today's parts on Kaggle in one go (~2–3 h), renders them, opens the Review issues,
   and `auto-approve.yml` posts them at 17:30 / 20:30 / 23:00 German time. Never push request files in separate pushes (GitHub would drop
   the middle run). Commit messages end with `Co-Authored-By: Claude <noreply@anthropic.com>`.

Episode numbers for the series autopilot start at **500** (the owner's Wiki Roulette work uses lower numbers) and are always 3 digits.

## Story rules (owner feedback, must follow)
- Original fiction only. No real people, no existing characters, films, games or brands. English, the dubs come from `de`/`es`/`fr`.
- Genres rotate per series: mystery, horror, love story, adventure, sci-fi, thriller, comedy-mystery. Never two series in a row in the same genre.
- A series has 5 parts (finale = part 5). Each part: answer the last cliffhanger in the first ~2 s, deliver ONE real reveal + ONE escalation
  (narrow the hero's options), end on a NEW question. Never a filler part. Short lines, first person, ≤ 25 s, ≈ 4 beats, ≤ 75 words.
- Part 1: frame-1 hook (impossible situation in one sentence), e.g. "I got a text from my own number. Sent tomorrow."
- NO yes/no end card. End on the cliffhanger; the comic engine shows "PART n+1" by itself. `q` = the cliffhanger as a question for the comments.
- Characters must move (the owner hates slideshows): every shot except at most one `still` gets a `move` with a clear physical action
  (walks, runs toward camera, grabs, turns a page, door opens, rain, flicker). Keep faces medium-close, max 2 people per shot.
  Wan 2.2 at 480p morphs faces when heads turn or new people appear: no head turning away, no new faces appearing mid-shot.
- Fixed character looks: describe each character ONCE in `chars` (age, hair, clothes, one signature item like red headphones) and use
  `{name}` in every `draw` prompt — that is the only way the pictures stay consistent.
- Music: never Rafael Krux (Content ID). Pick by genre from: horror/thriller `File:Ludwig van Beethoven - sonata no. 14 in c sharp minor 'moonlight', op. 27 no. 2 - i. adagio sostenuto.ogg`,
  mystery `File:Satie - Gnossienne 1.ogg`, love `File:Gymnopedie No. 1..ogg` or `File:Chopin - Nocturne-op-55-no-1.ogg`,
  adventure/sci-fi `File:Antonin Dvorak - symphony no. 9 in e minor 'from the new world', op. 95 - ii. largo.ogg`, comedy `File:Kevin MacLeod - Scheming Weasel (faster).wav`.
  Credit in `music_credit` (composer, piece, performer if known, licence as on Commons: these recordings are public domain / Kevin MacLeod CC BY 4.0).
- Titles: hook sentence + emoji + "(Part n)"; ≤ 70 characters. `pin` = the question + "Part n+1 tomorrow." Tags `#shorts #story #animation #<genre>`.

## New series
Create `series/<slug>/bible.md`: title (2–3 words, caps like SENT TOMORROW / LAST STOP), genre, premise in 3 sentences, the hero and 1–2 other
characters with fixed looks, the season rule (the one weird law of this world), and a 5-part outline (each part's reveal + cliffhanger; the finale
resolves the main question and leaves one small hook). Then write part 1 and fill that slot in `series/state.json`.

## Spec format `series/<slug>/<ep>.json`
```json
{"ep": 500, "series": "LAST STOP", "slug": "last-stop", "part": 1, "parts": 5, "genre": "horror",
 "voice": "Fenrir", "voice_style": "scared teenage boy telling it fast, close to the mic, tense and real", "wpm": 110,
 "music": "File:Satie - Gnossienne 1.ogg", "music_from": 0, "music_credit": "Erik Satie, Gnossienne No. 1 (public domain recording)",
 "style": "2D hand-drawn anime style, cinematic lighting, muted colours, soft film grain",
 "chars": {"leo": "a 16-year-old boy with curly dark hair, red headphones and a green hoodie"},
 "title": "…", "alt": "…", "title_de": "…", "title_es": "…", "title_fr": "…", "desc": "…", "q": "…?", "pin": "…", "tags": "#shorts #story #animation #horror",
 "open": {"text": "spoken hook", "cap": "caption with *starred* key words", "de": "…", "es": "…", "fr": "…", "style": "how to say it"},
 "scenes": [{"beat": "grab", "text": "…", "cap": "…", "de": "…", "es": "…", "fr": "…"}],
 "events": {"name": [segment_index, "spoken word"]},
 "until": "event name (hook title stays until this word)", "end": "event+0.9 (when PART n+1 appears)",
 "shots": [{"name": "wake", "from": 0, "to": "event-0.2", "draw": "{leo} asleep on an empty night subway seat, …", "move": "{leo} wakes up with a start and looks at the window, fluorescent light flickers, camera still",
            "zoom": [1.0, 1.15], "focus": [[0.5, 0.45], [0.5, 0.42]], "fx": {"flicker": true}}],
 "cues": [["event", 0, "hit", 0.8]]}
```
- Segment index 0 = `open`, 1.. = scenes. Event words must be spoken words (lowercase) of that segment, never number words (Whisper writes digits). Shot times: `0`, `end`, or `event±seconds`.
- Shots cover the whole video in order (each `to` is the next `from`). 3–4 shots (Kaggle free GPU time is about 30 h a week for all 3 series). `fx` options of the comic engine (scripts/comic/series.js):
  `flicker`, `heartbeat`, `sting` (event), `glitch` (event), `knock` (event or list), `rain` [x0,y0,x1,y1], `glow` [x,y,r,"#hex"],
  `note` {at, lines[]}, `sign` {at, txt, sub, y, style:"ticket", foot}, `msg` {at, txt, from}, `call` {at, name}.
- Pictures (SDXL, 77-token limit): put the story-critical object FIRST and keep `draw` short: "an instant photo held in {mia}'s hands, …",
  "a front door standing wide open, …". The free model drops details at the end of long prompts (#500: no photo in her hands, the "wide open"
  door came out closed). One subject, one action per shot.
- Length: `wpm` defaults to 150 (the take is sped up to it); #500 at 110 ran 30 s. Aim at ≤ 60 words.
- Cue sounds: hit, whoosh, thump, glitch, riser, paper, ding, crack, boom, stamp.

## What is automatic after the push
`series-episode.yml` → Kaggle (start frames + 2.5 s clips) → commit → `offline-render.yml` (Gemini voice, comic engine, dubs) → issue
"Review #<ep>" (label auto) → `auto-approve.yml` (14:00 UTC) schedules up to 3 a day for 17:30 / 20:30 / 23:00 German time on One More Episode (`"channel": "ome"`; repo variable OME_SLOTS overrides the times).
The owner can stop a part by commenting "nein" on its issue.
