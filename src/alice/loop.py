"""One continuous embodied loop: concurrent senses, body, affect, memory, planning and speech."""
from dataclasses import dataclass, field, asdict
from queue import Queue, Empty
import threading
import time as _time

from .body import Body, DIRECTIONS
from .affect import Affect
from .touch import TouchEvent, TouchSense
from .thinking import ThinkingEngine

# Realistic per-modality scheduling latencies in milliseconds.
LATENCIES_MS = {
    "touch": 20,
    "hearing": 40,
    "speech": 50,
    "vision": 60,
    "interoception": 80,
    "planning": 100,
    "thinking": 120,
}


@dataclass
class BoundEpisode:
    """One lived moment binding sight, sound, touch, place, body, affect and words."""
    time_ms: int
    place: str
    sight: list = field(default_factory=list)
    sound: dict = field(default_factory=dict)
    touch: dict = field(default_factory=dict)
    body: dict = field(default_factory=dict)
    affect: dict = field(default_factory=dict)
    words: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


class MultimodalMemory:
    """Binds all senses into unified episodes and recalls across any modality."""

    def __init__(self, store: list | None = None):
        self.episodes: list[dict] = store if store is not None else []

    def bind(
        self,
        *,
        time_ms: int,
        place: str,
        sight=None,
        sound=None,
        touch=None,
        body=None,
        affect=None,
        words: str = "",
    ) -> dict:
        touch_dict = touch.to_dict() if hasattr(touch, "to_dict") else (dict(touch) if touch else {})
        ep = BoundEpisode(
            time_ms=int(time_ms),
            place=str(place),
            sight=sorted(set(sight or [])),
            sound=dict(sound or {}),
            touch=touch_dict,
            body=dict(body or {}),
            affect=dict(affect or {}),
            words=str(words or ""),
        ).to_dict()
        self.episodes.append(ep)
        if len(self.episodes) > 256:
            del self.episodes[:-256]
        return ep

    def _matches(self, ep: dict, cue: str, modality: str | None = None) -> bool:
        needle = cue.casefold().strip()
        if not needle:
            return False
        checks = {
            "sight": lambda: any(needle in str(s).casefold() for s in ep.get("sight", [])),
            "sound": lambda: any(
                needle in str(v).casefold()
                for k, v in ep.get("sound", {}).items()
                if k in ("speaker", "voice", "source", "kind", "ambient")
            ),
            "touch": lambda: any(
                needle in str(v).casefold()
                for k, v in ep.get("touch", {}).items()
                if k in ("source", "texture", "holding", "held_by", "kind")
            ),
            "place": lambda: needle in str(ep.get("place", "")).casefold(),
            "words": lambda: needle in str(ep.get("words", "")).casefold(),
            "body": lambda: any(
                needle in str(v).casefold()
                for k, v in ep.get("body", {}).items()
                if k in ("holding", "held_by")
            ),
        }
        if modality:
            fn = checks.get(modality)
            return bool(fn and fn())
        return any(fn() for fn in checks.values())

    def recall(self, cue: str, modality: str | None = None) -> list[dict]:
        """Recall bound episodes matching a cue in any (or a specific) sense."""
        return [ep for ep in reversed(self.episodes) if self._matches(ep, cue, modality)]

    def picture_from_sound(self, sound_cue: str) -> dict | None:
        """Hear a sound (e.g. 'river') and recall what it looks and feels like."""
        hits = self.recall(sound_cue, modality="sound")
        if not hits:
            return None
        top = hits[0]
        return {
            "cue": sound_cue,
            "place": top["place"],
            "sight": list(top["sight"]),
            "touch": top["touch"].get("texture", ""),
            "words": top["words"],
        }

    def name_from_sight(self, visual_cue: str) -> dict | None:
        """See an object or person (e.g. 'cup') and recall its name, words and feel."""
        hits = self.recall(visual_cue, modality="sight")
        if not hits:
            return None
        top = hits[0]
        return {
            "name": visual_cue,
            "place": top["place"],
            "words": top["words"],
            "texture": top["touch"].get("texture", ""),
            "sound": top["sound"].get("source") or top["sound"].get("speaker") or "",
        }

    def recall_from_touch(self, touch_cue: str) -> dict | None:
        """Feel a texture or object and recall the full bound scene."""
        hits = self.recall(touch_cue, modality="touch")
        if not hits:
            return None
        top = hits[0]
        return {
            "cue": touch_cue,
            "place": top["place"],
            "sight": list(top["sight"]),
            "words": top["words"],
            "temperature": top["touch"].get("temperature"),
        }


class EmbodimentLoop:
    """One continuous non-blocking loop unifying senses, body, affect, memory, planning and speech."""

    def __init__(
        self,
        world,
        body: Body | None = None,
        affect: Affect | None = None,
        mind=None,
        vision=None,
        hearing=None,
        touch: TouchSense | None = None,
        latencies_ms: dict | None = None,
    ):
        self.world = world
        self.body = body if body is not None else Body()
        self.affect = affect if affect is not None else (mind.affect if mind is not None else Affect())
        self.mind = mind
        self.vision = vision
        self.hearing = hearing
        self.touch = touch if touch is not None else TouchSense()
        self.memory = MultimodalMemory(mind.bindings if mind is not None else None)
        self.latencies = dict(LATENCIES_MS)
        if latencies_ms:
            self.latencies.update(latencies_ms)

        self.now_ms = 0
        self._next_due = {k: 0 for k in self.latencies}
        self._lock = threading.Lock()
        self._touch_inbox: Queue = Queue()
        self._sound_inbox: Queue = Queue()

        # Live shared state across modalities
        self.gaze_angle = float(self.body.facing * 90)
        self.attention = {"source": "calm", "modality": "none", "bearing_deg": 0.0, "priority": 0.0}
        self.last_sight: list[str] = []
        self.last_sound: dict = {}
        self.last_touch: TouchEvent | None = None
        self.current_plan: str = "look around"
        self.thinker = ThinkingEngine()
        self.last_text_thought: dict = {}
        self.last_visual_thought: dict = {}

        # Streaming speech state
        self._speech_chunks: list[str] = []
        self.spoken_chunks: list[tuple[int, str]] = []
        self.pending_speech: str = ""
        self.interrupted: bool = False
        self.touch_reactions: list[dict] = []
        self.trace: list[dict] = []

        # Optional background live thread
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None

    @property
    def is_speaking(self) -> bool:
        return bool(self._speech_chunks)

    def start_speaking(self, text: str) -> None:
        """Queue an utterance to be spoken live chunk-by-chunk while sensing continues."""
        coloured = self.affect.colour_speech(text, self.body)
        words = coloured.split()
        # Group into natural 2-3 word bursts so senses can interleave mid-sentence.
        chunks = [" ".join(words[i:i + 3]) for i in range(0, len(words), 3)]
        with self._lock:
            self._speech_chunks = chunks
            self.pending_speech = ""
            self.interrupted = False

    def spoken_text(self) -> str:
        with self._lock:
            return " ".join(chunk for _, chunk in self.spoken_chunks)

    def inject_touch(self, event: TouchEvent) -> None:
        """Deliver a tactile event at any moment, even mid-sentence."""
        self._touch_inbox.put(event)

    def inject_sound(self, payload) -> None:
        """Deliver a sound (dict or stereo samples) at any moment, even during vision or speech."""
        self._sound_inbox.put(payload)

    def _run_touch(self) -> None:
        processed = False
        while True:
            try:
                ev = self._touch_inbox.get_nowait()
            except Empty:
                break
            processed = True
            ev.time_ms = self.now_ms
            self.touch._record(ev)
            self.last_touch = ev
            self.body.apply_touch(ev)
            # Affective appraisal without designed suffering
            if ev.kind == "held":
                self.affect.appraise(0.35, 0.3)
            elif ev.kind == "bump" or ev.damage_signal > 0:
                self.affect.appraise(-0.2, 0.45)
            else:
                self.affect.appraise(0.12 if ev.temperature >= 0.45 else -0.05, 0.25)

            mid_sentence = bool(self._speech_chunks)
            reaction = {
                "time_ms": self.now_ms,
                "source": ev.source,
                "kind": ev.kind,
                "mid_sentence": mid_sentence,
                "summary": ev.summary(),
            }
            self.touch_reactions.append(reaction)
            self.attention = {
                "source": ev.source,
                "modality": "touch",
                "bearing_deg": 0.0,
                "priority": 0.9 if ev.kind == "bump" else 0.75,
            }
            # React naturally mid-sentence without blocking speech!
            if mid_sentence:
                if ev.kind == "bump" or ev.damage_signal >= 0.25:
                    self._speech_chunks.insert(0, f"Oh, careful near {ev.source} —")
                elif ev.kind == "held":
                    self._speech_chunks.insert(0, f"Warm hand, {ev.held_by or ev.source} —")
                else:
                    self._speech_chunks.insert(0, f"I felt that, {ev.source} —")
            self.trace.append({"time_ms": self.now_ms, "modality": "touch", "event": ev.summary(), "mid_sentence": mid_sentence})
            self._bind_now(words=self.spoken_chunks[-1][1] if self.spoken_chunks else "")

        if not processed and self.last_touch is None:
            ev = self.touch.feel_place(self.world, (self.body.x, self.body.y), time_ms=self.now_ms)
            self.last_touch = ev

    def _run_hearing(self) -> None:
        while True:
            try:
                payload = self._sound_inbox.get_nowait()
            except Empty:
                break
            place = self.world.place((self.body.x, self.body.y))
            if isinstance(payload, dict):
                info = dict(payload)
                kind = info.get("kind", "speech" if info.get("speaker") else "noise")
                bearing = float(info.get("bearing_deg", 0.0))
                startle = bool(info.get("startle", False))
                source = info.get("speaker") or info.get("source") or kind
                redirect = bool(info.get("redirect_attention", kind == "speech" or startle or abs(bearing) >= 10.0))
                info.setdefault("kind", kind)
                info.setdefault("source", source)
                info.setdefault("bearing_deg", bearing)
                info.setdefault("startle", startle)
                info.setdefault("redirect_attention", redirect)
            elif self.hearing is not None:
                utterance = " ".join(self._speech_chunks)
                info = self.hearing.listen(
                    payload,
                    speaking=bool(self._speech_chunks),
                    utterance=utterance,
                    place=place,
                    now_ms=self.now_ms,
                )
                voice = info.get("voice")
                source = voice if (voice and voice != "unknown") else (info.get("speaker") or info.get("source") or info.get("kind", "sound"))
                info.setdefault("source", source)
                if voice and voice != "unknown":
                    info.setdefault("speaker", voice)
            else:
                info = {"kind": "noise", "source": "sound", "bearing_deg": 0.0, "startle": False, "redirect_attention": False}

            self.last_sound = info
            if info.get("startle"):
                self.affect.appraise(-0.1, 0.6)
            if info.get("redirect_attention"):
                bearing = float(info.get("bearing_deg", 0.0))
                self.gaze_angle = (self.gaze_angle + bearing) % 360.0
                self.attention = {
                    "source": info.get("source", "sound"),
                    "modality": "hearing",
                    "bearing_deg": bearing,
                    "priority": 0.85 if info.get("kind") == "speech" or info.get("startle") else 0.65,
                }
            # Natural interruption when someone speaks or startles Alice mid-sentence
            if self._speech_chunks and (info.get("interrupted") or info.get("kind") == "speech" or info.get("startle")):
                self.interrupted = True
                self.pending_speech = " ".join(self._speech_chunks)
                self._speech_chunks = []
            self.trace.append({
                "time_ms": self.now_ms,
                "modality": "hearing",
                "source": info.get("source", ""),
                "bearing_deg": info.get("bearing_deg", 0.0),
                "redirected": bool(info.get("redirect_attention")),
                "interrupted": self.interrupted,
            })
            self._bind_now(words=info.get("words", ""))

    def _run_speech(self) -> None:
        if not self._speech_chunks:
            return
        chunk = self._speech_chunks.pop(0)
        self.spoken_chunks.append((self.now_ms, chunk))
        self.trace.append({"time_ms": self.now_ms, "modality": "speech", "chunk": chunk})
        self._bind_now(words=chunk)

    def _run_vision(self) -> None:
        pos = (self.body.x, self.body.y)
        if self.vision is not None:
            res = self.vision.step(self.world, pos, self.gaze_angle, learn=False)
            seen = [d["label"] for d in res.get("detections", []) if d.get("label") and d["label"] != "unknown"]
            self.last_sight = sorted(set(seen))
            v_att = res.get("attention") or {}
            if v_att.get("saliency", 0.0) > self.attention.get("priority", 0.0):
                self.attention = {
                    "source": v_att.get("target", "view"),
                    "modality": "vision",
                    "bearing_deg": float(v_att.get("angle_offset_deg", 0.0)),
                    "priority": float(v_att.get("saliency", 0.0)),
                }
        else:
            from .scene import view
            frame = view(self.world, pos, self.gaze_angle, width=41, height=16)
            mid = len(frame) // 2
            seen = {label for row in frame[mid:] for d, _, label in row if d is not None and label}
            self.last_sight = sorted(seen)
        self.trace.append({"time_ms": self.now_ms, "modality": "vision", "sight": list(self.last_sight), "gaze": round(self.gaze_angle, 1)})
        self._bind_now()

    def _run_interoception(self) -> None:
        self.body.feel_world(self.world, bumped=False)
        self.affect.tick(self.affect.updated + self.latencies["interoception"] / 1000.0)
        self.trace.append({
            "time_ms": self.now_ms,
            "modality": "interoception",
            "mood": self.affect.label(),
            "body": self.body.interoception(),
        })

    def _run_planning(self) -> None:
        mod = self.body.speech_modulation()
        cues = mod["cues"]
        if "careful" in cues:
            self.current_plan = "pause and check footing"
        elif "hungry" in cues:
            self.current_plan = "find food"
        elif "sleepy" in cues:
            self.current_plan = "rest quietly"
        elif self.interrupted and self.pending_speech:
            self.current_plan = "listen first, then finish speaking"
        elif self.attention["modality"] == "hearing":
            self.current_plan = f"look toward {self.attention['source']}"
        else:
            self.current_plan = "explore the village"
        # Gradually relax attention priority so fresh stimuli can pull focus
        self.attention["priority"] = round(max(0.0, self.attention["priority"] * 0.75), 3)
        self.trace.append({"time_ms": self.now_ms, "modality": "planning", "plan": self.current_plan})

    def _run_thinking(self) -> None:
        if self.mind is None or self.mind.ended:
            return
        cue = self.attention.get("source", "")
        if cue in ("", "calm", "none"):
            cue = self.last_sight[0] if self.last_sight else ""
        text = self.thinker.think_text(self.mind, prompt=self.current_plan)
        visual = (self.thinker.imagine_from_cue(self.mind, cue) if cue
                  else self.thinker.imagine_next_view(self.mind, self.body))
        if not visual.get("grounded", visual.get("known", False)):
            visual = self.thinker.imagine_place(self.mind)
        self.last_text_thought = text
        self.last_visual_thought = visual
        self.trace.append({
            "time_ms": self.now_ms,
            "modality": "thinking",
            "monologue": text.get("monologue", ""),
            "visual_mode": visual.get("mode", ""),
            "visual_caption": visual.get("caption", ""),
        })

    def _bind_now(self, words: str = "") -> dict:
        place = self.world.place((self.body.x, self.body.y))
        return self.memory.bind(
            time_ms=self.now_ms,
            place=place,
            sight=self.last_sight,
            sound=self.last_sound,
            touch=self.last_touch,
            body=self.body.interoception(),
            affect={"label": self.affect.label(), "valence": round(self.affect.valence, 3), "arousal": round(self.affect.arousal, 3)},
            words=words,
        )

    def step_ms(self, dt_ms: int = 10) -> list[str]:
        """Advance the unified loop by dt_ms, firing every due modality without blocking."""
        fired = []
        with self._lock:
            self.now_ms += max(1, int(dt_ms))
            runners = (
                ("touch", self._run_touch),
                ("hearing", self._run_hearing),
                ("speech", self._run_speech),
                ("vision", self._run_vision),
                ("interoception", self._run_interoception),
                ("planning", self._run_planning),
                ("thinking", self._run_thinking),
            )
            for name, fn in runners:
                if self.now_ms >= self._next_due[name]:
                    fn()
                    self._next_due[name] = self.now_ms + self.latencies[name]
                    fired.append(name)
        return fired

    def run_for_ms(self, total_ms: int, dt_ms: int = 10) -> None:
        elapsed = 0
        while elapsed < total_ms:
            inc = min(dt_ms, total_ms - elapsed)
            self.step_ms(inc)
            elapsed += inc

    def start_live(self, tick_ms: int = 10) -> None:
        """Run the continuous loop in a background thread for real-time concurrency."""
        if self._thread is not None and self._thread.is_alive():
            return
        self._stop_event.clear()
        def _worker():
            while not self._stop_event.is_set():
                self.step_ms(tick_ms)
                _time.sleep(tick_ms / 1000.0)
        self._thread = threading.Thread(target=_worker, name="alice-embodiment-loop", daemon=True)
        self._thread.start()

    def stop_live(self) -> None:
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=1.0)
            self._thread = None
