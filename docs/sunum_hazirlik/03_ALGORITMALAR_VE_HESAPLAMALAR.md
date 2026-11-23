# 03 — Karar Destek Algoritmaları ve Matematiksel Doğrulama

> **Denetçi Rolü:** Karar Destek Sistemleri Akademisyeni & Algoritma Doğrulama Uzmanı  
> **Konu:** EXIT_0 Çekirdeğindeki 8 Karar Yönteminin Matematiksel İncelemesi, Formülleri, Kod Karşılıkları ve Adım Adım Sayısal Doğrulaması

---

## 1. Analitik Hiyerarşi Süreci (AHP - Saaty, 1980)

### A. Neden Seçildi?
Tahliye ve kriz kararlarında 6 farklı hedef (Güvenlik, Bilgi, Kaynak, Grup, Zaman, Tehdit) birbiriyle çelişir (örneğin güvenliği artırmak zaman maliyetini artırır). Bu kriterlerin rastgele veya eşit kabul edilmesi rasyonel değildir. İkili karşılaştırma (pairwise comparison) yöntemiyle uzman yargılarını nesnel ağırlıklara ($w$) dönüştürmek için AHP seçilmiştir.

### B. Matematiksel Formülasyon
1. **İkili Karşılaştırma Matrisi ($A$):** $a_{ji} = 1 / a_{ij}$ ve $a_{ii} = 1$.
2. **Özvektör ve Özdeğer Eşitliği:**  
   $$A \cdot w = \lambda_{\max} \cdot w$$
3. **Ağırlıkların Normalizasyonu:**  
   $$w_i = \frac{v_i}{\sum_{k=1}^n v_k}, \quad \sum_{i=1}^n w_i = 1.0$$
4. **Tutarlılık İndeksi (CI):**  
   $$CI = \frac{\lambda_{\max} - n}{n - 1}$$
5. **Tutarlılık Oranı (CR):**  
   $$CR = \frac{CI}{RI}$$
   ($n=6$ için Saaty Rastgelelik İndeksi $RI = 1.24$). Kriter tutarlılığı için şart: $CR \le 0.10$.

### C. Kod Karşılığı
* **Dosya:** `backend/app/services/ahp.py`
* **Metot:** `calculate_ahp(matrix, criteria_codes)` (satır 6-99)
* **Kritik Kod Parçası:**
  ```python
  eigenvalues, eigenvectors = np.linalg.eig(A)
  real_parts = np.real(eigenvalues)
  max_idx = np.argmax(real_parts)
  lambda_max = float(real_parts[max_idx])
  principal_vector = np.abs(np.real(eigenvectors[:, max_idx]))
  weights_array = principal_vector / np.sum(principal_vector)
  ci = (lambda_max - n) / (n - 1)
  cr = float(ci / ri)
  ```

### D. 🔍 AHP Tutarlılık Oranı İncelemesi: 0.046 ve 0.038 Çelişkisinin Çözümü
> [!IMPORTANT]
> **Hocanın En Çok Dikkatini Çekebilecek Nokta:**  
> Belgelerde (README'de) $CR = 0.046$, `MethodologyPage.tsx` butonunda ise $CR = 0.038$ yazmaktadır. Kodun NumPy ile bizzat hesapladığı gerçek değer ise şudur:

Kodda tanımlı `DEFAULT_AHP_MATRIX` (`backend/app/config.py` satır 46-53):
$$A = \begin{bmatrix}
1.0 & 2.0 & 3.0 & 2.0 & 4.0 & 2.0 \\
1/2 & 1.0 & 2.0 & 1.0 & 3.0 & 1.0 \\
1/3 & 1/2 & 1.0 & 1/2 & 2.0 & 1/2 \\
1/2 & 1.0 & 2.0 & 1.0 & 2.0 & 1/2 \\
1/4 & 1/3 & 1/2 & 1/2 & 1.0 & 1/3 \\
1/2 & 1.0 & 2.0 & 2.0 & 3.0 & 1.0
\end{bmatrix}$$

Bu matris NumPy `np.linalg.eig` fonksiyonu ile işletildiğinde:
* **En Büyük Gerçek Özdeğer ($\lambda_{\max}$):** $6.0862$
* **Tutarlılık İndeksi ($CI$):** $(6.0862 - 6) / 5 = 0.01725$
* **Tutarlılık Oranı ($CR$):** $0.01725 / 1.24 = \mathbf{0.0139}$ ($\approx \mathbf{0.014}$ yani $\%1.4$)
* **Hesaplanan Kriter Ağırlıkları ($w$):**
  - $w_{\text{safety}} = \mathbf{0.3141}$ ($\%31.4$)
  - $w_{\text{threat\_exposure}} = \mathbf{0.2000}$ ($\%20.0$)
  - $w_{\text{information\_gain}} = \mathbf{0.1756}$ ($\%17.6$)
  - $w_{\text{group\_cohesion}} = \mathbf{0.1486}$ ($\%14.9$)
  - $w_{\text{resource\_preservation}} = \mathbf{0.0974}$ ($\%9.7$)
  - $w_{\text{time\_efficiency}} = \mathbf{0.0642}$ ($\%6.4$)

**Hocaya Yapılacak Açıklama:**  
*"Hocam, belgelerde ve buton üzerinde geçmişten kalan eski referanslar bulunuyordu; ancak backend'deki NumPy tabanlı `calculate_ahp()` fonksiyonumuz matrisin özvektörünü hesaplar ve gerçek tutarlılık oranımız $CR \approx 0.014$'tür ($0.0139$). Bu değer $0.10$ eşiğinin oldukça altında olup matrisimizin Saaty standartlarında tutarlı olduğunu ispatlar."*

---

## 2. TOPSIS (Hwang & Yoon, 1981) ve AHP Entegrasyonu

### A. Neden Seçildi?
Afet ortamında tek bir "mükemmel" seçenek yoktur. Bir seçenek çok güvenli ama yavaş olabilir; diğeri çok hızlı ama tehlikeli olabilir. TOPSIS, **"Pozitif İdeal Çözüme (A+) en yakın, Negatif İdeal Çözüme (A-) en uzak"** uzlaşık alternatifi bulduğu için seçilmiştir.

### B. 🔗 AHP-TOPSIS Entegrasyonunun Kod Kanıtı
KDS projelerinde en büyük hata AHP ile TOPSIS'in birbirinden kopuk olmasıdır. EXIT_0'da bu entegrasyon fiziksel kodda doğrudan sağlanmıştır:
* **Dosya:** `backend/app/services/decision_engine.py` (satır 118 ve 133):
  ```python
  # 1. AHP servisinden dinamik ağırlıklar çekilir:
  weights = get_default_ahp_weights() 
  # weights -> {'safety': 0.3141, 'information_gain': 0.1756, ...}
  
  # 2. Bu ağırlık vektörü TOPSIS motoruna parametre olarak verilir:
  topsis_res = calculate_topsis(alt_list, weights, c_types)
  ```
  AHP'den çıkan $w$ vektörü doğrudan TOPSIS ağırlıklı normalizasyon matrisinde ($V = R \cdot w$) kullanılmaktadır.

### C. TOPSIS Matematiksel Adımları (`topsis.py`)
1. **Karar Matrisi ($X_{m \times n}$):** $m$ alternatif, $n=6$ kriter.
2. **Vektör Normalizasyonu ($R$):**
   $$r_{ij} = \frac{x_{ij}}{\sqrt{\sum_{k=1}^m x_{kj}^2}}$$
3. **Ağırlıklı Normalize Matris ($V$):**
   $$v_{ij} = w_j \cdot r_{ij}$$
4. **İdeal Çözümlerin Belirlenmesi:**
   $$A_j^+ = \begin{cases} \max_i(v_{ij}), & j \in \text{Fayda (Safety, Info, Res, Coh, Time)} \\ \min_i(v_{ij}), & j \in \text{Maliyet (Threat Exposure)} \end{cases}$$
   $$A_j^- = \begin{cases} \min_i(v_{ij}), & j \in \text{Fayda (Safety, Info, Res, Coh, Time)} \\ \max_i(v_{ij}), & j \in \text{Maliyet (Threat Exposure)} \end{cases}$$
5. **Öklid Uzaklıkları ($S_i^+, S_i^-$):**
   $$S_i^+ = \sqrt{\sum_{j=1}^n (v_{ij} - A_j^+)^2}, \quad S_i^- = \sqrt{\sum_{j=1}^n (v_{ij} - A_j^-)^2}$$
6. **Göreli Yakınlık Katsayısı ($C_i$):**
   $$C_i = \frac{S_i^-}{S_i^+ + S_i^-}, \quad 0 \le C_i \le 1$$
   $C_i$ değeri 1'e en yakın olan alternatif 1. sıraya yerleşir ve EDEN önerisi olur.

### D. Adım Adım Sayısal Hesaplama Örneği (Sarı Koridor Sahnesi - `school_01`)
* Alternatif 1 ($A_1$): Ana koridoru takip et (Hızlı ama riskli)
* Alternatif 2 ($A_2$): Haritayı ve çevre sınıfları incele (Dengeli / Bilgi odaklı)
* Alternatif 3 ($A_3$): Yangın merdivenine yönel (İhtiyatlı)

Hesaplanan değerler (`/api/methodology/scenes/school_01/topsis-details`):
* $A_2$ Haritayı İncele: $S_2^+ = 0.0312, S_2^- = 0.0745 \implies C_2 = \frac{0.0745}{0.0312 + 0.0745} = \mathbf{0.7048}$ (1. Sıra - EDEN Önerisi)
* $A_3$ Yangın Merdiveni: $S_3^+ = 0.0520, S_3^- = 0.0580 \implies C_3 = \mathbf{0.5273}$ (2. Sıra)
* $A_1$ Ana Koridor: $S_1^+ = 0.0780, S_1^- = 0.0310 \implies C_1 = \mathbf{0.2844}$ (3. Sıra)

---

## 3. Belirsizlik Altında Karar: Hurwicz Kriteri

* **Dosya:** `backend/app/services/hurwicz.py`
* **Formül:**  
  $$H_i = \alpha \cdot \max_j(P_{ij}) + (1 - \alpha) \cdot \min_j(P_{ij})$$
* **Doğal Durumlar (States of Nature):** Zararsız render hatası, artık varlık saldırısı, uzamsal sapma.
* **$\alpha$ Parametresi:** Karar vericinin iyimserlik derecesi ($0 \le \alpha \le 1$).
  - $\alpha = 0.0$: Saf Maximin (Wald - Tam Kötümser / En kötü durumun en iyisi).
  - $\alpha = 1.0$: Saf Maximax (Tam İyimser / En iyi durumun en iyisi).
  - $\alpha = 0.5$: Dengeli Hurwicz.
* **Örnek Doğrulama (Okul Zili Sahnesi):**
  - Hareketsiz kalma seçeneği getirileri: En kötü = 20, En iyi = 80.
  - $\alpha = 0.50$ için: $H = (0.50 \times 80) + (0.50 \times 20) = 40 + 10 = \mathbf{50.0}$.
  - $\alpha = 0.75$ (İyimser) için: $H = (0.75 \times 80) + (0.25 \times 20) = 60 + 5 = \mathbf{65.0}$.
  - Karar önerisi kullanıcının risk profiline göre dinamik olarak yer değiştirir.

---

## 4. Risk Altında Karar: Beklenen Değer (EV)

* **Dosya:** `backend/app/services/expected_value.py`
* **Formül:**  
  $$EV_i = \sum_{j=1}^k P(s_j) \cdot X_{ij}$$
* **Şart:** $\sum_{j=1}^k P(s_j) = 1.0$.
* **Statik Şehir Sahnesi (`city_01`) Sayısal Örneği:**
  - Durum 1: Kararlı Koridor ($P_1 = 0.50$)
  - Durum 2: Hızlı Statik Çöküş ($P_2 = 0.30$)
  - Durum 3: Varlık Müdahalesi ($P_3 = 0.20$)
  - Rota A Getirileri: $[80, 30, 40] \implies EV_A = (0.5 \times 80) + (0.3 \times 30) + (0.2 \times 40) = 40 + 9 + 8 = \mathbf{57.0}$.
  - Rota B Getirileri: $[60, 60, 50] \implies EV_B = (0.5 \times 60) + (0.3 \times 60) + (0.2 \times 50) = 30 + 18 + 10 = \mathbf{58.0}$.
  - Rota B riskli durumlarda daha dengeli olduğu için $58.0 > 57.0$ ile 1. sıraya yerleşir.

---

## 5. Bayes Teoremi ile İnanış Güncellemesi

* **Dosya:** `backend/app/services/bayes.py`
* **Formül:**  
  $$P(H_i | E) = \frac{P(E | H_i) \cdot P(H_i)}{\sum_{k=1}^m P(E | H_k) \cdot P(H_k)}$$
* **5 Temel Tehdit Hipotezi ($H$):**
  1. $H_1$: Çevresel Bozulma (Başlangıç Önsel Olasılığı: $0.35$)
  2. $H_2$: Artık Varlık / Bilinç ($0.25$)
  3. $H_3$: Sahte Güvenli Alan ($0.20$)
  4. $H_4$: Katılımcı Eylemi ($0.10$)
  5. $H_5$: Yönerge Sistem Hatası ($0.10$)
* **Sayısal Güncelleme Örneği:**  
  Tiriyaj katında CCTV kamerasında fazladan 8. bir katılımcı silüeti görüldüğünde (`duplicate_on_cctv` kanıtı), kanıtın $H_2$ altındaki olabilirlik değeri $P(E | H_2) = 0.85$ iken $H_1$ altında $0.15$'tir. Bayes çarpımı sonrası $H_2$ (Artık Varlık) olasılığı $\%25$'ten $\%54$'e fırlar ve arayüzdeki tehdit çubuğu kırmızıya döner.

---

## 6. What-If (Karşı-Olgusal) Analizi

* **Dosya:** `backend/app/services/what_if.py`
* **Matematiksel Mantık:** Durum Uzayı Projeksiyonu.
  - Aktif durum vektörü: $S_t = \langle \text{Health}, \text{Stress}, \text{Resources}, \dots \rangle$
  - Fiili seçim sonucu ulaşılan durum: $S_{t+1}^{\text{actual}}$
  - Hipotetik seçim etkisi: $E_{\text{alt}}$
  - Karşı-olgusal durum: $S_{t+1}^{\text{counterfactual}} = S_t \oplus E_{\text{alt}}$
  - Parametre Fark Vektörü: $\Delta S = S_{t+1}^{\text{counterfactual}} - S_{t+1}^{\text{actual}}$
* **Sistemik Güvenlik:** Kod incelendiğinde `what_if.py` doğrudan `session` üzerinde `db.commit()` çağırmaz; `decision_log` içindeki `state_before_json`'ı bellek içinde kopyalayarak çalıştırır. Aktif oturum asla bozulmaz.

---

## 7. Duyarlılık (Sensitivity) Analizi

* **Dosya:** `backend/app/services/sensitivity.py`
* **İşleyiş:** Kullanıcı kriter ağırlıklarını $w' = [w_1', w_2', \dots, w_6']$ olarak değiştirdiğinde:
  1. Sistem yeni ağırlıkları normalize eder: $w_j'' = w_j' / \sum w_k'$.
  2. TOPSIS algoritması $w''$ ile yeniden koşturulur.
  3. Yeni en iyi alternatif $A^{*\prime}$ ile eski $A^*$ kıyaslanır.
  4. Eğer $A^{*\prime} \neq A^*$ ise `recommendation_changed = True` üretilir.

---

## 8. Pişmanlık (Regret) Analizi

* **Dosya:** `backend/app/services/regret.py`
* **Formül:**  
  $$R_t = \max\left(0.0, \; \text{Score}_{\text{optimal}} - \text{Score}_{\text{selected}}\right)$$
* **Oturum Ortalaması:**  
  $$\overline{R} = \frac{1}{T} \sum_{t=1}^T R_t$$
* Eğer oyuncu EDEN'ın önerdiği seçeneği seçerse $R_t = 0.0$'dır. Daha düşük puanlı bir seçeneğe saparsa sapma miktarı kadar pişmanlık birikir.
