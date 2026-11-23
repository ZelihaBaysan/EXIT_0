import React from 'react';
import { FinalReportResponse } from '../types/game';
import { AlertCircle, RotateCcw } from 'lucide-react';

interface FinalReportProps {
  report: FinalReportResponse;
  onRestart: () => void;
  onOpenMethodology: () => void;
}

export const FinalReport: React.FC<FinalReportProps> = ({ report, onRestart, onOpenMethodology }) => {
  return (
    <div
      style={{
        maxWidth: '920px',
        margin: '2rem auto',
        padding: '2rem',
        display: 'flex',
        flexDirection: 'column',
        gap: '1.5rem',
      }}
      className="glass-panel"
    >
      {/* Title */}
      <div style={{ borderBottom: '1px solid var(--border-subtle)', paddingBottom: '1rem' }}>
        <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', letterSpacing: '0.1em' }} className="font-mono">
          EXIT_0 // NİHAİ SİMÜLASYON RAPORU & KARAR ANALİTİĞİ
        </div>
        <h1 style={{ fontSize: '2rem', fontWeight: 800, color: 'var(--text-primary)', marginTop: '0.25rem' }}>
          {report.ending_title || 'SİMÜLASYON SONLANDI'}
        </h1>
        {report.ending_description && (
          <p style={{ color: 'var(--text-secondary)', marginTop: '0.5rem', lineHeight: 1.6, fontSize: '0.95rem' }}>
            {report.ending_description}
          </p>
        )}
      </div>

      {/* KPI Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(190px, 1fr))', gap: '0.85rem' }}>
        <div style={{ background: 'rgba(0,0,0,0.3)', padding: '1rem', borderRadius: '6px', border: '1px solid var(--border-subtle)' }}>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }} className="font-mono">TOPLAM KARAR</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 800, color: '#f8fafc' }} className="font-mono">
            {report.total_decisions}
          </div>
        </div>

        <div style={{ background: 'rgba(0,0,0,0.3)', padding: '1rem', borderRadius: '6px', border: '1px solid var(--border-subtle)' }}>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }} className="font-mono">KDS UYUM ORANI</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 800, color: '#38bdf8' }} className="font-mono">
            %{report.dss_adherence_percentage}
          </div>
          <div style={{ fontSize: '0.7rem', color: 'var(--text-secondary)' }}>
            {report.recommendations_followed} Takip / {report.recommendations_rejected} Red
          </div>
        </div>

        <div style={{ background: 'rgba(0,0,0,0.3)', padding: '1rem', borderRadius: '6px', border: '1px solid var(--border-subtle)' }}>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }} className="font-mono">ORTALAMA PİŞMANLIK</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 800, color: report.average_regret > 0.1 ? '#fbbf24' : '#34d399' }} className="font-mono">
            {report.average_regret.toFixed(2)}
          </div>
        </div>

        <div style={{ background: 'rgba(0,0,0,0.3)', padding: '1rem', borderRadius: '6px', border: '1px solid var(--border-subtle)' }}>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }} className="font-mono">HAYATTA KALANLAR</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 800, color: '#a855f7' }} className="font-mono">
            {report.surviving_characters_count} / {report.total_characters_count}
          </div>
        </div>
      </div>

      {/* Decision Methods Usage Breakdown */}
      <div style={{ background: 'rgba(255,255,255,0.02)', padding: '1.25rem', borderRadius: '6px', border: '1px solid var(--border-subtle)' }}>
        <h3 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-primary)', marginBottom: '0.75rem' }} className="font-mono">
          KULLANILAN KARAR DESTEK METOTLARI
        </h3>
        <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
          {Object.entries(report.method_usage_counts).map(([m, cnt]) => (
            <div key={m} style={{ background: 'rgba(0,0,0,0.4)', padding: '0.5rem 1rem', borderRadius: '4px', border: '1px solid var(--border-subtle)' }}>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }} className="font-mono">{m}: </span>
              <span className="font-mono" style={{ fontWeight: 700, color: '#38bdf8' }}>{cnt} Sahne</span>
            </div>
          ))}
        </div>
      </div>

      {/* Final Bayesian Posterior */}
      <div style={{ background: 'rgba(255,255,255,0.02)', padding: '1.25rem', borderRadius: '6px', border: '1px solid var(--border-subtle)' }}>
        <h3 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-primary)', marginBottom: '0.75rem' }} className="font-mono">
          NİHAİ BAYES TEHDİT POSTERIORI
        </h3>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
          {Object.entries(report.bayes_final_posterior).map(([h, p]) => (
            <div key={h}>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem', marginBottom: '0.2rem' }}>
                <span style={{ color: 'var(--text-secondary)' }}>{h}</span>
                <span className="font-mono" style={{ fontWeight: 700, color: '#38bdf8' }}>%{Math.round(p * 100)}</span>
              </div>
              <div className="gauge-track">
                <div className="gauge-fill" style={{ width: `${Math.round(p * 100)}%`, background: '#38bdf8' }} />
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Highest Regret Decision Spotlight */}
      {report.highest_regret_decision && (
        <div style={{ background: 'rgba(245, 158, 11, 0.1)', border: '1px solid rgba(245, 158, 11, 0.3)', padding: '1rem', borderRadius: '6px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#fbbf24', fontWeight: 700, fontSize: '0.85rem' }} className="font-mono">
            <AlertCircle size={16} /> EN YÜKSEK PİŞMANLIK SKORLU KARAR (#Sahne: {report.highest_regret_decision.scene_id})
          </div>
          <div style={{ fontSize: '0.85rem', color: '#fef08a', marginTop: '0.4rem' }}>
            Seçilen alternatifin model puanı ({report.highest_regret_decision.selected_score?.toFixed(2)}), EDEN'ın önerdiği optimal puandan ({report.highest_regret_decision.recommended_score?.toFixed(2)}) belirgin biçimde düşüktü. (Pişmanlık Sapması: {report.highest_regret_decision.regret?.toFixed(2)})
          </div>
        </div>
      )}

      {/* Academic Disclaimer Banner */}
      <div
        style={{
          background: 'rgba(255, 255, 255, 0.03)',
          borderLeft: '4px solid #0ea5e9',
          padding: '1rem',
          borderRadius: '4px',
          fontSize: '0.8rem',
          color: 'var(--text-secondary)',
          lineHeight: 1.5,
        }}
      >
        {report.academic_disclaimer}
      </div>

      {/* Actions */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '1rem' }}>
        <button
          onClick={onOpenMethodology}
          style={{
            padding: '0.65rem 1.25rem',
            background: 'rgba(255, 255, 255, 0.08)',
            border: '1px solid var(--border-subtle)',
            color: 'var(--text-primary)',
            borderRadius: '6px',
            fontSize: '0.85rem',
            fontWeight: 600,
            cursor: 'pointer',
          }}
        >
          KDS Metodoloji İncelemesi &rarr;
        </button>

        <button
          onClick={onRestart}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem',
            padding: '0.65rem 1.5rem',
            background: '#0284c7',
            color: '#ffffff',
            borderRadius: '6px',
            fontSize: '0.9rem',
            fontWeight: 700,
            cursor: 'pointer',
          }}
        >
          <RotateCcw size={16} />
          YENİ SİMÜLASYON BAŞLAT
        </button>
      </div>
    </div>
  );
};
