# CEPA Finder · India ⇄ Oman

Check CEPA duty treatment, origin rule and documents for any HS code, and services commitments, in both directions. Includes an interactive origin check, Word document templates, a commercial invoice and a CEPA library. Screens in English, Hindi, Arabic; templates and invoice in English.

**AI only searches. Rates, eligibility and documents come from fixed tables and rules.**

## Run it
```
pip install -r requirements.txt
streamlit run app.py
```

## Put it on GitHub and Streamlit Cloud
1. github.com → **New repository** (for example `cepa-finder-v2`). Keep your current app repository unchanged.
2. **Add file → Upload files** → open the unzipped `cepa_finder` folder, select everything and **drag** it onto the page (the "choose your files" button skips folders) → **Commit**. Check that `data/` appears in the file list.
3. If `.streamlit` did not upload: **Add file → Create new file** → name it `.streamlit/config.toml` → paste the content.
4. share.streamlit.io → **Create app** → choose the repository, branch `main`, file `app.py`.
5. Optional AI: get a key at aistudio.google.com (**Get API key**). In Streamlit: **App settings → Secrets**:
   ```
   GEMINI_API_KEY = "your-key"
   ```
   Never commit the key. The app works fully without it, except AI search help (turning product words in any language into tariff words).

## Files
| File | Purpose |
|---|---|
| `app.py` | Screens (7 tabs) |
| `engine.py` | All rates, origin rules, documents, calculations. No AI, no network |
| `ai.py` | Gemini: search words only, with guardrails |
| `docs_word.py` | Word templates and commercial invoice |
| `i18n.py`, `style.py`, `theme.py` | Languages and look and feel |
| `data/` | Fixed tables |
| `tools/build_docs.py` | Edit document rules, then run it |
| `tools/build_data.py` | Rebuild Top 100, services and origin rules (needs `xlrd` and the old repo) |
| `tests/` | `pip install pytest` then `pytest -q` |
| `prompts/AI_STUDIO_PROMPTS.md` | Prompts for Google AI Studio and the demo script |
| `VERIFICATION.md` | What was checked and what was not |

The templates are working sheets, not official forms. The Word invoice is not an e-invoice (IRN in India, e-invoicing in Oman).

Demonstration tool. Not legal, tax or customs advice.
