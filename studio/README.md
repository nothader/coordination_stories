# Studio: true-crime documentary pipeline

Send a **case** and a **length**; get back a narrated 1080p true-crime documentary: Ken Burns photos with
annotations, court documents with redactions and highlights, evidence boards, cell-site maps, crime-scene
floor plans, animated maps and timelines, a procedural score with sound design, subtitles, chapters and a
ready YouTube description, delivered on its own download page.

```
python3 studio/make.py research                  # what is winning now -> research/trends_<date>.md
python3 studio/make.py new "The Vanishing of <Name>" --subtitle "<town, state · date>"   # 31 min default (28-34)
python3 studio/make.py images <slug> search --query "<place> courthouse" --group trial
python3 studio/make.py images <slug> fetch --cdn --ids 0,2,8
python3 studio/make.py check   <slug>     # voice + retention beat check
python3 studio/make.py stills  <slug>     # visual QA
python3 studio/make.py render  <slug>     # -> projects/<slug>/output/<slug>.mp4
python3 studio/make.py package <slug>     # thumbnails + tags
python3 studio/make.py publish <slug>     # split into checksummed parts for the Downloads page
python3 studio/make.py clips <slug> search --query "rain night street" --group night   # free b-roll
python3 studio/make.py clips <slug> fetch --ids 4@300+12    # only those 12 s, cut straight from the URL
python3 studio/make.py cleanup <slug>     # delete images, clips + build cache after delivery
```
In a Claude Code session the `make-documentary` skill (`.claude/skills/make-documentary/SKILL.md`)
runs all of it, including research, beats, the script and the true-crime rules (legal status, victims, sources).

## Layout
| Path | What |
|---|---|
| `make.py` | the one command: research, new, status, images, clips, plan, check, stills, preview, render, package, publish, cleanup, styles |
| `engine/` | renderer: `tts.py` (edge-tts + word timings), `autoplan.py` (script -> scenes), `build.py` (timing, frames, mix, encode), `visuals.py` (photo, cards, map), `diagrams.py` (network, timeline, bars, people), `evidence.py` (board, circles), `crime.py` (phone, document, floorplan), `kit.py`, `gfx.py`, `audio.py` (score + sound design), `beats.py` (retention check), `project.py` |
| `styles/` | `truecrime` (the only style) on top of `default.json`. Any key can be overridden per project in `brief.json` -> `style_overrides` |
| `looks/` | per-film visual identity (palette, fonts, background, chapter cards, grade, music key, voice): ember, archive, arctic, cobalt, dossier, signal |
| `structures/` | per-film script shape: trial, cold_case, investigation, two_threads, countdown, dossier, reverse, flash_forward, ordinary |
| `examples/scenes_reference.py` | every scene type with example values |
| `research/channels.json` | true-crime channels scanned by `tools/outliers.py` (type doc = format to beat, news = hot cases) |
| `research/made.json` | films already made (appended by `publish`), so research never repeats a case |
| `research/trends_<date>.md` | outliers (30 days / 3-6 months / all-time), hot cases, title and thumbnail patterns |
| `tools/commons.py` | Wikimedia Commons search / fetch (free licences only; `--cdn` when Wikimedia throttles), relay upload + import |
| `tools/relay_fetch.py` | stdlib-only downloader for a machine Wikimedia doesn't throttle |
| `tools/thumbnail.py` | YouTube thumbnails from a render frame or image |
| `tools/split.py`, `downloads_site/` | delivery: byte-exact 31 MiB parts with SHA-256 checksums served from a private artifact page that joins them and saves the original MP4 |
| `shared/land.json` | Natural Earth land for maps (a project can ship its own detailed `assets/land.json`) |
| `projects/<slug>/` | `brief.json`, `narration.md`, `beats.json`, optional `scenes.py`, `assets/`, `build/`, `output/` |

## The script format (`narration.md`)
```
## CHAPTER THREE: THE PEOPLE'S CASE
<!-- mood=dread stakes=6 -->

<!-- beat=turn -->
The phone had not stayed home. At 21:14 it connected to a tower eleven miles north.
```
One paragraph = one narration clip. Headings make chapter cards; `"quotes"` become typewriter quote
cards; big numbers become counting stat cards; short sentences become on-photo labels.
Without a `scenes.py`, `autoplan.py` builds the edit; `make.py plan <slug>` writes it out for hand-tuning.

`<!-- pause=5 -->` above a paragraph is a dramatic pause before it: a `breath` scene of pure cinematography
(no voice, no on-screen text, 2.39:1 letterbox, slow dissolves between b-roll clips or photos, the score
swells into the silence). Autoplan also puts one after each chapter card and after the `turn` beat; the
style's `"breath"` block sets their lengths and the swell. Footage is credited in CREDITS.txt and the
description, never on screen during a pause.

## Retention check
Runs before every render on the actual timed cut: BREAK in the first ~30 s, stakes rise chapter by chapter
(CLIMB), TURN late (>= 70%), LAND within 6 s of the last line. Failing checks stop the render.
