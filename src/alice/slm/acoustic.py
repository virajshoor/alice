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
