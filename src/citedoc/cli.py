"""Command-line entry point: ``citedoc <command>``."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from citedoc.download import DownloadError, download_filings, make_fetcher, user_agent_from_env

DEFAULT_RAW_DIR = Path("data/raw")


def _cmd_download(args: argparse.Namespace) -> int:
    try:
        fetch = make_fetcher(user_agent_from_env())
        filings = download_filings(args.out, fetch, force=args.force)
    except DownloadError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    for f in filings:
        print(f"{f.ticker:5} {f.form} period {f.period_of_report} -> {args.out / f.local_file}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="citedoc", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    download = sub.add_parser("download", help="download the latest 10-K filings from EDGAR")
    download.add_argument("--out", type=Path, default=DEFAULT_RAW_DIR, help="output folder")
    download.add_argument("--force", action="store_true", help="re-download existing files")
    download.set_defaults(func=_cmd_download)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
