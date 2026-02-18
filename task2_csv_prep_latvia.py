from pathlib import Path

import numpy as np
import pandas as pd
from pandas.io.xml import preprocess_data

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report


def generate_latvia_csv(csv_path: Path, n:int=600, seed: int = 42) -> None:
    rng = np.random.default_rng(seed)
    age = rng.integers(18,70,size=n)
    tenure_months = rng.integers(1,60,size=n)
    support_tickets = rng.poisson(1.5, size=n).clip(0,12)
    avg_session_min = rng.normal(18,7,size=n).clip(1,80)

    plan = rng.choice(["free","standart", "pro"], size=n, p=[0.45,0.4,0.15])

    region = rng.choice(
        ["Riga", "Vidzeme", "Kurzeme", "Zemgale", "Latgale"],
        size=n, p=[0.38,0.18,0.16,0.14,0.14]
    )

    payment_method = rng.choice(["card", "cash", "transfer"], size=n, p=[0.65,0.25,0.10])

    logit = -1.2
    logit += 0.06*(support_tickets - 1)
    logit += -0.03*(tenure_months - 12)
    logit += 0.02*(avg_session_min - 15)
    logit += 0.5 * (plan == "free") + 0.15 * (plan =="standart")
    logit += 0.12 * (payment_method == "cash")
    logit += 0.10 * (region == "Latgale")

    prob = 1 / (1 + np.exp(-logit))
    churn = (rng.random(n) < prob).astype(int)

    df = pd.DataFrame({
        "age": age,
        "tenure_months":tenure_months,
        "support_tickets": support_tickets,
        "avg_session_min": avg_session_min,
        "plan": plan,
        "region": region,
        "payment_method": payment_method,
        "churn": churn,

    })

    for col in ["avg_session_min", "plan", "payment_method"]:
        mask = rng.random(n) < 0.04
        df.loc[mask, col] = np.nan

    df.to_csv(csv_path, index=False)
    print(f"Generated: {csv_path}")


def main():
    csv_path = Path("synthetic_classification_latvia.csv")
    if not csv_path.exists():
        generate_latvia_csv(csv_path)

    # zaqruzka
    df = pd.read_csv(csv_path)
    print("===== HEAD =====")
    print(df.head(),"\n")
    print("===== INFO =====")
    print(df.info(), "\n")

    # propuski
    print("=== MISSING VALUES (per column) ===")
    print(df.isna().sum(), "\n")

    # dublikat
    before = len(df)
    df = df.drop_duplicates()
    print(f"=== DUBLICATES REMOVED === {before - len(df)} rows removed\n")


    # simple analytics
    num_cols_all = df.select_dtypes("number").columns
    cat_cols_all = df.select_dtypes(exclude="number").columns
    print("=== DESCRIBE (numeric) ===")
    print(df[num_cols_all].describe(), "\n")
    print("=== MEAN (numeric) ===")
    print(df[num_cols_all].mean(numeric_only=True), "\n")

    for c in cat_cols_all:
        print(f"=== TOP VALUES: {c} ===")
        print(df[c].value_counts(dropna=False).head(10), "\n")



    # podqotovka dlya ML
    target = "churn"

    X = df.drop(columns=[target])
    y = df[target]

    num_cols = X.select_dtypes("number").columns
    cat_cols = X.select_dtypes(exclude="number").columns

    numeric_pipe = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])

    categorial_pipe = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore")),
    ])

    preprocess = ColumnTransformer(
        transformers=[
            ("num", numeric_pipe, num_cols),
            ("cat", categorial_pipe, cat_cols)
        ]
    )

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    X_train_ready = preprocess.fit_transform(X_train)
    X_test_ready = preprocess.transform(X_test)

    print("=== READY SHAPES ===")
    print(f"X_train_ready: {X_train_ready.shape}")
    print(f"S_test_ready: {X_test_ready.shape}\n")

    clf = LogisticRegression(max_iter=1000)
    clf.fit(X_train_ready, y_train)
    pred = clf.predict(X_test_ready)
    print("===MODEL CHECK ===")
    print(f"Accuracy: {accuracy_score(y_test, pred)}")
    print(classification_report(y_test, pred))


if __name__ == "__main__":
    main()

