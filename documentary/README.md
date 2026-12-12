# Documentary pipeline: investigative explainer style

Turns a researched script into a 20–30 minute narrated documentary: Ken Burns photo moves with
annotations, animated maps and routes, explanatory diagrams, chapter cards, a procedural score and sound design.
First film: **HARMONY: The Night the Costa Concordia Went Down** (a coordination-failure story).

## Workflow

1. **Find an outlier topic.** `yt-dlp --flat-playlist` view counts for documentary channels, ranked by
   views ÷ channel median. Disaster and manhunt stories told minute by minute on a map out-perform.
2. **Write the beat sheet first** (`pipeline/beats.py`): ending, BEFORE, BREAK, CLIMB, TURN, LAND, one line each.
   A beat you can't fill in is where people will scroll.
3. **Write the narration** (`narration.md`), fact-checked against sources.
4. **Narration audio:** `python3 pipeline/tts.py narration.md build/tts` (edge-tts neural voice, word timings).
5. **Footage:** CC / public-domain only (Wikimedia Commons, OSM, Natural Earth). `pipeline/sync_images.py <dir>`
   writes `assets/images.json` with license and author for each image.
6. **Scene plan** (`pipeline/scenes.py`): each scene covers narration paragraphs plus a visual (photo, map, clock, quote,
   stat, people, timeline, scale, compartments, pivot, list, network, parbuckle, cheese, bars). Animations
   are cued to spoken words, e.g. `at='@struck'` fires on the word "struck".
7. **Build:**
   - `python3 pipeline/build.py --check` runs the retention beat check only.
   - `python3 pipeline/build.py --stills` renders three stills per scene for review.
   - `python3 pipeline/build.py --preview 7` renders the first 7 scenes with audio.
   - `python3 pipeline/build.py` renders the full film: `output/harmony.mp4`, `harmony.srt`, `CREDITS.txt`, `retention_report.txt`.

## Retention check (runs before every render)

| Beat | Rule | Automatic check |
|---|---|---|
| BEFORE | Show who they were; decide the ending first, open on its opposite | beat line required |
| BREAK | Interrupt the normal in the first few lines | break paragraph starts at ≤ 30 s |
| CLIMB | Each beat costs more than the one before | chapter `stakes=` must rise until the turn; warns on dips and on plateaus over 150 s |
| TURN | Show the moment it changes; the payoff enters at the turn | turn starts after 70% of runtime |
| LAND | End on the peak, cut the outro | ≤ 6 s after the final line (credits go in the description) |

The render refuses to start if a check fails (override with `--force-beats`).
