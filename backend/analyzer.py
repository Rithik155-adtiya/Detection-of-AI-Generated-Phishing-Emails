from dataclasses import dataclass
from time import perf_counter
from html import escape
from difflib import SequenceMatcher
import re
from backend.security_features import inspect_mail
from backend.preprocessing import Mail,from_html


@dataclass
class Result:
    label: str
    score: float
    threshold: float
    risk: str
    intent: str
    findings: list
    factors: list
    intercept: float
    model: str
    version: str
    recommendation: str
    elapsed: float


def analyze(mail,model):
    start = perf_counter()
    mail.validate()
    if re.search(r"<(?:html|a\s|body|div|p>|script)",mail.body,re.I):
        body,links = from_html(mail.body)
        mail = Mail(body,mail.subject,mail.sender,mail.reply_to,mail.links+links).validate()
    intent, findings, flags = inspect_mail(mail)
    score, factors, bias = model.score((mail.normalized,flags))
    label = "Phishing" if score >= model.threshold else "Benign"
    # Operational caution only, never changes the learned decision.
    uncertain = (abs(score-model.threshold)<=.10 or "Link mismatch" in flags
                 or (label=="Benign" and (flags["Any sensitive action"] or intent=="Unclear action")))
    risk = "Review" if uncertain else ("High" if label=="Phishing" else "Low")
    ranked = sorted(factors,key=lambda x:abs(x[1]),reverse=True)
    top = []
    for channel,limit in [("context",5),("word",5),("char",3)]:
        top.extend([(str(k),float(v)) for k,v in ranked if k.startswith(channel) and v][:limit])
    advice = ("Pause. Do not reply, open links, pay or share codes. Verify through a known contact and report suspicious mail."
              if label=="Phishing" or uncertain else
              "No strong indication of fraud. Verify unusual actions independently and use a trusted app for account changes.")
    return Result(label,score,model.threshold,risk,intent,findings,top,bias,model.kind,
                  model.version,advice,(perf_counter()-start)*1000)


def compare(a,b,model):
    return analyze(Mail(a),model),analyze(Mail(b),model)


def diff_html(left,right):
    # Bound quadratic alignment on long/repetitive messages.
    def tokens(value):
        return re.findall(r"\s+|\w+|[^\w\s]",value)
    a,b = tokens(left),tokens(right)
    if max(len(a),len(b))>1500:
        a,b = (re.findall(r"[\s\S]{1,80}",v) for v in (left,right))
    out = []
    for kind,i,j,k,l in SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        old,new = escape("".join(a[i:j])),escape("".join(b[k:l]))
        if kind=="equal":
            out.append(old)
        else:
            if old:
                out.append(f"<del>{old}</del>")
            if new:
                out.append(f"<ins>{new}</ins>")
    return "".join(out)


def report(*results):
    lines = ["IntentGuard AI | Local analysis","Scores are uncalibrated. Sender authentication was not checked.",
             "Synthetic training only. Low risk does not guarantee safety. Message text and feature tokens omitted."]
    for i,r in enumerate(results):
        lines.extend(["",["Original","Edited"][i] if len(results)==2 else "Analysis",
                      f"{r.label} / {r.risk} | {r.model} {r.version} | {r.elapsed:.2f} ms",
                      f"Model score {r.score:.4f}, threshold {r.threshold:.2f}",r.intent,r.recommendation,
                      "Observations"]+[f"- {x.name} | {x.reason}" for x in r.findings])
        lines.extend(f"{name} {v:+.4f}" for name,v in r.factors if name.startswith("context"))
    if len(results)==2:
        a,b=results
        lines.extend([f"Classification changed = {a.label!=b.label}",f"Score change = {b.score-a.score:+.4f}"])
    return "\n".join(lines).encode("utf-8")
