# 05 — Akademik Sunum Planı (14 Slayt)

> **Sunum Başlığı:** EXIT_0 — Risk ve Belirsizlik Altında Hayatta Kalma Kararları İçin Çok Kriterli Karar Destek Sistemi  
> **Süre:** 12 - 15 Dakika  
> **Hedef Kitle:** Karar Destek Sistemleri / Endüstri Mühendisliği / Bilgisayar Mühendisliği Öğretim Üyeleri ve Jüri

---

### Slayt 1: Başlık ve Giriş
* **Başlık:** EXIT_0 — Risk ve Belirsizlik Altında Hayatta Kalma Kararları İçin Çok Kriterli Karar Destek Sistemi
* **İçerik:**
  - Karar Destek Sistemleri Dersi Dönem Projesi
  - Çok Kriterli Karar Verme (MCDM), Risk ve Belirsizlik Teorileri Entegrasyonu
  - İnsan Odaklı ve Açıklanabilir KDS Yaklaşımı
* **Görsel / Şema:** EXIT_0 CRT Arayüzü Logosu ve Sistem Genel Bakış Ekran Görüntüsü.
* **Konuşmacı Notu:** *"Sayın hocam, bugün afet ve tahliye krizlerinde insan karar vericiyi destekleyen çok kriterli karar destek sistemimiz EXIT_0'ı sunacağım."*
* **Olası Hoca Sorusu:** "Bu bir oyun mu, KDS mi?"  
  *Cevap:* "Oyunlaştırma, karar vericinin stres ve zaman baskısı altında karar aldığı simülasyon ortamıdır. Çekirdek tamamen matematiksel KDS algoritmalarıyla çalışır."

---

### Slayt 2: Problem Tanımı ve KDS Felsefesi
* **Başlık:** Karar Problemi ve Temel KDS Yaklaşımı
* **İçerik:**
  - **Problem:** Tesis içi çöküş ve bilgi eksikliği altında 6 kişilik grubun güvenli tahliyesi.
  - **Kısıtlar:** Kısıtlı zaman, azalan kaynaklar, artan stres ve çatışan hedefler.
  - **Temel İlke:** *"Sistem karar vericinin yerine karar vermez; karar vericiyi destekler."*
  - Kullanıcı EDEN'ın önerisini reddetmekte tamamen özgürdür.
* **Görsel / Şema:** Sprague KDS Çerçevesi (Veri - Model - Arayüz - Karar Verici döngüsü).
* **Konuşmacı Notu:** *"Literatürde KDS'nin en temel kuralı karar vericinin ikame edilmemesidir. Sistemimiz karar vericiyi bilgilendirir, gerekçeleri sunar fakat tercihi insana bırakır."*

---

### Slayt 3: Sistem Mimarisi ve Teknoloji Yığını
* **Başlık:** Katmanlı Yazılım Mimarisi (3-Tier Architecture)
* **İçerik:**
  - **Frontend:** React 19, TypeScript, Vite, CSS Göstergeler (HUD)
  - **Backend:** Python FastAPI, Pydantic v2 (Veri Doğrulama), NumPy (Matris Cebiri)
  - **Veritabanı:** SQLite & SQLAlchemy ORM (13 İlişkisel Tablo)
  - **Test Altyapısı:** Pytest (23 Birim ve Entegrasyon Testi)
* **Görsel / Şema:** `02_TEKNOLOJILER_VE_MIMARI.md` dosyasındaki Mermaid mimari akış şeması.
* **Konuşmacı Notu:** *"Sistemimiz tamamen yerel çalışan, bağımsız ve modüler bir mimaridir. Dışsal hiçbir yapay zeka servisine bağımlı olmadan tüm hesaplamaları yerel matematik motorlarıyla yapar."*

---

### Slayt 4: Karar Kriterleri ve Model Hiyerarşisi
* **Başlık:** 6 Temel Karar Kriteri ve Kriter Tipleri
* **İçerik:**
  - $C_1$: Güvenlik (Safety) — **Fayda** (Ağırlık: %31.4)
  - $C_2$: Bilgi Kazanımı (Information Gain) — **Fayda** (Ağırlık: %17.6)
  - $C_3$: Kaynak Korunumu (Resources) — **Fayda** (Ağırlık: %9.7)
  - $C_4$: Grup Bütünlüğü (Cohesion) — **Fayda** (Ağırlık: %14.9)
  - $C_5$: Zaman Verimliliği (Time) — **Fayda** (Ağırlık: %6.4)
  - $C_6$: Tehdit Maruziyeti (Threat Exposure) — **Maliyet (Cost)** (Ağırlık: %20.0)
* **Görsel / Şema:** Kriterlerin Fayda/Maliyet ayrımını ve ağırlık dağılımını gösteren pasta grafik veya bar chart.
* **Konuşmacı Notu:** *"Tahliye problemimizde 5 fayda, 1 maliyet kriteri belirledik. Tehdit maruziyeti maliyet kriteri olduğu için ideal çözümde minimum seviyede hedeflenir."*

---

### Slayt 5: Kriter Ağırlıklandırma: AHP (Analitik Hiyerarşi Süreci)
* **Başlık:** Saaty AHP Yöntemi ve Tutarlılık Doğrulaması
* **İçerik:**
  - $6 \times 6$ İkili Karşılaştırma Matrisi ($A$)
  - En büyük özdeğer yöntemi: $A \cdot w = \lambda_{\max} \cdot w$
  - $\lambda_{\max} = 6.0862, \quad CI = 0.01725$
  - Rastgelelik İndeksi ($RI, n=6$) = $1.24$
  - **Tutarlılık Oranı:** $CR = 0.0139 \le 0.10$ (**Kabul Edilebilir Tutarlı**)
* **Görsel / Şema:** 6x6 Karşılaştırma Matrisi tablosu ve hesaplanan öncelik vektörü ($w$).
* **Konuşmacı Notu:** *"Kriter ağırlıklarımızı Saaty'nin özvektör formülasyonuyla hesapladık. $CR=0.0139$ ile $0.10$ sınırının çok altında mükemmel bir tutarlılık elde ettik."*

---

### Slayt 6: Çok Kriterli Sıralama: TOPSIS Algoritması
* **Başlık:** TOPSIS ile Uzlaşık Alternatif Seçimi
* **İçerik:**
  - 1. Adım: Vektör Normalizasyonu ($r_{ij} = x_{ij} / \sqrt{\sum x_{kj}^2}$)
  - 2. Adım: AHP Ağırlıklı Normalizasyon ($v_{ij} = w_j \cdot r_{ij}$)
  - 3. Adım: Pozitif İdeal ($A^+$) ve Negatif İdeal ($A^-$) Noktalar
  - 4. Adım: Öklid Uzaklıkları ($S_i^+, S_i^-$)
  - 5. Adım: Göreli Yakınlık Katsayısı ($C_i = S_i^- / (S_i^+ + S_i^-)$)
* **Görsel / Şema:** $A^+$ ve $A^-$ noktaları arasındaki Öklid mesafesini gösteren 2 boyutlu uzay gösterimi.
* **Konuşmacı Notu:** *"AHP'den elde ettiğimiz ağırlık vektörünü doğrudan TOPSIS'e aktarıyoruz. Alternatifleri ideal çözüme yakınlıklarına göre $C_i$ katsayısıyla sıralıyoruz."*

---

### Slayt 7: Gerçek Bir Karar Sahnesi Örneği (`school_01`)
* **Başlık:** TOPSIS Canlı Hesaplama Sonuçları
* **İçerik:**
  - Sarı Koridor Sahnesi: 3 Alternatif Seçenek
  - Seçenek 1: Hızlı Koridor Koşusu $\implies C_1 = 0.2844$ (3. Sıra)
  - Seçenek 2: Haritayı ve Sınıfları İncele $\implies C_2 = 0.7048$ (**1. Sıra - EDEN Önerisi**)
  - Seçenek 3: Yangın Merdivenine Yönel $\implies C_3 = 0.5273$ (2. Sıra)
* **Görsel / Şema:** Metodoloji sayfasındaki 5 adımlı şeffaf matris ekran görüntüsü.
* **Konuşmacı Notu:** *"Burada görüldüğü gibi sistem haritayı incelemeyi önermektedir; çünkü bilgi ve güvenlik faydası tehdit maliyetini fazlasıyla dengelemektedir."*

---

### Slayt 8: Belirsizlik ve Risk Karar Modelleri
* **Başlık:** Hurwicz Kriteri ve Beklenen Değer (EV)
* **İçerik:**
  - **Belirsizlik (Hurwicz):** $H_i = \alpha \cdot \max + (1 - \alpha) \cdot \min$  
    Olasılıklar bilinmediğinde karar vericinin $\alpha$ optimizm katsayısına (0.25, 0.50, 0.75) göre dinamik sıralama.
  - **Risk (Beklenen Değer):** $EV_i = \sum P(s_j) \cdot X_{ij}$  
    Senaryo olasılıkları toplamı $1.0$ olan durumlarda matematiksel beklenen fayda hesabı.
* **Görsel / Şema:** Hurwicz $\alpha$ değişimine göre alternatiflerin getiri eğrileri grafiği.
* **Konuşmacı Notu:** *"Olasılıkların bilinemediği sahnelerde Hurwicz'i, olasılıkların tahmin edilebildiği sahnelerde ise Beklenen Değer modelini devreye soktuk."*

---

### Slayt 9: Dinamik Bayes İnanış Güncellemesi
* **Başlık:** Bayes Teoremi ile Tehdit Olasılıklarının Güncellenmesi
* **İçerik:**
  - $P(H_i | E) = \frac{P(E | H_i) \cdot P(H_i)}{\sum P(E | H_k) \cdot P(H_k)}$
  - 5 Tehdit Hipotezi (Çevresel Bozulma, Artık Varlık, Sahte Sığınak vb.)
  - Yeni kanıt toplandıkça tehdit dağılımı anlık olarak güncellenir.
* **Görsel / Şema:** `duplicate_on_cctv` kanıtı öncesi ve sonrası tehdit dağılımı sütun grafiği.
* **Konuşmacı Notu:** *"Simülasyonda toplanan her delil Bayes kuralıyla tehdit hipotezlerimizi günceller ve KDS'nin çevresel farkındalığını artırır."*

---

### Slayt 10: Dinamik Öneri İptali (Showcase 1)
* **Başlık:** Değişen Çevre Şartlarında Önerinin İptali
* **İçerik:**
  - **Sahne:** Bölüm 6 — Sahte Sığınak (`assembly_02`)
  - EDEN başlangıçta sığınağa sığınmayı önerir.
  - `looped_safe_zone` kanıtı (mekânsal döngü ve kopyalar) bulunduğunda sığınağın güvenli olmadığı anlaşılır.
  - **Sonuç:** EDEN önceki önerisini anında iptal eder: *"PREVIOUS RECOMMENDATION INVALIDATED"*
* **Görsel / Şema:** Arayüzdeki kırmızı renkli Dinamik İptal Uyarı Paneli ekran görüntüsü.
* **Konuşmacı Notu:** *"Gerçek krizlerde veri değiştikçe KDS eski önerisinde ısrar etmemelidir. Sistemimiz yeni delille birlikte önceki tavsiyesini anında geçersiz kılabilmektedir."*

---

### Slayt 11: Karşı-Olgusal (What-If) ve Duyarlılık Analizi
* **Başlık:** What-If Simülasyonu ve Canlı Duyarlılık Analizi
* **İçerik:**
  - **What-If:** Aktif oturumu bozmadan geçmiş bir kararda diğer seçenek seçilseydi ne olurdu? ($\Delta S$ durum farkı hesabı).
  - **Duyarlılık Analizi:** Kriter ağırlıkları kaydırıldığında TOPSIS sıralamasının kararlılık (robustness) testi.
* **Görsel / Şema:** What-If karşılaştırma modalı ve Duyarlılık slider'ları ekran görüntüsü.
* **Konuşmacı Notu:** *"Karar verici geriye dönük karar geçmişini açıp alternatif seçimlerin hipotetik etkilerini test edebilir ve kriter slider'ları ile modelin duyarlılığını ölçebilir."*

---

### Slayt 12: Pişmanlık (Regret) ve Nihai Analitik Raporu
* **Başlık:** Pişmanlık Analizi ve Simülasyon Sonu Analitiği
* **İçerik:**
  - $\text{Regret} = \max(0.0, \; \text{Score}_{\text{optimal}} - \text{Score}_{\text{selected}})$
  - KDS Uyum Oranı: $\% \text{ Takip} \text{ vs } \% \text{ Red}$
  - Hayatta kalma oranı ve ortalama pişmanlık puanı
* **Görsel / Şema:** FinalReport ekranı (KPI kartları, yöntem dağılımı, nihai Bayes dağılımı).
* **Konuşmacı Notu:** *"Simülasyon sonunda oyuncunun KDS önerilerine ne kadar uyduğu ve optimalden saptığı anlarda ne kadar pişmanlık biriktirdiği raporlanır."*

---

### Slayt 13: Testler, Doğrulama ve Sınırlılıklar
* **Başlık:** Doğrulama Sonuçları ve Akademik Sınırlılıklar
* **İçerik:**
  - **Test Doğrulaması:** 23 Pytest birim testi başarılı
  - **Yapay Zekâ Nitelendirmesi:** Deterministik Yöneylem Araştırması ve KDS Motoru (Sınıflandırma/ML modeli değildir).
  - **Sınırlılıklar:** Senaryo puanları KDS eğitim simülasyonu için sentetik modellenmiştir; model anlık bilgi sınırlarına tabidir.
* **Görsel / Şema:** Pytest konsol çıktı görüntüsü ve test modülleri tablosu.
* **Konuşmacı Notu:** *"Tüm formüllerimiz 23 otomatik test ile doğrulanmıştır. Sistemimiz tahmin yapan opak bir kara kutu değil, şeffaf bir KDS motorudur."*

---

### Slayt 14: Sonuç ve Katkılar
* **Başlık:** Özet ve Kazanımlar
* **İçerik:**
  - Çoklu KDS metotlarının (AHP, TOPSIS, Hurwicz, EV, Bayes) tek bir senaryoda başarıyla birleştirilmesi.
  - İnsan-KDS etkileşiminin ve karar özgürlüğünün korunması.
  - Açıklanabilir ve sorgulanabilir karar desteği altyapısı.
  - Teşekkürler & Soru-Cevap.
* **Görsel / Şema:** GitHub proje deposu ve iletişim bilgileri.
* **Konuşmacı Notu:** *"EXIT_0, KDS dersinde öğrendiğimiz tüm teorik yaklaşımların çalışan, test edilmiş ve etkileşimli bir yazılıma dönüştürülmüş halidir. Dinlediğiniz için teşekkür ederim, sorularınızı yanıtlamaktan memnuniyet duyarım."*
