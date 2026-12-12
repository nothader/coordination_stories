---
name: make-documentary
description: Make a finished narrated documentary video (maps, diagrams, annotations, score) from a three-field brief - a title, a target length and a style - using the studio/ pipeline in this repo. Use whenever the user sends a video title/topic with a duration and/or style, or asks for a new documentary.
---

# Make a documentary from a brief

The user sends only: **title** (or topic), **duration** (minutes), **style** (`fern`, `truecrime`,
`history`, `explainer`, or a description you map to the closest preset). Everything else is your job,
start to finish, without asking more questions unless the topic itself is ambiguous.
Everything runs in the cloud session. Never render on the user's computer.

## 0. Set up
```
python3 studio/make.py styles
python3 studio/make.py new "<Title>" --minutes <N> --style <style> --subtitle "<place, date>"
```
This creates `studio/projects/<slug>/` with `brief.json`, `narration.md` (template + word target),
`beats.json`. Fill `brief.json`: `description` (one line for YouTube), `sources` (list), `credits`.

## 1. Research (facts first)
- Read the primary sources (Wikipedia + its references, official reports, court records). Note dates,
  numbers, names, quotes with who said them. Cross-check every number you will put on screen.
- No defamation: state findings as findings ("a court ruled..."), not opinion.
- If the user gave no topic, find a YouTube outlier (views / channel median, `yt-dlp --flat-playlist
  --print "%(view_count)s|%(title)s|%(id)s"`) and pick a story that fits the style.

## 2. Beats before script (retention)
Write the 6 lines in `beats.json` first, one line each: `ending` (decide it first), `before` (who they
were: open on the opposite of the ending), `break` (interrupt the normal; in the first ~30 s), `climb`
(each beat costs more than the last), `turn` (the idea that reframes everything, ~70-85% in), `land`
(end on the peak; no outro). A beat you can't fill is where people scroll: fix the story, not the check.

## 3. Script (`narration.md`)
- Words = minutes x style `film_wpm` x 0.9 (make.py prints the target). `make.py status <slug>` checks it.
- `## COLD OPEN` (the break moment, flash-forward), chapters `## CHAPTER ONE: TITLE`, `## EPILOGUE`.
- Under each heading: `<!-- mood=calm|hope|sad|tension|dread stakes=1-10 -->`; stakes rise until the turn.
- Above beat paragraphs: `<!-- beat=break -->`, `before`, `turn`, `land`.
- One paragraph = one narration clip: 1-3 short spoken sentences. "Quoted lines" become quote cards;
  big numbers become counting stat cards; short punchy sentences become red on-photo labels.
- Fact-check the finished script against the sources once more.

## 4. Images (free licences only)
```
python3 studio/make.py images <slug> search --cat "<Commons category>" --group <chapter-word>
python3 studio/make.py images <slug> search --query "<terms>" --group <chapter-word>
python3 studio/make.py images <slug> list
python3 studio/make.py images <slug> fetch --ids 3,5,9   # originals capped at 3840 px
```
`--group` = a word from the chapter title it belongs to (autoplan matches groups to chapters).
Only CC0/PD/CC BY/CC BY-SA are kept. If downloads fail with 429 (Wikimedia throttles cloud IPs) and the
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

## 7. Deliver through the Downloads page (never send the video in chat)
```
python3 studio/make.py publish <slug>       # -> studio/downloads_site/videos/<slug>/partNNN.zip + manifests
```
`render` already sized the file for this: H.264 when it fits, else HEVC capped to `delivery_max_mib`
(default 990; one Downloads page holds 1 GiB of assets in total). Parts are byte-exact 31 MiB slices,
each in a stored (uncompressed) zip, with SHA-256 per part and for the whole file; nothing is re-encoded.
The Downloads page is ONE private artifact, "Documentary downloads" (find its slug with `list_artifacts`,
query "Documentary downloads"; create it once from `studio/downloads_site/index.html` with
`publish_files`, then `declare_capabilities` `{downloads: {}, assets: {}}`).
1. Check room: `list_assets` usage. If the new film does not fit, ask the user which old film to remove,
   then `delete_asset` its parts and drop it from `manifest.json`.
2. Publish the film's text files (`videos/<slug>/*.txt`) with `publish_files`.
3. `upload_asset` the parts, two per call (64 MiB a call), names `<slug>-partNNN.zip`.
4. `python3 studio/tools/attach_urls.py studio/downloads_site/videos/<slug>/manifest.json
   partNNN.zip=/_blob/<id>@<sha256> ...` with the id and sha256 each upload returned (it refuses a
   mismatch).
5. Publish `videos/<slug>/manifest.json`, then the top-level `manifest.json` LAST, so the page never lists
   a film with missing parts. Send the user the page link.
The page fetches every part, verifies each hash and the whole file, joins them and saves `<slug>.mp4`.

## 8. Clean up (always, after the video is delivered)
`python3 studio/make.py cleanup <slug>` deletes the downloaded images and build cache; also delete the
local `downloads_site/videos/<slug>/part*.zip`, relay copies on the user's computer and scratch downloads.
