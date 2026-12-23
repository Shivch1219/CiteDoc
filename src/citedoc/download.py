"""Download the latest annual 10-K for each company from SEC EDGAR.

EDGAR is free and public, but the SEC asks automated clients to send a descriptive
``User-Agent`` with contact details and to stay under 10 requests per second. The
user agent comes from the ``SEC_USER_AGENT`` environment variable so no personal
details live in the code.

For each company this:

1. reads its filing index from ``data.sec.gov/submissions/CIK##########.json``,
2. picks the most recent filing whose form is exactly ``10-K`` (amendments skipped),
3. saves the primary HTML document to ``data/raw/<ticker>-10k-<period>.htm``,
4. records provenance (accession number, dates, source URL) in ``manifest.json``.
"""

from __future__ import annotations

import json
import os
import ssl
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path

import certifi

SUBMISSIONS_URL = "https://data.sec.gov/submissions/CIK{cik:010d}.json"
ARCHIVE_URL = "https://www.sec.gov/Archives/edgar/data/{cik}/{accession}/{document}"
REQUEST_INTERVAL_SECONDS = 0.2  # well under the SEC's 10 requests/second limit

Fetcher = Callable[[str], bytes]


@dataclass(frozen=True, slots=True)
class Company:
    """A company whose filings make up the document set."""

    ticker: str
    name: str
    cik: int


COMPANIES: tuple[Company, ...] = (
    Company(ticker="NVDA", name="NVIDIA Corporation", cik=1045810),
    Company(ticker="AMD", name="Advanced Micro Devices, Inc.", cik=2488),
    Company(ticker="INTC", name="Intel Corporation", cik=50863),
)


@dataclass(frozen=True, slots=True)
class Filing:
    """Provenance for one downloaded filing."""

    ticker: str
    company: str
    cik: int
    form: str
    accession_number: str
    filing_date: str
    period_of_report: str
    primary_document: str
    url: str
    local_file: str = ""


class DownloadError(RuntimeError):
    """Raised when EDGAR data is missing or does not match expectations."""


def user_agent_from_env() -> str:
    """Return ``SEC_USER_AGENT`` or raise with instructions if it is unset."""
    agent = os.environ.get("SEC_USER_AGENT", "").strip()
    if not agent or "@" not in agent:
        raise DownloadError(
            "Set SEC_USER_AGENT to a name and contact email, e.g. "
            '"CiteDoc research your-name@example.com" (see .env.example).'
        )
    return agent


def make_fetcher(user_agent: str) -> Fetcher:
    """Build a rate-limited HTTP GET function that sends the SEC user agent.

    TLS uses certifi's CA bundle because some Python installs (notably python.org
    builds on macOS) ship without one. Network failures raise ``DownloadError``.
    """
    tls = ssl.create_default_context(cafile=certifi.where())
    last_request = [0.0]

    def fetch(url: str) -> bytes:
        wait = REQUEST_INTERVAL_SECONDS - (time.monotonic() - last_request[0])
        if wait > 0:
            time.sleep(wait)
        request = urllib.request.Request(
            url, headers={"User-Agent": user_agent, "Accept-Encoding": "identity"}
        )
        try:
            with urllib.request.urlopen(request, timeout=30, context=tls) as response:
                return response.read()
        except (urllib.error.URLError, TimeoutError) as exc:
            raise DownloadError(f"Request to {url} failed: {exc}") from exc
        finally:
            last_request[0] = time.monotonic()

    return fetch


def latest_10k(company: Company, submissions: dict) -> Filing:
    """Pick the most recent original 10-K from an EDGAR submissions document.

    Args:
        company: The company the submissions document should describe.
        submissions: Parsed JSON from the EDGAR submissions endpoint.

    Raises:
        DownloadError: If the document is for a different company or lists no 10-K.
    """
    tickers = submissions.get("tickers") or []
    if company.ticker not in tickers:
        raise DownloadError(
            f"CIK {company.cik} returned tickers {tickers}, expected {company.ticker}"
        )

    recent = submissions.get("filings", {}).get("recent", {})
    forms: list[str] = recent.get("form", [])
    # EDGAR lists recent filings newest first; still sort by date to be safe.
    candidates = [i for i, form in enumerate(forms) if form == "10-K"]
    if not candidates:
        raise DownloadError(f"No 10-K found in recent filings for {company.ticker}")
    i = max(candidates, key=lambda idx: recent["filingDate"][idx])

    accession = recent["accessionNumber"][i]
    document = recent["primaryDocument"][i]
    return Filing(
        ticker=company.ticker,
        company=company.name,
        cik=company.cik,
        form="10-K",
        accession_number=accession,
        filing_date=recent["filingDate"][i],
        period_of_report=recent["reportDate"][i],
        primary_document=document,
        url=ARCHIVE_URL.format(
            cik=company.cik, accession=accession.replace("-", ""), document=document
        ),
    )


def download_filings(
    out_dir: Path,
    fetch: Fetcher,
    companies: tuple[Company, ...] = COMPANIES,
    force: bool = False,
) -> list[Filing]:
    """Download the latest 10-K for each company into ``out_dir``.

    Existing files are kept unless ``force`` is true, so reruns are cheap. A
    ``manifest.json`` describing every filing is always rewritten.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    filings: list[Filing] = []
    for company in companies:
        submissions = json.loads(fetch(SUBMISSIONS_URL.format(cik=company.cik)))
        filing = latest_10k(company, submissions)
        target = out_dir / f"{company.ticker.lower()}-10k-{filing.period_of_report}.htm"
        if force or not target.exists():
            target.write_bytes(fetch(filing.url))
        filings.append(_with_local_file(filing, target.name))

    manifest = out_dir / "manifest.json"
    manifest.write_text(json.dumps([asdict(f) for f in filings], indent=2) + "\n")
    return filings


def _with_local_file(filing: Filing, name: str) -> Filing:
    return Filing(**{**asdict(filing), "local_file": name})
