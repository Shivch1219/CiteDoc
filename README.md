# CiteDoc

A question-answering agent over the annual reports (10-K filings) of NVIDIA, AMD and Intel that cites the exact
passage behind every answer, declines when the documents don't cover the question, and
ships with a scored eval suite and a CI gate that fails when answer quality drops.

> **Status:** early development: milestone M1 (ingestion and retrieval).
> See [docs/PLAN.md](docs/PLAN.md) for the roadmap and open decisions.

## Why this exists

An answer you cannot check is not useful. Most document chatbots produce fluent text
with no way to tell which parts came from the source and which were invented. CiteDoc
ties every claim to a specific file and page, verifies that every number in an answer
appears in the passage it cites, and measures all of this with a fixed test set, so
quality is a number that is tracked rather than a feeling.

## What it does (target)

- Answers in 2–4 sentences with a citation (file, page or section) for each claim
- Says "I can't find that in the documents" instead of guessing
- Verifies every number in the answer against its cited source
- Returns structured JSON (answer, citations, confidence, latency, cost) from an API
- Reports retrieval hit rate, answer accuracy, citation validity, refusal accuracy,
  cost and latency from an eval suite that runs in CI

## Pipeline

```
documents → ingest (page-aware text + chunks) → embed + index → retrieve top-k
          → generate (Claude, answer only from chunks) → verify numbers → JSON + log
```

## Development

Open in GitHub Codespaces (**Code → Codespaces → Create codespace on main**), or locally:

```bash
python3.12 -m venv .venv && source .venv/bin/activate
make install
make check
```

To fetch the source documents (latest 10-Ks for NVIDIA, AMD and Intel from SEC EDGAR),
copy `.env.example` to `.env`, set `SEC_USER_AGENT` to a name and contact email, then:

```bash
make download        # saves to data/raw/ with a manifest.json of sources
```

`make help` lists all commands. See [CONTRIBUTING.md](CONTRIBUTING.md) for branch,
commit and code conventions.

## Project docs

- [docs/spec/project-spec.pdf](docs/spec/project-spec.pdf): original project spec
- [docs/PLAN.md](docs/PLAN.md): milestones and decisions
- [docs/CORRECTIONS.md](docs/CORRECTIONS.md): log of AI-generated mistakes and fixes
