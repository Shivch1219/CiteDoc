# data/

Source documents and generated artifacts live here but are **not committed**.

| Folder | Contents | Created by |
|--------|----------|------------|
| `raw/` | Downloaded source documents | download script (milestone M1) |
| `processed/` | Extracted pages and chunks | `citedoc ingest` (M1) |
| `index/` | Vector index | `citedoc index` (M1) |

To rebuild everything from scratch, run the download and ingest commands listed in the
top-level README.
