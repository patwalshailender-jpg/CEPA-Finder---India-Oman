from pathlib import Path

from streamlit.testing.v1 import AppTest

import docs_word as W
import engine as E
from i18n import IDX, T

APP = str(Path(__file__).resolve().parents[1] / "app.py")


def run(**state):
    at = AppTest.from_file(APP, default_timeout=90)
    for k, v in state.items():
        at.session_state[k] = v
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def page(at):
    return " ".join(m.value for m in at.markdown)


def test_all_languages_directions_and_kinds():
    for lang in ("en", "hi", "ar"):
        for d in ("IN-OM", "OM-IN"):
            for kind in ("goods", "services"):
                at = run(lang=lang, direction=d, kind=kind)
                assert [x.label for x in at.tabs if x.label not in ("Commercial invoice", "Duty and tax calculator")] == list(T["tabs"][IDX[lang]])


def test_type_an_hs_code():
    at = run()
    at.text_input(key="q").input("69072100").run()
    assert not at.exception
    assert "69072100" in page(at) and "Phased to zero over 5 years" in page(at)


def test_unknown_code_shows_no_rate():
    at = run()
    at.text_input(key="q").input("99999999").run()
    assert not at.exception
    assert "Code not found" in page(at) and "Tariff eliminated" not in page(at)


def test_word_search_then_pick():
    at = run()
    at.text_input(key="q").input("basmati rice").run()
    assert not at.exception and "100630" in page(at)


def test_pick_from_top_100_and_switch_direction():
    at = run()
    at.selectbox(key="top_IN-OM").set_value(12).run()
    assert not at.exception and "04072100" in page(at)
    at.radio(key="direction__en").set_value("OM-IN").run()
    assert not at.exception and "270900" in page(at)


def test_mixed_code_needs_a_line():
    at = run(direction="OM-IN", code="271019")
    assert "Differs by tariff line" in page(at)


def test_services_ownership():
    at = run(kind="services")
    assert "Legal services" in page(at)


def test_same_treatment_gives_one_answer_and_no_line_picker():
    at = run()
    oman = E.assess("IN-OM", "27101241")["lines"]
    assert len(oman) == 16 and "All 16 tariff lines under 271012" in page(at)
    assert not [b for b in at.selectbox if str(b.key).startswith("line_")]


def test_different_treatment_keeps_the_picker_and_table():
    at = run(direction="OM-IN", code="271019")
    lines = E.assess("OM-IN", "271019")["lines"]
    assert f"<b>{lines[0]['hs8']}</b>" in page(at)
    assert [b for b in at.selectbox if str(b.key).startswith("line_")]


def test_removed_sections_are_gone():
    at = run()
    text = page(at) + " ".join(x.label for x in at.tabs) + " ".join(x.label for x in at.expander)
    for gone in ("CEPA Passport", "Business hub", "Explain this result", "Official source", "Pro-forma invoice"):
        assert gone not in text


def test_language_change_keeps_the_choice():
    at = run()
    at.radio(key="direction__en").set_value("OM-IN").run()
    at.selectbox(key="lang").set_value("ar").run()
    assert not at.exception
    assert at.radio(key="direction__ar").value == "OM-IN"


def pick(at, name: str, value: str, k: str, lang: str = "en"):
    at.radio(key=f"e_{name}_{k}__{lang}").set_value(value).run()
    return at


def asked(at) -> list[str]:
    return [str(r.key).split("_")[1] for r in at.radio if str(r.key).startswith("e_")]


def test_eligibility_all_local_needs_only_two_questions():
    at, k = run(code="10063020"), "IN-OM_10063020"
    assert asked(at) == ["source"]
    pick(at, "source", "all", k)
    assert asked(at) == ["source", "ship"]
    pick(at, "ship", "direct", k)
    assert not at.exception and "Yes, your goods qualify" in page(at)


def test_eligibility_resold_goods_stop_at_once():
    at, k = run(code="69072100"), "IN-OM_69072100"
    pick(at, "source", "resold", k)
    assert asked(at) == ["source"] and "No, your goods do not qualify" in page(at)


def test_eligibility_manufactured_goods_full_path():
    at, k = run(code="69072100"), "IN-OM_69072100"
    pick(at, "source", "mixed", k)
    pick(at, "work", "made", k)
    pick(at, "shift", "yes", k)
    for name, v in (("price", 100000.0), ("nom", 55000.0)):
        at.number_input(key=f"e_{name}_{k}").set_value(v).run()
    pick(at, "ship", "direct", k)
    assert not at.exception and "Yes, your goods qualify" in page(at) and "45.00%" in page(at)


def test_eligibility_low_value_addition_fails():
    at, k = run(code="69072100"), "IN-OM_69072100"
    pick(at, "source", "mixed", k)
    pick(at, "work", "made", k)
    pick(at, "shift", "yes", k)
    for name, v in (("price", 100000.0), ("nom", 80000.0)):
        at.number_input(key=f"e_{name}_{k}").set_value(v).run()
    assert "No, your goods do not qualify" in page(at) and "ship" not in asked(at)


def test_eligibility_rejects_materials_above_price():
    at, k = run(code="69072100"), "IN-OM_69072100"
    pick(at, "source", "mixed", k)
    pick(at, "work", "made", k)
    pick(at, "shift", "yes", k)
    at.radio(key=f"e_method_{k}__en").set_value("up").run()
    for name, v in (("price", 100000.0), ("om", 10000000.0), ("labour", 1000.0), ("overhead", 1000.0)):
        at.number_input(key=f"e_{name}_{k}").set_value(v).run()
    assert not at.exception
    assert "cannot be more than the price" in page(at) and "10003" not in page(at)


def test_no_second_method_when_its_threshold_would_be_zero_or_less():
    at, k = run(code="71061000"), "IN-OM_71061000"  # CTSH + VA 3%
    pick(at, "source", "mixed", k)
    pick(at, "work", "made", k)
    pick(at, "shift", "yes", k)
    assert not [r for r in at.radio if str(r.key).startswith("e_method_")]
    assert at.number_input(key=f"e_nom_{k}") is not None and not [c for c in at.caption if "-2%" in c.value]
    assert [c for c in at.caption if "At least 3%" in c.value]


def test_eligibility_works_in_hindi_and_arabic():
    for lang in ("hi", "ar"):
        at, k = run(code="10063020", lang=lang), "IN-OM_10063020"
        pick(at, "source", "all", k, lang)
        pick(at, "ship", "direct", k, lang)
        assert not at.exception and "✅" in page(at)


def test_library_search_lists_lines():
    at = run()
    at.text_input(key="lib_hs").input("2710").run()
    assert not at.exception and any("lines" in c.value for c in at.caption)


def _invoice(**kw):
    base = {"direction": "IN-OM", "kind": "commercial", "seller": {"name": "ABC", "address": "Mumbai", "tax_id": "27ABCDE1234F1Z5", "reg_id": "ABCDE1234F"},
            "buyer": {"name": "CFR LLC", "address": "Muscat", "tax_id": "OM1100000000"}, "delivery": "", "number": "EXP/26-27/001", "date": "16/12/2026",
            "supply_date": "", "payment_date": "", "payment_terms": "", "currency": "USD", "local": "INR", "fx": 90.0, "incoterm": "FOB", "pol": "Mundra",
            "pod": "Sohar", "mode": "Sea", "transport_ref": "", "packages": "", "net_wt": "", "gross_wt": "", "coo_no": "",
            "items": [{"desc": "Motor gasoline", "hs": "27101241", "qty": 10.0, "unit": "KL", "price": 800.0, "discount": 0.0}],
            "tax_rate": 0.0, "supply_type": "lut", "lut_ref": "AD2700000000000", "irn": "", "bank": "", "signatory": "A. Person"}
    base.update(kw)
    return base


def _words(data: bytes) -> str:
    import io

    from docx import Document
    d = Document(io.BytesIO(data))
    return "\n".join([p.text for p in d.paragraphs] + [c.text for tb in d.tables for r in tb.rows for c in r.cells])


def test_export_invoice_has_rule_46_particulars():
    inv = _invoice()
    assert all(ok for _, ok in W.checks(inv))
    text = _words(W.invoice_docx(inv))
    for needle in ("TAX INVOICE", "27ABCDE1234F1Z5", "EXP/26-27/001", "27101241", "UNDER BOND OR LETTER OF UNDERTAKING WITHOUT PAYMENT",
                   "Reverse charge: No", "USD 8,000.00", "INR 720,000.00"):
        assert needle in text, needle
    assert "DRAFT" not in text


def test_incomplete_invoice_is_marked_draft():
    inv = _invoice(seller={"name": "", "address": "", "tax_id": "bad", "reg_id": ""})
    assert not all(ok for _, ok in W.checks(inv))
    assert "DRAFT" in _words(W.invoice_docx(inv))


def test_oman_invoice_has_article_144_particulars():
    inv = _invoice(direction="OM-IN", supply_type=None, supply_date="16/12/2026", payment_date="30/12/2026", currency="OMR", local="OMR", fx=None,
                   seller={"name": "Oman Co", "address": "Sohar", "tax_id": "OM1100000001", "reg_id": "1234567"})
    assert all(ok for _, ok in W.checks(inv))
    text = _words(W.invoice_docx(inv))
    for needle in ("TAX INVOICE", "Date of supply", "Date of payment", "OM1100000001", "VAT rate", "OMR 8,000.000", "Article 52(1)"):
        assert needle in text, needle


def test_template_for_every_document():
    docs = E.assess("IN-OM", "27101241")["documents"]
    ctx = {"direction": "India to Oman", "code": "27101241", "item": "Motor gasoline", "service": False, "origin": "India", "destination": "Oman",
           "exp_tax": "GSTIN", "imp_tax": "VATIN"}
    text = _words(W.templates_docx(docs, ctx))
    assert len(docs) == 11 and all(d["doc_en"] in text for d in docs) and "not the official form" in text


def test_split_line_picker_shows_the_usual_rate():
    at = run(direction="OM-IN", code="81126900")  # same code, different rates
    labels = next(b for b in at.selectbox if str(b.key).startswith("line_")).options[1:]
    assert any("5%" in x for x in labels) and any("10%" in x for x in labels)


def test_notification_rates_are_shown():
    for code, needle in [("08041010", "tariff rate quota quantity Up to 2,000"), ("31021000", "31021010, 31021090"),
                         ("29221990", "Aminobutanol"), ("39022000", "Quota is nil"), ("01012910", "BCD 27%"),
                         ("25151210", "CIF value of USD 150"), ("52010020", "52010021")]:
        at = run(direction="OM-IN", code=code)
        assert needle in page(at), (code, needle)


def test_quota_rate_is_used_only_with_authorisation():
    at = run(direction="OM-IN", code="76011010")
    no = next(n for n in at.number_input if str(n.key).startswith("tax_cepa_"))
    assert no.value == next(n for n in at.number_input if str(n.key).startswith("tax_mfn_")).value
    next(c for c in at.checkbox if str(c.key).startswith("tax_trq_")).check()
    at.run()
    assert not at.exception
    assert next(n for n in at.number_input if str(n.key).startswith("tax_cepa_")).value == 6.75


def test_ai_off_is_said_when_nothing_matches(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    at = run()
    at.text_input(key="q").set_value("arroz")
    at.run()
    assert not at.exception and any("AI search is off" in c.value for c in at.caption)
