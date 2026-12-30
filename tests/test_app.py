from streamlit.testing.v1 import AppTest


def test_app_starts():
    app = AppTest.from_file("../src/pollenradar/app.py")
    app.run()

    assert not app.exception


def test_tab_count():
    app = AppTest.from_file("../src/pollenradar/app.py")
    app.run()
    tabs = app.tabs

    assert len(tabs) == 4


def test_tab_labels():
    app = AppTest.from_file("../src/pollenradar/app.py")
    app.run()
    expected = ["Dashboard", "Heute", "Wochenübersicht", "Regionalvergleich"]
    actual = [tab.label for tab in app.tabs]

    assert actual == expected
