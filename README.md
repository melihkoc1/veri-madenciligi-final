# TrafiX — Trafik sıkışıklığının ciddiyet tahmini

FET445 Veri Madenciliği Final Projesi · Ekip **TrafiX**

| Üye | Öğrenci no | Sorumluluk |
|---|---|---|
| Melih Erdem KOÇOĞLU | 23040301064 | Ortak veri hazırlığı ve pipeline, k-NN |
| Ali Zeynel SÖNMEZ | 23040301053 | EDA, lojistik regresyon, sunum |
| Ahmet Baran VARDAR | 23040301112 | Karar ağacı, ortak değerlendirme ve raporlama |

**Araştırma sorusu:** Bir trafik sıkışıklığı başladığı anda, yalnızca o anda bilinen zaman, konum ve hava durumu bilgileriyle bu sıkışıklığın *ağır* (Severity ≥ 2) olup olmayacağını tahmin edebilir miyiz?

**Rota:** Sınıflandırma — k-NN, lojistik regresyon ve karar ağacı aynı veri ayrımı, aynı CV katmanları ve aynı ön işleme ile karşılaştırılır; her modelin yanında çoğunluk sınıfı temel modeli raporlanır.

## Rapor

- **Final raporu:** [`docs/MelihErdemKocoglu_23040301064_AliZeynelSonmez_23040301053_AhmetBaranVardar_23040301112_TrafiX_FET445_ProjectReport.pdf`](docs/MelihErdemKocoglu_23040301064_AliZeynelSonmez_23040301053_AhmetBaranVardar_23040301112_TrafiX_FET445_ProjectReport.pdf)
- **Proje önerisi:** [`docs/AhmetBaranVARDAR_23040301112_TrafiX_FET445_ProjectOutline.pdf`](docs/AhmetBaranVARDAR_23040301112_TrafiX_FET445_ProjectOutline.pdf)

## Sunum

- **Sunum videosu (YouTube):** <https://youtu.be/6PR3M-aNXwE>
- **Video dosyası:** [`sunum/MelihErdemKocoglu_23040301064_AliZeynelSonmez_23040301053_AhmetBaranVardar_23040301112_TrafiX_FET445_Presentation.mp4`](sunum/MelihErdemKocoglu_23040301064_AliZeynelSonmez_23040301053_AhmetBaranVardar_23040301112_TrafiX_FET445_Presentation.mp4) (9 dk 19 sn)
- **PowerPoint sunumu:** [`sunum/MelihErdemKocoglu_23040301064_AliZeynelSonmez_23040301053_AhmetBaranVardar_23040301112_TrafiX_FET445_Presentation.pptx`](sunum/MelihErdemKocoglu_23040301064_AliZeynelSonmez_23040301053_AhmetBaranVardar_23040301112_TrafiX_FET445_Presentation.pptx) (konuşma metni slayt notlarında)

## Depo yapısı

```
src/common.py          Ortak veri hazırlığı: filtre, hedef, sabit test ayrımı, CV katmanları,
                       ön işleme pipeline'ı ve ortak metrikler. Ekipteki herkes bunu kullanır.
src/eval_protocol.py   Değerlendirme Ölçütleri (Madde 3–7) için ortak protokol yardımcıları
                       (OOF eşik seçimi, CV ort±ss, aşırı öğrenme farkı, süre ve rapor tablosu).
notebooks/             Numaralı notebook'lar (<AdSoyad>_<No>_TrafiX_FET445_<n>.ipynb)
results/               Kaydedilen sonuç tabloları (.csv) ve şekiller (figures/)
docs/                  Final raporu (.pdf) ve proje önerisi (.pdf)
sunum/                 Sunum videosu (.mp4) ve PowerPoint sunumu (.pptx)
data/                  Veri (depoya konmaz, aşağıdaki adımlarla indirilir)
```

| Notebook | İçerik |
|---|---|
| `MelihErdemKocoglu_23040301064_TrafiX_FET445_1.ipynb` | Veri hazırlığı, hedef tanımı, sızıntı kontrolü, ortak ayrım |
| `MelihErdemKocoglu_23040301064_TrafiX_FET445_2.ipynb` | k-NN: temel model, hiperparametre arama, öğrenme eğrisi, eşik seçimi, test, alt grup analizi |
| `AliZeynelSonmez_23040301053_TrafiX_FET445_1.ipynb` | Keşifsel veri analizi: eksik/aykırı değerler, hedef eşiği, sızıntı ölçümü, hedefle ilişkiler ve etkileşimler |
| `AliZeynelSonmez_23040301053_TrafiX_FET445_2.ipynb` | Lojistik regresyon: L1/L2, C ve sınıf ağırlığı araması, gömülü (L1) öznitelik seçimi, etkileşimli model, zaman testi, karşılaştırma modelleri, katsayı ve alt grup analizi |
| `AhmetBaranVardar_23040301112_TrafiX_FET445_1.ipynb` | Ahmet Baran modelleme: RFE öznitelik seçimi + Dummy, Karar Ağacı, Lojistik Regresyon, Random Forest, HistGradientBoosting, OOF eşik, hata analizi ve Madde 6 tablosu |
| `AhmetBaranVardar_23040301112_TrafiX_FET445_2.ipynb` | Ortak ekip değerlendirmesi: tüm üye sonuçlarını tek tabloda (Madde 7) birleştirme ve karşılaştırma grafikleri |

## Veriyi edinme

Veri seti: S. Moosavi, *US Traffic Congestions (2016–2022)*, Kaggle, lisans CC BY-NC-SA 4.0 —
<https://www.kaggle.com/datasets/sobhanmoosavi/us-traffic-congestions-2016-2022>

Projede veri sahibinin yayımladığı **2 milyon kayıtlık örnek sürüm** kullanılır (`us_congestion_2016_2022_sample_2m.csv`, ~773 MB).

1. Kaggle hesabınızdan bir API token'ı oluşturun (Kaggle → Settings → API) ve `~/.kaggle/` altına kaydedin.
2. Depo kök dizininde:

```bash
kaggle datasets download sobhanmoosavi/us-traffic-congestions-2016-2022 \
    -f us_congestion_2016_2022_sample_2m/us_congestion_2016_2022_sample_2m.csv -p data
```

3. İnen `.zip` dosyasını açın; sonuçta `data/us_congestion_2016_2022_sample_2m.csv` bulunmalıdır. (Alternatif: dosyayı Kaggle sayfasından elle indirip aynı yere koyun.)

`src/common.py` ilk çalıştırmada CSV'yi okuyup `data/` altına hızlı okunabilir `.parquet` önbellekleri yazar.

## Kurulum ve yeniden üretme

Python 3.12 ile test edilmiştir (scikit-learn 1.8, pandas 3.1).

```bash
python -m venv .venv
.venv/Scripts/activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

Notebook'ları sırayla çalıştırın (Jupyter'de *Run All* ya da komut satırından):

```bash
cd notebooks
jupyter nbconvert --to notebook --execute --inplace MelihErdemKocoglu_23040301064_TrafiX_FET445_1.ipynb
jupyter nbconvert --to notebook --execute --inplace MelihErdemKocoglu_23040301064_TrafiX_FET445_2.ipynb
jupyter nbconvert --to notebook --execute --inplace AliZeynelSonmez_23040301053_TrafiX_FET445_1.ipynb
jupyter nbconvert --to notebook --execute --inplace AliZeynelSonmez_23040301053_TrafiX_FET445_2.ipynb
jupyter nbconvert --to notebook --execute --inplace AhmetBaranVardar_23040301112_TrafiX_FET445_1.ipynb
jupyter nbconvert --to notebook --execute --inplace AhmetBaranVardar_23040301112_TrafiX_FET445_2.ipynb
```

**Google Colab:** Ali Zeynel'in notebook'ları tek başına da çalışır. Notebook'u Colab'a yükleyip *Tümünü çalıştır* demek yeterlidir; ilk hücre depoyu klonlar ve örnek veriyi Kaggle'dan (hesap gerekmeden) indirir.

Tüm rastgelelik `RANDOM_STATE = 42` ile sabittir. k-NN notebook'u sıradan bir dizüstü bilgisayarda yaklaşık 15–30 dakika sürer.

## Ortak değerlendirme kuralları (ekip için)

Diğer modeller de adil karşılaştırma için şu şekilde başlamalıdır:

```python
import sys; sys.path.insert(0, "../src")
import common as C
df = C.load_data()
X_train, X_test, y_train, y_test = C.get_split(df)   # test kümesi en sonda, bir kez
cv = C.get_cv()                                       # aynı 5 katman
pipe = Pipeline([("pre", C.build_preprocessor()), ("clf", <model>)])   # karar ağacı: scale=False
folds, oof = C.evaluate_cv(pipe, X_train, y_train, cv)
C.summarize(folds, "<model adı>")                      # ortalama ± std
```

- **Hedef:** `Severity ≥ 2` → ağır (pozitif, %26,3). California, 345.985 kayıt.
- **Çıkarılan sızıntılı sütunlar:** `DelayFromTypicalTraffic(mins)`, `DelayFromFreeFlowSpeed(mins)`, `Congestion_Speed`, `Description`, `Distance(mi)`, `EndTime`.
- **Metrikler:** PR-AUC (ana ölçüt), ağır sınıf recall, macro-F1; ek olarak ROC-AUC ve precision.
- **Eşik:** Test kümesi kullanılmadan, eğitim verisindeki katman dışı (OOF) tahminlerle seçilir.

## Kaynakça

[1] S. Moosavi, "US Traffic Congestions (2016–2022)," Kaggle. [Online]. Available: https://www.kaggle.com/datasets/sobhanmoosavi/us-traffic-congestions-2016-2022

[2] S. Moosavi, M. H. Samavatian, A. Nandi, S. Parthasarathy, and R. Ramnath, "Short and long-term pattern discovery over large-scale geo-spatiotemporal data," in *Proc. 25th ACM SIGKDD Int. Conf. Knowledge Discovery & Data Mining*, 2019, pp. 2905–2913.

[3] F. Pedregosa *et al.*, "Scikit-learn: Machine learning in Python," *J. Mach. Learn. Res.*, vol. 12, pp. 2825–2830, 2011.
