# InvoiceTracker

Drop an invoice PDF into a folder and it gets read by Claude and logged to an Excel tracker automatically — no manual data entry. Built for construction/real-estate invoices but works for any vendor invoice.

## How it works

1. A folder watcher (`watchdog`) detects new PDFs in your invoice folder.
2. Each PDF is sent to **Claude** (`claude-opus-4-8`), which extracts invoice fields as JSON — invoice #, vendor, dates, project, description, hours/rate, amount, balance due.
3. A formatted row is appended to your Excel tracker (`openpyxl`), with duplicate invoice numbers skipped.

Runs locally on a watched folder. On restart it catches up on any PDFs added while it was off — nothing is missed.

## Setup

```powershell
copy config.example.json config.json   # then edit the 3 paths
setx ANTHROPIC_API_KEY "sk-ant-..."     # then open a new shell
.\run.ps1                                # creates the venv on first run
```

Drop a PDF into the watched folder; a row appears in the tracker. See `HOW TO RUN.txt` for details.

## Configuration

| Setting | Where | What |
|---|---|---|
| `ANTHROPIC_API_KEY` | env var | Your Anthropic API key |
| `watch_folder` / `excel_path` / `log_path` | `config.json` | Folder to watch, and where to write the tracker + log |

## Layout

```
app/
  watcher.py      # folder watcher + catch-up scan
  extractor.py    # Claude PDF -> JSON invoice extraction
  excel_writer.py # appends a formatted row to the Excel tracker
config.example.json
run.ps1, requirements.txt, HOW TO RUN.txt
```

## Privacy

Invoice PDFs, the tracker `.xlsx`, the `.log`, and your `config.json` are git-ignored — don't commit real invoice data or vendor information.

## License

MIT
