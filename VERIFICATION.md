# Verification note (data checked 16 December 2026)

## Checked
| Item | Test | Result |
|---|---|---|
| Oman tariff (Annex 2B, uploaded PDF) | 7,872 lines, serial numbers 1 to 7,872 without gap; two different PDF readers compared | 0 differences |
| Oman zero-duty share | (A + B + C) / 7,872 | 98.08%, equal to the official figure |
| India tariff (Annex 2A) | 12,556 lines; (12,556 − 2,789 excluded) / 12,556 | 77.79%, equal to the official figure |
| Top 100 exports (uploaded file) | Code, name and FY2025-26 value of all 100 rows against the file | 0 differences |
| Top 100 exports against Oman's schedule | Match on 6 digits | 94 immediate, 5 phased (B or C), 1 with no cut (bananas, 25%) |
| Services tables | Cell by cell against the current app's tables (which were read from Annex 8A and 8B) | 0 differences |
| Origin rules (Annex 3B) | Compared with the rules held in the current app for the 200 Top 100 items | Same rules; wording differs on 5 |
| Code and screens | `pytest -q` | 48 tests passed |
| Screen stress test | Top 100 both directions and every service sector, in 3 languages | 1,152 screen runs, no errors |
| Coverage against official figures | PIB states 98.08% (Oman offer) and 77.79% of 12,556 lines (India offer) | Both tables reproduce them |
| Source links | All web links in the app fetched on 16 December 2026 | All responded; a few returned no readable text |
| Eligibility questions | Articles 3.3, 3.5, 3.6, 3.7 (cumulation) and 3.12 read in the official Chapter 3 text | Wording follows the text |
| Re-check: Oman PDF read again | All 7,872 lines, HS codes and categories | No errors found (tobacco lines repeat the full rate: no cut) |
| Re-check: India rows against the annex text | Codes, rates, treatment | Match, except the two marble lines below |
| Top 100 imports, treatment only | Against the current app | All 100 agree |
| India services CPC codes | Looked up in the Annex 8A text | All found |
| Chapter 3 origin tests | Articles 3.4 (wholly obtained), 3.5 (10% de minimis, also for wholly obtained goods) and 3.6 (applies to non-originating materials) read in the official text | Art. 3.6 handling corrected |
| India invoice particulars | CGST Rule 46 on taxinformation.cbic.gov.in, including the export endorsement | Built into the invoice check |
| Oman invoice particulars | VAT Executive Regulations (Decision 53/2021), Articles 143 and 144; VAT Law (RD 121/2020), Article 52(1) on export zero-rating | Unofficial English translations only |
| Word files | India invoice, Oman invoice and templates opened in LibreOffice | Layout checked |

## Changes after user review (16 December 2026)
- Value addition: impossible figures (for example non-originating materials above the price) are now rejected instead of passing.
- Wholly obtained goods are no longer failed on the minimal-operations question (Article 3.6).
- AI explanation removed; AI is used for search words only.
- Check eligibility rebuilt as plain questions with a yes or no result.
- Wholly obtained goods now qualify whatever the product-specific rule (Article 3.3(a)); goods traded unchanged never qualify.
- Value addition: the second method is no longer offered where its threshold would be zero or less (rules with VA 5% or lower).
- Split tariff lines: the line picker now shows the basic rate.
- Documents D16, D18, D20 and D21: a non-official source link replaced with the Oman Customs requirement search; they stay "Confirm with authority".

## Error found in the current app
Oman-to-India Top 100, rank 14 "Petroleum coke not calcined" carried HS 271320 (that is bitumen). Correct code: **271311**, which is **excluded** from concessions in Annex 2A. The current app shows it as phased with 4% duty.

## Not verified — confirm before you rely on it
| Item | Why |
|---|---|
| India tariff text (Annex 2A) | Read from one text copy; no second reading of the PDF |
| Marble 68022120 and 68022190 | No treatment printed beside them; taken from 68022110, whose note mentions three lines |
| 164 India codes repeated (614 lines) | Basic rates differ, treatment is the same; choose the line in the app |
| India tariff source file | The Annex 2A link on the Commerce CEPA page returned "not found" to the fetch tools. The app uses another copy on commerce.gov.in; line count and 77.79% match, but the two were not compared line by line |
| Services commitment wording | Not compared with Annex 8A and 8B |
| Oman-to-India Top 100 ranking and values | Carried over; upload a TradeStat import file to rebuild it |
| Notification 20/2026-Customs rates | Carried over from the current app; not re-read |
| Year-by-year rates for phased lines | The annexes give the period only; the app does not calculate them |
| Documents marked "Confirm with authority" | Secondary source or common practice |
| Tax statements in the duty calculator (VAT, IGST, SWS) | Standard statutory references, not re-fetched for this build |
| Oman VAT provisions | No official English text; confirm against the Arabic original |
| Word templates | Working sheets prepared for this tool; not forms issued by any authority |
| Word invoice | Not an e-invoice (India Rule 48(4); Oman Decision 189/2026 phase-in) |
| Invoice check | Tests that fields are filled and GSTIN / invoice number formats; not that the facts are correct |
| Hindi and Arabic wording | Needs a native speaker |
| Live AI calls (search words only) | Not run here (no key). The app works without a key |

Annex 2B could differ from the tariff Oman applies today. Its basic rates are as on 1 April 2022.
