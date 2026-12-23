import sqlite3
from html import escape
import pandas as pd
import streamlit as st
from backend import database as db
from frontend.components import header, panel


def render():
    header("Scan History","Local scan metadata · all timestamps in UTC")
    with st.container(key="tray",horizontal=True,vertical_alignment="center",horizontal_alignment="distribute"):
        st.toggle("Save scan metadata on this device",key="save_history",persist_state="session")
        st.caption("Applies to new scans and comparisons. Email text and addresses are excluded.")
    try:
        df=db.history()
        if df.empty:
            with st.container(key="surface"):
                panel("history","No recorded scans")
                st.write("Analyze an email with history enabled to see its result here.")
                if st.button("Open scanner",icon=":material/arrow_forward:",icon_position="right"):
                    st.session_state.screen="Email Scanner"
                    st.rerun()
            return
        a,b,c=st.columns([1.3,1,1.2])
        search=a.text_input("Search",placeholder="Scan ID, intent or indicator",icon=":material/search:")
        label=b.selectbox("Classification",["All","Benign","Phishing"])
        dates=c.date_input("Date range (UTC)",value=(),format="YYYY-MM-DD")
        filtered=df[df.astype(str).agg(" ".join,axis=1).str.contains(search,case=False,regex=False)]
        if label!="All":
            filtered=filtered[filtered.classification==label]
        if dates:
            days=pd.to_datetime(filtered.timestamp,utc=True).dt.date
            filtered=filtered[days.between(dates[0],dates[-1])]
        st.caption(f"{len(filtered)} matching scans out of {len(df)}")
        if filtered.empty:
            st.info("No scans match these filters. Try another date or search term.")
        if not filtered.empty:
            st.dataframe(filtered[["timestamp","classification","risk","score","intent","latency_ms","id"]],hide_index=True)
            choices=dict(zip(filtered.id,filtered.timestamp.str[:19]+" · "+filtered.classification+" · "+filtered.id.str[:8]))
            key=st.selectbox("Scan details",list(choices),format_func=choices.get)
            row=filtered.loc[filtered.id==key].iloc[0]
            details=[("Classification",row.classification),("Risk",row.risk),("Score",f"{row.score:.3f}"),
                     ("Time",f"{row.latency_ms:.2f} ms"),("Requested action",row.intent),
                     ("Model",row.model),("Recorded (UTC)",row.timestamp),("Scan ID",row.id)]
            fields="".join(f'<div><span class="overline">{label}</span>{escape(str(value))}</div>'
                           for label,value in details)
            tags="".join(f'<span>{escape(ind)}</span>' for ind in row.indicators.split(", ") if ind)
            with st.container(key="details"):
                st.html(f'<div class="record">{fields}</div>')
                st.html('<div class="signal-list">'+(tags or 'No indicators recorded')+'</div>')
            with st.container(horizontal=True):
                st.download_button("Export metadata CSV",db.safe_csv(filtered),"scan-metadata.csv","text/csv",on_click="ignore",icon=":material/download:")
                if st.button("Delete selected scan",icon=":material/delete:"):
                    db.delete(key)
                    st.rerun()
        with st.expander("Clear history"):
            if st.checkbox(f"Delete all {len(df)} scans, including filtered records",key=f"clear_{len(df)}"):
                if st.button("Confirm clear history"):
                    db.clear()
                    st.rerun()
    except (OSError,sqlite3.Error):
        st.error("Unable to access local history. Check write permissions or try again.")
