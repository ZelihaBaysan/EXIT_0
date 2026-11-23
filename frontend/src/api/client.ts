import {
  GameSession,
  Scene,
  DecisionResponse,
  AnalysisResponse,
  WhatIfResponse,
  SensitivityResponse,
  AHPResponse,
  FinalReportResponse,
  DecisionLog,
} from '../types/game';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const url = `${API_BASE}${path}`;
  const response = await fetch(url, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  });

  if (!response.ok) {
    let errorDetail = 'Sunucu hatası oluştu.';
    try {
      const errJson = await response.json();
      errorDetail = errJson.detail || errorDetail;
    } catch {
      errorDetail = `${response.status} ${response.statusText}`;
    }
    throw new Error(errorDetail);
  }

  return response.json();
}

export const api = {
  checkHealth: () => request<{ status: string; system: string }>('/api/health'),

  createSession: (playerName: string = 'Subject 07', riskAlpha: number = 0.5) =>
    request<GameSession>('/api/sessions', {
      method: 'POST',
      body: JSON.stringify({
        player_name: playerName,
        risk_attitude_alpha: riskAlpha,
      }),
    }),

  createDemoSession: (scenario: string) =>
    request<GameSession>(`/api/sessions/demo/${scenario}`, {
      method: 'POST',
    }),

  getSession: (sessionId: string) =>
    request<GameSession>(`/api/sessions/${sessionId}`),

  getCurrentScene: (sessionId: string) =>
    request<Scene>(`/api/sessions/${sessionId}/scene`),

  makeDecision: (sessionId: string, choiceId: string) =>
    request<DecisionResponse>(`/api/sessions/${sessionId}/decision`, {
      method: 'POST',
      body: JSON.stringify({ choice_id: choiceId }),
    }),

  getAnalysis: (sessionId: string) =>
    request<AnalysisResponse>(`/api/sessions/${sessionId}/analysis`),

  runWhatIf: (sessionId: string, decisionLogId: number, alternateChoiceId: string) =>
    request<WhatIfResponse>(`/api/sessions/${sessionId}/what-if`, {
      method: 'POST',
      body: JSON.stringify({
        decision_log_id: decisionLogId,
        alternate_choice_id: alternateChoiceId,
      }),
    }),

  runSensitivity: (sessionId: string, sceneId: string, weights: Record<string, number>) =>
    request<SensitivityResponse>(`/api/sessions/${sessionId}/sensitivity`, {
      method: 'POST',
      body: JSON.stringify({
        scene_id: sceneId,
        criterion_weights: weights,
      }),
    }),

  getAHP: () => request<AHPResponse>('/api/methodology/ahp'),

  calculateAHP: (matrix: number[][]) =>
    request<AHPResponse>('/api/methodology/ahp/calculate', {
      method: 'POST',
      body: JSON.stringify({ matrix }),
    }),

  getSceneTopsisDetails: (sceneId: string) =>
    request<Record<string, any>>(`/api/methodology/scenes/${sceneId}/topsis-details`),

  getEvidence: (sessionId: string) =>
    request<{
      session_id: string;
      evidence: Array<{ code: string; title: string; description: string; discovered_at_scene?: string }>;
      threat_hypothesis_posterior: Record<string, number>;
    }>(`/api/sessions/${sessionId}/evidence`),

  getInventory: (sessionId: string) =>
    request<{ session_id: string; items: Array<{ code: string; name: string; description: string; quantity: number }> }>(
      `/api/sessions/${sessionId}/inventory`
    ),

  getDecisionHistory: (sessionId: string) =>
    request<{ session_id: string; logs: DecisionLog[] }>(`/api/sessions/${sessionId}/history`),

  getFinalReport: (sessionId: string) =>
    request<FinalReportResponse>(`/api/sessions/${sessionId}/final-report`),
};
