# EXIT_0

Yedi katılımcının bir afet tatbikatından tahliyesini yönettiğin, Karar Destek Sistemleri dersi için hazırlanmış bir simülasyon. EDEN mevcut seçenekleri sıralar. Ekipman, kanıtlar ve ekibin durumu ileride açılacak kararları etkiler.

## Windows’ta başlatma

İlk kurulum için Python 3.11 veya üstü ve Vite 8 ile uyumlu Node.js (22.12+ veya daha yeni bir LTS sürümü) gerekir. Proje klasöründe PowerShell açıp bağımlılıkları yükle.

```powershell
python -m pip install -r backend/requirements.txt
npm.cmd --prefix frontend ci
```

1. [Backend’i başlat](run_backend.bat). Sunucu 8000 numaralı portu kullanır. İlk açılışta SQLite tabloları ve senaryo kayıtları hazırlanır.
2. [Arayüzü başlat](run_frontend.bat). İki pencere de açık kalsın. Vite penceresindeki yerel adresi tarayıcıda aç. Varsayılan adres [localhost:5173](http://localhost:5173).
3. Baştan oynamak için adını ve belirsizlik tutumunu seçip **Simülasyona Başla** düğmesine bas. Aynı tarayıcıda son oturuma dönmek için **Kayıtlı Oturumu Sürdür** düğmesini kullan.

## Belgeler

| İhtiyacın | Belge |
| --- | --- |
| Tüm hikâyeyi, seçimlerin sonuçlarını ve veritabanının işleyişini okumak | [Hikâye ve veritabanı](docs/HIKAYE_VE_VERITABANI.md) · Sonları açıklar. |
| Derste karar yöntemlerini örneklerle anlatmak | [Sunum ve kod anlatım rehberi](docs/HOCAYA_ANLATIM_REHBERI.md) |
| Bir sahnenin hangi dallara bağlandığını görmek | [Senaryo haritası](docs/SCENARIO_MAP.md) |
| Tablolar arasındaki ilişkileri görmek | [Veritabanı şeması](docs/DATABASE_ERD.md) |

## Kodun yerleşimi

| Konum | İçerik |
| --- | --- |
| `backend/app/seed/` | Sahneler, seçenekler, karakterler, eşyalar ve kanıtlar |
| `backend/app/models.py` | SQLite tablo ve ilişkilerinin tanımları |
| `backend/app/services/` | Seçim koşulları, durum değişimleri ve karar yöntemleri |
| `backend/app/routers/` | Oturum, sahne, karar ve analiz API uçları |
| `frontend/src/pages/` ve `frontend/src/components/` | Oyun akışı, ekip paneli, EDEN ve sonuç raporu |
| `backend/tests/` | Matematiksel yöntem, oyun mantığı ve baştan sona rota testleri |

## Doğrulama

Windows’ta [testleri çalıştır](run_tests.bat). Terminalden aynı testleri ve arayüzün üretim derlemesini çalıştırmak için proje klasöründe aşağıdaki komutları kullan.

```powershell
Push-Location backend
python -m pytest -q
Pop-Location
npm.cmd --prefix frontend run build
```

Oyun kayıtları `backend/exit0.db` içinde tutulur. Testler geçici bir SQLite veritabanı kullanır.
