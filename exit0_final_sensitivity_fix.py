"""EXIT_0 final TOPSIS duyarlılık düzeltmesi (yerel, güvenli, otomatik yedekli).

Çalıştırma: python exit0_final_sensitivity_fix.py
Bu dosyayı backend/ ve frontend/ dizinlerinin bulunduğu proje ana klasörüne koyun.
"""
from __future__ import annotations

from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parent

TARGETS = {
    'eden': ROOT / 'frontend/src/components/EdenPanel.tsx',
    'panel': ROOT / 'frontend/src/components/SensitivityPanel.tsx',
    'game': ROOT / 'frontend/src/pages/GamePage.tsx',
    'backend': ROOT / 'backend/app/routers/analysis.py',
    'test': ROOT / 'backend/tests/test_game_logic_fixes.py',
}


def once(src: str, old: str, new: str, label: str) -> str:
    count = src.count(old)
    if count != 1:
        raise ValueError(f'{label}: Beklenen kod bulunamadı veya birden çok var (eşleşme={count}). Dosya değiştirilmedi.')
    return src.replace(old, new, 1)


def patch_eden(s: str) -> str:
    s = once(s,
        "{analysis.method === 'TOPSIS' ? (",
        "{(analysis.method === 'TOPSIS' || analysis.method === 'FINAL_TOPSIS') ? (",
        'EdenPanel FINAL_TOPSIS butonu')
    s = once(s,
        'KRİTER AĞIRLIKLARI (AHP ÖNCELİKLERİ)',
        "{analysis.method === 'FINAL_TOPSIS' ? 'KRİTER AĞIRLIKLARI (FİNAL)' : 'KRİTER AĞIRLIKLARI (AHP ÖNCELİKLERİ)'}",
        'EdenPanel kriter başlığı')
    return s


def patch_game(s: str) -> str:
    return once(s,
        '        sceneId={scene.id}\n      />\n\n      <CharacterStatus',
        '        sceneId={scene.id}\n        method={analysis?.method ?? scene.decision_method}\n      />\n\n      <CharacterStatus',
        'GamePage sensitivity method prop')


def patch_panel(s: str) -> str:
    s = once(s,
        "import React, { useState, useEffect } from 'react';",
        "import React, { useState, useEffect, useMemo, useCallback, useRef } from 'react';",
        'SensitivityPanel React Hooks import')
    s = once(s,
        '  sceneId: string;\n  initialWeights?: Record<string, number>;\n',
        '  sceneId: string;\n  method?: string;\n  initialWeights?: Record<string, number>;\n',
        'SensitivityPanel method prop type')
    s = once(s,
        '  sessionId,\n  sceneId,\n  initialWeights,\n',
        '  sessionId,\n  sceneId,\n  method,\n  initialWeights,\n',
        'SensitivityPanel method argument')
    s = once(s,
        '  if (!isOpen) return null;\n\n',
        '',
        'SensitivityPanel early return removal')

    original_weights = '''  const defaultWeights: Record<string, number> = initialWeights || {
    safety: 0.314,
    information_gain: 0.176,
    resource_preservation: 0.097,
    group_cohesion: 0.149,
    time_efficiency: 0.064,
    threat_exposure: 0.200,
  };
'''
    replacement_weights = '''  const isFinalTopsis = method === 'FINAL_TOPSIS' || sceneId === 'control_final_dss_02';

  const defaultWeights = useMemo<Record<string, number>>(() => {
    const base = isFinalTopsis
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
    return { ...(isCompatible ? initialWeights : base) };
  }, [isFinalTopsis, initialWeights]);
'''
    s = once(s, original_weights, replacement_weights, 'SensitivityPanel ağırlıklar')
    s = once(s,
        "    threat_exposure: 'Tehdit Maruziyeti (Threat - COST)',\n",
        """    threat_exposure: 'Tehdit Maruziyeti (Threat - COST)',
    survival: 'Hayatta Kalma (Survival)',
    group_preservation: 'Grubu Koruma (Group Preservation)',
    identity_certainty: 'Kimlik Kesinliği (Identity Certainty)',
    system_stability: 'Sistem Kararlılığı (System Stability)',
    ethical_cost: 'Etik Maliyet (COST)',
    failure_risk: 'Başarısızlık Riski (COST)',
""",
        'SensitivityPanel final kriter adları')

    start = s.find('  const runAnalysis = async (currentWeights: Record<string, number>) => {')
    finish = s.find('  const handleSliderChange = (criterionKey: string, newValue: number) => {', start)
    if start < 0 or finish < 0:
        raise ValueError('SensitivityPanel: analiz ve effect bloğu tanınmadı.')
    new_functions = '''  // Out-of-order responses must never overwrite the newest slider result.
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

'''
    s = s[:start] + new_functions + s[finish:]
    s = once(s,
        '  const sumWeights = Object.values(weights).reduce((a, b) => a + b, 0);\n\n  return (',
        '  const sumWeights = Object.values(weights).reduce((a, b) => a + b, 0);\n\n  if (!isOpen) return null;\n\n  return (',
        'SensitivityPanel safe early return')
    s = once(s,
        'Varsayılan AHP Ağırlıklarına Sıfırla',
        "{isFinalTopsis ? 'Varsayılan Final Ağırlıklarına Sıfırla' : 'Varsayılan AHP Ağırlıklarına Sıfırla'}",
        'SensitivityPanel reset button')
    return s


def patch_backend(s: str) -> str:
    s = once(s,
        '    is_final_topsis = scene.decision_method == "FINAL_TOPSIS"\n\n    # Alternatives list with criteria',
        '''    is_final_topsis = scene.decision_method == "FINAL_TOPSIS"
    if scene.decision_method not in ("TOPSIS", "FINAL_TOPSIS"):
        raise HTTPException(status_code=400, detail="Bu sahne için TOPSIS duyarlılık analizi uygulanamaz.")

    # Same availability rules as the actual EDEN recommendation.
    choices_eval = StoryEngine.evaluate_choices_for_scene(db, scene, session)
    unlocked_choice_ids = {
        entry["choice_obj"].id for entry in choices_eval if entry["is_available"]
    }

    # Alternatives list with criteria''',
        'Backend sensitivity availability setup')
    s = once(s,
        '    alts = []\n    for ch in scene.choices:\n        if is_final_topsis:',
        '    alts = []\n    for ch in scene.choices:\n        if ch.id not in unlocked_choice_ids:\n            continue\n        if is_final_topsis:',
        'Backend sensitivity locked choice exclusion')
    return s


def patch_tests(s: str) -> str:
    s = once(s,
        '    assert len(data["original_ranking"]) == 5, "Should have 5 final alternatives"\n    assert len(data["modified_ranking"]) == 5',
        '''    # Fresh session lacks the evidence/flags needed to unlock True Ending.
    # EDEN and sensitivity must evaluate the same 4 available final choices.
    assert len(data["original_ranking"]) == 4
    assert len(data["modified_ranking"]) == 4
    assert "choice_ending_true" not in [r["choice_id"] for r in data["original_ranking"]]
    assert "choice_ending_true" not in [r["choice_id"] for r in data["modified_ranking"]]''',
        'Sensitivity test locked choice assertion')
    return s


PATCHERS = {
    'eden': patch_eden,
    'panel': patch_panel,
    'game': patch_game,
    'backend': patch_backend,
    'test': patch_tests,
}


def main() -> int:
    print('EXIT_0 // FINAL TOPSIS DUYARLILIK DÜZELTMESİ')
    for key, path in TARGETS.items():
        if not path.is_file():
            print(f'HATA: Bulunamayan dosya: {path}')
            print('Betik backend/ ve frontend/ klasörlerinin bulunduğu ana klasörde olmalı.')
            return 1

    # Preflight: do not modify any project file unless EVERY patch succeeds.
    patched = {}
    try:
        for key, path in TARGETS.items():
            original = path.read_text(encoding='utf-8')
            modified = PATCHERS[key](original)
            if original == modified:
                raise ValueError(f'{path}: Değişiklik yapılmadı.')
            patched[path] = modified
    except (ValueError, OSError) as exc:
        print(f'GÜVENLİ DURDURMA: {exc}')
        print('Hiçbir dosya değiştirilmedi. Bu düzeltme daha önce uygulanmış veya yerel sürüm farklı olabilir.')
        return 1

    # Keep a backup for each file, then write atomically for each target.
    for path, modified in patched.items():
        backup = path.with_suffix(path.suffix + '.before-final-topsis.bak')
        if not backup.exists():
            shutil.copy2(path, backup)
        temp = path.with_suffix(path.suffix + '.exit0-tmp')
        temp.write_text(modified, encoding='utf-8')
        temp.replace(path)
        print('GÜNCELLENDİ:', path.relative_to(ROOT))
        print('  YEDEK:', backup.name)

    print('\nTamamlandı. Şimdi frontend/ klasöründe npm run build, backend/ klasöründe python -m pytest çalıştır.')
    print('Bu betik git commit/push yapmaz, veritabanına dokunmaz.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
