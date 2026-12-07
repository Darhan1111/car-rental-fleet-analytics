"""
Contract risk model — predicts at SIGNING TIME whether a contract will go bad
(defaulted, pawned/gadai, or any invoice > 60 days late).

Reads  : {PROJECT}.rental_dev.fct_contracts   (built by dbt)
Writes : {PROJECT}.rental_raw.contract_risk_scores (read back by dbt as a source)

Usage:
    python ml/train_score.py                 # BigQuery in/out
    python ml/train_score.py --local data.csv  # offline test with a CSV export of fct_contracts
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

PROJECT = "darhan-portfolio"
SOURCE = f"{PROJECT}.rental_dev.fct_contracts"
TARGET = f"{PROJECT}.rental_raw.contract_risk_scores"
MODEL_VERSION = "logreg_v1"
SPLIT_DATE = "2025-01-01"     # train on contracts that started before this date, test on later ones

CATEGORICAL = ["employment_type", "booking_channel", "contract_type", "vehicle_class", "branch_id"]
NUMERIC = ["deposit_months", "customer_age", "contract_months", "monthly_rate_mio", "is_repeat_customer", "vehicle_age_years"]
LABEL = "is_bad_contract"


def build_model() -> Pipeline:
    pre = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
        ("num", StandardScaler(), NUMERIC),
    ])
    return Pipeline([("pre", pre), ("clf", LogisticRegression(max_iter=1000, class_weight="balanced"))])


def train_and_score(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df = df.copy()
    # BigQuery NUMERIC arrives as Python Decimal -> cast to float first
    for col in ["monthly_rate", "deposit_months", "customer_age", "contract_months", "vehicle_age_years"]:
        df[col] = pd.to_numeric(df[col].astype(str), errors="coerce").astype(float)
    df["monthly_rate_mio"] = df["monthly_rate"] / 1e6
    df["is_repeat_customer"] = df["is_repeat_customer"].astype(str).str.lower().isin(["true", "1"]).astype(int)
    df[LABEL] = df[LABEL].astype(str).str.lower().isin(["true", "1"])
    df["start_date"] = pd.to_datetime(df["start_date"])

    closed = df[df["contract_status"] != "active"]
    train = closed[closed["start_date"] < SPLIT_DATE]
    test = closed[closed["start_date"] >= SPLIT_DATE]

    model = build_model().fit(train[CATEGORICAL + NUMERIC], train[LABEL].astype(int))
    p_test = model.predict_proba(test[CATEGORICAL + NUMERIC])[:, 1]
    auc = roc_auc_score(test[LABEL].astype(int), p_test)

    # lift: bad rate in top 10% riskiest vs overall
    t = test.assign(p=p_test).sort_values("p", ascending=False)
    top = t.head(max(1, len(t) // 10))
    metrics = {"auc": round(float(auc), 3), "bad_rate_all": round(float(t[LABEL].mean()), 3),
               "bad_rate_top10pct": round(float(top[LABEL].mean()), 3), "n_train": len(train), "n_test": len(test)}

    # refit on all closed contracts, score ALL contracts (dashboard uses active ones)
    model = build_model().fit(closed[CATEGORICAL + NUMERIC], closed[LABEL].astype(int))
    scores = df[["contract_id"]].copy()
    scores["risk_score"] = model.predict_proba(df[CATEGORICAL + NUMERIC])[:, 1].round(4)
    # class_weight="balanced" makes probabilities uncalibrated -> band by percentile instead
    pct = scores["risk_score"].rank(pct=True)
    scores["risk_band"] = pd.cut(pct, [0, 0.7, 0.9, 1.0], labels=["Low", "Medium", "High"]).astype(str)
    scores["model_version"] = MODEL_VERSION
    scores["model_auc"] = metrics["auc"]
    scores["scored_at"] = datetime.now(timezone.utc)
    return scores, metrics


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--local", help="CSV export of fct_contracts for offline testing")
    args = ap.parse_args()

    if args.local:
        df = pd.read_csv(args.local)
        scores, metrics = train_and_score(df)
        print(metrics)
        print(scores.risk_band.value_counts())
        return

    from google.cloud import bigquery
    client = bigquery.Client(project=PROJECT)
    df = client.query(f"select * from `{SOURCE}`").to_dataframe()
    scores, metrics = train_and_score(df)
    client.delete_table(TARGET, not_found_ok=True)
    client.load_table_from_dataframe(scores, TARGET).result()
    print(f"✔ {TARGET}: {len(scores):,} rows | {metrics}")


if __name__ == "__main__":
    main()
