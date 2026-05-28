# Penjelajah Akreditasi Perguruan Tinggi Swasta

An interactive data explorer to help prospective students and parents research
accredited **bachelor (S1)** and **applied-bachelor (D4)** study programs at
private universities (*perguruan tinggi swasta*) in Indonesia.

Built as a single self-contained `index.html` (data embedded inline) — no build
step or server required to view, and it deploys to GitHub Pages as-is.

## Features

- **Two ways to explore**
  - **Mulai dari Kampus** — find a campus, see how many programs it offers, its
    accreditation mix, and expand to the full list of study programs.
  - **Mulai dari Program Studi** — pick a program (e.g. *Manajemen*) and compare
    every campus that offers it, ranked best-accreditation first.
- **Search & filters** — by name, province, jenjang (S1/D4), and accreditation
  tier; sortable by size, accreditation, or name.
- **Accreditation at a glance** — color-coded tier pills (Unggul/A → Tidak
  Terakreditasi) and per-group distribution bars.
- **Exact validity dates** — each program shows its accreditation expiry date,
  flagged as valid / expiring soon / expired relative to the data snapshot.
- Editorial visual design per [`VISUAL-GUIDELINES.md`](VISUAL-GUIDELINES.md),
  responsive, and accessible.

## Viewing locally

Because the data is embedded in the HTML, you can simply open `index.html` in a
browser. To serve it over HTTP (closer to the GitHub Pages environment):

```bash
python -m http.server 8123
# then open http://localhost:8123/index.html
```

## Project structure

| File | Tracked | Purpose |
| --- | --- | --- |
| `index.html` | ✅ | The app — self-contained, data embedded. **This is what gets deployed.** |
| `build_data.py` | ✅ | Cleans the source spreadsheet and injects the data into `index.html`. |
| `VISUAL-GUIDELINES.md` | ✅ | Design system the UI follows. |
| `data dashboard swasta.xlsx` | 🚫 (gitignored) | Raw source data. Kept locally; not published. |
| `dataset.json` | 🚫 (gitignored) | Intermediate cleaned data (regenerable). |

## Rebuilding the data

When the source spreadsheet changes, regenerate the embedded dataset:

```bash
pip install pandas openpyxl
python build_data.py
```

`build_data.py` is idempotent — it reads `data dashboard swasta.xlsx`, cleans it,
and rewrites the embedded data inside `index.html`. The cleaning step:

- keeps **one record per (campus, program, jenjang)** — the most recent
  accreditation (de-duplicating repeated/historical SKs);
- normalizes ALL-CAPS program names to title case (preserving wording and
  acronyms like `PGMI`, `PGRA`, `PJJ`);
- encodes everything into a compact lookup-table JSON to keep the file small.

## Data source & caveats

- Source: BAN-PT / LAM accreditation rankings for S1 and D4 study programs at
  private universities (PTKL / *perguruan tinggi kedinasan* excluded).
- **Snapshot: 5 May 2026.** Validity status ("expiring soon" / "expired") is
  computed relative to this date, not the viewer's clock — so the page reads
  consistently no matter when it's opened.
- The data is a point-in-time snapshot and may change. For official decisions,
  verify on the **BAN-PT** website using each program's SK number.

## Deploying to GitHub Pages

Commit the repository and enable GitHub Pages (serving from the repo root or
`/docs`). Since `index.html` is fully self-contained, no further configuration is
needed.
