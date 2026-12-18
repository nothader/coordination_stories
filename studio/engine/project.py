"""Project + style resolution for the studio engine.

A project is a folder (studio/projects/<slug>/) holding:
  brief.json      title, minutes, style, description, sources (written by `make.py new`)
  narration.md    the script: '## CHAPTER' headings, one paragraph per narration clip,
                  optional '<!-- mood=tension stakes=6 -->' line right under a heading
  beats.json      the 5-beat retention sheet (one line each) + which paragraphs carry them
  scenes.py       optional hand-made scene plan (list S); without it autoplan.py builds one
  assets/         images.json (+ img/), commons_list.json, optional land.json
The engine finds the project through the DOC_PROJECT environment variable (make.py sets it).
"""
import json, os, sys

ENGINE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.dirname(ENGINE)

P = os.environ.get('DOC_PROJECT')
if not P:
    sys.exit('DOC_PROJECT is not set: run the engine through studio/make.py')
P = os.path.abspath(P)
B = os.path.join(P, 'build')
OUT = os.path.join(P, 'output')


def _load(path, default=None):
    return json.load(open(path)) if os.path.exists(path) else (default if default is not None else {})


BRIEF = _load(os.path.join(P, 'brief.json'))
SLUG = BRIEF.get('slug') or os.path.basename(P)


def _merge(a, b):
    out = dict(a)
    for k, v in (b or {}).items():
        out[k] = _merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


STYLE = _load(os.path.join(STUDIO, 'styles', 'default.json'))
_sname = BRIEF.get('style', 'truecrime')
_spath = os.path.join(STUDIO, 'styles', f'{_sname}.json')
if os.path.exists(_spath):
    STYLE = _merge(STYLE, _load(_spath))
STYLE = _merge(STYLE, BRIEF.get('style_overrides'))

BEATSHEET = _load(os.path.join(P, 'beats.json'))


def asset(*parts):
    """Project asset if present, else the shared one (e.g. land.json)."""
    p = os.path.join(P, 'assets', *parts)
    return p if os.path.exists(p) else os.path.join(STUDIO, 'shared', *parts)
