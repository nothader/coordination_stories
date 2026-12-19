#!/usr/bin/env bash
# Voice environment for tts_engine "clone" (engine/tts_clone.py): Chatterbox (CPU), Whisper.
# Separate venv because Chatterbox pins its own torch. About 3 GB with models; run once per cloud session.
#   bash studio/tools/setup_voice.sh [the user's recording.m4a]
# With a recording, also builds the channel narrator reference studio/voices/narrator.wav (gitignored: never
# commit or upload it): a plain 10 s stretch of the original, only high-passed and levelled. Never slow it down
# or denoise it: the clone copies those artefacts as echo. VOICE_SS / VOICE_TO pick the stretch (8.9 - 19.4 s).
set -e
D=$(cd "$(dirname "$0")/.." && pwd)
V=${VOICE_ENV:-/root/.cache/studio_voice}
[ -x "$V/bin/python" ] || python3 -m venv "$V"
"$V/bin/pip" install -q torch torchaudio --index-url https://download.pytorch.org/whl/cpu
"$V/bin/pip" install -q chatterbox-tts faster-whisper num2words
"$V/bin/python" - <<'PY'
from chatterbox.tts import ChatterboxTTS; from faster_whisper import WhisperModel
ChatterboxTTS.from_pretrained(device='cpu'); WhisperModel('small.en', device='cpu', compute_type='int8'); print('voice environment ready')
PY
if [ -n "$1" ]; then
  mkdir -p "$D/voices"
  ffmpeg -v error -y -i "$1" -ss "${VOICE_SS:-8.9}" -to "${VOICE_TO:-19.4}" -af "highpass=f=60,loudnorm=I=-18" \
    -ac 1 -ar 24000 "$D/voices/narrator.wav" && echo "narrator reference: $D/voices/narrator.wav"
fi
