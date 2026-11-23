# EXIT_0 — Hızlı Çalıştırma Kılavuzu

Bu kılavuz, projeyi bilgisayarınızda **1 dakika içinde** sorunsuz çalıştırmanız için hazırlanmıştır.

---

## ⚡ YÖNTEM 1: Çift Tıklamayla Çalıştırma (En Kolay)

Proje ana dizininde bulunan `.bat` dosyaları ile tek tıkla sistemi başlatabilirsiniz:

1. **Backend'i Başlatın:**  
   `run_backend.bat` dosyasına çift tıklayın.  
   *(Siyah bir pencere açılacak ve `Uvicorn running on http://localhost:8000` yazacaktır. Bu pencereyi kapatmayın).*

2. **Frontend'i Başlatın:**  
   `run_frontend.bat` dosyasına çift tıklayın.  
   *(Yeni bir pencere açılacak ve `Local: http://localhost:5173/` yazacaktır).*

3. **Tarayıcınızı Açın:**  
   Tarayıcınızda [http://localhost:5173](http://localhost:5173) adresine gidin. Simülasyon ekranı karşınıza gelecektir!

4. *(İsteğe Bağlı)* **Testleri Çalıştırma:**  
   `run_tests.bat` dosyasına çift tıklayarak 30 adet KDS matematiksel birim testinin çalıştığını ve geçtiğini görebilirsiniz.

---

## 💻 YÖNTEM 2: Terminal / Komut Satırı ile Çalıştırma

Eğer terminalden manuel çalıştırmak isterseniz:

### 1. Terminal (Backend)
```powershell
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```
* Backend API adresi: `http://localhost:8000`
* Swagger API Belgeleri: `http://localhost:8000/docs`

### 2. Terminal (Frontend)
```powershell
cd frontend
npm install
npm run dev
```
* Tarayıcı adresi: `http://localhost:5173`

---

## 🔄 Veritabanını Sıfırlama (İlk Güne Döndürme)

Tüm kayıtlı oturumları ve kararları sıfırlayıp projeyi tertemiz ilk haline getirmek isterseniz:

```powershell
cd backend
python seed_database.py
```
*(Bu komut `exit0.db` SQLite veritabanını yeniden oluşturur ve senaryo JSON verilerini içeri aktarır).*

---

## 🧭 Hızlı Demo / Sunum Kısayolları

Sunum sırasında oyunun ortasındaki kritik KDS sahnelerine anında atlamak için ana ekrandaki kısayolları kullanabilirsiniz:
* **Sahte Sığınak (Bölüm 6):** Bayes güncellemesi ve Dinamik Öneri İptali gösterimi.
* **Arşiv What-If (Bölüm 7):** Karşı-olgusal geçmiş simülasyonu.
* **Kontrol Odası 0 (Bölüm 9):** Canlı TOPSIS duyarlılık kaydırıcıları.
