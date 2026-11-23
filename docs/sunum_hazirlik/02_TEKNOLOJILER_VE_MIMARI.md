# 02 — Kullanılan Teknolojiler ve Sistem Mimarisi

> **Denetçi Rolü:** Kıdemli Yazılım Mimarı  
> **Konu:** EXIT_0 Projesinin Teknoloji Yığını (Tech Stack), Mimari Tasarımı ve Bileşenler Arası Veri Akışı

---

## 1. Teknoloji Yığınının Doğrulanması ve Analizi

Projede kullanılan tüm teknolojiler fiziksel kod tabanı üzerinde taranmış, her birinin somut işlevi ve dosya konumları belirlenmiştir:

| Teknoloji | Tür / Katman | Ne İşe Yarar? | EXIT_0'daki Somut Görevi | Kod Dosyaları | Neden Tercih Edildi? | Hocaya Nasıl Açıklanmalı? |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Python (3.11+)** | Programlama Dili | Backend çekirdek dili | Karar modelleri ve iş mantığının işletilmesi | Tüm `backend/` dizini | Bilimsel hesaplama kütüphaneleri ve hızlı geliştirme standardı | *"KDS matematiksel modellerini saf algoritmalarla yazmak için veri biliminde standart olan Python'ı tercih ettik."* |
| **FastAPI** | Web Framework | Yüksek performanslı asenkron REST API sunucusu | Frontend ile KDS servisleri arasındaki HTTP uç noktaları | `backend/app/main.py`, `routers/*.py` | Pydantic ile yerel veri doğrulama ve otomatik OpenAPI (Swagger) üretimi | *"KDS hesaplama sonuçlarını frontend'e JSON formatında tip güvenli ve milisaniye düzeyinde gecikmeyle aktarmak için kullandık."* |
| **SQLAlchemy (2.x)** | ORM (Object-Relational Mapping) | Veritabanı tablolarını Python sınıfları olarak yönetir | 13 ilişkisel tablonun oluşturulması ve CRUD işlemleri | `backend/app/models.py`, `database.py` | SQL sorgularını kod seviyesinde tip güvenli ve enjeksiyon riskinden uzak tutmak | *"Veritabanındaki karar loglarını ve senaryo matrislerini nesne yönelimli olarak yönetmek için ORM katmanı oluşturduk."* |
| **Pydantic (v2)** | Veri Doğrulama (Schema) | API istek ve yanıtlarının tip kontrolü | JSON şemalarının doğrulanması (AHP, TOPSIS, Decision) | `backend/app/schemas.py` | Hatalı veya eksik veri girişini API seviyesinde engellemek | *"Kullanıcıdan gelen matris veya karar seçimlerinin veri tiplerini API seviyesinde doğrulamak için kullandık."* |
| **NumPy** | Bilimsel Hesaplama | Çok boyutlu matris ve vektör işlemleri | AHP özdeğer/özvektör ve TOPSIS Öklid uzaklık hesapları | `ahp.py`, `topsis.py` | Matris cebiri ve vektörel normalizasyonda $O(n)$ hız ve doğruluk | *"AHP ve TOPSIS'teki matris normalizasyonunu ve özvektör hesaplarını saf döngüler yerine NumPy'ın optimize matris fonksiyonlarıyla yaptık."* |
| **Uvicorn** | ASGI Sunucusu | FastAPI uygulamasını çalıştıran web sunucusu | HTTP trafiğinin yönetilmesi | `run_backend.bat`, `main.py` | Asenkron Python sunucu standardı | *"FastAPI backend'imizi yerel ağda yayına alan yüksek performanslı web sunucusudur."* |
| **React (19)** | UI Kütüphanesi | Bileşen tabanlı kullanıcı arayüzü | Karar kokpiti, HUD, analiz pencereleri | `frontend/src/App.tsx`, `components/*.tsx` | Durum (state) yönetimi ve dinamik arayüz güncellemesi | *"Karar vericinin durumundaki (sağlık, stres vb.) değişimleri sayfayı yenilemeden anlık olarak ekrana yansıtmak için React kullandık."* |
| **TypeScript** | Programlama Dili | Statik tip kontrollü JavaScript | API yanıtlarının ve oyun nesnelerinin tip tanımları | `frontend/src/types/game.ts` | Çalışma zamanı (runtime) hatalarını derleme aşamasında yakalamak | *"Backend'den gelen karmaşık KDS veri yapılarını (AHP ağırlıkları, TOPSIS matrisleri) arayüzde sıfır hata ile yönetebilmek için TypeScript kullandık."* |
| **Vite** | Frontend Build Tool | Yeni nesil hızlı frontend derleyici | React uygulamasının paketlenmesi ve yerel sunumu | `frontend/vite.config.ts`, `package.json` | Anlık HMR (Hot Module Replacement) ve 700 ms derleme hızı | *"Modern, hafif ve optimize bir frontend geliştirme ortamı sağlamak için Vite kullandık."* |
| **CSS (Vanilla + Variables)**| Stil ve Tasarım | Arayüzün görselleştirilmesi | Cam efekti (glassmorphism), CRT vignette, göstergeler | `frontend/src/styles/*.css` | Harici ağır kütüphanelere (Tailwind vb.) bağımlı kalmadan tam kontrol | *"Afet simülasyonu atmosferini CSS değişkenleri ve donanım hızlandırmalı efektlerle hafif bir biçimde oluşturduk."* |
| **Lucide React** | İkon Kütüphanesi | Vektörel SVG ikonlar | HUD göstergeleri ve buton sembolleri | `HUD.tsx`, `EdenPanel.tsx` vb. | Hafif, modern ve tutarlı UI ikonları | *"Kullanıcı arayüzünde okunabilirliği artırmak için standart vektörel semboller kullandık."* |
| **SQLite** | İlişkisel Veritabanı | Dosya tabanlı SQL veritabanı | 13 tablonun yerel diskte saklanması (`exit0.db`) | `backend/exit0.db`, `database.py` | Sıfır konfigürasyon, sunucu gerektirmemesi ve %100 taşınabilirlik | *"Jüriye ve hocaya sunum yaparken harici bir veritabanı sunucusu (PostgreSQL/MySQL) kurma zorunluluğunu ortadan kaldırmak için taşınabilir SQLite kullandık."* |
| **Pytest** | Test Çerçevesi | Otomatik birim ve entegrasyon testleri | KDS algoritmalarının ve API uçlarının matematiksel testi | `backend/tests/*.py` (30 test) | Matematiksel formüllerin doğruluğunu kanıtlamak | *"Tüm KDS formüllerimizin ve sınır durumlarımızın doğruluğunu 30 adet otomatik test ile kanıtladık."* |

---

## 2. Genel Sistem Mimarisi (Architectural Overview)

EXIT_0, klasik **3 Katmanlı Mimari (3-Tier Architecture)** ve literatürdeki **Sprague KDS Mimarisi** prensipleriyle tasarlanmıştır:

```mermaid
flowchart TD
    subgraph Sunum Katmanı [SUNUM VE ETKİLEŞİM KATMANI (Frontend - React + TypeScript)]
        UI[StartScreen / GamePage / MethodologyPage]
        HUD[HUD - Hayati Göstergeler]
        EDEN_UI[EDEN Analiz ve Açıklama Paneli]
        WHATIF_UI[What-If Simülasyon Paneli]
        SENS_UI[Duyarlılık Analizi Paneli]
    end

    subgraph API Katmanı [API VE İLETİŞİM KATMANI (FastAPI REST API)]
        C_API[Typed REST Client - api/client.ts]
        Router_Sessions[Sessions Router]
        Router_Decisions[Decisions Router]
        Router_Analysis[Analysis Router]
        Router_Methodology[Methodology Router]
    end

    subgraph Mantık Katmanı [KDS VE İŞ MANTIĞI KATMANI (Decision & Story Engines)]
        StoryEng[StoryEngine - Oturum ve Durum Yönetimi]
        DecEng[DecisionEngine - Yöntem Dağıtıcı]
        CondEng[ConditionEvaluator - Kilit/Koşul Motoru]
        EffEng[EffectEngine - Etki ve Değişim Motoru]
        Explain[Explainability - Açıklanabilirlik Motoru]
        
        subgraph Modeller [Matematiksel Karar Modelleri]
            AHP[AHP - Özvektör ve Tutarlılık]
            TOPSIS[TOPSIS - İdeal Çözüme Yakınlık]
            HURWICZ[Hurwicz - Belirsizlik Analizi]
            EV[Beklenen Değer - Risk Analizi]
            BAYES[Bayes Teoremi - İnanış Güncelleme]
            SENS[Duyarlılık Analizi Motoru]
            WHATIF[What-If Karşı-Olgusal Projeksiyon]
            REGRET[Pişmanlık Hesaplayıcı]
        end
    end

    subgraph Veri Katmanı [VERİ YÖNETİM KATMANI (SQLite + SQLAlchemy ORM)]
        DB[(exit0.db - 13 İlişkisel Tablo)]
        T_Session[game_sessions]
        T_Logs[decision_logs]
        T_Scenes[scenes & choices]
        T_Criteria[choice_criteria & criteria]
    end

    %% İletişim Hatları
    UI <--> C_API
    C_API <--> Router_Sessions & Router_Decisions & Router_Analysis & Router_Methodology
    
    Router_Decisions --> StoryEng
    Router_Analysis --> DecEng
    Router_Methodology --> AHP & TOPSIS
    
    StoryEng --> CondEng & EffEng & DecEng & REGRET & BAYES
    DecEng --> AHP & TOPSIS & HURWICZ & EV & Explain
    Router_Analysis --> SENS & WHATIF
    
    StoryEng <--> DB
    DecEng <--> DB
```

---

## 3. Katmanlar Arası İletişim ve Veri Akışı

### A. Senaryo Yükleme ve Analiz İstemi (Read Flow)
1. Oyuncu sahneye ulaştığında `GamePage.tsx`, `api.getCurrentScene(sessionId)` ve `api.getAnalysis(sessionId)` çağrılarını yapar.
2. `analysis.py` uç noktası `DecisionEngine.evaluate_scene_decision()` metodunu tetikler.
3. Sahnenin karar yöntemine (`TOPSIS`, `HURWICZ` veya `EXPECTED_VALUE`) göre ilgili matematiksel servis çalıştırılır.
4. Hesaplanan sıralama, öneri ve avantaj/dezavantaj metinleri JSON olarak frontend'e döner ve ekranda EDEN öneri rozeti aktifleşir.

### B. Karar Verme ve Durum Güncellemesi (Write Flow)
1. Karar verici bir seçeneğe tıklar (`api.makeDecision(sessionId, choiceId)`).
2. `decisions.py`, isteği `StoryEngine.process_decision()` metoduna iletir.
3. `ConditionEvaluator` seçeneğin kilitli olup olmadığını kontrol eder.
4. Karar anındaki KDS önerisi ve kullanıcının seçimi kıyaslanarak `regret` (pişmanlık) hesaplanır.
5. `EffectEngine` can, stres, zaman ve kaynak değişimlerini uygular (0-100 sınırlarına sabitler).
6. Yeni bir delil keşfedildiyse `bayes.py` çalışarak tehdit olasılıklarını günceller.
7. `DecisionLog` tablosuna önceki durum, sonraki durum, önerilen alternatif, seçilen alternatif ve pişmanlık skoru kaydedilir.
8. Bir sonraki sahne ve yeni oyuncu durumu tek bir atomik işlemle (`db.commit()`) kaydedilerek frontend'e döndürülür.
