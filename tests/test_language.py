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

    def test_growth(self):
        from src.alice.slm.growth import expand, rehearse
        m = Model(Config())
        ids = [1,2,3,4]
        before = m.forward(ids)[0]
        expand(m)
        np.testing.assert_allclose(before, m.forward(ids)[0], atol=1e-12)
        old = [[1,2,3,4]]
        new = [[1,5,6,7]]*15
        train(m, old)
        other = Model.restore(m.snapshot())
        _, plain, _ = rehearse(other, new, old, replay=False)
        checkpoint = m.snapshot()
        restored, _, rollback = rehearse(m, new, old, tolerance=0, replay=False)
        self.assertTrue(rollback)
        self.assertEqual(restored.snapshot(), checkpoint)
        _, replay, _ = rehearse(restored, new, old)
        self.assertLess(replay, plain)

    def test_lesson(self):
        from src.alice.life import Life
        from src.alice.conversation import Conversation, REFUSAL
        life = Life()
        c = Conversation(life.mind)
        c.lesson("read", "A quiet day.")
        self.assertEqual(life.mind.memory.episodes[-1].source, "read")
        life.mind.drives.rest.level = .8
        self.assertEqual(c.lesson("correct", "change"), REFUSAL)
        life.step()
        life.sleep(train=True)
        self.assertTrue(life.mind.ended)
        self.assertEqual(life.learning["stage"], 0)

    def test_stage_gates(self):
        from src.alice.slm.growth import curriculum
        from src.alice.life import Life
        from src.alice.conversation import Conversation
        life = Life()
        Conversation(life.mind).turn("hello", "V")
        life.sleep()
        def sources(stage):
            return [s for s,_ in curriculum(life.mind, stage, 0)]
        self.assertNotIn("episode/0/dialogue", sources(0))
        self.assertIn("episode/0/dialogue", sources(1))
        self.assertIn("beliefs", sources(2))
        self.assertNotIn("original", sources(2))
        self.assertIn("original", sources(3))
