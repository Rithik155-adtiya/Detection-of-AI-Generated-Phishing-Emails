# Verification record

The recorded run used Python 3.11.9 on Windows. The launcher passed its preparation checks with preinstalled and project-local dependencies. A new, fully isolated install on a second laptop has not been tested.

- Dataset validation passed on 340 rows and 30 families. The balanced test split includes 40 paired rewrites.
- The two pipelines were fitted and reloaded. Training and evaluation outputs are in the model manifest and metrics JSON.
- Pytest passed 59 tests with no failures, errors or skips. The JUnit file omits the computer name. Installed pandas and PyArrow emitted 243 deprecation warnings during UI tests. The installed pytest-asyncio plugin also reported its default fixture setting. These are separate from model performance.
- Streamlit AppTest covered six screens, scanner resets, manual comparison, all five pairs, swap and clear, history search, dates, classification, deletion, opt-out, model switching, dataset filters and loading a row into the scanner.
- The headless Edge run used a separate test database on port 8503. It checked both upload formats through analysis, rendered plots, evidence expansion and four nonempty downloads. It checked desktop, laptop and mobile viewport widths and opened the mobile navigation. No browser errors or nonlocal HTTP requests were logged on the final run.
- The normal server on port 8501 returned a healthy response and displayed the active model and ready scanner. The read-only launch check did not submit an email.

The screenshots below are browser captures of synthetic inputs. The timing on an individual scan can differ from the benchmark.

[Scanner](../docs/screenshots/laptop.png) · [Analysis](../docs/screenshots/result.png) · [Comparison](../docs/screenshots/compare.png) · [Performance](../docs/screenshots/performance.png) · [Mobile](../docs/screenshots/mobile.png)

The original quoted-warning demo was initially classified as phishing. The parser now isolates quoted demands in warnings. We fixed this before evaluating the final held-out split. The eight missed hybrid examples remain recorded, with an explanation in [limitations](../docs/limitations.md).
