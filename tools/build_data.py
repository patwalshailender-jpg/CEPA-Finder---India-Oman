"""Builds the fixed tables in data/ from the source files.

Run once, offline:  python tools/build_data.py --exports <xls> --old-repo <folder of the current CEPA Finder>
The two tariff schedules (data/oman_tariff_2b.csv, data/india_tariff_2a.csv) were parsed from the official
CEPA annex PDFs; this script cleans the Oman text cells and builds the other tables.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import pandas as pd
import xlrd

DATA = Path(__file__).resolve().parents[1] / "data"


def clean_oman() -> None:
    """Tobacco lines wrap over several rows in the PDF; mark any cut-off cell instead of showing half a sentence."""
    o = pd.read_csv(DATA / "oman_tariff_2b.csv", dtype=str, keep_default_na=False)
    cut = re.compile(r"(with|with minimum|of|charge of|RO\.?)$")
    for col in ("mfn", "modality"):
        bad = o[col].str.startswith("100% ad-valorem") & o[col].str.strip().str.contains(cut)
        o.loc[bad, col] = "100% ad-valorem with a minimum specific charge (see Annex 2B, page " + o.loc[bad, "page"] + ")"
        o[col] = o[col].str.replace(r"\s+\.$", "", regex=True).replace({"5 %": "5%"})
    o.to_csv(DATA / "oman_tariff_2b.csv", index=False)


def top_exports(xls: str) -> None:
    sheet = xlrd.open_workbook(xls).sheet_by_index(0)
    rows = []
    for i in range(sheet.nrows):
        v = sheet.row_values(i)
        try:
            rank = int(float(v[0]))
        except (ValueError, TypeError):
            continue
        code = str(int(float(v[1]))).zfill(8)
        rows.append(dict(rank=rank, hs8_india=code, hs6=code[:6], product=str(v[2]).strip(),
                         fy2425_usd_mn=round(float(v[3] or 0), 2), fy2526_usd_mn=round(float(v[4] or 0), 2),
                         source="Top 100 exports file supplied by the user (report generated 15/12/2026)"))
    assert len(rows) == 100 and [r["rank"] for r in rows] == list(range(1, 101)), "expected ranks 1 to 100"
    pd.DataFrame(rows).to_csv(DATA / "top100_exports.csv", index=False)


def top_imports(repo: Path) -> None:
    m = pd.read_csv(repo / "imports.csv", dtype=str, keep_default_na=False)
    m = m[["rank", "hs6", "product", "fy2425_usd_mn", "fy2526_usd_mn", "notif20_2026", "cepa_bcd_pct", "cepa_aidc_pct"]].copy()
    m["correction"] = ""
    bad = (m["rank"] == "14") & (m["hs6"] == "271320")
    assert bad.sum() == 1
    # 271320 is petroleum bitumen; petroleum coke, not calcined, is 271311 (excluded in Annex 2A).
    m.loc[bad, ["hs6", "notif20_2026", "cepa_bcd_pct", "cepa_aidc_pct"]] = ["271311", "Not listed", "", ""]
    m.loc[bad, "correction"] = "HS code corrected from 271320 (bitumen) to 271311 (petroleum coke, not calcined)"
    m["source"] = "Top 100 imports list carried over from the current app (not re-checked against TradeStat)"
    m.to_csv(DATA / "top100_imports.csv", index=False)


def services(repo: Path) -> None:
    sys.path.insert(0, str(repo))
    import embedded_data as e  # noqa: PLC0415
    for key, name in (("services", "services_oman.csv"), ("services_india", "services_india.csv")):
        df = pd.DataFrame(e.EMBEDDED[key]).fillna("")
        df = df[["group", "sector", "cpc", "mode1", "mode2", "mode3_foreign_equity", "mode4", "note"]]
        df.to_csv(DATA / name, index=False)


# Product specific rules, Annex 3B (also Annexure-B of Notification 48/2026-Customs (N.T.)).
def psr() -> None:
    rows: list[tuple[str, str, str]] = []

    def chapters(spec: str, rule: str, note: str = "") -> None:
        for part in spec.split():
            a, _, b = part.partition("-")
            for c in range(int(a), int(b or a) + 1):
                rows.append((f"{c:02d}", rule, note))

    def codes(spec: str, rule: str, note: str = "") -> None:
        rows.extend((c, rule, note) for c in spec.split())

    chapters("1-8 10 12-14 17 18 22 24", "WO")
    chapters("9 15 25-41 44 46-55 66-72 73 75 78-83 86 88-91 96 97", "CTSH + VA 40%")
    chapters("11 16 19 21 42 43 45 56-65 74 84 85 92-95", "CTH + VA 40%")
    chapters("20 23", "CC + VA 40%")
    chapters("76", "CTH + VA 45%")
    chapters("87", "CTH + VA 45%")
    codes("0306 0307 0308", "VA 35%", "Other than live, fresh or chilled; live, fresh or chilled stay WO")
    codes("080132", "CTSH")
    codes("1302 1704 1803 1804 1805", "CTH + VA 40%")
    codes("1701 1702 1806", "CTSH + VA 40%")
    codes("190110 190120 190190 190211 190219 190531 190540 190590", "(CC except chapter 11) or (CTH + VA 40%)")
    codes("190410", "(CC except chapters 10 and 11) or (CTH + VA 40%)")
    codes("2007 2008 2009 2201 2202 2206 2209 2308 2309", "CTH + VA 40%")
    codes("2207 2208", "WO", "CTH + VA 40% applies only to undenatured ethyl alcohol for medical use")
    codes("400110 400121 400122 400129", "WO")
    codes("5201 5202 5203 5204", "WO")
    codes("540110 540120 540253 540259 540261 540262 540419 540500 540710 540720 540730 540741 540742 540743 540744 "
          "540751 540752 540753 540754 540761 540769 550810 550820 551511 551512 5516", "CTSH + VA 35%")
    codes("7010", "CTSH + VA 30%")
    codes("7102", "CTSH + VA 6%", "Diamonds not mounted or set; value addition on FOB basis")
    codes("7103", "CTSH + VA 20%", "Precious stones other than diamonds; value addition on FOB basis")
    codes("7106", "CTSH + VA 3%", "Value addition on FOB basis")
    codes("710812", "See Annex 3B (certified India/Oman good delivery gold bars)")
    codes("711011 711019", "CTSH + VA 3%", "Value addition on FOB basis")
    codes("711311", "CTSH + VA 3.5% to 6%", "Silver: 3.5% filigree and parts of plain jewellery; 6% studded and other plain articles")
    codes("711319", "CTSH + VA 3.5% to 7%", "Gold/platinum: 3.5% unset and parts; 6% with pearls or stones; 7% with diamonds")
    codes("7118", "CTH + VA 1.5%")
    codes("7206 7207 7208 7209 7210 7211 7212 7213 7214 7215 7216 7217 7218 7219 7220 7221 7222 7223 7224 7225 7226 7227 7228 7229",
          "Melt and pour in the Parties")
    codes("8716", "CTSH + VA 40%")
    pd.DataFrame(rows, columns=["code", "rule", "note"]).drop_duplicates("code", keep="last").sort_values("code").to_csv(DATA / "psr.csv", index=False)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--exports", required=True)
    ap.add_argument("--old-repo", required=True, type=Path)
    a = ap.parse_args()
    clean_oman()
    top_exports(a.exports)
    top_imports(a.old_repo)
    services(a.old_repo)
    psr()
    for f in sorted(DATA.glob("*.csv")):
        print(f.name, len(pd.read_csv(f, dtype=str, keep_default_na=False)))


if __name__ == "__main__":
    main()
