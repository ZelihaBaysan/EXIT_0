# 01 — Akademik Proje Denetimi: EXIT_0

> **Denetçi Rolü:** Kıdemli Yazılım Mühendisi & Karar Destek Sistemleri Akademik Danışmanı  
> **Konu:** EXIT_0 Projesinin Karar Destek Sistemleri (KDS) Literatürü Açısından Uygunluk ve Savunulabilirlik Raporu  
> **İncelenen Sürüm:** Python 3.13 / FastAPI / SQLAlchemy / React 19 / TypeScript / SQLite

---

## 1. Yönetici Özeti (Genel Akademik Hüküm)

EXIT_0, Karar Destek Sistemleri (Decision Support Systems - DSS) dersi kapsamında incelendiğinde; **yalnızca bir "oyun" değil, arka planda akademik KDS literatürünün temel modellerini (AHP, TOPSIS, Hurwicz, Beklenen Değer, Bayes Teoremi, Duyarlılık ve Karşı-Olgusal Analiz) eksiksiz çalıştıran, veri odaklı ve kural tabanlı bir Karar Destek Sistemidir.**

Oyunlaştırma (gamification), KDS literatüründe özellikle afet yönetimi, kriz simülasyonu ve acil durum tahliyesi gibi **"insan faktörünün ve stresin karara etki ettiği"** alanlarda sıklıkla başvurulan çağdaş bir sunum ve doğrulama arayüzüdür. Sistemin çekirdeğinde yer alan `DecisionEngine`, `StoryEngine` ve ilişkisel veritabanı, klasik karar teorisi ilkelerine sıkı sıkıya bağlıdır.

---

## 2. Temel Akademik Soruların Ayrıntılı Analizi

### Soru 1: Sistem gerçekten bir Karar Destek Sistemi mi, yoksa karar destek süsü verilmiş sıradan bir oyun mu?
* **Akademik Değerlendirme:** **Gerçek bir KDS'dir.**
* **Kanıt ve Literatür Eşleşmesi (Sprague, 1980 & Turban, 2007 KDS Tanımları):**
  Klasik literatürde bir yazılımın KDS sayılabilmesi için 3 temel bileşene sahip olması gerekir:
  1. **Veri Yönetim Modülü (Database Management):** İlişkisel veritabanında (`models.py`) 13 tablo ile karar kriterleri (`ChoiceCriteria`), senaryo alternatifleri (`Choice`), oyuncu durum parametreleri (`GameSession`) ve geriye dönük kararlar (`DecisionLog`) atomik olarak tutulmaktadır.
  2. **Model Yönetim Modülü (Model Management):** `backend/app/services/` altında AHP (`ahp.py`), TOPSIS (`topsis.py`), Hurwicz (`hurwicz.py`), Beklenen Değer (`expected_value.py`), Bayes (`bayes.py`), Duyarlılık (`sensitivity.py`) ve What-if (`what_if.py`) modülleri saf matematiksel işlevler olarak soyutlanmıştır.
  3. **Diyalog / Kullanıcı Arayüzü Modülü (User Interface / Dialogue):** React tabanlı arayüz (`HUD.tsx`, `EdenPanel.tsx`, `MethodologyPage.tsx`), karar vericinin sistemle çift yönlü etkileşime girmesini, kriter ağırlıklarını değiştirmesini ve geçmiş kararları sorgulamasını sağlar.
* **Sonuç:** Oyun teması, yalnızca karar vericinin içine sokulduğu senaryo bağlamıdır (decision context). Karar mekanizmaları arka planda gerçek matematiksel matrisler üzerinden işletilmektedir.

---

### Soru 2: Sistemin karar problemi açıkça tanımlanmış mı?
* **Akademik Değerlendirme:** **Evet, çok net tanımlanmıştır.**
* **Kanıt:** 
  - **Problem:** Tesis içi çöküş, kimyasal/uzamsal anomali ve bilgi eksikliği altında 6 kişilik bir sivil grubun en yüksek hayatta kalma ve en düşük tehdit maruziyeti ile tahliye edilmesi.
  - **Kısıtlar:** Kısıtlı zaman (`time_remaining_minutes: 270`), sınırlı kaynaklar (`resources`), yükselen stres (`stress`), azalan sağlık (`health`) ve kritik kilitli kapılar/yollar (envanter ve bilgi koşulları).
  - **Dosya Kanıtı:** `backend/app/config.py` (satır 13-29 ve 64-74), `backend/app/seed/scenes.json`.

---

### Soru 3: Karar verici, alternatifler, kriterler ve karar matrisi doğru modellenmiş mi?
* **Akademik Değerlendirme:** **Evet, formal KDS standartlarında modellenmiştir.**
* **Kanıt:**
  - **Karar Verici (DM):** `Subject 07` (Oyuncu).
  - **Kriterler ($n=6$):** 5 Fayda (Benefit) ve 1 Maliyet (Cost) kriteri:
    - $C_1$: Güvenlik (Safety - Benefit)
    - $C_2$: Bilgi Kazanımı (Information Gain - Benefit)
    - $C_3$: Kaynak Korunumu (Resource Preservation - Benefit)
    - $C_4$: Grup Bütünlüğü (Group Cohesion - Benefit)
    - $C_5$: Zaman Verimliliği (Time Efficiency - Benefit)
    - $C_6$: Tehdit Maruziyeti (Threat Exposure - **Cost**)
  - **Alternatifler ($m$):** Her sahnede `scene.choices` ilişkisi üzerinden gelen en az 2, en fazla 4 karar seçeneği.
  - **Karar Matrisi ($X_{m \times 6}$):** `choice_criteria` tablosunda her alternatif için bu 6 kritere ait 0-100 arası performans puanları tutulmaktadır (`models.py` satır 65-78).
  - **Kod Kanıtı:** `backend/app/services/topsis.py` (satır 47-53):
    ```python
    X = np.zeros((m, n), dtype=float)
    for i, alt in enumerate(alternatives):
        crit_dict = alt.get("criteria", {})
        for j, crit_key in enumerate(criteria_keys):
            X[i, j] = float(crit_dict.get(crit_key, 50.0))
    ```

---

### Soru 4: Kullanıcının nihai kararı kendisinin vermesi sağlanmış mı?
* **Akademik Değerlendirme:** **Kusursuz sağlanmıştır. KDS'nin temel felsefesine tam uyum vardır.**
* **Kanıt:**
  - EDEN karar önerisini sunar (`analysis.recommended_choice_id`), alternatifleri sıralar ve avantaj/dezavantajlarını listeler (`EdenPanel.tsx`).
  - Ancak seçim butonları (`ChoiceList.tsx`) kullanıcıya tüm açık seçenekleri sunar. Kullanıcı EDEN'ın 1. sıradaki önerisini seçmek zorunda değildir.
  - Eğer kullanıcı EDEN'ın önerisini reddederse:
    - Sistem hata vermez, kararı uygular.
    - `DecisionLog` tablosuna `followed_recommendation = False` kaydedilir.
    - Aradaki fark `calculate_regret(selected_score, recommended_score)` ile **Pişmanlık Skoru** olarak loglanır (`story_engine.py` satır 216-233).
  - Final raporunda (`FinalReport.tsx`), kullanıcının KDS'ye uyum oranı (`dss_adherence_percentage`) ve ortalama pişmanlığı akademik bir KPI olarak raporlanır.

---

### Soru 5: Risk altında karar verme ve belirsizlik altında karar verme ayrımı doğru yapılmış mı?
* **Akademik Değerlendirme:** **Evet, literatüre uygun biçimde ayrılmıştır.**
* **Kanıt:**
  - **Belirsizlik Altında Karar Verme (Decision under Uncertainty):** Doğal durumların (States of Nature) nesnel olasılıkları bilinemez. 
    - Uygulanan Sahne: `school_bell_02` (Okul Zili) ve `mall_mannequin_02`.
    - Yöntem: **Hurwicz Kriteri** ($H_i = \alpha \cdot \max + (1-\alpha) \cdot \min$).
    - Oyuncunun $\alpha$ katsayısı (İhtiyatlı: 0.25, Dengeli: 0.50, İyimser: 0.75) karar matrisine ağırlık olarak yansır (`hurwicz.py`).
  - **Risk Altında Karar Verme (Decision under Risk):** Olasılık dağılımları $\sum P(s_j) = 1.0$ olarak bilinir veya tahmin edilebilir.
    - Uygulanan Sahne: `city_01` (Statik Şehir Rotaları).
    - Yöntem: **Beklenen Değer (Expected Value - EV)** ($EV_i = \sum P(s_j) \cdot X_{ij}$).
    - Kod Kanıtı: `expected_value.py` (satır 24-31) olasılıkların toplamının 1.0 olup olmadığını toleransla doğrular.

---

### Soru 6: Sistem yalnızca önceden belirlenmiş (hardcoded) cevapları mı gösteriyor, yoksa gerçek hesaplama mı yapıyor?
* **Akademik Değerlendirme:** **Kesinlikle gerçek matematiksel hesaplama yapmaktadır.**
* **Kanıt:**
  - `backend/app/routers/analysis.py` ve `decision_engine.py` incelendiğinde; sahne yüklendiğinde veritabanındaki alternatiflerin kriterleri çekilerek anlık olarak NumPy ile vektör normalizasyonu, ideal uzaklıklar ve yakınlık katsayıları hesaplanmaktadır.
  - Eğer kullanıcı arayüzdeki slider'lar ile kriter ağırlıklarını değiştirirse (`/api/sessions/{id}/sensitivity`), sonuçlar anında yeni ağırlıklarla baştan hesaplanmakta ve sıralama değişmektedir (`sensitivity.py`). Hiçbir sıralama statik bir JSON metni olarak gömülü değildir.

---

### Soru 7: Sistem yeni bilgi geldiğinde karar önerisini güncelleyebiliyor mu?
* **Akademik Değerlendirme:** **Evet, Bayes inanış güncellemesi ve dinamik kural motoru ile.**
* **Kanıt:**
  - **Bayes Güncellemesi:** Oyuncu bir kanıt bulduğunda (örneğin `duplicate_on_cctv`), `bayes.py` çalışarak 5 tehdit hipotezinin önsel (prior) olasılıklarını çarparak yeni sonsal (posterior) olasılıkları oluşturur ve veritabanına yazar (`story_engine.py` satır 275-298).
  - **Dinamik Öneri İptali:** Bölüm 6'da (`assembly_02`) oyuncu `looped_safe_zone` kanıtını elde ettiğinde, `decision_engine.py` (satır 151-156) bunu algılar ve daha önce güvenli önerilen sığınağı iptal ederek arayüze `PREVIOUS RECOMMENDATION INVALIDATED` uyarısı gönderir.

---

## 3. Akademik Güçlü Yönler ve Eleştirilebilecek Zayıflıklar

### 🌟 Akademik Açıdan Güçlü Yönler
1. **Model Bütünlüğü:** AHP ile kriter ağırlıklarının Saaty tutarlılığıyla hesaplanıp doğrudan TOPSIS motoruna dinamik girdi olarak verilmesi (`decision_engine.py` satır 118).
2. **KDS Felsefesi Uyumu:** Karar vericinin sistem önerisini reddedebilmesi ve sistemin bunu bir "hata" değil "pişmanlık analizi verisi" olarak işlemesi.
3. **Şeffaflık ve Açıklanabilirlik (X-DSS):** Her önerinin altında hangi kriterlerin avantaj, hangi kriterlerin risk oluşturduğunun metinsel ve sayısal olarak dökülmesi (`explainability.py`).
4. **Geriye Dönük Karşı-Olgusal (What-if) Desteği:** Aktif oturumu bozmadan geçmiş kararların alternatif etkilerinin bellek içi simülasyonu (`what_if.py`).

### ⚠️ Eleştirilebilecek Zayıflıklar ve Hocaya Karşı Savunma Argümanları
1. **Sentetik Veri Eleştirisi:**
   - *Olası Hoca Eleştirisi:* "Karar matrisindeki sayıları (örneğin güvenlik puanı 75) neye göre belirlediniz? Gerçek bir sensör veya afet verisi mi?"
   - *Savunma Argümanı:* "Hocam, projemiz bir tahmin veya makine öğrenmesi projesi değil; KDS yöntemlerinin pedagojik simülasyonudur. Literatürde kriz simülasyonlarında uzman paneli yargıları (expert judgments) sentetik senaryo matrisleri olarak kodlanır. Sistemimiz mimari olarak veri kaynağından bağımsızdır; gelecekte gerçek IoT sensör verileri doğrudan bu matrise beslenebilir."
2. **Statik AHP Matrisi Eleştirisi:**
   - *Olası Hoca Eleştirisi:* "AHP matrisi oyun sırasında değişmiyor, başlangıçta sabit mi kalıyor?"
   - *Savunma Argümanı:* "Global kriter ağırlıklarımız afet tahliye uzmanı perspektifiyle Saaty ölçeğinde bir kez kalibre edilmiştir ($CR < 0.10$). Ancak 'Duyarlılık Analizi' modülümüz ve Metodoloji sayfamız üzerinden karar verici dilediği an kriter ağırlıklarını ve ikili karşılaştırma matrisini canlı olarak değiştirebilmektedir."
