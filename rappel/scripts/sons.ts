/**
 * Fabrique tous les sons de la vidéo dans public/ :   npm run sons
 *
 *   vent.wav         vent léger et continu
 *   rafale.wav       souffle qui emporte la poussière
 *   coup-sourd.wav   le projecteur s'éteint
 *   pas-1..5.wav     cinq personnes qui s'éloignent, une par fichier
 *   voix-mix.wav     voix.mp3, même durée, nettoyée et mise au bon niveau
 *
 * Les bruitages sont entièrement calculés ici, sans aucun enregistrement.
 * À relancer seulement si voix.mp3 ou le rythme de la marche change.
 */
import { spawnSync } from "node:child_process";
import { writeFileSync } from "node:fs";
import { join } from "node:path";
import { MARCHE, PROCHES, SONS, VIDEO } from "../src/config.ts";

const SR = 48000;
const TAU = Math.PI * 2;
const DOSSIER = join(import.meta.dirname, "..", "public");

type Stereo = [Float32Array, Float32Array];

/* ------------------------------------------------------------------ */
/* OUTILS                                                              */
/* ------------------------------------------------------------------ */

/** Hasard reproductible : le même son à chaque lancement. */
const hasard = (graine: number) => () => {
  graine = (graine + 0x6d2b79f5) | 0;
  let a = Math.imul(graine ^ (graine >>> 15), 1 | graine);
  a = (a + Math.imul(a ^ (a >>> 7), 61 | a)) ^ a;
  return ((a ^ (a >>> 14)) >>> 0) / 4294967296;
};
const bruit = (graine: number) => {
  const r = hasard(graine);
  return () => r() * 2 - 1;
};

const borne = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lisse = (x: number) => {
  const v = borne(x);
  return v * v * (3 - 2 * v);
};
const dB = (v: number) => 10 ** (v / 20);
const stereo = (secondes: number): Stereo => {
  const n = Math.round(secondes * SR);
  return [new Float32Array(n), new Float32Array(n)];
};

/** Courbe lente et irrégulière entre 0 et 1, comme un souffle. */
const souffle = (graine: number, periode: number) => {
  const r = hasard(graine);
  const points = Array.from({ length: 200 }, () => r());
  return (t: number) => {
    const x = t / periode;
    const i = Math.floor(x);
    return points[i] + (points[i + 1] - points[i]) * lisse(x - i);
  };
};

/** Filtre à deux pôles dont la fréquence peut bouger à chaque instant. */
const filtre = () => {
  let a = 0;
  let b = 0;
  return (x: number, frequence: number, q = 0.707) => {
    const g = Math.tan((Math.PI * Math.min(frequence, SR * 0.45)) / SR);
    const k = 1 / q;
    const h = 1 / (1 + g * (g + k));
    const v1 = h * (a + g * (x - b));
    const v2 = b + g * v1;
    a = 2 * v1 - a;
    b = 2 * v2 - b;
    return { bas: v2, bande: v1 * k, haut: x - k * v1 - v2 };
  };
};

const crete = (pistes: Float32Array[]) => {
  let m = 0;
  for (const p of pistes) for (const v of p) m = Math.max(m, Math.abs(v));
  return m;
};
const amplifie = (pistes: Float32Array[], gain: number) => {
  for (const p of pistes) for (let i = 0; i < p.length; i++) p[i] *= gain;
};

/** Niveau perçu en LUFS (norme ITU-R BS.1770, avec ses deux seuils). */
const lufs = (pistes: Float32Array[]) => {
  const pas = Math.round(SR * 0.1);
  const energie: number[] = [];
  for (const p of pistes) {
    // Pondération K à 48 kHz
    let x1 = 0,
      x2 = 0,
      y1 = 0,
      y2 = 0,
      z1 = 0,
      z2 = 0;
    let somme = 0;
    for (let i = 0; i < p.length; i++) {
      const x = p[i];
      const y =
        1.53512485958697 * x -
        2.69169618940638 * x1 +
        1.19839281085285 * x2 +
        1.69065929318241 * y1 -
        0.73248077421585 * y2;
      const z = y - 2 * y1 + y2 + 1.99004745483398 * z1 - 0.99007225036621 * z2;
      x2 = x1;
      x1 = x;
      y2 = y1;
      y1 = y;
      z2 = z1;
      z1 = z;
      somme += z * z;
      if ((i + 1) % pas === 0) {
        const n = (i + 1) / pas - 1;
        energie[n] = (energie[n] ?? 0) + somme / pas;
        somme = 0;
      }
    }
  }
  const blocs: number[] = [];
  for (let i = 0; i + 4 <= energie.length; i++) {
    blocs.push(
      (energie[i] + energie[i + 1] + energie[i + 2] + energie[i + 3]) / 4,
    );
  }
  const niveau = (e: number) => -0.691 + 10 * Math.log10(e);
  const moyenne = (l: number[]) => l.reduce((s, v) => s + v, 0) / l.length;
  const audibles = blocs.filter((e) => niveau(e) > -70);
  if (audibles.length === 0) return -Infinity;
  const seuil = niveau(moyenne(audibles)) - 10;
  return niveau(moyenne(audibles.filter((e) => niveau(e) > seuil)));
};

/** Écrit un WAV 16 bits. */
const ecris = (nom: string, pistes: Float32Array[]) => {
  const n = pistes[0].length;
  const voies = pistes.length;
  const b = Buffer.alloc(44 + n * voies * 2);
  b.write("RIFF", 0);
  b.writeUInt32LE(b.length - 8, 4);
  b.write("WAVEfmt ", 8);
  b.writeUInt32LE(16, 16);
  b.writeUInt16LE(1, 20);
  b.writeUInt16LE(voies, 22);
  b.writeUInt32LE(SR, 24);
  b.writeUInt32LE(SR * voies * 2, 28);
  b.writeUInt16LE(voies * 2, 32);
  b.writeUInt16LE(16, 34);
  b.write("data", 36);
  b.writeUInt32LE(n * voies * 2, 40);
  for (let i = 0; i < n; i++) {
    for (let v = 0; v < voies; v++) {
      const x = borne(pistes[v][i], -1, 1);
      b.writeInt16LE(Math.round(x * 32767), 44 + (i * voies + v) * 2);
    }
  }
  writeFileSync(join(DOSSIER, nom), b);
  const c = 20 * Math.log10(crete(pistes));
  console.log(
    `${nom.padEnd(16)} ${(n / SR).toFixed(2).padStart(6)} s   crête ${c.toFixed(1).padStart(6)} dB   ${lufs(pistes).toFixed(1).padStart(6)} LUFS`,
  );
};

/* ------------------------------------------------------------------ */
/* VENT                                                                */
/* ------------------------------------------------------------------ */

/** Une oreille du vent. Les deux partagent un fond commun, pour l'espace. */
const oreille = (graine: number, commun: Float32Array) => {
  const b = bruit(graine);
  const grave = filtre();
  const medium = filtre();
  const air = filtre();
  const coupe = filtre();
  return (
    i: number,
    r: {
      graveHz: number;
      grave: number;
      mediumHz: number;
      medium: number;
      air: number;
    },
  ) => {
    const x = commun[i] * 0.55 + b() * 0.83;
    const y =
      grave(x, r.graveHz, 0.8).bande * r.grave +
      medium(x, r.mediumHz, 1.9).bande * r.medium +
      air(x, 4200, 0.5).bande * r.air;
    return coupe(y, 95).haut;
  };
};

const fondCommun = (graine: number, n: number) => {
  const b = bruit(graine);
  return Float32Array.from({ length: n }, () => b());
};

const vent = () => {
  const son = stereo(Math.ceil(SONS.vent.fin) + 1);
  const n = son[0].length;
  const commun = fondCommun(11, n);
  // Force et hauteur du souffle, légèrement décalées d'une oreille à l'autre
  const force = souffle(21, 2.7);
  const forceHaute = souffle(22, 1.9);
  const hauteur = souffle(23, 3.4);
  son.forEach((piste, cote) => {
    const o = oreille(31 + cote, commun);
    const decalage = cote * 0.17;
    for (let i = 0; i < n; i++) {
      const t = i / SR + decalage;
      piste[i] = o(i, {
        graveHz: 210 + 130 * hauteur(t),
        grave: 0.55 + 0.45 * force(t),
        mediumHz: 470 + 330 * hauteur(t + 0.4),
        medium: 0.18 + 0.62 * forceHaute(t) ** 1.6,
        air: 0.03 + 0.05 * forceHaute(t),
      });
    }
  });
  amplifie(son, dB(-34 - lufs(son)));
  ecris(SONS.vent.fichier, son);
};

/** Le souffle monte vite, emporte la poussière, puis retombe. */
const rafale = () => {
  const son = stereo(2.9);
  const n = son[0].length;
  const commun = fondCommun(12, n);
  const tremble = souffle(24, 0.31);
  const grains = [bruit(41), bruit(42)];
  son.forEach((piste, cote) => {
    const o = oreille(33 + cote, commun);
    const sable = filtre();
    for (let i = 0; i < n; i++) {
      const t = i / SR;
      const enveloppe =
        lisse(t / 0.55) *
        (1 - lisse((t - 0.8) / 2.05)) *
        (0.78 + 0.22 * tremble(t));
      // La rafale traverse l'image de gauche à droite, comme la poussière
      const passage =
        0.72 + 0.28 * Math.sin(((t / 2.9) * 2 - 1) * (cote ? 1.4 : -1.4));
      const g = grains[cote]();
      const poussiere =
        sable(Math.abs(g) > 0.93 ? g : 0, 5200, 0.7).bande *
        0.5 *
        enveloppe ** 1.5;
      piste[i] =
        passage *
        (enveloppe *
          o(i, {
            graveHz: 240 + 160 * enveloppe,
            grave: 0.7,
            mediumHz: 480 + 620 * enveloppe,
            medium: 0.85,
            air: 0.1,
          }) +
          poussiere);
    }
  });
  amplifie(son, dB(-27 - lufs(son)));
  ecris(SONS.rafale.fichier, son);
};

/* ------------------------------------------------------------------ */
/* COUP SOURD                                                          */
/* ------------------------------------------------------------------ */

/** Le contact lâche, la lampe s'éteint, la salle résonne un instant. */
const coupSourd = () => {
  const son = stereo(1.9);
  const n = son[0].length;
  const sec = new Float32Array(n);
  const b = bruit(51);
  const choc = filtre();
  const contact = filtre();
  let phase = 0;
  let phaseMedium = 0;
  for (let i = 0; i < n; i++) {
    const t = i / SR;
    phase += (TAU * (47 + 74 * Math.exp(-t / 0.042))) / SR;
    phaseMedium += (TAU * (128 + 90 * Math.exp(-t / 0.03))) / SR;
    const x = b();
    const corps = Math.sin(phase) * Math.exp(-t / 0.27);
    // Assez de médium pour rester audible sur un téléphone
    const medium = Math.sin(phaseMedium) * Math.exp(-t / 0.085) * 0.5;
    const mat = choc(x, 330, 0.8).bande * Math.exp(-t / 0.055) * 1.5;
    const clic = contact(x, 1350, 0.9).bande * Math.exp(-t / 0.011) * 0.55;
    sec[i] = Math.tanh((corps + medium + mat + clic) * 1.35) * lisse(t / 0.002);
  }
  // Résonance courte de la salle : quelques échos sourds et diffus
  son.forEach((piste, cote) => {
    const r = hasard(61 + cote);
    const echos = Array.from({ length: 170 }, () => {
      const retard = 0.012 + r() ** 1.7 * 1.05;
      return {
        retard: Math.round(retard * SR),
        gain: (r() * 2 - 1) * Math.exp(-retard / 0.24) * 0.12,
      };
    });
    const sourd = filtre();
    for (let i = 0; i < n; i++) {
      let e = 0;
      for (const { retard, gain } of echos)
        if (i >= retard) e += sec[i - retard] * gain;
      piste[i] =
        (sec[i] + sourd(e, 640).bas) * (1 - lisse((i / SR - 1.3) / 0.6));
    }
  });
  amplifie(son, dB(-7) / crete(son));
  ecris(SONS.coupSourd.fichier, son);
};

/* ------------------------------------------------------------------ */
/* PAS                                                                 */
/* ------------------------------------------------------------------ */

const NOMBRE_DE_PAS = 6;

/** Un pas sur la terre : le talon, puis le grain du sol sous la semelle. */
const unPas = (graine: number, ton: number) => {
  const n = Math.round(0.3 * SR);
  const s = new Float32Array(n);
  const b = bruit(graine);
  const r = hasard(graine + 500);
  const talon = filtre();
  const sol = filtre();
  let phase = 0;
  for (let i = 0; i < n; i++) {
    const t = i / SR;
    phase += (TAU * ton * (58 + 46 * Math.exp(-t / 0.018))) / SR;
    const x = b();
    // Talon à 0, pointe à 85 ms
    const pointe =
      t > 0.085
        ? Math.exp(-(t - 0.085) / 0.026) * lisse((t - 0.085) / 0.008)
        : 0;
    s[i] =
      Math.sin(phase) * Math.exp(-t / 0.032) * 0.8 +
      talon(x, 390 * ton, 0.8).bande *
        (Math.exp(-t / 0.024) + pointe * 0.5) *
        0.75 +
      sol(x, 1900 * ton, 0.6).bande *
        (Math.exp(-t / 0.034) * 0.3 + pointe * 0.32);
  }
  // Petits cailloux qui roulent
  for (let k = 0; k < 74; k++) {
    const depart = (k % 2 ? 0.004 : 0.08) + r() ** 1.6 * 0.12;
    const hz = (1300 + 3100 * r()) * ton;
    const duree = 0.0012 + 0.0042 * r();
    const force = r() ** 2.2 * 0.62;
    const debut = Math.round(depart * SR);
    const fin = Math.min(n, debut + Math.round(duree * 6 * SR));
    const origine = r() * TAU;
    for (let i = debut; i < fin; i++) {
      const t = (i - debut) / SR;
      s[i] += Math.sin(origine + TAU * hz * t) * Math.exp(-t / duree) * force;
    }
  }
  for (let i = 0; i < n; i++) s[i] *= 1 - lisse((i / SR - 0.2) / 0.1);
  return s;
};

const pasQuiSeloignent = () => {
  PROCHES.forEach((p, i) => {
    const son = stereo(NOMBRE_DE_PAS * MARCHE.pas + 0.4);
    const n = son[0].length;
    for (let k = 1; k <= NOMBRE_DE_PAS; k++) {
      const pas = unPas(
        100 + i * 20 + k,
        [1, 1.14, 0.93, 1.2, 1.05][i] * (k % 2 ? 1 : 1.05),
      );
      // De plus en plus loin : moins fort, plus étouffé, plus sur le côté
      const loin = (k - 1) / (NOMBRE_DE_PAS - 1);
      const gain = dB(-15 * loin);
      const lointain = filtre();
      const cote =
        borne((p.x + p.sens * MARCHE.distance * loin) / 760, -1, 1) * 0.75;
      const gauche = Math.cos(((cote + 1) * Math.PI) / 4);
      const droite = Math.sin(((cote + 1) * Math.PI) / 4);
      const debut = Math.round(k * MARCHE.pas * SR);
      for (let j = 0; j < pas.length && debut + j < n; j++) {
        const x = lointain(pas[j], 7500 * 0.62 ** (loin * 4)).bas * gain;
        son[0][debut + j] += x * gauche;
        son[1][debut + j] += x * droite;
      }
    }
    amplifie(son, dB(-15) / crete(son));
    ecris(SONS.pas.fichier.replace("{n}", String(i + 1)), son);
  });
};

/* ------------------------------------------------------------------ */
/* VOIX                                                                */
/* ------------------------------------------------------------------ */

/** Niveau de la voix une fois sur les deux haut-parleurs. */
const LUFS_VOIX = -15;
const PLAFOND = dB(-1.8);

/** Même voix, même durée : grondement retiré, écarts resserrés, bon niveau. */
const voix = () => {
  const r = spawnSync(
    "npx",
    [
      "remotion",
      "ffmpeg",
      "-v",
      "error",
      "-i",
      join(DOSSIER, "voix.mp3"),
      "-ac",
      "1",
      "-ar",
      String(SR),
      "-c:a",
      "pcm_s16le",
      "-f",
      "wav",
      "-",
    ],
    {
      maxBuffer: 1 << 28,
      shell: process.platform === "win32",
      cwd: join(DOSSIER, ".."),
    },
  );
  const donnees = r.stdout?.indexOf("data") ?? -1;
  if (r.status !== 0 || donnees < 0) {
    throw new Error(`Lecture de voix.mp3 impossible : ${r.stderr}`);
  }
  const pcm = r.stdout.subarray(donnees + 8);
  const x = Float32Array.from(
    { length: pcm.length >> 1 },
    (_, i) => pcm.readInt16LE(i * 2) / 32768,
  );
  const n = x.length;

  // Grondement sous 75 Hz
  const h1 = filtre();
  const h2 = filtre();
  for (let i = 0; i < n; i++) x[i] = h2(h1(x[i], 75, 0.54).haut, 75, 1.31).haut;

  // Le fond de la pièce baisse entre les mots, sans toucher à la voix
  const vif = Math.exp(-1 / (0.004 * SR));
  const lent = Math.exp(-1 / (0.09 * SR));
  const anticipe = Math.round(0.006 * SR);
  let presence = 0;
  const source = x.slice();
  for (let i = 0; i < n; i++) {
    const e = source[Math.min(n - 1, i + anticipe)] ** 2;
    const c = e > presence ? vif : lent;
    presence = c * presence + (1 - c) * e;
    const sous = -43 - 10 * Math.log10(presence + 1e-12);
    x[i] *= dB(-borne(sous * 1.2, 0, 18));
  }

  // Compression douce (2:1) : les fins de phrase restent audibles
  const seuil = 20 * Math.log10(crete([x])) - 17;
  const montee = Math.exp(-1 / (0.008 * SR));
  const descente = Math.exp(-1 / (0.16 * SR));
  let suivi = 0;
  for (let i = 0; i < n; i++) {
    const e = x[i] * x[i];
    const c = e > suivi ? montee : descente;
    suivi = c * suivi + (1 - c) * e;
    const exces = 10 * Math.log10(suivi + 1e-12) + 3 - seuil;
    const coude = exces <= -4 ? 0 : exces >= 4 ? exces : (exces + 4) ** 2 / 16;
    x[i] *= dB(-coude * 0.5);
  }

  // Niveau, puis limiteur qui anticipe de 5 ms pour ne jamais saturer
  const avance = Math.round(0.005 * SR);
  let gain = dB(LUFS_VOIX - lufs([x, x]));
  let sortie = new Float32Array(n);
  for (let essai = 0; essai < 3; essai++) {
    const besoin = new Float32Array(n);
    for (let i = 0; i < n; i++) {
      besoin[i] = Math.min(1, PLAFOND / Math.max(1e-9, Math.abs(x[i] * gain)));
    }
    // Minimum glissant sur la fenêtre d'anticipation, puis lissage
    const retour = Math.exp(-1 / (0.06 * SR));
    let g = 1;
    const tenu = new Float32Array(n);
    const file: number[] = [];
    let tete = 0;
    for (let i = 0; i < n + avance; i++) {
      if (i < n) {
        while (file.length > tete && besoin[file[file.length - 1]] >= besoin[i])
          file.pop();
        file.push(i);
      }
      const j = i - avance;
      if (j < 0) continue;
      while (file[tete] < j) tete++;
      const m = besoin[file[tete]];
      g = m < g ? m : retour * g + (1 - retour) * m;
      tenu[j] = g;
    }
    sortie = new Float32Array(n);
    let moyenne = tenu[0];
    const lissage = Math.exp(-1 / (0.0012 * SR));
    for (let i = 0; i < n; i++) {
      moyenne = lissage * moyenne + (1 - lissage) * tenu[Math.min(n - 1, i)];
      const v =
        x[i] * gain * Math.min(moyenne, besoin[i] < tenu[i] ? besoin[i] : 1);
      sortie[i] = borne(v, -PLAFOND, PLAFOND);
    }
    gain *= dB(LUFS_VOIX - lufs([sortie, sortie]));
  }
  ecris(SONS.voix.fichier, [sortie]);
};

/* ------------------------------------------------------------------ */

console.log(`Sons de la vidéo (${VIDEO.duree} s) → public/`);
vent();
rafale();
coupSourd();
pasQuiSeloignent();
voix();
