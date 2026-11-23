import React, { useState } from 'react';
import { GameSession } from '../types/game';
import { sfx } from '../utils/sfx';
import {
  Heart,
  Zap,
  Package,
  FileText,
  Users,
  Compass,
  Clock,
  Cpu,
  Archive,
  Search,
  BookOpen,
  Activity,
  Volume2,
  VolumeX,
} from 'lucide-react';

interface HUDProps {
  session: GameSession;
  onOpenEden: () => void;
  onOpenInventory: () => void;
  onOpenEvidence: () => void;
  onOpenHistory: () => void;
  onOpenCharacters: () => void;
  onOpenMethodology: () => void;
}

export const HUD: React.FC<HUDProps> = ({
  session,
  onOpenEden,
  onOpenInventory,
  onOpenEvidence,
  onOpenHistory,
  onOpenCharacters,
  onOpenMethodology,
}) => {
  const [muted, setMuted] = useState<boolean>(sfx.isMuted());

  const handleToggleMute = () => {
    const nowEnabled = sfx.toggleMute();
    setMuted(!nowEnabled);
  };
  // Format simulated time: time_remaining_minutes -> "04:30:00"
  const hours = Math.floor(session.time_remaining_minutes / 60);
  const mins = session.time_remaining_minutes % 60;
  const timeFormatted = `${String(hours).padStart(2, '0')}:${String(mins).padStart(2, '0')}:00`;

  // Color helper for stat gauges
  const getStatColor = (value: number, reverse: boolean = false) => {
    if (reverse) {
      if (value >= 80) return 'var(--color-danger)';
      if (value >= 50) return 'var(--color-emergency)';
      return 'var(--color-success)';
    }
    if (value <= 25) return 'var(--color-danger)';
    if (value <= 55) return 'var(--color-emergency)';
    return 'var(--color-cyber)';
  };

  return (
    <aside
      className="glass-panel"
      style={{
        display: 'flex',
        flexDirection: 'column',
        gap: '1rem',
        padding: '1.25rem',
        width: '100%',
        maxWidth: '360px',
        height: 'calc(100vh - 2rem)',
        overflowY: 'auto',
        borderLeft: '1px solid var(--border-subtle)',
      }}
    >
      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '0.75rem' }}>
        <div>
          <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', letterSpacing: '0.1em' }} className="font-mono">
            AEGIS SIMULATION // 2039
          </div>
          <div style={{ fontSize: '1rem', fontWeight: 600, color: 'var(--text-primary)' }}>
            {session.player_name}
          </div>
        </div>
        <span className="badge badge-emergency">
          {session.status}
        </span>
      </div>

      {/* Clock banner */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          background: 'rgba(0, 0, 0, 0.4)',
          border: '1px solid var(--border-subtle)',
          padding: '0.65rem 0.85rem',
          borderRadius: '6px',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--color-emergency)' }}>
          <Clock size={16} />
          <span style={{ fontSize: '0.75rem', fontWeight: 500 }}>KALAN SİMÜLASYON SÜRESİ</span>
        </div>
        <span className="font-mono" style={{ fontSize: '1rem', fontWeight: 700, color: '#fef08a' }}>
          {timeFormatted}
        </span>
      </div>

      {/* Primary Vitals */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
        {/* Health */}
        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem', marginBottom: '0.25rem' }}>
            <span style={{ display: 'flex', alignItems: 'center', gap: '0.35rem', color: 'var(--text-secondary)' }}>
              <Heart size={14} color="#ef4444" /> SAĞLIK (HEALTH)
            </span>
            <span className="font-mono" style={{ fontWeight: 600 }}>{Math.round(session.health)}%</span>
          </div>
          <div className="gauge-track">
            <div
              className="gauge-fill"
              style={{
                width: `${session.health}%`,
                background: getStatColor(session.health),
              }}
            />
          </div>
        </div>

        {/* Stress (Reverse: high is bad) */}
        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem', marginBottom: '0.25rem' }}>
            <span style={{ display: 'flex', alignItems: 'center', gap: '0.35rem', color: 'var(--text-secondary)' }}>
              <Activity size={14} color="#f59e0b" /> STRES (STRESS)
            </span>
            <span className="font-mono" style={{ fontWeight: 600 }}>{Math.round(session.stress)}%</span>
          </div>
          <div className="gauge-track">
            <div
              className="gauge-fill"
              style={{
                width: `${session.stress}%`,
                background: getStatColor(session.stress, true),
              }}
            />
          </div>
        </div>

        {/* Energy */}
        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem', marginBottom: '0.25rem' }}>
            <span style={{ display: 'flex', alignItems: 'center', gap: '0.35rem', color: 'var(--text-secondary)' }}>
              <Zap size={14} color="#38bdf8" /> ENERJİ (ENERGY)
            </span>
            <span className="font-mono" style={{ fontWeight: 600 }}>{Math.round(session.energy)}%</span>
          </div>
          <div className="gauge-track">
            <div
              className="gauge-fill"
              style={{
                width: `${session.energy}%`,
                background: getStatColor(session.energy),
              }}
            />
          </div>
        </div>

        {/* Resources */}
        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem', marginBottom: '0.25rem' }}>
            <span style={{ display: 'flex', alignItems: 'center', gap: '0.35rem', color: 'var(--text-secondary)' }}>
              <Package size={14} color="#a855f7" /> KAYNAKLAR (RESOURCES)
            </span>
            <span className="font-mono" style={{ fontWeight: 600 }}>{Math.round(session.resources)}%</span>
          </div>
          <div className="gauge-track">
            <div
              className="gauge-fill"
              style={{
                width: `${session.resources}%`,
                background: getStatColor(session.resources),
              }}
            />
          </div>
        </div>

        {/* Information */}
        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem', marginBottom: '0.25rem' }}>
            <span style={{ display: 'flex', alignItems: 'center', gap: '0.35rem', color: 'var(--text-secondary)' }}>
              <FileText size={14} color="#10b981" /> BİLGİ KAZANIMI (INFO)
            </span>
            <span className="font-mono" style={{ fontWeight: 600 }}>{Math.round(session.information)}%</span>
          </div>
          <div className="gauge-track">
            <div
              className="gauge-fill"
              style={{
                width: `${session.information}%`,
                background: getStatColor(session.information),
              }}
            />
          </div>
        </div>

        {/* Group Cohesion */}
        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem', marginBottom: '0.25rem' }}>
            <span style={{ display: 'flex', alignItems: 'center', gap: '0.35rem', color: 'var(--text-secondary)' }}>
              <Users size={14} color="#60a5fa" /> GRUP BÜTÜNLÜĞÜ (COHESION)
            </span>
            <span className="font-mono" style={{ fontWeight: 600 }}>{Math.round(session.group_cohesion)}%</span>
          </div>
          <div className="gauge-track">
            <div
              className="gauge-fill"
              style={{
                width: `${session.group_cohesion}%`,
                background: getStatColor(session.group_cohesion),
              }}
            />
          </div>
        </div>

        {/* Zone Stability */}
        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem', marginBottom: '0.25rem' }}>
            <span style={{ display: 'flex', alignItems: 'center', gap: '0.35rem', color: 'var(--text-secondary)' }}>
              <Compass size={14} color="#f43f5e" /> BÖLGE KARARLILIĞI (STABILITY)
            </span>
            <span className="font-mono" style={{ fontWeight: 600 }}>{Math.round(session.zone_stability)}%</span>
          </div>
          <div className="gauge-track">
            <div
              className="gauge-fill"
              style={{
                width: `${session.zone_stability}%`,
                background: getStatColor(session.zone_stability),
              }}
            />
          </div>
        </div>
      </div>

      {/* Companion Summary Pill Bar */}
      <div
        onClick={onOpenCharacters}
        style={{
          cursor: 'pointer',
          padding: '0.6rem 0.8rem',
          background: 'rgba(255, 255, 255, 0.03)',
          border: '1px solid var(--border-subtle)',
          borderRadius: '6px',
        }}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.4rem' }}>
          <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }} className="font-mono">
            KATILIMCILAR (6/6)
          </span>
          <span style={{ fontSize: '0.65rem', color: 'var(--color-cyber)' }}>Ayrıntı &rarr;</span>
        </div>
        <div style={{ display: 'flex', gap: '0.3rem', flexWrap: 'wrap' }}>
          {session.characters.map((c) => (
            <span
              key={c.character_id}
              style={{
                fontSize: '0.7rem',
                padding: '0.15rem 0.4rem',
                borderRadius: '3px',
                background: !c.alive
                  ? 'rgba(239, 68, 68, 0.2)'
                  : c.injured
                  ? 'rgba(245, 158, 11, 0.2)'
                  : 'rgba(16, 185, 129, 0.15)',
                color: !c.alive ? '#f87171' : c.injured ? '#fbbf24' : '#34d399',
                border: '1px solid currentColor',
              }}
              className="font-mono"
            >
              {c.name}
            </span>
          ))}
        </div>
      </div>

      {/* Primary DSS & Game System Controls */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', marginTop: 'auto' }}>
        {/* EDEN ANALYSIS Button (Dominant Call to Action) */}
        <button
          onClick={onOpenEden}
          className="pulse-glow"
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            gap: '0.5rem',
            padding: '0.75rem 1rem',
            background: 'linear-gradient(135deg, #0284c7 0%, #0369a1 100%)',
            color: '#ffffff',
            borderRadius: '6px',
            fontWeight: 600,
            fontSize: '0.85rem',
            letterSpacing: '0.05em',
            boxShadow: '0 4px 14px rgba(2, 132, 199, 0.4)',
            cursor: 'pointer',
          }}
        >
          <Cpu size={18} />
          EDEN KARAR DESTEK // ANALYSIS
        </button>

        {/* Evidence & Bayes */}
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem' }}>
          <button
            onClick={onOpenEvidence}
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '0.4rem',
              padding: '0.55rem',
              background: 'rgba(255, 255, 255, 0.05)',
              border: '1px solid var(--border-subtle)',
              color: 'var(--text-primary)',
              borderRadius: '6px',
              fontSize: '0.75rem',
              cursor: 'pointer',
            }}
          >
            <Search size={14} color="#38bdf8" />
            KANITLAR ({session.evidence.length})
          </button>

          <button
            onClick={onOpenInventory}
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '0.4rem',
              padding: '0.55rem',
              background: 'rgba(255, 255, 255, 0.05)',
              border: '1px solid var(--border-subtle)',
              color: 'var(--text-primary)',
              borderRadius: '6px',
              fontSize: '0.75rem',
              cursor: 'pointer',
            }}
          >
            <Package size={14} color="#fbbf24" />
            ENVANTER ({session.items.length})
          </button>
        </div>

        {/* Decision History & What-if */}
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem' }}>
          <button
            onClick={onOpenHistory}
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '0.4rem',
              padding: '0.55rem',
              background: 'rgba(255, 255, 255, 0.05)',
              border: '1px solid var(--border-subtle)',
              color: 'var(--text-primary)',
              borderRadius: '6px',
              fontSize: '0.75rem',
              cursor: 'pointer',
            }}
          >
            <Archive size={14} color="#a855f7" />
            KARAR GEÇMİŞİ
          </button>

          <button
            onClick={onOpenMethodology}
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '0.4rem',
              padding: '0.55rem',
              background: 'rgba(255, 255, 255, 0.05)',
              border: '1px solid var(--border-subtle)',
              color: 'var(--text-primary)',
              borderRadius: '6px',
              fontSize: '0.75rem',
              cursor: 'pointer',
            }}
          >
            <BookOpen size={14} color="#34d399" />
            METODOLOJİ
          </button>
        </div>

        {/* Keyboard Shortcut Hints & Audio Toggle */}
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            paddingTop: '0.4rem',
            borderTop: '1px solid rgba(255,255,255,0.06)',
            fontSize: '0.65rem',
            color: 'var(--text-muted)',
          }}
          className="font-mono"
        >
          <span>Kısayollar: [1-4] Seç • [E] EDEN • [I] Envanter • [H] Geçmiş • [Esc] Kapat</span>
          <button
            onClick={handleToggleMute}
            title={muted ? 'Sesi Aç' : 'Sesi Kapat'}
            style={{
              display: 'flex',
              alignItems: 'center',
              padding: '0.3rem',
              color: muted ? 'var(--text-muted)' : 'var(--color-cyber)',
              cursor: 'pointer',
              borderRadius: '4px',
              flexShrink: 0,
            }}
          >
            {muted ? <VolumeX size={14} /> : <Volume2 size={14} />}
          </button>
        </div>
      </div>
    </aside>
  );
};
