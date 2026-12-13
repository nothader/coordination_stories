---
name: make-documentary
description: Make a finished narrated documentary video (maps, diagrams, annotations, score) from a three-field brief - a title, a target length and a style - using the studio/ pipeline in this repo. Use whenever the user sends a video title/topic with a duration and/or style, asks for a new documentary, or just says "new video" (then pick the topic yourself from outlier research and deliver a 25-40 min film).
---

# Make a documentary from a brief

The user sends only: **title** (or topic), **duration** (minutes), **style** (`fern`, `truecrime`,
`history`, `explainer`, or a description you map to the closest preset). Everything else is your job,
start to finish, without asking more questions unless the topic itself is ambiguous.
Everything runs in the cloud session. Never render on the user's computer.

## "new video" (no brief at all)
When the user only says **"new video"** (or similar, with no topic), do the whole thing without asking:
1. `python3 studio/make.py research` - outliers across the channels in `studio/research/channels.json`
   (RECENT = what pulls now, ALL-TIME = proven topics). Skip anything under "Already made".
2. Pick ONE topic. Prefer, in order: a recent real event (last ~12 months) in a genre that is
   outlier-proven (heists, raids, scams, disasters, manhunts, mysteries, crashes); enough public sources
   (Wikipedia article with references, court/agency records); enough free images on Commons
   (`make.py images <slug> search` returns 40+ usable); a story with a clear break, climb and turn.
   Never another channel's title, script or framing - the topic, told our way.
3. Length 25-40 min (default 32; longer only if the story holds it), style `fern`.
4. Run sections 0-8 below to the end: render, package (thumbnails, tags, titles), the film's own
   Downloads page, cleanup, commit and push. Then send ONE message: the topic and why (outlier numbers), the look and structure used,
   the download link, and the thumbnails. Do not stop for confirmation in between.

## 0. Set up
```
python3 studio/make.py styles
python3 studio/make.py new "<Title>" --minutes <N> --style <style> --subtitle "<place, date>"
```
This creates `studio/projects/<slug>/` with `brief.json`, `narration.md` (template + word target),
`beats.json`. Fill `brief.json`: `description` (one line for YouTube), `sources` (list), `credits`.

### Every film looks and reads differently (same foundation)
`new` picks a **look** (`studio/looks/*.json`: palette, map colours, fonts, background pattern, chapter-card
variant, photo grade, grain, music key and tempo, voice) and a **script structure** (`studio/structures/*.json`:
cold-open recipe, chapter naming, signature device, motif, narration voice, ending), rotating away from
the last 3 films, and a voice not used recently. `--look`, `--structure`, `--voice` force one when the topic
clearly suits it (archive for old history, signal for hacks/money trails, arctic for disasters at sea or
in the mountains, dossier for scams/cults/courts, two_threads for chases, countdown for time-critical
events, investigation for mysteries). The structure's notes are at the top of `narration.md`; the skeleton
chapters follow it. Fixed in every film, whatever the look and structure: the beat sheet (before, break in
the first 30 s, climbing stakes, turn at 70-85 %, land on the peak), facts and sources, free-licence images.
Also vary inside the film, never copy the last film's patterns: a different kind of hook (question, number,
quote, sound, image), different sentence rhythm, and a different mix of graphics (lean on the structure's
device: clocks for countdown, network/people cards for dossier, split maps for two_threads).

## 1. Research (facts first)
- Read the primary sources (Wikipedia + its references, official reports, court records). Note dates,
  numbers, names, quotes with who said them. Cross-check every number you will put on screen.
- No defamation: state findings as findings ("a court ruled..."), not opinion.
- If the user gave no topic, run `make.py research` (see "new video" above); by hand: views / channel median, `yt-dlp --flat-playlist
  --print "%(view_count)s|%(title)s|%(id)s"`) and pick a story that fits the style.

## 2. Beats before script (retention)
Write the 6 lines in `beats.json` first, one line each: `ending` (decide it first), `before` (who they
were: open on the opposite of the ending), `break` (interrupt the normal; in the first ~30 s), `climb`
(each beat costs more than the last), `turn` (the idea that reframes everything, ~70-85% in), `land`
(end on the peak; no outro). A beat you can't fill is where people scroll: fix the story, not the check.

## 3. Script (`narration.md`)
- Words = minutes x style `film_wpm` x 0.9 (make.py prints the target). `make.py status <slug>` checks it.
- `## COLD OPEN` first, then the chapters the structure names (e.g. `## CHAPTER ONE: TITLE`, `## FILE 01: NAME`,
  `## T-MINUS DAYS`), then the last section (`## EPILOGUE`, `## CASE STATUS`, ...). Follow the structure's
  cold-open recipe, device, motif and ending; write in its narration voice.
- Under each heading: `<!-- mood=calm|hope|sad|tension|dread stakes=1-10 -->`; stakes rise until the turn.
- Above beat paragraphs: `<!-- beat=break -->`, `before`, `turn`, `land`.
- One paragraph = one narration clip: 1-3 short spoken sentences. "Quoted lines" become quote cards;
  big numbers become counting stat cards; short punchy sentences become red on-photo labels.
- Fact-check the finished script against the sources once more.
- In `scenes.py`, chapter cards take their design from the look (rule, number, timecode, stamp); don't
  hard-code colours: use the named colours (red, amber, cyan, white, dim), which the look remaps.

## 4. Images (free licences only)
```
python3 studio/make.py images <slug> search --cat "<Commons category>" --group <chapter-word>
python3 studio/make.py images <slug> search --query "<terms>" --group <chapter-word>
python3 studio/make.py images <slug> list
python3 studio/make.py images <slug> fetch --ids 3,5,9   # originals capped at 3840 px
```
`--group` = a word from the chapter title it belongs to (autoplan matches groups to chapters).
Only CC0/PD/CC BY/CC BY-SA are kept. If downloads fail with 429, first try
`make.py images <slug> fetch --cdn --ids ...` (same Commons file through the i0.wp.com image CDN). If that fails too (Wikimedia throttles cloud IPs) and the
user's computer is attached: write `make.py images <slug> urls --ids ...` to a file there, run
`studio/tools/relay_fetch.py` there (stdlib only), then `make.py images <slug> import-zip <url>` here and
delete the relay folder there. The relay host deletes the zip after 1 hour. Otherwise use what downloaded;
the engine falls back to images from the same group.

## 5. Scenes
- `make.py check <slug>` voices the script and runs the beat check on the automatic plan.
- `make.py plan <slug>` writes the automatic plan to `scenes.py`; hand-tune it: add `map` scenes
  (places, routes, markers), diagrams (`timeline`, `bars`, `people`, `cheese`, `stat`, `quote`,
  `clock`), annotations on key photos (`ann=[dict(type='circle'|'arrow'|'box'|'label', ...)]`).
  See `studio/projects/costa-concordia/scenes.py` for every scene type in use.
  Time cues: seconds, `'pN'` (paragraph N starts), `'@word'`, `'f0.5'`, `'end-2'`, with `+/-` offsets.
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

In `brief.json` add `thumbnails` (2 specs, see `studio/tools/thumbnail.py`), `tags` (25-30, most specific first:
subject, people, place, then the genre; never another channel's name), `title_options` (5, outlier-style:
a person + a stake, a number, a quoted line, a "how one X" hook) and `hashtags` (3). Pick thumbnail frames from the
render itself (contact sheet with ffmpeg fast seeks): one strong subject, 2-3 huge words with one on a red block,
a red ring on the detail that matters, a small mono chip with a date or number. Crop away on-screen labels and
photo credits. Facts in the words must be true to the film. Then `make.py package <slug>` writes
`output/thumbnail_A.jpg`, `thumbnail_B.jpg` (1280x720, < 2 MB) and `output/tags.txt`. Look at both thumbnails
before sending; send them to the user with SendUserFile. `publish` puts tags.txt on the Downloads page.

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
The page fetches 8 parts at a time, checks each part's size, joins them, then shows a "Save to device" button (the save must come from a fresh click). Hashes are checked at upload time by attach_urls.py, not in the browser.

## 8. Clean up (always, after the video is delivered)
`python3 studio/make.py cleanup <slug>` deletes the downloaded images and build cache; also delete the
local `projects/<slug>/download_page/videos/<slug>/part*.zip`, relay copies on the user's computer and scratch downloads.
