"""Parse result schemas for Hangul document extract."""
from dataclasses import dataclass, field


@dataclass
class PageRecord:
    """One section/page of extracted text."""

    file_name: str
    page_number: int
    text: str
    location: str = ""

    def __post_init__(self) -> None:
        if not self.location:
            self.location = f"페이지 {self.page_number}"


@dataclass
class SentenceRecord:
    """One extracted sentence with light metadata."""

    file_name: str
    file_type: str
    location: str
    text: str
    normalized_text: str
    sentence_id: str = ""


@dataclass
class ParseResult:
    """Result of parsing one Hangul document for text ingest/preview."""

    file_name: str
    success: bool
    sentences: list = field(default_factory=list)
    pages: list = field(default_factory=list)
    error_message: str = ""
