# IntentGuard AI architecture

```text
Typed email or TXT / EML
          |
Size, header and content validation
          |
MIME body selection, HTML text and anchor extraction
          |
Unicode normalization, negation retained
          |
          +-- Word 1–2 and character 3–5 TF-IDF ------+
          |                                           |
          +-- Intent and security analysis -----------+
              Requests, warnings, pressure,           |
              sender, Reply-To and link hosts         |
                                                      v
                                  Combined sparse feature vector
                                                      |
                                   Logistic regression + threshold
                                                      |
                               Classification and review guidance
                                                      |
                           Feature contributions + matched evidence
                                                      |
                  Results, text download, optional SQLite metadata
```

## Inference boundary

The Streamlit UI builds a Mail object. The analyzer validates it and derives the same normalized text and feature dictionary used during training. A loaded pipeline accepts tuples of text and numeric flags. Labels, IDs, parent IDs, scenario, template, style and split are excluded. The baseline drops the flags. The hybrid combines the channels before scoring. There is no second vote or hand-weighted fraud score.

The decision is Phishing when the logistic score reaches the selected threshold. The displayed score is uncalibrated. Each contribution is a nonzero feature value times its fitted coefficient. The intercept plus **all** contributions yields the log-odds. The UI shows only the largest absolute contributions within each channel. Context observations can be visible without a learned coefficient, especially if absent during training. Link mismatches warrant review independently of the score.

High and Low describe the model decision. Review is a display safeguard within 0.10 of the threshold, for a displayed link mismatch, or for a benign verdict with a sensitive or unclear request. This operational band is heuristic. It never changes predicted labels or evaluation counts.

## Data and evaluation

The generator expands 30 fictional families across 11 topics. Each family has five matched pairs. Paired topics share style, sender, subject and reference-link placement. A seeded generator varies reply addresses, with some mismatches on both sides. The authorship is AI-assisted template design and deterministic expansion. The 40 short independent rewrites were also authored by AI. No human editing study was performed.

Families 01–20 train the model, 21–25 select thresholds and 26–30 are held out. The first four pairs of each test family also have rewrites. The separate edited CSV is a subset, never appended a second time. The labels represent the intended action in each fictional scenario. All validation comparisons for near duplicates use character TF-IDF cosine of at least 0.80. These audit vectors are discarded. Classifier vocabularies and inverse document frequencies fit only on training rows.

Both pipelines use liblinear logistic regression, L2 regularization and C=1. Thresholds maximize phishing F1 on the validation split over 0.01–0.99 in steps of 0.01. Ties favor the value nearest 0.50. Accuracy counts correct decisions. Precision counts true phishing among positive predictions. Recall counts detections among actual phishing. F1 is the harmonic mean of precision and recall. FPR and FNR divide false alarms and misses by the actual benign and phishing counts respectively.

The evaluation CLI calls the same analyzer with each loaded model. Timing excludes model loading, reading an upload, database writes and browser rendering. Rewrites and originals are paired, and messages within a family are correlated. Review all errors in the saved CSV. Model changes after inspecting these cases need a fresh independent test set.

## Trust boundaries

Inputs stay in local session memory. HTML is parsed for text and metadata. All evidence and diff fragments are escaped. The app does not request remote email resources. No SPF, DKIM or DMARC checks are performed. SQLite uses bound values and stores only a generated ID, UTC time, label, score, risk, controlled vocabulary intent and indicators, elapsed milliseconds and model version. Downloaded reports omit email text and token contributions. No API or semantic encoder is deployed.

The model loader permits only two fixed file names. It reads each file once and checks the bytes against the manifest before deserialization. A checksum cannot protect against replacement of both artifacts and manifest. Use trusted local files or regenerate from trusted source. Do not expose the prototype on a shared network.
