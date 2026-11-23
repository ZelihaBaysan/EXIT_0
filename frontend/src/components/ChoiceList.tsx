import React from 'react';
import { Choice } from '../types/game';
import { Lock, ArrowRight, ShieldAlert } from 'lucide-react';

interface ChoiceListProps {
  choices: Choice[];
  recommendedChoiceId?: string | null;
  onSelectChoice: (choiceId: string) => void;
  isLoading?: boolean;
}

export const ChoiceList: React.FC<ChoiceListProps> = ({
  choices,
  recommendedChoiceId,
  onSelectChoice,
  isLoading = false,
}) => {
  if (!choices || choices.length === 0) {
    return (
      <div
        className="glass-panel"
        style={{
          padding: '1.5rem',
          textAlign: 'center',
          color: 'var(--text-muted)',
          fontFamily: 'var(--font-mono)',
        }}
      >
        Bu sahne için kullanılabilir aktif karar alternatifi bulunmamaktadır.
      </div>
    );
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', position: 'relative', zIndex: 1 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0 0.25rem' }}>
        <span style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)', letterSpacing: '0.08em' }} className="font-mono">
          MEVCUT KARAR ALTERNATİFLERİ ({choices.length})
        </span>
        {recommendedChoiceId && (
          <span style={{ fontSize: '0.7rem', color: '#38bdf8' }} className="font-mono">
            ★ EDEN analizi hazırdır
          </span>
        )}
      </div>

      {choices.map((choice, index) => {
        const isRecommended = choice.id === recommendedChoiceId;
        const isLocked = !choice.is_available;

        return (
          <button
            key={choice.id}
            disabled={isLocked || isLoading}
            onClick={() => onSelectChoice(choice.id)}
            style={{
              display: 'flex',
              flexDirection: 'column',
              gap: '0.35rem',
              padding: '1rem 1.25rem',
              textAlign: 'left',
              borderRadius: '8px',
              position: 'relative',
              background: isRecommended
                ? 'rgba(14, 165, 233, 0.08)'
                : isLocked
                ? 'rgba(0, 0, 0, 0.3)'
                : 'rgba(22, 29, 40, 0.85)',
              border: isRecommended
                ? '1px solid rgba(56, 189, 248, 0.5)'
                : isLocked
                ? '1px dashed rgba(255, 255, 255, 0.1)'
                : '1px solid var(--border-subtle)',
              boxShadow: isRecommended
                ? '0 0 16px rgba(14, 165, 233, 0.2)'
                : 'none',
              opacity: isLocked ? 0.5 : 1,
              cursor: isLocked || isLoading ? 'not-allowed' : 'pointer',
              transition: 'all 0.2s ease',
            }}
            onMouseEnter={(e) => {
              if (!isLocked && !isLoading) {
                e.currentTarget.style.borderColor = 'var(--color-cyber)';
                e.currentTarget.style.transform = 'translateY(-1px)';
              }
            }}
            onMouseLeave={(e) => {
              if (!isLocked && !isLoading) {
                e.currentTarget.style.borderColor = isRecommended
                  ? 'rgba(56, 189, 248, 0.5)'
                  : 'var(--border-subtle)';
                e.currentTarget.style.transform = 'translateY(0)';
              }
            }}
          >
            {/* Top row: Label & Indicators */}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '0.75rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', flex: 1 }}>
                <span
                  style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    width: '24px',
                    height: '24px',
                    borderRadius: '4px',
                    background: isRecommended ? '#0284c7' : 'rgba(255, 255, 255, 0.06)',
                    color: isRecommended ? '#ffffff' : 'var(--text-secondary)',
                    fontWeight: 700,
                    fontSize: '0.75rem',
                  }}
                  className="font-mono"
                >
                  {String.fromCharCode(65 + index)}
                </span>
                <span style={{ fontSize: '0.95rem', fontWeight: 600, color: 'var(--text-primary)' }}>
                  {choice.label}
                </span>
              </div>

              {/* Status Badges */}
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', flexShrink: 0 }}>
                {isRecommended && (
                  <span
                    className="badge badge-cyan"
                    style={{ fontSize: '0.65rem', padding: '0.15rem 0.4rem' }}
                  >
                    ★ EDEN ÖNERİSİ
                  </span>
                )}
                {isLocked ? (
                  <span style={{ display: 'flex', alignItems: 'center', gap: '0.2rem', color: '#f87171', fontSize: '0.75rem' }}>
                    <Lock size={14} /> KİLİTLİ
                  </span>
                ) : (
                  <ArrowRight size={16} color="var(--text-muted)" />
                )}
              </div>
            </div>

            {/* Description */}
            {choice.description && (
              <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', paddingLeft: '2rem' }}>
                {choice.description}
              </div>
            )}

            {/* Lock Reason if locked */}
            {isLocked && choice.lock_reason && (
              <div
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.35rem',
                  fontSize: '0.75rem',
                  color: '#f87171',
                  marginTop: '0.25rem',
                  paddingLeft: '2rem',
                }}
              >
                <ShieldAlert size={12} />
                <span>Gereksinim: {choice.lock_reason}</span>
              </div>
            )}
          </button>
        );
      })}
    </div>
  );
};
