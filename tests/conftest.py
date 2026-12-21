"""Shared pytest fixtures for the myviolet test suite.

The `getReadings_*.json` files served by these fixtures were captured from
the vendor-owned public demo controller at <https://demo.myviolet.de/>.
See `tests/fixtures/README.md` for provenance and sanitisation guidance.
"""

from __future__ import annotations

import inspect
import json
from pathlib import Path
from typing import Any

import aioresponses.core
import pytest
from aiohttp import ClientResponse

FIXTURES_DIR = Path(__file__).parent / "fixtures"


# --- aioresponses <-> aiohttp 3.14 compatibility --------------------------
# aiohttp 3.14 added a required keyword-only ``stream_writer`` argument to
# ``ClientResponse.__init__``; aioresponses 0.7.9 (latest) does not pass it,
# so every mocked request fails with a TypeError. Until aioresponses ships a
# fix, hand it a ClientResponse subclass that supplies a no-op writer. The
# shim is inert on aiohttp versions without the parameter.
_NEEDS_STREAM_WRITER = "stream_writer" in inspect.signature(ClientResponse.__init__).parameters


class _NullStreamWriter:
    output_size = 0


class _CompatClientResponse(ClientResponse):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        if _NEEDS_STREAM_WRITER:
            kwargs.setdefault("stream_writer", _NullStreamWriter())
        super().__init__(*args, **kwargs)


aioresponses.core.ClientResponse = _CompatClientResponse  # type: ignore[misc]


def _load_json(name: str) -> dict[str, Any]:
    with (FIXTURES_DIR / name).open(encoding="utf-8") as fh:
        return json.load(fh)  # type: ignore[no-any-return]


@pytest.fixture
def get_readings_seed() -> dict[str, Any]:
    """Full /getReadings?ALL,DOSAGE,RUNTIMES capture from demo.myviolet.de."""
    return _load_json("getReadings_seed.json")


@pytest.fixture
def get_readings_selective() -> dict[str, Any]:
    """A selective /getReadings?pH_value,PUMP,COVER_STATE response."""
    return _load_json("getReadings_selective.json")
