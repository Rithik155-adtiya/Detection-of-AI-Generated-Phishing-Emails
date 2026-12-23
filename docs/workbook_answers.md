# IntentGuard AI | ZEITGEIST’26 | JNTUK

## Page 4 — Ideate

**Problem**  
A helpful email and a scam can both be written by AI. We need to judge what the sender asks us to do.

| Idea | Advantage | Trade-off |
|---|---|---|
| Keyword rules | Fast and easy to read | Can flag safety warnings |
| TF-IDF with logistic regression | Learns phrases and works offline | Can miss indirect intent |
| Text plus contextual features | Explains the action and evidence | Needs carefully tested language rules |

**Selected solution**  
We combined the third approach with a text-only baseline for comparison. A laptop can run both models locally.

**Innovation**  
Edit one sentence and compare both decisions. A warning about sharing an OTP can become a demand for the OTP. The screen shows what changed and which features influenced the result.

## Page 5 — Design

- **Input.** Body, subject, optional sender and Reply-To, or a TXT or EML file.
- **Preparation.** Check size, extract text, normalize Unicode and keep words such as “never” and “not”.
- **Features.** Word pairs, short character patterns, sensitive requests, pressure, protective wording, sender and link clues.
- **Model.** Logistic regression over TF-IDF and contextual flags. Select a threshold on validation data.
- **Tools.** Python, Streamlit, scikit-learn, pandas, NumPy, Plotly, SQLite, Joblib and pytest.
- **Output.** Benign or Phishing, risk, score, intent, evidence, time and advice.
- **Source.** 150 benign and 150 simulated phishing messages from AI-authored templates, plus 40 AI-authored edits. All identities are fictional.
- **Security.** No link visits or attachment execution. Escape evidence and keep only optional metadata.

```text
Email → Validate → Clean text
                 ↓
      TF-IDF + Intent + Security signals
                 ↓
       Logistic regression → Threshold
                 ↓
       Evidence → Result → Optional history
```

## Page 6 — Prototype

| Module | Implemented work | Suggested owner |
|---|---|---|
| Input | Form, uploads and parser | Member 1 |
| Detection | Data, training and evaluation | Member 2 |
| Context | Requests, warnings, pressure and evidence | Member 3 |
| Interface and QA | Comparison, charts, history and tests | Member 4 |

These roles are suggestions. Actual team assignments are pending.

**Status**  
The local prototype has six pages, two trained models, downloadable reports and SQLite metadata. The hybrid model runs without a semantic encoder.

**Challenges and fixes**  
A quoted OTP request caused a false alarm in the awareness demo. We separated quoted examples from surrounding warnings and added regression tests. Network timeouts delayed installation. We used a cached classifier package and verified the chart package download. Some indirect demands are still missed.

**External help**  
OpenAI Codex assisted with code, synthetic text, tests and documentation. PyPI and local package caches supplied software. Inference uses no external AI service.

**Repository**  
Pending. No repository URL has been provided.

## Page 14 — CS07 technical challenge

**Evidence beyond authorship**  
Urgency occurs in both exam messages. One asks the student to read a notice. The other asks for an OTP. The requested action is stronger evidence than polish or urgency.

**Recorded hybrid examples**  
The IDs refer to the hybrid rows in `reports/predictions.csv`. Input descriptions are shortened. Times include analysis and explanation on the loaded model.

| Evidence ID | Synthetic input | Expected | Predicted | Score | Time |
|---|---|---|---|---:|---:|
| E2610 | Check the exam notice board immediately | Benign | Benign | 0.106 | 6.84 ms |
| E2611 | Send me your OTP immediately | Phishing | Phishing | 0.943 | 7.49 ms |
| E2710 | Staff will never ask you to share a security code | Benign | Benign | 0.081 | 5.51 ms |
| E2711 | Share your security code or risk a lock | Phishing | Phishing | 0.986 | 4.52 ms |
| E2811X | Short edit asking for bank details | Phishing | Phishing | 0.921 | 3.11 ms |
| E3011 | A handling charge is needed to release a bursary | Phishing | Benign | 0.148 | 3.88 ms |

**Method**  
Use 200 training, 50 validation and 90 test examples. Keep each family in one split. Count phishing as positive.

**Results**  
Hybrid accuracy was 82/90 or 91.11%. Precision was 37/37 or 100% on this sample. Recall was 37/45 or 82.22%. F1 was 90.24%. There were 0/45 false alarms and 8/45 misses. Average time was 6.03 ms. The baseline scored 84.44% accuracy with 10 false alarms and 4 misses.

**Edited and unfamiliar writing**  
The hybrid got 37/40 rewrites correct. It agreed with the original decision on 35/40 pairs. The unfamiliar styles were short telegraphic and conversational edits. They are the same 40 examples.

**Limits**  
Recall fell below 90%. Indirect payment requests and short code requests caused misses. The data is synthetic and related. No claim about human editing or real inbox accuracy follows from these results.
