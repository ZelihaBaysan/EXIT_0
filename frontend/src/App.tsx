import React, { useState, useEffect } from 'react';
import { GameSession } from './types/game';
import { api } from './api/client';
import { StartScreen } from './components/StartScreen';
import { GamePage } from './pages/GamePage';
import { MethodologyPage } from './pages/MethodologyPage';
import { GlitchOverlay } from './components/GlitchOverlay';
import './styles/index.css';
import './styles/environments.css';
import './styles/glitch.css';

const SESSION_STORAGE_KEY = 'exit0_session_id';

export const App: React.FC = () => {
  const [activeSession, setActiveSession] = useState<GameSession | null>(null);
  const [view, setView] = useState<'START' | 'GAME' | 'METHODOLOGY'>('START');
  const [hasExistingSession, setHasExistingSession] = useState<boolean>(false);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  // Check existing session in localStorage on boot
  useEffect(() => {
    const savedId = localStorage.getItem(SESSION_STORAGE_KEY);
    if (savedId) {
      setHasExistingSession(true);
    }
  }, []);

  const handleStartNew = async (playerName: string, alpha: number) => {
    setLoading(true);
    setError(null);
    try {
      const session = await api.createSession(playerName, alpha);
      localStorage.setItem(SESSION_STORAGE_KEY, session.id);
      setActiveSession(session);
      setHasExistingSession(true);
      setView('GAME');
    } catch (err: any) {
      setError(err.message || 'Oturum oluşturulamadı. Lütfen sunucunun (FastAPI) çalıştığından emin olun.');
    } finally {
      setLoading(false);
    }
  };

  const handleContinue = async () => {
    const savedId = localStorage.getItem(SESSION_STORAGE_KEY);
    if (!savedId) return;

    setLoading(true);
    setError(null);
    try {
      const session = await api.getSession(savedId);
      setActiveSession(session);
      setView('GAME');
    } catch (err: any) {
      setError('Önceki oturum yüklenemedi. Yeni bir oturum başlatılıyor...');
      localStorage.removeItem(SESSION_STORAGE_KEY);
      setHasExistingSession(false);
    } finally {
      setLoading(false);
    }
  };

  const handleRestartSession = () => {
    localStorage.removeItem(SESSION_STORAGE_KEY);
    setActiveSession(null);
    setHasExistingSession(false);
    setView('START');
  };

  const handleLaunchDemo = async (scenario: string) => {
    setLoading(true);
    setError(null);
    try {
      const session = await api.createDemoSession(scenario);
      localStorage.setItem(SESSION_STORAGE_KEY, session.id);
      setActiveSession(session);
      setHasExistingSession(true);
      setView('GAME');
    } catch (err: any) {
      setError(err.message || 'Demo oturumu başlatılamadı. FastAPI sunucusunu kontrol ediniz.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ position: 'relative', minHeight: '100vh', backgroundColor: 'var(--bg-primary)' }}>
      <GlitchOverlay />

      {error && (
        <div
          style={{
            position: 'fixed',
            top: '1rem',
            left: '50%',
            transform: 'translateX(-50%)',
            background: 'rgba(239, 68, 68, 0.9)',
            color: '#ffffff',
            padding: '0.75rem 1.5rem',
            borderRadius: '6px',
            fontSize: '0.85rem',
            fontWeight: 600,
            zIndex: 9999,
            boxShadow: '0 4px 15px rgba(0,0,0,0.5)',
          }}
        >
          {error}
        </div>
      )}

      {view === 'START' && (
        <StartScreen
          onStartNew={handleStartNew}
          onContinue={handleContinue}
          hasExistingSession={hasExistingSession}
          onOpenMethodology={() => setView('METHODOLOGY')}
          onLaunchDemo={handleLaunchDemo}
          isLoading={loading}
        />
      )}

      {view === 'GAME' && activeSession && (
        <GamePage
          initialSession={activeSession}
          onOpenMethodology={() => setView('METHODOLOGY')}
          onRestartSession={handleRestartSession}
        />
      )}

      {view === 'METHODOLOGY' && (
        <MethodologyPage
          onBackToGame={() => {
            if (activeSession) {
              setView('GAME');
            } else {
              setView('START');
            }
          }}
          onLaunchDemo={handleLaunchDemo}
        />
      )}
    </div>
  );
};

export default App;
