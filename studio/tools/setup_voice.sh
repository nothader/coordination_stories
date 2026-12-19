#!/usr/bin/env bash
# Voice environment for tts_engine "clone" (engine/tts_clone.py): Chatterbox (CPU), Whisper, rubberband via ffmpeg.
# Separate venv because Chatterbox pins its own torch. About 3 GB with models; run once per cloud session.
set -e
V=${VOICE_ENV:-/root/.cache/studio_voice}
[ -x "$V/bin/python" ] || python3 -m venv "$V"
"$V/bin/pip" install -q torch torchaudio --index-url https://download.pytorch.org/whl/cpu
"$V/bin/pip" install -q chatterbox-tts faster-whisper num2words
"$V/bin/python" - <<'PY'
from chatterbox.tts import ChatterboxTTS; from faster_whisper import WhisperModel
ChatterboxTTS.from_pretrained(device='cpu'); WhisperModel('small.en', device='cpu', compute_type='int8'); print('voice environment ready')
PY
