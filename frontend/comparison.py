import streamlit as st
from backend.analyzer import compare,diff_html,report
from frontend.examples import PAIRS
from frontend.components import active,header,verdict,record,panel
from config import MAX_TEXT

s=st.session_state


def fill(mode):
    if mode=="load":
        s.original,s.edited,s.expect=PAIRS[s.pair]
    elif mode=="swap":
        s.original,s.edited=s.edited,s.original
        if s.get("expect"):
            s.expect=s.expect[::-1]
    elif mode=="clear":
        s.original=s.edited=""
        s.expect=None
    else:
        s.expect=None
    s.both=None


def render():
    header("Compare Emails","Compare two versions of a message to see which edits change the risk score.")
    model=active()
    if not model:
        st.error("Hybrid model unavailable. Rebuild the saved model.")
    s.setdefault("pair",list(PAIRS)[1])
    with st.container(key="tray", horizontal=True,vertical_alignment="bottom"):
        st.selectbox("Demonstration",list(PAIRS),key="pair",width=310,persist_state="session")
        st.button("Load Sample Pair",icon=":material/file_copy:",on_click=fill,args=("load",))
        st.button("Swap Emails",key="swapPair",icon=":material/swap_horiz:",on_click=fill,args=("swap",))
        st.button("Clear Comparison",icon=":material/delete_outline:",on_click=fill,args=("clear",))
    for col,key in zip(st.columns(2),["original","edited"]):
        with col, st.container(key=key+"Box"):
            panel("mail" if key=="original" else "scan",key.title()+" email")
            st.text_area(key.title()+" email",label_visibility="collapsed",height=202,max_chars=MAX_TEXT,key=key,on_change=fill,
                         args=("edit",),placeholder="Paste the original message…" if key=="original" else "Paste a revision or change the request…",persist_state="session")
    with st.container(key="pairActions",horizontal=True,vertical_alignment="center"):
        run=st.button("Analyze Both Emails",key="analyzeTwo",type="primary",icon=":material/compare_arrows:",disabled=not model)
        if not run and not s.get("both"):
            st.caption("Try a sample pair or paste two versions. Both are analyzed independently.")
    if run:
        try:
            s.both=compare(s.original,s.edited,model)
            record(*s.both)
        except ValueError as exc:
            s.both=None
            st.error(str(exc))
    if not s.get("both") or not model or s.both[0].version!=model.version:
        return
    a,b=s.both
    same=a.label==b.label
    st.html(f"""<div class="comparison-summary">
        <div><div class="overline">Classification {"unchanged" if same else "changed"}</div>
        <strong>{a.label} &nbsp; → &nbsp; {b.label}</strong></div>
        <div><div class="overline">Model score change</div><strong>{b.score-a.score:+.3f}</strong></div>
        <div><div class="overline">Detected intent</div><strong>{"Unchanged" if a.intent==b.intent else "Changed"}</strong></div>
        </div>""")
    if s.get("expect"):
        correct=sum(r.label==y for r,y in zip(s.both,s.expect))
        st.caption(f"Sample labels {' → '.join(s.expect)} · {correct}/2 predictions match. Manual changes remove these labels.")
    st.html('<div class="delta">'+diff_html(s.original,s.edited)+'</div>')
    st.caption("Red strikethrough marks removals. Green underline marks additions. Long messages use block differences.")
    for col,key,r in zip(st.columns(2),["left","right"],s.both):
        with col,st.container(key=key):
            st.caption("Original" if key=="left" else "Edited")
            verdict(r)
    st.download_button("Download Comparison Report",report(a,b),"intentguard-comparison.txt",
                       "text/plain",icon=":material/download:",on_click="ignore")
