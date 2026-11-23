import React from 'react';

interface GlitchOverlayProps {
  isFlickering?: boolean;
}

export const GlitchOverlay: React.FC<GlitchOverlayProps> = ({ isFlickering = false }) => {
  return (
    <>
      <div className={`crt-overlay ${isFlickering ? 'screen-flicker' : ''}`} />
      <div className="crt-vignette" />
    </>
  );
};
