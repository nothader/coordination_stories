# Studio: brief-to-documentary pipeline

Send a **title**, a **length** and a **style**; get back a narrated 1080p documentary in the
investigative-explainer mould: Ken Burns photos, red annotations, animated maps and diagrams, stat and
quote cards, a procedural score with sound design, subtitles, chapters and a ready YouTube description.

```
python3 studio/make.py new "The Boston Molasses Flood" --minutes 12 --style history
python3 studio/make.py images <slug> search --query "Boston molasses disaster 1919" --group flood
python3 studio/make.py images <slug> fetch --ids 0,2,8
python3 studio/make.py check   <slug>     # voice + retention beat check
python3 studio/make.py stills  <slug>     # visual QA
python3 studio/make.py render  <slug>     # -> projects/<slug>/output/<slug>.mp4
python3 studio/make.py publish <slug>     # split into checksummed parts for the Downloads page
python3 studio/make.py cleanup <slug>     # delete images + build cache after delivery
```
In a Claude Code session the `make-documentary` skill (`.claude/skills/make-documentary/SKILL.md`)
runs all of it, including research, beats and the script.

## Layout
| Path | What |
|---|---|
| `make.py` | the one command: new, status, images, plan, check, stills, preview, render, cleanup, styles |
| `engine/` | renderer: `tts.py` (edge-tts + word timings), `autoplan.py` (script -> scenes), `build.py` (timing, frames, mix, encode), `visuals.py`, `diagrams.py`, `gfx.py`, `audio.py`, `beats.py` (retention check), `project.py` |
| `styles/` | presets: `fern`, `truecrime`, `history`, `explainer` (palette, grain, photo grade, voice, pace, mix). Any key can be overridden per project in `brief.json` -> `style_overrides` |
| `tools/commons.py` | Wikimedia Commons search / fetch (free licences only), relay upload + import |
| `tools/relay_fetch.py` | stdlib-only downloader for a machine Wikimedia doesn't throttle |
| `tools/split.py`, `downloads_site/` | delivery: the video is cut into byte-exact 31 MiB parts with SHA-256 checksums and served from a private artifact page; its button fetches the parts in parallel and joins them, then "Save to device" saves the original MP4 (no re-encode, no missing bytes) |
| `shared/land.json` | Natural Earth land for maps (a project can ship its own detailed `assets/land.json`) |
| `projects/<slug>/` | `brief.json`, `narration.md`, `beats.json`, optional `scenes.py`, `assets/`, `build/`, `output/` |

## The script format (`narration.md`)
```
## CHAPTER TWO: THE WAVE
<!-- mood=dread stakes=6 -->

<!-- beat=turn -->
A court later ruled that the tank had simply been built too weak.
```
One paragraph = one narration clip. Headings make chapter cards; `"quotes"` become typewriter quote
cards; big numbers become counting stat cards; short sentences become on-photo labels.
Without a `scenes.py`, `autoplan.py` builds the edit; `make.py plan <slug>` writes it out for hand-tuning
(maps, diagrams, annotations). `projects/costa-concordia/scenes.py` shows every scene type.

## Retention check
Runs before every render on the actual timed cut: BREAK in the first ~30 s, stakes rise chapter by chapter
(CLIMB), TURN late (>= 70%), LAND within 6 s of the last line. Failing checks stop the render.

## Images
Wikimedia throttles shared cloud IPs. When it does, search and fetch run on the user's attached computer
with `tools/commons.py`, which uploads one zip to a 1-hour temporary host (`relay-upload`); the cloud
session imports it (`import-zip`) and the relay copy is deleted. All rendering stays in the cloud.
