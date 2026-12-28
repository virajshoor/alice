import unittest
from src.alice.slm import growth as g
from src.alice.slm.data import originals
from src.alice.slm.evaluate import assess, sample
from src.alice.life import Life


class Decoder(unittest.TestCase):
    def test_heads_norm_and_derivatives(self):
        model = g.Model(g.Config(depth=2))
        ids = [3, 7, 8, 2]
        _, y, cache = model.forward(ids)
        self.assertEqual(cache[0][5].shape, (4,4,4))
        self.assertLess(abs(y.mean(-1)).max(), 1e-12)
        self.assertLess(abs(y.var(-1)-1).max(), .001)
        _, grads = model.loss(ids, True)
        for key, w in model.w.items():
            pos = 3 if key == "embed" else 0
            w[pos, 0] += 1e-5
            high = model.loss(ids)
            w[pos, 0] -= 2e-5
            low = model.loss(ids)
            w[pos, 0] += 1e-5
            self.assertAlmostEqual(grads[key][pos,0], (high-low)/2e-5, places=6)

    def test_provenance_and_extension(self):
        rows = originals()
        self.assertEqual(len(set(k for k, _ in rows)), 6)
        self.assertEqual(g.safe(rows), rows)
        tok = g.BPE.fit(["rain rain"], 2)
        model = g.Model(g.Config(vocab=len(tok.table)))
        before = model.snapshot()["weights"]
        new = g.grow_tokens(model, tok, rows)
        self.assertEqual(new.table[:len(tok.table)], tok.table)
        self.assertGreater(len(new.table), len(tok.table))
        self.assertEqual(before["embed"], model.w["embed"][:len(tok.table)].tolist())
        self.assertEqual(before["out"], model.w["out"][:,:len(tok.table)].tolist())

    def test_raw(self):
        self.assertTrue(all(assess("I feel calm in the garden", "calm", "garden", "garden").values()))
        self.assertFalse(any(assess("sad", "calm", "garden", "garden").values()))
        life = Life()
        life.step()
        life.sleep(True)
        self.assertEqual(len(sample(life)), 12)
        life.mind.ended = True
        self.assertFalse(sample(life))
