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

**Ali Zeynel SÖNMEZ — EDA defteri (`AliZeynelSonmez_23040301053_TrafiX_FET445_1.ipynb`)**
- **Eksik değerler (`05_ali_eksik_degerler.png`):** `Precipitation` ve `WindChill` 2016–2018'de ~%95 eksik, 2020 sonrası %10'un altında. Eksiklik rastgele değil, yıla bağlı. *Karar:* imputasyonda `add_indicator=True` kullanılır ve `WindChill` dışarıda bırakılır (`Temperature` ile ρ = 1,00).
- **Hedef eşiği (`05_ali_hedef_esik.png`, `eda_esik_karsilastirma.csv`):** ≥1 eşiğinde ağır oranı %75,9, ≥2'de %26,3, ≥3'te %3,2. Medyan gecikme 1 / 1 / 3 / 6,9 dk. *Karar:* `Severity ≥ 2`; hem anlamlı bir gecikme farkı var hem de azınlık sınıfında yeterli örnek kalıyor.
- **Sızıntı (`05_ali_sizinti.png`, `eda_sizinti_auc.csv`):** Tek değişkenli AUC: `Description` içindeki gecikme ifadesi 0,88, `DelayFromFreeFlowSpeed` 0,80, `Distance` 0,73. Olay başında bilinen özniteliklerin hepsi ≤ 0,55. *Karar:* olay sonrası oluşan sütunlar modele girmez.
- **Zaman (`05_ali_gun_saat.png`, `05_ali_yil_ay.png`):** Ağır oranı gece (21–05) %35–50, gündüz %20–28. Yoğun saatte olay sayısı yüksek, ama ağır oranı düşük. Yıllık oran 2016'da %40'tan 2020'de %14'e iniyor, sonra yeniden yükseliyor. *Karar:* yıl öznitelikte kalır; zamana göre ayrılmış test ayrıca raporlanır.
- **Konum ve yol (`05_ali_konum_yol.png`):** Interstate'te ağır oranı %41,5, yerel yolda %10. Kırsal ilçelerde %40,6, kentsel ilçelerde %26,0; ancak kırsal ilçeler verinin yalnızca %2,3'ü. *Karar:* alt grup analizi yol türü ve kentsel/kırsal kırılımıyla yapılır.
- **Hava (`05_ali_hava_dagilimlari.png`, `05_ali_hava_etkisi.png`):** Hava değişkenlerinin hedefle ilişkisi zayıf. 25 inHg'nin altındaki 3.152 basınç değeri dağlık ilçelerden geliyor; bunlar hata değil, yükseltinin etkisi.
- **Karşılıklı bilgi ve etkileşim (`05_ali_mi_korelasyon.png`, `05_ali_etkilesim.png`):** Karşılıklı bilgisi en yüksek öznitelikler konum ve yol türü, ama hedefle Spearman ilişkileri ≈ 0, yani ilişki doğrusal değil. Toplanabilirlikten en çok sapan çiftler ilçe × yol (3,4 puan), yıl × ay ve yol × yıl. *Karar:* lojistik regresyona bu etkileşimler açıkça eklenir (§7).

---

## 5. Veri Hazırlığı ve Öznitelik Seçimi *(Ölçütler Madde 3)* `[şablonla doğrula]`
- **Ortak prosedür (`src/common.py`):** Döngüsel zaman dönüşümleri, `road_type`, `is_weekend`, `is_rush_hour`, `has_weather_event`, fiziksel aralık temizliği, Pipeline içi medyan imputasyon (`add_indicator=True`), `"Unknown"` ile kategorik doldurma ve `OneHotEncoder(max_categories=16)`.
- **Bireysel Öznitelik Seçim Yolları:**
  - **Melih Erdem KOÇOĞLU:** Tüm öznitelikler (ortak referans) / [ekleyeceği seçim tekniği]
  - **Ali Zeynel SÖNMEZ:** **Gömülü yöntem — L1 cezalı lojistik regresyon (`SelectFromModel`, `|katsayı| ≥ 0,001`).** Seçicinin `C` değeri {0,0005; 0,001; 0,003; 0,01} arasından ÇD ile ve bir standart sapma kuralıyla seçilmiştir: `C = 0,001`, katman başına ortalama 14,4 öznitelik, bunların 12'si 5 katmanın hepsinde. Tüm eğitim kümesinde 16 öznitelik kalır. Elenenler çoğunlukla hava ölçümleri ve seyrek kategorilerdir. Seçim her katmanda `Pipeline` içinde yeniden yapılır (`06_ali_l1_secilen.png`, `results/lr_l1_secim.csv`). Etkisi: lojistik regresyonda başarı değişmez (ÇD PR-AUC 0,433 → 0,429), Naive Bayes iyileşir (0,364 → 0,399), Extra Trees kötüleşir (0,525 → 0,503).
  - **Ahmet Baran VARDAR:** **Sarmalayıcı Yöntem — Karar Ağacı Tabanlı RFE (`n_features_to_select=25, step=15`)** + Tüm öznitelikler referansı. Seçim her CV katmanının içinde `Pipeline` içinde uygulanmıştır. Seçilen öznitelikler ve gerekçesi (`03_ahmet_rfe_secilen_oznitelikler.png`).

---

## 6. Yöntemler *(Ölçütler Madde 5; Öneri 4)*
- **Kukla model:** `DummyClassifier(most_frequent)`; her modelin geçmesi gereken alt sınır.
- **k-NN (Melih Erdem KOÇOĞLU):** benzer zaman, konum ve hava koşullarındaki olayların benzer ciddiyette olduğunu varsayar.
- **Karar ağacı (Ahmet Baran VARDAR):** doğrusal olmayan ilişkileri ve etkileşimleri yakalar, okunabilir kurallar üretir.
- **Lojistik regresyon (Ali Zeynel SÖNMEZ; Ahmet Baran VARDAR'da karşılaştırma modeli):** her özniteliğin ağır olma odds'una çarpımsal etkisini veren yorumlanabilir doğrusal model. Ali, sade modele ek olarak EDA'da bulunan etkileşimleri (ilçe × yol, yol × saat, yol × yıl), kategorik zamanı ve konum spline'larını ekleyen **etkileşimli lojistik regresyonu** da kurmuştur.
- **Karşılaştırma modelleri (Ali Zeynel SÖNMEZ):** `ExtraTreesClassifier` (rastgele bölünmeli ağaç topluluğu), yumuşak oylamalı `VotingClassifier` (LR + karar ağacı) ve `GaussianNB`.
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

*(Ali Zeynel SÖNMEZ'in modelleri — `AliZeynelSonmez_23040301053_TrafiX_FET445_2.ipynb`)*
- **Lojistik regresyon:** ceza {L1, L2} × `C` {0,001; 0,01; 0,1; 1} × `class_weight` {None, balanced}; 16 aday, tam ızgara arama (`06_ali_lr_grid.png`, `results/lr_grid.csv`). Seçilen: **L2, `C = 0,01`, sınıf ağırlığı yok** (ÇD PR-AUC 0,433 ± 0,003). Bütün adaylar 0,429–0,433 bandındadır; sorun aşırı uyum değil yetersiz uyumdur. `balanced` PR-AUC'yi artırmamış, yalnızca olasılıkları yukarı kaydırmıştır; karar eşiği zaten OOF ile seçildiği için gerekli değildir.
- **Etkileşimli lojistik regresyon:** adım adım eklenen terimler ÇD PR-AUC'yi 0,433'ten 0,477'ye çıkarmıştır. En büyük katkılar kategorik zaman (+0,020) ve ilçe × yol (+0,011) terimlerinden gelir. Seçilen `C` değeri {0,03; 0,1; 0,3; 1; 3} arasından 1'dir; model 539 sütunludur (`06_ali_lr_adimlar.png`, `results/lr_zenginlestirme_adimlari.csv`).
- **Extra Trees:** 60 ağaç, `class_weight = balanced_subsample`; `max_depth` {18, 30}, `max_features` {sqrt, 0,3}, `min_samples_leaf` {5, 20}. Süre nedeniyle arama 60 bin satırlık alt örneklemde yapılmıştır. Seçilen: `max_depth = 18`, `max_features = 0,3`, `min_samples_leaf = 5`.
- **Oylama:** LR (seçilen ayar) + karar ağacı (`max_depth = 14`, `min_samples_leaf = 300`), olasılık ortalaması.
- **Zaman testi:** ≤2020 ile eğitilip 2021–2022 tahmin edildiğinde PR-AUC sade modelde 0,402'den 0,393'e, etkileşimli modelde 0,446'dan 0,413'e düşer. Modeller 2021–2022'deki ağır oranını düşük tahmin eder (ortalama olasılık 0,13–0,16, gerçek oran 0,265) (`results/lr_zaman_testi.csv`).
- Seçilen hiperparametreler ve tüm ölçütler: `results/ali_modeller_ozet.csv`.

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
| Ali Zeynel SÖNMEZ | Tüm öznitelikler (77) | Topluluk | ExtraTreesClassifier | 0.525 ± 0.002 | 0.752 ± 0.009 | 0.659 ± 0.005 | 0.527 | 0.766 | 0.6618 | 99.42 |
| Ahmet Baran VARDAR | RFE (Sarmalayıcı) (25) | Topluluk | RandomForestClassifier | 0.523 ± 0.002 | 0.751 ± 0.022 | 0.657 ± 0.005 | 0.5251 | 0.7447 | 0.6645 | 19.25 |
| Ahmet Baran VARDAR | Tüm öznitelikler (77) | Temel | DecisionTreeClassifier | 0.506 ± 0.006 | 0.773 ± 0.013 | 0.645 ± 0.005 | 0.5061 | 0.7759 | 0.648 | 3.18 |
| Ahmet Baran VARDAR | RFE (Sarmalayıcı) (25) | Temel | DecisionTreeClassifier | 0.506 ± 0.006 | 0.766 ± 0.018 | 0.647 ± 0.005 | 0.507 | 0.766 | 0.6509 | 9.66 |
| Ali Zeynel SÖNMEZ | Gömülü (L1) (16) | Topluluk | ExtraTreesClassifier | 0.503 ± 0.003 | 0.758 ± 0.027 | 0.643 ± 0.007 | 0.5033 | 0.7898 | 0.64 | 27.24 |
| Ahmet Baran VARDAR | Tüm öznitelikler (77) | Topluluk | RandomForestClassifier | 0.499 ± 0.002 | 0.766 ± 0.005 | 0.639 ± 0.003 | 0.5031 | 0.772 | 0.6433 | 13.41 |
| Ali Zeynel SÖNMEZ | Tüm öznitelikler (77) | Topluluk | VotingClassifier (LR + karar ağacı) | 0.496 ± 0.005 | 0.779 ± 0.004 | 0.634 ± 0.002 | 0.4991 | 0.78 | 0.6375 | 15.1 |
| Ali Zeynel SÖNMEZ | Gömülü (L1) (16) | Topluluk | VotingClassifier (LR + karar ağacı) | 0.493 ± 0.005 | 0.772 ± 0.014 | 0.635 ± 0.003 | 0.4957 | 0.7635 | 0.6428 | 11.66 |
| Ali Zeynel SÖNMEZ | Etkileşim + spline (539) | Temel | LogisticRegression | 0.477 ± 0.003 | 0.755 ± 0.010 | 0.631 ± 0.001 | 0.477 | 0.7575 | 0.6336 | 19.69 |
| Melih Erdem KOÇOĞLU | Tüm öznitelikler (Referans) | Temel | k-NN (k=201, eşik=0.25 OOF) | 0.477 ± 0.002 | 0.789 ± 0.003 | 0.612 ± 0.002 | 0.4848 | 0.796 | 0.6147 | - |
| Melih Erdem KOÇOĞLU | Tüm öznitelikler (Referans) | Temel | k-NN (k=201, eşik=0.50) | 0.477 ± 0.002 | 0.073 ± 0.003 | 0.491 ± 0.003 | 0.4848 | 0.0844 | 0.4993 | - |
| Ali Zeynel SÖNMEZ | Tüm öznitelikler (77) | Temel | LogisticRegression | 0.433 ± 0.004 | 0.827 ± 0.010 | 0.578 ± 0.006 | 0.433 | 0.8253 | 0.5825 | 9.28 |
| Ahmet Baran VARDAR | Tüm öznitelikler (77) | Temel | LogisticRegression | 0.430 ± 0.004 | 0.843 ± 0.009 | 0.571 ± 0.004 | 0.4303 | 0.8472 | 0.5721 | 1.71 |
| Ali Zeynel SÖNMEZ | Gömülü (L1) (16) | Temel | LogisticRegression | 0.429 ± 0.003 | 0.840 ± 0.001 | 0.571 ± 0.003 | 0.4287 | 0.8404 | 0.5722 | 9.22 |
| Ahmet Baran VARDAR | RFE (Sarmalayıcı) (25) | Temel | LogisticRegression | 0.428 ± 0.004 | 0.836 ± 0.004 | 0.574 ± 0.002 | 0.4277 | 0.8378 | 0.5748 | 8.76 |
| Ali Zeynel SÖNMEZ | Gömülü (L1) (16) | Temel | GaussianNB | 0.399 ± 0.003 | 0.866 ± 0.010 | 0.554 ± 0.005 | 0.3963 | 0.8493 | 0.5582 | 7.25 |
| Ali Zeynel SÖNMEZ | Tüm öznitelikler (77) | Temel | GaussianNB | 0.364 ± 0.003 | 0.794 ± 0.019 | 0.555 ± 0.007 | 0.3668 | 0.7984 | 0.5533 | 3.24 |
| Ahmet Baran VARDAR | Tüm öznitelikler (77) | Kukla | DummyClassifier (most_frequent) | 0.263 ± 0.000 | 0.000 ± 0.000 | 0.424 ± 0.000 | 0.2632 | 0.0 | 0.4242 | 0.85 |
| Ali Zeynel SÖNMEZ | Tüm öznitelikler (77) | Kukla | DummyClassifier (most_frequent) | 0.263 ± 0.000 | 0.000 ± 0.000 | 0.424 ± 0.000 | 0.2632 | 0.0 | 0.4242 | 2.73 |
| Melih Erdem KOÇOĞLU | Tüm öznitelikler (Referans) | Kukla | DummyClassifier (most_frequent) | 0.263 ± 0.000 | 0.000 ± 0.000 | 0.424 ± 0.000 | 0.2632 | 0.0 | 0.4242 | - |
*(Tablo `AhmetBaranVardar_23040301112_TrafiX_FET445_2.ipynb` çalıştırılarak `results/*ozet*.csv` dosyalarından üretilmiştir; Ali Zeynel SÖNMEZ'in satırları dahil.)*

- **Genel olarak en iyi kombinasyon ve nedeni:** ÇD PR-AUC'ye göre en iyi kombinasyon, tüm özniteliklerle **HistGradientBoostingClassifier**'dır (ÇD `PR-AUC = 0.540 ± 0.004`, Test `PR-AUC = 0.5413`, `Recall = 0.7589`, `Macro-F1 = 0.6736`). RFE-25 sürümü pratikte eşdeğerdir (ÇD `0.539 ± 0.005`). `LogisticRegression`'ın (Test `PR-AUC = 0.4303`) belirgin biçimde geride kalması, zaman, konum ve yol türünün hedefle ilişkisinin doğrusal olmadığına işaret eder.

### Yorumlama ve Hata Analizi
- **En iyi modelin öznitelik önemleri:** `03_ahmet_en_iyi_model_hata_ve_onem.png` (permütasyon önemi ve karar ağacı kuralları).
- **Lojistik regresyon katsayıları (Ali Zeynel SÖNMEZ, `06_ali_lr_katsayilar.png`, `results/lr_katsayilar.csv`):** Diğer her şey sabitken yerel yolda başlayan sıkışıklığın ağır olma odds'u ×0,29, Interstate'te ×1,65; yoğun saatte ×0,89, hava olayı varken ×1,16. En büyük 20 katsayının hepsinde işaret 5 katmanda aynıdır. Etkileşimli model, sade modelin yerel yol recall'ünü 0,002'den 0,19'a çıkarmıştır.
- **Tipik hatalar ve alt grup analizi:**
  - **İlçe grubu:** `Los Angeles` kayıtlarında `PR-AUC = 0.552`, `Recall = 0.801`, `Macro-F1 = 0.690`; diğer ilçelerde `PR-AUC = 0.534`, `Recall = 0.733`, `Macro-F1 = 0.662` elde edilmiştir.
  - **Yol türü (`road_type`):** `Interstate` otoyollarında `PR-AUC = 0.585` ve `Recall = 0.913` iken `Local` yollarda `PR-AUC = 0.388` ve `Recall = 0.263` düzeyinde kalmıştır; model yerel yollardaki ağır sıkışıklıkların çoğunu kaçırmaktadır.
  - **Yoğun saat (`is_rush_hour`):** Yoğun saatlerde `Macro-F1 = 0.679` (`PR-AUC = 0.537`), yoğun saat dışında `0.669` (`PR-AUC = 0.545`) ölçülmüştür.
- **İşe yaramayan denemeler:**
  - Varsayılan `0.50` karar eşiğinin kullanılması (`k-NN`'de `Recall = 0.084`, `Macro-F1 = 0.499`), sınıf dengesizliği nedeniyle ağır olayların çoğunu kaçırmıştır; OOF eşik seçimi bunu çözmüştür.
  - Doğrusal `LogisticRegression` (`Test PR-AUC = 0.4303`), konumsal ve yol-türü etkileşimlerini modelleyemediği için tekil `DecisionTreeClassifier`'ın (`0.5061`) dahi gerisinde kalmıştır.
  - **Ali Zeynel SÖNMEZ:** L1/L2 ve `C` ayarı sade lojistik regresyonu değiştirmemiştir (16 adayın hepsi 0,429–0,433). `balanced` sınıf ağırlığı PR-AUC'ye katkı vermemiştir. LR + karar ağacı oylaması (0,496) tek başına karar ağacını (0,506) geçememiştir. L1 ile seçilen 16 öznitelik Extra Trees'i kötüleştirmiştir (0,525 → 0,503), çünkü doğrusal bir seçim ölçütü ağaçların etkileşimlerde kullandığı sütunları elemektedir. Etkileşimli lojistik regresyon bile yerel yollarda ağır olayların yalnızca %19'unu yakalayabilmiştir (`results/lr_alt_grup.csv`).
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
