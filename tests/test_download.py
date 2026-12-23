import json
import ssl
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from citedoc.download import (
    SUBMISSIONS_URL,
    Company,
    DownloadError,
    download_filings,
    latest_10k,
    make_fetcher,
    user_agent_from_env,
)

ACME = Company(ticker="ACME", name="Acme Corp", cik=1234)


def submissions(forms: list[str], dates: list[str], tickers: list[str] | None = None) -> dict:
    n = len(forms)
    return {
        "tickers": tickers if tickers is not None else ["ACME"],
        "filings": {
            "recent": {
                "form": forms,
                "filingDate": dates,
                "reportDate": [f"{d[:4]}-12-31" for d in dates],
                "accessionNumber": [f"0000001234-{d[2:4]}-00000{i}" for i, d in enumerate(dates)],
                "primaryDocument": [f"doc{i}.htm" for i in range(n)],
            }
        },
    }


def test_latest_10k_picks_most_recent_original_10k() -> None:
    subs = submissions(
        forms=["10-Q", "10-K/A", "10-K", "8-K", "10-K"],
        dates=["2026-05-01", "2026-03-01", "2026-02-15", "2026-01-10", "2025-02-14"],
    )
    filing = latest_10k(ACME, subs)
    assert filing.form == "10-K"
    assert filing.filing_date == "2026-02-15"
    assert filing.primary_document == "doc2.htm"
    assert filing.url == (
        "https://www.sec.gov/Archives/edgar/data/1234/000000123426000002/doc2.htm"
    )


def test_latest_10k_does_not_rely_on_list_order() -> None:
    subs = submissions(forms=["10-K", "10-K"], dates=["2024-02-01", "2026-02-01"])
    assert latest_10k(ACME, subs).filing_date == "2026-02-01"


def test_latest_10k_rejects_wrong_company() -> None:
    subs = submissions(forms=["10-K"], dates=["2026-02-01"], tickers=["OTHER"])
    with pytest.raises(DownloadError, match="expected ACME"):
        latest_10k(ACME, subs)


def test_latest_10k_requires_a_10k() -> None:
    subs = submissions(forms=["10-Q", "10-K/A"], dates=["2026-05-01", "2026-03-01"])
    with pytest.raises(DownloadError, match="No 10-K"):
        latest_10k(ACME, subs)


class FakeEdgar:
    """Stands in for the network: serves canned responses and records requests."""

    def __init__(self, subs: dict) -> None:
        self.subs = subs
        self.requests: list[str] = []

    def __call__(self, url: str) -> bytes:
        self.requests.append(url)
        if url == SUBMISSIONS_URL.format(cik=ACME.cik):
            return json.dumps(self.subs).encode()
        return b"<html>10-K body</html>"


def test_download_writes_file_and_manifest(tmp_path: Path) -> None:
    fake = FakeEdgar(submissions(forms=["10-K"], dates=["2026-02-01"]))
    (filing,) = download_filings(tmp_path, fake, companies=(ACME,))

    assert filing.local_file == "acme-10k-2026-12-31.htm"
    assert (tmp_path / filing.local_file).read_bytes() == b"<html>10-K body</html>"
    manifest = json.loads((tmp_path / "manifest.json").read_text())
    assert manifest[0]["accession_number"] == filing.accession_number
    assert manifest[0]["local_file"] == filing.local_file


def test_download_skips_existing_files_unless_forced(tmp_path: Path) -> None:
    fake = FakeEdgar(submissions(forms=["10-K"], dates=["2026-02-01"]))
    download_filings(tmp_path, fake, companies=(ACME,))
    assert len(fake.requests) == 2  # submissions + document

    download_filings(tmp_path, fake, companies=(ACME,))
    assert len(fake.requests) == 3  # submissions only

    download_filings(tmp_path, fake, companies=(ACME,), force=True)
    assert len(fake.requests) == 5


@pytest.mark.parametrize("value", ["", "   ", "no contact here"])
def test_user_agent_requires_contact_email(monkeypatch: pytest.MonkeyPatch, value: str) -> None:
    monkeypatch.setenv("SEC_USER_AGENT", value)
    with pytest.raises(DownloadError, match="SEC_USER_AGENT"):
        user_agent_from_env()


def test_user_agent_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SEC_USER_AGENT", "  CiteDoc test@example.com ")
    assert user_agent_from_env() == "CiteDoc test@example.com"


def test_fetcher_verifies_tls_and_reports_network_errors(monkeypatch: pytest.MonkeyPatch) -> None:
    contexts: list[ssl.SSLContext] = []

    def failing_urlopen(request, timeout, context):
        contexts.append(context)
        raise urllib.error.URLError("network down")

    monkeypatch.setattr(urllib.request, "urlopen", failing_urlopen)
    with pytest.raises(DownloadError, match="network down"):
        make_fetcher("test agent")("https://example.com/x")

    assert contexts[0].verify_mode == ssl.CERT_REQUIRED
    assert contexts[0].check_hostname
    assert contexts[0].cert_store_stats()["x509_ca"] > 0
