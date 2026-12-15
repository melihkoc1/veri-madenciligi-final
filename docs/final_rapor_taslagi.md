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

> **Bölüm numaraları:** §1, §4.1–§4.3, §6, §7, §8 ve §10 Proje Önerisi'ndeki "→ Rapor §" eşlemesinden alınmıştır. `[şablonla doğrula]` işaretli bölümlerin numarası ve başlığı Word rapor şablonuna göre kesinleştirilmelidir.

---

## 1. Problem Tanımı ve Araştırma Sorusu *(Öneri 1)*
- **Araştırma sorusu:** Bir trafik sıkışıklığı başladığı anda, yalnızca o anda bilinen zaman, konum ve hava durumu bilgileriyle bu sıkışıklığın ağır (`Severity >= 2`) olup olmayacağını tahmin edebilir miyiz?
- **Pratik değer:** Trafik yönetim merkezlerinin ve navigasyon servislerinin ağır sıkışıklık riski taşıyan olaylara erken müdahale etmesi, saha ekiplerini ve alternatif rota önerilerini önceliklendirmesi.
- **Kapsam:** ABD genelindeki kayıtlardan California (`CA`) eyaleti seçilmiştir (345.985 kayıt, %26,3 ağır sınıf oranı).
- **Başarı ölçütü:** Birincil ölçüt **PR-AUC** değerinin çoğunluk sınıfı kukla modelinin (0,263) açıkça üzerinde olması; ağır sınıf **Recall** ve **Macro-F1** değerlerinin kukla modelden belirgin biçimde yüksek olması.

---

## 2–3. `[şablonla doğrula]`
*(Öneride bu bölümlere eşlenen içerik yok; başlıklar Word şablonundan alınmalı.)*

---

## 4. Veri Seti *(Ölçütler Madde 1–2; Öneri 2–3)*

### 4.1 Kaynak ve Veri Toplama
- **Kaynak ve Lisans:** S. Moosavi, *US Traffic Congestions (2016–2022)* [1], KDD 2019 toplama yöntemi [2], lisans **CC BY-NC-SA 4.0** (ticari olmayan akademik kullanıma açık, kişisel veri içermez).
- **Veri toplama:** Şubat 2016 – Eylül 2022 arası ABD/eyalet ulaştırma bakanlıkları, kolluk kuvvetleri, trafik kameraları ve yol sensörleri API'leri; veri sahibinin yayımladığı **2 milyon** kayıtlık resmî örnek sürümden California (`CA`) filtrelenmiş ve başlangıç zamanı okunamayan 270 satır çıkarılarak **345.985** kayıt elde edilmiştir (276.788 eğitim / 69.197 test). Tüm üyeler aynı veriyi ve aynı ayrımı kullanır.
- **Bir satırın temsili:** Tekil bir trafik sıkışıklığı olayını, başlangıç zamanını/konumunu, en yakın havalimanı hava gözlemini ve olay ciddiyetini (`Severity`) temsil eder.

### 4.2 Öznitelik Türleri ve Veri Sözlüğü
| Değişken | Açıklama | Tür | Birim / Kategoriler | Eksik (%) | Rol |
|---|---|---|---|---|---|
| `Severity` | Sıkışıklık ciddiyet seviyesi (`>=2` → ağır) | Sıralı → İkili | 0–4 → {0, 1} | 0% | **Hedef (`severe`)** |
| `Start_Lat`, `Start_Lng` | Sıkışıklık başlangıç enlem ve boylamı | Sayısal | Derece | 0% | Öznitelik |
| `Temperature(F)` | Hava sıcaklığı | Sayısal | °F | 2,13% | Öznitelik |
| `Humidity(%)` | Bağıl nem | Sayısal | % (0–100) | 2,23% | Öznitelik |
| `Pressure(in)` | Atmosferik basınç | Sayısal | inHg | 2,66% | Öznitelik |
| `Visibility(mi)` | Görüş mesafesi | Sayısal | Mil | 1,94% | Öznitelik |
| `WindSpeed(mph)` | Rüzgar hızı | Sayısal | mil/saat | 12,31% | Öznitelik |
| `Precipitation(in)` | Yağış miktarı | Sayısal | İnç | 48,61% | Öznitelik |
| `County` | İlçe adı (sıkışıklığın konumu) | Kategorik | CA ilçeleri (Top-16 + infrequent) | 0% | Öznitelik |
| `WindDir` | Rüzgar yönü (birleştirilmiş) | Kategorik | N, S, E, W, CALM, VAR vb. | 2,16% | Öznitelik |
| `Weather_Conditions` | Hava durumu açıklaması | Kategorik | Fair, Cloudy, Light Rain vb. | 1,82% | Öznitelik |
| `road_type` *(türetilmiş)* | `Street` sütunundan yol sınıfı | Kategorik | Interstate, StateHwy, USHwy, OtherHwy, Local | 0% | Öznitelik |
| `hour_sin/cos`, `dow_sin/cos`, `month_sin/cos`, `year` | `StartTime` (US/Pacific) döngüsel zaman | Sayısal | [-1, 1], yıl | 0% | Öznitelik |
| `is_weekend`, `is_rush_hour`, `has_weather_event` | Hafta sonu, yoğun saat, hava olayı varlığı | İkili | {0, 1} | 0% | Öznitelik |
| `DelayFromTypicalTraffic(mins)`, `DelayFromFreeFlowSpeed(mins)`, `Congestion_Speed`, `Description` | Ciddiyeti doğrudan tanımlayan gecikme/hız bilgileri | Sayısal/Kat./Metin | — | — | **Dışarıda (Sızıntı)** |
| `Distance(mi)`, `EndTime` | Olay ilerledikçe/bittikten sonra bilinen bilgiler | Sayısal/Zaman | — | — | **Dışarıda (Sızıntı)** |
| `ID`, `Street`, `ZipCode`, `WeatherStation_AirportCode`, `WeatherTimeStamp` | Kimlik veya aşırı yüksek kardinalite | Kimlik/Yüksek Kard. | — | — | **Dışarıda** |
| `Country`, `State`, `LocalTimeZone`, `WindChill(F)`, `Weather_Event` | CA sonrası tek değerli / aşırı eksik / ikiliye dönüştürüldü | Tek değerli/Eksik | — | — | **Dışarıda** |

### 4.3 Hedef Değişken ve Dağılımı
- **Hedef değişken dağılımı:** `Severity` 0–4 arası sıralıdır (California: `0: 83.387`, `1: 171.533`, `2: 79.840`, `3: 11.225`, `4: 0`); `Severity >= 2` ikili "ağır" sınıf (**%26,32**), `Severity < 2` "ağır değil" (**%73,68**).

### 4.4 Keşifsel Veri Analizi (EDA) `[şablonla doğrula]`
*(Not: `MelihErdemKocoglu_..._1.ipynb` ve Ali Zeynel'in EDA defterindeki grafikler buraya eklenir; her grafik için başlık, etiketli eksenler/birimler ve **"grafiğin ne gösterdiği + hangi kararı desteklediği"** cümlesi yazılır.)*
- Eyalet dağılımı ve California seçimi (`01_eyalet_severity.png`)
- `Severity` dağılımı, yıllara göre değişim (`01_agir_orani.png`)
- Sızıntı kanıtları: `DelayFromTypicalTraffic` ve `Congestion_Speed` ile `Severity` ilişkisi
- Eksik değer oranları, fiziksel aralık dışı aykırı değerlerin `NaN` yapılması ve korelasyon analizi

---

## 5. Veri Hazırlığı ve Öznitelik Seçimi *(Ölçütler Madde 3)* `[şablonla doğrula]`
- **Ortak prosedür (`src/common.py`):** Döngüsel zaman dönüşümleri, `road_type`, `is_weekend`, `is_rush_hour`, `has_weather_event`, fiziksel aralık temizliği, Pipeline içi medyan imputasyon (`add_indicator=True`), `"Unknown"` ile kategorik doldurma ve `OneHotEncoder(max_categories=16)`.
- **Bireysel Öznitelik Seçim Yolları:**
  - **Melih Erdem KOÇOĞLU:** Tüm öznitelikler (ortak referans) / [ekleyeceği seçim tekniği]
  - **Ali Zeynel SÖNMEZ:** [Filtre / Gömülü L1 vb. tekniği]
  - **Ahmet Baran VARDAR:** **Sarmalayıcı Yöntem — Karar Ağacı Tabanlı RFE (`n_features_to_select=25, step=15`)** + Tüm öznitelikler referansı. Seçim her CV katmanının içinde `Pipeline` içinde uygulanmıştır. Seçilen öznitelikler ve gerekçesi (`03_ahmet_rfe_secilen_oznitelikler.png`).

---

## 6. Yöntemler *(Ölçütler Madde 5; Öneri 4)*
- **Kukla model:** `DummyClassifier(most_frequent)`; her modelin geçmesi gereken alt sınır.
- **k-NN (Melih Erdem KOÇOĞLU):** benzer zaman, konum ve hava koşullarındaki olayların benzer ciddiyette olduğunu varsayar.
- **Karar ağacı (Ahmet Baran VARDAR):** doğrusal olmayan ilişkileri ve etkileşimleri yakalar, okunabilir kurallar üretir.
- **Lojistik regresyon:** yorumlanabilir doğrusal karşılaştırma modeli.
- **Rastgele orman ve HistGradientBoosting (Ahmet Baran VARDAR):** topluluk modelleri; sırasıyla çok sayıda ağacın ortalamasını alır ve ağaçları ardışık olarak hatayı azaltacak biçimde ekler.

---

## 7. Uygulama ve Hiperparametre Ayarı *(Ölçütler Madde 4–5; Öneri 4)*
*(Ahmet Baran VARDAR'ın modelleri)*
- Ön işleme, RFE ve sınıflandırıcı tek bir scikit-learn `Pipeline` içindedir. Arama ölçütü ÇD PR-AUC'dir.
- **Karar ağacı:** `max_depth` {6, 10, 14}, `min_samples_leaf` {50, 150, 300}, `class_weight` {balanced, None}; rastgele arama, 4 deneme.
- **Lojistik regresyon:** `C` {0.1, 1, 5}; ızgara arama.
- **Rastgele orman:** 80 ağaç, `max_depth` {12, 18}, `min_samples_leaf` {50, 150}; rastgele arama, 3 deneme.
- **HistGradientBoosting:** 100 iterasyon, `max_depth` {6, 10}, `learning_rate` {0.05, 0.1}, `min_samples_leaf` {50, 150}; rastgele arama, 4 deneme.
- Seçilen hiperparametreler: `results/ahmet_modeller_ozet.csv`.

---

## 8. Değerlendirme Protokolü *(Ölçütler Madde 4; Öneri 5)*
- **Ortak bölme:** %80 eğitim (276.788) / %20 test (69.197), tabakalı, `RANDOM_STATE=42`. Model ve hiperparametre seçimi yalnızca eğitim kümesindeki ÇD ile yapılmış, test skorları seçimde kullanılmamıştır.
- **Test kümesinin kullanımı:** Ahmet Baran VARDAR'ın modelleri önce tam veriden alınan 300.000 satırlık ayrı bir örneklemin test bölmesinde (60.000 satır) değerlendirilmiş, ardından ekip ile aynı veriye geçilerek ortak test kümesinde yeniden değerlendirilmiştir. Raporda yalnızca ortak test kümesinin sonuçları verilir.
- **Ortak CV:** 5-katlı tabakalı ÇD (`StratifiedKFold(n_splits=5, shuffle=True, random_state=42)`). Sınıf dengesizliği `class_weight="balanced"` (veya `balanced_subsample`) ile katmanların içinde ele alınmıştır.
- **Ölçütlerin gerekçesi:** PR-AUC (azınlık sınıfı %26,3 için ROC-AUC'den daha ayırt edici birincil ölçüt), Ağır Sınıf Recall (ağır sıkışıklığı kaçırmanın maliyeti yüksek), Macro-F1 (iki sınıftaki dengeli başarı).
- **Karar eşiği:** Eğitim katman dışı (OOF) olasılıkları üzerinde ağır sınıf F1'ini en yüksek yapan değer olarak seçilmiştir (k-NN ve diğer modellerde aynı kural).

---

## 9. Sonuçlar ve Yorumlama *(Ölçütler Madde 6–7)* `[şablonla doğrula]`

### Zorunlu Ekip Karşılaştırma Tablosu *(`results/ortak_ekip_tablosu.csv`)*
| Üye | Öznitelik Seçim Yolu | Kategori | Model | ÇD PR-AUC (Ort ± SS) | ÇD Ağır Recall (Ort ± SS) | ÇD Macro-F1 (Ort ± SS) | Test PR-AUC | Test Ağır Recall | Test Macro-F1 | Eğitim Süresi (sn) |
|---|---|---|---|---|---|---|---|---|---|---|
| Ahmet Baran VARDAR | Tüm öznitelikler (77) | Topluluk | HistGradientBoostingClassifier | 0.540 ± 0.004 | 0.751 ± 0.011 | 0.673 ± 0.003 | 0.5413 | 0.7589 | 0.6736 | 2.42 |
| Ahmet Baran VARDAR | RFE (Sarmalayıcı) (25) | Topluluk | HistGradientBoostingClassifier | 0.539 ± 0.005 | 0.749 ± 0.011 | 0.674 ± 0.003 | 0.54 | 0.7552 | 0.6748 | 9.01 |
| Ahmet Baran VARDAR | RFE (Sarmalayıcı) (25) | Topluluk | RandomForestClassifier | 0.523 ± 0.002 | 0.751 ± 0.022 | 0.657 ± 0.005 | 0.5251 | 0.7447 | 0.6645 | 19.25 |
| Ahmet Baran VARDAR | Tüm öznitelikler (77) | Temel | DecisionTreeClassifier | 0.506 ± 0.006 | 0.773 ± 0.013 | 0.645 ± 0.005 | 0.5061 | 0.7759 | 0.648 | 3.18 |
| Ahmet Baran VARDAR | RFE (Sarmalayıcı) (25) | Temel | DecisionTreeClassifier | 0.506 ± 0.006 | 0.766 ± 0.018 | 0.647 ± 0.005 | 0.507 | 0.766 | 0.6509 | 9.66 |
| Ahmet Baran VARDAR | Tüm öznitelikler (77) | Topluluk | RandomForestClassifier | 0.499 ± 0.002 | 0.766 ± 0.005 | 0.639 ± 0.003 | 0.5031 | 0.772 | 0.6433 | 13.41 |
| Melih Erdem KOÇOĞLU | Tüm öznitelikler (Referans) | Temel | k-NN (k=201, eşik=0.25 OOF) | 0.477 ± 0.002 | 0.789 ± 0.003 | 0.612 ± 0.002 | 0.4848 | 0.796 | 0.6147 | - |
| Melih Erdem KOÇOĞLU | Tüm öznitelikler (Referans) | Temel | k-NN (k=201, eşik=0.50) | 0.477 ± 0.002 | 0.073 ± 0.003 | 0.491 ± 0.003 | 0.4848 | 0.0844 | 0.4993 | - |
| Ahmet Baran VARDAR | Tüm öznitelikler (77) | Temel | LogisticRegression | 0.430 ± 0.004 | 0.843 ± 0.009 | 0.571 ± 0.004 | 0.4303 | 0.8472 | 0.5721 | 1.71 |
| Ahmet Baran VARDAR | RFE (Sarmalayıcı) (25) | Temel | LogisticRegression | 0.428 ± 0.004 | 0.836 ± 0.004 | 0.574 ± 0.002 | 0.4277 | 0.8378 | 0.5748 | 8.76 |
| Ahmet Baran VARDAR | Tüm öznitelikler (77) | Kukla | DummyClassifier (most_frequent) | 0.263 ± 0.000 | 0.000 ± 0.000 | 0.424 ± 0.000 | 0.2632 | 0.0 | 0.4242 | 0.85 |
| Melih Erdem KOÇOĞLU | Tüm öznitelikler (Referans) | Kukla | DummyClassifier (most_frequent) | 0.263 ± 0.000 | 0.000 ± 0.000 | 0.424 ± 0.000 | 0.2632 | 0.0 | 0.4242 | - |
*(Ali Zeynel SÖNMEZ sonuçları `results/ali*.csv` eklendiğinde `AhmetBaranVardar_23040301112_TrafiX_FET445_2.ipynb` çalıştırılarak bu tabloya otomatik eklenecektir.)*

- **Genel olarak en iyi kombinasyon ve nedeni:** ÇD PR-AUC'ye göre en iyi kombinasyon, tüm özniteliklerle **HistGradientBoostingClassifier**'dır (ÇD `PR-AUC = 0.540 ± 0.004`, Test `PR-AUC = 0.5413`, `Recall = 0.7589`, `Macro-F1 = 0.6736`). RFE-25 sürümü pratikte eşdeğerdir (ÇD `0.539 ± 0.005`). `LogisticRegression`'ın (Test `PR-AUC = 0.4303`) belirgin biçimde geride kalması, zaman, konum ve yol türünün hedefle ilişkisinin doğrusal olmadığına işaret eder.

### Yorumlama ve Hata Analizi
- **En iyi modelin öznitelik önemleri:** `03_ahmet_en_iyi_model_hata_ve_onem.png` (permütasyon önemi ve karar ağacı kuralları).
- **Tipik hatalar ve alt grup analizi:**
  - **İlçe grubu:** `Los Angeles` kayıtlarında `PR-AUC = 0.552`, `Recall = 0.801`, `Macro-F1 = 0.690`; diğer ilçelerde `PR-AUC = 0.534`, `Recall = 0.733`, `Macro-F1 = 0.662` elde edilmiştir.
  - **Yol türü (`road_type`):** `Interstate` otoyollarında `PR-AUC = 0.585` ve `Recall = 0.913` iken `Local` yollarda `PR-AUC = 0.388` ve `Recall = 0.263` düzeyinde kalmıştır; model yerel yollardaki ağır sıkışıklıkların çoğunu kaçırmaktadır.
  - **Yoğun saat (`is_rush_hour`):** Yoğun saatlerde `Macro-F1 = 0.679` (`PR-AUC = 0.537`), yoğun saat dışında `0.669` (`PR-AUC = 0.545`) ölçülmüştür.
- **İşe yaramayan denemeler:**
  - Varsayılan `0.50` karar eşiğinin kullanılması (`k-NN`'de `Recall = 0.084`, `Macro-F1 = 0.499`), sınıf dengesizliği nedeniyle ağır olayların çoğunu kaçırmıştır; OOF eşik seçimi bunu çözmüştür.
  - Doğrusal `LogisticRegression` (`Test PR-AUC = 0.4303`), konumsal ve yol-türü etkileşimlerini modelleyemediği için tekil `DecisionTreeClassifier`'ın (`0.5061`) dahi gerisinde kalmıştır.
  - `RandomForestClassifier` tüm 77 one-hot öznitelikle (`Test PR-AUC = 0.5031`) seyrek/düşük bilgi taşıyan sütunlardan etkilenmiş; `RFE-25` ile boyut indirgendiğinde `0.5251`'e yükselmiştir.

---

## 10. Sınırlılıklar *(Ölçütler Madde 7; Öneri 6)*
1. Hava durumu ölçümleri en yakın havalimanı istasyonundan gelmektedir (mikro-iklim farkları).
2. Kentsel yollar ve Los Angeles bölgesi veri setinde daha yoğun temsil edilmektedir.
3. Yıllar arasında ağır sıkışıklık oranında kayma (2016 vs 2020) mevcuttur; sonuçlar yalnızca California bağlamında yorumlanmalıdır.
4. `Severity` etiketi veri sağlayıcısının tanımına bağlıdır.

---

## Ekip Üyelerinin Katkı Beyanları *(Ölçütler Madde 7)*
- **Melih Erdem KOÇOĞLU (23040301064):** Ortak veri hazırlığı, sızıntı analizi ve `src/common.py` boru hattı; k-NN ve bireysel modelleme defterleri.
- **Ali Zeynel SÖNMEZ (23040301053):** Keşifsel veri analizi (EDA), lojistik regresyon ve bireysel modelleme/öznitelik seçimi defteri.
- **Ahmet Baran VARDAR (23040301112):** Ortak değerlendirme protokolü genişletmesi (`src/eval_protocol.py`), RFE sarmalayıcı öznitelik seçimi, karar ağacı + temel/topluluk modelleri (`RandomForest`, `HistGradientBoosting`), alt grup/hata analizi, ortak ekip değerlendirme defteri ve final raporunun derlenmesi.

---

## Kaynakça *(IEEE Biçiminde)*
[1] S. Moosavi, "US Traffic Congestions (2016–2022)," Kaggle. [Çevrimiçi]. Erişim: https://www.kaggle.com/datasets/sobhanmoosavi/us-traffic-congestions-2016-2022  
[2] S. Moosavi, M. H. Samavatian, A. Nandi, S. Parthasarathy ve R. Ramnath, "Short and long-term pattern discovery over large-scale geo-spatiotemporal data," *Proc. 25th ACM SIGKDD Int. Conf. Knowledge Discovery & Data Mining*, 2019, ss. 2905–2913.  
[3] F. Pedregosa vd., "Scikit-learn: Machine learning in Python," *Journal of Machine Learning Research*, cilt 12, ss. 2825–2830, 2011.
