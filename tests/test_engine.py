from math import exp
import socket
import pytest
from backend.preprocessing import Mail,parse_upload
from backend.security_features import inspect_mail
from backend.analyzer import analyze,compare,diff_html,report
from frontend.examples import EXAMPLES,PAIRS
from ml.pipeline import load,encode
from config import MAX_TEXT,MAX_UPLOAD


@pytest.fixture(scope="module")
def model():
    return load()


@pytest.mark.parametrize("body",["", " \n  ", "x"*(MAX_TEXT+1), "a\0b"],ids=["empty","blank","size","null"])
def test_invalid_text(body,model):
    with pytest.raises(ValueError):
        analyze(Mail(body),model)


@pytest.mark.parametrize("name,raw",[("bad.eml",b"random input"),("bad.txt",b"\xff"),("test.exe",b"hello"),
                                     ("a.txt",b"\0"),("x.txt",b"x"*(MAX_UPLOAD+1)),("a.eml",b"")], ids=["format","encoding","extension","binary","size","empty"])
def test_bad_upload(name,raw):
    with pytest.raises(ValueError):
        parse_upload(name,raw)


def test_unicode_large_input(model):
    text="సమావేశం — café\n" + "a"*19900
    result=analyze(parse_upload("ok.TXT",text.encode()),model)
    assert 0<=result.score<=1 and result.elapsed>0


def test_html_safe_no_network(monkeypatch,model):
    def fail(*a,**kw):
        raise AssertionError("Network attempted")
    monkeypatch.setattr(socket,"getaddrinfo",fail)
    msg=parse_upload("test.eml",b"""From: QA <qa@example.com>
Subject: Notice
Reply-To: desk@other.example.com
Content-Type: text/html; charset=utf-8

<p>Reminder</p><script>alert(1)</script><a href="https://a.example.com">https://b.example.com</a>""")
    assert "alert" not in msg.body and "<" not in msg.body
    r=analyze(msg,model)
    assert {"Link mismatch","Reply-To mismatch","Different link host"} <= {x.name for x in r.findings}
    assert r.risk=="Review"
    assert "<img" not in diff_html("<img src=x>", "test<script>")
    assert "<script>" not in diff_html("test","<script>")


def test_mime_attachment_ignored():
    msg=parse_upload("mail.eml",b"""From: qa@example.com
Content-Type: multipart/mixed; boundary="qa"

--qa
Content-Type: text/plain

Meeting at noon
--qa
Content-Disposition: attachment; filename=note.txt
Content-Type: text/plain

This is attachment content
--qa--
""")
    assert msg.body.strip()=="Meeting at noon"


def test_no_sender_or_url():
    intent,found,features=inspect_mail(Mail("Our meeting moved to noon."))
    assert not features["Link present"] and "Missing sender" in features
    assert inspect_mail(Mail("hello",sender="??"))[2]["Malformed Sender"]


@pytest.mark.parametrize("text",["Never share your OTP.","Don't share your PIN.","Do not give out your password.",
                                  "Avoid sending login details.","A message that says “send your OTP” is a warning sign.",
                                  'Beware of fake requests like "email your password".'])
def test_context_negation(text):
    intent,_,flags=inspect_mail(Mail(text))
    assert intent=="Security awareness" and not flags["Any sensitive action"]


@pytest.mark.parametrize("text",["Please send your OTP.", "Never share your PIN. But send your password.",
                                  "Share your recovery code.", "Reply with your banking information.",
                                  "Please provide your passport scan.", "Please tell me your PIN.",
                                  "Beware of 'send your OTP'. Please send your password."])
def test_disclosure(text):
    assert inspect_mail(Mail(text))[2]["Any sensitive action"]


def test_pressure_categories():
    _,_,flags=inspect_mail(Mail("Director. Urgent final warning. Account compromised and locked. Keep this secret. Claim your prize."))
    assert {"Authority","Urgency","Repeated pressure","Fear","Threat","Secrecy","Incentive"}<=set(flags)


def test_explanation_reconstructs_score(model):
    score,features,bias=model.score(encode(EXAMPLES[1]))
    assert score==pytest.approx(1/(1+exp(-(bias+sum(value for _,value in features)))))
    assert any(k.startswith("word") for k,_ in features)
    assert any(k.startswith("char") for k,_ in features)
    assert any(k.startswith("context") for k,_ in features)


@pytest.mark.parametrize("example,expected",list(zip(EXAMPLES,["Benign","Phishing","Benign"])))
def test_demonstration_regression(example,expected,model):
    result=analyze(example,model)
    assert result.label==expected
    assert result.model=="hybrid" and result.label.encode() in report(result)


@pytest.mark.parametrize("pair",list(PAIRS.values()))
def test_manual_compare(pair,model):
    a,b,expected=pair
    results=compare(a,b,model)
    assert tuple(x.label for x in results)==expected
    assert b"Classification changed" in report(*results)
    assert "<ins>" in diff_html(a,b) or "<del>" in diff_html(a,b)


def test_no_semantic_dependency(monkeypatch,model):
    import sys
    monkeypatch.setitem(sys.modules,"sentence_transformers",None)
    r=analyze(Mail("Urgent exam update. Room 21, immediately."),model)
    assert r.model=="hybrid" and r.label=="Benign"


def test_artifact_rejected_if_changed(tmp_path,monkeypatch):
    import ml.pipeline as pipeline
    meta=pipeline.MODELS/"model_metadata.json"
    (tmp_path/meta.name).write_bytes(meta.read_bytes())
    (tmp_path/"hybrid_model.joblib").write_bytes(b"invalid")
    monkeypatch.setattr(pipeline,"MODELS",tmp_path)
    with pytest.raises(ValueError,match="Artifact check"):
        pipeline.load()


def test_disguised_binary_text():
    with pytest.raises(ValueError):
        parse_upload("file.txt",b"PK\x03\x04example")


def test_known_signal_without_training_coefficient(model):
    msg=Mail("Check your settings.",links=(("a.example.com","https://b.example.com"),))
    result=analyze(msg,model)
    assert result.risk=="Review"
    assert any(x.name=="Link mismatch" for x in result.findings)
    assert not any("Link mismatch" in key for key,value in result.factors)
