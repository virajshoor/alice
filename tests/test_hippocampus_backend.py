import unittest
from unittest.mock import patch

import numpy as np

from src.alice.slm.backend import ArrayBackend, backend_info, detect_backend
from src.alice.slm.hippocampus import Hippocampus, unified_lm_eval
from src.alice.slm.model import Config, Model
from src.alice.slm.tokenizer import BPE
from src.alice.village import leaks


class BackendTests(unittest.TestCase):
    def test_detection(self):
        with patch("importlib.util.find_spec", side_effect=ModuleNotFoundError):
            self.assertEqual(backend_info(), dict(active="numpy", mlx_available=False,
                             numpy_version=np.__version__, deterministic_fallback="numpy"))
            self.assertIs(ArrayBackend("mlx").xp, np)
        with patch("importlib.util.find_spec", return_value=object()):
            self.assertEqual(detect_backend(), "mlx")
            self.assertIs(ArrayBackend().xp, np)

    def test_ops(self):
        x = np.array([[-1., 0., 1.]])
        for prefer in ("auto", "mlx"):
            backend = ArrayBackend(prefer)
            self.assertIsInstance(backend.to_numpy(x), np.ndarray)
            np.testing.assert_allclose(backend.matmul(x, x.T), [[2.]])
            np.testing.assert_allclose(backend.tanh(x), np.tanh(x), atol=1e-6)
            np.testing.assert_allclose(backend.gelu(x), [[-.158808, 0, .841192]], atol=1e-5)
            np.testing.assert_allclose(backend.softmax(x + 1000),
                                       np.exp(x) / np.exp(x).sum(), atol=1e-6)


class MemoryTests(unittest.TestCase):
    def test_retrieval_and_leaks(self):
        h = Hippocampus()
        self.assertFalse(h.record("A computer spoke."))
        h.record("I saw the river.", day=1)
        h.record("I crossed the river.", day=2)
        h.record("I ate bread.", people=("Mira",), salience=1)
        self.assertEqual(h.retrieve_context("river", 1)[0]["day"], 2)
        self.assertEqual(h.build_memory_prompt("Mira?", 1), "I ate bread.\nMira?")
        self.assertFalse(leaks(h.build_memory_prompt("What is AI?")))
        self.assertEqual(len(h.episodes), 3)

    def test_output_only(self):
        tok = BPE()
        model = Model(Config(vocab=256))
        original = model.snapshot()
        ids = tok.encode("Alice")
        new, stats = Hippocampus().consolidate(model, tok, ["Alice"], ids)
        self.assertTrue(stats["accepted"])
        self.assertEqual(model.snapshot(), original)
        self.assertAlmostEqual(new.loss(ids), stats["train_after"])
        for key in model.w.keys() - {"out"}:
            np.testing.assert_array_equal(new.w[key], model.w[key])

    def test_zero_budget_rollback(self):
        model = Model(Config(vocab=256))
        original = model.snapshot()
        new, stats = Hippocampus().consolidate(
            model, BPE(), ["zzzzzzzz"], BPE().encode("Alice"), max_probe_delta=0.)
        self.assertGreater(stats["probe_after"], stats["probe_before"])
        self.assertLess(stats["train_after"], stats["train_before"])
        self.assertFalse(stats["accepted"])
        self.assertIs(new, model)
        self.assertEqual(model.snapshot(), original)

    def test_lived_questions(self):
        result = unified_lm_eval()
        self.assertTrue(result["accepted"])
        self.assertLess(result["train_after"], result["train_before"])
        self.assertLessEqual(result["probe_after"] - result["probe_before"], .05)
        self.assertGreater(result["qa_after"], result["qa_before"])
        self.assertTrue(result["rollback"])
        self.assertEqual(result["leaks"], 0)
        self.assertFalse(any(map(leaks, result["answers"])))
