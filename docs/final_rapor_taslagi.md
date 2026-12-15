# FET445 Veri Madenciliği Final Raporu Taslağı — Ekip TrafiX

> **Kullanım Notu:** Bu taslak, **Proje Önerisi (§1–§10)** ve **Final Projesi Değerlendirme Ölçütleri — Modelleme Aşaması (Madde 1–8)** belgeleriyle birebir uyumlu olacak şekilde hazırlanmıştır. Word şablonunda **en fazla 15–20 sayfa** (kaynakça ve ekler hariç) olacak biçimde doldurulmalıdır.

---

## Başlık ve Ekip Bilgileri
- **Başlık:** Trafik Sıkışıklığı Başlangıcında Ağır Sıkışıklık Riskinin Zaman, Konum ve Hava Durumu Bilgisiyle Tahmini
- **Ekip Adı:** TrafiX · **Ders:** Veri Madenciliği (FET445) · **Rota:** Sınıflandırma
- **GitHub Deposu:** https://github.com/melihkoc1/veri-madenciligi-final
- **Üyeler:**
  - Melih Erdem KOÇOĞLU (23040301064)
  - Ali Zeynel SÖNMEZ (23040301053)
  - Ahmet Baran VARDAR (23040301112)

---

## 1. Problem Tanımı ve Araştırma Sorusu *(Proje Önerisi §1)*
- **Araştırma sorusu:** Bir trafik sıkışıklığı başladığı anda, yalnızca o anda bilinen zaman, konum ve hava durumu bilgileriyle bu sıkışıklığın ağır (`Severity >= 2`) olup olmayacağını tahmin edebilir miyiz?
- **Pratik değer:** Trafik yönetim merkezlerinin ve navigasyon servislerinin ağır sıkışıklık riski taşıyan olaylara erken müdahale etmesi, saha ekiplerini ve alternatif rota önerilerini önceliklendirmesi.
- **Kapsam:** ABD genelindeki kayıtlardan California (`CA`) eyaleti seçilmiştir (345.985 kayıt, %26,3 ağır sınıf oranı).
- **Başarı ölçütü:** Birincil ölçüt **PR-AUC** değerinin çoğunluk sınıfı kukla modelinin (0,263) açıkça üzerinde olması; ağır sınıf **Recall** ve **Macro-F1** değerlerinin kukla modelden belirgin biçimde yüksek olması.

---

## 2. Veri Seti Tanıtımı ve Veri Sözlüğü *(Ölçütler Madde 1; Öneri §4.1, §4.2, §4.3)*
- **Kaynak ve Lisans:** S. Moosavi, *US Traffic Congestions (2016–2022)* [1], KDD 2019 toplama yöntemi [2], lisans **CC BY-NC-SA 4.0** (ticari olmayan akademik kullanıma açık, kişisel veri içermez).
- **Veri toplama:** Şubat 2016 – Eylül 2022 arası ABD/eyalet ulaştırma bakanlıkları, kolluk kuvvetleri, trafik kameraları ve yol sensörleri API'leri; tam veri setindeki **33.304.199** kayıttan California (`CA`) eyaleti filtrelenmiş (**5.757.431** kayıt) ve Proje Önerisi doğrultusunda `Severity` dağılımını koruyan tabakalı örnekleme ile **300.000** satıra indirilmiştir (240.000 eğitim / 60.000 test). *(Not: Melih Erdem KOÇOĞLU'nun ilk `k-NN` denemeleri veri sahibinin 2 milyonluk resmî örnek sürümündeki 345.985 CA kaydı üzerinde yürütülmüştür; her iki örneklemde de ağır sınıf oranı %26,34 düzeyindedir.)*
- **Bir satırın temsili:** Tekil bir trafik sıkışıklığı olayını, başlangıç zamanını/konumunu, en yakın havalimanı hava gözlemini ve olay ciddiyetini (`Severity`) temsil eder.
- **Hedef değişken dağılımı:** `Severity` 0–4 arası sıralıdır (`0: 72.187`, `1: 148.799`, `2: 69.155`, `3: 9.858`, `4: 1`); `Severity >= 2` ikili "ağır" sınıf (**%26,338**), `Severity < 2` "ağır değil" (**%73,662**).

### Veri Sözlüğü Tablosu *(Madde 1 gereği her değişken için tam tablo)*
| Değişken | Açıklama | Tür | Birim / Kategoriler | Eksik (%) | Rol |
|---|---|---|---|---|---|
| `Severity` | Sıkışıklık ciddiyet seviyesi (`>=2` → ağır) | Sıralı → İkili | 0–4 → {0, 1} | *EDA'dan doldur* | **Hedef (`severe`)** |
| `Start_Lat`, `Start_Lng` | Sıkışıklık başlangıç enlem ve boylamı | Sayısal | Derece | *EDA'dan* | Öznitelik |
| `Temperature(F)` | Hava sıcaklığı | Sayısal | °F | *EDA'dan* | Öznitelik |
| `Humidity(%)` | Bağıl nem | Sayısal | % (0–100) | *EDA'dan* | Öznitelik |
| `Pressure(in)` | Atmosferik basınç | Sayısal | inHg | *EDA'dan* | Öznitelik |
| `Visibility(mi)` | Görüş mesafesi | Sayısal | Mil | *EDA'dan* | Öznitelik |
| `WindSpeed(mph)` | Rüzgar hızı | Sayısal | mil/saat | *EDA'dan* | Öznitelik |
| `Precipitation(in)` | Yağış miktarı | Sayısal | İnç | *EDA'dan* | Öznitelik |
| `County` | İlçe adı (sıkışıklığın konumu) | Kategorik | CA ilçeleri (Top-16 + infrequent) | *EDA'dan* | Öznitelik |
| `WindDir` | Rüzgar yönü (birleştirilmiş) | Kategorik | N, S, E, W, CALM, VAR vb. | *EDA'dan* | Öznitelik |
| `Weather_Conditions` | Hava durumu açıklaması | Kategorik | Fair, Cloudy, Light Rain vb. | *EDA'dan* | Öznitelik |
| `road_type` *(türetilmiş)* | `Street` sütunundan yol sınıfı | Kategorik | Interstate, StateHwy, USHwy, OtherHwy, Local | 0% | Öznitelik |
| `hour_sin/cos`, `dow_sin/cos`, `month_sin/cos`, `year` | `StartTime` (US/Pacific) döngüsel zaman | Sayısal | [-1, 1], yıl | 0% | Öznitelik |
| `is_weekend`, `is_rush_hour`, `has_weather_event` | Hafta sonu, yoğun saat, hava olayı varlığı | İkili | {0, 1} | 0% | Öznitelik |
| `DelayFromTypicalTraffic(mins)`, `DelayFromFreeFlowSpeed(mins)`, `Congestion_Speed`, `Description` | Ciddiyeti doğrudan tanımlayan gecikme/hız bilgileri | Sayısal/Kat./Metin | — | — | **Dışarıda (Sızıntı)** |
| `Distance(mi)`, `EndTime` | Olay ilerledikçe/bittikten sonra bilinen bilgiler | Sayısal/Zaman | — | — | **Dışarıda (Sızıntı)** |
| `ID`, `Street`, `ZipCode`, `WeatherStation_AirportCode`, `WeatherTimeStamp` | Kimlik veya aşırı yüksek kardinalite | Kimlik/Yüksek Kard. | — | — | **Dışarıda** |
| `Country`, `State`, `LocalTimeZone`, `WindChill(F)`, `Weather_Event` | CA sonrası tek değerli / aşırı eksik / ikiliye dönüştürüldü | Tek değerli/Eksik | — | — | **Dışarıda** |

---

## 3. Keşifsel Veri Analizi (EDA) ve Görselleştirme *(Ölçütler Madde 2)*
*(Not: `MelihErdemKocoglu_..._1.ipynb` ve Ali Zeynel'in EDA defterindeki grafikler buraya eklenir; her grafik için başlık, etiketli eksenler/birimler ve **"grafiğin ne gösterdiği + hangi kararı desteklediği"** cümlesi yazılır.)*
- Eyalet dağılımı ve California seçimi (`01_eyalet_severity.png`)
- `Severity` dağılımı, yıllara göre değişim (`01_agir_orani.png`)
- Sızıntı kanıtları: `DelayFromTypicalTraffic` ve `Congestion_Speed` ile `Severity` ilişkisi
- Eksik değer oranları, fiziksel aralık dışı aykırı değerlerin `NaN` yapılması ve korelasyon analizi

---

## 4. Öznitelik Mühendisliği ve Öznitelik Seçimi *(Ölçütler Madde 3)*
- **Ortak prosedür (`src/common.py`):** Döngüsel zaman dönüşümleri, `road_type`, `is_weekend`, `is_rush_hour`, `has_weather_event`, fiziksel aralık temizliği, Pipeline içi medyan imputasyon (`add_indicator=True`), `"Unknown"` ile kategorik doldurma ve `OneHotEncoder(max_categories=16)`.
- **Bireysel Öznitelik Seçim Yolları:**
  - **Melih Erdem KOÇOĞLU:** Tüm öznitelikler (ortak referans) / [ekleyeceği seçim tekniği]
  - **Ali Zeynel SÖNMEZ:** [Filtre / Gömülü L1 vb. tekniği]
  - **Ahmet Baran VARDAR:** **Sarmalayıcı Yöntem — Karar Ağacı Tabanlı RFE (`n_features_to_select=25, step=15`)** + Tüm öznitelikler referansı. Seçim her CV katmanının içinde `Pipeline` içinde uygulanmıştır. Seçilen öznitelikler ve gerekçesi (`03_ahmet_rfe_secilen_oznitelikler.png`).

---

## 5. Modelleme Yöntemleri ve Değerlendirme Protokolü *(Ölçütler Madde 4, 5, 6; Öneri §6–§8)*
- **Ortak bölme:** %80 eğitim (276.788) / %20 test (69.197), tabakalı, `RANDOM_STATE=42`. Test kümesi yalnızca en sonda **bir kez** kullanılmıştır.
- **Ortak CV:** 5-katlı tabakalı ÇD (`StratifiedKFold(n_splits=5, shuffle=True, random_state=42)`). Sınıf dengesizliği `class_weight="balanced"` (veya `balanced_subsample`) ile katmanların içinde ele alınmıştır.
- **Ölçütlerin gerekçesi:** PR-AUC (azınlık sınıfı %26,3 için ROC-AUC'den daha ayırt edici birincil ölçüt), Ağır Sınıf Recall (ağır sıkışıklığı kaçırmanın maliyeti yüksek), Macro-F1 (iki sınıftaki dengeli başarı).
- **Karar eşiği:** Eğitim katman dışı (OOF) olasılıkları üzerinden seçilmiştir.

### Zorunlu Ekip Karşılaştırma Tablosu *(Ölçütler Madde 7 — `results/ortak_ekip_tablosu.csv`)*
| Üye | Öznitelik Seçim Yolu | Kategori | Model | ÇD PR-AUC (Ort ± SS) | ÇD Ağır Recall (Ort ± SS) | ÇD Macro-F1 (Ort ± SS) | Test PR-AUC | Test Ağır Recall | Test Macro-F1 | Eğitim Süresi (sn) |
|---|---|---|---|---|---|---|---|---|---|---|
| Ahmet Baran VARDAR | RFE (Sarmalayıcı) (25) | Topluluk | **HistGradientBoostingClassifier** | 0.537 ± 0.005 | 0.617 ± 0.016 | 0.684 ± 0.003 | **0.5389** | 0.6429 | **0.6885** | 8.85 |
| Ahmet Baran VARDAR | Tüm öznitelikler (77) | Topluluk | HistGradientBoostingClassifier | **0.539 ± 0.005** | 0.631 ± 0.006 | **0.685 ± 0.003** | 0.5379 | 0.6390 | 0.6877 | 2.05 |
| Ahmet Baran VARDAR | RFE (Sarmalayıcı) (25) | Topluluk | RandomForestClassifier | 0.518 ± 0.004 | 0.597 ± 0.012 | 0.672 ± 0.002 | 0.5140 | 0.5974 | 0.6693 | 19.04 |
| Ahmet Baran VARDAR | RFE (Sarmalayıcı) (25) | Temel | DecisionTreeClassifier | 0.500 ± 0.004 | 0.603 ± 0.008 | 0.666 ± 0.002 | 0.5042 | 0.6152 | 0.6677 | 8.56 |
| Ahmet Baran VARDAR | Tüm öznitelikler (77) | Temel | DecisionTreeClassifier | 0.499 ± 0.003 | 0.604 ± 0.006 | 0.665 ± 0.002 | 0.5034 | 0.6228 | 0.6684 | 2.77 |
| Ahmet Baran VARDAR | Tüm öznitelikler (77) | Topluluk | RandomForestClassifier | 0.495 ± 0.005 | 0.573 ± 0.002 | 0.662 ± 0.001 | 0.4960 | 0.5748 | 0.6649 | 9.97 |
| Melih Erdem KOÇOĞLU | Tüm öznitelikler (Referans) | Temel | k-NN (k=201, eşik=0.25 OOF) | 0.477 ± 0.002 | **0.789 ± 0.003** | 0.612 ± 0.002 | 0.4848 | **0.7960** | 0.6147 | - |
| Melih Erdem KOÇOĞLU | Tüm öznitelikler (Referans) | Temel | k-NN (k=201, eşik=0.50) | 0.477 ± 0.002 | 0.073 ± 0.003 | 0.491 ± 0.003 | 0.4848 | 0.0844 | 0.4993 | - |
| Ahmet Baran VARDAR | Tüm öznitelikler (77) | Temel | LogisticRegression | 0.430 ± 0.004 | 0.563 ± 0.002 | 0.617 ± 0.002 | 0.4315 | 0.5649 | 0.6175 | 1.48 |
| Ahmet Baran VARDAR | RFE (Sarmalayıcı) (25) | Temel | LogisticRegression | 0.428 ± 0.004 | 0.533 ± 0.021 | 0.616 ± 0.003 | 0.4297 | 0.5476 | 0.6143 | 7.90 |
| Ahmet Baran VARDAR | Tüm öznitelikler (77) | Kukla | DummyClassifier (most_frequent) | 0.263 ± 0.000 | 0.000 ± 0.000 | 0.424 ± 0.000 | 0.2634 | 0.0000 | 0.4242 | **0.67** |
| Melih Erdem KOÇOĞLU | Tüm öznitelikler (Referans) | Kukla | DummyClassifier (most_frequent) | 0.263 ± 0.000 | 0.000 ± 0.000 | 0.424 ± 0.000 | 0.2632 | 0.0000 | 0.4242 | - |
*(Ali Zeynel SÖNMEZ sonuçları `results/ali*.csv` eklendiğinde `AhmetBaranVardar_23040301112_TrafiX_FET445_2.ipynb` çalıştırılarak bu tabloya otomatik eklenecektir.)*

- **Genel olarak en iyi kombinasyon ve nedeni:** Şu ana kadarki sonuçlarda en yüksek birincil ölçüt ve dengeli F1 performansı **HistGradientBoostingClassifier** ile elde edilmiştir (Test `PR-AUC = 0.5389` [RFE-25] / `0.5379` [Tüm-77], `Macro-F1 = 0.6885` / `0.6877`, eğitim süresi 2,05–8,85 sn). Doğrusal `LogisticRegression`'ın (`PR-AUC = 0.4315`) belirgin biçimde geride kalması, zaman–konum–yol türü arasındaki doğrusal olmayan etkileşimlerin (`year × Start_Lat/Start_Lng × road_type`) gradyan artırma ağaçları tarafından çok daha iyi yakalandığını göstermektedir.

---

## 6. Yorumlama, Hata Analizi ve Sınırlılıklar *(Ölçütler Madde 7; Öneri §10)*
- **En iyi modelin öznitelik önemleri:** `03_ahmet_en_iyi_model_hata_ve_onem.png` (permütasyon önemi ve karar ağacı kuralları).
- **Tipik hatalar ve alt grup analizi:**
  - **İlçe grubu:** `Los Angeles` kayıtlarında `PR-AUC = 0.551`, `Recall = 0.699`, `Macro-F1 = 0.704` iken diğer ilçelerde `PR-AUC = 0.530`, `Recall = 0.601`, `Macro-F1 = 0.676` elde edilmiştir.
  - **Yol türü (`road_type`):** `Interstate` otoyollarında `PR-AUC = 0.588` ve `Recall = 0.805` ile yüksek yakalama sağlanırken, `Local` yollarda `PR-AUC = 0.375` ve `Recall = 0.204` düzeyinde kalmıştır (yerel yollardaki ani/kısa süreli ağır sıkışıklıklar hava/saat bilgisiyle öngörülememektedir).
  - **Yoğun saat (`is_rush_hour`):** Yoğun saatlerde `Macro-F1 = 0.693` (`PR-AUC = 0.538`), yoğun saat dışında `0.683` (`PR-AUC = 0.538`) ölçülmüştür.
- **İşe yaramayan denemeler:**
  - Varsayılan `0.50` karar eşiğinin kullanılması (`k-NN`'de `Recall = 0.084`, `Macro-F1 = 0.499`), sınıf dengesizliği nedeniyle ağır olayların çoğunu kaçırmıştır; OOF eşik seçimi bunu çözmüştür.
  - Doğrusal `LogisticRegression` (`Test PR-AUC = 0.4315`), konumsal ve yol-türü etkileşimlerini modelleyemediği için tekil `DecisionTreeClassifier`'ın (`0.5042`) dahi gerisinde kalmıştır.
  - `RandomForestClassifier` tüm 77 one-hot öznitelikle (`PR-AUC = 0.4960`) seyrek/düşük bilgi taşıyan sütunlardan etkilenmiş; `RFE-25` ile boyut indirgendiğinde `0.5140`'a yükselmiştir.
- **Sınırlılıklar:**
  1. Hava durumu ölçümleri en yakın havalimanı istasyonundan gelmektedir (mikro-iklim farkları).
  2. Kentsel yollar ve Los Angeles bölgesi veri setinde daha yoğun temsil edilmektedir.
  3. Yıllar arasında ağır sıkışıklık oranında kayma (2016 vs 2020) mevcuttur; sonuçlar yalnızca California bağlamında yorumlanmalıdır.
  4. `Severity` etiketi veri sağlayıcısının tanımına bağlıdır.

---

## 7. Ekip Üyelerinin Katkı Beyanları *(Ölçütler Madde 7)*
- **Melih Erdem KOÇOĞLU (23040301064):** Ortak veri hazırlığı, sızıntı analizi ve `src/common.py` boru hattı; k-NN ve bireysel modelleme defterleri.
- **Ali Zeynel SÖNMEZ (23040301053):** Keşifsel veri analizi (EDA), lojistik regresyon ve bireysel modelleme/öznitelik seçimi defteri.
- **Ahmet Baran VARDAR (23040301112):** Ortak değerlendirme protokolü genişletmesi (`src/eval_protocol.py`), RFE sarmalayıcı öznitelik seçimi, karar ağacı + temel/topluluk modelleri (`RandomForest`, `HistGradientBoosting`), alt grup/hata analizi, ortak ekip değerlendirme defteri ve final raporunun derlenmesi.

---

## Kaynakça *(IEEE Biçiminde)*
[1] S. Moosavi, "US Traffic Congestions (2016–2022)," Kaggle. [Çevrimiçi]. Erişim: https://www.kaggle.com/datasets/sobhanmoosavi/us-traffic-congestions-2016-2022  
[2] S. Moosavi, M. H. Samavatian, A. Nandi, S. Parthasarathy ve R. Ramnath, "Short and long-term pattern discovery over large-scale geo-spatiotemporal data," *Proc. 25th ACM SIGKDD Int. Conf. Knowledge Discovery & Data Mining*, 2019, ss. 2905–2913.  
[3] F. Pedregosa vd., "Scikit-learn: Machine learning in Python," *Journal of Machine Learning Research*, cilt 12, ss. 2825–2830, 2011.
