# Préparation des images (à relancer seulement pour une nouvelle photo)

Ces scripts ont servi à passer des affiches aux couches en relief de `assets/`. Ils ont été écrits au fil du travail, photo par photo :
les coordonnées qu'ils contiennent valent pour les 8 affiches de `burtos-3d/sources/affiches/`.

- Dossier de travail : variable `ATELIER` (par défaut `/tmp/atelier`), avec `hd/` (photos), `ville/` et `modeles/`. Lancer les scripts de
  `photos/` depuis `$ATELIER/hd`, ceux de `ville/` depuis `$ATELIER/ville`.
- Modèles : `bash photos/telecharger_modeles.sh`.
- Python : torch, torchvision, transformers, diffusers, peft, spandrel, onnxruntime, opencv-python-headless, pillow, numpy. Sans carte graphique, compter une à deux minutes par photo et par étape.

Ordre pour un burger : `tout.py` (agrandir) → `fleches.py`, `ombres_fleches.py` (effacer flèches et textes) → `profondeur.py` → `sam*.py` (découper)
→ `finir_couches.py` (contours) → `completer.py` (parties cachées) → `finition.py` (bords) → `reliefs.sh` (export dans `assets/couches/`).
Pour un tacos : `tout.py` → `fleches_tacos*.py` → `sam_tacos.py` → `tacos_couches.py`, `cordon.py`. Miettes : `miettes.py`, `atlas.py`.

Ville : `chercher.py`, `facades.py` (trouver des photos libres) → `preparer.py` → `visuels.py`, `times_burtos.py`, `ciel_times.py` (affiches BUR-TOS sur Times Square, ciel nettoyé)
→ `relief_ville.py`, `decor.py`, `bokeh2.py`, `fonds4.py`, `fonds_tacos.py` ; `drone.py` se lance avec Blender (`python3 drone.py -- helices 1`, module `bpy`).
