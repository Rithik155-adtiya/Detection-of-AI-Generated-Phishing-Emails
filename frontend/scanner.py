import streamlit as st
from backend.analyzer import analyze,report
from backend.preprocessing import Mail,parse_upload
from frontend.art import RADAR,icon
from frontend.components import header,panel,record,verdict,active
from frontend.examples import EXAMPLES
from config import MAX_TEXT

s=st.session_state


def reset(mail=Mail(""),origin=""):
    s.update(body=mail.body,subject=mail.subject,sender=mail.sender,reply_to=mail.reply_to,
             origin=origin,links=mail.links,result=None,upload_error="",upload_num=s.get("upload_num",0)+1)


def upload(key):
    file=s.get(key)
    if file is not None:
        try:
            reset(parse_upload(file.name,file.getvalue()),"Imported file · attachments excluded")
        except ValueError as exc:
            s.upload_error=str(exc)
            s.result=None


def modified():
    s.result=None
    s.origin="Edited input" if s.get("origin") else ""
    s.upload_error=""


def changed_body():
    modified()
    s.links=()


def render():
    if "body" not in s:
        reset()
    model=active()
    header("Email Scanner","Paste a message, upload an email file, or try an example.")
    if not model:
        st.error("Model unavailable. Run python -m ml.train with the project environment.")
    with st.container(key="scannerGrid"):
        a,b=st.columns([1.42,1],gap="medium")
    with a:
        with st.container(key="compose"):
            with st.container(key="ctop",horizontal=True,horizontal_alignment="distribute",vertical_alignment="center"):
                panel("mail","Email details")
                with st.popover("Upload file",icon=":material/upload_file:"):
                    key="file"+str(s.upload_num)
                    st.file_uploader("Plain text or email · 256 KiB maximum",["txt","eml"],key=key,on_change=upload,args=(key,),max_upload_size=1)
                    st.caption("Only the message body and selected headers are read. Editing imported text drops hidden links.")
            if s.upload_error:
                st.error(s.upload_error)
            if s.origin:
                st.caption(s.origin)
            one,two=st.columns(2)
            one.text_input("Sender email *(optional)*",key="sender",placeholder="sender@example.com",
                           max_chars=320,on_change=modified,persist_state="session")
            two.text_input("Reply-To *(optional)*",key="reply_to",placeholder="reply@example.com",
                           max_chars=320,on_change=modified,persist_state="session")
            st.text_input("Subject",key="subject",placeholder="Enter email subject",max_chars=300,
                          on_change=modified,persist_state="session")
            st.text_area("Email body",key="body",placeholder="Paste your email content here…",height=228,
                         max_chars=MAX_TEXT,on_change=changed_body,persist_state="session")
            with st.container(key="actions",horizontal=True):
                scan=st.button("Analyze Email",key="analyzeOne",type="primary",icon=":material/document_scanner:",disabled=model is None)
                st.button("Clear",icon=":material/delete_outline:",on_click=reset)
            if scan:
                try:
                    s.result=analyze(Mail(s.body,s.subject,s.sender,s.reply_to,s.links),model)
                    record(s.result)
                except ValueError as exc:
                    s.result=None
                    st.error(str(exc))
        st.html(f'<div class="privacy">{icon("lock",16)} Only scan metadata can be saved. Your email stays on this device.</div>')
    with b:
        with st.container(key="verdict"):
            panel("scan","Analysis results")
            if s.result and model and s.result.version==model.version:
                verdict(s.result)
                st.download_button("Download Analysis Report",report(s.result),"intentguard-analysis.txt",
                                   "text/plain",icon=":material/download:",on_click="ignore",width="stretch")
            elif model:
                st.html(RADAR)
            else:
                st.warning("Waiting for a valid model.")
        with st.container(key="samples",gap="small"):
            panel("file","Try an example")
            for i,(label,symbol) in enumerate([("Benign email","check_circle"),("Simulated phishing","report_problem"),("Security awareness","verified_user")]):
                st.button(label,key=f"example{i}",icon=f":material/{symbol}:",width="stretch",
                          help="Load "+label+" example",on_click=reset,args=(EXAMPLES[i],"Fictional example · "+label))
