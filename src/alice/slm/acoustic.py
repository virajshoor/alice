"""Quarter-second stereo observations at 8 kHz, with lateral panning."""
import numpy as np
from ..world import NAMES

PITCH = dict(zip((*NAMES, "Viraj"), range(144, 257, 16)))


def sound(name, right, forward):
    t = np.arange(2000)/8000
    def tone(f):
        return np.sin(2*np.pi*f*t)
    if name in PITCH:
        f = PITCH[name]
        wave = tone(f)+.45*tone(round(700/f)*f)+.25*tone(round(1400/f)*f)
    elif name == "birds":
        wave = tone(1900+800*t)
    elif name == "river":
        wave = np.random.default_rng(1).normal(size=len(t))
    elif name == "market":
        wave = tone(332)+tone(384)
    elif name == "footsteps":
        wave = tone(80)*np.exp(-30*t)
    else:
        raise ValueError(name)
    d = np.hypot(right, forward)
    pan = right/max(.01,d)
    return wave[:,None]*np.array([1-pan,1+pan])/(1+d)


def hear(samples):
    amp = abs(np.fft.rfft(samples, axis=0))/1000
    f = max(PITCH.values(), key=lambda hz: amp[hz//4].sum())
    left, right = amp[f//4]
    level = float(left+right)
    if level < .05:
        return {}
    return dict(voice=next(k for k,v in PITCH.items() if v == f),
                distance=round(2/level-1,1), lateral=round(float(right-left)/level,2),
                startle=level > 1.2)


def mix_environment(world, pos, facing_vec, speaker=None, speaker_pos=None, noise_scale=1.0):
    """Use the same background and rightward axis as a village visit."""
    x, y = pos
    dx, dy = facing_vec
    background = (sound("river", 0, abs(x-6)+2) + sound("birds", 1, 4)
                  + sound("market", 0, abs(x-8)+abs(y-5)+2)
                  + sound("footsteps", 0, 3))
    mix = background * noise_scale
    if speaker is None:
        return mix
    if speaker_pos is None:
        if speaker == "Viraj":
            return mix + sound(speaker, 0, 4)
        speaker_pos = next(p for p, name in world.villagers.items() if name == speaker)
    a, b = speaker_pos[0]-x, speaker_pos[1]-y
    return mix + sound(speaker, b*dx-a*dy, a*dx+b*dy)


def _spectrum(samples):
    mono = np.asarray(samples, dtype=float).mean(axis=1)
    amp = abs(np.fft.rfft(mono)) * (2 / len(mono))
    hz = np.fft.rfftfreq(len(mono), 1/8000)
    band = np.flatnonzero((hz >= 100) & (hz <= 300))
    peak = band[amp[band].argmax()]
    return mono, amp, hz, peak


def voice_features(samples):
    """Keep pitch detail while giving less weight to room-dependent cues."""
    mono, amp, hz, peak = _spectrum(samples)
    scale = max(float(amp[peak]), 1e-12)
    pitch = np.interp(np.arange(100, 301, 4), hz, amp) / scale
    harmonics = np.minimum(amp[peak*np.arange(2, 13)] / scale, 1)
    formants = [amp[(hz >= low) & (hz < low+200)].max()/scale
                for low in range(500, 1700, 200)]
    energy = np.sqrt(np.mean(mono**2))
    crossings = np.mean(np.diff(np.signbit(mono)))
    return np.r_[pitch, .4*harmonics, .2*np.minimum(formants, 1),
                 .1*energy, .2*crossings]


def classify_signal(samples):
    mono, amp, hz, peak = _spectrum(samples)
    level = float(np.sqrt(np.mean(mono**2)))
    band = amp[(hz >= 100) & (hz <= 300)] + 1e-12
    flatness = np.exp(np.mean(np.log(band))) / band.mean()
    harmonicity = float(amp[peak] / np.linalg.norm(band))
    overtones = amp[peak*np.arange(2, 13)]
    voiced = (harmonicity > .55 and flatness < .95
              and np.count_nonzero(overtones > .12*amp[peak]) >= 2)
    kind = "silence" if level < 1e-5 else "speech" if voiced else "noise"
    return dict(kind=kind, level=level, harmonicity=harmonicity)


def ambient_level(samples):
    """Estimate background RMS by removing the voice and its overtones."""
    mono, _, _, peak = _spectrum(samples)
    spectrum = np.fft.rfft(mono)
    spectrum[peak::peak] = 0
    background = np.fft.irfft(spectrum, n=len(mono))
    return float(np.sqrt(np.mean(background**2)))


def localize(samples):
    """Measure the fundamental for voices and broadband RMS otherwise."""
    signal = classify_signal(samples)
    if signal["kind"] == "speech":
        peak = _spectrum(samples)[3]
        left, right = abs(np.fft.rfft(samples, axis=0)[peak]) * (2/len(samples))
    else:
        left, right = np.sqrt(np.mean(np.asarray(samples, dtype=float)**2, axis=0))
    level = float(left + right)
    lateral = float((right-left)/level) if level else 0.
    side = "center" if abs(lateral) < .1 else "left" if lateral < 0 else "right"
    return dict(lateral=lateral, bearing_deg=float(np.degrees(np.arcsin(lateral))),
                side=side, distance=max(0., 2/level-1) if level else 0., level=level)


class VoiceLearner:
    def __init__(self):
        self.sums = {}

    def enroll(self, name, samples):
        if classify_signal(samples)["kind"] == "speech":
            vector = voice_features(samples)
            self.sums[name] = self.sums.get(name, 0) + vector/np.linalg.norm(vector)

    def identify(self, samples, threshold=0.80):
        if not self.sums or classify_signal(samples)["kind"] != "speech":
            return "unknown", 0.
        vector = voice_features(samples)
        vector /= np.linalg.norm(vector)
        score, name = max((float(vector @ v / np.linalg.norm(v)), name)
                          for name, v in self.sums.items())
        return (name if score >= threshold else "unknown"), min(score, 1.)

    def to_dict(self):
        return {name: v.tolist() for name, v in self.sums.items()}

    @classmethod
    def from_dict(cls, data):
        learner = cls()
        learner.sums = {name: np.array(v, dtype=float) for name, v in data.items()}
        return learner


def hearing_eval(seed=0):
    from ..world import World

    rng = np.random.default_rng(seed)
    world = World()
    learner = VoiceLearner()
    for name in PITCH:
        learner.enroll(name, sound(name, 0, 2))
    correct = sides = kinds = count = 0
    angles, distances = [], []
    for name in PITCH:
        for angle in (-80, -45, -15, 0, 15, 45, 80):
            distance = float(rng.uniform(.5, 8))
            pos = rng.integers(0, 12, 2)
            source = pos + distance*np.array([np.cos(np.radians(angle)),
                                               np.sin(np.radians(angle))])
            scale = rng.uniform(.1, .4)
            samples = mix_environment(world, pos, (1, 0), name, source, scale)
            noise = mix_environment(world, pos, (1, 0), noise_scale=scale)
            correct += learner.identify(samples)[0] == name
            kinds += classify_signal(samples)["kind"] == "speech"
            kinds += classify_signal(noise)["kind"] == "noise"
            loc = localize(samples)
            sides += loc["side"] == ("left" if angle < 0 else "right" if angle else "center")
            angles.append(abs(loc["bearing_deg"]-angle))
            distances.append(abs(loc["distance"]-distance))
            count += 1
    return dict(speaker_accuracy=correct/count, side_accuracy=sides/count,
                mean_bearing_err_deg=sum(angles)/count,
                mean_distance_err=sum(distances)/count, speech_vs_noise_acc=kinds/(2*count))
