---
name: make-documentary
description: Make a finished narrated TRUE-CRIME documentary video (case files, court documents, cell-site maps, crime-scene plans, evidence boards, annotations, score) from a brief - a case or title and a target length - using the studio/ pipeline in this repo. Use whenever the user sends a case/title with a duration, asks for a new documentary, or just says "new video" (then pick the case yourself from true-crime outlier research and deliver a 28-34 min film).
---

# Make a true-crime documentary from a brief

The channel makes **true crime only**: murders, disappearances, manhunts, cold cases, trials, frauds and
scams, cults, con artists, cybercrime. The user sends a **case or title** and a **duration** (minutes);
everything else is your job, start to finish, without asking more questions unless the case is ambiguous.
There is one style, `truecrime`; the look and script structure vary per film. Everything runs in the cloud
session. Never render on the user's computer.

## "new video" (no brief at all)
When the user only says **"new video"** (or similar, with no case), do the whole thing without asking:
1. `python3 studio/make.py research` (about 30 s) reads every channel in `studio/research/channels.json` and
   writes `studio/research/trends_<date>.md`:
   - RECENT (last 30 days), WINNING (30-180 days ago: the last 3-6 months), ALL-TIME outliers (views / the
     channel's own median, long-form only), marked D (documentary channel) or N (news / court network);
   - HOT CASES: names recurring across recent winners. `(MADE)` = we already covered it: skip it, and skip
     everything under "Already made" (`research/made.json`, appended by `publish`);
   - what doc-channel winners share: runtime, title shape and words, thumbnail traits;
   - a contact sheet of winning doc-channel thumbnails in `research/.cache/` (never committed or published).
     LOOK at it before designing ours.
   For a case or an angle that came up, `yt-dlp --flat-playlist "ytsearch20:<case>" --print
   "%(view_count)s|%(duration)s|%(title)s"` shows how crowded it is and what has already been said.
2. Pick ONE case. Prefer, in order: a HOT CASE, or one in a WINNING / RECENT outlier, where the doc channels
   have not covered it to death (news networks covering it is good: demand without a definitive documentary);
   something new in the record in the last ~12 months (an arrest, verdict, sentencing, appeal, exoneration,
   a cold case solved); a clear break, climb and turn; a **public record** to build on (court filings, trial
   coverage, police statements, a Wikipedia article with references); enough free images and b-roll
   (`make.py images` / `make.py clips` searches return 30+ usable). Never another channel's title, script,
   thumbnail or framing: the case, told our way.
3. Length: **28-34 min (default 31)**, the band where doc-channel winners sit. `make.py new` defaults to 31;
   `make.py status` warns outside 28-34. Go outside it only if the user asks.
4. Title and thumbnail follow what the trends file shows is winning now (see 6b), not a fixed formula.
5. Run sections 0-8 below to the end: render, package (thumbnails, tags, titles), the film's own
   Downloads page, cleanup, commit and push. Then send ONE message: the case and why (the outlier numbers and
   hot-case evidence), the look and structure used, the download link, and the thumbnails. Do not stop for
   confirmation in between.

## True-crime rules (every film, no exceptions)
- **Legal status, exactly.** Say "charged", "accused", "convicted", "acquitted", "never charged", "pleaded
  guilty", "the conviction was overturned" as the record stands *today*. An unconvicted person is "accused" /
  "the suspect" and every claim is attributed ("prosecutors allege", "police said", "the defence argued").
  No speculation that names a living person as guilty. Check for appeals and exonerations before writing.
- **Victims first.** Open the victim's life before their death (the `before` beat). No gore, no autopsy or
  crime-scene photos of bodies, no graphic description of injuries; say what happened plainly and move on.
  Never name or show minors who were victims or witnesses unless the family made it public; never name
  sexual-assault survivors.
- **Sources.** Court documents, trial transcripts, police and prosecutor statements, reputable news. Put the
  source on screen for quotes and documents (`attrib=`, `source=`). Reconstructions (routes, phone pings,
  floor plans) are labelled schematic / approximate on screen.
- **Images.** Free licences only (CC0, PD, CC BY, CC BY-SA). Many US federal and some state mugshots and
  agency photos are public domain on Commons; check the licence on each. Otherwise use places, buildings,
  courthouses, maps and the engine's graphics instead of people.
- **Tone.** Measured and fair, no jokes about victims, no "true crime voice" melodrama. The tension comes
  from the facts, the structure and the score.

## 0. Set up
```
python3 studio/make.py styles
python3 studio/make.py new "<Title>" --minutes <N> --subtitle "<town, state · date>"
```
This creates `studio/projects/<slug>/` with `brief.json`, `narration.md` (template + word target),
`beats.json`. Fill `brief.json`: `description` (one line for YouTube), `sources` (list), `credits`.

### Every film looks and reads differently (same foundation)
`new` picks a **look** (`studio/looks/*.json`: palette, map colours, fonts, background, chapter-card variant,
photo grade, grain, music key and tempo, voice) and a **script structure** (`studio/structures/*.json`:
cold-open recipe, chapter naming, signature device, motif, narration voice, ending), rotating away from the
last 3 films. The narrator is always the channel voice: the user's own, cloned (3b). Force one with `--look`, `--structure`, `--voice` when the case
clearly suits it:
- looks: `ember` murders/manhunts, `archive` old and cold cases, `arctic` missing persons / remote places /
  water, `cobalt` forensics and DNA, `dossier` scams, cults, courtrooms, `signal` cybercrime, stalkers, money.
- structures: `trial` (case built as the jury heard it), `cold_case` (decades, then the breakthrough),
  `investigation` (question-led), `two_threads` (detective and suspect, hunter and hunted), `countdown`
  (the last hours), `dossier` (one file per person), `reverse` (start at the verdict), `flash_forward`,
  `ordinary` (the normal day before).
The structure's notes are at the top of `narration.md`; the skeleton chapters follow it. Fixed in every
film: the beat sheet (before, break in the first 30 s, climbing stakes, turn at 70-85 %, land on the peak),
the true-crime rules above, facts and sources, free-licence images. Vary inside the film too: a different
kind of hook (911 call, a document line, a time, a quote), different rhythm, a different mix of graphics.

## 1. Research (facts first)
- Read the primary sources: court filings and opinions, trial coverage, police / prosecutor releases,
  Wikipedia and its references. Note dates, times, places, names, quotes with who said them, and the
  current legal status of everyone named. Cross-check every number and time you will put on screen.
- If the user gave no case, run `make.py research` (see "new video" above).

## 2. Beats before script (retention)
Write the 6 lines in `beats.json` first, one line each: `ending` (decide it first: verdict, still open,
exoneration), `before` (who the victim was, the ordinary life), `break` (the call, the disappearance, the
discovery; in the first ~30 s), `climb` (each beat costs more: suspects, evidence, a lie found), `turn` (the
evidence or fact that reframes everything, ~70-85 % in), `land` (end on the peak; no outro). A beat you
can't fill is where people scroll: fix the story, not the check.

## 3. Script (`narration.md`)
- Words = minutes x `film_wpm` (142) x 0.9 (make.py prints the target). `make.py status <slug>` checks it.
- `## COLD OPEN` first, then the chapters the structure names (`## CHAPTER ONE: TITLE`, `## FILE 01: NAME`,
  `## 1987`), then the last section (`## EPILOGUE`, `## CASE STATUS`, ...). Follow the structure's
  cold-open recipe, device, motif and ending; write in its narration voice.
- Under each heading: `<!-- mood=calm|hope|sad|tension|dread stakes=1-10 -->`; stakes rise until the turn.
- Above beat paragraphs: `<!-- beat=break -->`, `before`, `turn`, `land`.
- Dramatic pauses: `<!-- pause=5 -->` above a paragraph puts 5 s of pure cinematography before it (no voice,
  no labels, letterboxed b-roll, the score swells). Autoplan already adds one after every chapter card and
  after the `turn`; add 2-4 more by hand where a line needs to land (after a reveal, before a verdict, after
  the victim is first named). Never stack two; never pause inside the first 30 s.
- One paragraph = one narration clip: 1-3 short spoken sentences. "Quoted lines" become quote cards;
  big numbers become counting stat cards; short punchy sentences become red on-photo labels.
- Fact-check the finished script against the sources once more, legal status above all.

## 3b. Narrator voice (the user's own, cloned): the channel default
Every film is narrated in the user's cloned voice (the user approved it as "perfect" and made it the
channel default; `styles/truecrime.json` has `tts_engine: "clone"`, so a film never silently falls back to
a stock voice). At the start of every film, before writing: `bash studio/tools/setup_voice.sh` and check
`studio/voices/narrator.wav` exists. If it does not (a new cloud session), ask the user once to attach their
recording, then `bash studio/tools/setup_voice.sh <recording>`; that is the only question a "new video" asks.
The narrator is the user's own voice, cloned with Chatterbox (open source, CPU) by `engine/tts_clone.py`;
`tts.py` uses it automatically ("auto") when both are present, else falls back to flat Edge voices:
- `bash studio/tools/setup_voice.sh [recording]` once per cloud session (venv at /root/.cache/studio_voice, ~3 GB;
  with the recording it also builds the reference below).
- The reference recording at `studio/voices/narrator.wav` (gitignored: the repo is public; never commit it,
  never upload it anywhere). It is a plain 10 s stretch of the user's ORIGINAL recording (pick one with no
  long pause), only high-passed and levelled. If it is missing in a new session, ask the user to attach
  their recording again and rebuild it:
  `ffmpeg -i rec.m4a -ss 8.9 -to 19.4 -af "highpass=f=60,loudnorm=I=-18" -ac 1 -ar 24000 studio/voices/narrator.wav`
  Never slow it down (rubberband) or denoise it (afftdn/anlmdn): the clone copies those artefacts, and the
  user heard the result as echoing and unclear. Same for the output: no time-stretch, no denoise; the pace
  comes from `clone_cfg` (lower = slower; Chatterbox's own advice for fast speakers) and the pauses.
- Tuned settings (scored for clarity with Whisper, likeness with the voice encoder, and pace):
  `clone_exaggeration` 0.5, `clone_cfg` 0.3, `clone_wpm` 142 (narration pace, pauses included).
- Numbers, dates, times and acronyms are spoken as words (`SAY` table and `speakable()` in tts_clone.py:
  "4:13" -> "four thirteen", "911" -> "nine one one"); add new acronyms to `SAY`. Each sentence is checked
  by Whisper and re-voiced when it does not match (below 0.97: a dropped, added or misread word; up to 5
  takes, the clearest kept).
- **Names (every film):** in `brief.json` add `pronounce` (each name the model would get wrong, respelled as
  it sounds: `{"Mamta": "Mumta", "Naresh": "Nuh-raysh", "Bhatt": "Bhutt", "Manassas": "Muh-nassus"}`; check
  how the family and local news say it) and `names` (every proper name in the script). The respelling is
  only what the voice reads; subtitles keep the real spelling, and the checker is told the names so it
  marks a name said wrong as wrong. Non-English names, towns and brands all need it. Slow: about 10 s of compute per second of speech, so run
  `make.py check` (which voices) in the background early; voicing is cached per paragraph.

## 4. Images (free licences only)
Search for the case's own things, not moods: each place named in the record, the car model, the stores, the
tools, the court, a police car of the same force, the landfill. 40-60 usable images per film.
When the Commons API answers 429 (it often does from cloud IPs), its category HTML pages still work:
`python3 studio/tools/commons_cat.py studio/projects/<slug> "Dumpsters_in_the_United_States:group" ... --per=14`
appends free-licence files to the project's list; then `images fetch --cdn --ids ...` as usual.
No identifiable bystanders or children in file photos (pick another or `blur`).
```
python3 studio/make.py images <slug> search --cat "<Commons category>" --group <chapter-word>
python3 studio/make.py images <slug> search --query "<terms>" --group <chapter-word>
python3 studio/make.py images <slug> list
python3 studio/make.py images <slug> fetch --cdn --ids 3,5,9   # originals capped at 3840 px
```
`--group` = a word from the chapter title it belongs to (autoplan matches groups to chapters).
Only CC0/PD/CC BY/CC BY-SA are kept. Fetch only the images the film uses. Wikimedia often returns 429 to
cloud IPs: `--cdn` fetches the same Commons file through an image CDN (falls back to smaller widths). If that
fails too and the user's computer is attached: write `make.py images <slug> urls --ids ...` to a file there,
run `studio/tools/relay_fetch.py` there (stdlib only), then `make.py images <slug> import-zip <url>` here and
delete the relay folder there. Otherwise use what downloaded; the engine falls back to the same group.

## 4b. Footage and b-roll (free licences only)
```
python3 studio/make.py clips <slug> search --query "rain night street" --group <chapter-word>   # Commons video
python3 studio/make.py clips <slug> search --ia --query "police 1970s" --group <chapter-word>    # Internet Archive
python3 studio/make.py clips <slug> search --pexels|--pixabay --query "rain window night"        # stock (API key)
python3 studio/make.py clips <slug> list
python3 studio/make.py clips <slug> fetch --ids 4@300+12,22    # ID@START+LEN cuts only those seconds remotely
python3 studio/make.py clips <slug> add <file-or-url> --lic "Public domain" --artist "FBI" --page <url> \
        --title "..." [--frame 12.5 | --pdf-page 3] [--as image|clip]    # media found during research
```
- Gather 8-15 b-roll clips per film: rain on glass, night streets, headlights, woods, empty roads, a
  courthouse, police lights, a phone screen, water. They feed the pauses. Search drops vertical video.
- Never download a long reel whole: fetch only the seconds you use (`@START+LEN`). Over 180 s without a range,
  fetch cuts the first 60 s.
- Commons/IA: CC0, PD, US government work, CC BY, CC BY-SA only (`add` refuses anything else). Pexels/Pixabay
  need PEXELS_API_KEY / PIXABAY_API_KEY in the environment; their licences are free use.
- Stock and archive b-roll is atmosphere: never imply it shows the real people, places or night of the case.
  Real case footage (police bodycam/press-conference video that is a US government work, court video under
  a free licence) goes in `clip` scenes, credited and named as what it is.
- Found media (a frame of a government video, a page of a public-domain court PDF): `clips add`; annotate it
  like any photo. Blur minors, bystanders, plates and addresses with `blur` (use `keys` to track in a clip).

## 5. Scenes
**Media first.** The film is mostly pictures: photos and footage of the real places, and file photos of the
same kind of thing (the car model, the store, the saw model, a courtroom), chipped `FILE PHOTO · ... (NOT THE
EXHIBIT / NOT THIS COURT)`. The facts go ON the picture as `label` / `text` / `circle` / `arrow` annotations,
and `seq=[(at, img), ...]` changes the picture as the narration names each thing. Cards (`document`, `board`,
`timeline`, `phone`, `people`, `bars`) take `img=` or `clip=` and are drawn over that media, darkened
(`bg_dark`, `bg_blur`). The plain page only where a card reads better alone: the key exhibit (a search log, an
indictment), the evidence summary board, the verdict, one or two lines that must land in silence.
Common sense per scene; count the plain-page scenes at the end (a handful, not dozens).
- `make.py check <slug>` voices the script and runs the beat check on the automatic plan.
- `make.py plan <slug>` writes the automatic plan to `scenes.py`; hand-tune it.
  `studio/examples/scenes_reference.py` has every scene type with example values:
  cards (`clock`, `quote`, `title`, `stat`, chapters), annotated `photo`s, the case on paper (`document`
  with redactions and highlights, `board` with CHARGED / CLEARED stamps, `timeline`), evidence graphics
  (`phone` cell-site pings, `floorplan` with numbered evidence markers, `network` who-told-whom, `circles`
  who-knew, `people`, `bars`), and `map` (markers, places, routes with `car=True` / `walk=True`, search `areas`).
  Footage: `clip` (a free-licence video under narration: `start`, `speed`, `audio=0.3` for its own sound,
  same annotations) and `breath` (the dramatic pause: `shots=[dict(clip=..), dict(img=..)]`, `dur`, `slate`).
  Annotations on photos and clips: `circle`, `arrow`, `box`, `line`, `label`, `text`, `marker` (numbered
  evidence tent) and pixel edits `blur` (privacy; `pixelate=True`), `redact`, `spotlight` (dim all but one
  area), `zoom` (magnified inset with leader lines). Boxes are `(x0, y0, x1, y1)` in 0..1 of the image;
  `keys=[(at, box), ...]` moves a box over time.
  Time cues: seconds, `'pN'` (paragraph N starts), `'@word'`, `'f0.5'`, `'end-2'`, with `+/-` offsets.
  Sounds: `siren`, `phone`, `shutter`, `door`, `footsteps`, `gavel`, `clang`, `type`, `heartbeat`, `tick`, ...;
  ambiences `night`, `city`, `buzz` (interview room), `rain`, `room`, `wind`.
- Use named colours only (red, amber, cyan, green, white, dim): the look remaps them.
- `make.py stills <slug>` and LOOK at `build/stills/*.jpg`: overlapping text, cropped labels, wrong
  map positions. Fix and re-check. `make.py preview <slug> 8` for the first scenes with sound.

## 6. Render and deliver
```
python3 studio/make.py render <slug>        # long: run in the background
```
Outputs in `studio/projects/<slug>/output/`: `<slug>.mp4`, `.srt`, `youtube_description.txt` (chapters
+ credits), `CREDITS.txt`, `script_as_cut.md`, `retention_report.txt`. Check loudness (~-15 LUFS) and
duration, then commit and push the project (text files only; images, build/ and mp4 are gitignored).

## 6b. Package for YouTube (thumbnail, tags, titles) — before cleanup
In `brief.json` add `thumbnails` (1-2 specs, see `studio/tools/thumbnail.py`), `tags` (25-30, most specific
first: case name, people (by legal status), place, year, then "true crime", "murder case", "cold case",
"documentary"; never another channel's name), `title_options` (5, outlier-style: a person + a stake, a
time, a quoted line, "how one detail ..."; never state guilt the record does not) and `hashtags` (3).
Titles: match what the current trends file shows (Dec 2026 doc-channel winners: ~9 words, a full name in
77%, a number in 40%, CAPS on one word in 20%, almost never a question).
Thumbnails: design from the current contact sheet, then make two different ones (A/B). Dec 2026 doc-channel
winners: one or two big clear faces (official or family-released photos, two side by side: `panels`), a
bodycam/interrogation frame with a REC viewfinder (`rec`), a pinned evidence photo (`photos`, with a
`caption` such as "THE SAW · FILE PHOTO" for stand-ins), a big search-history card when searches are evidence
(`searches`, red ring on the damning row), a red arrow or
ring on the one detail, 0-5 words in yellow or cyan with a glow (`text_color`, `glow`) or white with one word
on a red block; mid brightness, not murky. Faces only from free/public-record sources (official portraits,
mugshots that are US government works, photos the family released under a free licence). No victims' faces
unless the family made the image public; no gore. Then `make.py package <slug>` writes
`output/thumbnail_A.jpg` (and `_B`) and `output/tags.txt`. Look at them, then send with SendUserFile.

## 7. Deliver on the film's own Downloads page (never send the video in chat)
```
python3 studio/make.py publish <slug>   # -> studio/projects/<slug>/download_page/ (index.html, manifests, parts)
```
Every film gets its OWN private page, titled "Download: <title>" (a page holds 1 GiB of assets).
`render` already sized the file for it: H.264 when it fits, else HEVC capped to `delivery_max_mib`
(default 990). Parts are byte-exact 31 MiB slices, each in a stored (uncompressed) zip, with SHA-256
per part and for the whole file; nothing is re-encoded.
1. New page: `publish_files` with `index.html` and the film's `videos/<slug>/*.txt`, title
   "Download: <title>", icon `download`; then `declare_capabilities` `{downloads: {}, assets: {}}`.
   Save the page's url and slug in `brief.json` as `download_page`. A re-render of the same film reuses
   that page: `delete_asset` the old parts first.
2. `upload_asset` the parts, two per call (64 MiB a call), names `<slug>-partNNN.zip`.
3. `python3 studio/tools/attach_urls.py studio/projects/<slug>/download_page/videos/<slug>/manifest.json
   partNNN.zip=/_blob/<id>@<sha256> ...` with the id and sha256 each upload returned (it refuses a mismatch).
4. Publish `videos/<slug>/manifest.json`, then the top-level `manifest.json` LAST, so the page never shows
   the film before every part is there. Send the user the page link.

## 8. Clean up (always, after the video is delivered)
`python3 studio/make.py cleanup <slug>` deletes the downloaded images and build cache; also delete the
local `projects/<slug>/download_page/videos/<slug>/part*.zip`, relay copies on the user's computer and scratch
downloads. Delete the master mp4 once the Downloads page works.
