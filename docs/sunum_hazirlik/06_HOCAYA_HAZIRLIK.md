# 06 — Hocaya Hazırlık: 30 Teknik Soru ve Hazır Cevaplar

> **Kullanım Kılavuzu:** Bu doküman, jüri veya ders hocasının sunum sırasında ve sonrasında yöneltebileceği en zorlayıcı 30 teknik/teorik soruyu ve bunlara verilecek profesyonel, kendinden emin cevapları içerir. Yanıt verirken parantez içindeki dosya ve satır referanslarını hocaya açıp gösterebilirsiniz.

---

### 1. "KDS (Karar Destek Sistemi) ile klasik bir yazılım arasındaki temel fark nedir?"
* **Cevabınız:** *"Hocam, klasik yazılımlar işlem odaklıdır (transaction processing); girdiyi alır, deterministik kuralı işletir ve sonucu kaydeder. Karar Destek Sistemleri ise yarı-yapılandırılmış veya yapılandırılmamış karar problemlerinde karar vericiye alternatifleri analiz etme, kriterleri ağırlıklandırma, duyarlılık analizi ve what-if simülasyonları yapma imkânı sunan analiz odaklı sistemlerdir."*
* **Kanıt Dosyası:** `docs/ARCHITECTURE.md` (Sprague KDS modeli).

---

### 2. "AHP matrisinizdeki 0.046 ve 0.038 değerleri nedir, gerçek tutarlılık oranınız kaç?"
* **Cevabınız:** *"Hocam, eski dokümanlarda kalan 0.046 ve 0.038 değerleri yerine projemiz Saaty'nin en büyük özdeğer ($\lambda_{\max}$) formülasyonunu NumPy ile çalıştırmaktadır (`backend/app/services/ahp.py`). Kodumuzun hesapladığı gerçek değer $\lambda_{\max} = 6.0862$, $CI = 0.01725$ ve $CR = \mathbf{0.014}$'tür ($0.0139$). $0.014 \le 0.10$ olduğu için matrisimiz matematiksel olarak tam tutarlıdır ve belgeler ile arayüzdeki buton bu değere eşitlenmiştir."*
* **Kanıt Dosyası:** `backend/app/services/ahp.py` (satır 48-77), `backend/app/config.py` (satır 46-53).

---

### 3. "AHP'de tutarlılık oranı (CR) formülü nedir ve $RI$ nereden gelir?"
* **Cevabınız:** *"$CI = \frac{\lambda_{\max} - n}{n - 1}$ formülüyle Tutarlılık İndeksi bulunur. Tutarlılık Oranı ise $CR = \frac{CI}{RI}$ ile hesaplanır. $RI$ (Random Index), Saaty tarafından binlerce rastgele matris simülasyonuyla türetilmiş standart tablodur. Bizim $n=6$ kriterimiz için literatürdeki $RI$ değeri $1.24$'tür."*
* **Kanıt Dosyası:** `backend/app/config.py` (satır 31-43 `SAATY_RI` sözlüğü).

---

### 4. "AHP ile TOPSIS birbirinden bağımsız mı çalışıyor, yoksa entegre mi?"
* **Cevabınız:** *"Tamamen entegre çalışmaktadır hocam. `decision_engine.py` içinde TOPSIS çağrılmadan önce `get_default_ahp_weights()` fonksiyonu çalıştırılır, AHP'nin özvektör ağırlıkları ($w$) alınır ve TOPSIS fonksiyonuna ağırlık vektörü olarak aktarılır. AHP kriterlerin ağırlığını belirler, TOPSIS ise alternatifleri bu ağırlıklarla sıralar."*
* **Kanıt Dosyası:** `backend/app/services/decision_engine.py` (satır 118: `weights = get_default_ahp_weights()` ve satır 133: `calculate_topsis(alt_list, weights, c_types)`).

---

### 5. "TOPSIS'te vektör normalizasyonu yerine neden doğrusal normalizasyon kullanmadınız?"
* **Cevabınız:** *"Hwang ve Yoon'un (1981) orijinal TOPSIS algoritması vektör normalizasyonunu ($r_{ij} = x_{ij} / \sqrt{\sum x_{kj}^2}$) şart koşar. Vektör normalizasyonu, geometrik olarak her kriter vektörünü birim uzunluğa normalize ettiği için Öklid uzaklığı hesaplamasında kriterlerin birbirine göre ölçek sapmasını en aza indirir."*
* **Kanıt Dosyası:** `backend/app/services/topsis.py` (satır 54-58).

---

### 6. "TOPSIS'te maliyet (cost) kriteri nasıl hesaba katılıyor?"
* **Cevabınız:** *"6. kriterimiz olan Tehdit Maruziyeti (Threat Exposure) bir maliyet kriteridir. Kodumuzda Fayda kriterleri için Pozitif İdeal Nokta ($A^+$) sütundaki maksimum değerken, Maliyet kriterinde $A^+$ için sütundaki en küçük (minimum) değer seçilmektedir. Negatif İdealde ($A^-$) ise tam tersi uygulanmaktadır."*
* **Kanıt Dosyası:** `backend/app/services/topsis.py` (satır 66-74).

---

### 7. "TOPSIS'te göreli yakınlık katsayısı ($C_i$) neyi ifade eder ve formülü nedir?"
* **Cevabınız:** *"$C_i = \frac{S_i^-}{S_i^+ + S_i^-}$ formülüyle hesaplanır. $0$ ile $1$ arasında değer alır. $S_i^-$ negatif ideale uzaklık, $S_i^+$ pozitif ideale uzaklıktır. $C_i$, alternatifin anti-ideal çözüme olan mesafesinin toplam mesafeye oranını ifade eder. $C_i \to 1$ olması alternatifin en ideal çözüm olduğunu gösterir."*
* **Kanıt Dosyası:** `backend/app/services/topsis.py` (satır 80-87).

---

### 8. "Belirsizlik altında karar verme ile risk altında karar verme arasındaki fark nedir?"
* **Cevabınız:** *"Risk altında karar vermede doğal durumların olasılık dağılımı ($P(s_j)$) bilinmektedir ve toplamları 1.0'dır (örneğin Beklenen Değer modeli). Belirsizlik altında karar vermede ise olası durumların gerçekleşme olasılıkları kesinlikle bilinemez; bu yüzden karar vericinin öznel tutumu (Hurwicz $\alpha$ katsayısı, Maximin veya Maximax) devreye girer."*
* **Kanıt Dosyası:** `backend/app/services/hurwicz.py` vs `backend/app/services/expected_value.py`.

---

### 9. "Hurwicz $\alpha$ katsayısı EXIT_0'da neyi temsil ediyor?"
* **Cevabınız:** *"Hurwicz optimizm katsayısıdır ($0 \le \alpha \le 1$). Oyuncunun giriş ekranında seçtiği tutumu temsil eder: İhtiyatlı ($\alpha=0.25$), Dengeli ($\alpha=0.50$) ve İyimser ($\alpha=0.75$). $\alpha \to 0$ kötümser (Wald/Maximin), $\alpha \to 1$ iyimser (Maximax) karara yaklaşır. $H_i = \alpha \cdot \max + (1-\alpha) \cdot \min$ formülüyle çalışır."*
* **Kanıt Dosyası:** `backend/app/services/hurwicz.py` (satır 22-43).

---

### 10. "Beklenen Değer (EV) fonksiyonunda olasılıklar 1.0 etmezse ne olur?"
* **Cevabınız:** *"Kodumuzda tolerans kontrolü bulunmaktadır (`math.isclose(total_prob, 1.0)`). Eğer küçük yuvarlama farkları varsa sistem otomatik normalize eder; ancak pozitif olmayan veya sıfır toplamlı bir durum gelirse `ValueError` fırlatarak matematiksel tutarsızlığın önüne geçer."*
* **Kanıt Dosyası:** `backend/app/services/expected_value.py` (satır 23-31).

---

### 11. "Bayes Teoremi projenizde ne amaçla kullanılmıştır?"
* **Cevabınız:** *"Dinamik tehdit modellemesi için kullanılmıştır. Başlangıçta 5 tehdit hipotezimiz için önsel (prior) olasılıklar vardır. Oyuncu simülasyonda yeni bir kanıt (CCTV kaydı, çelişkili harita vb.) bulduğunda, Bayes formülüyle ($P(H|E) = \frac{P(E|H)P(H)}{P(E)}$) tehdit dağılımı anında güncellenir ve arayüzdeki tehdit olasılığı değişir."*
* **Kanıt Dosyası:** `backend/app/services/bayes.py` (satır 5-39).

---

### 12. "What-If (Karşı-Olgusal) analizinin KDS açısından değeri nedir?"
* **Cevabınız:** *"What-if analizi, yöneticinin veya karar vericinin 'Geçmişte X yerine Y'yi seçseydim parametrelerim ne olurdu?' sorusunu geriye dönük test etmesini sağlar. En kritik teknik özelliği ise aktif veritabanı durumunu (session state) değiştirmemesidir. Bellekte dry-run simülasyon yaparak $\Delta \text{State}$ farkını hesaplar."*
* **Kanıt Dosyası:** `backend/app/services/what_if.py` (satır 46-78).

---

### 13. "Duyarlılık Analizi (Sensitivity Analysis) arayüzde nasıl gösteriliyor?"
* **Cevabınız:** *"Kullanıcı EDEN panelinden Duyarlılık Analizini açtığında 6 kriterin ağırlık slider'larını görür. Ağırlığı kaydırdığı anda arka planda yeni ağırlıklar $1.0$'a normalize edilir, TOPSIS baştan koşturulur ve önerinin değişip değişmediği canlı olarak ekrana basılır (`recommendation_changed`)."*
* **Kanıt Dosyası:** `backend/app/services/sensitivity.py` (satır 30-58), `frontend/src/components/SensitivityPanel.tsx`.

---

### 14. "Pişmanlık (Regret) puanı nasıl hesaplanır?"
* **Cevabınız:** *"$R = \max(0.0, \; \text{Score}_{\text{optimal}} - \text{Score}_{\text{selected}})$ formülüyle hesaplanır. Karar verici EDEN'ın en yüksek puanlı önerisini seçerse pişmanlık 0'dır. Daha düşük puanlı bir alternatife giderse aradaki puan farkı karar loguna pozitif bir pişmanlık sapması olarak yazılır."*
* **Kanıt Dosyası:** `backend/app/services/regret.py` (satır 4-15).

---

### 15. "EDEN bir yapay zekâ mıdır, makine öğrenmesi modeli mi kullanıyor?"
* **Cevabınız:** *"Hocam, EDEN bir derin öğrenme veya istatistiksel sınıflandırıcı değildir; deterministik bir **Yöneylem Araştırması ve Çok Kriterli Karar Verme (MCDM) Motorudur**. KDS literatüründe kurallı ve matematiksel modelleme esastır. Bu yüzden projede Accuracy veya Recall gibi ML metrikleri değil, Saaty Tutarlılık Oranı ($CR$) ve Pytest matematiksel testleri kullanılmıştır."*
* **Kanıt Dosyası:** `docs/sunum_hazirlik/04_TEKNIK_SONUC_VE_TESTLER.md`.

---

### 16. "EDEN'in ürettiği öneri metinleri (açıklanabilirlik) nasıl oluşturuluyor?"
* **Cevabınız:** *"`explainability.py` servisimiz üzerinden kural tabanlı üretilmektedir. Seçilen alternatifin kriter puanları ağırlıklarla kıyaslanır. Yüksek fayda sağlayan kriterler '+' avantaj, yüksek tehdit veya kaynak harcaması getiren kriterler '-' dezavantaj listesine eklenir ve Türkçe özet cümle oluşturulur."*
* **Kanıt Dosyası:** `backend/app/services/explainability.py` (satır 19-88).

---

### 17. "Model Güven Derecesi (Model Confidence) neye göre hesaplanıyor?"
* **Cevabınız:** *"Karar vericinin bilgi seviyesine (`information / 200`) ve toplanan kanıt sayısına (`evidence_count * 0.04`) bağlı sezgisel bir fonksiyondur. Taban değer $0.35$ olup toplanan bilgi ve delillerle en fazla $0.95$'e kadar yükselebilir."*
* **Kanıt Dosyası:** `backend/app/services/explainability.py` (satır 4-16).

---

### 18. "Dinamik Öneri İptali (Showcase 1) senaryoda nerede ve nasıl çalışır?"
* **Cevabınız:** *"Bölüm 6'da (`assembly_02`) gerçekleşir. Karakter `looped_safe_zone` kanıtını elde ettiğinde sığınağın bir mekânsal döngü olduğu anlaşılır. `decision_engine.py` bu delili algılar ve daha önce sığınağa sığınmayı öneren tavsiyesini anında iptal ederek ekrana kırmızı 'PREVIOUS RECOMMENDATION INVALIDATED' uyarısı düşürür."*
* **Kanıt Dosyası:** `backend/app/services/decision_engine.py` (satır 151-157).

---

### 19. "Karar koşulları ve kilitli kapılar nasıl yönetiliyor?"
* **Cevabınız:** *"`ConditionEvaluator` motorumuz JSON formatındaki koşulları (`conditions_json`) inceler. Örneğin bir seçeneğin açılması için oyuncunun envanterinde `access_card` bulunması veya `information >= 40` olması gerekir. Karşılanmıyorsa seçenek kilitli gösterilir ve kilit sebebi ekrana yazılır."*
* **Kanıt Dosyası:** `backend/app/services/condition_engine.py`.

---

### 20. "Karar seçiminin etkileri (Effects) oyuncuya nasıl yansıtılıyor?"
* **Cevabınız:** *"`EffectEngine` motorumuz seçilen kararın `effects_json` verisini işler. Can, stres, enerji, kaynak gibi parametreleri günceller, $0-100$ sınırlarında sıkıştırır (clamping). Eğer sağlık veya bölge kararlılığı sıfıra düşerse oturum durumunu `GAME_OVER` yapar."*
* **Kanıt Dosyası:** `backend/app/services/effect_engine.py` (satır 53-130).

---

### 21. "Veritabanında hangi tablolar var?"
* **Cevabınız:** *"SQLite üzerinde 13 ilişkisel tablo tasarladık: `game_sessions`, `scenes`, `choices`, `choice_criteria`, `criteria`, `characters`, `character_states`, `items`, `session_items`, `evidence`, `session_evidence`, `session_flags` ve `decision_logs`."*
* **Kanıt Dosyası:** `backend/app/models.py`.

---

### 22. "Veritabanında `DecisionLog` tablosu ne işe yarar?"
* **Cevabınız:** *"Alınan her kararın tam bir adli kaydını tutar: Sahne ID, seçilen karar, önerilen karar, yöntemin adı, seçilen skor, önerilen skor, pişmanlık değeri, karardan önceki durum ve karardan sonraki durum JSON olarak saklanır. Bu tablo What-If analizi ve Final Raporu için veri kaynağıdır."*
* **Kanıt Dosyası:** `backend/app/models.py` (satır 192-211).

---

### 23. "Projede kaç adet otomatik test bulunmaktadır?"
* **Cevabınız:** *"Backend dizinimizde 10 test modülü altında toplam **23 adet Pytest birim ve entegrasyon testi** bulunmaktadır ve tamamı başarıyla geçmektedir. AHP tutarlılığı, TOPSIS sıralaması, Hurwicz ve Bayes hesaplamaları bu testlerle matematiksel olarak doğrulanmıştır."*
* **Kanıt Dosyası:** `backend/tests/` ve `run_tests.bat`.

---

### 24. "Frontend ile Backend nasıl haberleşiyor?"
* **Cevabınız:** *"TypeScript ile yazılmış tip güvenli `api/client.ts` istemcisi üzerinden standart REST API ve JSON formatında haberleşirler. FastAPI uç noktalarımız CORS destekli olup `/api/sessions/` ve `/api/methodology/` rotaları üzerinden çalışır."*
* **Kanıt Dosyası:** `frontend/src/api/client.ts`.

---

### 25. "Kullanıcı öneriyi reddettiğinde oyun bitiyor mu?"
* **Cevabınız:** *"Hayır hocam, kesinlikle bitmez. Bu KDS'nin doğasına aykırı olurdu. Karar verici öneriyi reddederse kendi seçtiği alternatif uygulanır, aradaki fark Pişmanlık (Regret) puanı olarak kaydedilir ve simülasyon kullanıcının kararıyla devam eder."*
* **Kanıt Dosyası:** `backend/app/services/story_engine.py` (satır 216-234).

---

### 26. "Final Raporunda (Final Report) hangi KDS metrikleri sunuluyor?"
* **Cevabınız:** *"KDS Uyum Oranı (önerilere uyma yüzdesi), Ortalama Pişmanlık Puanı, en yüksek pişmanlık yaratan karar analizi, kullanılan KDS yöntemlerinin frekans dağılımı (kaç sahnede TOPSIS, kaç sahnede Hurwicz vb.) ve nihai Bayes tehdit olasılıkları raporlanmaktadır."*
* **Kanıt Dosyası:** `backend/app/routers/sessions.py` (satır 178-267), `frontend/src/components/FinalReport.tsx`.

---

### 27. "Metodoloji sayfasında hoca kendi AHP matrisini girip test edebilir mi?"
* **Cevabınız:** *"Evet hocam, Metodoloji sayfamızda canlı bir 6x6 matris editörü bulunmaktadır. Hoca dilediği ikili karşılaştırma değerlerini girip 'Matrisi Yeniden Hesapla' butonuna bastığında sistem Saaty özvektörünü ve $CR$ değerini anlık olarak hesaplar; $CR > 0.10$ ise kırmızı tutarsızlık uyarısı verir."*
* **Kanıt Dosyası:** `frontend/src/pages/MethodologyPage.tsx` (satır 78-147).

---

### 28. "Neden harici bir LLM (ChatGPT / Gemini API) kullanmadınız?"
* **Cevabınız:** *"Çünkü LLM'ler olasılıksal (stokastik) metin üretirler, matematiksel kararlarda halüsinasyon görebilirler ve kararları açıklanamaz bir kara kutudur. Bizim amacımız ise Karar Destek Sistemleri dersinin formüllerini (AHP, TOPSIS, Hurwicz, Bayes) %100 deterministik, şeffaf ve denetlenebilir olarak kodlamaktı."*

---

### 29. "Projenin akademik sınırlılığı nedir?"
* **Cevabınız:** *"Alternatiflerin kriter puanları afet simülasyonu eğitimi amacıyla sentetik olarak modellenmiştir. Model, karar anında sahip olduğu bilgi kümesiyle sınırlıdır; eksik bilgi ortamında rasyonel görünen bir seçenek ileride olumsuz sonuç doğurabilir ki bu durum gerçek hayat kriz KDS'lerinin doğal bir kısıtıdır."*
* **Kanıt Dosyası:** `docs/DSS_METHODS.md`.

---

### 30. "Bu projeyi tek bir cümleyle özetlemeniz gerekirse ne derdiniz?"
* **Cevabınız:** *"EXIT_0, kriz ve afet şartlarında karar vericinin yerine geçmeyen, ancak AHP, TOPSIS, Hurwicz ve Bayes yöntemleriyle çok kriterli, rasyonel ve açıklanabilir karar desteği sağlayan tam teşekküllü bir yazılım sistemidir."*
