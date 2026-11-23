# 07 — Hızlı Tekrar: Sunumdan 10 Dakika Önce Okunacak Hap Notlar

> **Kullanım Amacı:** Sunum salonuna girmeden veya jürinin karşısına oturmadan önce 5 dakikada göz gezdirilecek kilit formüller, sayılar, dosya yolları ve altın cümleler.

---

## ⚡ 1. Altın Cümleler (Hocaya Karşı Duruş)
1. **Temel Kural:** *"Sistem karar vericinin yerine karar vermez; karar vericiyi destekler."*
2. **Yapay Zekâ Tanımı:** *"EDEN bir derin öğrenme kara kutusu değildir; deterministik bir Yöneylem Araştırması ve Çok Kriterli Karar Verme (MCDM) motorudur."*
3. **Accuracy / F1 Sorulursa:** *"Bu bir ML sınıflandırıcısı olmadığı için accuracy kullanılmaz; Saaty $CR \le 0.10$ ve Pytest doğrulaması esastır."*
4. **AHP Tutarlılık Oranı Sorulursa:** *"NumPy ile hesaplanan gerçek tutarlılık oranımız $CR = \mathbf{0.014}$'tür ($0.0139$). $0.10$ eşiğinden küçüktür ve tam tutarlıdır."*

---

## 📐 2. Kilit Formüller ve Sayılar (Hemen Hatırla)

### AHP (Saaty 1980)
* $A \cdot w = \lambda_{\max} \cdot w$
* $CI = \frac{\lambda_{\max} - n}{n - 1}$
* $CR = \frac{CI}{RI} \quad (n=6 \text{ için } RI = 1.24)$
* **Gerçek Değerler:** $\lambda_{\max} = 6.0862, \quad CI = 0.01725, \quad CR = \mathbf{0.0139} \le 0.10$

### 6 Kriter Ağırlıkları ($w$)
* Güvenlik ($C_1$, Benefit): **%31.4**
* Tehdit Maruziyeti ($C_6$, **Cost**): **%20.0**
* Bilgi Kazanımı ($C_2$, Benefit): **%17.6**
* Grup Bütünlüğü ($C_4$, Benefit): **%14.9**
* Kaynak Korunumu ($C_3$, Benefit): **%9.7**
* Zaman Verimliliği ($C_5$, Benefit): **%6.4**

### TOPSIS (Hwang & Yoon 1981)
* Vektör Normalizasyonu: $r_{ij} = x_{ij} / \sqrt{\sum x_{kj}^2}$
* Ağırlıklı Normalizasyon: $v_{ij} = w_j \cdot r_{ij}$
* Öklid Mesafeleri: $S_i^+ = \sqrt{\sum (v_{ij} - A_j^+)^2}, \quad S_i^- = \sqrt{\sum (v_{ij} - A_j^-)^2}$
* Göreli Yakınlık Katsayısı: $C_i = \frac{S_i^-}{S_i^+ + S_i^-} \quad (C_i \to 1 \text{ İdeal Çözüm})$

### Hurwicz Kriteri (Belirsizlik Altında)
* $H_i = \alpha \cdot \max + (1 - \alpha) \cdot \min$
* $\alpha = 0.25$ (İhtiyatlı/Kötümser), $\alpha = 0.50$ (Dengeli), $\alpha = 0.75$ (İyimser)

### Beklenen Değer (Risk Altında)
* $EV_i = \sum P(s_j) \cdot X_{ij} \quad (\sum P(s_j) = 1.0)$

### Bayes Teoremi (Dinamik Tehdit Güncellemesi)
* $P(H_i | E) = \frac{P(E | H_i) \cdot P(H_i)}{\sum P(E | H_k) \cdot P(H_k)}$

### Pişmanlık (Regret)
* $\text{Regret} = \max\left(0.0, \; \text{Score}_{\text{optimal}} - \text{Score}_{\text{selected}}\right)$

---

## 📂 3. Hangi Dosya Nerede? (Hemen Göster)
* **AHP:** `backend/app/services/ahp.py`
* **TOPSIS:** `backend/app/services/topsis.py`
* **Hurwicz:** `backend/app/services/hurwicz.py`
* **Beklenen Değer:** `backend/app/services/expected_value.py`
* **Bayes:** `backend/app/services/bayes.py`
* **What-If (Karşı-Olgusal):** `backend/app/services/what_if.py`
* **Duyarlılık Analizi:** `backend/app/services/sensitivity.py`
* **Pişmanlık:** `backend/app/services/regret.py`
* **Karar Motoru (Orkestrasyon):** `backend/app/services/decision_engine.py`
* **Açıklanabilirlik:** `backend/app/services/explainability.py`
* **Veritabanı Modelleri (13 Tablo):** `backend/app/models.py`
* **Testler (23 Adet):** `backend/tests/`

---

## 🎯 4. 3 Adımda Canlı Demo Rotası
1. **Giriş:** `http://localhost:5173` &rarr; Metodoloji Sayfasına git &rarr; AHP 6x6 matrisini ve $CR=0.0139$ tutarlılığını göster. TOPSIS 5 adımlı matrisleri göster.
2. **Bölüm 6 (Sahte Sığınak):** Demo kısayollarından Sahte Sığınak'a tıkla &rarr; EDEN panelini aç &rarr; Kırmızı renkli **"DİNAMİK GÜNCELLEME: ÖNCEKİ ÖNERİ İPTAL EDİLDİ"** uyarısını göster.
3. **What-If ve Duyarlılık:** Karar Geçmişini aç &rarr; **What-If Analizi Yap** butonuna basarak durum farkını göster. EDEN panelinden **Duyarlılık Analizi** slider'larını oynatarak sıralamanın canlı değiştiğini göster.
