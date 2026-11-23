# EXIT_0 — Karar Destek Metotları ve Matematiksel Formülasyonlar

Bu dokümanda **EXIT_0** simülasyonunda uygulanan tüm karar teorisi ve çok kriterli karar verme algoritmaları ayrıntılı matematiksel adımlarıyla belgelenmiştir.

---

## 1. Analitik Hiyerarşi Süreci (AHP - Saaty, 1980)

AHP, karar kriterlerinin önem derecelerini uzman yargılarına dayalı ikili karşılaştırma matrisleri ($A$) üzerinden hesaplar:

$$A = \begin{bmatrix}
1 & a_{12} & \dots & a_{1n} \\
1/a_{12} & 1 & \dots & a_{2n} \\
\vdots & \vdots & \ddots & \vdots \\
1/a_{1n} & 1/a_{2n} & \dots & 1
\end{bmatrix}$$

### Özdeğer / Özvektör Hesabı
Öncelik vektörü $w$, $A \cdot w = \lambda_{\max} \cdot w$ eşitliğini sağlayan en büyük gerçek özdeğere ($\lambda_{\max}$) karşılık gelen özvektörün normalizasyonu ile elde edilir:
$$w_i = \frac{v_i}{\sum_{k=1}^n v_k}$$

### Tutarlılık Analizi
- **Tutarlılık İndeksi (CI):**
  $$CI = \frac{\lambda_{\max} - n}{n - 1}$$
- **Tutarlılık Oranı (CR):**
  $$CR = \frac{CI}{RI}$$
  Burada $RI$ (Rastgele İndeks), Saaty'nin tablosundan alınır ($n=6$ için $RI = 1.24$).
- $CR \le 0.10$ ise ikili karşılaştırmalar tutarlı ve güvenilirdir.

---

## 2. TOPSIS (Hwang & Yoon, 1981)

TOPSIS yöntemi, alternatiflerin Pozitif İdeal Çözüme ($A^+$) olan yakınlığı ve Negatif İdeal Çözüme ($A^-$) olan uzaklığı üzerinden sıralama yapar.

### Adım 1: Karar Matrisinin Oluşturulması
$m$ alternatif ve $n$ kriterden oluşan $X = [x_{ij}]_{m \times n}$ matrisi.

### Adım 2: Vektör Normalizasyonu
$$r_{ij} = \frac{x_{ij}}{\sqrt{\sum_{k=1}^m x_{kj}^2}}$$

### Adım 3: Ağırlıklı Normalize Matris
$$v_{ij} = w_j \cdot r_{ij}$$

### Adım 4: İdeal ve Negatif İdeal Çözümler
- **Pozitif İdeal Çözüm ($A^+$):**
  $$A^+_j = \begin{cases} \max_i(v_{ij}), & j \in \text{Fayda (Benefit)} \\ \min_i(v_{ij}), & j \in \text{Maliyet (Cost)} \end{cases}$$
- **Negatif İdeal Çözüm ($A^-$):**
  $$A^-_j = \begin{cases} \min_i(v_{ij}), & j \in \text{Fayda (Benefit)} \\ \max_i(v_{ij}), & j \in \text{Maliyet (Cost)} \end{cases}$$

### Adım 5: Öklid Uzaklıkları
$$S_i^+ = \sqrt{\sum_{j=1}^n (v_{ij} - A^+_j)^2}, \quad S_i^- = \sqrt{\sum_{j=1}^n (v_{ij} - A^-_j)^2}$$

### Adım 6: Göreli Yakınlık Katsayısı ($C_i$)
$$C_i = \frac{S_i^-}{S_i^+ + S_i^-}, \quad 0 \le C_i \le 1$$
Alternatifler $C_i$ değerlerine göre azalan sırada sıralanır ($C_i \to 1$ ideal çözüme en yakın).

---

## 3. Belirsizlik Altında Karar Verme: Hurwicz Kriteri

Doğal durum olasılıklarının bilinemediği ortamlarda (örneğin okul zili sahnesindeki anomali):
$$H_i = \alpha \cdot \max_j(\text{payoff}_{ij}) + (1 - \alpha) \cdot \min_j(\text{payoff}_{ij})$$
- $\alpha = 0.25$: İhtiyatlı / Kötümser (Maximin ağırlıklı).
- $\alpha = 0.50$: Dengeli tutum.
- $\alpha = 0.75$: İyimser (Maximax ağırlıklı).

---

## 4. Risk Altında Karar Verme: Beklenen Değer (EV)

Doğal durumların gerçekleşme olasılıkları bilindiğinde veya tahmin edildiğinde:
$$EV_i = \sum_{j=1}^k P(\text{state}_j) \cdot \text{payoff}(i, j)$$
Kısıt: $\sum_{j=1}^k P(\text{state}_j) = 1.0$.

---

## 5. Bayes İnanış Güncellemesi (Bayesian Updating)

5 adet çekirdek tehdit hipotezi tanımlanmıştır:
1. $H_1$: Çevresel Bozulma
2. $H_2$: Artık Varlık / Bilinç
3. $H_3$: Sahte Sığınak
4. $H_4$: Katılımcı Müdahalesi
5. $H_5$: Yönerge Sistem Hatası

Yeni bir $E$ delili toplandığında sonsal olasılık şu şekilde hesaplanır:
$$P(H_i | E) = \frac{P(E | H_i) \cdot P(H_i)}{\sum_k P(E | H_k) \cdot P(H_k)}$$

---

## 6. What-if (Karşı-Olgusal) Analizi

Geçmişte alınmış bir kararın alternatif bir seçimle değiştirilmesi durumunda oluşacak durum projeksiyonunu aktif oturumun veritabanını **değiştirmeden** bellek üzerinde simüle eder:
$$\Delta \text{State} = \text{State}_{\text{counterfactual}} - \text{State}_{\text{actual}}$$

---

## 7. Pişmanlık (Regret) Metriği

Karar vericinin seçtiği alternatif ile modelin en yüksek puan verdiği alternatif arasındaki fark:
$$\text{Regret} = \max_k(\text{Score}_k) - \text{Score}_{\text{selected}}$$

---

## 8. Model Güven Hevristiği (Model Confidence)

$$\text{Confidence} = \text{clamp}\left(0.35 + \frac{\text{Information}}{200} + \min(\text{EvidenceCount} \times 0.04, 0.20), 0.35, 0.95\right)$$
Model güveni bir kesinlik değil; bilgi yeterliliği ve kanıt doygunluğu göstergesidir.
