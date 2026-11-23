# EXIT_0 — Senaryo Haritası ve Karar Ağacı (Decision Tree)

Bu dokümanda simülasyonun tüm bölümleri, karar sahneleri, dallanma ve birleşme (convergence) noktaları ile olası sonlar haritalandırılmıştır.

```mermaid
graph TD
    subgraph Chapter 0: Giriş
        O0[orientation_00: Oryantasyon Salonu]
    end

    subgraph Chapter 1: The Yellow Hall
        S1[school_01: Sarı Koridor Kararı - TOPSIS]
        S2[school_bell_02: Okul Zili ve Lara Sureti - HURWICZ]
        S3[school_stairs_03: İmkânsız Merdivenler]
    end

    subgraph Chapter 2: Triage Floor
        T1[triage_01: Tiriyaj Katı ve Boş Yataklar - TOPSIS]
        T2[triage_cctv_02: Hasta 15 ve CCTV - BAYES UPDATE]
        T3[triage_injury_03: Aras'ın Bacağı Tıbbi Karar - TOPSIS]
        T4[triage_exit_04: Şehir Sınırına Geçiş]
    end

    subgraph Chapter 3: Static City
        C1[city_01: Statik Şehir ve Rota Seçimi - EXPECTED VALUE]
        C2[city_crossing_02: Kaldırım Çökmesi Kurtarma]
    end

    subgraph Chapter 4: Station 0
        ST1[station_01: İstasyon 0 Kararı - TOPSIS]
        ST2[station_terminal_02: EXIT_0 Not Physical Kanıtı]
        ST3[station_rush_03: Peron Çöküşü Kaçış]
    end

    subgraph Chapter 5: Shopping Centre
        M1[mall_01: Çelişkili Anonslar - TOPSIS]
        M2[mall_mannequin_02: Mankenler Olayı - HURWICZ]
        M3[mall_resource_03: Kaynak Dağıtımı Kararı - TOPSIS]
    end

    subgraph Chapter 6: False Assembly Area
        A1[assembly_01: Güvenli Toplanma Alanı 04]
        A2[assembly_02: SHOWCASE 1: looped_safe_zone & Öneri İptali]
        A3[maintenance_01: Döngüden Kaçış]
    end

    subgraph Chapter 7: Maintenance Corridors
        MN1[maintenance_01: Duvarlardaki Sesler - TOPSIS]
        MN2[maintenance_residual_02: Artık Sinyal ve Protokol Anlama]
    end

    subgraph Chapter 8: Archive of Routes
        AR1[archive_01: Rotalar Arşivi - SHOWCASE 2: WHAT-IF]
        AR2[archive_protocol_02: PROTOKOL SIFIR Kanıtı Keşfi]
        AR3[archive_regret_03: Pişmanlık ve Zaman Çizgisi Kararı]
    end

    subgraph Chapter 9: Control Room 0
        CR1[control_01: AEGIS Ana Çekirdeği]
        CR2[control_final_dss_02: SHOWCASE 3: FINAL TOPSIS Canlı Ağırlıklandırma]
    end

    subgraph Endings: Nihai Sonlar
        E1[ending_priority: Öncelikli Tahliye]
        E2[ending_safe_forever: Sonsuza Dek Güvenli]
        E3[ending_merge: Bilinç Birleştirme]
        E4[ending_purge: Sistem Tasfiyesi]
        E5[ending_true: GERÇEK SON - PROTOKOL SIFIR // EXIT_0]
        E_GO[game_over_00: Simülasyon Çöküşü]
    end

    %% Flow connections
    O0 --> S1
    S1 --> S2
    S2 --> S3
    S3 --> T1

    T1 -->|Güvenlik Odası| T2
    T1 -->|Eczane / Asansör / Dinlenme| T3
    T2 --> T3
    T3 --> T4
    T4 --> C1

    C1 --> C2
    C2 --> ST1

    ST1 -->|Kontrol Odası| ST2
    ST1 -->|Tünel / Raylar| M1
    ST1 -->|Bekle| ST3
    ST2 --> M1
    ST3 --> M1

    M1 -->|Güvenlik Teyidi| M2
    M1 -->|Tahliye / Koridor| M3
    M2 --> M3
    M3 --> A1

    A1 --> A2
    A2 --> MN1
    MN1 --> MN2
    MN2 --> AR1

    AR1 --> AR2
    AR1 --> AR3
    AR2 --> AR3
    AR3 --> CR1

    CR1 --> CR2

    CR2 -->|Ağırlık: Kimlik Kesinliği & Sistem Kararlılığı| E1
    CR2 -->|Ağırlık: Grubu Koruma & Düşük Risk| E2
    CR2 -->|Ağırlık: Hayatta Kalma & Çoklu Hat| E3
    CR2 -->|Ağırlık: Kanonik Tasfiye| E4
    CR2 -->|Protokol Sıfır + Bilgi >= 65| E5

    S1 -.->|Sağlık <= 0 VEYA Stabilite <= 0| E_GO
    C1 -.->|Sağlık <= 0 VEYA Stabilite <= 0| E_GO
    A2 -.->|Sağlık <= 0 VEYA Stabilite <= 0| E_GO
```
