"""One Adam session per training window. Checkpoints include inference weights."""
import numpy as np


def train(model, rows, steps=20, lr=.005):
    first, second = {}, {}
    losses = []
    for t in range(1, steps+1):
        loss, grads = model.loss(rows[(t-1)%len(rows)], True)
        losses.append(loss)
        for k,g in grads.items():
            first[k] = .9*first.get(k,0) + .1*g
            second[k] = .999*second.get(k,0) + .001*g*g
            update = first[k]/(1-.9**t)
            model.w[k] -= lr*update/(np.sqrt(second[k]/(1-.999**t))+1e-8)
    return losses
