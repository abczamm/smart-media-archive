from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import pandas as pd

from .config import CATEGORY_TOKEN_MAP, DEFAULT_TOP_RESULTS, STOPWORDS, TYPE_DOCUMENT_TOKENS, TYPE_PHOTO_TOKENS
from .utils import extract_year, normalize_text, tokenize


@dataclass
class ChatbotResult:
    query: str
    detected_type: str | None
    detected_category: str | None
    detected_year: int | None
    records: list[dict[str, object]]
    message: str


PHOTO_TYPE_ALIASES = {"foto", "poto", "gambar", "image", "photo", "img", "jpg", "jpeg", "png", "webp"}
DOCUMENT_TYPE_ALIASES = {"dokumen", "document", "pdf", "word", "doc", "docx", "excel", "xlsx", "spreadsheet", "surat"}


def normalize_file_type(value: object, file_name: object = "") -> str:
    text = normalize_text(f"{value} {file_name}")
    if any(alias in text for alias in PHOTO_TYPE_ALIASES):
        return "Foto"
    if any(alias in text for alias in DOCUMENT_TYPE_ALIASES):
        return "Dokumen"
    return "Dokumen"


def _detect_type(tokens: Iterable[str]) -> str | None:
    token_set = set(tokens)
    if token_set & TYPE_PHOTO_TOKENS:
        return "Foto"
    if token_set & TYPE_DOCUMENT_TOKENS:
        return "Dokumen"
    return None


def _detect_category(tokens: Iterable[str]) -> str | None:
    for token in tokens:
        category = CATEGORY_TOKEN_MAP.get(token)
        if category:
            return category
    return None


def _build_search_text(row: pd.Series) -> str:
    return normalize_text(
        " ".join(
            [
                str(row.get("nama_file", "")),
                str(row.get("jenis", "")),
                str(row.get("kategori", "")),
                str(row.get("tahun", "")),
                str(row.get("folder", "")),
                str(row.get("tanggal_upload", "")),
                str(row.get("keyword", "")),
            ]
        )
    )


def _score_row(row: pd.Series, tokens: list[str], detected_type: str | None, detected_category: str | None, detected_year: int | None) -> int:
    score = 0
    file_name_text = normalize_text(str(row["nama_file"]))
    search_text = _build_search_text(row)
    row_type = normalize_file_type(row.get("jenis"), row.get("nama_file"))

    for token in tokens:
        if token in file_name_text:
            score += 8
        if token in search_text:
            score += 2

    if detected_type and row["jenis"] == detected_type:
        score += 12
    elif detected_type and row_type == detected_type:
        score += 12

    if detected_category and normalize_text(str(row.get("kategori"))) == normalize_text(detected_category):
        score += 14

    try:
        row_year = int(row["tahun"])
    except (TypeError, ValueError):
        row_year = None
    if detected_year and row_year == detected_year:
        score += 8

    return score


def _row_year(row: pd.Series) -> int | None:
    try:
        return int(row.get("tahun"))
    except (TypeError, ValueError):
        return None


def _extra_keywords(tokens: list[str], detected_category: str | None, detected_year: int | None) -> list[str]:
    extras = []
    for token in tokens:
        if token in TYPE_PHOTO_TOKENS or token in TYPE_DOCUMENT_TOKENS:
            continue
        if detected_year and token == str(detected_year):
            continue
        if detected_category and CATEGORY_TOKEN_MAP.get(token) == detected_category:
            continue
        extras.append(token)
    return extras


def _passes_filters(row: pd.Series, detected_type: str | None, detected_category: str | None, detected_year: int | None, extra_keywords: list[str]) -> bool:
    row_type = normalize_file_type(row.get("jenis"), row.get("nama_file"))
    if detected_type and row_type != detected_type:
        return False
    if detected_category and normalize_text(str(row.get("kategori"))) != normalize_text(detected_category):
        return False
    if detected_year and _row_year(row) != detected_year:
        return False
    if extra_keywords:
        search_text = _build_search_text(row)
        if not any(keyword in search_text for keyword in extra_keywords):
            return False
    return True


def search_archives(dataframe: pd.DataFrame, query: str, top_n: int = DEFAULT_TOP_RESULTS) -> ChatbotResult:
    normalized_query = normalize_text(query)
    tokens = [token for token in tokenize(normalized_query) if token not in STOPWORDS]
    detected_type = _detect_type(tokens)
    detected_category = _detect_category(tokens)
    detected_year = extract_year(query)
    extra_keywords = _extra_keywords(tokens, detected_category, detected_year)

    scored_records = []
    for _, row in dataframe.iterrows():
        if not _passes_filters(row, detected_type, detected_category, detected_year, extra_keywords):
            continue
        score = _score_row(row, tokens, detected_type, detected_category, detected_year)
        if score > 0 or detected_type or detected_category or detected_year:
            scored_records.append((score, row.to_dict()))

    if not scored_records and detected_type and not extra_keywords:
        for _, row in dataframe.iterrows():
            row_type = normalize_file_type(row.get("jenis"), row.get("nama_file"))
            if row_type == detected_type:
                scored_records.append((8, row.to_dict()))

    if not scored_records and detected_category and not extra_keywords:
        for _, row in dataframe.iterrows():
            if normalize_text(str(row.get("kategori"))) == normalize_text(detected_category):
                scored_records.append((8, row.to_dict()))

    if not scored_records and detected_year and not extra_keywords:
        for _, row in dataframe.iterrows():
            try:
                row_year = int(row.get("tahun"))
            except (TypeError, ValueError):
                continue
            if row_year == detected_year:
                scored_records.append((6, row.to_dict()))

    scored_records.sort(key=lambda item: (-item[0], str(item[1].get("kategori", "")), str(item[1].get("nama_file", ""))))
    records = [record for _, record in scored_records[:top_n]]

    if not records:
        return ChatbotResult(
            query=query,
            detected_type=detected_type,
            detected_category=detected_category,
            detected_year=detected_year,
            records=[],
            message="File tidak ditemukan. Silakan gunakan kata kunci lain.",
        )

    summary_parts = []
    if detected_type:
        summary_parts.append(f"jenis {detected_type.lower()}")
    if detected_category:
        summary_parts.append(f"kategori {detected_category}")
    if detected_year:
        summary_parts.append(f"tahun {detected_year}")
    if not summary_parts:
        summary_parts.append("kata kunci yang cocok")

    message = f"Ditemukan {len(records)} file berdasarkan {', '.join(summary_parts)}."
    return ChatbotResult(
        query=query,
        detected_type=detected_type,
        detected_category=detected_category,
        detected_year=detected_year,
        records=records,
        message=message,
    )
