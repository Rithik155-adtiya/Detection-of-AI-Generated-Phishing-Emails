import json
import re
from urllib.parse import urlsplit

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from config import DATA, REPORTS, digest


def validate(df):
    def check(condition, why):
        if not condition:
            raise ValueError(why)

    required = "email_id scenario_id template_group sender reply_to subject body label intent_category writing_style is_edited source_type split".split()
    check(set(required + ["original_email_id"]) <= set(df), "Missing columns")
    check(not df[required].isna().any().any() and all(df[c].astype(str).str.strip().ne("").all() for c in required), "Missing values")
    check(set(df.label) == {"Benign", "Phishing"}, "Invalid labels")
    check(set(df.split) == {"train","validation","test"}, "Invalid splits")
    check(df.email_id.is_unique and not df.body.str.lower().str.replace(r"\s+", " ", regex=True).duplicated().any(), "Duplicate records")
    check(df.groupby("template_group").split.nunique().max() == 1, "Template leakage")
    check(df.is_edited.isin([True,False]).all(), "Invalid edit flag")
    by_id = df.set_index("email_id")
    valid_domain = r"(?:[a-z0-9-]+\.)*example\.com"
    for row in df.itertuples():
        for address in (row.sender,row.reply_to):
            check(re.fullmatch(r"[\w.+-]+@" + valid_domain, address, re.I), "Invalid example address")
        for token in re.findall(r"(?:\w+://|www\.|@)[^\s]+", row.subject+" "+row.body):
            host = token[1:] if token.startswith("@") else urlsplit(token if "://" in token else "//"+token).hostname
            check(re.fullmatch(valid_domain, (host or "").rstrip(".,!"), re.I), "Invalid example domain")
        if row.is_edited:
            check(row.original_email_id in by_id.index, "Missing original")
            orig = by_id.loc[row.original_email_id]
            check(not orig.is_edited and row.label == orig.label and row.split == orig.split
                  and row.template_group == orig.template_group, "Edit leakage or label change")
        else:
            check(not row.original_email_id, "Unexpected parent")
    # Only for overlap detection. These vectors never enter a classifier.
    vec = TfidfVectorizer(analyzer="char", ngram_range=(3,5)).fit_transform(df.body)
    pairs = np.argwhere(np.triu((vec @ vec.T).toarray(), 1) >= .80)
    check(all(df.iloc[a].template_group == df.iloc[b].template_group for a,b in pairs), "Near-duplicate across groups")
    counts = pd.crosstab(df.split,df.label)
    check((counts > 0).all().all(), "Missing class")
    return dict(samples=len(df), groups=df.template_group.nunique(), labels=counts.to_dict("index"),
                edits=int(df.is_edited.sum()), within_group_near_pairs=len(pairs), cross_group_near_pairs=0,
                threshold=0.80, version=digest(DATA)[:12])


def read():
    return pd.read_csv(DATA,keep_default_na=False)


if __name__ == "__main__":
    REPORTS.mkdir(exist_ok=True)
    result = json.dumps(validate(read()),indent=2)
    (REPORTS/"dataset_summary.json").write_text(result)
    print(result)
