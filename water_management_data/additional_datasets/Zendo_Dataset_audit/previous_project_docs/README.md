# Projet irrigation — V2 indépendante

## Objectif

Jumeau numérique d'un réseau agricole pressurisé, suivi des pressions/débits et préparation d'une future détection/localisation de fuites. Nos recherches n'ont pas identifié de données de terrain publiques vérifiées réunissant le même réseau, sa topologie, ses mesures hydrauliques temporelles et ses incidents réels. Le modèle Balerma et EPANET 2.2 permettent de construire des expériences **SIMULÉES**. Arnesano et Doukkala sont des sources agricoles distinctes et ne sont jamais des mesures de Balerma.

## Organisation après exécution du constructeur

```
Projet_irrigation_V2/
  README.md
  Analyse_donnees_irrigation_V2.ipynb
  water_management_data/           # données publiques originales + catalogue, copiés sans changement
  source_manifest.json             # chemins et SHA-256 de chaque fichier source copié
  balerma_simulation/
    upstream/                      # texte des scripts proposés par le coéquipier
    model_design.py                # version opérationnelle adaptée
    run_simulation.py
    verify_v2.py
    simulation_config.json        # configuration V1 d'origine (entrée, pas de résultats)
    epanet_toolkit.py
    solver/                       # bibliothèque et documentation/licences d'origine
    PATCH_NOTES.md
    requirements_v2.txt
  simulation_outputs/              # nouvelles sorties V2 exclusivement
    models/scenarios/
    reports/
    ground_truth/
    balerma_dl_dataset.npz
    scenario_inputs.npz
    sensor_metadata.csv
    sensor_readings.csv
    sensor_readings_noisy.csv
    leak_ground_truth.csv
    scenario_quality.csv
    run_summary.json
    verification_v2.json
    REPORT_V2.md
  logs/
  build_log.json
```

Les dossiers et fichiers de sortie apparaissent uniquement après exécution. Aucun fichier de résultats V1 n'est copié ; seuls le dossier original `water_management_data/` et les dépendances de simulation (configuration, interface toolkit, solveur et licences) sont copiés. Le projet initial n'est ni écrasé ni modifié.

## Données publiques et contexte

| Source | Nature | Usage |
|---|---|---|
| Balerma, Almería, Espagne | Modèle public de référence : 443 jonctions, 454 pipes, 4 sources à charge fixe. | Topologie et hydraulique ; pas de capteurs réels associés. |
| Arnesano, Lecce, Italie | Observations sol/météo locale, états d'actionneurs réels/inférés, volumes estimés (11 tables, 3 755 083 lignes documentées, recouvrements possibles). | Contexte agricole, ne pas fusionner avec Balerma. |
| Doukkala, Maroc | Un GeoTIFF de 2017, estimation d'irrigation modélisée. | Contexte spatial ; unité/agrégation à confirmer. |

Voir `water_management_data/catalog.md`, `dataset_catalog.csv` et la documentation dans `sources/` pour provenance, licences, attributs, limites et éléments non téléchargés.
- [Balerma](https://waterfutures.github.io/WaterBenchmarkHub/benchmarks/network-Balerma.html), [publication](https://doi.org/10.1029/2005WR004383), CC BY-NC 4.0 selon la source.
- [Arnesano](https://doi.org/10.17632/c837v6p8ph.2), CC BY 4.0.
- [Doukkala](https://zenodo.org/records/13811232), CC BY 4.0.

## Expérience V2 — paramètres prévus, non résultats

Le script du coéquipier propose le mode DL : 200 scénarios par défaut (40 normaux et 160 avec fuite), environ 80 jonctions ciblées, 40 capteurs virtuels (24 pression/16 débit), 7 jours sur grille de 15 min, 673 instants par scénario accepté. Maximum théorique si les 200 réussissent : 5 384 000 observations propres et autant de valeurs bruitées (même observation, deux variantes). Les données réelles générées dépendent du solveur et des contrôles. Les fuites de jonction sont abruptes ou progressives, 8–42 mm de diamètre équivalent, 3–24 h (minimum 4 h pour la progression), horaires variables. Les demandes sont stochastiques et hypothétiques. Les paramètres PDA par défaut sont 0 m minimum, 20 m requis, exposant 0,5. Le diamètre de fuite ne correspond pas à une rupture réelle de conduite. La rugosité simulée présente une perturbation commune ±8 % ; bruit gaussien de pression 0,08 mH2O et écart-type de débit max(1,5 % du débit absolu, 0,05 L/s). Ces valeurs ne sont pas calibrées sur le terrain.

La séparation 70/15/15 cible les jonctions de fuite. Les effectifs réellement acceptés et la disjonction doivent être vérifiés. Les labels `y_*`, identifiants et diagnostics restent séparés des features, et les prétraitements ML devront être ajustés sur train uniquement. Aucun modèle ML n'est entraîné ici.

## Lancement

Depuis PowerShell, avec Python 3 installé (idéalement l'environnement qui a exécuté V1) :

```powershell
python build_irrigation_v2.py
```

Le constructeur autonome utilise le dossier original Projet_irrigation, crée le frère Projet_irrigation_V2, vérifie les sources, lance EPANET avec 200 scénarios, exporte propres et bruités, vérifie les données et essaie d'exécuter le notebook. Installer les dépendances seulement si elles manquent : `python -m pip install numpy pandas matplotlib jupyter nbconvert` ; `rasterio` facultatif. Le solveur V1 doit déjà être disponible dans son dossier solver. Option `--source "C:\chemin\Projet_irrigation"` si le dossier a été déplacé, `--prepare-only` pour copier sans lancer, `--no-csv` pour limiter l'espace (NPZ reste), `--skip-notebook` pour exécuter l'EDA plus tard. Une sortie existante est refusée, pas remplacée. Pour un test rapide distinct : `python build_irrigation_v2.py --target "Projet_irrigation_V2_smoke" --scenarios 24 --leak-nodes 16 --skip-notebook`. Utiliser un chemin frais.

La simulation et les exports peuvent être volumineux (deux CSV de plusieurs millions de lignes). Réserver plusieurs Go d'espace. Le constructeur ne télécharge ni n'installe automatiquement des logiciels et ne supprime pas les données d'origine.

## Lecture des résultats et limites

Vérifier `simulation_outputs/REPORT_V2.md`, `verification_v2.json`, `run_summary.json`, `scenario_quality.csv`, puis ouvrir le notebook exécuté ou utiliser Run All. Une sortie incomplète conserve les échecs, sans mesures invalides. Le S012 rejeté de V1 n'est pas un scénario V2. V2 ne possède pas de référence normale appariée pour chaque demande de fuite ; comparaison descriptive uniquement. La PDA est une hypothèse ; l'équipement de terrain, la consommation livrée réelle, les historiques de fuite réels et le bruit des capteurs ne sont pas mesurés. Un modèle de détection/localisation, streaming et validation terrain restent à construire.

**État de ce README : préparation.** Les nombres ci-dessus sont des objectifs de génération, et non une exécution confirmée. Le rapport et le journal générés sur votre machine constituent les résultats effectifs.
