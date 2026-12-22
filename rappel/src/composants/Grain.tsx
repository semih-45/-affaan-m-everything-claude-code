import { useLayoutEffect, useRef } from "react";
import {
  AbsoluteFill,
  random,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { GRAIN, REPERES } from "../config";

const COTE = 512;
let tuile: HTMLCanvasElement | null = null;

/** Un carré de bruit, toujours le même : moitié clair, moitié sombre. */
const creerTuile = () => {
  const toile = document.createElement("canvas");
  toile.width = COTE;
  toile.height = COTE;
  const ctx = toile.getContext("2d");
  if (!ctx) return toile;
  const image = ctx.createImageData(COTE, COTE);
  let graine = 20260;
  const alea = () => {
    graine = (graine + 0x6d2b79f5) | 0;
    let a = Math.imul(graine ^ (graine >>> 15), 1 | graine);
    a = (a + Math.imul(a ^ (a >>> 7), 61 | a)) ^ a;
    return ((a ^ (a >>> 14)) >>> 0) / 4294967296;
  };
  for (let i = 0; i < image.data.length; i += 4) {
    const v = alea() + alea() - 1;
    image.data.fill(v > 0 ? 255 : 0, i, i + 3);
    image.data[i + 3] = Math.round(Math.abs(v) * GRAIN);
  }
  ctx.putImageData(image, 0, 0);
  return toile;
};

/**
 * Grain presque invisible, posé sur toute l'image : il casse les bandes que
 * l'encodage vidéo laisse dans les dégradés sombres. Absent du noir complet.
 */
export const Grain: React.FC = () => {
  const toile = useRef<HTMLCanvasElement>(null);
  const image = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const t = image / fps;
  const noir = t >= REPERES.fin.noir && t < REPERES.fin.lumiere;

  useLayoutEffect(() => {
    const ctx = toile.current?.getContext("2d");
    if (!ctx) return;
    tuile ??= creerTuile();
    ctx.clearRect(0, 0, width, height);
    if (noir) return;
    const dx = Math.floor(random(`grain-x-${image}`) * COTE);
    const dy = Math.floor(random(`grain-y-${image}`) * COTE);
    for (let x = -dx; x < width; x += COTE) {
      for (let y = -dy; y < height; y += COTE) ctx.drawImage(tuile, x, y);
    }
  }, [image, noir, width, height]);

  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <canvas ref={toile} width={width} height={height} />
    </AbsoluteFill>
  );
};
