"""
12 GB boyutundaki tam US Traffic Congestions (2016–2022) CSV dosyasını
bellek dostu parçalarla (chunked) okuyup California (CA) kayıtlarını filtreler,
common.clean() ile temizler ve tabakalı örnekleme ile 300.000 satır olarak
data/ca_full_300k.parquet dosyasına kaydeder.

İSTEĞE BAĞLIDIR: ekip sonuçları 2 milyonluk resmî örnek sürümle (README) üretilir.
Çıktı, common.load_data()'nın okuduğu data/ca_clean.parquet dosyasına bilerek yazılmaz;
aksi halde ortak eğitim/test ayrımı sessizce değişir.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import common as C

OUT_PARQUET = C.DATA_DIR / "ca_full_300k.parquet"


def find_full_csv() -> Path:
    candidates = [
        ROOT / "us_congestion_2016_2022.csv",
        C.DATA_DIR / "us_congestion_2016_2022.csv",
        C.RAW_CSV,
    ]
    for p in candidates:
        if p.exists():
            return p
    raise FileNotFoundError(
        "Veri dosyası bulunamadı. Beklenen konumlardan biri:\n"
        + "\n".join(f" - {c}" for c in candidates)
    )


def main(target_rows: int = 300_000, chunksize: int = 500_000) -> None:
    t0 = time.perf_counter()
    csv_path = find_full_csv()
    C.DATA_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Kaynak dosya: {csv_path} ({csv_path.stat().st_size / (1024**3):.2f} GB)")

    total_rows = 0
    ca_clean_parts = []

    for i, chunk in enumerate(pd.read_csv(csv_path, chunksize=chunksize, low_memory=False), start=1):
        total_rows += len(chunk)
        ca_chunk = chunk[chunk["State"] == C.STATE]
        if not ca_chunk.empty:
            cleaned = C.clean(ca_chunk)
            keep_cols = ["Severity", C.TARGET, "start_local"] + C.FEATURES
            ca_clean_parts.append(cleaned[keep_cols])
        if i % 10 == 0:
            ca_so_far = sum(len(p) for p in ca_clean_parts)
            print(f"  İşlenen: {total_rows:,} satır | CA temizlenen: {ca_so_far:,} satır ({time.perf_counter() - t0:.1f}s)")

    df_ca = pd.concat(ca_clean_parts, ignore_index=True)
    print(f"\nToplam okunan ABD satırı: {total_rows:,}")
    print(f"Toplam temizlenmiş CA satırı: {len(df_ca):,}")
    print("Tam CA Severity dağılımı:")
    print(df_ca["Severity"].value_counts().sort_index())
    print(f"Tam CA ağır sınıf (Severity >= {C.SEVERE_THRESHOLD}) oranı: {df_ca[C.TARGET].mean():.4%}")

    if len(df_ca) > target_rows:
        df_sample, _ = train_test_split(
            df_ca,
            train_size=target_rows,
            stratify=df_ca["Severity"],
            random_state=C.RANDOM_STATE,
        )
        df_sample = df_sample.reset_index(drop=True)
        print(f"\nTabakalı örnekleme uygulandı -> {len(df_sample):,} satır (Severity dağılımı korundu)")
    else:
        df_sample = df_ca

    print("Örneklem Severity dağılımı:")
    print(df_sample["Severity"].value_counts().sort_index())
    print(f"Örneklem ağır sınıf oranı: {df_sample[C.TARGET].mean():.4%}")

    df_sample.to_parquet(OUT_PARQUET, index=False)
    print(f"\nKaydedildi -> {OUT_PARQUET} (Toplam süre: {time.perf_counter() - t0:.1f}s)")


if __name__ == "__main__":
    main()
