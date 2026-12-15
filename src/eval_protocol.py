"""
TrafiX — Değerlendirme Ölçütleri (Modelleme Aşaması) ile uyumlu ortak protokol yardımcıları.

src/common.py içindeki sabit veri bölmesi, 5-katlı ÇD, ön işleme ve metrikleri
DOĞRUDAN kullanır; buna ek olarak:
- Test kümesine dokunmadan OOF karar eşiği seçimi,
- CV ortalama ± standart sapma (PR-AUC, Ağır Recall, Macro-F1, ROC-AUC, Precision),
- Eğitim skoru (aşırı öğrenme kontrolü) ve eğitim süresi ölçümü,
- Test kümesinin en sonda yalnızca bir kez değerlendirilmesi,
- Madde 6 ve Madde 7 karşılaştırma tablolarının üretilmesini sağlar.
"""

from __future__ import annotations

import time
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.metrics import (
    average_precision_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import GridSearchCV, RandomizedSearchCV, cross_val_predict

import common as C


def select_oof_threshold(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    min_recall: float = 0.0,
) -> float:
    """Eğitim OOF olasılıklarından macro-F1'i en yüksek yapan karar eşiğini seçer.

    Eşitlik durumunda ağır sınıf (1) recall değerini artıran eşiği tercih eder.
    Kukla modeller gibi tek olasılık üreten modellerde 0.5 döndürür.
    """
    y_true_arr = np.asarray(y_true)
    y_prob_arr = np.asarray(y_prob)

    if np.unique(y_prob_arr).size <= 1:
        return 0.5

    thresholds = np.linspace(0.05, 0.95, 91)
    best_thr = 0.5
    best_f1 = -1.0
    best_rec = -1.0

    for thr in thresholds:
        y_pred = (y_prob_arr >= thr).astype(int)
        rec = recall_score(y_true_arr, y_pred, pos_label=1, zero_division=0)
        if rec < min_recall:
            continue
        mf1 = f1_score(y_true_arr, y_pred, average="macro", zero_division=0)
        if (mf1 > best_f1) or (np.isclose(mf1, best_f1) and rec > best_rec):
            best_f1 = mf1
            best_rec = rec
            best_thr = float(thr)

    if best_f1 < 0:
        return select_oof_threshold(y_true_arr, y_prob_arr, min_recall=0.0)
    return best_thr


def _positive_proba(estimator, X) -> np.ndarray:
    if hasattr(estimator, "predict_proba"):
        return estimator.predict_proba(X)[:, 1]
    if hasattr(estimator, "decision_function"):
        raw = estimator.decision_function(X)
        return 1.0 / (1.0 + np.exp(-raw))
    return estimator.predict(X).astype(float)


def _count_output_features(estimator, fallback_n: int) -> int:
    """Pipeline içinde ön işleme + öznitelik seçimi sonrası kalan öznitelik sayısını döndürür."""
    if hasattr(estimator, "named_steps"):
        if "sel" in estimator.named_steps:
            sel = estimator.named_steps["sel"]
            if hasattr(sel, "get_support"):
                return int(np.sum(sel.get_support()))
            if hasattr(sel, "n_components_"):
                return int(sel.n_components_)
        if "pre" in estimator.named_steps:
            pre = estimator.named_steps["pre"]
            try:
                return len(pre.get_feature_names_out())
            except Exception:
                pass
    return int(fallback_n)


def evaluate_model_with_protocol(
    member_name: str,
    feature_subset_name: str,
    model_category: str,
    model_name: str,
    estimator,
    X_train: pd.DataFrame,
    y_train: pd.Series,
    X_test: pd.DataFrame,
    y_test: pd.Series,
    cv=None,
    param_grid: Optional[Dict[str, Any]] = None,
    use_randomized: bool = False,
    n_iter: int = 8,
    n_jobs: int = -1,
    min_recall_for_threshold: float = 0.0,
) -> Dict[str, Any]:
    """Modeli common.py protokolü ve Madde 3–6 gereklilikleriyle uçtan uca değerlendirir.

    1) param_grid verilirse yalnızca eğitim kümesinde CV ile en iyi hiperparametreyi seçer.
    2) Seçilen modelle ortak 5-katlı ÇD üzerinden katman dışı (OOF) olasılıkları üretir.
    3) Her katmanın kendi eğitim kısmından eşik öğrenerek sızıntısız ÇD ortalama ± ss hesaplar.
    4) Tam eğitim kümesinde final modeli eğitir ve süreyi ölçer; aşırı öğrenme kontrolü için
       eğitim skorlarını kaydeder.
    5) Tüm eğitim OOF olasılıklarından seçilen eşikle test kümesini YALNIZCA BİR KEZ değerlendirir.
    """
    cv = cv or C.get_cv()
    cv_splits = list(cv.split(X_train, y_train))

    y_train_arr = np.asarray(y_train)
    y_test_arr = np.asarray(y_test)

    search_time = 0.0
    best_params: Dict[str, Any] = {}
    if param_grid:
        t0 = time.perf_counter()
        if use_randomized:
            search = RandomizedSearchCV(
                estimator=estimator,
                param_distributions=param_grid,
                n_iter=n_iter,
                scoring="average_precision",
                cv=cv_splits,
                n_jobs=n_jobs,
                random_state=C.RANDOM_STATE,
                refit=False,
            )
        else:
            search = GridSearchCV(
                estimator=estimator,
                param_grid=param_grid,
                scoring="average_precision",
                cv=cv_splits,
                n_jobs=n_jobs,
                refit=False,
            )
        search.fit(X_train, y_train_arr)
        search_time = time.perf_counter() - t0
        best_params = search.best_params_
        best_estimator = clone(estimator).set_params(**best_params)
    else:
        best_estimator = clone(estimator)

    # Ortak 5 katlı OOF tahminleri
    oof_raw = cross_val_predict(
        clone(best_estimator),
        X_train,
        y_train_arr,
        cv=cv_splits,
        method="predict_proba",
        n_jobs=n_jobs,
    )
    oof_probs = oof_raw[:, 1]

    # Katman bazlı metrikler (eşik yalnızca katman içi eğitim indekslerinden seçilir)
    fold_rows = []
    for tr_pos, val_pos in cv_splits:
        fold_thr = select_oof_threshold(
            y_train_arr[tr_pos],
            oof_probs[tr_pos],
            min_recall=min_recall_for_threshold,
        )
        fold_rows.append(C.scores(y_train_arr[val_pos], oof_probs[val_pos], threshold=fold_thr))

    fold_df = pd.DataFrame(fold_rows)

    # Final model eğitimi ve eğitim süresi
    t_fit = time.perf_counter()
    final_model = clone(best_estimator)
    final_model.fit(X_train, y_train_arr)
    fit_time = time.perf_counter() - t_fit

    # Test kümesi için tek eşik (yalnızca eğitim OOF üzerinden)
    oof_threshold = select_oof_threshold(
        y_train_arr,
        oof_probs,
        min_recall=min_recall_for_threshold,
    )

    # Aşırı öğrenme kontrolü için eğitim skoru
    train_probs = _positive_proba(final_model, X_train)
    train_scores = C.scores(y_train_arr, train_probs, threshold=oof_threshold)

    # Test kümesi üzerinde tek seferlik nihai değerlendirme
    test_probs = _positive_proba(final_model, X_test)
    test_scores = C.scores(y_test_arr, test_probs, threshold=oof_threshold)

    n_features = _count_output_features(final_model, X_train.shape[1])

    record = {
        "uye": member_name,
        "oznitelik_secimi": feature_subset_name,
        "oznitelik_sayisi": n_features,
        "kategori": model_category,
        "model": model_name,
        "en_iyi_parametreler": str(best_params) if best_params else "Varsayılan",
        "oof_esik": round(oof_threshold, 3),
        "cv_pr_auc_ort": float(fold_df["PR-AUC"].mean()),
        "cv_pr_auc_ss": float(fold_df["PR-AUC"].std(ddof=1)),
        "cv_roc_auc_ort": float(fold_df["ROC-AUC"].mean()),
        "cv_roc_auc_ss": float(fold_df["ROC-AUC"].std(ddof=1)),
        "cv_recall_ort": float(fold_df["Recall (ağır)"].mean()),
        "cv_recall_ss": float(fold_df["Recall (ağır)"].std(ddof=1)),
        "cv_precision_ort": float(fold_df["Precision (ağır)"].mean()),
        "cv_precision_ss": float(fold_df["Precision (ağır)"].std(ddof=1)),
        "cv_macro_f1_ort": float(fold_df["Macro-F1"].mean()),
        "cv_macro_f1_ss": float(fold_df["Macro-F1"].std(ddof=1)),
        "egitim_pr_auc": float(train_scores["PR-AUC"]),
        "egitim_recall": float(train_scores["Recall (ağır)"]),
        "egitim_macro_f1": float(train_scores["Macro-F1"]),
        "test_pr_auc": float(test_scores["PR-AUC"]),
        "test_roc_auc": float(test_scores["ROC-AUC"]),
        "test_recall": float(test_scores["Recall (ağır)"]),
        "test_precision": float(test_scores["Precision (ağır)"]),
        "test_macro_f1": float(test_scores["Macro-F1"]),
        "egitim_suresi_sn": round(fit_time, 2),
        "arama_suresi_sn": round(search_time, 2),
        "asiri_ogrenme_pr_auc_farki": round(float(train_scores["PR-AUC"] - fold_df["PR-AUC"].mean()), 4),
    }

    return {
        "record": record,
        "fold_df": fold_df,
        "fitted_model": final_model,
        "oof_probs": oof_probs,
        "test_probs": test_probs,
        "test_preds": (test_probs >= oof_threshold).astype(int),
    }


def format_rubric_table(results_df: pd.DataFrame, highlight_best: bool = False) -> pd.DataFrame:
    """Değerlendirme Ölçütleri Madde 6 ile uyumlu karşılaştırma tablosunu üretir."""
    df = results_df.reset_index(drop=True)
    out = pd.DataFrame({
        "Model": df["model"],
        "Kategori": df["kategori"],
        "Öznitelik alt kümesi (sayı)": df["oznitelik_secimi"] + " (" + df["oznitelik_sayisi"].astype(str) + ")",
        "ÇD PR-AUC (Ort ± SS)": df.apply(lambda r: f"{r['cv_pr_auc_ort']:.3f} ± {r['cv_pr_auc_ss']:.3f}", axis=1),
        "ÇD Ağır Recall (Ort ± SS)": df.apply(lambda r: f"{r['cv_recall_ort']:.3f} ± {r['cv_recall_ss']:.3f}", axis=1),
        "ÇD Macro-F1 (Ort ± SS)": df.apply(lambda r: f"{r['cv_macro_f1_ort']:.3f} ± {r['cv_macro_f1_ss']:.3f}", axis=1),
        "Eğitim PR-AUC": df["egitim_pr_auc"].map(lambda v: f"{v:.3f}"),
        "Test PR-AUC": df["test_pr_auc"].map(lambda v: f"{v:.3f}"),
        "Test Ağır Recall": df["test_recall"].map(lambda v: f"{v:.3f}"),
        "Test Macro-F1": df["test_macro_f1"].map(lambda v: f"{v:.3f}"),
        "OOF Eşik": df["oof_esik"].map(lambda v: f"{v:.2f}"),
        "Eğitim Süresi (sn)": df["egitim_suresi_sn"].map(lambda v: f"{v:.2f}"),
    })

    if highlight_best and len(df) > 0:
        best_map = {
            "cv_pr_auc_ort": "ÇD PR-AUC (Ort ± SS)",
            "cv_recall_ort": "ÇD Ağır Recall (Ort ± SS)",
            "cv_macro_f1_ort": "ÇD Macro-F1 (Ort ± SS)",
            "test_pr_auc": "Test PR-AUC",
            "test_recall": "Test Ağır Recall",
            "test_macro_f1": "Test Macro-F1",
        }
        for raw_col, disp_col in best_map.items():
            idx = int(df[raw_col].idxmax())
            out.loc[idx, disp_col] = f"★ {out.loc[idx, disp_col]}"
        fast_idx = int(df["egitim_suresi_sn"].idxmin())
        out.loc[fast_idx, "Eğitim Süresi (sn)"] = f"★ {out.loc[fast_idx, 'Eğitim Süresi (sn)']}"

    return out


def make_synthetic_clean_df(n_rows: int = 3000, random_state: int = C.RANDOM_STATE) -> pd.DataFrame:
    """Yalnızca veri henüz indirilmemişken boru hattını duman testinden geçirmek içindir."""
    rng = np.random.default_rng(random_state)
    hours = rng.integers(0, 24, size=n_rows)
    dow = rng.integers(0, 7, size=n_rows)
    month = rng.integers(1, 13, size=n_rows)
    precip = np.where(rng.random(n_rows) < 0.85, 0.0, rng.exponential(0.08, size=n_rows))
    vis = np.clip(rng.normal(9.2, 2.2, size=n_rows) - precip * 4.0, 0.2, 10.0)
    road = rng.choice(["Interstate", "StateHwy", "USHwy", "OtherHwy", "Local"], size=n_rows, p=[0.45, 0.20, 0.10, 0.10, 0.15])

    logit = -1.6 + 0.7 * ((dow < 5) & (hours >= 7) & (hours <= 9)) + 0.9 * (road == "Interstate") + 1.2 * (precip > 0.1) - 0.1 * vis
    prob = 1.0 / (1.0 + np.exp(-logit))
    severe = (rng.random(n_rows) < prob).astype(int)
    severity = np.where(severe == 1, rng.choice([2, 3, 4], size=n_rows, p=[0.7, 0.25, 0.05]), rng.choice([0, 1], size=n_rows, p=[0.3, 0.7]))

    start_local = pd.Timestamp("2021-01-01") + pd.to_timedelta(rng.integers(0, 365 * 24, size=n_rows), unit="h")

    return pd.DataFrame({
        "Severity": severity,
        "Start_Lat": rng.uniform(32.5, 38.8, size=n_rows),
        "Start_Lng": rng.uniform(-122.5, -117.0, size=n_rows),
        "Temperature(F)": rng.normal(66.0, 13.0, size=n_rows),
        "Humidity(%)": np.clip(rng.normal(58.0, 18.0, size=n_rows), 5.0, 100.0),
        "Pressure(in)": rng.normal(29.95, 0.15, size=n_rows),
        "Visibility(mi)": vis,
        "WindSpeed(mph)": np.clip(rng.normal(8.0, 4.0, size=n_rows), 0.0, 45.0),
        "Precipitation(in)": precip,
        "hour_sin": np.sin(2 * np.pi * hours / 24.0),
        "hour_cos": np.cos(2 * np.pi * hours / 24.0),
        "dow_sin": np.sin(2 * np.pi * dow / 7.0),
        "dow_cos": np.cos(2 * np.pi * dow / 7.0),
        "month_sin": np.sin(2 * np.pi * (month - 1) / 12.0),
        "month_cos": np.cos(2 * np.pi * (month - 1) / 12.0),
        "year": rng.choice([2018, 2019, 2020, 2021, 2022], size=n_rows),
        "is_weekend": (dow >= 5).astype(int),
        "is_rush_hour": ((dow < 5) & (((hours >= 7) & (hours <= 9)) | ((hours >= 16) & (hours <= 19)))).astype(int),
        "has_weather_event": (precip > 0.05).astype(int),
        "County": rng.choice(["Los Angeles", "San Diego", "Orange", "Alameda", "Santa Clara", "Riverside"], size=n_rows),
        "WindDir": rng.choice(["W", "NW", "SW", "CALM", "N", None], size=n_rows),
        "Weather_Conditions": rng.choice(["Fair", "Mostly Cloudy", "Light Rain", "Haze", None], size=n_rows),
        "road_type": road,
        "severe": severe,
        "start_local": start_local,
    })
