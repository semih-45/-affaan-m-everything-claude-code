import { AbsoluteFill } from "remotion";
import { TRANSITION } from "../config";
import { LISSE, prog, useTemps } from "../lib/anim";

/**
 * Fondu flou entre deux scènes : la scène qui sort se floute pendant que la
 * suivante apparaît par-dessus en redevenant nette.
 */
export const FonduFlou: React.FC<{
  debut: number;
  fin: number;
  premiere?: boolean;
  derniere?: boolean;
  children: React.ReactNode;
}> = ({ debut, fin, premiere, derniere, children }) => {
  const t = useTemps();
  const demi = TRANSITION.duree / 2;
  const entree = premiere ? 1 : prog(t, debut - demi, TRANSITION.duree, LISSE);
  const sortie = derniere ? 0 : prog(t, fin - demi, TRANSITION.duree, LISSE);
  const flou = Math.max(1 - entree, sortie) * TRANSITION.flou;
  return (
    <AbsoluteFill
      style={{
        opacity: entree,
        filter: flou > 0.05 ? `blur(${flou.toFixed(2)}px)` : undefined,
      }}
    >
      {children}
    </AbsoluteFill>
  );
};
