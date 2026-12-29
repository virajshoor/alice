"""Listening while walking or talking, one sound at a time."""
from .slm.acoustic import VoiceLearner, ambient_level, classify_signal, localize


class HearingStream:
    def __init__(self, learner=None, quiet_threshold=.15):
        self.learner = learner if learner is not None else VoiceLearner()
        self.quiet_threshold = quiet_threshold
        self.habituation = {}
        self.noise_map = {}
        self.attention_bearing = 0.
        self.interrupted = False
        self.startle = False
        self._last_loud = None
        self._utterance = None
        self._started = 0

    def listen(self, samples, speaking=False, utterance="", place="village", now_ms=0):
        signal = classify_signal(samples)
        location = localize(samples)
        voice, confidence = self.learner.identify(samples)
        speech = signal["kind"] == "speech"
        source = voice if speech and voice != "unknown" else signal["kind"]
        level = signal["level"]
        ambient = ambient_level(samples) if speech else level
        previous = self.noise_map.get(place, ambient)
        self.noise_map[place] = .8*previous + .2*ambient

        familiar = self.habituation.get(source, 0.)
        loud = level >= .4
        self.startle = loud and source != self._last_loud and familiar < .6
        self._last_loud = source if loud else None
        if loud:
            self.habituation[source] = familiar + .35*(1-familiar)
        elif level < self.quiet_threshold:
            for key in self.habituation:
                self.habituation[key] *= .85

        redirect = speech or self.startle
        if redirect:
            self.attention_bearing = location["bearing_deg"]
        self.interrupted = speaking and redirect
        if speaking and utterance != self._utterance:
            self._started = now_ms
        self._utterance = utterance if speaking and not self.interrupted else None
        spoken = pending = reason = ""
        if self.interrupted:
            # Estimate three words per second, leaving the unfinished words to resume.
            words = utterance.split()
            cut = min(max(1, int((now_ms-self._started)*3/1000)), max(0, len(words)-1))
            spoken, pending = " ".join(words[:cut]), " ".join(words[cut:])
            reason = "speech" if speech else "startle"
        return dict(location, kind=signal["kind"], harmonicity=signal["harmonicity"],
                    voice=voice, confidence=confidence, startle=self.startle,
                    redirect_attention=redirect, interrupted=self.interrupted,
                    spoken_so_far=spoken, pending_remainder=pending, pause_reason=reason)

    def quiet_preference(self, place):
        level = self.noise_map.get(place, self.quiet_threshold)
        return self.quiet_threshold / (self.quiet_threshold + level)

    def quietest_place(self):
        return min(self.noise_map, key=self.noise_map.get, default=None)

    def can_interrupt(self, other_speaking, urgency):
        return not other_speaking or self.startle or urgency >= .8
