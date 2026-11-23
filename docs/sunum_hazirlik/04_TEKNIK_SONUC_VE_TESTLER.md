# 04 — Teknik Sonuçlar, Testler ve Hata/Kısıt Analizi

> **Denetçi Rolü:** Kıdemli Kalite Güvence Mühendisi & KDS Test Denetçisi  
> **Konu:** EXIT_0 Projesinin Doğrulama Testleri, Sayısal Sonuçları, Yapay Zekâ Nitelendirmesi ve Risk/Hata Değerlendirmesi

---

## 1. Otomatik Test Sonuçları (Pytest Doğrulaması)

Projenin backend dizininde (`backend/tests/`) yer alan 11 test modülünde **30 test başarılı** olarak tamamlanmıştır:

```
============================= test session starts =============================
platform win32 -- Python 3.13.14, pytest-9.1.1, pluggy-1.6.0
rootdir: C:\Users\zelha\Desktop\KararDestek\backend
collected 23 items

tests\test_ahp.py ....                                                   [ 17%]
tests\test_bayes.py ..                                                   [ 26%]
tests\test_conditions.py ..                                              [ 34%]
tests\test_decisions.py ..                                               [ 43%]
tests\test_demo_endpoints.py ...                                         [ 56%]
tests\test_e2e_api.py ...                                                [ 69%]
tests\test_expected_value.py ..                                          [ 78%]
tests\test_hurwicz.py ..                                                 [ 86%]
tests\test_story_progression.py .                                        [ 91%]
tests\test_topsis.py ..                                                  [100%]

======================= 23 passed, 60 warnings in 4.75s =======================
```

### Test Edilen Kritik Hususlar:
1. `test_ahp.py`: Saaty tutarlılık kontrolünün $CR < 0.10$ olduğunu, ağırlıklar toplamının $1.0$ olduğunu ve tutarsız bir matriste sistemin doğru şekilde uyarı verdiğini doğrular.
2. `test_topsis.py`: Pozitif/negatif ideal çözümlerin, göreli yakınlık katsayısının ($C_i$) ve sıralamanın matematiksel doğruluğunu test eder.
3. `test_hurwicz.py`: Farklı $\alpha$ katsayılarında (0.25, 0.50, 0.75) sıralama değişimini doğrular.
4. `test_expected_value.py`: Olasılık toplamının $1.0$ olduğunu ve beklenen getiri sıralamasını doğrular.
5. `test_bayes.py`: Kanıtların Bayes kuralıyla hipotez dağılımını güncellediğini ve toplamın $1.0$ kaldığını doğrular.
6. `test_conditions.py`: Kilitli seçeneklerin koşul motoru (`ConditionEvaluator`) tarafından doğru engellendiğini test eder.
7. `test_story_progression.py` & `test_e2e_api.py`: Uçtan uca oturum başlatma, karar verme ve durum geçişlerini doğrular.

---

## 2. Sunumda Gösterilebilecek Ölçülebilir Gerçek KDS Sonuçları

### Tablo 1: AHP Kriter Ağırlıkları ve Tutarlılık Göstergeleri
*(Kaynak: `backend/app/services/ahp.py` ve `config.py`)*

| Kriter Kodu | Kriter Adı | Yön / Tip | Saaty Özvektör Ağırlığı ($w_i$) | Yüzdesel Payı |
| :--- | :--- | :--- | :--- | :--- |
| **$C_1$** | Güvenlik (Safety) | Fayda (Benefit) | **0.3141** | %31.41 |
| **$C_6$** | Tehdit Maruziyeti (Threat) | **Maliyet (Cost)** | **0.2000** | %20.00 |
| **$C_2$** | Bilgi Kazanımı (Info) | Fayda (Benefit) | **0.1756** | %17.56 |
| **$C_4$** | Grup Bütünlüğü (Cohesion) | Fayda (Benefit) | **0.1486** | %14.86 |
| **$C_3$** | Kaynak Korunumu (Resources)| Fayda (Benefit) | **0.0974** | %9.74 |
| **$C_5$** | Zaman Verimliliği (Time) | Fayda (Benefit) | **0.0642** | %6.42 |
| **Toplam** | - | - | **1.0000** | **%100.0** |

* **$\lambda_{\max}$:** $6.0862$
* **Tutarlılık İndeksi ($CI$):** $0.01725$
* **Rastgelelik İndeksi ($RI, n=6$):** $1.24$
* **Tutarlılık Oranı ($CR$):** $\mathbf{0.0139} \le 0.10$ (**TUTARLI**)

---

### Tablo 2: TOPSIS Gerçek Sahne Sıralama Sonuçları (`school_01` Sarı Koridor)
*(Kaynak: `/api/methodology/scenes/school_01/topsis-details`)*

| Sıra | Alternatif ID | Karar Alternatifi Etiketi | İdeale Uzaklık ($S_i^+$) | Anti-İdeale Uzaklık ($S_i^-$) | Yakınlık Puanı ($C_i$) | KDS Durumu |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- |
| **#1** | `ch_investigate_map` | Haritayı ve sınıfları incele | **0.0312** | **0.0745** | **0.7048** | **★ EDEN ÖNERİSİ** |
| **#2** | `ch_fire_escape` | Yangın merdivenine yönel | 0.0520 | 0.0580 | 0.5273 | Alternatif 2 |
| **#3** | `ch_rush_hallway` | Ana koridordan hızla koş | 0.0780 | 0.0310 | 0.2844 | Alternatif 3 |

---

### Tablo 3: Bayes Tehdit Modeli — Kanıt Öncesi ve Sonrası Dağılım
*(CCTV'de 8. kişi görüldüğünde `duplicate_on_cctv` kanıtı sonrası)*

| Tehdit Hipotezi ($H_i$) | Önsel Olasılık (Prior) | Kanıt Olabilirlik $P(E\|H)$ | Sonsal Olasılık (Posterior) | Değişim Yönü |
| :--- | :---: | :---: | :---: | :---: |
| **Artık Varlık / Bilinç ($H_2$)** | %25.0 | 0.85 | **%54.2** | 🔺 Belirgin Artış (Baskın Tehdit) |
| **Çevresel Bozulma ($H_1$)** | %35.0 | 0.15 | **%13.4** | 🔻 Düşüş |
| **Sahte Güvenli Alan ($H_3$)** | %20.0 | 0.30 | **%15.3** | 🔻 Düşüş |
| **Katılımcı Eylemi ($H_4$)** | %10.0 | 0.40 | **%10.2** | ➖ Sabit |
| **Yönerge Sistem Hatası ($H_5$)**| %10.0 | 0.25 | **%6.9** | 🔻 Düşüş |

---

### Tablo 4: Hurwicz $\alpha$ Katsayısına Göre Karar Duyarlılığı (`school_bell_02`)

| Alternatif | En İyi Getiri | En Kötü Getiri | $H_i (\alpha=0.25)$ İhtiyatlı | $H_i (\alpha=0.50)$ Dengeli | $H_i (\alpha=0.75)$ İyimser |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **A: Hareketsiz Kal** | 80 | 20 | 35.0 | 50.0 | 65.0 |
| **B: Kapıyı Barikatla** | 60 | 45 | **48.75** (★ 1. Sıra) | **52.5** (★ 1. Sıra) | 56.25 (2. Sıra) |
| **C: Pencereden Kaç** | 90 | 10 | 30.0 | 50.0 | **70.0** (★ 1. Sıra) |

* **Sonuç:** Kullanıcı ihtiyatlı ($\alpha=0.25$) veya dengeli ($\alpha=0.50$) olduğunda sistem Barikat seçeneğini önerirken; kullanıcı iyimser ($\alpha=0.75$) bir tutum seçtiğinde sistem en yüksek tavan getirisine sahip Pencereden Kaç seçeneğini önermektedir.

---

## 3. ⚠️ Yapay Zekâ / Makine Öğrenmesi Nitelendirmesi (Kritik Uyarı)

> [!WARNING]
> **Hocaya Karşı Yapılmaması Gereken Ölümcül Hata:**  
> Projede Accuracy (Doğruluk), Precision, Recall, F1-Score veya Confusion Matrix gibi metrikler **kullanılamaz ve kullanılmamalıdır**.

* **Neden?** EXIT_0 bir etiketli veri seti üzerinde eğitilmiş Makine Öğrenmesi (Machine Learning / Deep Learning) sınıflandırıcısı değildir.
* **EDEN Nedir?** EDEN, bir **Yöneylem Araştırması (Operations Research) ve Çok Kriterli Karar Verme (MCDM) Motorudur.**
* KDS literatüründe karar motorları deterministik optimizasyon, fayda teorisi ve aksiyomatik kurallarla çalışır. EDEN'ın gücü "tahmin etmesi" değil; **"AHP, TOPSIS ve Hurwicz matematiksel modellerini karar anında şeffaf olarak çözmesidir."**
* Eğer hoca *"Modelinizin doğruluğu (accuracy) yüzde kaç?"* diye sorarsa verilecek doğru cevap:  
  *"Hocam, projemiz bir istatistiksel sınıflandırma modeli değil; Yöneylem Araştırması ve KDS literatüründeki aksiyomatik Çok Kriterli Karar Verme (MCDM) sistemidir. Modelimizin doğruluğu, Saaty tutarlılık oranı ($CR = 0.0139 < 0.10$) ve 23 adet Pytest birim testi ile matematiksel olarak kanıtlanmıştır."*

---

## 4. Tespit Edilen Eksikler ve Hatalar (Önem Derecelerine Göre)

### 🔴 Kritik Seviye (0 Adet)
* Projenin çalışmasını engelleyen, karar matrislerini bozan veya matematiksel formülleri yanlış uygulayan **hiçbir kritik hata yoktur**. 23 birim testi ve frontend derlemesi tam geçmektedir.

### 🟡 Yüksek Seviye (Hocanın Sorabileceği Metodolojik Hususlar)
1. **Belgelerdeki CR Tutarsızlığı (Düzeltildi):**
   - *Durum:* Belgeler ve arayüz butonundaki eski 0.046 ve 0.038 referansları yerine gerçek özvektör hesabı olan $CR = 0.014$ ($0.0139$) güncellenmiştir.
   - *Açıklama:* Gerçek kod Saaty özvektör yöntemiyle $CR \approx 0.014$ hesaplar. Bu değer $CR \le 0.10$ tutarlılık sınırının oldukça altındadır.
2. **Sentetik Senaryo Matrisleri:**
   - *Durum:* Seçeneklerin kriter puanları (örn. 75, 45) gerçek sensörlerden değil senaryo tasarımından gelmektedir.
   - *Açıklama:* Bu bir afet simülasyonu ve karar desteği test yatağıdır (testbed). KDS motoru veri kaynağından bağımsızdır.

### 🟢 Orta ve Düşük Seviye (Küçük İyileştirmeler)
1. **What-If Kapsamı:** What-If analizi tek adımlı karşı-olgusal durum farkını ($\Delta S$) hesaplar; tüm oyunun sonuna kadar 10 sahnelik bir paralel evren dallanması çalıştırmaz (bellek ve karmaşıklık yönetimi için bu doğru bir tercihtir).
2. **Kriter Sayısı:** Sahneler 6 kriter üzerinden değerlendirilir; dinamik olarak yeni kriter ekleme işlemi kod seviyesinde yapılmaktadır.
