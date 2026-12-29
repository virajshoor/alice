"""Optional local speech output, caregiver text input and JSONL transcripts."""

import json
from pathlib import Path
import shutil
import subprocess


def detect_voice_tools(which_fn=None):
    """Return the first executable path in each preference list without running it."""
    which = shutil.which if which_fn is None else which_fn

    def first(names):
        for name in names:
            path = which(name)
            if path:
                return path
        return None

    tts = first(("piper", "say", "espeak-ng", "espeak", "spd-say"))
    stt = first(("whisper-cli", "vosk-transcriber", "rec", "arecord"))
    return dict(tts=tts, stt=stt, tts_available=bool(tts), stt_available=bool(stt))


class VoiceIO:
    def __init__(self, enabled=False, which_fn=None, runner=None, timeout=10):
        self.enabled = enabled
        self.which_fn = which_fn
        self.runner = subprocess.run if runner is None else runner
        self.timeout = timeout

    def status(self):
        return dict(detect_voice_tools(self.which_fn), enabled=self.enabled)

    def speak(self, text, dry_run=False):
        tool = None
        spoken = False
        try:
            tool = self.status()["tts"]
            if self.enabled and not dry_run and tool:
                result = self.runner(
                    [tool, text], shell=False, check=False,
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                    timeout=self.timeout,
                )
                spoken = result.returncode == 0
        except Exception:
            # Optional discovery and playback must never interrupt text conversation.
            pass
        return dict(text=text, spoken=spoken, tool=tool, fallback=not spoken)

    def listen_audio(self, audio_path=None, prompt="Viraj> ", input_fn=input, dry_run=False):
        tool = None
        try:
            tool = self.status()["stt"]
            if self.enabled and audio_path and not dry_run and tool:
                # Recorders accept output filenames and could overwrite the input.
                name = Path(tool).name
                if name not in ("rec", "arecord"):
                    flag = "-i" if name == "vosk-transcriber" else "-f"
                    result = self.runner(
                        [tool, flag, str(audio_path)], shell=False, check=False,
                        capture_output=True, text=True, timeout=self.timeout,
                    )
                    if result.returncode == 0 and result.stdout.strip():
                        return dict(text=result.stdout.strip(), source="stt",
                                    tool=tool, fallback=False)
        except Exception:
            # Discovery, transcription and decoding are all optional.
            pass
        return dict(text=self.listen(prompt, input_fn=input_fn), source="text",
                    tool=tool, fallback=True)

    def listen(self, prompt="Viraj> ", input_fn=input):
        try:
            return input_fn(prompt).strip()
        except EOFError:
            return None


_FIELDS = ("hour", "speaker", "line", "reply", "mood", "stage", "topic")


def append_transcript(path, entry):
    """Encode the complete record before issuing a single unbuffered append."""
    record = {key: entry.get(key) for key in _FIELDS}
    data = (json.dumps(record, ensure_ascii=False) + "\n").encode("utf-8")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("ab", buffering=0) as stream:
        if stream.write(data) != len(data):
            raise OSError("Incomplete transcript write")


def load_transcript(path):
    try:
        with Path(path).open(encoding="utf-8") as stream:
            return [json.loads(line) for line in stream if line.strip()]
    except FileNotFoundError:
        return []


def format_transcript(entries):
    turns = []
    for entry in entries:
        details = [f"hour {entry['hour']}"]
        for key in ("mood", "stage", "topic"):
            if entry.get(key) is not None:
                details.append(f"{key}={entry[key]}")
        turns.append(
            f"[{' | '.join(details)}]\n"
            f"{entry['speaker']}> {entry['line']}\nAlice> {entry['reply']}"
        )
    return "\n\n".join(turns)
