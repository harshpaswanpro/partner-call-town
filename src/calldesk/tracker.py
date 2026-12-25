"""An Excel call list with a follow-up tracker. The summary uses live formulas."""
from __future__ import annotations

from pathlib import Path

from .scripts import OPENING, SCRIPTS
from .topics import TOPICS

HEAD = ["Order", "Property", "Country", "Type", "Reviews", "Topic to discuss", "Complaints on it", "Opening line", "Question to ask", "Action to agree",
        "Status", "Called on", "Spoke to", "Action agreed", "Check back on", "Reviews since", "Complaints since", "Rate before", "Rate since"]
STATUS = ["To call", "No answer", "Agreed", "Done", "Not interested"]


def write(planned: list[dict], path: Path, caller: str = "[your name]") -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation

    wb = Workbook()
    ws = wb.active
    ws.title = "Calls"
    ws.append(HEAD)
    for i, x in enumerate(planned, 1):
        r, t, n = x["row"], x["topic"], i + 1
        name, hits = TOPICS[t][0], x["row"][f"{t}_learn"]
        line = OPENING.format(caller=caller, complaints=hits, reviews=r["learn"], topic=name.lower() if name != "Wi-Fi" else name)
        ws.append([i, r["property"], r["country"], r["kind"], r["learn"], name, hits, line, SCRIPTS[t][0], SCRIPTS[t][1], STATUS[0], None, None, None, None, None, None,
                   f'=IF(E{n}=0,"",G{n}/E{n})', f'=IF(OR(P{n}="",P{n}=0),"",Q{n}/P{n})'])
    last = len(planned) + 1
    navy, pale = PatternFill("solid", fgColor="14213F"), PatternFill("solid", fgColor="FFF3D9")
    for c in ws[1]:
        c.font, c.fill, c.alignment = Font(bold=True, color="FFFFFF"), navy, Alignment(wrap_text=True, vertical="center")
    for col, w in zip(range(1, len(HEAD) + 1), (7, 11, 18, 14, 9, 20, 12, 52, 40, 46, 14, 12, 16, 30, 13, 10, 12, 9, 9), strict=True):
        ws.column_dimensions[get_column_letter(col)].width = w
    for row in ws.iter_rows(min_row=2, max_row=last):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
            if 11 <= c.column <= 17:
                c.fill = pale
            if c.column in (12, 15):
                c.number_format = "dd mmm yyyy"
            if c.column >= 18:
                c.number_format = "0.0%"
    pick = DataValidation(type="list", formula1='"' + ",".join(STATUS) + '"', allow_blank=False)
    ws.add_data_validation(pick)
    pick.add(f"K2:K{last}")
    ws.freeze_panes, ws.auto_filter.ref = "C2", f"A1:{get_column_letter(len(HEAD))}{last}"

    s = wb.create_sheet("Summary")
    rows = [("Calls planned", f"=COUNTA(Calls!B2:B{last})", "0")]
    rows += [(k, f'=COUNTIF(Calls!K2:K{last},"{k}")', "0") for k in STATUS]
    rows += [
        ("Partners reached", "=B4+B5+B6", "0"),
        ("Agreed or done, out of those reached", '=IF(B7=0,"",(B4+B5)/B7)', "0%"),
        ("Follow-ups overdue", f'=COUNTIFS(Calls!O2:O{last},"<"&TODAY(),Calls!K2:K{last},"Agreed")', "0"),
        ("Complaint rate before, partners with new reviews", f'=IF(SUM(Calls!P2:P{last})=0,"",SUMIF(Calls!P2:P{last},">0",Calls!G2:G{last})/SUMIF(Calls!P2:P{last},">0",Calls!E2:E{last}))', "0.0%"),
        ("Complaint rate since the call", f'=IF(SUM(Calls!P2:P{last})=0,"",SUM(Calls!Q2:Q{last})/SUM(Calls!P2:P{last}))', "0.0%"),
    ]
    for a, b, f in rows:
        s.append([a, b])
        s.cell(s.max_row, 2).number_format = f
    s.append([])
    s.append(["A falling rate is not proof that the call worked. Partners were chosen for a high rate, and high rates tend to fall on their own. Compare with partners you did not call."])
    s.column_dimensions["A"].width, s.column_dimensions["B"].width = 52, 14
    s.cell(s.max_row, 1).alignment = Alignment(wrap_text=True, vertical="top")
    s.row_dimensions[s.max_row].height = 62

    q = wb.create_sheet("Scripts")
    q.append(["Topic", "Question to ask", "Action to agree", "How the partner can check it"])
    for t, v in SCRIPTS.items():
        q.append([TOPICS[t][0], *v])
    for c in q[1]:
        c.font, c.fill = Font(bold=True, color="FFFFFF"), navy
    for col, w in zip("ABCD", (22, 52, 58, 48), strict=True):
        q.column_dimensions[col].width = w
    for row in q.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)
