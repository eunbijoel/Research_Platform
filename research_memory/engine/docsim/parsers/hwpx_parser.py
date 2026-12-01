"""HWPX (Hangul Office XML) parser — text from ZIP + section*.xml."""
from __future__ import annotations

import io
import re
import zipfile
from xml.etree import ElementTree as ET

from research_memory.engine.docsim.models.schemas import ParseResult
from research_memory.engine.docsim.parsers.common import build_text_records

_SECTION_NAME = re.compile(r"Contents/section\d+\.xml$", re.IGNORECASE)


def _local(tag: str) -> str:
    if "}" in tag:
        return tag.rsplit("}", 1)[-1]
    return tag


def _paragraph_text(para: ET.Element) -> str:
    parts: list[str] = []
    for node in para.iter():
        if _local(node.tag) == "t" and node.text:
            parts.append(node.text)
        elif _local(node.tag) in {"lineBreak", "lb"}:
            parts.append("\n")
        elif _local(node.tag) == "tab":
            parts.append("\t")
    return "".join(parts).strip()


def _section_paragraphs(xml_bytes: bytes) -> list[str]:
    root = ET.fromstring(xml_bytes)
    paras: list[str] = []
    for node in root.iter():
        if _local(node.tag) == "p":
            text = _paragraph_text(node)
            if text:
                paras.append(text)
    return paras


def parse_hwpx(
    file_name: str,
    file_bytes: bytes,
    min_sentence_length: int = 8,
) -> ParseResult:
    try:
        zf = zipfile.ZipFile(io.BytesIO(file_bytes))
    except Exception as exc:  # noqa: BLE001
        return ParseResult(
            file_name=file_name,
            success=False,
            error_message=f"HWPX(ZIP)를 열 수 없습니다: {exc}",
        )

    try:
        section_names = sorted(n for n in zf.namelist() if _SECTION_NAME.search(n))
        if not section_names:
            return ParseResult(
                file_name=file_name,
                success=False,
                error_message="HWPX에 Contents/section*.xml이 없습니다.",
            )

        units: list[tuple[int, str, str]] = []
        for idx, name in enumerate(section_names, start=1):
            paras = _section_paragraphs(zf.read(name))
            text = "\n".join(paras)
            units.append((idx, f"섹션 {idx}", text))
    except Exception as exc:  # noqa: BLE001
        return ParseResult(
            file_name=file_name,
            success=False,
            error_message=f"HWPX 추출 실패: {exc}",
        )
    finally:
        zf.close()

    sentences, pages, _ = build_text_records(
        file_name, "hwpx", units, min_sentence_length=min_sentence_length
    )
    return ParseResult(
        file_name=file_name,
        success=True,
        sentences=sentences,
        pages=pages,
    )
