"""Compiled regex matcher for clinical qualifications, procedures, and work signals."""

from __future__ import annotations

import re
from src.signals_dictionary import SIGNALS, CATEGORY
from src.taxonomy import fold

_COMPILED = [
    (
        key,
        meta["cat"],
        re.compile("|".join(f"(?:{rx})" for rx in meta["aliases"])),
    )
    for key, meta in SIGNALS.items()
]


def extract_signals(
    title: str,
    description: str = "",
    structured_flags: dict[str, bool] | None = None,
) -> list[tuple[str, str]]:
    """Return sorted list of (signal_key, category) matched in text or flags."""
    text = fold(f"{title} {description}")
    found: dict[str, str] = {}

    for key, cat, rx in _COMPILED:
        if rx.search(text):
            found[key] = cat

    if structured_flags:
        for flag_key, is_true in structured_flags.items():
            if is_true and flag_key in CATEGORY:
                found[flag_key] = CATEGORY[flag_key]

    return sorted(found.items(), key=lambda x: x[0])
