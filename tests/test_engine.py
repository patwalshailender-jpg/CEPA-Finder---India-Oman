"""Checks the fixed tables against figures published for the agreement, and the rules against the annex."""
import collections

import pytest

import engine as E


def test_oman_schedule_matches_official_share():
    o = E.tables()["oman"]
    assert len(o) == 7872 and o["sno"].astype(int).tolist() == list(range(1, 7873))
    zero = o["modality"].isin(["A", "B", "C"]).sum()
    assert round(zero / len(o) * 100, 2) == 98.08
    assert o["modality"].value_counts()["A"] == 7712


def test_india_schedule_matches_official_share():
    i = E.tables()["india"]
    assert len(i) == 12556
    excluded = (i["modality"] == "EXC").sum()
    assert excluded == 2789
    assert round((len(i) - excluded) / len(i) * 100, 2) == 77.79


def test_top_100_lists():
    for d in (E.IN_OM, E.OM_IN):
        assert len(E.top100(d)) == 100
    assert all(E.assess(E.IN_OM, r.hs8_india)["found"] for r in E.top100(E.IN_OM).itertuples())
    assert all(E.assess(E.OM_IN, r.hs6)["found"] for r in E.top100(E.OM_IN).itertuples())
    mix = collections.Counter(E.assess(E.IN_OM, r.hs8_india)["headline"] for r in E.top100(E.IN_OM).itertuples())
    assert mix == {"free": 94, "phased": 5, "none": 1}


@pytest.mark.parametrize("direction,code,headline", [
    (E.IN_OM, "69072100", "phased"), (E.IN_OM, "04072100", "phased"), (E.IN_OM, "08039010", "none"),
    (E.IN_OM, "10063020", "free"), (E.OM_IN, "271311", "none"), (E.OM_IN, "31021000", "free"), (E.OM_IN, "76011010", "quota"),
])
def test_known_treatments(direction, code, headline):
    assert E.assess(direction, code)["headline"] == headline


def test_unknown_code_gives_nothing():
    a = E.assess(E.IN_OM, "99999999")
    assert not a["found"] and a["headline"] == "notfound" and not a["lines"]


def test_origin_rules():
    for code, rule in [("10063020", "WO"), ("69072100", "CTSH + VA 40%"), ("76011010", "CTH + VA 45%"), ("87032291", "CTH + VA 45%"),
                       ("19059040", "(CC except chapter 11) or (CTH + VA 40%)"), ("54011000", "CTSH + VA 35%"), ("71023100", "CTSH + VA 6%")]:
        assert E.origin_rule(code)["rule"] == rule, code


def test_value_addition():
    assert E.value_addition(100, 60) == 40.0
    assert E.value_addition_build_up(200, 40, 20, 10) == 35.0


def test_origin_decisions():
    base = dict(direct=True, minimal_only=False)
    assert E.check_origin("69072100", shift_done=True, va_percent=40, **base)["result"] == "pass"
    assert E.check_origin("69072100", shift_done=True, va_percent=39.99, **base)["result"] == "fail"
    assert E.check_origin("69072100", shift_done=True, va_percent=35, method="up", **base)["result"] == "pass"
    assert E.check_origin("69072100", shift_done=False, not_shifted_share=9, va_percent=45, **base)["result"] == "pass"
    assert E.check_origin("69072100", va_percent=45, **base)["result"] == "incomplete"
    assert E.check_origin("10063020", wholly_obtained=True, direct=False, minimal_only=False)["result"] == "fail"
    assert E.check_origin("19059040", shift_done=True, **base)["result"] == "manual"
    assert E.check_origin("71061000", shift_done=True, va_percent=2, method="up", **base)["result"] == "manual"


def test_money():
    assert str(E.duty_saving(10000, 5, 0)) == "500.00"
    r = E.landed_india(1000, 10, 0, 10, 18)
    assert (str(r["Basic customs duty"]), str(r["Social welfare surcharge"]), str(r["IGST"]), str(r["Landed cost"])) == ("100.00", "10.00", "199.80", "1309.80")
    assert str(E.landed_oman(1000, 5, 5)["Landed cost"]) == "1102.50"


def test_documents_follow_the_code():
    names = lambda d, c: " | ".join(x["doc_en"] for x in E.assess(d, c)["documents"])  # noqa: E731
    assert "RCAC" in names(E.IN_OM, "10063020") and "RCAC" not in names(E.IN_OM, "69072100")
    assert "TRQ" in names(E.OM_IN, "76011010") and "TRQ" not in names(E.OM_IN, "31021000")
    for d in (E.IN_OM, E.OM_IN):
        for c in ("30049099", "72081000", "08041020"):
            assert "Certificate of Origin" in names(d, c)
    docs = E.tables()["docs"]
    assert (docs.loc[docs["status"] == "official", "source_url"].str.startswith("http")).all()


def test_search():
    assert E.search_text(E.IN_OM, "petroleum coke")[0][0] == "271311"
    assert E.search_text(E.IN_OM, "चावल") and E.search_text(E.IN_OM, "أسمنت")
    assert E.search_text(E.IN_OM, "xyzzy plugh") == []


def test_ownership():
    assert E.ownership_check("Up to 70%", 100) == "fail"
    assert E.ownership_check("Up to 100%", 100) == "pass"
    assert E.ownership_check("Unbound", 10) == "nocommit"


def test_services_tables_equal_the_source_values():
    for name in ("svc_oman", "svc_india"):
        s = E.tables()[name]
        assert (s[["mode1", "mode2", "mode3_foreign_equity", "mode4"]] != "").all().all(), name
    assert E.services(E.IN_OM).iloc[0]["mode1"] == "None"


def test_value_addition_rejects_impossible_figures():
    with pytest.raises(ValueError):
        E.value_addition(100, 101)
    with pytest.raises(ValueError):
        E.value_addition_build_up(100000, 10000000, 1000, 1000)
    with pytest.raises(ValueError):
        E.value_addition(0, 0)


def test_wholly_obtained_goods_need_no_minimal_operations_answer():
    assert E.check_origin("10063020", wholly_obtained=True, direct=True)["result"] == "pass"
    assert E.check_origin("10063020", wholly_obtained=True, direct=True, minimal_only=True)["result"] == "pass"
    assert E.check_origin("10063020", wholly_obtained=False, not_shifted_share=5, direct=True, minimal_only=True)["result"] == "fail"


def test_invoice_totals():
    items = [{"qty": 3, "price": 33.335, "discount": 0}, {"qty": 2, "price": 50, "discount": 10}]
    r = E.invoice_totals(items, 18)
    assert (str(r["value"]), str(r["taxable"]), str(r["tax"]), str(r["total"])) == ("200.01", "190.01", "34.20", "224.21")
    assert str(E.invoice_totals([{"qty": 1, "price": 1.2345, "discount": 0}], 5, 3)["total"]) == "1.297"
    with pytest.raises(ValueError):
        E.invoice_totals([{"qty": 1, "price": 5, "discount": 6}], 0)


def test_wholly_obtained_qualifies_whatever_the_product_rule():
    for code in ("69072100", "72081000", "271012"):
        assert E.check_origin(code, wholly_obtained=True, direct=True)["result"] == "pass", code
    assert E.check_origin("69072100", wholly_obtained=True, direct=False)["result"] == "fail"
    assert E.check_origin("69072100", wholly_obtained=True)["result"] == "incomplete"


def test_goods_traded_unchanged_never_qualify():
    assert E.check_origin("10063020", traded_only=True)["result"] == "fail"


def test_notification_table_matches_the_annex():
    rows = E.tables()["notif"]
    assert rows["table"].value_counts().to_dict() == {"I": 9801, "II": 155, "III": 50}
    # No line that Annex 2A excludes may carry a concession.
    assert not [h for h, m in zip(E.tables()["india"]["hs8"], E.tables()["india"]["modality"]) if m == "EXC" and E.notification(h)]


def test_dates_are_a_quota_line_with_trq_document():
    a = E.assess(E.OM_IN, "08041010")
    assert a["headline"] == "quota" and a["lines"][0]["notif"]["quota_qty"].startswith("Up to 2,000")
    assert any("TRQ" in d["doc_en"] for d in a["documents"])


def test_indian_rates_come_from_the_notification():
    line = lambda c: E.assess(E.OM_IN, c)["lines"][0]  # noqa: E731
    assert line("31021000")["notif"]["aidc"] == 5
    assert line("01012910")["cepa"] == 27
    split = line("29221990")
    assert split["cepa"] is None and {r for _, r in split["notif"]["split"]} == {0.0, 6.0}
    assert line("39022000")["notif"]["quota_qty"] == "NIL"


@pytest.mark.parametrize("word,hs6", [("chicken", "020711"), ("laptop", "847130"), ("toys", "950300"), ("urea", "310210"),
                                      ("diesel", "271019"), ("crude oil", "270900"), ("gold", "710812"), ("shirts", "610510"),
                                      ("car tyres", "401110"), ("mobile phones", "851713")])
def test_everyday_words(word, hs6):
    assert E.search_text(E.IN_OM, word)[0][0] == hs6 and E.search_text(E.OM_IN, word)[0][0] == hs6


def test_textile_de_minimis_by_weight():
    base = dict(direct=True, minimal_only=False, shift_done=False, not_shifted_share=20, va_percent=60)
    assert E.check_origin("61051000", not_shifted_weight=9, **base)["result"] == "pass"
    assert E.check_origin("61051000", not_shifted_weight=10, **base)["result"] == "fail"
    assert E.check_origin("69072100", not_shifted_weight=9, **base)["result"] == "fail"


def test_split_tariff_item_keeps_the_cess():
    n = E.assess(E.OM_IN, "31021000")["lines"][0]["notif"]
    assert n["moved"] == ["31021010", "31021090"] and n["aidc"] == 5
    assert E.assess(E.OM_IN, "52010020")["lines"][0]["notif"] is None  # new items disagree, so nothing is assumed
    assert E.related_items("52010020") == ["52010021", "52010022", "52010023", "52010024", "52010025"]
