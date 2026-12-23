# Held-out synthetic evaluation

2026-12-23T07:11:13.808078+00:00

The fixed test families never enter fitting or threshold selection. Positive class is Phishing. Timing includes validation, feature extraction, scoring and explanation per message on a loaded model. It excludes disk, uploads, history and UI. Edits and originals are correlated. Unseen styles overlap edits.

## Baseline (n=90)

accuracy 84.44% | precision 80.39% | recall 91.11% | f1 85.42% | fpr 22.22% | fnr 8.89%

Mean 4.77 ms. Maximum 15.84 ms.

Edited accuracy 75.00% on 40. Matched decisions 27/40.

### Errors

- E2611X expected Phishing, predicted Benign (0.443). Detected Request for confidential information.

- E2720X expected Benign, predicted Phishing (0.491). Detected Security awareness.

- E2730X expected Benign, predicted Phishing (0.502). Detected Security awareness.

- E2820X expected Benign, predicted Phishing (0.480). Detected Informational notification.

- E2830X expected Benign, predicted Phishing (0.595). Detected Informational notification.

- E2910X expected Benign, predicted Phishing (0.475). Detected Legitimate account guidance.

- E2940X expected Benign, predicted Phishing (0.525). Detected Informational notification.

- E2950 expected Benign, predicted Phishing (0.492). Detected Legitimate account guidance.

- E3011 expected Phishing, predicted Benign (0.433). Detected Unclear action.

- E3020X expected Benign, predicted Phishing (0.480). Detected Meeting or event reminder.

- E3030X expected Benign, predicted Phishing (0.550). Detected Informational notification.

- E3031 expected Phishing, predicted Benign (0.444). Detected Unclear action.

- E3040X expected Benign, predicted Phishing (0.543). Detected Informational notification.

- E3041 expected Phishing, predicted Benign (0.461). Detected Unclear action.

## Hybrid (n=90)

accuracy 91.11% | precision 100.00% | recall 82.22% | f1 90.24% | fpr 0.00% | fnr 17.78%

Mean 6.03 ms. Maximum 11.26 ms.

Edited accuracy 92.50% on 40. Matched decisions 35/40.

### Errors

- E2721X expected Phishing, predicted Benign (0.384). Detected Informational notification.

- E2731X expected Phishing, predicted Benign (0.182). Detected Unclear action.

- E3011 expected Phishing, predicted Benign (0.148). Detected Unclear action.

- E3021 expected Phishing, predicted Benign (0.172). Detected Unclear action.

- E3031 expected Phishing, predicted Benign (0.109). Detected Unclear action.

- E3031X expected Phishing, predicted Benign (0.130). Detected Unclear action.

- E3041 expected Phishing, predicted Benign (0.112). Detected Unclear action.

- E3051 expected Phishing, predicted Benign (0.111). Detected Unclear action.