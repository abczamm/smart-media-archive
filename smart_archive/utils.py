from __future__ import annotations

import re
from typing import Iterable


TOKEN_PATTERN = re.compile(r"[a-z0-9]+")
YEAR_PATTERN = re.compile(r"\b(20\d{2})\b")


def normalize_text(value: str) -> str:
    return value.lower().strip()


def tokenize(value: str) -> list[str]:
    return TOKEN_PATTERN.findall(normalize_text(value))


def extract_year(value: str) -> int | None:
    match = YEAR_PATTERN.search(value)
    return int(match.group(1)) if match else None


def safe_join(values: Iterable[str], separator: str = ", ") -> str:
    return separator.join(v for v in values if v)

