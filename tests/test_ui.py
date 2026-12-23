from datetime import datetime,timezone
import pytest
from streamlit.testing.v1 import AppTest
from backend import database
from config import ROOT


@pytest.fixture
def app(tmp_path,monkeypatch):
    monkeypatch.setenv("INTENTGUARD_DB",str(tmp_path/"ui.sqlite"))
    at=AppTest.from_file(str(ROOT/"app.py"),default_timeout=45).run()
    assert not at.exception
    return at


def click(app,label):
    next(b for b in app.button if b.label==label).click().run()
    assert not app.exception,app.exception


def test_scan_and_clear(app):
    click(app,"Analyze Email")
    assert app.error
    for choice,y in [("Benign email","Benign"),("Simulated phishing","Phishing"),("Security awareness","Benign")]:
        click(app,choice)
        assert app.session_state["result"] is None
        click(app,"Analyze Email")
        assert app.session_state["result"].label==y
        assert app.get("download_button")
    app.text_area[0].set_value("A new body").run()
    assert app.session_state["result"] is None
    click(app,"Clear")
    assert not app.text_area[0].value and len(database.history())==3


def test_comparison(app):
    click(app,"Compare Emails")
    click(app,"Analyze Both Emails")
    assert app.error
    for pair in app.selectbox[0].options:
        app.selectbox[0].select(pair).run()
        click(app,"Load Sample Pair")
        a,b=[item.value for item in app.text_area]
        click(app,"Analyze Both Emails")
        assert len(app.session_state["both"])==2
        click(app,"Swap Emails")
        assert [t.value for t in app.text_area]==[b,a]
    app.text_area[1].set_value("Please share your password.").run()
    assert not app.session_state["expect"]
    click(app,"Analyze Both Emails")
    assert app.session_state["both"][1].label=="Phishing"
    click(app,"Clear Comparison")
    assert not any(t.value for t in app.text_area)


def test_history_controls(app):
    for label in ["Benign email","Analyze Email","Simulated phishing","Analyze Email","Scan History"]:
        click(app,label)
    assert len(database.history())==2
    app.text_input[0].set_value("Meeting").run()
    assert len(app.dataframe[0].value)==1
    app.text_input[0].set_value("").run()
    app.selectbox[0].select("Phishing").run()
    today=datetime.now(timezone.utc).date()
    app.date_input[0].set_value((today,today)).run()
    assert len(app.dataframe[0].value)==1
    click(app,"Delete selected scan")
    assert len(database.history())==1
    app.checkbox[0].check().run()
    click(app,"Confirm clear history")
    assert database.history().empty
    app.toggle[0].set_value(False).run()
    click(app,"Email Scanner")
    click(app,"Analyze Email")
    assert database.history().empty


def test_dashboard(app):
    click(app,"Model Performance")
    assert len(app.get("plotly_chart"))==2 and len(app.metric)==4
    app.segmented_control[0].set_value("Baseline").run()
    app.radio[0].set_value("Writing style").run()
    assert not app.exception
    click(app,"How It Works")
    assert len(app.expander)==5


def test_dataset_route(app):
    click(app,"Dataset Explorer")
    for dim in ["Style","Split","Original vs edited","Scenario"]:
        app.segmented_control[0].set_value(dim).run()
        assert not app.exception and app.get("plotly_chart")
    app.selectbox[0].select("Benign").run()
    app.selectbox[1].select("train").run()
    app.selectbox[2].select("College").run()
    app.text_input[0].set_value("library").run()
    assert app.warning
    app.selectbox[-1].select_index(1).run()
    click(app,"Load into scanner")
    assert "TRAIN" in app.session_state["origin"] and app.text_area[0].value
    click(app,"Analyze Email")
    assert app.session_state["result"]
