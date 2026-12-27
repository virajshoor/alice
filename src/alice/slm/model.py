"""Decoder with single-head attention and tanh residual blocks."""
from dataclasses import dataclass, asdict
import numpy as np


@dataclass
class Config:
    vocab: int = 288
    width: int = 16
    hidden: int = 32
    depth: int = 1
    context: int = 96

    def count(self):
        d = self.width
        return d*(2*self.vocab+self.context+self.depth*(4*d+2*self.hidden))


TARGET = Config(32000, 4096, 17408, 32, 2048)


def softmax(x):
    e = np.exp(x-x.max(axis=-1, keepdims=True))
    return e/e.sum(axis=-1, keepdims=True)


class Model:
    def __init__(self, config, seed=0):
        self.config = c = config
        rng = np.random.default_rng(seed)
        d = c.width
        shapes = dict(embed=(c.vocab,d), pos=(c.context,d), out=(d,c.vocab))
        for i in range(c.depth):
            shapes.update({k+str(i): (d,d) for k in "qkvo"})
            shapes["a"+str(i)] = (d,c.hidden)
            shapes["b"+str(i)] = (c.hidden,d)
        self.w = {k: rng.normal(0, .5/d**.5, shape) for k, shape in shapes.items()}

    def forward(self, ids):
        w = self.w
        x = w["embed"][ids] + w["pos"][:len(ids)]
        cache = []
        for i in range(self.config.depth):
            s = str(i)
            q,k,v = (x@w[j+s] for j in "qkv")
            scores = q@k.T / self.config.width**.5
            scores[np.triu_indices(len(ids), 1)] = -np.inf
            p = softmax(scores)
            y = x + (p@v)@w["o"+s]
            h = np.tanh(y@w["a"+s])
            cache.append((s,x,q,k,v,p,y,h))
            x = y + h@w["b"+s]
        return x@w["out"], x, cache

    def loss(self, tokens, backward=False):
        ids = tokens[:-1]
        logits, x, cache = self.forward(ids)
        p = softmax(logits)
        labels = (np.arange(len(ids)), tokens[1:])
        loss = -np.log(p[labels]+1e-300).mean()
        if not backward:
            return float(loss)
        p[labels] -= 1
        p /= len(ids)
        w = self.w
        grad = {"out": x.T@p}
        dx = p@w["out"].T
        for s,x,q,k,v,a,y,h in reversed(cache):
            grad["b"+s] = h.T@dx
            dh = (dx@w["b"+s].T)*(1-h*h)
            grad["a"+s] = y.T@dh
            dy = dx + dh@w["a"+s].T
            grad["o"+s] = (a@v).T@dy
            dz = dy@w["o"+s].T
            da = dz@v.T
            ds = a*(da-(da*a).sum(axis=1, keepdims=True))/self.config.width**.5
            dx = dy.copy()
            for j, delta in zip("qkv", (ds@k, ds.T@q, a.T@dz)):
                grad[j+s] = x.T@delta
                dx += delta@w[j+s].T
        grad["pos"] = np.zeros_like(w["pos"])
        grad["pos"][:len(ids)] = dx
        grad["embed"] = np.zeros_like(w["embed"])
        np.add.at(grad["embed"], ids, dx)
        return float(loss), grad

    def generate(self, ids, count=16, seed=0):
        rng = np.random.default_rng(seed)
        result = []
        for _ in range(count):
            logits = self.forward((ids+result)[-self.config.context:])[0][-1]
            result.append(int(rng.choice(len(logits), p=softmax(logits))))
        return result

    def snapshot(self):
        return dict(config=asdict(self.config), weights={k:v.tolist() for k,v in self.w.items()})

    @classmethod
    def restore(cls, state):
        model = cls(Config(**state["config"]))
        model.w = {k:np.array(v) for k,v in state["weights"].items()}
        return model
