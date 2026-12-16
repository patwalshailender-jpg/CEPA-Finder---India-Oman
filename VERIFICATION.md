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
| Code and screens | `pytest -q` | 30 tests passed |
| Re-check: Oman PDF read again | All 7,872 lines, HS codes and categories | No errors found (tobacco lines repeat the full rate: no cut) |
| Re-check: India rows against the annex text | Codes, rates, treatment | Match, except the two marble lines below |
| Top 100 imports, treatment only | Against the current app | All 100 agree |
| India services CPC codes | Looked up in the Annex 8A text | All found |

## Error found in the current app
Oman-to-India Top 100, rank 14 "Petroleum coke not calcined" carried HS 271320 (that is bitumen). Correct code: **271311**, which is **excluded** from concessions in Annex 2A. The current app shows it as phased with 4% duty.

## Not verified — confirm before you rely on it
| Item | Why |
|---|---|
| India tariff text (Annex 2A) | Read from one text copy; no second reading of the PDF |
| Marble 68022120 and 68022190 | No treatment printed beside them; taken from 68022110, whose note mentions three lines |
| 164 India codes listed twice | Basic rates differ, treatment is the same; choose the line in the app |
| Services commitment wording | Not compared with Annex 8A and 8B |
| Oman-to-India Top 100 ranking and values | Carried over; upload a TradeStat import file to rebuild it |
| Notification 20/2026-Customs rates | Carried over from the current app; not re-read |
| Year-by-year rates for phased lines | The annexes give the period only; the app does not calculate them |
| Documents marked "Confirm with authority" | Secondary source or common practice |
| Tax statements (VAT, IGST, SWS) | Standard statutory references, not re-fetched for this build |
| Hindi and Arabic wording | Needs a native speaker |
| Live AI calls | Not run here (no key). The number guard and the fallback without a key are tested |

Annex 2B could differ from the tariff Oman applies today. Its basic rates are as on 1 April 2022.
