import joblib
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.compose import ColumnTransformer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from src.features import NetCapital

df = pd.read_csv("data.csv").reset_index().rename(columns={"index": "applicant_id"})
y = (df.pop("income") == ">50K").astype(int)
X = df.drop(columns=["applicant_id"])
cat = ["workclass", "education", "marital.status", "occupation", "relationship", "race", "sex", "native.country"]
num = ["age", "fnlwgt", "education.num", "hours.per.week", "net_capital"]
model = Pipeline([
    ("net", NetCapital()),
    ("prep", ColumnTransformer([("cat", OneHotEncoder(handle_unknown="ignore"), cat), ("num", "passthrough", num)])),
    ("clf", LGBMClassifier(n_estimators=200, learning_rate=0.05, verbose=-1, random_state=0)),
])
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=0, stratify=y)
model.fit(Xtr, ytr)
print("accuracy", round(model.score(Xte, yte), 4))
joblib.dump(model, "models/loan_risk.joblib")
df.assign(income=y.map({0: "<=50K", 1: ">50K"})).sample(2000, random_state=1).to_csv("data/holdout.csv", index=False)
