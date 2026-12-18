"""Turn extracted pages into retrievable chunks.

Format-specific extraction (HTML or PDF to ``Page`` objects) will live alongside this
once the document set is chosen; the chunking here is format-agnostic.

Design choice: chunks are built per page and never cross a page boundary. This keeps
citations exact (one chunk, one page) at the cost of occasionally splitting a passage
that runs across a page break. The overlap between consecutive chunks on the same page
reduces the chance that a fact is cut in half.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator

from citedoc.models import Chunk, Page

DEFAULT_CHUNK_WORDS = 300
DEFAULT_OVERLAP_WORDS = 50


def chunk_page(
    page: Page,
    chunk_words: int = DEFAULT_CHUNK_WORDS,
    overlap_words: int = DEFAULT_OVERLAP_WORDS,
) -> list[Chunk]:
    """Split one page into overlapping word windows.

    Args:
        page: The page to split.
        chunk_words: Maximum number of words per chunk.
        overlap_words: Number of words shared by consecutive chunks.

    Returns:
        Chunks in page order. A page with no words yields an empty list. A page
        shorter than ``chunk_words`` yields exactly one chunk.

    Raises:
        ValueError: If ``chunk_words`` is not positive or ``overlap_words`` is not in
            ``[0, chunk_words)``.
    """
    if chunk_words <= 0:
        raise ValueError(f"chunk_words must be positive, got {chunk_words}")
    if not 0 <= overlap_words < chunk_words:
        raise ValueError(
            f"overlap_words must be in [0, chunk_words), got {overlap_words} "
            f"with chunk_words={chunk_words}"
        )

    words = page.text.split()
    if not words:
        return []

    step = chunk_words - overlap_words
    chunks: list[Chunk] = []
    start = 0
    while True:
        window = words[start : start + chunk_words]
        index = len(chunks)
        chunks.append(
            Chunk(
                chunk_id=f"{page.source}:p{page.page}:c{index}",
                source=page.source,
                page=page.page,
                index=index,
                text=" ".join(window),
                section=page.section,
            )
        )
        if start + chunk_words >= len(words):
            break
        start += step
    return chunks


def chunk_pages(
    pages: Iterable[Page],
    chunk_words: int = DEFAULT_CHUNK_WORDS,
    overlap_words: int = DEFAULT_OVERLAP_WORDS,
) -> Iterator[Chunk]:
    """Chunk many pages, yielding chunks in input order."""
    for page in pages:
        yield from chunk_page(page, chunk_words, overlap_words)
