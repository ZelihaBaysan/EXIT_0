import React, { useState } from 'react';
import { Play, RotateCcw, BookOpen } from 'lucide-react';

interface StartScreenProps {
  onStartNew: (playerName: string, alpha: number) => void;
  onContinue?: () => void;
  hasExistingSession: boolean;
  onOpenMethodology: () => void;
  onLaunchDemo?: (scenario: string) => void;
  isLoading?: boolean;
}

export const StartScreen: React.FC<StartScreenProps> = ({
  onStartNew,
  onContinue,
  hasExistingSession,
  onOpenMethodology,
  onLaunchDemo,
  isLoading = false,
}) => {
  const [playerName, setPlayerName] = useState<string>('Subject 07');
  const [alpha, setAlpha] = useState<number>(0.5);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onStartNew(playerName.trim() || 'Subject 07', alpha);
  };

  return (
    <div
      style={{
        minHeight: '100vh',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
        alignItems: 'center',
        padding: '2rem',
        position: 'relative',
        zIndex: 1,
        background: 'radial-gradient(circle at 50% 30%, #151922 0%, #080a0f 70%, #030407 100%)',
      }}
    >
      <div
        className="glass-panel"
        style={{
          width: '100%',
          maxWidth: '560px',
          padding: '2.5rem',
          display: 'flex',
          flexDirection: 'column',
          gap: '1.75rem',
          border: '1px solid rgba(56, 189, 248, 0.3)',
          boxShadow: '0 0 50px rgba(0, 0, 0, 0.8), 0 0 20px rgba(14, 165, 233, 0.15)',
        }}
      >
        {/* Main Title & Glitch Subtitle */}
        <div style={{ textAlign: 'center' }}>
          <h1
            className="glitch-text glitch-active font-mono"
            data-text="EXIT_0"
            style={{
              fontSize: '3.5rem',
              fontWeight: 800,
              letterSpacing: '0.15em',
              color: '#ffffff',
              lineHeight: 1,
            }}
          >
            EXIT_0
          </h1>

          <div
            style={{
              fontSize: '0.85rem',
              color: '#38bdf8',
              letterSpacing: '0.12em',
              marginTop: '0.75rem',
              fontWeight: 600,
            }}
            className="font-mono"
          >
            THERE IS ALWAYS A WAY OUT.
          </div>
          <div
            style={{
              fontSize: '0.75rem',
              color: 'var(--text-muted)',
              letterSpacing: '0.08em',
              marginTop: '0.2rem',
            }}
            className="font-mono"
          >
            NOT EVERY EXIT IS FOR YOU.
          </div>

          <div
            style={{
              fontSize: '0.7rem',
              color: 'var(--text-muted)',
              marginTop: '0.75rem',
              borderTop: '1px solid rgba(255, 255, 255, 0.08)',
              paddingTop: '0.75rem',
            }}
          >
            A Gamified Multi-Criteria Decision Support System for Survival Decisions Under Risk and Uncertainty
          </div>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
          {/* Player Name */}
          <div>
            <label style={{ display: 'block', fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '0.35rem' }} className="font-mono">
              KATILIMCI / KARAR VERİCİ ADI
            </label>
            <input
              type="text"
              value={playerName}
              onChange={(e) => setPlayerName(e.target.value)}
              placeholder="Örn: Subject 07"
              style={{
                width: '100%',
                padding: '0.75rem 1rem',
                background: 'rgba(0, 0, 0, 0.4)',
                border: '1px solid var(--border-active)',
                borderRadius: '6px',
                color: '#ffffff',
                fontFamily: 'var(--font-mono)',
                fontSize: '0.95rem',
              }}
            />
          </div>

          {/* Uncertainty Profile (Hurwicz Alpha) */}
          <div>
            <label style={{ display: 'block', fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '0.35rem' }} className="font-mono">
              BELİRSİZLİK TUTUMU (HURWICZ OPTİMİZM KATSAYISI α)
            </label>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '0.5rem' }}>
              {[
                { label: 'İhtiyatlı', val: 0.25, desc: 'α = 0.25 (Kötümser)' },
                { label: 'Dengeli', val: 0.50, desc: 'α = 0.50 (Dengeli)' },
                { label: 'İyimser', val: 0.75, desc: 'α = 0.75 (İyimser)' },
              ].map((opt) => (
                <button
                  type="button"
                  key={opt.val}
                  onClick={() => setAlpha(opt.val)}
                  style={{
                    padding: '0.65rem 0.5rem',
                    textAlign: 'center',
                    borderRadius: '6px',
                    background: alpha === opt.val ? 'rgba(14, 165, 233, 0.2)' : 'rgba(255, 255, 255, 0.03)',
                    border: alpha === opt.val ? '1px solid #38bdf8' : '1px solid var(--border-subtle)',
                    color: alpha === opt.val ? '#ffffff' : 'var(--text-secondary)',
                    cursor: 'pointer',
                  }}
                >
                  <div style={{ fontWeight: 600, fontSize: '0.8rem' }}>{opt.label}</div>
                  <div style={{ fontSize: '0.65rem', color: 'var(--text-muted)' }} className="font-mono">{opt.desc}</div>
                </button>
              ))}
            </div>
          </div>

          {/* Buttons */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.65rem', marginTop: '0.5rem' }}>
            <button
              type="submit"
              disabled={isLoading}
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: '0.5rem',
                padding: '0.85rem',
                background: '#0284c7',
                color: '#ffffff',
                borderRadius: '6px',
                fontWeight: 700,
                fontSize: '0.95rem',
                letterSpacing: '0.05em',
                boxShadow: '0 4px 14px rgba(2, 132, 199, 0.4)',
                cursor: 'pointer',
              }}
            >
              <Play size={18} />
              SİMÜLASYONA BAŞLA // ENTER SIMULATION
            </button>

            {hasExistingSession && onContinue && (
              <button
                type="button"
                onClick={onContinue}
                disabled={isLoading}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: '0.5rem',
                  padding: '0.75rem',
                  background: 'rgba(255, 255, 255, 0.05)',
                  border: '1px solid var(--border-subtle)',
                  color: '#f8fafc',
                  borderRadius: '6px',
                  fontWeight: 600,
                  fontSize: '0.85rem',
                  cursor: 'pointer',
                }}
              >
                <RotateCcw size={16} />
                KAYITLI OTURUMU SÜRDÜR (CONTINUE)
              </button>
            )}

            <button
              type="button"
              onClick={onOpenMethodology}
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: '0.5rem',
                padding: '0.75rem',
                background: 'rgba(255, 255, 255, 0.02)',
                border: '1px solid var(--border-subtle)',
                color: '#34d399',
                borderRadius: '6px',
                fontWeight: 600,
                fontSize: '0.85rem',
                cursor: 'pointer',
              }}
            >
              <BookOpen size={16} />
              METODOLOJİ VE AKADEMİK SUNUM MODU &rarr;
            </button>
          </div>

          {/* Quick Demo Shortcuts for Presenter */}
          {onLaunchDemo && (
            <div
              style={{
                borderTop: '1px solid rgba(255, 255, 255, 0.08)',
                paddingTop: '0.85rem',
                display: 'flex',
                flexDirection: 'column',
                gap: '0.45rem',
              }}
            >
              <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', fontWeight: 600 }} className="font-mono">
                JÜRİ / DERS SUNUMU İÇİN HIZLI ATLAMALAR:
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '0.4rem' }}>
                <button
                  type="button"
                  onClick={() => onLaunchDemo('assembly')}
                  style={{
                    padding: '0.45rem',
                    background: 'rgba(239, 68, 68, 0.1)',
                    border: '1px solid rgba(239, 68, 68, 0.3)',
                    borderRadius: '4px',
                    color: '#fca5a5',
                    fontSize: '0.7rem',
                    fontWeight: 600,
                    cursor: 'pointer',
                  }}
                >
                  Sahte Sığınak
                </button>
                <button
                  type="button"
                  onClick={() => onLaunchDemo('archive')}
                  style={{
                    padding: '0.45rem',
                    background: 'rgba(56, 189, 248, 0.1)',
                    border: '1px solid rgba(56, 189, 248, 0.3)',
                    borderRadius: '4px',
                    color: '#7dd3fc',
                    fontSize: '0.7rem',
                    fontWeight: 600,
                    cursor: 'pointer',
                  }}
                >
                  Arşiv What-If
                </button>
                <button
                  type="button"
                  onClick={() => onLaunchDemo('control')}
                  style={{
                    padding: '0.45rem',
                    background: 'rgba(52, 211, 153, 0.1)',
                    border: '1px solid rgba(52, 211, 153, 0.3)',
                    borderRadius: '4px',
                    color: '#6ee7b7',
                    fontSize: '0.7rem',
                    fontWeight: 600,
                    cursor: 'pointer',
                  }}
                >
                  Kontrol Odası 0
                </button>
              </div>
            </div>
          )}
        </form>
      </div>
    </div>
  );
};
