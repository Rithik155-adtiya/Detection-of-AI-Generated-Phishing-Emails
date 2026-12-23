import streamlit as st

from config import ROOT, VERSION
from frontend import scanner, comparison, history, dataset_explorer, performance, about
from frontend.art import LOGO, landing, backdrop
from frontend.components import active

st.set_page_config(page_title="IntentGuard AI", page_icon=str(ROOT / "frontend" / "shield.png"), layout="wide")
st.html(ROOT / "frontend" / "studio.css")
st.html(ROOT / "frontend" / "motion.css")
s = st.session_state
s.setdefault("screen", "Email Scanner")
s.setdefault("save_history", True)

pages = {
    "Email Scanner": ("document_scanner", scanner),
    "Compare Emails": ("compare_arrows", comparison),
    "Model Performance": ("monitoring", performance),
    "Scan History": ("history", history),
    "Dataset Explorer": ("database", dataset_explorer),
    "How It Works": ("help_outline", about),
}


def navigate(name):
    s.screen = name


model = active()
with st.container(key="mast", horizontal=True, vertical_alignment="center", horizontal_alignment="distribute", wrap=False):
    st.html(LOGO, width="content")
    with st.container(key="dock", horizontal=True, width="content", wrap=False, gap=None):
        for i, (name, (symbol, page)) in enumerate(pages.items()):
            st.button(name, key=f"nav{i}", icon=f":material/{symbol}:",
                      type="primary" if s.screen == name else "secondary",
                      on_click=navigate, args=(name,))
    with st.container(key="tools", horizontal=True, width="content", wrap=False, vertical_alignment="center"):
        st.html(f'<div class="system {"" if model else "offline"}"><i></i>'
                f'{"Model active" if model else "Model unavailable"}</div>', width="content")
        with st.popover("Display settings", key="preferences", icon=":material/tune:"):
            st.markdown("**Display settings**")
            motion = st.pills("Motion", ["Full", "Reduced"], default="Full", required=True, key="motion")
            st.caption("Your system’s reduced motion preference takes priority.")
            st.divider()
            st.caption(f"IntentGuard AI v{VERSION} · Local processing")
            st.write("Hybrid TF-IDF + context" if model else "Model unavailable")

st.html(backdrop(motion, list(pages).index(s.screen)))
# Only this fixed, bundled script is executable. Message rendering stays escaped.
st.html(ROOT / "frontend" / "studio.html", unsafe_allow_javascript=True)
if s.screen == "Email Scanner":
    st.html(landing())
with st.container(key="workspace"):
    pages[s.screen][1].render()
