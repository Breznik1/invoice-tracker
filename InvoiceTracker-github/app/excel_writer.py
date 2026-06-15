import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from pathlib import Path

HEADERS = [
    "Invoice #", "Vendor", "Invoice Date", "Due Date", "Project",
    "Description", "Hours", "Rate", "Amount", "Balance Due",
    "Status", "Date Paid", "Notes",
]

COL_WIDTHS = [12, 32, 14, 12, 20, 42, 8, 10, 14, 14, 10, 12, 20]

HEADER_FILL = PatternFill("solid", fgColor="1F4E79")
HEADER_FONT = Font(bold=True, color="FFFFFF")
UNPAID_FILL = PatternFill("solid", fgColor="FFF2CC")
PAID_FILL   = PatternFill("solid", fgColor="E2EFDA")

thin = Side(style="thin", color="CCCCCC")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)


def _setup_sheet(ws):
    for col, (header, width) in enumerate(zip(HEADERS, COL_WIDTHS), 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = BORDER
        ws.column_dimensions[get_column_letter(col)].width = width
    ws.row_dimensions[1].height = 20
    ws.freeze_panes = "A2"


def _get_or_create(path: str):
    p = Path(path)
    if p.exists():
        wb = openpyxl.load_workbook(path)
        ws = wb.active
    else:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Invoices"
        _setup_sheet(ws)
    return wb, ws


def invoice_exists(ws, invoice_number: str) -> bool:
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is not None and str(row[0]) == str(invoice_number):
            return True
    return False


def append_invoice(excel_path: str, data: dict) -> bool:
    wb, ws = _get_or_create(excel_path)

    inv_num = str(data.get("invoice_number", ""))
    if invoice_exists(ws, inv_num):
        print(f"  Invoice #{inv_num} already in tracker — skipping.")
        return False

    next_row = ws.max_row + 1
    values = [
        inv_num,
        data.get("vendor_name"),
        data.get("invoice_date"),
        data.get("due_date"),
        data.get("project"),
        data.get("description"),
        data.get("hours"),
        data.get("rate"),
        data.get("amount"),
        data.get("balance_due"),
        "Unpaid",
        None,
        None,
    ]

    fill = UNPAID_FILL
    for col, val in enumerate(values, 1):
        cell = ws.cell(row=next_row, column=col, value=val)
        cell.border = BORDER
        cell.fill = fill
        if col in (7, 8, 9, 10):
            cell.number_format = '"$"#,##0.00'
        if col == 3 or col == 4:
            cell.alignment = Alignment(horizontal="center")

    wb.save(excel_path)
    return True
