# Three-minute judge presentation

**Before starting**  
Open the local scanner and check the green model status. Use fictional examples only. Keep the performance page and the error rows available for questions. The timing below includes pauses to click.

### 0:00–0:25 | The problem

“An AI assistant can write a perfectly legitimate exam reminder. It can also write a convincing request for private information. Grammar and polish tell us very little about the risk. For CS07, we ask what the sender wants the reader to do.”

### 0:25–0:50 | The design

“IntentGuard AI runs on this laptop. We trained one model on word and character patterns. The second adds signals for requests, warnings, pressure and sender consistency. Logistic regression learns how to combine them. We selected the decision threshold using separate validation families.”

### 0:50–1:30 | Three live scans

Click **Benign email**, then **Analyze Email**. “The club has changed a meeting room. The requested action is to bring notes.”

Click **Simulated phishing**, then **Analyze Email**. Open **Why was this email flagged?** “The sender asks for secrets under time pressure. The reply address also differs. The highlighted passages explain the observations. The signed numbers show what actually moved the model score.”

Click **Security awareness**, then **Analyze Email**. “The same sensitive terms appear in advice against disclosure. Notice the protective context.”

### 1:30–2:10 | Change the meaning

Open **Compare Emails**. Select **Similar words, different action**, click **Load Sample Pair** and **Analyze Both Emails**.

“Never share your OTP. Please share your OTP. A single changed word reverses the request. The text difference and decisions are computed live.”

Replace the right side with “Do not share your OTP.” Analyze again. Invite a judge to change the wording. “Manual edits remove the expected labels. If the result surprises us, we can inspect the evidence.”

### 2:10–2:42 | What we measured

Open **Model Performance**. “The test set contains 90 synthetic messages from five held-out families. The hybrid classified 82 correctly. It raised zero false alarms but missed eight phishing messages. The baseline caught four more threats and raised ten false alarms. We also checked 40 rewrites. Thirty-five kept their original prediction.”

### 2:42–3:00 | Limits and next step

“Indirect requests for money remain difficult. Our 82.22% recall missed the 90% goal. We would next test on independent, consented examples and choose a recall-sensitive threshold using new validation data. A low score never guarantees safety.”

If a live result differs from the script, show the actual score, evidence and limitations. The model cannot establish authorship or sender identity.

## Fifteen likely judge questions

1. **Why are AI-written emails hard to classify?** Both helpful and deceptive messages can be fluent, personalized and grammatically correct.
2. **How is this different from spam filtering?** Spam filtering often targets unwanted bulk mail. This project examines requested actions, even in a single message.
3. **Why logistic regression?** It trains quickly on sparse text and supports direct inspection of feature weights.
4. **What is TF-IDF?** It gives more emphasis to terms that characterize a message and less to terms found throughout the collection.
5. **What is innovative?** A judge can edit the actual message and see how the decision, evidence and model contributions change together.
6. **How do you reduce false positives?** Preserve negation, train with matched benign examples and separate disclosure warnings from direct demands. Measure the trade-off against recall.
7. **How did you prevent leakage?** Group all examples from a template with their edits, audit overlap and fit vocabulary only on training rows. Exclude labels and IDs.
8. **How do you protect secrets?** Inputs stay local. History omits bodies, addresses and feature tokens. Attachments are ignored and destinations are never visited.
9. **How are edits measured?** We check accuracy against the intended label and agreement with the original prediction. A pair can agree and still be wrong.
10. **What if the model is uncertain?** A review message flags near-threshold scores and certain conflicting signals. Verify unusual requests through a known channel.
11. **Will it work offline?** Yes, once dependencies and artifacts are present. The app needs neither a cloud model nor an API key.
12. **How did you evaluate it?** We used 200 training, 50 validation and 90 held-out test messages. We report confusion counts, F1, error rates and measured latency.
13. **What are its limits?** English templates, few independent families, indirect wording and no trusted sender authentication. Zero observed false alarms does not predict zero future errors.
14. **How could it scale?** Expose the analyzer behind an authenticated API, isolate tenants, limit requests, version artifacts and review retention before accepting real messages.
15. **What would you improve first?** Collect independent human examples under consent, broaden indirect requests and run a fresh test after comparing recall-sensitive thresholds and semantic features.
