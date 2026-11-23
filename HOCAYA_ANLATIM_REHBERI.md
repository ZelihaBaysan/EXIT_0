# EXIT_0 — Hocaya Sunum ve Kod Anlatım Rehberi
> **Ders:** Karar Destek Sistemleri (KDS / Decision Support Systems)  
> **Proje Adı:** EXIT_0 — Risk ve Belirsizlik Altında Hayatta Kalma Kararları İçin Oyunlaştırılmış Çok Kriterli Karar Destek Sistemi

---

## 1. 🎤 30 Saniyede Proje Özeti (Hocaya Giriş Konuşması)

> *"Hocam, projemiz **EXIT_0**, afet ve kriz tahliyesi gibi yüksek belirsizlik, eksik bilgi ve zaman baskısı içeren senaryolarda insan karar vericiyi destekleyen bir **Çok Kriterli Karar Destek Sistemidir (KDS)**.*  
>  
> *Sistemin içinde ders kapsamında öğrendiğimiz **AHP**, **TOPSIS**, **Hurwicz**, **Beklenen Değer (EV)**, **Bayes Güncellemesi**, **What-If (Karşı-Olgusal) Analizi** ve **Duyarlılık Analizi** matematiksel olarak kodlanmıştır. Tüm bu karar modelleri, görsel bir simülasyon arayüzü (EDEN) üzerinden karar vericiye şeffaf ve açıklanabilir biçimde sunulmaktadır."*

---

## 2. ⚖️ KDS’nin Temel Felsefesi (Hocanın En Çok Seveceği İlke)

KDS dersinin 1 numaralı kuralı:
> **"Karar Destek Sistemi, karar vericinin yerine karar vermez; karar vericiyi rasyonel verilerle destekler."**

* Simülasyonda EDEN yapay zeka modülü her sahnede matematiksel olarak en optimal seçeneği (örneğin TOPSIS $C_i$ puanı en yüksek olanı) önerir.
* Ancak **nihai karar tamamen insana (oyuncuya) aittir**.
* Karar verici EDEN'ın önerisini kabul edebilir ya da reddedip kendi sezgisiyle başka bir alternatife gidebilir.
* Sistem, karar vericinin bu tercihini ve yarattığı sapmayı **Pişmanlık (Regret)** metriği olarak kaydeder ve raporlar.

---

## 3. 🏗️ Sistem Mimarisi (Kod Nasıl Organize Edildi?)

```
[ FRONTEND: React 19 + TypeScript + Vite ]
   │
   │  REST API (JSON) — api/client.ts
   ▼
[ BACKEND: FastAPI + Python 3.11+ ]
   ├── Routers (API Uç Noktaları): sessions, decisions, analysis, methodology
   ├── KDS Motorları (Services): ahp, topsis, hurwicz, expected_value, bayes, what_if, sensitivity
   └── Database (SQLAlchemy ORM + SQLite): 13 ilişkisel tablo (exit0.db)
```

* **Backend:** Python FastAPI framework'ü ile saf REST API olarak yazıldı. Harici hiçbir yapay zeka API'sine (OpenAI, Gemini vb.) bağımlı değildir; **tüm matematiksel formüller yerel Python kodlarıyla** hesaplanır.
* **Frontend:** React + TypeScript ile bileşen tabanlı, modern bir kokpit (HUD) ve karar pencereleri şeklinde kodlandı.
* **Veritabanı:** SQLite üzerinde 13 tablo (Oturumlar, Karar Logları, Sahneler, Kriterler, Envanter, Kanıtlar, Karakter Durumları vb.).

---

## 4. 🧠 Kod İçindeki KDS Yöntemleri ve Dosya Karşılıkları

Hoca kodları açıp baktığında veya *"Şu formülü nerede kodladın?"* dediğinde göstereceğiniz dosyalar:

### 1. Analitik Hiyerarşi Süreci (AHP) — `backend/app/services/ahp.py`
* **Amaç:** 6 temel karar kriterinin ($C_1$ Güvenlik, $C_2$ Bilgi, $C_3$ Kaynak, $C_4$ Bütünlük, $C_5$ Zaman, $C_6$ Tehdit [Maliyet]) ağırlıklarını belirlemek.
* **Kodun Yaptığı:** Saaty'nin 9'lu ölçeğinde oluşturulan 6x6 ikili karşılaştırma matrisinin sütun normalizasyonunu ve özvektörünü hesaplar.
* **Tutarlılık Kontrolü:** $\lambda_{\max}$ değerini, Tutarlılık İndeksini ($CI = \frac{\lambda_{\max} - n}{n - 1}$) ve $n=6$ için Rastgelelik İndeksi ($RI=1.24$) üzerinden Tutarlılık Oranını ($CR = \frac{CI}{RI}$) hesaplar.
* **Sonuç:** $CR \approx 0.014 \le 0.10$ olduğu için matris Saaty standartlarında **tutarlıdır**.
* **Frontend:** Metodoloji sayfasında hoca kendi matrisini girip canlı olarak $CR$ değerini test edebilir.

### 2. TOPSIS (İdeal Çözüme Yakınlık) — `backend/app/services/topsis.py`
* **Amaç:** Sahnelerdeki alternatif seçenekleri 6 kritere göre sıralamak.
* **Adım Adım Kod Akışı:**
  1. **Vektör Normalizasyonu:** $r_{ij} = \frac{x_{ij}}{\sqrt{\sum x_{kj}^2}}$
  2. **Ağırlıklı Normalizasyon:** $v_{ij} = w_j \cdot r_{ij}$ (AHP'den gelen ağırlıklarla çarpım).
  3. **İdeal Çözümler:** Fayda kriterlerinde maksimum, Maliyet (Tehdit) kriterinde minimum seçilerek Pozitif İdeal ($A^+$) ve Negatif İdeal ($A^-$) noktalar belirlenir.
  4. **Öklid Uzaklıkları:** Her alternatifin $A^+$'a ($S_i^+$) ve $A^-$'ye ($S_i^-$) uzaklığı hesaplanır.
  5. **Göreli Yakınlık Katsayısı:** $C_i = \frac{S_i^-}{S_i^+ + S_i^-}$ (0 ile 1 arasında; 1'e en yakın olan EDEN önerisi olur).
* **Frontend:** Metodoloji sayfasında 5 adımlı şeffaf matris sekmeleriyle hocaya gösterilebilir.

### 3. Belirsizlik Altında Karar: Hurwicz Kriteri — `backend/app/services/hurwicz.py`
* **Amaç:** Olasılıkların tamamen bilinmediği kriz sahnelerinde karar vermek.
* **Formül:** $H_i = \alpha \cdot \max(\text{payoff}_i) + (1 - \alpha) \cdot \min(\text{payoff}_i)$
* **$\alpha$ Parametresi:** Karar vericinin iyimserlik tutumudur. Oyunun başında kullanıcı $\alpha=0.25$ (Kötümser/İhtiyatlı), $\alpha=0.50$ (Dengeli) veya $\alpha=0.75$ (İyimser) seçer. Karar önerisi kullanıcının bu karakterine göre dinamik değişir.

### 4. Risk Altında Karar: Beklenen Değer (EV) — `backend/app/services/expected_value.py`
* **Amaç:** Doğal durum olasılıklarının bilindiği durumlarda rasyonel getiri hesabı.
* **Formül:** $EV_i = \sum_{j} P(s_j) \cdot \text{payoff}_{ij}$
* **Kod:** Olasılıklar toplamının 1.0 olduğunu doğrular ve en yüksek beklenen değere sahip seçeneği önerir.

### 5. Bayes Teoremi ile İnanış Güncellemesi — `backend/app/services/bayes.py`
* **Amaç:** Simülasyon içinde yeni bir kanıt (CCTV kaydı, çelişkili harita vb.) bulunduğunda tehdit hipotezlerinin olasılıklarını güncellemek.
* **Formül:** $P(H_i | E) = \frac{P(E | H_i) \cdot P(H_i)}{\sum P(E | H_k) \cdot P(H_k)}$
* **Oyundaki Yeri:** Kanıtlar toplandıkça arka planda tehdit dağılımı güncellenir ve Bölüm 6'daki sahte sığınağın anlaşılmasını sağlar.

### 6. What-If (Karşı-Olgusal) Analizi — `backend/app/services/what_if.py`
* **Amaç:** "Eğer 3 bölüm önce o kararı değil de diğerini seçseydim ne olurdu?" sorusunu yanıtlamak.
* **Önemli Nokta:** Aktif oyun oturumunun veritabanını **asla bozmaz**. Bellek üzerinde (in-memory) alternatif senaryoyu çalıştırır, durum farklarını ($\Delta Health$, $\Delta Stress$, $\Delta Resources$) hesaplar ve kullanıcıya karşılaştırmalı rapor sunar.

### 7. Duyarlılık (Sensitivity) Analizi — `backend/app/services/sensitivity.py`
* **Amaç:** Kriter ağırlıklarındaki küçük değişimlerin TOPSIS sıralamasını nasıl etkilediğini test etmek.
* **Frontend:** Kriter slider'ları kaydırıldığında backend anında yeni sıralamayı döner ve önerinin değişip değişmediğini yeşil/kırmızı uyarı ile bildirir.

---

## 5. ❓ Hocanın Sorabileceği 7 Soru ve Hazır Cevaplarınız

### Soru 1: "AHP matrisinde tutarlılığı nasıl sağladınız?"
> **Cevabınız:** *"Hocam, Saaty'nin önerdiği $RI$ (Rastgelelik İndeksi) tablosunu kullandık. $n=6$ kriterimiz için $RI=1.24$'tür. Matrisimizin en büyük özdeğeri ($\lambda_{\max}$) üzerinden Tutarlılık İndeksini ($CI$) hesapladık. $CR = CI / RI = 0.014$ çıktı. Bu değer $0.10$'dan küçük olduğu için matrisimiz matematiksel olarak tutarlıdır. Ayrıca metodoloji sayfamızda hocaların farklı matrisler girip $CR > 0.10$ tutarsızlık uyarısını test edebileceği canlı bir interaktif editör de hazırladık."*

### Soru 2: "TOPSIS'te maliyet (cost) kriteri var mı, nasıl yönettiniz?"
> **Cevabınız:** *"Evet hocam, 6. kriterimiz olan **Tehdit Maruziyeti (Threat Exposure)** bir maliyet (Cost) kriteridir. TOPSIS kodumuzda (`topsis.py`), bu kriter için Pozitif İdeal Nokta ($A^+$) seçilirken en küçük (minimum) değer, Negatif İdeal Nokta ($A^-$) seçilirken ise en büyük (maksimum) değer alınmaktadır. Diğer 5 fayda kriterinde ise tam tersi uygulanmaktadır."*

### Soru 3: "Dinamik öneri iptali (Sahte Sığınak) ve Bayes güncellemesi nasıl çalışıyor?"
> **Cevabınız:** *"Bölüm 6'da karakterimiz odadaki saatlerin hep 14:17 olduğunu ve kopyalanmış cesetleri fark edince sisteme 'looped_safe_zone' kanıtı eklenir. Bayes motoru (`bayes.py`), bu delil ile 'Sahte Güvenli Alan' (false_safe_zone) hipotezinin posterior olasılığını %20'den %37.15'e günceller. KDS motoru (`decision_engine.py`) bu delille birlikte `dynamic_notice` oluşturarak ekrana kırmızı renkli 'PREVIOUS RECOMMENDATION INVALIDATED' uyarısını basar. Bu, dinamik afet ortamlarında delil akışıyla tehdit inançlarının güncellenmesini ve karar vericiye anında durum uyarısı iletilmesini sağlar."*

### Soru 4: "What-If analizi yapınca oyuncunun mevcut oyunu bozuluyor mu?"
> **Cevabınız:** *"Hayır hocam, sistem veri tabanındaki aktif oturumu (session state) kesinlikle değiştirmez. SQLAlchemy session'ı commit edilmeden 'dry-run' olarak sadece o kararın hipotetik çıktısı bellekte simüle edilir, farklar kullanıcıya gösterilir ve oturum kaldığı yerden devam eder."*

### Soru 5: "Hurwicz alfa ($\alpha$) katsayısını nerede kullandınız?"
> **Cevabınız:** *"Oyunun giriş ekranında oyuncuya belirsizlik tutumunu soruyoruz: İhtiyatlı ($\alpha=0.25$), Dengeli ($\alpha=0.50$) ve İyimser ($\alpha=0.75$). Doğal durum olasılıklarının bilinemediği Bölüm 1 (Okul Zili) sahnesinde Hurwicz motoru devreye giriyor ve oyuncunun seçtiği $\alpha$ katsayısına göre en iyi ve en kötü durumların ağırlıklı toplamını alarak öneri üretiyor."*

### Soru 6: "Veritabanını nasıl modellediniz?"
> **Cevabınız:** *"SQLite üzerinde 13 ilişkisel tablo tasarladık: `game_sessions`, `decision_logs`, `scenes`, `choices`, `choice_outcomes`, `criteria`, `scene_criteria_scores`, `characters`, `inventory_items`, `evidence_items` vb. `docs/DATABASE_ERD.md` dosyamızda tüm ilişkilerin Mermaid ER şeması yer almaktadır."*

### Soru 7: "Pişmanlık (Regret) puanı nasıl hesaplanıyor?"
> **Cevabınız:** *"Bir sahnede EDEN modelinin önerdiği en yüksek puanlı alternatifin skoru ile oyuncunun fiilen seçtiği alternatifin skoru arasındaki fark alınır: $\text{Regret} = \text{Score}_{\text{optimal}} - \text{Score}_{\text{selected}}$. Eğer oyuncu öneriyi takip ettiyse pişmanlık 0'dır; öneriyi reddedip daha riskli bir seçeneğe gittiyse pişmanlık pozitif bir sapma olarak geçmişe yazılır."*

---

## 6. ⏱️ Canlı Sunumda İzlenecek 5 Dakikalık Gösterim Rotası

Hocanın karşısına geçtiğinizde sırasıyla şu adımları yapın:

1. **Ana Sayfa:** Katılımcı adını girin, $\alpha=0.50$ seçin. Alttaki **"METODOLOJİ VE AKADEMİK SUNUM MODU"** butonuna basın.
2. **Metodoloji Sayfası:**
   - AHP 6x6 matrisini ve $CR=0.014$ tutarlılık oranını gösterin. "Tutarsız Test Matrisi" butonuna basarak $CR > 0.10$ olduğunda sistemin nasıl kırmızı uyarı verdiğini gösterin.
   - TOPSIS bölümünde 5 adımlı (Ham -> Normalize -> Ağırlıklı -> İdeal -> Yakınlık) sekmelere tıklayarak matematiksel şeffaflığı gösterin.
3. **Simülasyona Girin:**
   - Sayfanın üstündeki **Hızlı Jüri Başlatıcı** butonlarından **"1. Sahte Sığınak (Bölüm 6)"** seçeneğine tıklayın.
   - EDEN panelini açın; kırmızı renkli **"DİNAMİK GÜNCELLEME: ÖNCEKİ ÖNERİ İPTAL EDİLDİ"** uyarısını gösterin.
4. **Karar Geçmişi & What-If:**
   - HUD'dan **KARAR GEÇMİŞİ**'ne tıklayın.
   - Listeden bir karara tıklayıp **"BU KARAR İÇİN WHAT-IF ANALİZİ YAP"** butonuna basın. Alternatif seçeneğe tıklayarak $\Delta Health, \Delta Stress$ farklarının nasıl hesaplandığını gösterin.
5. **Duyarlılık Analizi:**
   - Hızlı Başlatıcı'dan **"3. Kontrol Odası 0 (Bölüm 9)"** sahnesine atlayın.
   - EDEN panelinden **DUYARLILIK ANALİZİ**'ni açın. Güvenlik veya Bilgi slider'ını kaydırdığınızda alternatif sonların sıralamasının anlık olarak nasıl yer değiştirdiğini gösterin.

Bu rota ile hocanız dersin **tüm kazanımlarını (AHP, TOPSIS, Hurwicz, Bayes, What-If, Sensitivity)** 5 dakika içinde canlı olarak görmüş olacaktır.
