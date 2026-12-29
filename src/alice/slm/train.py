"""One Adam session per training window. Checkpoints include inference weights."""
import math
import numpy as np


def _step_lr(base, step, total, schedule, warmup):
    if warmup and step <= warmup:
        return base * (step / warmup)
    if schedule == "cosine" and total > warmup:
        progress = (step - warmup) / max(1, total - warmup)
        return base * (0.1 + 0.9 * 0.5 * (1.0 + math.cos(math.pi * progress)))
    return base


def train(model, rows, steps=20, lr=.005, *, clip=1.0, schedule="constant",
          warmup=0, batch_size=1, weight_decay=0.0):
    first, second = {}, {}
    losses = []
    if not rows or steps <= 0:
        return losses
    n = len(rows)
    b = max(1, int(batch_size))
    cursor = 0
    for t in range(1, steps+1):
        if b == 1:
            loss, grads = model.loss(rows[(t-1)%n], True)
            losses.append(loss)
        else:
            acc = None
            total = 0.0
            for _ in range(b):
                loss, g = model.loss(rows[cursor % n], True)
                cursor += 1
                total += loss
                if acc is None:
                    acc = {k: v.copy() for k, v in g.items()}
                else:
                    for k, v in g.items():
                        acc[k] += v
            loss = total / b
            grads = {k: v / b for k, v in acc.items()}
            losses.append(loss)
        scale = 1.0
        if clip:
            norm = math.sqrt(sum(float(np.sum(g * g)) for g in grads.values()))
            if norm > clip and norm > 0:
                scale = clip / norm
        step_lr = _step_lr(lr, t, steps, schedule, warmup)
        for k,g in grads.items():
            if scale != 1.0:
                g = g * scale
            first[k] = .9*first.get(k,0) + .1*g
            second[k] = .999*second.get(k,0) + .001*g*g
            update = first[k]/(1-.9**t)
            if weight_decay:
                model.w[k] -= step_lr * weight_decay * model.w[k]
            model.w[k] -= step_lr*update/(np.sqrt(second[k]/(1-.999**t))+1e-8)
    return losses
