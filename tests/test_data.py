import json
import pandas as pd
import pytest
from data.generate_dataset import generate
from data.validate_dataset import validate,read
from backend import database as db
from backend.analyzer import analyze,report
from backend.preprocessing import Mail
from ml.pipeline import load,rows
from ml.evaluate import stats
from config import REPORTS


def test_reproducible_dataset():
    df=read()
    pd.testing.assert_frame_equal(df,generate())
    result=validate(df)
    assert result["samples"]==340 and result["edits"]==40
    assert not set(df[df.is_edited].writing_style)&set(df[df.split=="train"].writing_style)


@pytest.mark.parametrize("field,value",[("label","Spam"),("body",""),("sender","a@invalid.test"),
                                         ("body","try https://invalid.test/x"),("split","test")])
def test_invalid_and_leaky_data(field,value):
    df=read()
    df.loc[0,field]=value
    with pytest.raises(ValueError):
        validate(df)


def test_bad_original():
    df=read()
    df.loc[df.is_edited,"original_email_id"]=df.email_id[0]
    with pytest.raises(ValueError):
        validate(df)


def test_duplicate_detection():
    df=read()
    df.loc[0,"body"]=df.body[1]
    with pytest.raises(ValueError,match="Duplicate"):
        validate(df)
    df.loc[0,"body"]=df.body.iloc[-1]+"!"
    with pytest.raises(ValueError,match="Near-duplicate"):
        validate(df)


def test_edited_unseen_style():
    df=read()
    mail=next(rows(df[df.is_edited]))
    assert analyze(mail,load()).label in {"Benign","Phishing"}


@pytest.mark.parametrize("kind",["baseline","hybrid"])
def test_saved_metrics_match_predictions(kind):
    df=pd.read_csv(REPORTS/"predictions.csv")
    subset=df[df.model==kind]
    saved=json.loads((REPORTS/"metrics.json").read_text())[kind]
    assert len(subset)==90 and subset.email_id.is_unique and set(subset.split)=={"test"}
    assert stats(subset)["matrix"]==saved["overall"]["matrix"]
    assert stats(subset[subset.is_edited])["f1"]==saved["edited"]["f1"]


def test_metadata_only_and_deletion(tmp_path,monkeypatch):
    monkeypatch.setenv("INTENTGUARD_DB",str(tmp_path/"records.sqlite"))
    r=analyze(Mail("Please share your password. 918234 SecretCanary",sender="hidden@example.com"),load())
    db.save(r,r)
    records=db.history()
    assert len(records)==2
    for token in (b"SecretCanary",b"918234",b"hidden@example.com"):
        assert token not in db.path().read_bytes()+db.safe_csv(records)+report(r)
    db.delete("' OR 1=1 --")
    assert len(db.history())==2
    db.delete(records.id.iloc[0])
    assert len(db.history())==1
    db.clear()
    assert db.history().empty


def test_csv_injection():
    assert "'=1+2" in db.safe_csv(pd.DataFrame({"value":["=1+2"]})).decode("utf8")
