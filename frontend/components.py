from html import escape
import sqlite3
import streamlit as st
from config import MODELS
from backend import database
from frontend.art import icon


@st.cache_resource(show_spinner=False,max_entries=2)
def load_model(version):
    from ml.pipeline import load
    return load()


def active():
    try:
        stamps=tuple((MODELS/name).stat().st_mtime_ns for name in ("model_metadata.json","hybrid_model.joblib"))
        return load_model(stamps)
    except Exception:
        return None


def header(title,line):
    st.html(f'<div class="head"><div><h1>{title}</h1><div class="subtitle">{line}</div></div>'
            '</div>')


def panel(key,title):
    st.html(f'<div class="paneltitle">{icon(key,21)}{title}</div>')


def record(*results):
    if st.session_state.get("save_history",True):
        try:
            database.save(*results)
        except (sqlite3.Error,OSError):
            st.warning("Analysis succeeded, but local history could not be saved.")


def verdict(r):
    color = "pressure" if r.risk=="Review" else ("risk" if r.label=="Phishing" else "safe")
    status="Manual review" if r.risk=="Review" else r.risk+" risk"
    st.html(f"""<div class="{color}" role="status">
    <div class="result-heading"><span class="result">{r.label}</span><span class="tag">{status}</span></div>
    <div class="bar"><i style="width:{r.score*100:.3f}%"></i><b style="left:{r.threshold*100:.3f}%"></b></div></div>
    <div class="result-meta"><b>Model score {r.score:.3f}</b><span>Threshold {r.threshold:.2f}</span></div>
    <p class="muted">Hybrid TF-IDF + context &nbsp; · &nbsp; {r.elapsed:.2f} ms</p>
    <div class="overline">Requested action</div><div>{r.intent}</div>""")
    if r.risk=="Review":
        st.warning("Manual review recommended. Check the evidence and verify the sender.")
    if not r.findings:
        st.caption("No matching security indicators.")
    else:
        ordered=sorted(r.findings,key=lambda f:["risk","link","safe","pressure","neutral"].index(f.tone))
        tags = "".join(f'<span class="{f.tone}">{escape(f.name)}</span>' for f in ordered)
        st.html(f'<div class="signal-list">{tags}</div>')
    with st.expander("Why was this email flagged?"):
        st.markdown("**Context and metadata**")
        for f in r.findings:
            quote=escape(f.quote[:350])+("…" if len(f.quote)>350 else "")
            st.html(f'<b>{escape(f.name)}</b><div class="muted">{escape(f.reason)}</div>'+
                    (f'<div class="evidence {f.tone}">{quote}</div>' if quote else ""))
        st.markdown("**Model contributions**")
        st.caption(f"Top terms per channel in log-odds. Positive pushes toward phishing. Negative pushes toward benign. Intercept {r.intercept:+.3f}.")
        scale = max((abs(v) for _,v in r.factors), default=1) or 1
        for name,value in r.factors:
            tone = "risk" if value>0 else "safe"
            st.html(f'<div class="factor {tone}"><i style="width:{abs(value)*100/scale:.2f}%"></i>'
                    f'<b>{value:+.4f}</b><span>{escape(name)}</span></div>')
    with st.expander("What should I do next?",expanded=True):
        st.write(r.recommendation)
    st.caption("Synthetic training only. The score is not a verified fraud probability. Sender identity is unverified.")
