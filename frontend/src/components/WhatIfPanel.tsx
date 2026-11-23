import React, { useState, useEffect } from 'react';
import { DecisionLog, WhatIfResponse } from '../types/game';
import { api } from '../api/client';
import { Scale, X, ArrowRight, RefreshCw } from 'lucide-react';

interface WhatIfPanelProps {
  isOpen: boolean;
  onClose: () => void;
  decisionLog: DecisionLog | null;
  sessionId: string;
}

export const WhatIfPanel: React.FC<WhatIfPanelProps> = ({
  isOpen,
  onClose,
  decisionLog,
  sessionId,
}) => {
  const [selectedAltId, setSelectedAltId] = useState<string>('');
  const [result, setResult] = useState<WhatIfResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  // decisionLog değişince önceki sonucu temizle
  useEffect(() => {
    setSelectedAltId('');
    setResult(null);
    setError(null);
  }, [decisionLog?.id]);

  if (!isOpen || !decisionLog) return null;

  // Available alternatives from ranking
  const availableAlts = decisionLog.ranking.filter(
    (r) => r.choice_id !== decisionLog.selected_choice_id
  );

  const handleRunWhatIf = async (altId: string) => {
    setSelectedAltId(altId);
    setLoading(true);
    setError(null);
    try {
      const res = await api.runWhatIf(sessionId, decisionLog.id, altId);
      setResult(res);
    } catch (err: any) {
      setError(err.message || 'What-if analizi çalıştırılamadı.');
    } finally {
      setLoading(false);
    }
  };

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
          maxWidth: '780px',
          maxHeight: '90vh',
          overflowY: 'auto',
          padding: '1.75rem',
          display: 'flex',
          flexDirection: 'column',
          gap: '1.25rem',
          border: '1px solid rgba(168, 85, 247, 0.5)',
        }}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <Scale size={20} color="#a855f7" />
            <h2 style={{ fontSize: '1.2rem', fontWeight: 700, color: 'var(--text-primary)' }} className="font-mono">
              WHAT-IF // KARŞI-OLGUSAL SİMÜLASYON
            </h2>
          </div>
          <button onClick={onClose} style={{ padding: '0.4rem', color: 'var(--text-muted)' }}>
            <X size={20} />
          </button>
        </div>

        {/* Scene and Actual Choice context */}
        <div
          style={{
            background: 'rgba(0, 0, 0, 0.4)',
            padding: '1rem',
            borderRadius: '6px',
            border: '1px solid var(--border-subtle)',
          }}
        >
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.4rem' }}>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }} className="font-mono">
              SAHNE: {decisionLog.scene_id}
            </span>
            <span className="badge badge-cyan" style={{ fontSize: '0.7rem' }}>
              FİİLİ SEÇİMİNİZ
            </span>
          </div>
          <div style={{ fontSize: '0.95rem', fontWeight: 600, color: 'var(--text-primary)' }}>
            {decisionLog.selected_choice_id}
          </div>
          {decisionLog.selected_score !== undefined && (
            <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginTop: '0.2rem' }} className="font-mono">
              Anlık Model Puanı: {decisionLog.selected_score.toFixed(2)}
            </div>
          )}
        </div>

        {/* Alternative Selection */}
        <div>
          <div style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)', marginBottom: '0.5rem' }} className="font-mono">
            HİPOTETİK OLARAK TEST ETMEK İSTEDİĞİNİZ DİĞER SEÇENEĞİ BELİRLEYİN:
          </div>

          {availableAlts.length === 0 ? (
            <div style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
              Bu karar için başka alternatif bulunamadı.
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
              {availableAlts.map((alt) => (
                <button
                  key={alt.choice_id}
                  disabled={loading}
                  onClick={() => handleRunWhatIf(alt.choice_id)}
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    padding: '0.75rem 1rem',
                    borderRadius: '6px',
                    textAlign: 'left',
                    background: selectedAltId === alt.choice_id ? 'rgba(168, 85, 247, 0.2)' : 'rgba(255, 255, 255, 0.03)',
                    border: selectedAltId === alt.choice_id ? '1px solid #a855f7' : '1px solid var(--border-subtle)',
                    color: 'var(--text-primary)',
                    cursor: loading ? 'not-allowed' : 'pointer',
                  }}
                >
                  <div>
                    <div style={{ fontWeight: 600, fontSize: '0.85rem' }}>{alt.label}</div>
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }} className="font-mono">
                      ID: {alt.choice_id} (O anki model puanı: {alt.score.toFixed(2)})
                    </div>
                  </div>
                  <ArrowRight size={16} color="#a855f7" />
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Loading Spinner */}
        {loading && (
          <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '0.5rem', padding: '1rem', color: '#a855f7' }}>
            <RefreshCw size={18} className="screen-flicker" />
            <span className="font-mono" style={{ fontSize: '0.85rem' }}>Karşı-olgusal projeksiyon hesaplanıyor...</span>
          </div>
        )}

        {/* Error */}
        {error && (
          <div style={{ color: '#f87171', fontSize: '0.85rem', background: 'rgba(239, 68, 68, 0.1)', padding: '0.75rem', borderRadius: '4px' }}>
            {error}
          </div>
        )}

        {/* Result Breakdown */}
        {result && (
          <div
            style={{
              background: 'rgba(22, 29, 40, 0.85)',
              padding: '1.25rem',
              borderRadius: '8px',
              border: '1px solid rgba(168, 85, 247, 0.4)',
              display: 'flex',
              flexDirection: 'column',
              gap: '1rem',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#d8b4fe', fontWeight: 600, fontSize: '0.9rem' }} className="font-mono">
              <Scale size={16} /> KARŞILAŞTIRMALI WHAT-IF SONUCU
            </div>

            <div style={{ fontSize: '0.85rem', color: '#e2e8f0', lineHeight: 1.5, background: 'rgba(0, 0, 0, 0.3)', padding: '0.75rem', borderRadius: '4px' }}>
              {result.analysis_comparison}
            </div>

            {/* Stat Deltas */}
            {Object.keys(result.stat_differences).length > 0 && (
              <div>
                <div style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)', marginBottom: '0.4rem' }} className="font-mono">
                  DURUM PARAMETRESİ FARKLILIKLARI (KARŞI-OLGUSAL - FİİLİ):
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(140px, 1fr))', gap: '0.5rem' }}>
                  {Object.entries(result.stat_differences).map(([statName, delta]) => {
                    const isPositive = delta > 0;
                    return (
                      <div
                        key={statName}
                        style={{
                          background: 'rgba(255, 255, 255, 0.03)',
                          padding: '0.5rem 0.75rem',
                          borderRadius: '4px',
                          border: '1px solid var(--border-subtle)',
                        }}
                      >
                        <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', textTransform: 'uppercase' }} className="font-mono">
                          {statName}
                        </div>
                        <div
                          className="font-mono"
                          style={{
                            fontWeight: 700,
                            fontSize: '0.95rem',
                            color: isPositive ? '#34d399' : '#f87171',
                          }}
                        >
                          {isPositive ? `+${delta}` : delta}
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}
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
