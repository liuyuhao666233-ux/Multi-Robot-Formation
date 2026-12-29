import random
from collections import deque


class Fault:
    def __init__(self, seed):
        self._noise_rng = random.Random(f"{seed!r}:noise")
        self._loss_rng = random.Random(f"{seed!r}:loss")
        self._queue = deque()
        self.sent = 0
        self.dropped = 0

    def noise(self, r):
        return r + self._noise_rng.gauss(0.0, 0.015)

    def send(self, t, v):
        self.sent += 1
        if self._loss_rng.random() < 0.2:
            self.dropped += 1
            return
        self._queue.append((t + 0.15, v))

    def poll(self, t):
        latest = None
        while self._queue and self._queue[0][0] <= t:
            latest = self._queue.popleft()[1]
        return latest
