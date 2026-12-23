"""Frozen-model evaluation. One batch of individual in-memory scans per model."""
import json
from datetime import datetime,timezone

import pandas as pd
from sklearn.metrics import confusion_matrix
from backend.analyzer import analyze
from config import MODELS,REPORTS
from ml.pipeline import load,rows
from data.validate_dataset import read,validate


def stats(df):
    tn,fp,fn,tp = map(int,confusion_matrix(df.label,df.predicted,labels=["Benign","Phishing"]).ravel())
    def ratio(a,b):
        return a/b if b else None
    return dict(n=len(df),positive=tp+fn,negative=tn+fp,predicted_positive=tp+fp,
                accuracy=(tp+tn)/len(df),precision=ratio(tp,tp+fp),recall=ratio(tp,tp+fn),
                f1=ratio(2*tp,2*tp+fp+fn),fpr=ratio(fp,fp+tn),fnr=ratio(fn,tp+fn),
                matrix=[[tn,fp],[fn,tp]],mean_ms=df.ms.mean(),max_ms=df.ms.max())


def main():
    frame=read()
    summary=validate(frame)
    meta=json.loads((MODELS/"model_metadata.json").read_text())
    if meta["dataset"]!=summary["version"]:
        raise ValueError("Dataset changed. Retrain before evaluation.")
    test=frame[frame.split=="test"].copy()
    unseen=set(test.writing_style)-set(frame[frame.split!="test"].writing_style)
    report=dict(metadata=meta,evaluated=datetime.now(timezone.utc).isoformat(),unseen_styles=sorted(unseen))
    tables=[]
    matrices=[]
    notes=["# Held-out synthetic evaluation",report["evaluated"],
           "The fixed test families never enter fitting or threshold selection. Positive class is Phishing. "
           "Timing includes validation, feature extraction, scoring and explanation per message on a loaded model. "
           "It excludes disk, uploads, history and UI. Edits and originals are correlated. Unseen styles overlap edits."]
    for kind in ["baseline","hybrid"]:
        model=load(kind)
        results=[analyze(mail,model) for mail in rows(test)]
        df=test.assign(model=kind,predicted=[r.label for r in results],score=[r.score for r in results],
                       detected_intent=[r.intent for r in results],ms=[r.elapsed for r in results],
                       evidence=[", ".join(x.name for x in r.findings) for r in results])
        tables.append(df)
        edits=df[df.is_edited]
        original=df.set_index("email_id").predicted
        same=int(edits.predicted.eq(edits.original_email_id.map(original)).sum())
        overall=stats(df)
        report[kind]=dict(overall=overall,edited=stats(edits),original=stats(df[~df.is_edited]),
                          unfamiliar=stats(df[df.writing_style.isin(unseen)]),consistent=same,
                          categories={name:stats(part) for name,part in df.groupby("scenario_id")},
                          styles={name:stats(part) for name,part in df.groupby("writing_style")})
        for label,(b,p) in zip(["Benign","Phishing"],overall["matrix"]):
            matrices.append(dict(model=kind,actual=label,predicted_benign=b,predicted_phishing=p))
        notes.extend([f"## {kind.title()} (n={len(df)})",
                      " | ".join(f"{key} {overall[key]:.2%}" for key in ("accuracy","precision","recall","f1","fpr","fnr")),
                      f"Mean {overall['mean_ms']:.2f} ms. Maximum {overall['max_ms']:.2f} ms.",
                      f"Edited accuracy {stats(edits)['accuracy']:.2%} on {len(edits)}. Matched decisions {same}/{len(edits)}.",
                      "### Errors"])
        for r in df[df.label!=df.predicted].itertuples():
            notes.append(f"- {r.email_id} expected {r.label}, predicted {r.predicted} ({r.score:.3f}). Detected {r.detected_intent}.")
        print(kind,overall,"matched",same)
    all_rows=pd.concat(tables)
    all_rows.to_csv(REPORTS/"predictions.csv",index=False)
    all_rows[all_rows.label!=all_rows.predicted].to_csv(REPORTS/"misclassified.csv",index=False)
    pd.DataFrame(matrices).to_csv(REPORTS/"confusion_matrix.csv",index=False)
    (REPORTS/"metrics.json").write_text(json.dumps(report,indent=2))
    (REPORTS/"evaluation_report.md").write_text("\n\n".join(notes),encoding="utf-8")


if __name__=="__main__":
    main()
