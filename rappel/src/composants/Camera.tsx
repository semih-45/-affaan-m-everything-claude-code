import { AbsoluteFill } from "remotion";

export type Vue = {
  zoom: number;
  /** Point du décor visé par la caméra */
  x?: number;
  y?: number;
  /** Endroit de l'écran où ce point apparaît */
  ecranX?: number;
  ecranY?: number;
};

/**
 * Tout le décor est dessiné en vectoriel dans un seul SVG : le mouvement est
 * calculé au sous-pixel, donc sans saccade même pour un zoom très lent.
 */
export const Camera: React.FC<Vue & { children: React.ReactNode }> = ({
  zoom,
  x = 0,
  y = 0,
  ecranX = 540,
  ecranY = 930,
  children,
}) => (
  <AbsoluteFill>
    <svg width="1080" height="1920" viewBox="0 0 1080 1920">
      <g
        transform={`translate(${ecranX} ${ecranY}) scale(${zoom}) translate(${-x} ${-y})`}
      >
        {children}
      </g>
    </svg>
  </AbsoluteFill>
);
