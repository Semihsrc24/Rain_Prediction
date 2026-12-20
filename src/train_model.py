"""RainCast 21. Tune only on 2020–2024, measure both cohorts on 2025, then refit."""
from __future__ import annotations

import argparse
import datetime
import os
import sys
import hashlib
import json
import sklearn
from threadpoolctl import threadpool_limits
from .coverage21 import DATA, BASE, MODEL, REPORT, ORIGINAL, ADDED, CITY_REGION
from .archive21 import validate

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import (
    ExtraTreesClassifier,
    GradientBoostingClassifier,
    HistGradientBoostingClassifier,
    RandomForestClassifier,
    VotingClassifier,
)
from sklearn.metrics import (
    accuracy_score,
    brier_score_loss,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import LeaveOneGroupOut, cross_val_predict
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SRC_DIR, ".."))
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from features import FEATURE_NAMES, engineer_features  # noqa: E402


def load_dataset(csv_path: str) -> tuple[pd.DataFrame, pd.Series, pd.Series]:
    """Load turkey_weather_dataset.csv and compute engineered features matching the UI."""
    df = pd.read_csv(csv_path)
    required = [
        "date",
        "Max_Temperature",
        "Min_Temperature",
        "WindSpeed",
        "CloudCover",
        "Humidity",
        "Pressure",
        "Uvi",
        "Precipitation",
    ]
    missing = [col for col in required if col not in df.columns]
    if missing:
        raise ValueError(f"Missing expected columns in {csv_path}: {missing}")

    df = df.dropna(subset=required).copy()
    date_dt = pd.to_datetime(df["date"])
    df["Month"] = date_dt.dt.month
    years = date_dt.dt.year

    X = engineer_features(df)
    y = (df["Precipitation"] > 0.2).astype(int)
    return X, y, years


def build_ensemble(random_state: int = 42) -> VotingClassifier:
    """Build a diverse, well-calibrated 5-model soft-voting ensemble."""
    hgb = HistGradientBoostingClassifier(
        max_iter=350,
        learning_rate=0.04,
        max_depth=6,
        max_leaf_nodes=31,
        min_samples_leaf=25,
        l2_regularization=1.5,
        random_state=random_state,
    )
    gb = GradientBoostingClassifier(
        n_estimators=260,
        learning_rate=0.04,
        max_depth=4,
        subsample=0.8,
        random_state=random_state,
    )
    rf = RandomForestClassifier(
        n_estimators=200,
        max_depth=14,
        min_samples_leaf=4,
        random_state=random_state,
        n_jobs=2,
    )
    et = ExtraTreesClassifier(
        n_estimators=200,
        max_depth=16,
        min_samples_leaf=3,
        random_state=random_state,
        n_jobs=2,
    )
    mlp = make_pipeline(
        StandardScaler(),
        MLPClassifier(
            hidden_layer_sizes=(96, 48),
            alpha=0.05,
            max_iter=300,
            early_stopping=True,
            random_state=random_state,
        ),
    )

    return VotingClassifier(
        estimators=[
            ("hgb", hgb),
            ("gb", gb),
            ("rf", rf),
            ("et", et),
            ("mlp", mlp),
        ],
        voting="soft",
        weights=[3, 2, 2, 2, 2],
    )


def find_best_threshold(y_true: pd.Series, probs: np.ndarray) -> float:
    """Select the probability threshold maximizing accuracy (tie-breaking on F1)."""
    best_thresh = 0.50
    best_score = (-1.0, -1.0)
    for thresh in np.linspace(0.35, 0.65, 61):
        preds = (probs >= thresh).astype(int)
        acc = accuracy_score(y_true, preds)
        f1 = f1_score(y_true, preds, zero_division=0)
        score = (round(acc, 5), f1)
        if score > best_score:
            best_score = score
            best_thresh = float(round(thresh, 3))
    return best_thresh


def scores(y, probs, threshold):
    pred = (probs >= threshold).astype(int)
    return dict(
        n=int(len(y)), accuracy=float(accuracy_score(y, pred)),
        roc_auc=float(roc_auc_score(y, probs)),
        precision_rain=float(precision_score(y, pred, zero_division=0)),
        recall_rain=float(recall_score(y, pred, zero_division=0)),
        f1_rain=float(f1_score(y, pred, zero_division=0)),
        brier_score=float(brier_score_loss(y, probs)),
    )


def benchmark(path, jobs):
    """Five folds, one complete year per fold. Never pass 2025 to calibration."""
    validate(pd.read_csv(path), ORIGINAL if path == BASE else CITY_REGION)
    X, y, years = load_dataset(str(path))
    before = years < 2025
    X0, y0 = X[before], y[before]
    print(f'{path.name}: validating on five years ({len(y0)} records)', flush=True)
    with joblib.parallel_config(backend="loky", inner_max_num_threads=1):
        oof = cross_val_predict(
            build_ensemble(), X0, y0, groups=years[before],
            cv=LeaveOneGroupOut(), method='predict_proba', n_jobs=jobs
        )[:, 1]
    threshold = find_best_threshold(y0, oof)
    validation = scores(y0, oof, threshold)
    print('CV',validation,'threshold',threshold,flush=True)
    model = build_ensemble().fit(X0, y0)
    return model, threshold, validation


def compare(source, X, y, city, threshold):
    probs = source.predict_proba(X)[:,1]
    result = {'all_21':scores(y, probs, threshold)}
    for name, members in [('original_7',ORIGINAL),('added_14',ADDED)]:
        mask = city.isin(members).to_numpy()
        result[name] = scores(y[mask], probs[mask], threshold)
    result['cities'] = {}
    for name in CITY_REGION:
        mask = city.eq(name).to_numpy()
        result['cities'][name] = scores(y[mask],probs[mask],threshold)
    return result


def train_model(use_mlflow=False, jobs=3):
    validate(pd.read_csv(DATA), CITY_REGION)
    X, y, years = load_dataset(str(DATA))
    frame = pd.read_csv(DATA)
    original_rows = frame[frame.city.isin(ORIGINAL)].reset_index(drop=True)
    pd.testing.assert_frame_equal(pd.read_csv(BASE), original_rows)
    test = years.eq(2025)
    comparison = {}
    for label, path in [('baseline_7',BASE),('expanded_21',DATA)]:
        model, threshold, val = benchmark(path,jobs)
        test_results = compare(model, X[test], y[test], frame.loc[test,'city'], threshold)
        comparison[label] = dict(threshold=threshold, validation=val, test_2025=test_results)
        print(label,'2025, 21 cities:',test_results['all_21'],flush=True)
        del model

    test_all = test_results['all_21']
    metrics = {**val, 'cv_folds':5, 'total_samples':len(y),
               'temporal_2025_accuracy':test_all['accuracy'],
               'temporal_2025_roc_auc':test_all['roc_auc'],
               'temporal_2025_f1':test_all['f1_rain']}
    print('Fitting final 21-city model on all six years',flush=True)
    final = build_ensemble().fit(X, y)
    importance = np.mean([final.named_estimators_[k].feature_importances_
                          for k in ('rf','et','gb')],axis=0)
    bundle = dict(model=final, model_name='RainCast 21 Ensemble (HGB + GB + RF + ET + MLP)',
                  feature_names=FEATURE_NAMES, threshold=threshold, metrics=metrics,
                  feature_importances=dict(zip(FEATURE_NAMES,map(float,importance))),
                  trained_at=datetime.datetime.now().isoformat(timespec='seconds'),
                  dataset=DATA.name, cities=list(CITY_REGION), sklearn_version=sklearn.__version__,
                  dataset_sha256=hashlib.sha256(DATA.read_bytes()).hexdigest())
    MODEL.parent.mkdir(parents=True,exist_ok=True)
    REPORT.parent.mkdir(parents=True,exist_ok=True)
    tmp = MODEL.with_suffix('.pending')
    joblib.dump(bundle,tmp,compress=3)
    restored = joblib.load(tmp)
    np.testing.assert_allclose(final.predict_proba(X.iloc[:25]),restored['model'].predict_proba(X.iloc[:25]))
    tmp.replace(MODEL)
    report = dict(data_sha256=bundle['dataset_sha256'],model_sha256=hashlib.sha256(MODEL.read_bytes()).hexdigest(),
                  sklearn=sklearn.__version__,cities=CITY_REGION,observations=len(y),trained_at=bundle['trained_at'],
                  method='Five yearly folds on 2020-24 for threshold selection. 2025 held out. Deployment refit on 2020-25.',
                  **comparison)
    REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
    if use_mlflow:
        import mlflow
        mlflow.set_tracking_uri((DATA.parents[1]/'mlruns').as_uri())
        mlflow.set_experiment('RainCast 21')
        with mlflow.start_run():
            mlflow.log_param('threshold',threshold)
            mlflow.log_metrics(metrics)
            mlflow.log_artifact(str(REPORT))
            mlflow.log_artifact(str(MODEL))
    print('Saved:',MODEL,REPORT,flush=True)
    return bundle


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jobs',type=int,choices=range(1,6),default=3)
    parser.add_argument('--mlflow',action='store_true')
    args=parser.parse_args()
    with threadpool_limits(limits=1,user_api='blas'), threadpool_limits(limits=2,user_api='openmp'):
        train_model(args.mlflow, args.jobs)
