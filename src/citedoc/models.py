"""Core data types shared across the pipeline.

A ``Page`` is the unit of extraction: the text of one page of one source file.
A ``Chunk`` is the unit of retrieval: a window of words taken from a single page.
Because a chunk never spans two pages, every citation points at exactly one page.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Page:
    """Text extracted from one page of a source document.

    Attributes:
        source: File name of the source document, e.g. ``"acme-10k-2025.htm"``.
        page: 1-based page number within the source.
        text: Extracted plain text of the page.
        section: Optional section label, e.g. ``"Item 7"``, if known.
    """

    source: str
    page: int
    text: str
    section: str | None = None

    def __post_init__(self) -> None:
        if not self.source:
            raise ValueError("source must be non-empty")
        if self.page < 1:
            raise ValueError(f"page must be >= 1, got {self.page}")


@dataclass(frozen=True, slots=True)
class Chunk:
    """A retrievable window of text from a single page.

    Attributes:
        chunk_id: Stable identifier, ``"<source>:p<page>:c<index>"``.
        source: File name of the source document.
        page: 1-based page number the text came from.
        index: 0-based position of this chunk within its page.
        text: The chunk text.
        section: Section label inherited from the page, if any.
    """

    chunk_id: str
    source: str
    page: int
    index: int
    text: str
    section: str | None = None

    @property
    def citation(self) -> str:
        """Human-readable citation, e.g. ``"acme-10k-2025.htm, p. 42 (Item 7)"``."""
        label = f"{self.source}, p. {self.page}"
        return f"{label} ({self.section})" if self.section else label
