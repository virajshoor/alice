import unittest
import numpy as np
from src.alice.slm.model import Model, Config, TARGET
from src.alice.slm.tokenizer import BPE
from src.alice.slm.train import train


class Language(unittest.TestCase):
    def test_train(self):
        t = BPE.fit(["rain rain rain"])
        self.assertEqual(t.decode(t.encode("rain ☂")), "rain ☂")
        m = Model(Config())
        self.assertEqual(m.config.count(), sum(a.size for a in m.w.values()))
        self.assertTrue(6e9 < TARGET.count() < 8e9)
        np.testing.assert_allclose(m.forward([4,5,6])[0][:2], m.forward([4,5,8])[0][:2])
        ids = t.encode("rain and rain again")
        losses = train(m, [ids])
        self.assertLess(losses[-1], losses[0]/2)
        self.assertEqual(m.generate(ids), Model.restore(m.snapshot()).generate(ids))
