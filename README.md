# EXIT_0

> **Akademik Alt Başlık:**  
> *EXIT_0 — A Gamified Multi-Criteria Decision Support System for Survival Decisions Under Risk and Uncertainty*  
> *(Risk ve Belirsizlik Altında Hayatta Kalma Kararları İçin Oyunlaştırılmış Çok Kriterli Karar Destek Sistemi)*

---

### 📚 Hızlı Belgeler & Kılavuzlar

* ⚡ **[1 Dakikada Hızlı Çalıştırma Kılavuzu (CALISTIRMA.md)](./CALISTIRMA.md)**
* 🎓 **[Hocaya Sunum ve Kod Anlatım Rehberi (HOCAYA_ANLATIM_REHBERI.md)](./HOCAYA_ANLATIM_REHBERI.md)**

---

## 📌 Proje Özeti ve Akademik Amacı

**EXIT_0**, üniversite **Karar Destek Sistemleri (KDS / Decision Support Systems - DSS)** dersi kapsamında geliştirilmiş, çok kriterli karar verme (MCDM), risk analizi ve belirsizlik altında karar teorilerini psikolojik gerilim ve afet simülasyonu temalı etkileşimli bir görsel roman arayüzünde sunan tam teşekküllü bir yazılım projesidir.

Sistem, karar vericinin (oyuncunun) yerine otomatik karar almak için **tasarlanmamıştır**. Temel KDS ilkesine sadık kalınmıştır:

> *"Sistem karar vericiyi destekler; ancak karar vericinin yerine geçmez."*

Kullanıcı, yapay zekanın veya algoritmanın (EDEN) sunduğu önerileri inceleyebilir, önerilen alternatiflerin arkasındaki kriter ağırlıklarını, avantaj ve riskleri görebilir, dilerse öneriyi reddedip kendi stratejisini uygulayabilir.

---

## 🛠️ Kullanılan Teknolojiler

- **Backend:** Python 3.11+, FastAPI, SQLAlchemy 2.x (ORM), Pydantic v2, NumPy, Uvicorn
- **Frontend:** React 19, TypeScript, Vite, Vanilla CSS + CSS Gradients/Glitches, Lucide Icons
- **Veritabanı:** SQLite (İlişkisel 13 tablo)
- **Test Altyapısı:** Pytest (30 adet kapsamlı birim, entegrasyon ve KDS mantık doğrulama testi)
- **Kapsam:** Dışsal ücretli API, bulut hesabı veya harici yapay zeka servisi gerektirmeksizin **%100 yerel (offline)** çalışır.

---

## 🧠 Uygulanan Karar Destek Yöntemleri

1. **Analitik Hiyerarşi Süreci (AHP - Saaty, 1980):**  
   - 6 temel kriterin ($C_1$ Güvenlik, $C_2$ Bilgi Kazanımı, $C_3$ Kaynak Korunumu, $C_4$ Grup Bütünlüğü, $C_5$ Zaman Verimliliği, $C_6$ Tehdit Maruziyeti [Cost]) ikili karşılaştırma matrisi üzerinden özvektör yöntemiyle ağırlıklandırılması.
   - Tutarlılık Oranı: $CR = 0.014 \le 0.10$ (Tutarlı).
2. **TOPSIS (Hwang & Yoon, 1981):**  
   - Pozitif İdeal ($A^+$) ve Negatif İdeal ($A^-$) çözümlere Öklid uzaklığı, Fayda/Maliyet kriter ayrımı ve $C_i$ göreli yakınlık katsayısı hesabı.
3. **Belirsizlik Altında Karar Verme: Hurwicz Kriteri:**  
   - Doğal durum olasılıklarının bilinemediği sahnelerde oyuncunun iyimserlik derecesine ($\alpha = 0.25, 0.50, 0.75$) göre $H_i = \alpha \cdot \max + (1 - \alpha) \cdot \min$ formülü.
4. **Risk Altında Karar Verme: Beklenen Değer (EV):**  
   - Doğal durum olasılıklarının bilindiği durumlarda $EV_i = \sum P(s_j) \cdot \text{payoff}(i, j)$ hesabı.
5. **Bayes İnanış Güncellemesi (Bayesian Updating):**  
   - Yeni kanıtlar toplandıkça 5 temel tehdit hipotezinin (Çevresel Bozulma, Artık Varlık, Sahte Sığınak vb.) sonsal olasılıklarının güncellenmesi.
6. **What-if (Karşı-Olgusal) Analizi:**  
   - Geçmiş kararların veritabanını değiştirmeden hafızada alternatif seçim simülasyonu.
7. **Duyarlılık Analizi (Sensitivity Analysis):**  
   - Kriter ağırlıkları kaydırıldığında TOPSIS sıralamasının canlı olarak güncellenmesi.
8. **Pişmanlık (Regret) Analizi:**  
   - Seçilen alternatif ile optimal model kararı arasındaki puan farkının loglanması.
9. **Açıklanabilir Karar Desteği (Explainable DSS):**  
   - Önerilerin avantajları (+), dezavantajları (-) ve model güven katsayısı ile gerekçelendirilmesi.

---

## 🏛️ Proje Dizin Yapısı

```
KararDestek/
├── backend/
│   ├── app/
│   │   ├── config.py              # AHP matrisi, kriter tanımları, ilk durum
│   │   ├── database.py            # SQLAlchemy bağlantısı ve oturum yönetimi
│   │   ├── models.py              # 13 adet ilişkisel veritabanı tablosu
│   │   ├── schemas.py             # Pydantic v2 modelleri
│   │   ├── routers/               # sessions, scenes, decisions, analysis, methodology
│   │   ├── services/              # ahp, topsis, hurwicz, expected_value, bayes, what_if, sensitivity, regret, decision_engine, story_engine
│   │   └── seed/                  # scenes.json, characters.json, criteria.json, evidence.json, items.json
│   ├── seed_database.py           # Otomatik veritabanı tohumlayıcı
│   ├── tests/                     # 30 adet pytest birim ve entegrasyon testi
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/client.ts          # Typed REST API istemcisi
│   │   ├── types/game.ts          # TypeScript arayüzleri
│   │   ├── components/            # HUD, SceneView, EdenPanel, Evidence, WhatIf, Sensitivity vb.
│   │   ├── pages/                 # GamePage, MethodologyPage, StartScreen
│   │   └── styles/                # index.css, environments.css, glitch.css
│   ├── package.json
│   └── vite.config.ts
├── docs/
│   ├── ARCHITECTURE.md            # KDS mimarisi ve bileşen haritası
│   ├── DATABASE_ERD.md            # Mermaid veritabanı ER diyagramı
│   ├── DSS_METHODS.md             # Matematiksel formüller ve algoritmalar
│   ├── SCENARIO_MAP.md            # Karar ağacı ve dallanma şeması
│   └── COURSE_PROJECT_MAPPING.md  # KDS ders müfredatına eşleme belgesi
└── README.md
```

---

## 🚀 Kurulum ve Çalıştırma

### 1. Backend Kurulumu ve Başlatma

Backend dizinine geçip gereksinimleri yükleyin ve veritabanını tohumlayın:

```powershell
cd backend
python -m pip install -r requirements.txt
python seed_database.py
```

FastAPI sunucusunu başlatın:

```powershell
python -m uvicorn app.main:app --reload --port 8000
```

Sunucu `http://localhost:8000` adresinde çalışacaktır.  
API Dokümantasyonu (Swagger UI): `http://localhost:8000/docs`

### 2. Backend Testlerini Çalıştırma

```powershell
cd backend
python -m pytest
```

### 3. Frontend Kurulumu ve Başlatma

Ayrı bir terminalde `frontend` dizinine geçin:

```powershell
cd frontend
npm install
npm run dev
```

Tarayıcınızda `http://localhost:5173` adresine giderek uygulamayı kullanabilirsiniz.

### 4. Veritabanını Sıfırlama (Reset)

Gerektiğinde simülasyon veritabanını sıfırlamak için:

```powershell
cd backend
Remove-Item exit0.db -ErrorAction SilentlyContinue
python seed_database.py
```

---

## 🌟 Eğitmen / Jüri Gösterim Rotası (Demo Walkthrough)

Ders sunumu veya değerlendirme sırasında tüm KDS yöntemlerini eksiksiz göstermek için şu adımları izleyebilirsiniz:

1. **Giriş (Start Screen):** Katılımcı adını girin ve Belirsizlik Tutumunu ($\alpha=0.50$ Dengeli) seçip **SİMÜLASYONA BAŞLA** butonuna tıklayın.
2. **Oryantasyon:** Odanın konsolunu araştırın &rarr; İlk yardım çantası ve el fenerini envantere ekleyin.
3. **Bölüm 1 - Sarı Koridor (TOPSIS):** **EDEN KARAR DESTEK // ANALYSIS** butonuna basın. Kriter ağırlıklarını, TOPSIS yakınlık skorlarını ($C_i$) ve modelin önerisini inceleyin. İkinci seçeneği (Haritayı incele) seçerek *conflicting_map* kanıtını toplayın.
4. **Bölüm 1 - Okul Zili (HURWICZ):** Belirsizlik altında Hurwicz kriteri devreye girer. Hareketsiz kalma seçeneğinin $\alpha$ katsayısına göre nasıl değerlendirildiğini görün.
5. **Bölüm 2 - Tiriyaj Katı (BAYES GÜNCELLEMESİ):** Güvenlik odasını seçin &rarr; CCTV'de 8. katılımcının görülmesiyle *duplicate_on_cctv* kanıtı alınır ve Bayes tehdit dağılımında *Residual Entity* olasılığı anında yükselir.
6. **Bölüm 3 - Statik Şehir (BEKLENEN DEĞER):** Doğal durum olasılıkları ($P_1=0.50, P_2=0.30, P_3=0.20$) altında Beklenen Değer ($EV$) hesaplamasını inceleyin.
7. **Bölüm 4 - İstasyon 0:** Kontrol odasından *exit0_not_physical* kritik kanıtını toplayın.
8. **Bölüm 6 - Sahte Sığınak (SHOWCASE 1 - DİNAMİK ÖNERİ İPTALİ):** Sığınağa girildiğinde EDEN önce dinlenmeyi önerir. Ancak Deniz'in saatlerin 14:17 olduğunu ve kopyaların bulunduğunu fark etmesiyle *looped_safe_zone* kanıtı alınır. EDEN anında **"PREVIOUS RECOMMENDATION INVALIDATED"** uyarısı vererek önceki önerisini dinamik olarak iptal eder.
9. **Bölüm 8 - Rotalar Arşivi (SHOWCASE 2 - WHAT-IF PROJEKSİYONU):** **KARAR GEÇMİŞİ** panelini açın. Geçmişteki bir karara tıklayarak **WHAT-IF ANALİZİ YAP** butonuna basın. Alternatif bir seçeneğin durum parametrelerini ($\Delta \text{State}$) ve gideceği hipotetik sahneyi görün; aktif oturumun değişmediğini teyit edin.
10. **Bölüm 9 - Kontrol Odası 0 (SHOWCASE 3 - CANLI AĞIRLIKLANDIRMA):** 6 nihai kriter üzerinde kaydırıcıları oynatarak 5 alternatif son (Öncelikli Tahliye, Sonsuza Dek Güvenli, Bilinç Birleştirme, Sistem Tasfiyesi ve Protokol Sıfır) arasındaki TOPSIS sıralamasının canlı olarak nasıl değiştiğini gösterin.

---

## ⚠️ Akademik ve Metodolojik Sınırlılıklar

1. **Sentetik Veri Bildirimi:** Simülasyon içerisindeki tüm kriter puanları, olasılıklar ve getiri değerleri, Karar Destek Sistemleri yöntemlerinin eğitimsel gösterimi amacıyla tasarlanmış pedagojik sentetik verilerdir. Gerçek afet koşullarındaki hayatta kalma olasılıklarını bilimsel olarak tahmin etme iddiası taşımaz.
2. **KDS Sınırları:** EDEN karar destek motoru, yalnızca o anda sahip olduğu bilgi ve toplanan kanıtlar çerçevesinde optimizasyon yapar. Eksik bilgi ortamında yüksek puan alan bir seçenek sonradan olumsuz bir sonuca yol açabilir; bu durum KDS'nin gerçeğe uygun modellenmiş bir kısıtıdır.
