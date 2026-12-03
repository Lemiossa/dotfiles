"""Result cache for dotfile tests.

Implements ai-cost-optimization caching principles:
- Cache keyed by (environment, dotfile, test, content_hash) so identical
  dotfile+test combos are not re-run across environments or re-runs.
- Results stored as JSON with timestamp for auditability.
- Cache hit avoids expensive re-execution (compile, container boot).
"""

from __future__ import annotations

import hashlib
import json
import os
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass
class TestResult:
    environment: str
    dotfile: str
    test: str
    status: str  # "pass" | "fail" | "skip" | "error"
    duration_ms: int
    output: str
    error: str = ""
    cached: bool = False
    timestamp: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class ResultCache:
    def __init__(self, cache_dir: str | Path = "test_harness/results/cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self._hits = 0
        self._misses = 0

    def _key_path(self, environment: str, dotfile: str, test: str,
                  content_hash: str, command: str = "", expect: str = "") -> Path:
        safe_env = environment.replace("/", "_").replace(":", "_")
        safe_dot = dotfile.replace("/", "_")
        # Inclui comando e expectativa na chave: se o teste mudar, invalida o cache.
        test_sig = hashlib.sha256(
            f"{command}|{expect}".encode()
        ).hexdigest()[:8]
        name = f"{safe_env}__{safe_dot}__{test}__{content_hash}__{test_sig}.json"
        return self.cache_dir / name

    @staticmethod
    def content_hash(path: str | Path) -> str:
        p = Path(path)
        if not p.exists():
            return hashlib.sha256(b"missing").hexdigest()[:16]
        if p.is_dir():
            parts = []
            for f in sorted(p.rglob("*")):
                if f.is_file():
                    rel = f.relative_to(p)
                    parts.append(str(rel) + "\x00" + f.read_bytes().hex())
            return hashlib.sha256("\n".join(parts).encode()).hexdigest()[:16]
        return hashlib.sha256(p.read_bytes()).hexdigest()[:16]

    def get(self, environment: str, dotfile: str, test: str,
            content_hash: str, command: str = "", expect: str = "") -> TestResult | None:
        path = self._key_path(environment, dotfile, test, content_hash,
                              command, expect)
        if not path.exists():
            self._misses += 1
            return None
        try:
            data = json.loads(path.read_text())
            data["cached"] = True
            self._hits += 1
            return TestResult(**data)
        except (json.JSONDecodeError, TypeError):
            self._misses += 1
            return None

    def set(self, result: TestResult, content_hash: str = "nohash",
            command: str = "", expect: str = "") -> None:
        path = self._key_path(result.environment, result.dotfile, result.test,
                              content_hash, command, expect)
        data = result.to_dict()
        data["timestamp"] = data.get("timestamp") or time.time()
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False))

    def stats(self) -> dict[str, int]:
        return {"hits": self._hits, "misses": self._misses}
