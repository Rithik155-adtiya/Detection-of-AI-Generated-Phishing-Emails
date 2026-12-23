import streamlit as st
from config import DATA,digest
from frontend.components import header
from frontend.scanner import reset
from backend.preprocessing import Mail
from backend.database import safe_csv


@st.cache_data(max_entries=2,show_spinner=False)
def dataset(version):
    from data.validate_dataset import read,validate
    df=read()
    return df,validate(df)


def send(row):
    reset(Mail(row.body,row.subject,row.sender,row.reply_to),
          f"{row.email_id} · {row.split.upper()} example · Dataset scans are not independent evaluations.")
    st.session_state.screen="Email Scanner"


def render():
    import plotly.express as px
    header("Dataset Explorer","Inspect the synthetic examples used for development and evaluation.")
    try:
        df,summary=dataset(digest(DATA))
    except (ValueError,OSError,KeyError):
        st.error("Dataset missing or invalid. Run the generator and validator.")
        return
    for col,(label,value) in zip(st.columns(4),[("Total",len(df)),("Benign",sum(df.label=="Benign")),
                                              ("Phishing",sum(df.label=="Phishing")),("Edited",df.is_edited.sum())]):
        col.metric(label,value,border=True)
    st.caption(f"Validation passed · {summary['groups']} disjoint families · {summary['within_group_near_pairs']} similar pairs within families · no cross-family pairs at cosine ≥ 0.80")
    with st.expander("Validation details"):
        st.json(summary)
        st.caption("Checks cover required fields, domains, labels, duplicate bodies, rewrite links, near duplicates and split overlap.")
    with st.container(key="plot"):
        dim=st.segmented_control("Distribution",["Scenario","Style","Split","Original vs edited"],default="Scenario",required=True)
        col={"Scenario":"scenario_id","Style":"writing_style","Split":"split","Original vs edited":"is_edited"}[dim]
        counts=df.groupby([col,"label"]).size().reset_index(name="Emails")
        if col=="is_edited":
            counts[col]=counts[col].map({True:"Edited",False:"Original"})
        fig=px.bar(counts,x=col,y="Emails",color="label",color_discrete_map={"Phishing":"#e89a82","Benign":"#8ebbae"})
        fig.update_layout(height=260,margin=dict(t=10,b=10),xaxis_title=None,legend_title=None)
        st.plotly_chart(fig,config={"displayModeBar":False})
    st.subheader("Browse examples")
    a,b,c,d=st.columns(4)
    query=a.text_input("Search dataset",placeholder="Subject, ID or body",icon=":material/search:")
    view=df[df.astype(str).agg(" ".join,axis=1).str.contains(query,case=False,regex=False)]
    for box,name,field in [(b,"Label","label"),(c,"Split","split"),(d,"Scenario","scenario_id")]:
        selected=box.selectbox(name,["All"]+sorted(df[field].unique()))
        if selected!="All":
            view=view[view[field]==selected]
    st.caption(f"{len(view)} of {len(df)} examples · AI-authored templates and rewrites")
    st.dataframe(view[["email_id","split","label","subject","body","writing_style","template_group"]],hide_index=True,height=250)
    if not len(view):
        st.info("No examples match. Try a different keyword or reset a filter.")
    if len(view):
        code=st.selectbox("Inspect sample",view.email_id.tolist())
        row=view[view.email_id==code].iloc[0]
        with st.container(key="details"):
            st.text(row.subject+"\n"+row.body)
        if row.split=="train":
            st.warning("Training example. Its prediction is not independent evidence of accuracy.")
        st.button("Load into scanner",type="primary",on_click=send,args=(row,),icon=":material/document_scanner:")
    st.download_button("Download synthetic dataset",safe_csv(df),DATA.name,"text/csv",on_click="ignore",icon=":material/download:")
