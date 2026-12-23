import json
import pandas as pd
import streamlit as st
from config import REPORTS,MODELS
from frontend.components import header


def table(rows):
    format_pct=lambda x: f"{x:.1%}" if x is not None else "—"
    return pd.DataFrame([{"Group":name,"n":r["n"],"Actual +":r["positive"],"Actual −":r["negative"],
                          "Predicted +":r["predicted_positive"],
                          **{k.upper() if k in ("f1","fpr","fnr") else k.title():format_pct(r[k])
                             for k in ("accuracy","precision","recall","f1","fpr","fnr")},
                          "Mean ms":round(r["mean_ms"],2)} for name,r in rows.items()])


def render():
    import plotly.express as px
    import plotly.graph_objects as go
    header("Model Performance","Held-out synthetic test results · independent of scan history")
    try:
        report=json.loads((REPORTS/"metrics.json").read_text())
        meta=report["metadata"]
        if meta!=json.loads((MODELS/"model_metadata.json").read_text()):
            st.warning("The saved models changed. Run python -m ml.evaluate to refresh the results.")
            return
        failures=pd.read_csv(REPORTS/"misclassified.csv")
    except (OSError,ValueError,KeyError):
        st.info("Evaluation has not been performed yet.")
        return
    n=meta["split_counts"]
    with st.container(horizontal=True,vertical_alignment="center",horizontal_alignment="distribute"):
        kind=st.segmented_control("Model",["Hybrid","Baseline"],default="Hybrid",required=True,label_visibility="collapsed").lower()
        st.caption(f"Training {n['train']} · Validation {n['validation']} · Test {n['test']} · Evaluated {report['evaluated'][:10]}")
    data=report[kind]
    r=data["overall"]
    for col,key,title,denom in zip(st.columns(4),["accuracy","precision","recall","f1"],["Accuracy","Precision","Recall","F1 score"],
                                   ["n","predicted_positive","positive","n"]):
        col.metric(f"{title} · n={r[denom]}",f"{r[key]:.1%}" if r[key]!=None else "—",border=True)
    st.caption(f"Operating threshold {meta['models'][kind]['threshold']:.2f} · {meta['selection']}. Positive class is phishing.")
    targets=[]
    for name,passed in [(f"Recall ≥ 90% · {r['recall']:.1%} of {r['positive']} phishing",r["recall"]>=.9),
                        (f"False positive rate < 5% · {r['fpr']:.1%} of {r['negative']} benign",r["fpr"]<.05),
                        (f"Within 5 s · max {r['max_ms']:.2f} ms, mean {r['mean_ms']:.2f} ms over {r['n']} scans",r["max_ms"]<=5000)]:
        tone="safe" if passed else "pressure"
        targets.append(f'<div class="line-item"><span class="tag {tone}">{"Met" if passed else "Missed"}</span><span>{name}</span></div>')
    st.html('<div class="targets"><strong>Project targets</strong>'+"".join(targets)+'</div>')
    a,b=st.columns([1,1.2])
    with a, st.container(key="plotA"):
        st.markdown(f"**Confusion matrix · n={r['n']}**")
        labels=["Benign","Phishing"]
        fig=go.Figure(go.Heatmap(z=r["matrix"],x=labels,y=labels,colorscale=["#252321","#906831"],
                                 texttemplate="%{z}",showscale=False,hovertemplate="Actual %{y}<br>Predicted %{x} · %{z}<extra></extra>"))
        fig.update_layout(height=275,margin=dict(t=12,b=10),xaxis_title="Prediction",yaxis_title="Actual",yaxis_autorange="reversed")
        fig.update_layout(font_family="Segoe UI",font_size=13)
        st.plotly_chart(fig,config={"displayModeBar":False})
    with b, st.container(key="plotB"):
        st.markdown(f"**Model comparison · n={r['n']} each**")
        values=[dict(model=m.title(),metric=k.title(),score=report[m]["overall"][k]) for m in ("baseline","hybrid") for k in ["accuracy","precision","recall","f1"]]
        fig=px.bar(values,x="metric",y="score",color="model",barmode="group",color_discrete_sequence=["#8ebbae","#e8c68a"])
        fig.update_layout(height=275,margin=dict(t=12,b=10),yaxis_tickformat=".0%",xaxis_title=None,yaxis_title=None,legend_title=None,legend_orientation="h")
        fig.update_layout(font_family="Segoe UI",font_size=13)
        st.plotly_chart(fig,config={"displayModeBar":False})
    st.dataframe(table({m.title():report[m]["overall"] for m in ["baseline","hybrid"]}),hide_index=True)
    st.subheader("Consistency after editing")
    st.write(f"{data['consistent']}/{data['edited']['n']} edits preserved the original prediction. Agreement can include incorrect decisions.")
    st.dataframe(table({k.title():data[k] for k in ["original","edited","unfamiliar"]}),hide_index=True)
    st.caption("Unseen styles coincide with the edited subset. These are paired observations, not independent samples.")
    dim=st.radio("Breakdown",["Scenario","Writing style"],horizontal=True)
    st.dataframe(table(data["categories" if dim=="Scenario" else "styles"]),hide_index=True)
    wrong=failures[failures.model==kind]
    st.subheader(f"Misclassified examples · {len(wrong)}/{r['n']}")
    if len(wrong):
        st.dataframe(wrong[["email_id","label","predicted","score","body","detected_intent","evidence"]],hide_index=True)
    else:
        st.caption("No errors recorded on this small synthetic split. Real-world performance is unknown.")
