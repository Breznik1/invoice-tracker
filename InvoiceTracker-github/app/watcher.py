import sys
import time
import json
import logging
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

sys.path.insert(0, str(Path(__file__).parent))
from extractor import extract_invoice
from excel_writer import append_invoice

# Paths come from config.json (copy config.example.json -> config.json and edit).
_CFG = Path(__file__).resolve().parent.parent / "config.json"
with open(_CFG, "r", encoding="utf-8") as _f:
    _cfg = json.load(_f)
WATCH_FOLDER = _cfg["watch_folder"]
EXCEL_PATH   = _cfg["excel_path"]
LOG_PATH     = _cfg["log_path"]

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)s  %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger(__name__)


def process_pdf(path: Path):
    log.info(f"Processing: {path.name}")
    try:
        data = extract_invoice(str(path))
        log.info(f"  Invoice #{data.get('invoice_number')} — {data.get('vendor_name')} — ${data.get('balance_due'):,.2f}")
        added = append_invoice(EXCEL_PATH, data)
        if added:
            log.info(f"  Added to Excel.")
        else:
            log.info(f"  Already in tracker — skipped.")
    except Exception as e:
        log.error(f"  Error processing {path.name}: {e}", exc_info=True)


def catchup_scan():
    folder = Path(WATCH_FOLDER)
    pdfs = sorted(folder.glob("*.pdf"), key=lambda p: p.stat().st_mtime)
    if not pdfs:
        log.info("Catch-up scan: no PDFs found.")
        return
    log.info(f"Catch-up scan: checking {len(pdfs)} PDF(s) in folder...")
    for pdf in pdfs:
        process_pdf(pdf)
    log.info("Catch-up scan complete.")


class InvoiceHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory:
            return
        path = Path(event.src_path)
        if path.suffix.lower() != ".pdf":
            return

        log.info(f"New file detected: {path.name}")
        time.sleep(2)  # wait for file to finish copying
        process_pdf(path)


if __name__ == "__main__":
    log.info(f"Invoice Tracker starting — watching: {WATCH_FOLDER}")

    catchup_scan()

    handler = InvoiceHandler()
    observer = Observer()
    observer.schedule(handler, WATCH_FOLDER, recursive=False)
    observer.start()
    log.info("Watcher active. Drop a PDF into the folder to process it. Ctrl+C to stop.")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        log.info("Stopping watcher.")
        observer.stop()
    observer.join()
