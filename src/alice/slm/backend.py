"""Optional acceleration with deterministic NumPy defaults."""
import importlib.util

import numpy as np


def detect_backend():
    try:
        if importlib.util.find_spec("mlx.core") is not None:
            return "mlx"
    except ModuleNotFoundError:
        pass  # Looking up a submodule imports its parent.
    return "numpy"


def backend_info():
    active = detect_backend()
    return dict(active=active, mlx_available=active == "mlx",
                numpy_version=np.__version__, deterministic_fallback="numpy")


class ArrayBackend:
    def __init__(self, prefer="auto"):
        self.xp = np
        if prefer == "mlx" and detect_backend() == "mlx":
            import mlx.core as mx
            self.xp = mx

    def _array(self, x):
        if self.xp is np:
            return np.asarray(x)
        return self.xp.array(np.asarray(x, dtype=np.float32))

    def to_numpy(self, x):
        return np.asarray(x)

    def matmul(self, a, b):
        return self.to_numpy(self._array(a) @ self._array(b))

    def softmax(self, x):
        x = self._array(x)
        e = self.xp.exp(x - self.xp.max(x, axis=-1, keepdims=True))
        return self.to_numpy(e / self.xp.sum(e, axis=-1, keepdims=True))

    def tanh(self, x):
        return self.to_numpy(self.xp.tanh(self._array(x)))

    def gelu(self, x):
        """Tanh approximation to GELU."""
        x = self._array(x)
        return self.to_numpy(.5 * x * (1 + self.xp.tanh(
            (2 / np.pi)**.5 * (x + .044715 * x**3))))
