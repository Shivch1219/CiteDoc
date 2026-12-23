# Corrections log

A running record of times AI-generated code or content was wrong, how it was caught,
and what was changed. The best two or three entries go into the README's
"How I built it" section.

| Date | Area | What was wrong | How it was caught | Fix |
|------|------|----------------|-------------------|-----|
| 2026-12-23 | Downloader | HTTPS requests used Python's default CA store, which is empty on python.org macOS builds, so every download failed. Unit tests missed it because they fake the network | First real download failed with `CERTIFICATE_VERIFY_FAILED` | Use certifi's CA bundle (verification stays on); report network errors cleanly; add a test |
| 2026-12-23 | Source format | Claimed EDGAR HTML filings have no real pages | Inspected the downloads: all three have page-break markers and printed page numbers | Propose citing printed pages. The printed number differs from the position in the file (AMD by 3, Intel by 2), so it must be read, not counted |
| 2026-12-23 | Plan | Described 10-K filings as US government records | Re-read the plan while recording the download | Corrected: they are company-authored documents published on EDGAR |
