# Contributing

## Setup

```bash
python3.12 -m venv .venv && source .venv/bin/activate
make install        # installs the package in editable mode with dev tools
make check          # lint + unit tests; run before every commit
```

In GitHub Codespaces the container installs everything on creation.

## Branches and pull requests

- `main` is always releasable: CI is green and the README matches reality.
- Work on a short-lived branch named `<type>/<short-description>`, e.g.
  `feat/chunker`, `fix/page-numbers`, `docs/readme-results`.
- Open a pull request into `main`; merge only when CI passes.
- Keep PRs small: one milestone step per PR where practical.

## Commit messages

We use [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<optional scope>): <imperative summary, max ~72 chars>

<optional body: what changed and why, wrapped at 72>
```

Types: `feat`, `fix`, `docs`, `test`, `refactor`, `chore`, `ci`, `build`, `perf`.

Examples:

```
feat(ingest): add word-based chunker with page-bounded overlap
test(ingest): cover empty pages and overlap edge cases
ci: run ruff and pytest on push and pull request
```

Commit small and often. Each commit should leave the tests passing.

## Code style

- Python 3.11+, type hints on public functions, docstrings on modules and public APIs.
- `ruff` handles lint and formatting (`make format`).
- Unit tests live in `tests/` and must not call the network or the LLM API.

## Secrets and data

- Never commit API keys. Copy `.env.example` to `.env` for local use; `.env` is ignored.
- Never commit raw source documents. `data/` is ignored; use the download script.

## Corrections log

When AI-generated code turns out to be wrong, add an entry to
[docs/CORRECTIONS.md](docs/CORRECTIONS.md). The spec asks for the best examples to
appear in the README.
