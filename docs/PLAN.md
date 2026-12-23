# CiteDoc build plan

Source of truth: [the project spec](spec/project-spec.pdf). This file turns it into
milestones and tracks open decisions. Update it as decisions are made.

## Milestones

Each milestone is one or more pull requests into `main`. A milestone is done when its
deliverable can be shown, not when the code exists.

### M0 — Repo foundation
- [x] Repo, Codespaces dev container, `.gitignore`
- [x] Python package skeleton (`src/` layout, `pyproject.toml`)
- [x] Lint + test tooling (ruff, pytest) and a `Makefile`
- [x] CI workflow running lint and unit tests on every push and PR
- [x] Contributing guide (branching, commit messages), corrections log

### M1 — Ingestion and retrieval (spec weekend 1)
- [x] Core data models: `Page`, `Chunk`
- [x] Word-based chunker with overlap that never crosses a page boundary
- [x] **Decision:** document set and companies: NVIDIA, AMD, Intel 10-Ks
- [x] Download script for the chosen documents (`data/` stays out of git)
- [x] First real download (2026-12-23)
- [ ] Text extraction page by page, keeping file, page and section
- [ ] Embedding + vector index (local model, local store)
- [ ] `citedoc search "<question>"` prints top-k chunks with file and page
- [x] README problem statement

### M2 — Answers with citations (spec weekend 2)
- [ ] Prompt + Claude call returning structured output
- [ ] Refusal path ("I can't find that in the documents")
- [ ] Number verification: every number in the answer must appear in a cited chunk
- [ ] FastAPI `POST /ask` returning answer, citations, confidence, latency, cost
- [ ] Query log (question, retrieved chunks, answer) for future test cases

### M3 — Eval suite and CI gate (spec weekend 3)
- [ ] 50–100 hand-written questions (40% numeric, 25% text, 15% comparison, 20% unanswerable)
- [ ] `evals/run_eval.py`: retrieval hit rate, answer accuracy, citation validity,
      refusal accuracy, cost, p50/p95 latency
- [ ] `evals/baseline.json` + CI gate that fails on regression beyond a margin
- [ ] 10-question smoke set on every push; full eval on schedule / relevant changes
- [ ] Spot-check 20 LLM grades by hand and report agreement

### M4 — Polish and publish (spec weekend 4)
- [ ] Plain web page on top of the API
- [ ] Dockerfile, `make ingest / run / eval`
- [ ] Architecture diagram, failure-cases section, design decisions
- [ ] Demo recording or hosted demo, CI badge, finished README

## Open decisions

| # | Decision | Options | Status |
|---|----------|---------|--------|
| 3 | Source format | EDGAR HTML (native) vs. PDF; affects how "page" is defined | Proposed: HTML, split at its page-break markers, citing the printed page number |
| 5 | Embedding model | e.g. `BAAI/bge-small-en-v1.5` or `all-MiniLM-L6-v2` | Proposed: bge-small |
| 6 | Vector store | Chroma vs. FAISS | Proposed: Chroma |
| 7 | Claude model | Check current models and pricing at start of M2 | Later |

## Decided

| Decision | Choice | Why |
|----------|--------|-----|
| Document set | Latest annual 10-K of NVIDIA, AMD and Intel | Checkable numeric answers; AI-relevant industry. Filings are free to access on EDGAR; the companies wrote them, so raw files are not redistributed here |
| Fiscal years | Most recent 10-K per company: NVIDIA FY2026 (ends late Jan 2026), AMD and Intel FY2025 (end Dec 2025) | All three cover roughly calendar 2025. The mismatched fiscal-year labels are a deliberate test of comparison questions |
| SEC `User-Agent` contact | Set per developer in the git-ignored `.env` | The SEC asks for a contact; no personal details in the repo |
| Chunk unit | ~300 words, 50-word overlap, never across pages | Every chunk maps to exactly one page, so a citation is always a single, checkable page |
| Layout | `src/citedoc/` package, `tests/`, `evals/`, `docs/` | Matches the spec; `src/` layout prevents tests importing the working tree by accident |
| Workflow | Feature branches + PRs into `main`, Conventional Commits | Readable history; see [CONTRIBUTING.md](../CONTRIBUTING.md) |
