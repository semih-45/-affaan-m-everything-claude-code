import { COULEURS, TEXTE_ANIM, TYPO } from "../config";
import { DOUX, LISSE, prog, useTemps } from "../lib/anim";

/** Étiquette blanche, texte noir, fixe à l'écran. */
export const Etiquette: React.FC<{
  children: string;
  debut: number;
  haut: number;
}> = ({ children, debut, haut }) => {
  const t = useTemps();
  const p = prog(t, debut, TEXTE_ANIM.entree, DOUX);
  const fondu = prog(t, debut, TEXTE_ANIM.entree * 0.7, LISSE);
  if (fondu <= 0) return null;
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        top: haut,
        display: "flex",
        justifyContent: "center",
        opacity: fondu,
        translate: `0px ${(1 - p) * TEXTE_ANIM.montee}px`,
      }}
    >
      <div
        style={{
          backgroundColor: COULEURS.blanc,
          color: COULEURS.fond,
          fontFamily: TYPO.police,
          fontSize: TYPO.etiquette.taille,
          fontWeight: TYPO.etiquette.graisse,
          letterSpacing: "0.04em",
          lineHeight: 1,
          whiteSpace: "nowrap",
          padding: "30px 46px 28px 49px",
          borderRadius: 20,
          boxShadow: "0 0 60px rgba(255,255,255,.22)",
        }}
      >
        {children}
      </div>
    </div>
  );
};
