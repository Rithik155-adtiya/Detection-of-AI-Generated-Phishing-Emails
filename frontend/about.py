import streamlit as st
from frontend.components import header
from frontend.art import icon


def render():
    header("How It Works","Explainable AI for Phishing Email Detection")
    with st.container(key="surface"):
        st.caption("ZEITGEIST’26  /  JNTUK  /  CS07")
        st.subheader("What is the sender asking you to do?")
        st.write("Polished writing can carry helpful advice or a deceptive request. IntentGuard looks at the action and its context. It cannot identify who wrote the message.")
        st.html("""<div class="phrases"><div><span class="overline">Protective advice</span>
                <span class="safe">Never</span> share your OTP.</div>
                <div><span class="overline">Direct request</span><span class="risk">Please</span> share your OTP.</div></div>""")
        if st.button("Try this comparison",icon=":material/compare_arrows:"):
            from frontend.examples import PAIRS
            name="Similar words, different action"
            a,b,labels=PAIRS[name]
            st.session_state.update(screen="Compare Emails",pair=name,original=a,edited=b,expect=labels,both=None)
            st.rerun()
    st.subheader("Local analysis pipeline")
    stages=[
        ("mail","Email input","Input validation and preprocessing"),
        ("file","Feature extraction","Word and character TF-IDF, intent and security analysis"),
        ("scan","Combined decision","Logistic regression and validation threshold"),
        ("lock","Explainable results","Evidence, advice and optional metadata history")
    ]
    cards="".join(f'<div>{icon(key)}<b>{title}</b><span class="muted">{line}</span></div>' for key,title,line in stages)
    st.html(f'<div class="flow">{cards}</div>')
    notes=[
        ("How text becomes a decision","The parser reads visible text, normalizes Unicode and keeps negation. TF-IDF gives more weight to distinctive words, word pairs and short character sequences. Logistic regression learns weights for these features and security indicators. A score at or above the validation threshold becomes Phishing."),
        ("Intent and evidence","‘Never share your OTP’ discourages disclosure. ‘Please share your OTP’ requests it. Sentence rules identify such differences. Pressure or a different reply address can matter but cannot prove fraud. Each model contribution is a feature value multiplied by its learned coefficient."),
        ("Training and edited emails","Matched fictional pairs share senders, subjects and styles. All related examples stay together. The model learns from training families, selects a threshold on validation families and is measured on separate test families. We compare each rewrite to its original and its expected label."),
        ("Privacy and controls","Links are never visited. Attachments and scripts are excluded from processing. SQLite stores only metadata if history is enabled. Text is held in the active session. Use fictional inputs, especially on shared machines."),
        ("Limits and next steps","This is a small English synthetic benchmark. Indirect demands, quoted text, obfuscation and unusual formatting can cause mistakes. The review band extends 0.10 on either side of the threshold. We also recommend review for mismatched HTML links or a benign decision with unclear or sensitive intent. No sender authentication or semantic model is active. Future work includes consented independent tests, calibration and a separately evaluated semantic model.")
    ]
    for title,body in notes:
        with st.expander(title):
            st.write(body)
