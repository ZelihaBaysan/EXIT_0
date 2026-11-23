import React from 'react';
import { InventoryItem } from '../types/game';
import { Package, X, Key, Radio, Battery, FileText, Flashlight, PlusCircle } from 'lucide-react';

interface InventoryPanelProps {
  isOpen: boolean;
  onClose: () => void;
  items: InventoryItem[];
}

export const InventoryPanel: React.FC<InventoryPanelProps> = ({ isOpen, onClose, items }) => {
  if (!isOpen) return null;

  const getItemIcon = (code: string) => {
    switch (code) {
      case 'flashlight': return <Flashlight size={20} color="#fbbf24" />;
      case 'first_aid_kit': return <PlusCircle size={20} color="#ef4444" />;
      case 'access_card':
      case 'admin_card': return <Key size={20} color="#38bdf8" />;
      case 'evacuation_map_fragment': return <FileText size={20} color="#34d399" />;
      case 'radio': return <Radio size={20} color="#a855f7" />;
      case 'battery_pack': return <Battery size={20} color="#eab308" />;
      case 'maintenance_key': return <Key size={20} color="#f97316" />;
      default: return <Package size={20} color="#94a3b8" />;
    }
  };

  return (
    <div
      style={{
        position: 'fixed',
        inset: 0,
        backgroundColor: 'rgba(0, 0, 0, 0.75)',
        backdropFilter: 'blur(8px)',
        zIndex: 1000,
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
          maxWidth: '680px',
          maxHeight: '90vh',
          overflowY: 'auto',
          padding: '1.75rem',
          display: 'flex',
          flexDirection: 'column',
          gap: '1.25rem',
          border: '1px solid rgba(251, 191, 36, 0.4)',
        }}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <Package size={20} color="#fbbf24" />
            <h2 style={{ fontSize: '1.2rem', fontWeight: 700, color: 'var(--text-primary)' }} className="font-mono">
              ENVANTER // EŞYALAR VE EKİPMAN
            </h2>
          </div>
          <button onClick={onClose} style={{ padding: '0.4rem', color: 'var(--text-muted)', cursor: 'pointer' }}>
            <X size={20} />
          </button>
        </div>

        {items.length === 0 ? (
          <div style={{ textAlign: 'center', padding: '2.5rem', color: 'var(--text-muted)', fontSize: '0.85rem' }} className="font-mono">
            Çantanız şu anda boş. Sahnelerdeki arama ve inceleme kararlarıyla ekipman toplayabilirsiniz.
          </div>
        ) : (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '0.75rem' }}>
            {items.map((item) => (
              <div
                key={item.code}
                style={{
                  background: 'rgba(255, 255, 255, 0.03)',
                  border: '1px solid var(--border-subtle)',
                  padding: '0.85rem',
                  borderRadius: '6px',
                  display: 'flex',
                  gap: '0.75rem',
                  alignItems: 'flex-start',
                }}
              >
                <div
                  style={{
                    padding: '0.6rem',
                    background: 'rgba(0, 0, 0, 0.3)',
                    borderRadius: '6px',
                    border: '1px solid var(--border-subtle)',
                  }}
                >
                  {getItemIcon(item.code)}
                </div>
                <div style={{ flex: 1 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <span style={{ fontWeight: 600, color: '#f8fafc', fontSize: '0.9rem' }}>
                      {item.name}
                    </span>
                    <span className="badge badge-emergency" style={{ fontSize: '0.65rem' }}>
                      x{item.quantity}
                    </span>
                  </div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginTop: '0.25rem', lineHeight: 1.4 }}>
                    {item.description}
                  </div>
                </div>
              </div>
            ))}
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
