"""Simple timing context manager for measuring node execution times."""

from __future__ import annotations

import time
from contextlib import contextmanager
from typing import Generator


@contextmanager
def timed(label: str, timings: dict[str, float]) -> Generator[None, None, None]:
    start = time.perf_counter()
    yield
    timings[label] = round(time.perf_counter() - start, 4)
