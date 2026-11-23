# EXIT_0 — Üniversite Karar Destek Sistemleri Ders Konuları Eşleme Belgesi

Bu belge, **EXIT_0** projesinin üniversite düzeyindeki Karar Destek Sistemleri (KDS) ders müfredatındaki kavramlarla birebir nasıl örtüştüğünü ve nerede uygulandığını göstermektedir.

---

### 1. GERÇEK DÜNYA PROBLEMİ
- **Teorik Karşılığı:** Kriz yönetimi, acil durum tahliyesi ve kaynak kısıtı altında çok amaçlı karar verme.
- **EXIT_0'daki Yeri:** Afet simülasyonunda çöken altyapı, çelişkili anonslar, yaralı arkadaş yönetimi ve güvenli çıkış rotası tespiti.
- **Dosya Referansı:** `app/seed/scenes.json`, `docs/ARCHITECTURE.md`.

### 2. KARAR VERİCİ (DECISION MAKER)
- **Teorik Karşılığı:** Karar süreçlerinde nihai tercihi yapan, risk ve değer yargılarını taşıyan insan aktör.
- **EXIT_0'daki Yeri:** Oyuncu (`Subject 07`). Sistem öneriyi sunar ancak oyuncu dilediği alternatifi seçme özgürlüğüne sahiptir.

### 3. KARAR ALTERNATİFLERİ
- **Teorik Karşılığı:** Karar vericinin aralarından seçim yapabileceği sonlu seçenekler kümesi.
- **EXIT_0'daki Yeri:** 31 sahne genelinde tanımlanmış 64 benzersiz karar alternatifi (`Choice` tablosu).

### 4. DEĞERLENDİRME KRİTERLERİ
- **Teorik Karşılığı:** Alternatiflerin performansını ölçen bağımsız boyutlar (Fayda ve Maliyet).
- **EXIT_0'daki Yeri:** 
  - $C_1$: Güvenlik (Benefit)
  - $C_2$: Bilgi Kazanımı (Benefit)
  - $C_3$: Kaynak Korunumu (Benefit)
  - $C_4$: Grup Bütünlüğü (Benefit)
  - $C_5$: Zaman Verimliliği (Benefit)
  - $C_6$: Tehdit Maruziyeti (Cost)
- **Dosya Referansı:** `app/config.py`, `app/seed/criteria.json`.

### 5. KRİTER AĞIRLIKLARI VE AHP
- **Teorik Karşılığı:** Kriterlerin önem derecelerinin belirlenmesi ve tutarlılık analizi.
- **EXIT_0'daki Yeri:** Saaty'nin $6 \times 6$ ikili karşılaştırma matrisi üzerinden özvektör yöntemiyle ağırlık hesabı ($w_{\text{safety}} \approx 0.314$, $CR \approx 0.014 < 0.10$).
- **Dosya Referansı:** `app/services/ahp.py`, `tests/test_ahp.py`.

### 6. ÇOK KRİTERLİ KARAR VERME: TOPSIS
- **Teorik Karşılığı:** İdeal ve negatif ideal çözümlere Öklid uzaklığı ile alternatif sıralaması.
- **EXIT_0'daki Yeri:** Çok kriterli sahnelerde (Örn: Sarı Koridor, Tiriyaj, İstasyon, AVM Kaynak Dağıtımı ve Kontrol Odası).
- **Dosya Referansı:** `app/services/topsis.py`, `tests/test_topsis.py`.

### 7. BELİRSİZLİK ALTINDA KARAR VERME: HURWICZ KRİTERİ
- **Teorik Karşılığı:** Olasılıkların bilinemediği durumlarda iyimserlik derecesi $\alpha$ ile seçim yapma.
- **EXIT_0'daki Yeri:** Okul Zili sahnesi (`school_bell_02`) ve Mankenler sahnesi (`mall_mannequin_02`).
- **Dosya Referansı:** `app/services/hurwicz.py`, `tests/test_hurwicz.py`.

### 8. RİSK ALTINDA KARAR VERME: BEKLENEN DEĞER (EV)
- **Teorik Karşılığı:** Olasılık dağılımları bilindiğinde beklenen matematiksel faydanın hesabı.
- **EXIT_0'daki Yeri:** Statik Şehir rota seçimi sahnesi (`city_01`).
- **Dosya Referansı:** `app/services/expected_value.py`, `tests/test_expected_value.py`.

### 9. BAYES TEOREMİ VE İNANIRLIK GÜNCELLEMESİ
- **Teorik Karşılığı:** Yeni kanıtlar ışığında önsel inançların (prior) sonsal dağılıma (posterior) dönüştürülmesi.
- **EXIT_0'daki Yeri:** 5 tehdit hipotezinin deliller (`duplicate_on_cctv`, `looped_safe_zone` vb.) toplandıkça güncellenmesi.
- **Dosya Referansı:** `app/services/bayes.py`, `tests/test_bayes.py`.

### 10. KARAR AĞACI VE DALLANMA
- **Teorik Karşılığı:** Kararların ardışık akışı ve durum bağımlı dallanmalar.
- **EXIT_0'daki Yeri:** 10 bölüm ve 5 alternatif son içeren senaryo karar ağı.
- **Dosya Referansı:** `docs/SCENARIO_MAP.md`.

### 11. WHAT-IF (KARŞI-OLGUSAL) ANALİZİ
- **Teorik Karşılığı:** "Farklı bir seçim yapılsaydı ne olurdu?" projeksiyonu.
- **EXIT_0'daki Yeri:** Rotalar Arşivi (`archive_01`) ve Karar Geçmişi modalında geçmiş kararların durum farkı ($\Delta \text{State}$) simülasyonu.
- **Dosya Referansı:** `app/services/what_if.py`, `frontend/src/components/WhatIfPanel.tsx`.

### 12. DUYARLILIK ANALİZİ (SENSITIVITY ANALYSIS)
- **Teorik Karşılığı:** Parametre değişimlerinin optimal kararı değiştirme eşiklerinin aranması.
- **EXIT_0'daki Yeri:** EDEN panelindeki interaktif kaydırıcılarla kriter ağırlıklarının anlık değiştirilip TOPSIS sıralamasının canlı güncellenmesi.
- **Dosya Referansı:** `app/services/sensitivity.py`, `frontend/src/components/SensitivityPanel.tsx`.

### 13. PİŞMANLIK (REGRET) ANALİZİ
- **Teorik Karşılığı:** Fırsat maliyeti ve kaçırılan faydanın ölçülmesi.
- **EXIT_0'daki Yeri:** Her karar için $R = S_{\text{optimal}} - S_{\text{seçilen}}$ hesabı ve nihai raporda ortalama pişmanlık analizi.
- **Dosya Referansı:** `app/services/regret.py`, `frontend/src/components/FinalReport.tsx`.

### 14. VERİ YÖNETİMİ MODÜLÜ
- **Teorik Karşılığı:** KDS'nin veri tabanı ve saklama katmanı.
- **EXIT_0'daki Yeri:** SQLite ilişkisel veritabanı, 13 tablo ve SQLAlchemy ORM.
- **Dosya Referansı:** `app/models.py`, `app/database.py`, `docs/DATABASE_ERD.md`.

### 15. MODEL YÖNETİMİ MODÜLÜ
- **Teorik Karşılığı:** KDS'nin analitik hesaplama ve algoritma kütüphanesi.
- **EXIT_0'daki Yeri:** `app/services/` klasörü altındaki bağımsız matematiksel servisler.

### 16. DİYALOG VE KULLANICI ARAYÜZÜ MODÜLÜ
- **Teorik Karşılığı:** Karar verici ile sistem arasındaki iletişim ortamı.
- **EXIT_0'daki Yeri:** React 19, TypeScript, Vite, CRT scanline ve glitch efektli görsel roman arayüzü.

### 17. AÇIKLANABİLİRLİK (EXPLAINABLE DSS)
- **Teorik Karşılığı:** Sistemin ürettiği önerinin nedenlerini karar vericiye şeffaf biçimde sunması.
- **EXIT_0'daki Yeri:** EDEN panelindeki avantajlar (+), dezavantajlar (-), AHP ağırlık etkisi ve model güven göstergesi.
- **Dosya Referansı:** `app/services/explainability.py`.

### 18. ETİK VE SINIRLILIKLAR
- **Teorik Karşılığı:** KDS modellerinin sınırları, yapay veri uyarısı ve nihai sorumluluğun insanda kalması ilkesi.
- **EXIT_0'daki Yeri:** Sistem genelinde ve raporda vurgulanan pedagogik sentetik veri uyarısı.
