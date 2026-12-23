import pytest

from citedoc.ingest import chunk_page, chunk_pages
from citedoc.models import Chunk, Page


def make_page(n_words: int, page: int = 1, section: str | None = None) -> Page:
    text = " ".join(f"w{i}" for i in range(n_words))
    return Page(source="doc.htm", page=page, text=text, section=section)


def words_of(chunk: Chunk) -> list[str]:
    return chunk.text.split()


def test_empty_page_yields_no_chunks() -> None:
    assert chunk_page(Page(source="doc.htm", page=1, text="  \n\t ")) == []


def test_short_page_yields_single_chunk() -> None:
    chunks = chunk_page(make_page(10), chunk_words=300, overlap_words=50)
    assert len(chunks) == 1
    assert words_of(chunks[0]) == [f"w{i}" for i in range(10)]


def test_page_exactly_chunk_size_yields_single_chunk() -> None:
    assert len(chunk_page(make_page(100), chunk_words=100, overlap_words=10)) == 1


def test_consecutive_chunks_overlap_by_requested_words() -> None:
    chunks = chunk_page(make_page(25), chunk_words=10, overlap_words=3)
    for a, b in zip(chunks, chunks[1:], strict=False):
        assert words_of(a)[-3:] == words_of(b)[:3]


def test_every_word_is_covered_and_last_word_is_included() -> None:
    page = make_page(1234)
    chunks = chunk_page(page, chunk_words=300, overlap_words=50)
    covered = {w for c in chunks for w in words_of(c)}
    assert covered == set(page.text.split())
    assert words_of(chunks[-1])[-1] == "w1233"


def test_no_chunk_exceeds_chunk_words() -> None:
    chunks = chunk_page(make_page(1000), chunk_words=300, overlap_words=50)
    assert all(len(words_of(c)) <= 300 for c in chunks)


def test_no_trailing_chunk_made_only_of_overlap() -> None:
    # 20 words, size 10, overlap 5: windows start at 0, 5, 10 -> last ends at word 20.
    chunks = chunk_page(make_page(20), chunk_words=10, overlap_words=5)
    assert [words_of(c)[0] for c in chunks] == ["w0", "w5", "w10"]


def test_chunk_metadata_and_ids() -> None:
    chunks = chunk_page(make_page(25, page=7, section="Item 7"), chunk_words=10, overlap_words=0)
    assert [c.chunk_id for c in chunks] == ["doc.htm:p7:c0", "doc.htm:p7:c1", "doc.htm:p7:c2"]
    assert all(c.page == 7 and c.section == "Item 7" for c in chunks)
    assert chunks[0].citation == "doc.htm, p. 7 (Item 7)"


def test_chunks_never_cross_pages() -> None:
    pages = [make_page(15, page=1), make_page(15, page=2)]
    chunks = list(chunk_pages(pages, chunk_words=10, overlap_words=2))
    assert {c.page for c in chunks} == {1, 2}
    assert all(c.chunk_id.startswith(f"doc.htm:p{c.page}:") for c in chunks)


@pytest.mark.parametrize(("size", "overlap"), [(0, 0), (-5, 0), (10, 10), (10, -1), (10, 11)])
def test_invalid_parameters_raise(size: int, overlap: int) -> None:
    with pytest.raises(ValueError):
        chunk_page(make_page(5), chunk_words=size, overlap_words=overlap)


@pytest.mark.parametrize(("source", "page"), [("", 1), ("doc.htm", 0)])
def test_page_validation(source: str, page: int) -> None:
    with pytest.raises(ValueError):
        Page(source=source, page=page, text="x")


def test_citation_without_section() -> None:
    (chunk,) = chunk_page(make_page(3, page=2))
    assert chunk.citation == "doc.htm, p. 2"
