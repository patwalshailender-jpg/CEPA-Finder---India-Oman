from pathlib import Path

from streamlit.testing.v1 import AppTest

import engine as E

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
                assert len(at.tabs) == 9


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


def test_all_lines_shows_every_line_then_one_when_picked():
    at = run()
    oman = E.assess("IN-OM", "27101241")["lines"]
    assert len(oman) == 16 and all(f"<b>{l['hs8']}</b>" in page(at) for l in oman)
    box = at.selectbox(key="line_IN-OM_27101241__en")
    box.set_value(oman[2]["sno"]).run()
    assert not at.exception
    assert f"<b>{oman[2]['hs8']}</b>" in page(at) and f"<b>{oman[5]['hs8']}</b>" not in page(at)


def test_language_change_keeps_the_choice():
    at = run()
    at.radio(key="direction__en").set_value("OM-IN").run()
    at.selectbox(key="lang").set_value("ar").run()
    assert not at.exception
    assert at.radio(key="direction__ar").value == "OM-IN"


def test_eligibility_rice_wholly_obtained():
    at = run(code="10063020")
    for name in ("e_direct", "e_min", "e_wo"):
        r = at.radio(key=f"{name}_IN-OM_10063020__en")
        r.set_value("n" if name == "e_min" else "y").run()
    assert "Meets the origin tests answered" in page(at)
