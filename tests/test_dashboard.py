from streamlit.testing.v1 import AppTest


def test_saved_live_switch_and_offline_recovery():
    app = AppTest.from_file("../dashboard.py", default_timeout=15).run()
    assert not app.exception
    app.sidebar.radio[0].set_value("Analysis studio").run()
    app.button[0].click().run()
    assert not app.exception
    saved = app.session_state["report"]
    assert saved.mode == "LIVE_GEMINI" and len(saved.assessments) == 3
    app.button[1].click().run()
    fresh = app.session_state["report"]
    assert fresh.mode == "OFFLINE_EXAMPLE" and len(fresh.assessments) == 15
