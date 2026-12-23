"""Train both pipelines. No test examples enter fitting or threshold selection."""
import json
from datetime import datetime, timezone
import joblib
import numpy as np
import sklearn
from sklearn.metrics import f1_score
from data.generate_dataset import SEED
from data.validate_dataset import read,validate
from config import MODELS,REPORTS,digest,VERSION
from ml.pipeline import build,encode,rows


def select(y, scores):
    # Maximize validation F1. Break ties toward the default LR decision boundary.
    grid = np.arange(1,100)/100
    results = [(float(f1_score(y,scores>=cut)), -abs(cut-.5), float(cut)) for cut in grid]
    f1,_,threshold = max(results)
    return {"threshold":threshold,"validation_f1":f1}


def main():
    df = read()
    summary = validate(df)
    REPORTS.mkdir(exist_ok=True)
    MODELS.mkdir(exist_ok=True)
    (REPORTS/"dataset_summary.json").write_text(json.dumps(summary,indent=2))
    train,val = (df[df.split==s] for s in ["train","validation"])
    X,V = ([encode(mail) for mail in rows(part)] for part in (train,val))
    y,z = (part.label.eq("Phishing").astype(int) for part in (train,val))
    now = datetime.now(timezone.utc)
    meta = dict(trained=now.isoformat(), version=VERSION+"-"+now.strftime("%Y%m%d%H%M%S"),
                dataset=summary["version"],sklearn=sklearn.__version__,seed=SEED,models={},
                split_counts=df.split.value_counts().to_dict(),grouping="Fixed disjoint template families",
                selection="Best validation F1 on thresholds 0.01 to 0.99, ties closest to 0.50",
                config="word 1-2, char_wb 3-5, sublinear TF-IDF, optional binary flags, liblinear L2 C=1")
    for kind in ["baseline","hybrid"]:
        pipe = build(kind,SEED).fit(X,y)
        details = select(z,pipe.predict_proba(V)[:,1])
        path = MODELS/f"{kind}_model.joblib"
        joblib.dump(pipe,path,compress=3)
        meta["models"][kind] = dict(details,sha256=digest(path))
        print(kind,details)
    (MODELS/"model_metadata.json").write_text(json.dumps(meta,indent=2))


if __name__=="__main__":
    main()
