"""Only message content and derived observations enter these pipelines."""
from dataclasses import dataclass
import json
import io
from hashlib import sha256

import joblib
import numpy as np
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.feature_extraction import DictVectorizer
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.preprocessing import FunctionTransformer
from sklearn.linear_model import LogisticRegression

from config import MODELS
from backend.preprocessing import Mail
from backend.security_features import inspect_mail


def texts(batch):
    return [item[0] for item in batch]


def contexts(batch):
    return [item[1] for item in batch]


def rows(frame):
    for row in frame.itertuples():
        yield Mail(row.body,row.subject,row.sender,row.reply_to).validate()


def encode(mail):
    return mail.normalized,inspect_mail(mail)[2]


def build(kind,seed):
    channels = []
    for name,vectorizer in [
        ("word",TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True,token_pattern=r"(?u)\b[\w']+\b")),
        ("char",TfidfVectorizer(analyzer="char_wb",ngram_range=(3,5),sublinear_tf=True)),
    ]:
        channels.append((name,Pipeline([("select",FunctionTransformer(texts)),("tfidf",vectorizer)])))
    if kind=="hybrid":
        channels.append(("context",Pipeline([("select",FunctionTransformer(contexts)),("flags",DictVectorizer())])))
    return Pipeline([("features",FeatureUnion(channels)),("lr",LogisticRegression(random_state=seed,solver="liblinear",max_iter=1000))])


@dataclass
class Model:
    kind: str
    version: str
    pipe: Pipeline
    threshold: float
    names: np.ndarray

    def score(self, encoded):
        matrix = self.pipe["features"].transform([encoded])
        lr = self.pipe["lr"]
        value = float(lr.predict_proba(matrix)[0,1])
        contributions = matrix.data * lr.coef_[0,matrix.indices]
        return value, list(zip(self.names[matrix.indices],contributions)),float(lr.intercept_[0])


def load(kind="hybrid"):
    if kind not in ("hybrid","baseline"):
        raise ValueError("Unknown model")
    meta = json.loads((MODELS/"model_metadata.json").read_text())
    info = meta["models"][kind]
    blob = (MODELS/f"{kind}_model.joblib").read_bytes()
    if sha256(blob).hexdigest()!=info["sha256"] or sklearn.__version__!=meta["sklearn"]:
        raise ValueError("Artifact check failed. Rebuild with the pinned environment.")
    # Trusted local artifacts only. Checksum detects damage, not malicious replacement of both files.
    pipe = joblib.load(io.BytesIO(blob))
    names = np.concatenate([[f"{name} · {s}" for s in branch[-1].get_feature_names_out()]
                            for name,branch in pipe["features"].transformer_list])
    return Model(kind,meta["version"],pipe,info["threshold"],names)
