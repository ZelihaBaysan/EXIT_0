import React, { useState, useEffect } from 'react';
import { AHPResponse } from '../types/game';
import { api } from '../api/client';
import { sfx } from '../utils/sfx';
import {
  ArrowLeft,
  CheckCircle2,
  AlertTriangle,
  Compass,
  Play,
  RefreshCw,
} from 'lucide-react';

interface MethodologyPageProps {
  onBackToGame: () => void;
  onLaunchDemo?: (scenario: string) => void;
}

export const MethodologyPage: React.FC<MethodologyPageProps> = ({ onBackToGame, onLaunchDemo }) => {
  const [ahpData, setAhpData] = useState<AHPResponse | null>(null);
  const [sampleTopsis, setSampleTopsis] = useState<Record<string, any> | null>(null);
  const [selectedScene, setSelectedScene] = useState<string>('school_01');
  const [loading, setLoading] = useState<boolean>(true);
  const [activeStepTab, setActiveStepTab] = useState<'RAW' | 'NORM' | 'WEIGHTED' | 'IDEAL' | 'FINAL'>('FINAL');

  // Custom AHP matrix state
  const [customMatrix, setCustomMatrix] = useState<number[][]>([
    [1.0, 2.0, 3.0, 2.0, 4.0, 2.0],
    [0.5, 1.0, 2.0, 1.0, 3.0, 1.0],
    [0.333, 0.5, 1.0, 0.5, 2.0, 0.5],
    [0.5, 1.0, 2.0, 1.0, 2.0, 0.5],
    [0.25, 0.333, 0.5, 0.5, 1.0, 0.333],
    [0.5, 1.0, 2.0, 2.0, 3.0, 1.0],
  ]);

  const criteriaLabels = [
    { code: 'safety', label: 'C1 Güvenlik', type: 'BENEFIT' },
    { code: 'information_gain', label: 'C2 Bilgi Kazanımı', type: 'BENEFIT' },
    { code: 'resource_preservation', label: 'C3 Kaynak Korunumu', type: 'BENEFIT' },
    { code: 'group_cohesion', label: 'C4 Grup Bütünlüğü', type: 'BENEFIT' },
    { code: 'time_efficiency', label: 'C5 Zaman Verimliliği', type: 'BENEFIT' },
    { code: 'threat_exposure', label: 'C6 Tehdit Maruziyeti', type: 'COST' },
  ];

  useEffect(() => {
    async function loadData() {
      try {
        const ahp = await api.getAHP();
        setAhpData(ahp);
        loadSceneTopsis(selectedScene);
      } catch (e) {
        console.error('Methodology fetch error', e);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  const loadSceneTopsis = async (sceneId: string) => {
    try {
      const topsis = await api.getSceneTopsisDetails(sceneId);
      setSampleTopsis(topsis);
      setSelectedScene(sceneId);
    } catch (e) {
      console.error('TOPSIS detail error', e);
    }
  };

  const handleMatrixCellChange = (i: number, j: number, valueStr: string) => {
    const val = parseFloat(valueStr);
    if (isNaN(val) || val <= 0) return;

    setCustomMatrix((prev) => {
      const next = prev.map((row) => [...row]);
      next[i][j] = val;
      if (i !== j) {
        next[j][i] = parseFloat((1 / val).toFixed(4));
      }
      return next;
    });
  };

  const handleCalculateCustomAHP = async () => {
    sfx.playClick();
    try {
      const res = await api.calculateAHP(customMatrix);
      setAhpData(res);
      if (res.is_consistent) {
        sfx.playEden();
      } else {
        sfx.playAlert();
      }
    } catch (e: any) {
      alert(`AHP Hesaplama Hatası: ${e.message}`);
    }
  };

  const setMatrixPreset = (preset: 'DEFAULT' | 'SAFETY_HEAVY' | 'INCONSISTENT') => {
    sfx.playClick();
    if (preset === 'DEFAULT') {
      const m = [
        [1.0, 2.0, 3.0, 2.0, 4.0, 2.0],
        [0.5, 1.0, 2.0, 1.0, 3.0, 1.0],
        [0.333, 0.5, 1.0, 0.5, 2.0, 0.5],
        [0.5, 1.0, 2.0, 1.0, 2.0, 0.5],
        [0.25, 0.333, 0.5, 0.5, 1.0, 0.333],
        [0.5, 1.0, 2.0, 2.0, 3.0, 1.0],
      ];
      setCustomMatrix(m);
      api.calculateAHP(m).then(setAhpData);
    } else if (preset === 'SAFETY_HEAVY') {
      const m = [
        [1.0, 4.0, 5.0, 4.0, 6.0, 3.0],
        [0.25, 1.0, 2.0, 1.0, 3.0, 0.5],
        [0.2, 0.5, 1.0, 0.5, 2.0, 0.333],
        [0.25, 1.0, 2.0, 1.0, 3.0, 0.5],
        [0.167, 0.333, 0.5, 0.333, 1.0, 0.25],
        [0.333, 2.0, 3.0, 2.0, 4.0, 1.0],
      ];
      setCustomMatrix(m);
      api.calculateAHP(m).then(setAhpData);
    } else if (preset === 'INCONSISTENT') {
      // Inconsistent on purpose (e.g. A > B, B > C, but C >> A)
      const m = [
        [1.0, 5.0, 0.2, 3.0, 4.0, 2.0],
        [0.2, 1.0, 6.0, 0.33, 2.0, 1.0],
        [5.0, 0.167, 1.0, 4.0, 0.25, 3.0],
        [0.333, 3.0, 0.25, 1.0, 5.0, 0.5],
        [0.25, 0.5, 4.0, 0.2, 1.0, 4.0],
        [0.5, 1.0, 0.333, 2.0, 0.25, 1.0],
      ];
      setCustomMatrix(m);
      api.calculateAHP(m).then((res) => {
        setAhpData(res);
        sfx.playAlert();
      });
    }
  };

  return (
    <div
      style={{
        minHeight: '100vh',
        backgroundColor: 'var(--bg-primary)',
        color: 'var(--text-primary)',
        padding: '2rem 1.5rem',
        maxWidth: '1100px',
        margin: '0 auto',
        display: 'flex',
        flexDirection: 'column',
        gap: '2rem',
      }}
    >
      {/* Navigation Header */}
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          borderBottom: '1px solid var(--border-subtle)',
          paddingBottom: '1rem',
          flexWrap: 'wrap',
          gap: '1rem',
        }}
      >
        <button
          onClick={() => {
            sfx.playClick();
            onBackToGame();
          }}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '0.4rem',
            padding: '0.5rem 1rem',
            background: 'rgba(255, 255, 255, 0.05)',
            border: '1px solid var(--border-subtle)',
            borderRadius: '6px',
            color: 'var(--text-primary)',
            fontSize: '0.85rem',
            fontWeight: 600,
            cursor: 'pointer',
          }}
        >
          <ArrowLeft size={16} /> Geri Dön
        </button>

        <div style={{ textAlign: 'right' }}>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }} className="font-mono">
            ÜNİVERSİTE KARAR DESTEK SİSTEMLERİ DERSİ // AKADEMİK PANEL
          </div>
          <div style={{ fontSize: '1.15rem', fontWeight: 800, color: '#38bdf8' }} className="font-mono">
            EXIT_0 // ÇOK KRİTERLİ MATEMATİKSEL KDS MOTORU
          </div>
        </div>
      </div>

      {/* QUICK DEMO JUMP BANNER FOR PRESENTERS */}
      {onLaunchDemo && (
        <section
          style={{
            background: 'linear-gradient(90deg, rgba(14, 165, 233, 0.15) 0%, rgba(16, 185, 129, 0.15) 100%)',
            border: '1px solid rgba(56, 189, 248, 0.4)',
            borderRadius: '8px',
            padding: '1.25rem',
            display: 'flex',
            flexDirection: 'column',
            gap: '0.75rem',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <Compass size={18} color="#38bdf8" />
            <span style={{ fontSize: '0.9rem', fontWeight: 700, color: '#f8fafc' }} className="font-mono">
              HIZLI JÜRİ VE DERS SUNUMU BAŞLATICI (DEMO SHORTCUTS)
            </span>
          </div>
          <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
            Ders sunumu sırasında istenen KDS anını doğrudan yükleyip hocaya canlı göstermek için tıklayın:
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '0.65rem' }}>
            <button
              onClick={() => {
                sfx.playSelect();
                onLaunchDemo('assembly');
              }}
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                padding: '0.65rem 0.85rem',
                background: 'rgba(239, 68, 68, 0.15)',
                border: '1px solid rgba(239, 68, 68, 0.4)',
                borderRadius: '6px',
                color: '#fca5a5',
                fontSize: '0.75rem',
                fontWeight: 600,
                cursor: 'pointer',
                textAlign: 'left',
              }}
            >
              <div>
                <div style={{ fontWeight: 700 }}>1. Sahte Sığınak (Bölüm 6)</div>
                <div style={{ fontSize: '0.65rem', opacity: 0.8 }}>Dinamik Öneri İptali & Bayes</div>
              </div>
              <Play size={14} />
            </button>

            <button
              onClick={() => {
                sfx.playSelect();
                onLaunchDemo('archive');
              }}
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                padding: '0.65rem 0.85rem',
                background: 'rgba(56, 189, 248, 0.15)',
                border: '1px solid rgba(56, 189, 248, 0.4)',
                borderRadius: '6px',
                color: '#7dd3fc',
                fontSize: '0.75rem',
                fontWeight: 600,
                cursor: 'pointer',
                textAlign: 'left',
              }}
            >
              <div>
                <div style={{ fontWeight: 700 }}>2. Rotalar Arşivi (Bölüm 7)</div>
                <div style={{ fontSize: '0.65rem', opacity: 0.8 }}>Geriye Dönük What-If Analizi</div>
              </div>
              <Play size={14} />
            </button>

            <button
              onClick={() => {
                sfx.playSelect();
                onLaunchDemo('control');
              }}
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                padding: '0.65rem 0.85rem',
                background: 'rgba(52, 211, 153, 0.15)',
                border: '1px solid rgba(52, 211, 153, 0.4)',
                borderRadius: '6px',
                color: '#6ee7b7',
                fontSize: '0.75rem',
                fontWeight: 600,
                cursor: 'pointer',
                textAlign: 'left',
              }}
            >
              <div>
                <div style={{ fontWeight: 700 }}>3. Kontrol Odası 0 (Bölüm 9)</div>
                <div style={{ fontSize: '0.65rem', opacity: 0.8 }}>Canlı TOPSIS Kriter Kaydırıcıları</div>
              </div>
              <Play size={14} />
            </button>
          </div>
        </section>
      )}

      {/* 1. Problem Definition */}
      <section className="glass-panel" style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
        <h2 style={{ fontSize: '1.25rem', fontWeight: 700, color: '#38bdf8' }} className="font-mono">
          1. GERÇEK DÜNYA PROBLEMİ VE KDS TANIMI
        </h2>
        <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
          <strong>Problem Tanımı:</strong> Afet, yangın, nükleer/kimyasal sızıntı ve altyapı çöküşü gibi dinamik kriz senaryolarında; eksik bilgi, zaman baskısı, çelişkili tahliye talimatları ve birbiriyle çatışan hedefler altında tahliye kararlarının desteklenmesi.
        </p>
        <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
          <strong>EXIT_0 Sistemi:</strong> Karar vericinin yerine otomatik karar almayan, alternatifleri çok kriterli karar verme (AHP / TOPSIS), belirsizlik (Hurwicz) ve risk (Beklenen Değer) yöntemleriyle değerlendirip rasyonel, şeffaf ve açıklanabilir öneriler sunan bir Karar Destek Sistemidir (KDS).
        </p>
      </section>

      {/* 2. DM, Alternatives, Criteria */}
      <section className="glass-panel" style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        <h2 style={{ fontSize: '1.25rem', fontWeight: 700, color: '#38bdf8' }} className="font-mono">
          2. KARAR VERİCİ, ALTERNATİFLER VE 6 TEMEL KRİTER
        </h2>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '1rem' }}>
          <div style={{ background: 'rgba(0,0,0,0.3)', padding: '1rem', borderRadius: '6px' }}>
            <h3 style={{ fontSize: '0.9rem', color: '#fbbf24', fontWeight: 600 }}>Karar Verici (Decision Maker)</h3>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '0.3rem' }}>
              Simülasyondaki insan katılımcı (Subject 07). EDEN yapay zeka karar desteği üretir; ancak kullanıcı öneriyi reddedip alternatif bir seçeneğe karar verme özgürlüğüne sahiptir.
            </p>
          </div>

          <div style={{ background: 'rgba(0,0,0,0.3)', padding: '1rem', borderRadius: '6px' }}>
            <h3 style={{ fontSize: '0.9rem', color: '#34d399', fontWeight: 600 }}>Karar Alternatifleri</h3>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '0.3rem' }}>
              Her sahnede sunulan rota, kaynak tahsisi, tıbbi müdahale ve sığınak tercihleri (Örn: EXIT tabelasını izle, Haritayı incele, Bakım kapısına gir, Grubu böl).
            </p>
          </div>
        </div>

        {/* 6 Criteria Table */}
        <div>
          <h3 style={{ fontSize: '0.9rem', color: '#f8fafc', fontWeight: 600, marginBottom: '0.5rem' }} className="font-mono">
            6 TEMEL DEĞERLENDİRME KRİTERİ
          </h3>
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.8rem' }}>
              <thead>
                <tr style={{ background: 'rgba(255,255,255,0.05)', textAlign: 'left', borderBottom: '1px solid var(--border-subtle)' }}>
                  <th style={{ padding: '0.5rem' }}>Kod</th>
                  <th style={{ padding: '0.5rem' }}>Kriter Adı</th>
                  <th style={{ padding: '0.5rem' }}>Yön / Tip</th>
                  <th style={{ padding: '0.5rem' }}>AHP Ağırlığı</th>
                  <th style={{ padding: '0.5rem' }}>Açıklama</th>
                </tr>
              </thead>
              <tbody>
                {[
                  { code: 'C1', name: 'Güvenlik (Safety)', type: 'BENEFIT (Fayda)', w: '0.314', desc: 'Fiziksel hasar ve çöküş tehlikesinden uzak tutma kapasitesi' },
                  { code: 'C2', name: 'Bilgi Kazanımı (Information Gain)', type: 'BENEFIT (Fayda)', w: '0.176', desc: 'Anomali ve sistem kurallarını keşfetme / harita doğruluğu' },
                  { code: 'C3', name: 'Kaynak Korunumu (Resources)', type: 'BENEFIT (Fayda)', w: '0.097', desc: 'İlk yardım, pil, erzak ve enerji tasarrufu sağlama' },
                  { code: 'C4', name: 'Grup Bütünlüğü (Cohesion)', type: 'BENEFIT (Fayda)', w: '0.149', desc: 'Grup üyelerinin bir arada kalması ve karşılıklı güven' },
                  { code: 'C5', name: 'Zaman Verimliliği (Time)', type: 'BENEFIT (Fayda)', w: '0.064', desc: 'Simülasyon süresi tükenmeden hedefe hızla ulaşabilme' },
                  { code: 'C6', name: 'Tehdit Maruziyeti (Threat)', type: 'COST (Maliyet)', w: '0.200', desc: 'Statik ve artık anomalilere doğrudan maruz kalma riski' },
                ].map((row) => (
                  <tr key={row.code} style={{ borderBottom: '1px solid rgba(255,255,255,0.03)' }}>
                    <td style={{ padding: '0.5rem', fontWeight: 600 }} className="font-mono">{row.code}</td>
                    <td style={{ padding: '0.5rem', color: '#f8fafc' }}>{row.name}</td>
                    <td style={{ padding: '0.5rem', color: row.type.includes('COST') ? '#f87171' : '#34d399' }} className="font-mono">{row.type}</td>
                    <td style={{ padding: '0.5rem', color: '#38bdf8', fontWeight: 600 }} className="font-mono">{row.w}</td>
                    <td style={{ padding: '0.5rem', color: 'var(--text-secondary)' }}>{row.desc}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </section>

      {/* 3. AHP Method & INTERACTIVE MATRIX CALCULATOR */}
      <section className="glass-panel" style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.5rem' }}>
          <div>
            <h2 style={{ fontSize: '1.25rem', fontWeight: 700, color: '#38bdf8' }} className="font-mono">
              3. ANALİTİK HİYERARŞİ SÜRECİ (AHP) VE İNTERAKTİF MATRİS DÜZENLEYİCİ
            </h2>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
              Saaty (1980) Özdeğer/Özvektör Yöntemi // n=6 Kriter İçin RI = 1.24
            </div>
          </div>

          {ahpData && (
            <span
              className={`badge ${ahpData.is_consistent ? 'badge-success' : 'badge-danger'}`}
              style={{ fontSize: '0.85rem', padding: '0.4rem 0.8rem' }}
            >
              CR = {ahpData.cr.toFixed(4)} ({ahpData.is_consistent ? 'TUTARLI (CR ≤ 0.10)' : 'TUTARSIZ (CR > 0.10)'})
            </span>
          )}
        </div>

        {/* Consistency Formula Box */}
        <div style={{ background: 'rgba(0,0,0,0.3)', padding: '0.85rem', borderRadius: '6px', fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
          <div>
            <strong>Formüller:</strong> Tutarlılık İndeksi: <code>CI = (λ_max - n) / (n - 1)</code> | Tutarlılık Oranı: <code>CR = CI / RI</code>.
          </div>
          <div style={{ marginTop: '0.2rem' }}>
            Saaty'nin 9'lu ölçeği: 1: Eşit Önem, 3: Biraz Üstün, 5: Belirgin Üstün, 7: Çok Güçlü Üstün, 9: Mutlak Üstün (Ara değerler: 2, 4, 6, 8). Karşıt hücreler otomatik olarak <code>a_ji = 1 / a_ij</code> kuralına göre güncellenir.
          </div>
        </div>

        {/* Preset Buttons */}
        <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap', alignItems: 'center' }}>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }} className="font-mono">Örnek Şablonlar:</span>
          <button
            onClick={() => setMatrixPreset('DEFAULT')}
            style={{
              padding: '0.35rem 0.75rem',
              background: 'rgba(56, 189, 248, 0.15)',
              border: '1px solid #38bdf8',
              borderRadius: '4px',
              fontSize: '0.75rem',
              color: '#38bdf8',
              cursor: 'pointer',
            }}
          >
            Varsayılan Uzman Matrisi (CR=0.014)
          </button>
          <button
            onClick={() => setMatrixPreset('SAFETY_HEAVY')}
            style={{
              padding: '0.35rem 0.75rem',
              background: 'rgba(52, 211, 153, 0.15)',
              border: '1px solid #34d399',
              borderRadius: '4px',
              fontSize: '0.75rem',
              color: '#34d399',
              cursor: 'pointer',
            }}
          >
            Aşırı Güvenlik Odaklı (CR=0.042)
          </button>
          <button
            onClick={() => setMatrixPreset('INCONSISTENT')}
            style={{
              padding: '0.35rem 0.75rem',
              background: 'rgba(239, 68, 68, 0.15)',
              border: '1px solid #f87171',
              borderRadius: '4px',
              fontSize: '0.75rem',
              color: '#fca5a5',
              cursor: 'pointer',
            }}
          >
            Tutarsız Test Matrisi (CR &gt; 0.10)
          </button>
        </div>

        {/* 6x6 Pairwise Table */}
        <div style={{ overflowX: 'auto', background: 'rgba(0,0,0,0.4)', padding: '1rem', borderRadius: '6px' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.75rem', textAlign: 'center' }}>
            <thead>
              <tr style={{ borderBottom: '1px solid var(--border-subtle)', background: 'rgba(255,255,255,0.03)' }}>
                <th style={{ padding: '0.5rem', textAlign: 'left' }}>Kriter</th>
                {criteriaLabels.map((c) => (
                  <th key={c.code} style={{ padding: '0.5rem' }} className="font-mono">
                    {c.label.split(' ')[0]}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {customMatrix.map((row, i) => (
                <tr key={i} style={{ borderBottom: '1px solid rgba(255,255,255,0.03)' }}>
                  <td style={{ padding: '0.5rem', textAlign: 'left', fontWeight: 600, color: '#f8fafc' }} className="font-mono">
                    {criteriaLabels[i].label}
                  </td>
                  {row.map((val, j) => {
                    const isDiagonal = i === j;
                    const isUpper = i < j;
                    return (
                      <td key={j} style={{ padding: '0.35rem' }}>
                        {isDiagonal ? (
                          <span style={{ color: 'var(--text-muted)', fontWeight: 700 }}>1.00</span>
                        ) : isUpper ? (
                          <input
                            type="number"
                            step="0.1"
                            min="0.1"
                            max="9.0"
                            value={val}
                            onChange={(e) => handleMatrixCellChange(i, j, e.target.value)}
                            style={{
                              width: '58px',
                              padding: '0.25rem',
                              textAlign: 'center',
                              background: 'rgba(56, 189, 248, 0.1)',
                              border: '1px solid rgba(56, 189, 248, 0.4)',
                              borderRadius: '4px',
                              color: '#38bdf8',
                              fontFamily: 'var(--font-mono)',
                              fontSize: '0.75rem',
                              fontWeight: 700,
                            }}
                          />
                        ) : (
                          <span className="font-mono" style={{ color: 'var(--text-secondary)' }}>
                            {val.toFixed(3)}
                          </span>
                        )}
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Action Button */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.5rem' }}>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
            * Tablodaki mavi hücreleri değiştirerek farklı kıyaslama değerleri girebilirsiniz.
          </div>
          <button
            onClick={handleCalculateCustomAHP}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '0.4rem',
              padding: '0.5rem 1.25rem',
              background: '#0284c7',
              color: '#ffffff',
              borderRadius: '6px',
              fontSize: '0.8rem',
              fontWeight: 700,
              cursor: 'pointer',
            }}
          >
            <RefreshCw size={14} /> Matrisi Yeniden Hesapla (Saaty AHP)
          </button>
        </div>

        {/* Results Display */}
        {ahpData && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', marginTop: '0.5rem' }}>
            <div
              style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(130px, 1fr))',
                gap: '0.5rem',
                background: 'rgba(0,0,0,0.3)',
                padding: '0.75rem',
                borderRadius: '6px',
              }}
            >
              <div>
                <div style={{ fontSize: '0.65rem', color: 'var(--text-muted)' }} className="font-mono">λ_MAX</div>
                <div className="font-mono" style={{ fontWeight: 700, color: '#38bdf8' }}>{ahpData.lambda_max.toFixed(4)}</div>
              </div>
              <div>
                <div style={{ fontSize: '0.65rem', color: 'var(--text-muted)' }} className="font-mono">CI (TUTARLILIK İNDEKSİ)</div>
                <div className="font-mono" style={{ fontWeight: 700, color: '#38bdf8' }}>{ahpData.ci.toFixed(4)}</div>
              </div>
              <div>
                <div style={{ fontSize: '0.65rem', color: 'var(--text-muted)' }} className="font-mono">CR (TUTARLILIK ORANI)</div>
                <div className="font-mono" style={{ fontWeight: 700, color: ahpData.is_consistent ? '#34d399' : '#f87171' }}>
                  {ahpData.cr.toFixed(4)}
                </div>
              </div>
              <div>
                <div style={{ fontSize: '0.65rem', color: 'var(--text-muted)' }} className="font-mono">DURUM</div>
                <div style={{ fontWeight: 600, color: ahpData.is_consistent ? '#34d399' : '#f87171' }}>
                  {ahpData.is_consistent ? 'Kabul Edilebilir' : 'Yeniden Değerlendirilmeli'}
                </div>
              </div>
            </div>

            {/* Inconsistency Alert Banner */}
            {!ahpData.is_consistent && (
              <div
                style={{
                  background: 'rgba(239, 68, 68, 0.15)',
                  border: '1px solid #ef4444',
                  borderRadius: '6px',
                  padding: '0.75rem',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.6rem',
                  color: '#fca5a5',
                  fontSize: '0.8rem',
                }}
              >
                <AlertTriangle size={18} />
                <span>
                  <strong>UYARI: Tutarsızlık Oranı (CR) &gt; 0.10!</strong> Saaty kuralına göre karar vericinin ikili karşılaştırmalarında geçişlilik (transitivity) bozulmuştur. Karşılaştırmaları gözden geçiriniz.
                </span>
              </div>
            )}

            {/* Weights Breakdown with Progress Bars */}
            <div>
              <div style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)', marginBottom: '0.35rem' }} className="font-mono">
                HESAPLANAN ÖNCELİK VEKTÖRÜ (KRİTER AĞIRLIKLARI - W):
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))', gap: '0.5rem' }}>
                {Object.entries(ahpData.weights).map(([cCode, wVal]) => {
                  const match = criteriaLabels.find((c) => c.code === cCode);
                  const label = match ? match.label : cCode;
                  return (
                    <div
                      key={cCode}
                      style={{
                        background: 'rgba(255,255,255,0.04)',
                        padding: '0.5rem',
                        borderRadius: '6px',
                        border: '1px solid var(--border-subtle)',
                        fontSize: '0.75rem',
                      }}
                    >
                      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.2rem' }}>
                        <span style={{ color: 'var(--text-secondary)' }}>{label.split(' ')[0]}</span>
                        <span className="font-mono" style={{ fontWeight: 700, color: '#38bdf8' }}>
                          %{(wVal * 100).toFixed(1)}
                        </span>
                      </div>
                      <div style={{ width: '100%', height: '4px', background: 'rgba(255,255,255,0.1)', borderRadius: '2px', overflow: 'hidden' }}>
                        <div style={{ width: `${Math.min(100, wVal * 300)}%`, height: '100%', background: '#38bdf8' }} />
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>
        )}
      </section>

      {/* 4. TOPSIS METHOD & FULL STEP-BY-STEP TRANSPARENCY */}
      <section className="glass-panel" style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.5rem' }}>
          <div>
            <h2 style={{ fontSize: '1.25rem', fontWeight: 700, color: '#38bdf8' }} className="font-mono">
              4. TOPSIS ALGORİTMASI VE ADIM ADIM ŞEFFAF MATRİSLER
            </h2>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
              Hwang & Yoon (1981) // Pozitif İdeal (A+) ve Negatif İdeal (A-) Çözümlere Göreli Yakınlık
            </div>
          </div>

          {/* Scene Selector */}
          <div style={{ display: 'flex', gap: '0.4rem', alignItems: 'center' }}>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }} className="font-mono">Sahne:</span>
            {[
              { id: 'school_01', label: 'Okul Koridoru' },
              { id: 'triage_01', label: 'Triage / CCTV' },
              { id: 'station_01', label: 'İstasyon 0' },
            ].map((sc) => (
              <button
                key={sc.id}
                onClick={() => {
                  sfx.playClick();
                  loadSceneTopsis(sc.id);
                }}
                style={{
                  padding: '0.3rem 0.6rem',
                  borderRadius: '4px',
                  fontSize: '0.75rem',
                  background: selectedScene === sc.id ? 'rgba(56, 189, 248, 0.2)' : 'rgba(255,255,255,0.04)',
                  border: selectedScene === sc.id ? '1px solid #38bdf8' : '1px solid var(--border-subtle)',
                  color: selectedScene === sc.id ? '#ffffff' : 'var(--text-secondary)',
                  cursor: 'pointer',
                }}
              >
                {sc.label}
              </button>
            ))}
          </div>
        </div>

        {/* Step Tabs */}
        <div style={{ display: 'flex', gap: '0.4rem', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '0.5rem', flexWrap: 'wrap' }}>
          {[
            { id: 'RAW', label: '1. Ham Karar Matrisi (X)' },
            { id: 'NORM', label: '2. Normalize Matris (R)' },
            { id: 'WEIGHTED', label: '3. Ağırlıklı Matris (V)' },
            { id: 'IDEAL', label: '4. İdeal Çözümler (A+, A-)' },
            { id: 'FINAL', label: '5. Uzaklıklar & Göreli Yakınlık (C_i)' },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => {
                sfx.playClick();
                setActiveStepTab(tab.id as any);
              }}
              style={{
                padding: '0.4rem 0.75rem',
                borderRadius: '4px',
                fontSize: '0.75rem',
                fontWeight: 600,
                background: activeStepTab === tab.id ? 'rgba(56, 189, 248, 0.2)' : 'transparent',
                border: activeStepTab === tab.id ? '1px solid #38bdf8' : 'none',
                color: activeStepTab === tab.id ? '#38bdf8' : 'var(--text-secondary)',
                cursor: 'pointer',
              }}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {sampleTopsis ? (
          <div>
            {/* Step 1: Raw Matrix */}
            {activeStepTab === 'RAW' && (
              <div style={{ overflowX: 'auto' }}>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '0.4rem' }}>
                  Alternatiflerin 6 kriter üzerinden aldığı ham puanlar (0-100 ölçeği):
                </div>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.75rem' }}>
                  <thead>
                    <tr style={{ background: 'rgba(255,255,255,0.03)', textAlign: 'left', borderBottom: '1px solid var(--border-subtle)' }}>
                      <th style={{ padding: '0.5rem' }}>Alternatif (Seçenek)</th>
                      {criteriaLabels.map((c) => (
                        <th key={c.code} style={{ padding: '0.5rem' }} className="font-mono">
                          {c.label.split(' ')[0]} ({c.type})
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {Object.entries(sampleTopsis.raw_matrix).map(([altId, critMap]: [string, any]) => (
                      <tr key={altId} style={{ borderBottom: '1px solid rgba(255,255,255,0.02)' }}>
                        <td style={{ padding: '0.5rem', fontWeight: 600, color: '#f8fafc' }}>{altId}</td>
                        {criteriaLabels.map((c) => (
                          <td key={c.code} style={{ padding: '0.5rem' }} className="font-mono">
                            {critMap[c.code] ?? '-'}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            {/* Step 2: Normalized Matrix */}
            {activeStepTab === 'NORM' && (
              <div style={{ overflowX: 'auto' }}>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '0.4rem' }}>
                  Vektör normalizasyonu: <code>r_ij = x_ij / &radic;&sum;(x_kj&sup2;)</code>
                </div>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.75rem' }}>
                  <thead>
                    <tr style={{ background: 'rgba(255,255,255,0.03)', textAlign: 'left', borderBottom: '1px solid var(--border-subtle)' }}>
                      <th style={{ padding: '0.5rem' }}>Alternatif</th>
                      {criteriaLabels.map((c) => (
                        <th key={c.code} style={{ padding: '0.5rem' }} className="font-mono">
                          {c.label.split(' ')[0]}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {Object.entries(sampleTopsis.normalized_matrix).map(([altId, critMap]: [string, any]) => (
                      <tr key={altId} style={{ borderBottom: '1px solid rgba(255,255,255,0.02)' }}>
                        <td style={{ padding: '0.5rem', fontWeight: 600, color: '#f8fafc' }}>{altId}</td>
                        {criteriaLabels.map((c) => (
                          <td key={c.code} style={{ padding: '0.5rem' }} className="font-mono">
                            {Number(critMap[c.code] ?? 0).toFixed(4)}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            {/* Step 3: Weighted Matrix */}
            {activeStepTab === 'WEIGHTED' && (
              <div style={{ overflowX: 'auto' }}>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '0.4rem' }}>
                  Ağırlıklı normalize matris: <code>v_ij = w_j &times; r_ij</code> (AHP ağırlıkları ile çarpılmış değerler)
                </div>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.75rem' }}>
                  <thead>
                    <tr style={{ background: 'rgba(255,255,255,0.03)', textAlign: 'left', borderBottom: '1px solid var(--border-subtle)' }}>
                      <th style={{ padding: '0.5rem' }}>Alternatif</th>
                      {criteriaLabels.map((c) => (
                        <th key={c.code} style={{ padding: '0.5rem' }} className="font-mono">
                          {c.label.split(' ')[0]}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {Object.entries(sampleTopsis.weighted_matrix).map(([altId, critMap]: [string, any]) => (
                      <tr key={altId} style={{ borderBottom: '1px solid rgba(255,255,255,0.02)' }}>
                        <td style={{ padding: '0.5rem', fontWeight: 600, color: '#f8fafc' }}>{altId}</td>
                        {criteriaLabels.map((c) => (
                          <td key={c.code} style={{ padding: '0.5rem' }} className="font-mono">
                            {Number(critMap[c.code] ?? 0).toFixed(4)}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            {/* Step 4: Ideal Solutions */}
            {activeStepTab === 'IDEAL' && (
              <div style={{ overflowX: 'auto' }}>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '0.4rem' }}>
                  Fayda (Benefit) kriterlerinde maksimum, Maliyet (Cost) kriterlerinde minimum seçilir:
                </div>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.75rem' }}>
                  <thead>
                    <tr style={{ background: 'rgba(255,255,255,0.03)', textAlign: 'left', borderBottom: '1px solid var(--border-subtle)' }}>
                      <th style={{ padding: '0.5rem' }}>İdeal Çözüm Tipi</th>
                      {criteriaLabels.map((c) => (
                        <th key={c.code} style={{ padding: '0.5rem' }} className="font-mono">
                          {c.label.split(' ')[0]} ({c.type})
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.03)' }}>
                      <td style={{ padding: '0.5rem', fontWeight: 700, color: '#34d399' }} className="font-mono">
                        A+ (Pozitif İdeal)
                      </td>
                      {criteriaLabels.map((c) => (
                        <td key={c.code} style={{ padding: '0.5rem', color: '#34d399' }} className="font-mono">
                          {Number(sampleTopsis.ideal_best[c.code] ?? 0).toFixed(4)}
                        </td>
                      ))}
                    </tr>
                    <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.03)' }}>
                      <td style={{ padding: '0.5rem', fontWeight: 700, color: '#f87171' }} className="font-mono">
                        A- (Negatif İdeal)
                      </td>
                      {criteriaLabels.map((c) => (
                        <td key={c.code} style={{ padding: '0.5rem', color: '#f87171' }} className="font-mono">
                          {Number(sampleTopsis.ideal_worst[c.code] ?? 0).toFixed(4)}
                        </td>
                      ))}
                    </tr>
                  </tbody>
                </table>
              </div>
            )}

            {/* Step 5: Final Closeness & Ranking */}
            {activeStepTab === 'FINAL' && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                  Öklid Uzaklıkları: <code>S_i+ = &radic;&sum;(v_ij - v_j+)&sup2;</code> ve <code>S_i- = &radic;&sum;(v_ij - v_j-)&sup2;</code> | Göreli Yakınlık Katsayısı: <code>C_i = S_i- / (S_i+ + S_i-)</code>
                </div>

                <div style={{ overflowX: 'auto' }}>
                  <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.8rem' }}>
                    <thead>
                      <tr style={{ background: 'rgba(255,255,255,0.04)', textAlign: 'left', borderBottom: '1px solid var(--border-subtle)' }}>
                        <th style={{ padding: '0.5rem' }}>Sıra</th>
                        <th style={{ padding: '0.5rem' }}>Alternatif</th>
                        <th style={{ padding: '0.5rem' }}>S_i+ (İdeale Uzaklık)</th>
                        <th style={{ padding: '0.5rem' }}>S_i- (Anti-İdeale Uzaklık)</th>
                        <th style={{ padding: '0.5rem' }}>C_i (Yakınlık Puanı)</th>
                        <th style={{ padding: '0.5rem' }}>KDS Durumu</th>
                      </tr>
                    </thead>
                    <tbody>
                      {sampleTopsis.ranking.map((r: any) => {
                        const sPlus = sampleTopsis.distances_plus[r.choice_id];
                        const sMinus = sampleTopsis.distances_minus[r.choice_id];
                        return (
                          <tr key={r.choice_id} style={{ borderBottom: '1px solid rgba(255,255,255,0.03)' }}>
                            <td style={{ padding: '0.5rem', fontWeight: 700 }} className="font-mono">
                              #{r.rank}
                            </td>
                            <td style={{ padding: '0.5rem', color: '#f8fafc', fontWeight: 600 }}>{r.label}</td>
                            <td style={{ padding: '0.5rem', color: '#fca5a5' }} className="font-mono">
                              {Number(sPlus ?? 0).toFixed(4)}
                            </td>
                            <td style={{ padding: '0.5rem', color: '#86efac' }} className="font-mono">
                              {Number(sMinus ?? 0).toFixed(4)}
                            </td>
                            <td style={{ padding: '0.5rem', color: '#38bdf8', fontWeight: 700 }} className="font-mono">
                              {r.score.toFixed(4)}
                            </td>
                            <td style={{ padding: '0.5rem' }}>
                              {r.rank === 1 ? (
                                <span className="badge badge-success">EDEN ÖNERİSİ</span>
                              ) : (
                                <span style={{ color: 'var(--text-muted)', fontSize: '0.75rem' }}>Alternatif #{r.rank}</span>
                              )}
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </div>
        ) : (
          <div style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>Sahne verisi yükleniyor...</div>
        )}
      </section>

      {/* 5. Uncertainty & Risk Methods */}
      <section className="glass-panel" style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        <h2 style={{ fontSize: '1.25rem', fontWeight: 700, color: '#38bdf8' }} className="font-mono">
          5. BELİRSİZLİK (HURWICZ) VE RİSK (BEKLENEN DEĞER)
        </h2>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1rem' }}>
          <div style={{ background: 'rgba(0,0,0,0.3)', padding: '1rem', borderRadius: '6px' }}>
            <h3 style={{ fontSize: '0.9rem', color: '#fbbf24', fontWeight: 600 }}>Belirsizlik Altında: Hurwicz Kriteri</h3>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '0.3rem', lineHeight: 1.5 }}>
              Doğal durum olasılıklarının bilinemediği sahnelerde uygulanır. Formül:
              <br />
              <code style={{ color: '#fbbf24' }}>H_i = &alpha; &times; max(payoff_i) + (1 - &alpha;) &times; min(payoff_i)</code>
              <br />
              &alpha; katsayısı karar vericinin iyimserlik derecesini (0: Maximin / Kötümser, 1: Maximax / İyimser) temsil eder.
            </p>
          </div>

          <div style={{ background: 'rgba(0,0,0,0.3)', padding: '1rem', borderRadius: '6px' }}>
            <h3 style={{ fontSize: '0.9rem', color: '#34d399', fontWeight: 600 }}>Risk Altında: Beklenen Değer (EV)</h3>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '0.3rem', lineHeight: 1.5 }}>
              Senaryo durumlarının tahmini olasılıklarının bilindiği durumlarda uygulanır. Formül:
              <br />
              <code style={{ color: '#34d399' }}>EV_i = &sum; [ P(state_j) &times; payoff(i, j) ]</code>
              <br />
              Olasılıklar toplamının 1.0 olduğu doğrulanarak matematiksel beklenen getiri sıralanır.
            </p>
          </div>
        </div>
      </section>

      {/* 6. Bayesian Threat Updating */}
      <section className="glass-panel" style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
        <h2 style={{ fontSize: '1.25rem', fontWeight: 700, color: '#38bdf8' }} className="font-mono">
          6. BAYES TEOREMİ İLE DİNAMİK İNANIŞ GÜNCELLEMESİ
        </h2>
        <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
          Her yeni delil (CCTV görüntüsü, çelişkili harita, döngüsel sığınak vb.) keşfedildiğinde, önsel tehdit olasılıkları Bayes kuralı ile güncellenir:
          <br />
          <code>P(H_i | E) = [ P(E | H_i) &times; P(H_i) ] / &sum; [ P(E | H_k) &times; P(H_k) ]</code>
          <br />
          Bu mekanizma, 6. Bölümdeki (False Assembly Area) gibi önceden güvenli sanılan sığınakların dinamik olarak riskli ilan edilmesini sağlar.
        </p>
      </section>

      {/* 7. Instructor Demo Route */}
      <section className="glass-panel" style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '0.75rem', border: '1px solid rgba(16, 185, 129, 0.4)' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <Compass size={20} color="#34d399" />
          <h2 style={{ fontSize: '1.1rem', fontWeight: 700, color: '#34d399' }} className="font-mono">
            EĞİTMEN / SUNUM GÖSTERİM ROTASI (RECOMMENDED DEMO ROUTE)
          </h2>
        </div>
        <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
          Ders sunumu sırasında tüm KDS özelliklerini jüriye/öğretim üyesine eksiksiz göstermek için şu rotayı izleyebilirsiniz:
        </p>
        <ol style={{ paddingLeft: '1.25rem', fontSize: '0.85rem', color: '#e2e8f0', display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
          <li><strong>Oryantasyon:</strong> Haritayı incele &rarr; <em>conflicting_map</em> kanıtı ve feneri al.</li>
          <li><strong>Sarı Koridor:</strong> B seçeneği (Haritayı incele) &rarr; TOPSIS analizi ve AHP ağırlıklarını göster.</li>
          <li><strong>Okul Zili:</strong> Hurwicz analizi &rarr; Risk tutumuna göre &alpha; parametresinin etkisini göster.</li>
          <li><strong>Tiriyaj / CCTV:</strong> Güvenlik odasını araştır &rarr; <em>duplicate_on_cctv</em> ile Bayes güncellemesini göster.</li>
          <li><strong>Statik Şehir:</strong> Beklenen Değer (EV) senaryo olasılıklarını ve risk dağılımını göster.</li>
          <li><strong>İstasyon 0:</strong> Kontrol konsolundan <em>exit0_not_physical</em> kanıtını al.</li>
          <li><strong>Sığınak (Showcase 1):</strong> Dinamik bildirim &rarr; <em>looped_safe_zone</em> sonrası EDEN önerisinin iptal edilişini göster.</li>
          <li><strong>Rotalar Arşivi (Showcase 2):</strong> Karar Geçmişini aç ve geriye dönük <strong>What-if Analizi</strong> simülasyonunu çalıştır.</li>
          <li><strong>Kontrol Odası 0 (Showcase 3):</strong> Final TOPSIS ağırlık kaydırıcılarını jüri önünde değiştirerek sıralamanın anlık güncellenmesini göster.</li>
        </ol>
      </section>

      {/* Footer Back Button */}
      <div style={{ display: 'flex', justifyContent: 'center', marginTop: '1rem' }}>
        <button
          onClick={() => {
            sfx.playClick();
            onBackToGame();
          }}
          style={{
            padding: '0.75rem 2.5rem',
            background: '#0284c7',
            color: '#ffffff',
            borderRadius: '6px',
            fontWeight: 700,
            fontSize: '0.95rem',
            cursor: 'pointer',
          }}
        >
          Simülasyona Geri Dön
        </button>
      </div>
    </div>
  );
};
