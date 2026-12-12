"""
TrafiX — ortak veri hazırlığı modülü (FET445 Veri Madenciliği Final Projesi).

Üç modelin (k-NN, lojistik regresyon, karar ağacı) ADİL karşılaştırılması için
ekipteki herkes bu modülü kullanır:

    from common import load_data, get_split, get_cv, build_preprocessor, evaluate_cv

- Aynı filtre (California), aynı hedef (Severity >= 2 -> "ağır"),
- Aynı test ayrımı (%20, tabakalı, RANDOM_STATE=42) — test kümesi EN SONDA bir kez kullanılır,
- Aynı 5 katlı tabakalı CV katmanları,
- Aynı ön işleme; eksik değer atama / ölçekleme / kodlama pipeline içinde, her katmanda
  yalnızca eğitim verisinden öğrenilir.

Bu modüldeki temizlik adımları (aykırı değerlerin NaN yapılması, kategori adlarının
birleştirilmesi, zaman özniteliklerinin türetilmesi) satır bazında ve SABİT kurallarla
yapılır; veriden hiçbir istatistik öğrenmez, bu yüzden sızıntıya yol açmaz.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    average_precision_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

RANDOM_STATE = 42
TEST_SIZE = 0.20
N_FOLDS = 5
STATE = "CA"
SEVERE_THRESHOLD = 2  # Severity >= 2 -> "ağır" (pozitif sınıf)

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
RAW_CSV = DATA_DIR / "us_congestion_2016_2022_sample_2m.csv"
RAW_PARQUET = DATA_DIR / "sample_2m.parquet"
CLEAN_PARQUET = DATA_DIR / f"{STATE.lower()}_clean.parquet"

# --- Sütun grupları ----------------------------------------------------------
# Hedefi sızdıran ya da olay başladıktan SONRA bilinen sütunlar (modelden çıkarılır)
LEAKY_COLS = [
    "DelayFromTypicalTraffic(mins)",  # Severity bu gecikmeden türetiliyor
    "DelayFromFreeFlowSpeed(mins)",
    "Congestion_Speed",
    "Description",  # metin gecikme süresini ve ortalama hızı içeriyor
    "Distance(mi)",  # sıkışıklığın uzunluğu olay ilerledikçe belli olur
    "EndTime",  # olay bitince bilinir
]
# Kimlik / çok yüksek kardinalite / tek değerli / büyük ölçüde boş sütunlar
DROP_COLS = [
    "ID", "Street", "ZipCode", "WeatherStation_AirportCode", "WeatherTimeStamp",
    "City", "Country", "State", "LocalTimeZone", "WindChill(F)", "Weather_Event",
]

NUMERIC_FEATURES = [
    "Start_Lat", "Start_Lng",
    "Temperature(F)", "Humidity(%)", "Pressure(in)", "Visibility(mi)",
    "WindSpeed(mph)", "Precipitation(in)",
    "hour_sin", "hour_cos", "dow_sin", "dow_cos", "month_sin", "month_cos", "year",
]
BINARY_FEATURES = ["is_weekend", "is_rush_hour", "has_weather_event"]
CATEGORICAL_FEATURES = ["County", "WindDir", "Weather_Conditions", "road_type"]
FEATURES = NUMERIC_FEATURES + BINARY_FEATURES + CATEGORICAL_FEATURES
TARGET = "severe"

_WINDDIR_MAP = {
    "Calm": "CALM", "CALM": "CALM", "Variable": "VAR", "VAR": "VAR",
    "North": "N", "South": "S", "East": "E", "West": "W",
}
# Fiziksel olarak olanaksız ölçümler NaN yapılır (sabit kural, veriden öğrenilmez)
_VALID_RANGE = {
    "Temperature(F)": (-40, 130),
    "Humidity(%)": (0, 100),
    "Pressure(in)": (25, 32),
    "Visibility(mi)": (0, 20),
    "WindSpeed(mph)": (0, 100),
    "Precipitation(in)": (0, 5),
}


def _road_type(street: pd.Series) -> pd.Series:
    s = street.fillna("").str.strip()
    out = pd.Series("Local", index=s.index)
    out[s.str.contains(r"\b(?:Fwy|Freeway|Hwy|Highway|Expy|Expressway|Pkwy|Tollway)\b", case=False, regex=True)] = "OtherHwy"
    out[s.str.match(r"^(?:CA|SR)[- ]?\d", case=False)] = "StateHwy"
    out[s.str.match(r"^US[- ]?\d", case=False)] = "USHwy"
    out[s.str.match(r"^I[- ]?\d", case=False)] = "Interstate"
    return out


def _read_raw() -> pd.DataFrame:
    if RAW_PARQUET.exists():
        return pd.read_parquet(RAW_PARQUET)
    if not RAW_CSV.exists():
        raise FileNotFoundError(
            f"{RAW_CSV} bulunamadı. README'deki 'Veriyi edinme' adımlarını izleyin."
        )
    df = pd.read_csv(RAW_CSV, low_memory=False)
    df.to_parquet(RAW_PARQUET)
    return df


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Satır bazında, sabit kurallarla temizlik ve öznitelik türetme."""
    df = df[df["State"] == STATE].copy()

    # StartTime ofsetli (ör. -04:00) yazılmış; önce UTC'ye, sonra yerel saate çevrilir
    start = pd.to_datetime(df["StartTime"], errors="coerce", utc=True, format="mixed")
    df = df[start.notna()].copy()
    local = start[start.notna()].dt.tz_convert("US/Pacific")

    hour = local.dt.hour + local.dt.minute / 60
    dow = local.dt.dayofweek
    month = local.dt.month
    df["hour_sin"], df["hour_cos"] = np.sin(2 * np.pi * hour / 24), np.cos(2 * np.pi * hour / 24)
    df["dow_sin"], df["dow_cos"] = np.sin(2 * np.pi * dow / 7), np.cos(2 * np.pi * dow / 7)
    df["month_sin"], df["month_cos"] = np.sin(2 * np.pi * (month - 1) / 12), np.cos(2 * np.pi * (month - 1) / 12)
    df["year"] = local.dt.year
    df["is_weekend"] = (dow >= 5).astype(int)
    h = local.dt.hour
    df["is_rush_hour"] = ((dow < 5) & (h.between(7, 9) | h.between(16, 19))).astype(int)
    df["has_weather_event"] = df["Weather_Event"].notna().astype(int)
    df["road_type"] = _road_type(df["Street"])
    df["WindDir"] = df["WindDir"].replace(_WINDDIR_MAP)

    for col, (lo, hi) in _VALID_RANGE.items():
        df.loc[~df[col].between(lo, hi), col] = np.nan

    df[TARGET] = (df["Severity"] >= SEVERE_THRESHOLD).astype(int)
    df["start_local"] = local.dt.tz_localize(None)
    return df.reset_index(drop=True)


def load_data(use_cache: bool = True) -> pd.DataFrame:
    """California kayıtlarını temizlenmiş halde döndürür (Severity ve ham sütunlar dahil)."""
    if use_cache and CLEAN_PARQUET.exists():
        return pd.read_parquet(CLEAN_PARQUET)
    df = clean(_read_raw())
    df.to_parquet(CLEAN_PARQUET)
    return df


def get_split(df: pd.DataFrame | None = None):
    """Ekip genelinde SABİT eğitim/test ayrımı. Test kümesi yalnızca en sonda bir kez kullanılır."""
    if df is None:
        df = load_data()
    X, y = df[FEATURES], df[TARGET]
    return train_test_split(X, y, test_size=TEST_SIZE, stratify=y, random_state=RANDOM_STATE)


def get_cv() -> StratifiedKFold:
    return StratifiedKFold(n_splits=N_FOLDS, shuffle=True, random_state=RANDOM_STATE)


def build_preprocessor(scale: bool = True, max_categories: int = 16) -> ColumnTransformer:
    """Pipeline'ın ilk adımı. scale=False karar ağacı için kullanılabilir."""
    num_steps = [("impute", SimpleImputer(strategy="median", add_indicator=True))]
    if scale:
        num_steps.append(("scale", StandardScaler()))
    cat = Pipeline([
        ("impute", SimpleImputer(strategy="constant", fill_value="Unknown")),
        ("onehot", OneHotEncoder(handle_unknown="infrequent_if_exist",
                                 max_categories=max_categories, sparse_output=False)),
    ])
    return ColumnTransformer([
        ("num", Pipeline(num_steps), NUMERIC_FEATURES),
        ("bin", "passthrough", BINARY_FEATURES),
        ("cat", cat, CATEGORICAL_FEATURES),
    ])


def scores(y_true, proba, threshold: float = 0.5) -> dict:
    """Projenin ortak metrikleri. Gerekçe: pozitif sınıf azınlıkta -> PR-AUC; ağır
    sıkışıklığı kaçırmak maliyetli -> recall; iki sınıfın dengeli başarısı -> macro-F1."""
    pred = (proba >= threshold).astype(int)
    return {
        "PR-AUC": average_precision_score(y_true, proba),
        "ROC-AUC": roc_auc_score(y_true, proba) if len(np.unique(proba)) > 1 else 0.5,
        "Recall (ağır)": recall_score(y_true, pred, zero_division=0),
        "Precision (ağır)": precision_score(y_true, pred, zero_division=0),
        "Macro-F1": f1_score(y_true, pred, average="macro", zero_division=0),
    }


def evaluate_cv(model, X, y, cv=None, verbose: bool = True):
    """Modeli ortak CV katmanlarında değerlendirir.

    Dönüş: (katman skorları DataFrame'i, katman dışı (out-of-fold) olasılıklar).
    OOF olasılıklar karar eşiğini test kümesine dokunmadan seçmek için kullanılır.
    """
    from sklearn.base import clone

    cv = cv or get_cv()
    oof = np.zeros(len(y), dtype=float)
    rows = []
    for i, (tr, va) in enumerate(cv.split(X, y), 1):
        m = clone(model).fit(X.iloc[tr], y.iloc[tr])
        p = m.predict_proba(X.iloc[va])[:, 1]
        oof[va] = p
        rows.append(scores(y.iloc[va], p))
        if verbose:
            print(f"katman {i}: " + ", ".join(f"{k}={v:.3f}" for k, v in rows[-1].items()))
    return pd.DataFrame(rows), oof


def summarize(fold_scores: pd.DataFrame, name: str) -> pd.Series:
    """Katmanlar boyunca 'ortalama ± std' satırı."""
    return pd.Series(
        {c: f"{fold_scores[c].mean():.3f} ± {fold_scores[c].std():.3f}" for c in fold_scores.columns},
        name=name,
    )
