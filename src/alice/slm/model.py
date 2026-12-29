"""Decoder with causal multi-head attention and tanh residual blocks."""
from dataclasses import dataclass, asdict
import numpy as np


@dataclass
class Config:
    vocab: int = 320
    width: int = 32
    hidden: int = 64
    depth: int = 1
    context: int = 160
    heads: int = 4
    normalized: bool = True
    base_vocab: int = 0

    def count(self):
        d = self.width
        return d*(2*self.vocab+self.context+self.depth*(4*d+2*self.hidden))


TARGET = Config(32000, 4096, 17408, 32, 2048)


def softmax(x):
    e = np.exp(x-x.max(axis=-1, keepdims=True))
    return e/e.sum(axis=-1, keepdims=True)


def norm(x):
    centered = x - x.mean(-1, keepdims=True)
    inv = (centered**2).mean(-1, keepdims=True) + 1e-5
    return centered / np.sqrt(inv), 1 / np.sqrt(inv)


def norm_grad(g, y, inv):
    if inv is None:
        return g
    return inv * (g - g.mean(-1, keepdims=True) - y*(g*y).mean(-1, keepdims=True))


def join(x):
    return x.transpose(1, 0, 2).reshape(x.shape[1], -1)


class Model:
    def split(self, x):
        return x.reshape(len(x), self.config.heads, -1).transpose(1, 0, 2)

    def normalize(self, x):
        return norm(x) if self.config.normalized else (x, None)

    def __init__(self, config, seed=0):
        self.config = c = config
        rng = np.random.default_rng(seed)
        d = c.width
        if c.heads <= 0 or d % c.heads:
            raise ValueError("Head count must divide width")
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
            q,k,v = (self.split(x@w[j+s]) for j in "qkv")
            scores = q @ k.swapaxes(1,2) / q.shape[-1]**.5
            scores[:, *np.triu_indices(len(ids), 1)] = -np.inf
            p = softmax(scores)
            y, iy = self.normalize(x + join(p@v)@w["o"+s])
            h = np.tanh(y@w["a"+s])
            z, iz = self.normalize(y + h@w["b"+s])
            cache.append((s,x,q,k,v,p,y,h,z,iy,iz))
            x = z
        logits = x@w["out"]
        if self.config.base_vocab:
            # New symbols start rare. Keep the old logits unchanged.
            logits[:, self.config.base_vocab:] -= 6.
        return logits, x, cache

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
        for s,x,q,k,v,a,y,h,z,iy,iz in reversed(cache):
            dx = norm_grad(dx, z, iz)
            grad["b"+s] = h.T@dx
            dh = (dx@w["b"+s].T)*(1-h*h)
            grad["a"+s] = y.T@dh
            dy = dx + dh@w["a"+s].T
            dy = norm_grad(dy, y, iy)
            grad["o"+s] = join(a@v).T@dy
            dz = self.split(dy@w["o"+s].T)
            da = dz@v.swapaxes(1,2)
            ds = a*(da-(da*a).sum(axis=-1, keepdims=True))/q.shape[-1]**.5
            dx = dy.copy()
            for j, delta in zip("qkv", (ds@k, ds.swapaxes(1,2)@q, a.swapaxes(1,2)@dz)):
                delta = join(delta)
                grad[j+s] = x.T@delta
                dx += delta@w[j+s].T
        grad["pos"] = np.zeros_like(w["pos"])
        grad["pos"][:len(ids)] = dx
        grad["embed"] = np.zeros_like(w["embed"])
        np.add.at(grad["embed"], ids, dx)
        return float(loss), grad

    def generate(self, ids, count=16, seed=0, temperature=1.0):
        rng = np.random.default_rng(seed)
        result = []
        for _ in range(count):
            logits = self.forward((ids+result)[-self.config.context:])[0][-1]
            if temperature <= 0:
                result.append(int(np.argmax(logits)))
            else:
                scaled = logits / temperature if temperature != 1.0 else logits
                result.append(int(rng.choice(len(logits), p=softmax(scaled))))
        return result

    def snapshot(self):
        return dict(config=asdict(self.config), weights={k:v.tolist() for k,v in self.w.items()})

    @classmethod
    def restore(cls, state):
        config = {"heads": 1, "normalized": False, **state["config"]}
        model = cls(Config(**config))
        model.w = {k:np.array(v) for k,v in state["weights"].items()}
        return model
