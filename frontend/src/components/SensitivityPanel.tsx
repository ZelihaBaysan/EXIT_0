import React, { useState, useEffect, useMemo, useCallback, useRef } from 'react';
import { SensitivityResponse } from '../types/game';
import { api } from '../api/client';
import { Sliders, X, CheckCircle2, AlertTriangle } from 'lucide-react';

interface SensitivityPanelProps {
  isOpen: boolean;
  onClose: () => void;
  sessionId: string;
  sceneId: string;
  method?: string;
  initialWeights?: Record<string, number>;
}

export const SensitivityPanel: React.FC<SensitivityPanelProps> = ({
  isOpen,
  onClose,
  sessionId,
  sceneId,
  method,
  initialWeights,
}) => {
  const isFinalTopsis = method === 'FINAL_TOPSIS' || sceneId === 'control_final_dss_02';

  const defaultWeights = useMemo<Record<string, number>>((): Record<string, number> => {
    const base: Record<string, number> = isFinalTopsis
      ? {
          survival: 0.25,
          group_preservation: 0.20,
          identity_certainty: 0.20,
          system_stability: 0.15,
          ethical_cost: 0.10,
          failure_risk: 0.10,
        }
      : {
          safety: 0.314,
          information_gain: 0.176,
          resource_preservation: 0.097,
          group_cohesion: 0.149,
          time_efficiency: 0.064,
          threat_exposure: 0.200,
        };
    const isCompatible = initialWeights
      && Object.keys(base).every(key => typeof initialWeights[key] === 'number')
      && Object.keys(initialWeights).length === Object.keys(base).length;
    return { ...(isCompatible && initialWeights ? initialWeights : base) };
  }, [isFinalTopsis, initialWeights]);

  const trNames: Record<string, string> = {
    safety: 'Güvenlik (Safety)',
    information_gain: 'Bilgi Kazanımı (Info)',
    resource_preservation: 'Kaynak Korunumu (Resources)',
    group_cohesion: 'Grup Bütünlüğü (Cohesion)',
    time_efficiency: 'Zaman Verimliliği (Time)',
    threat_exposure: 'Tehdit Maruziyeti (Threat - COST)',
    survival: 'Hayatta Kalma (Survival)',
    group_preservation: 'Grubu Koruma (Group Preservation)',
    identity_certainty: 'Kimlik Kesinliği (Identity Certainty)',
    system_stability: 'Sistem Kararlılığı (System Stability)',
    ethical_cost: 'Etik Maliyet (COST)',
    failure_risk: 'Başarısızlık Riski (COST)',
  };

  const [weights, setWeights] = useState<Record<string, number>>(defaultWeights);
  const [result, setResult] = useState<SensitivityResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  // Out-of-order responses must never overwrite the newest slider result.
  const requestVersion = useRef(0);
  const runAnalysis = useCallback(async (currentWeights: Record<string, number>) => {
    const version = ++requestVersion.current;
    setLoading(true);
    setError(null);
    try {
      const res = await api.runSensitivity(sessionId, sceneId, currentWeights);
      if (version === requestVersion.current) setResult(res);
    } catch (err: unknown) {
      if (version === requestVersion.current) {
        setError(err instanceof Error ? err.message : 'Duyarlılık analizi hesaplanamadı.');
        setResult(null);
      }
    } finally {
      if (version === requestVersion.current) setLoading(false);
    }
  }, [sessionId, sceneId]);

  // Always call Hooks in the same order, even while the modal is closed.
  useEffect(() => {
    if (!isOpen) {
      ++requestVersion.current;
      return;
    }
    const reset = { ...defaultWeights };
    setWeights(reset);
    setResult(null);
    void runAnalysis(reset);
    return () => { ++requestVersion.current; };
  }, [isOpen, defaultWeights, runAnalysis]);

  const handleSliderChange = (criterionKey: string, newValue: number) => {
    const updated = { ...weights, [criterionKey]: newValue };
    setWeights(updated);
    runAnalysis(updated);
  };

  const handleReset = () => {
    setWeights(defaultWeights);
    runAnalysis(defaultWeights);
  };

  // Calculate sum for normalization display
  const sumWeights = Object.values(weights).reduce((a, b) => a + b, 0);

  if (!isOpen) return null;

  return (
    <div
      style={{
        position: 'fixed',
        inset: 0,
        backgroundColor: 'rgba(0, 0, 0, 0.8)',
        backdropFilter: 'blur(8px)',
        zIndex: 1100,
        display: 'flex',
        justifyContent: 'center',
        alignItems: 'center',
        padding: '1.5rem',
      }}
    >
      <div
        className="glass-panel"
        style={{
          width: '100%',
          maxWidth: '820px',
          maxHeight: '90vh',
          overflowY: 'auto',
          padding: '1.75rem',
          display: 'flex',
          flexDirection: 'column',
          gap: '1.25rem',
          border: '1px solid rgba(139, 92, 246, 0.5)',
        }}
      >
        {/* Header */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <Sliders size={20} color="#c4b5fd" />
            <h2 style={{ fontSize: '1.2rem', fontWeight: 700, color: 'var(--text-primary)' }} className="font-mono">
              DUYARLILIK ANALİZİ (SENSITIVITY ANALYSIS)
            </h2>
          </div>
          <button onClick={onClose} style={{ padding: '0.4rem', color: 'var(--text-muted)', cursor: 'pointer' }}>
            <X size={20} />
          </button>
        </div>

        <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
          Kriter ağırlıklarını kaydırarak TOPSIS modelinin önerisinin hangi eşik değerlerde değiştiğini gerçek zamanlı olarak inceleyin. Sistem ağırlıkları otomatik olarak 1.0'a normalize eder.
        </div>

        {/* Sliders Grid */}
        <div
          style={{
            background: 'rgba(0, 0, 0, 0.3)',
            padding: '1rem',
            borderRadius: '6px',
            border: '1px solid var(--border-subtle)',
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
            gap: '1rem',
          }}
        >
          {Object.entries(weights).map(([k, val]) => {
            const normalizedVal = sumWeights > 0 ? (val / sumWeights) : 0;
            return (
              <div key={k} style={{ display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem' }}>
                  <span style={{ color: 'var(--text-primary)', fontWeight: 500 }}>
                    {trNames[k] || k}
                  </span>
                  <span className="font-mono" style={{ color: '#c4b5fd', fontWeight: 600 }}>
                    %{Math.round(normalizedVal * 100)} ({val.toFixed(2)})
                  </span>
                </div>
                <input
                  type="range"
                  min="0.01"
                  max="1.0"
                  step="0.02"
                  value={val}
                  onChange={(e) => handleSliderChange(k, parseFloat(e.target.value))}
                  style={{ width: '100%', cursor: 'pointer', accentColor: '#8b5cf6' }}
                />
              </div>
            );
          })}
        </div>

        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <button
            onClick={handleReset}
            style={{
              padding: '0.35rem 0.75rem',
              background: 'rgba(255, 255, 255, 0.05)',
              border: '1px solid var(--border-subtle)',
              borderRadius: '4px',
              fontSize: '0.75rem',
              color: 'var(--text-secondary)',
              cursor: 'pointer',
            }}
          >
            {isFinalTopsis ? 'Varsayılan Final Ağırlıklarına Sıfırla' : 'Varsayılan AHP Ağırlıklarına Sıfırla'}
          </button>
          {loading && (
            <span style={{ fontSize: '0.75rem', color: '#c4b5fd' }} className="font-mono">
              Hesaplanıyor...
            </span>
          )}
        </div>

        {/* Results Comparison */}
        {result && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {/* Status Alert */}
            <div
              style={{
                background: result.recommendation_changed ? 'rgba(239, 68, 68, 0.15)' : 'rgba(16, 185, 129, 0.15)',
                border: `1px solid ${result.recommendation_changed ? 'rgba(239, 68, 68, 0.4)' : 'rgba(16, 185, 129, 0.4)'}`,
                padding: '0.75rem 1rem',
                borderRadius: '6px',
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem',
              }}
            >
              {result.recommendation_changed ? (
                <AlertTriangle size={18} color="#f87171" />
              ) : (
                <CheckCircle2 size={18} color="#34d399" />
              )}
              <span style={{ fontSize: '0.85rem', color: result.recommendation_changed ? '#fecaca' : '#a7f3d0' }}>
                {result.explanation}
              </span>
            </div>

            {/* Side-by-side rankings */}
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
              {/* Original Ranking */}
              <div
                style={{
                  background: 'rgba(255, 255, 255, 0.02)',
                  border: '1px solid var(--border-subtle)',
                  borderRadius: '6px',
                  padding: '0.85rem',
                }}
              >
                <div style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)', marginBottom: '0.5rem' }} className="font-mono">
                  ORİJİNAL AHP SIRALAMASI
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
                  {result.original_ranking.map((item) => (
                    <div key={item.choice_id} style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem' }}>
                      <span style={{ color: item.rank === 1 ? '#38bdf8' : 'var(--text-secondary)', fontWeight: item.rank === 1 ? 600 : 400 }}>
                        {item.rank}. {item.label}
                      </span>
                      <span className="font-mono" style={{ color: item.rank === 1 ? '#38bdf8' : 'var(--text-muted)' }}>
                        {item.score.toFixed(2)}
                      </span>
                    </div>
                  ))}
                </div>
              </div>

              {/* Modified Ranking */}
              <div
                style={{
                  background: 'rgba(139, 92, 246, 0.05)',
                  border: '1px solid rgba(139, 92, 246, 0.3)',
                  borderRadius: '6px',
                  padding: '0.85rem',
                }}
              >
                <div style={{ fontSize: '0.75rem', fontWeight: 600, color: '#c4b5fd', marginBottom: '0.5rem' }} className="font-mono">
                  YENİ AĞIRLIKLAR İLE SIRALAMA
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
                  {result.modified_ranking.map((item) => (
                    <div key={item.choice_id} style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem' }}>
                      <span style={{ color: item.rank === 1 ? '#a855f7' : 'var(--text-secondary)', fontWeight: item.rank === 1 ? 600 : 400 }}>
                        {item.rank}. {item.label}
                      </span>
                      <span className="font-mono" style={{ color: item.rank === 1 ? '#a855f7' : 'var(--text-muted)' }}>
                        {item.score.toFixed(2)}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}

        <button
          onClick={onClose}
          style={{
            alignSelf: 'flex-end',
            padding: '0.5rem 1.25rem',
            background: 'rgba(255, 255, 255, 0.08)',
            border: '1px solid var(--border-subtle)',
            color: 'var(--text-primary)',
            borderRadius: '6px',
            fontSize: '0.85rem',
            cursor: 'pointer',
          }}
        >
          Kapat
        </button>
      </div>
    </div>
  );
};
