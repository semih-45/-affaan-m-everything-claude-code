import { COULEURS, MARGES, TEXTE_ANIM, TYPO } from "../config";
import { DOUX, LISSE, prog, useTemps } from "../lib/anim";

type Props = {
  texte: { petit: string; mot: string; taille: number };
  /** Moment où la petite ligne est dite */
  debut: number;
  /** Moment où le mot clé est dit */
  debutMot: number;
  /** Moment où le texte commence à s'effacer (absent : il reste) */
  fin?: number;
  dureeSortie?: number;
  couleurPetit?: string;
  couleurMot?: string;
  /** Position verticale du haut du bloc */
  haut?: number;
};

// L'espace avant « ? » ne doit jamais passer à la ligne
const insecable = (s: string) => s.replace(/ (?=[?!:;])/g, "\u00A0");

/** Halo discret, de la couleur des lettres (hexadécimal + opacité). */
const lueur = (couleur: string) => `0 0 34px ${couleur}2A`;

const Ligne: React.FC<{
  children: string;
  debut: number;
  fin?: number;
  dureeSortie: number;
  style: React.CSSProperties;
}> = ({ children, debut, fin, dureeSortie, style }) => {
  const t = useTemps();
  const entree = prog(t, debut, TEXTE_ANIM.entree, DOUX);
  const fondu = prog(t, debut, TEXTE_ANIM.entree, LISSE);
  const sortie = fin === undefined ? 0 : prog(t, fin, dureeSortie, LISSE);
  if (t < debut || sortie >= 1) {
    // La ligne garde sa place pour que l'autre ne bouge pas
    return <div style={{ ...style, opacity: 0 }}>{insecable(children)}</div>;
  }
  return (
    <div
      style={{
        ...style,
        opacity: fondu * (1 - sortie),
        translate: `0px ${(1 - entree) * TEXTE_ANIM.montee - sortie * 14}px`,
      }}
    >
      {insecable(children)}
    </div>
  );
};

/** Texte fixe à deux niveaux : petite ligne, puis mot clé. */
export const Texte: React.FC<Props> = ({
  texte,
  debut,
  debutMot,
  fin,
  dureeSortie = TEXTE_ANIM.sortie,
  couleurPetit = COULEURS.blanc,
  couleurMot = COULEURS.blanc,
  haut = MARGES.haut,
}) => (
  <div
    style={{
      position: "absolute",
      left: MARGES.cotes,
      right: MARGES.cotes,
      top: haut,
      textAlign: "center",
      fontFamily: TYPO.police,
      whiteSpace: "nowrap",
      lineHeight: 1,
    }}
  >
    <Ligne
      debut={debut}
      fin={fin}
      dureeSortie={dureeSortie}
      style={{
        fontSize: TYPO.petiteLigne.taille,
        fontWeight: TYPO.petiteLigne.graisse,
        letterSpacing: TYPO.petiteLigne.interlettrage,
        color: couleurPetit,
        textShadow: lueur(couleurPetit),
      }}
    >
      {texte.petit}
    </Ligne>
    <Ligne
      debut={debutMot}
      fin={fin}
      dureeSortie={dureeSortie}
      style={{
        fontSize: texte.taille,
        fontWeight: TYPO.motCle.graisse,
        letterSpacing: TYPO.motCle.interlettrage,
        marginTop: 22, // place pour les accents des capitales
        color: couleurMot,
        textShadow: lueur(couleurMot),
      }}
    >
      {texte.mot}
    </Ligne>
  </div>
);
