"""Shared helpers: unit text → sentence/page records for Hangul parsers."""
from __future__ import annotations

from research_memory.engine.docsim.models.schemas import PageRecord, SentenceRecord
from research_memory.engine.docsim.utils.text_processing import (
    is_valid_sentence,
    make_sentence_id,
    normalize_whitespace,
    split_into_sentences,
)


def build_text_records(
    file_name: str,
    file_type: str,
    units: list[tuple[int, str, str]],
    *,
    min_sentence_length: int = 8,
    sentence_index_start: int = 0,
) -> tuple[list[SentenceRecord], list[PageRecord], int]:
    """Convert (page_number, location, raw_text) units into sentence/page records."""
    sentences: list[SentenceRecord] = []
    pages: list[PageRecord] = []
    sentence_index = sentence_index_start

    for page_number, location, raw_text in units:
        page_text = normalize_whitespace(raw_text or "")
        if page_text:
            pages.append(
                PageRecord(
                    file_name=file_name,
                    page_number=page_number,
                    text=page_text,
                    location=location,
                )
            )
        for raw_sentence in split_into_sentences(raw_text or ""):
            normalized = normalize_whitespace(raw_sentence)
            if not is_valid_sentence(normalized, min_length=min_sentence_length):
                continue
            sentences.append(
                SentenceRecord(
                    file_name=file_name,
                    file_type=file_type,
                    location=location,
                    text=raw_sentence,
                    normalized_text=normalized,
                    sentence_id=make_sentence_id(file_name, sentence_index),
                )
            )
            sentence_index += 1

    return sentences, pages, sentence_index
