import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

/** Temps courant de la vidéo, en secondes. */
export const useTemps = () => {
  const image = useCurrentFrame();
  const { fps } = useVideoConfig();
  return image / fps;
};

export const DOUX = Easing.bezier(0.22, 1, 0.36, 1); // arrive vite, se pose doucement
export const LISSE = Easing.bezier(0.45, 0, 0.55, 1); // part et arrive en douceur
export const LENT_AU_DEPART = Easing.bezier(0.55, 0, 0.85, 0.4);
export const LINEAIRE = Easing.linear;

/** Progression de 0 à 1 à partir de `debut`, pendant `duree` secondes. */
export const prog = (
  t: number,
  debut: number,
  duree: number,
  easing: (n: number) => number = LINEAIRE,
) =>
  interpolate(t, [debut, debut + duree], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing,
  });

export const melange = (a: number, b: number, p: number) => a + (b - a) * p;

/** Zoom perçu comme régulier (la vitesse ne change pas quand l'image grossit). */
export const zoom = (a: number, b: number, p: number) => a * Math.pow(b / a, p);

/** Respiration lente et décalée, entre -1 et 1. */
export const onde = (t: number, periode: number, phase = 0) =>
  Math.sin((t / periode + phase) * Math.PI * 2);
