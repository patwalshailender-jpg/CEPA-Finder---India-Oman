"""Word files: the invoice generator and the one common preparation template for every document.

No rates or rules are decided here. Invoice particulars follow CGST Rule 46 (exports from India) and
Article 144 of Oman's VAT Executive Regulations (supplies by an Omani taxable person).
"""
from __future__ import annotations

import io
import re

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor

import engine as E

NAVY, GREY, RED = RGBColor(0x0B, 0x1F, 0x3A), RGBColor(0x55, 0x65, 0x75), RGBColor(0xB9, 0x1C, 0x1C)
ENDORSE = {
    "lut": "SUPPLY MEANT FOR EXPORT/SUPPLY TO SEZ UNIT OR SEZ DEVELOPER FOR AUTHORISED OPERATIONS UNDER BOND OR LETTER OF "
           "UNDERTAKING WITHOUT PAYMENT OF INTEGRATED TAX",
    "igst": "SUPPLY MEANT FOR EXPORT/SUPPLY TO SEZ UNIT OR SEZ DEVELOPER FOR AUTHORISED OPERATIONS ON PAYMENT OF INTEGRATED TAX",
}
GSTIN = re.compile(r"\d{2}[A-Z]{5}\d{4}[A-Z][0-9A-Z]{3}")
INVOICE_NO = re.compile(r"[A-Za-z0-9/-]{1,16}")


def _new(landscape: bool = False) -> Document:
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = (Mm(297), Mm(210)) if landscape else (Mm(210), Mm(297))
    if landscape:
        sec.orientation = WD_ORIENT.LANDSCAPE
    sec.left_margin = sec.right_margin = Mm(14)
    sec.top_margin = sec.bottom_margin = Mm(12)
    st = doc.styles["Normal"]
    st.font.name, st.font.size = "Calibri", Pt(9.5)
    st.paragraph_format.space_after = Pt(2)
    return doc


def _para(doc, text: str, size: float = 9.5, bold: bool = False, color=None, center: bool = False, after: float = 2):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.font.size, r.bold = Pt(size), bold
    if color is not None:
        r.font.color.rgb = color
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(after)
    return p


def _shade(cell, fill: str) -> None:
    pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), fill)
    pr.append(shd)


def _table(doc, rows: list[list], widths: list[float], head: bool = False, label_cols: tuple = (), right: tuple = ()):
    """rows of cell texts; a cell may hold several lines separated by newlines."""
    t = doc.add_table(rows=len(rows), cols=len(widths))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            cell = t.cell(i, j)
            cell.width = Mm(widths[j])
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(value))
            r.font.size = Pt(9)
            if head and i == 0:
                r.bold = True
                r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                _shade(cell, "0B1F3A")
            elif j in label_cols:
                r.bold = True
                _shade(cell, "EAF1F8")
            if j in right and not (head and i == 0):
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for j, w in enumerate(widths):
        t.columns[j].width = Mm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t


def _link(paragraph, url: str) -> None:
    rid = paragraph.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    h = OxmlElement("w:hyperlink")
    h.set(qn("r:id"), rid)
    r = OxmlElement("w:r")
    pr = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0563C1")
    under = OxmlElement("w:u")
    under.set(qn("w:val"), "single")
    pr.append(color)
    pr.append(under)
    text = OxmlElement("w:t")
    text.text = url
    r.append(pr)
    r.append(text)
    h.append(r)
    paragraph._p.append(h)


def _bytes(doc) -> bytes:
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


# ------------------------------------------------------------------ one common template for every document
def _template_body(doc, d: dict, ctx: dict) -> None:
    blank = ""
    _para(doc, d["doc_en"], 14, True, NAVY, after=1)
    _para(doc, "Preparation template. It collects the information and is not the official form; the official document is the one "
               f"issued or prescribed by: {d['issued_by']}.", 8.5, color=RED, after=6)
    _para(doc, "1. Reference", 10.5, True, NAVY)
    _table(doc, [["Our reference no.", blank, "Date", blank],
                 ["Direction", ctx["direction"], "HS code", ctx["code"]],
                 ["Country of origin", ctx["origin"], "Destination", ctx["destination"]],
                 ["Issued / filed by", d["issued_by"], "Stage", d["stage"].title()]], [32, 59, 28, 63], label_cols=(0, 2))
    _para(doc, "2. Parties", 10.5, True, NAVY)
    _table(doc, [["", "Exporter / supplier", "Importer / buyer"], ["Name", blank, blank], ["Address", "\n\n", "\n\n"],
                 [f"Tax ID ({ctx['exp_tax']} / {ctx['imp_tax']})", blank, blank], ["Registration / licence no.", blank, blank],
                 ["Contact person, phone, e-mail", blank, blank]], [50, 66, 66], head=True, label_cols=(0,))
    _para(doc, f"3. {'Service' if ctx['service'] else 'Goods and shipment'}", 10.5, True, NAVY)
    if ctx["service"]:
        rows = [["Service sector", ctx["item"]], ["CPC code", ctx["code"]], ["Mode of supply (1 to 4)", blank], ["Contract no. and date", blank],
                ["Contract value and currency", blank], ["Period of service", blank]]
    else:
        rows = [["Description of goods", ctx["item"]], ["Invoice no. and date", blank], ["Quantity and unit", blank], ["Value and currency", blank],
                ["Incoterms", blank], ["Port of loading / discharge", blank], ["Bill of lading / airway bill no.", blank],
                ["Packages, net and gross weight", blank]]
    _table(doc, rows, [62, 120], label_cols=(0,))
    _para(doc, "4. Points specific to this document", 10.5, True, NAVY)
    _table(doc, [["Requirement", d["note_en"] or "Confirm the particulars required with the issuing authority."], ["Our details / attachments", "\n\n\n"]],
           [62, 120], label_cols=(0,))
    if d["status"] == "confirm":
        _para(doc, "Confirm the requirement with the authority before relying on it.", 8.5, color=RED)
    _para(doc, "5. Declaration", 10.5, True, NAVY)
    _para(doc, "I declare that the particulars given above are true and correct.", after=6)
    _table(doc, [["Name", blank, "Designation", blank], ["Signature and stamp", "\n\n", "Place and date", blank]], [32, 59, 28, 63], label_cols=(0, 2))
    if d["source_url"]:
        p = _para(doc, "Source: ", 8.5, True, GREY)
        _link(p, d["source_url"])


def templates_docx(docs: list[dict], ctx: dict) -> bytes:
    """One document per page, all with the same layout."""
    doc = _new()
    for i, d in enumerate(docs):
        if i:
            doc.add_page_break()
        _template_body(doc, d, ctx)
    return _bytes(doc)


def file_name(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_")[:60]


# ------------------------------------------------------------------ invoice
def checks(inv: dict) -> list[tuple[str, bool]]:
    """(particular, present) for the fields the invoice law asks for."""
    india = inv["direction"] == E.IN_OM
    s, b = inv["seller"], inv["buyer"]
    items = inv["items"]
    no = inv["number"].strip()
    out = [("Supplier name and address", bool(s["name"].strip() and s["address"].strip()))]
    if india:
        out.append(("Supplier GSTIN (15 characters)", bool(GSTIN.fullmatch(s["tax_id"].strip().upper()))))
        out.append(("Importer Exporter Code (IEC)", len(s["reg_id"].strip()) == 10))
        out.append(("Invoice number (up to 16 letters, digits, / or -)", bool(INVOICE_NO.fullmatch(no))))
    else:
        out.append(("Supplier Tax Identification Number (VATIN)", bool(s["tax_id"].strip())))
        out.append(("Sequential invoice number", bool(no)))
    out.append(("Invoice date", bool(inv["date"])))
    if not india:
        out.append(("Date of supply", bool(inv["supply_date"])))
        out.append(("Date of payment", bool(inv["payment_date"])))
    out.append(("Buyer name and address", bool(b["name"].strip() and b["address"].strip())))
    if not india:
        out.append(("Buyer tax number (or foreign equivalent)", bool(b["tax_id"].strip())))
    out.append(("At least one item", bool(items)))
    out.append(("Every item has a description", bool(items) and all(i["desc"].strip() for i in items)))
    if india:
        out.append(("Every item has an HSN code", bool(items) and all(len(E.digits(i["hs"])) >= 4 for i in items)))
        out.append(("Every item has a unit", bool(items) and all(i["unit"].strip() for i in items)))
    out.append(("Every item has quantity and price above zero", bool(items) and all(i["qty"] > 0 and i["price"] > 0 for i in items)))
    if india and inv["supply_type"] == "lut":
        out.append(("LUT reference (ARN)", bool(inv["lut_ref"].strip())))
    out.append(("Name of authorised signatory", bool(inv["signatory"].strip())))
    return out


def invoice_docx(inv: dict) -> bytes:
    india = inv["direction"] == E.IN_OM
    proforma = inv["kind"] == "proforma"
    places = 3 if inv["currency"] == "OMR" else 2
    totals = E.invoice_totals(inv["items"], inv["tax_rate"], places)
    money = lambda x: f"{x:,.{places}f}"  # noqa: E731
    unit = lambda x: f"{x:,.{max(places, min(6, -x.normalize().as_tuple().exponent))}f}"  # noqa: E731  unit price keeps its decimals
    cur = inv["currency"]
    s, b = inv["seller"], inv["buyer"]
    missing = [name for name, ok in checks(inv) if not ok]

    doc = _new()
    title = "PRO-FORMA INVOICE" if proforma else "TAX INVOICE" + (" (EXPORT): COMMERCIAL INVOICE CUM PACKING LIST" if india else ": COMMERCIAL INVOICE")
    _para(doc, title, 15, True, NAVY, center=True, after=2)
    if proforma:
        _para(doc, "Quotation only. This is not a tax invoice.", 9, color=GREY, center=True, after=4)
    elif missing:
        _para(doc, "DRAFT: incomplete. Missing: " + "; ".join(missing), 9, True, RED, center=True, after=4)

    tax_label, reg_label = ("GSTIN", "IEC") if india else ("VATIN", "CR no.")
    meta = [f"Invoice no.: {inv['number']}", f"Date of issue: {inv['date']}"]
    if inv["supply_date"]:
        meta.append(f"Date of supply: {inv['supply_date']}")
    if inv["payment_date"]:
        meta.append(f"Date of payment: {inv['payment_date']}")
    if inv["payment_terms"]:
        meta.append(f"Payment terms: {inv['payment_terms']}")
    if inv["irn"] and india and not proforma:
        meta.append(f"IRN: {inv['irn']}")
    meta.append(f"Currency: {cur}")
    _table(doc, [["Supplier / exporter", "Invoice details"],
                 [f"{s['name']}\n{s['address']}\n{tax_label}: {s['tax_id'].upper()}\n{reg_label}: {s['reg_id']}", "\n".join(meta)]], [100, 82], head=True)
    buyer_tax = "VAT / tax no." if india else "GSTIN / tax no."
    _table(doc, [["Buyer (recipient)", "Address of delivery"],
                 [f"{b['name']}\n{b['address']}\n{buyer_tax}: {b['tax_id']}", inv["delivery"].strip() or b["address"]]], [100, 82], head=True)
    origin, dest = ("India", "Oman") if india else ("Oman", "India")
    _table(doc, [["Country of origin", origin, "Country of destination", dest],
                 ["Incoterms", inv["incoterm"], "Mode of transport", inv["mode"]],
                 ["Port of loading", inv["pol"], "Port of discharge", inv["pod"]],
                 ["B/L or AWB no.", inv["transport_ref"], "Packages", inv["packages"]],
                 ["Net weight", inv["net_wt"], "Gross weight", inv["gross_wt"]]], [34, 57, 38, 53], label_cols=(0, 2))

    hs_head = "HSN" if india else "HS code"
    rows = [["#", "Description of goods", hs_head, "Qty", "Unit", f"Unit price", "Value", "Discount", "Taxable value"]]
    for n, (it, ln) in enumerate(zip(inv["items"], totals["lines"]), 1):
        rows.append([n, it["desc"], it["hs"], f"{it['qty']:,.3f}".rstrip("0").rstrip("."), it["unit"], unit(E._d(it["price"])),
                     money(ln["value"]), money(ln["discount"]), money(ln["taxable"])])
    _table(doc, rows, [7, 46, 18, 17, 12, 20, 22, 18, 22], head=True, right=(3, 5, 6, 7, 8))

    tax_name = "IGST" if india else "VAT"
    sums = [["Total consideration before discount", f"{cur} {money(totals['value'])}"], ["Less: discount", f"{cur} {money(totals['discount'])}"],
            ["Taxable value (excluding tax)", f"{cur} {money(totals['taxable'])}"],
            [f"{tax_name} rate", f"{inv['tax_rate']:g}%"], [f"{tax_name} amount", f"{cur} {money(totals['tax'])}"],
            ["Total invoice value", f"{cur} {money(totals['total'])}"]]
    if india and inv["supply_type"] == "igst":
        sums.append(["Payable by buyer (IGST is paid by the exporter)", f"{cur} {money(totals['taxable'])}"])
    if inv["fx"] and cur != inv["local"]:
        local_places = 3 if inv["local"] == "OMR" else 2
        conv = lambda x: f"{inv['local']} {E._d(x) * E._d(inv['fx']):,.{local_places}f}"  # noqa: E731
        sums += [["Exchange rate", f"1 {cur} = {inv['fx']:g} {inv['local']}"], [f"Taxable value in {inv['local']}", conv(totals["taxable"])],
                 [f"{tax_name} in {inv['local']}", conv(totals["tax"])]]
    _table(doc, sums, [110, 72], label_cols=(0,), right=(1,))

    if india:
        _para(doc, f"Place of supply: {dest} (outside India). Reverse charge: No.")
        if not proforma:
            _para(doc, ENDORSE[inv["supply_type"]], 9.5, True, NAVY)
            if inv["supply_type"] == "lut":
                _para(doc, f"LUT ARN: {inv['lut_ref']}")
    elif not proforma:
        if inv["tax_rate"] == 0:
            _para(doc, "Export of goods outside the GCC States: VAT at zero rate (Article 52(1), VAT Law, Royal Decree 121/2020).", bold=True)
    _para(doc, "Preference under the India-Oman CEPA is to be claimed with a Certificate of Origin"
               + (f" no. {inv['coo_no']}." if inv["coo_no"].strip() else " issued by the designated authority of the exporting country."))
    if inv["bank"].strip():
        _para(doc, "Bank details: " + " / ".join(x.strip() for x in inv["bank"].splitlines() if x.strip()))
    _para(doc, "We declare that this invoice shows the actual price of the goods described and that all particulars are true and correct.", after=8)
    _para(doc, f"For {s['name'] or '____________'}", bold=True, after=18)
    _para(doc, f"Signature / digital signature of authorised signatory: {inv['signatory']}")
    return _bytes(doc)
