# EXIT_0 — Karar Destek Sistemi (KDS) Mimari Dokümantasyonu

Bu doküman, **EXIT_0** simülasyon sisteminin klasik Karar Destek Sistemleri (KDS / DSS) mimarisine nasıl eşlendiğini açıklamaktadır.

---

## 1. Kavramsal KDS Bileşenleri

Bir Karar Destek Sistemi klasik literatürde dört ana yönetim modülü ve karar vericiden oluşur:

```mermaid
graph TD
    DM[Karar Verici / İnsan Katılımcı: Subject 07] --> DLG[Diyalog ve Kullanıcı Arayüzü Modülü<br/>React + TypeScript + Vite + CRT UI]
    
    DLG <--> KMM[Yöntem ve Bilgi Yönetim Modülü<br/>DecisionEngine + Condition/Effect Engine + Explainability]
    
    KMM <--> MMM[Model Yönetim Modülü<br/>AHP + TOPSIS + Hurwicz + Beklenen Değer + Bayes + What-if + Sensitivity]
    
    KMM <--> DMM[Veri Yönetim Modülü<br/>SQLite + SQLAlchemy ORM + Session States + DecisionLog]
```

### A. Karar Verici (Decision Maker)
- **Kimlik:** Oyuncu / İnsan katılımcı (`Subject 07`).
- **Rol:** Nihai kararı veren öznedir. Sistem önerilerini inceleyebilir, benimseyebilir veya reddedebilir. Karar verme yetkisi asla yapay zekaya devredilmez (*"The system supports, does not replace"*).

### B. Diyalog ve Kullanıcı Arayüzü Modülü (Dialogue Management)
- **Bileşenler:** `SceneView`, `HUD`, `EdenPanel`, `EvidencePanel`, `InventoryPanel`, `DecisionHistory`, `WhatIfPanel`, `SensitivityPanel`.
- **İşlev:** Karar vericinin mevcut durumu (sağlık, stres, enerji, kaynaklar, zaman) ve seçenekleri algılamasını, EDEN analiz panelini açarak tavsiyeleri incelemesini ve etkileşimli ne-olur (what-if) veya duyarlılık simülasyonları çalıştırmasını sağlar.

### C. Model Yönetim Modülü (Model Management Module)
- **AHP Modülü (`ahp.py`):** Kriterlerin ikili karşılaştırma matrisi üzerinden özvektör yöntemiyle ağırlıklandırılması ve tutarlılık oranının (CR < 0.10) doğrulanması.
- **TOPSIS Modülü (`topsis.py`):** Alternatiflerin vektör normalizasyonu, ideal en iyi (A+) ve en kötü (A-) çözümlere Öklid uzaklıkları ve göreli yakınlık katsayısı ($C_i$) hesabı.
- **Belirsizlik Modülü (`hurwicz.py`):** Doğal durum olasılıklarının bilinemediği durumlarda Hurwicz optimizm katsayısı ($\alpha$) ile değerlendirme.
- **Risk Modülü (`expected_value.py`):** Senaryo durum olasılıkları altında beklenen matematiksel faydanın ($EV$) hesabı.
- **Bayes İnanış Güncelleme (`bayes.py`):** Yeni anomalik kanıtlar keşfedildikçe 5 temel tehdit hipotezinin sonsal olasılıklarının güncellenmesi.
- **What-if Projeksiyonu (`what_if.py`):** Aktif oturumu mutasyona uğratmadan geçmiş kararların karşı-olgusal alternatiflerini simüle etme.
- **Duyarlılık Analizi (`sensitivity.py`):** Kriter ağırlıklarındaki kaymaların TOPSIS sıralamasına etkisini canlı olarak hesaplama.
- **Pişmanlık Analizi (`regret.py`):** Seçilen alternatif ile optimal model kararı arasındaki puan farkını loglama.

### D. Veri Yönetim Modülü (Data Management Module)
- **Veritabanı:** İlişkisel SQLite veritabanı (`exit0.db`).
- **Tablolar:** `game_sessions`, `scenes`, `choices`, `choice_criteria`, `criteria`, `characters`, `character_states`, `items`, `session_items`, `evidence`, `session_evidence`, `decision_logs`, `session_flags`.
- **İşlev:** Karar oturumu durumunun, envanterin, toplanan delillerin ve geriye dönük karar kayıtlarının atomik olarak saklanması.

### E. Yöntem ve Bilgi Yönetim Modülü (Knowledge Management)
- **Bileşenler:** `DecisionEngine`, `ConditionEvaluator`, `EffectEngine`, `Explainability`.
- **İşlev:** Hangi sahnede hangi yöntemin devreye gireceğini yönetir, koşullara göre kilitli seçenekleri belirler, kararların getiri ve sonuçlarını uygular, önerileri insan tarafından anlaşılabilir gerekçelerle açıklar.
