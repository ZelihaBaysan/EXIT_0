import React from 'react';
import { Scene, Choice } from '../types/game';
import { DialogueBox } from './DialogueBox';
import { ChoiceList } from './ChoiceList';

interface SceneViewProps {
  scene: Scene;
  lastOutcome?: string | null;
  recommendedChoiceId?: string | null;
  onSelectChoice: (choiceId: string) => void;
  isLoading?: boolean;
}

export const SceneView: React.FC<SceneViewProps> = ({
  scene,
  lastOutcome,
  recommendedChoiceId,
  onSelectChoice,
  isLoading = false,
}) => {
  return (
    <div
      style={{
        position: 'relative',
        flex: 1,
        minHeight: 'calc(100vh - 2rem)',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'space-between',
        padding: '1.5rem',
        borderRadius: '8px',
        overflow: 'hidden',
        border: '1px solid var(--border-subtle)',
      }}
    >
      {/* Background procedural environment */}
      <div className={`scene-environment ${scene.background_key || 'env-orientation'}`} />

      {/* Main Narrative Content */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem', width: '100%', maxWidth: '820px', margin: '0 auto', zIndex: 1 }}>
        <DialogueBox scene={scene} lastOutcome={lastOutcome} />
        <ChoiceList
          choices={scene.choices}
          recommendedChoiceId={recommendedChoiceId}
          onSelectChoice={onSelectChoice}
          isLoading={isLoading}
        />
      </div>
    </div>
  );
};
