# Projet irrigation — V2 indépendante

## Accès au projet : guide de téléchargement et de consultation

**Pour le professeur et les membres de l'équipe :** les scripts, ce README et le notebook Jupyter sont dans le dépôt GitHub. Les fichiers de données complets sont distribués séparément dans la release, pour éviter les limites Git/Git LFS. Aucun recalcul hydraulique n'est nécessaire pour consulter les données et les analyses existantes.

### 1. Télécharger le dépôt

Ouvrir [smart-water-management](https://github.com/ayoubsacha/smart-water-management), puis **Code → Download ZIP** et décompresser le dépôt dans un dossier neuf. Il est également possible de le cloner :

```bash
git clone https://github.com/ayoubsacha/smart-water-management.git
cd smart-water-management
```

### 2. Télécharger les données de la release

Ouvrir la [release publique data-complete](https://github.com/ayoubsacha/smart-water-management/releases/tag/data-complete). Télécharger **les cinq archives ZIP** ci-dessous, ainsi que le [manifeste des fichiers et SHA-256](https://github.com/ayoubsacha/smart-water-management/releases/download/data-complete/complete_dataset_manifest.json) :

- [smart-water-all-data-v2-part-01.zip](https://github.com/ayoubsacha/smart-water-management/releases/download/data-complete/smart-water-all-data-v2-part-01.zip)
- [smart-water-all-data-v2-part-02.zip](https://github.com/ayoubsacha/smart-water-management/releases/download/data-complete/smart-water-all-data-v2-part-02.zip)
- [smart-water-all-data-v2-part-03.zip](https://github.com/ayoubsacha/smart-water-management/releases/download/data-complete/smart-water-all-data-v2-part-03.zip)
- [smart-water-all-data-v2-part-04.zip](https://github.com/ayoubsacha/smart-water-management/releases/download/data-complete/smart-water-all-data-v2-part-04.zip)
- [smart-water-all-data-v2-part-05.zip](https://github.com/ayoubsacha/smart-water-management/releases/download/data-complete/smart-water-all-data-v2-part-05.zip)

Les cinq ZIP sont des archives autonomes (environ 242 Mio au total). Même la petite cinquième archive doit être extraite. Ne pas confondre ces fichiers avec le ZIP automatique « Source code » de GitHub, qui ne contient pas l'intégralité des données.

### 3. Extraire les archives au bon emplacement

Extraire **chacune des cinq archives dans la racine du dépôt décompressé/cloné**, là où se trouvent `README.md` et `Analyse_donnees_irrigation_V2.ipynb`. Ne pas créer un sous-dossier supplémentaire pour chaque ZIP. Si GitHub contient déjà quelques fichiers de données, travailler dans une copie neuve du dépôt : les archives fournissent la copie complète des dossiers de données. Conserver une sauvegarde de toute modification personnelle.

Structure attendue après extraction :

```text
smart-water-management/
├── README.md
├── Analyse_donnees_irrigation_V2.ipynb
├── balerma_simulation/
├── water_management_data/
│   ├── network_models/Balerma.inp
│   ├── irrigation_demand/
│   ├── sensor_data/
│   ├── additional_datasets/
│   ├── catalog.md
│   └── dataset_catalog.csv
└── simulation_outputs/
    ├── sensor_readings.csv
    ├── sensor_readings_noisy.csv
    ├── balerma_dl_dataset.npz
    ├── leak_ground_truth.csv
    ├── verification_v2.json
    └── REPORT_V2.md
```

### 4. Ouvrir et consulter le notebook Jupyter

**Emplacement du notebook :** [Analyse_donnees_irrigation_V2.ipynb](./Analyse_donnees_irrigation_V2.ipynb), directement à la racine du dépôt, à côté du README. Le notebook décrit les sources, les fichiers, les variables, la qualité des données et l'EDA (Balerma, Arnesano, Doukkala et signaux acoustiques).

Pour l'ouvrir localement, depuis la racine du projet, avec Python 3 :

```bash
python -m pip install numpy pandas matplotlib jupyter nbconvert
jupyter notebook Analyse_donnees_irrigation_V2.ipynb
```

`rasterio` peut être installé en complément pour les analyses géospatiales du raster Doukkala. Les dépendances pour reconstruire la simulation sont décrites dans `balerma_simulation/requirements_v2.txt`.

Consulter les résultats enregistrés dans le notebook ; utiliser **Run All** uniquement si l'on souhaite recalculer l'EDA après avoir extrait toutes les données. Il n'est pas nécessaire de relancer EPANET ni le constructeur V2 pour consulter le projet livré. Les instructions historiques de reconstruction ci-dessous ne sont utiles que pour reproduire la simulation.

### 5. Documentation et distinction des sources

- **Catalogue des sources :** `water_management_data/catalog.md` et `water_management_data/dataset_catalog.csv`.
- **Rapport de simulation :** `simulation_outputs/REPORT_V2.md` et `simulation_outputs/verification_v2.json`.
- **Balerma :** modèle hydraulique public ; mesures de pression/débit et fuites générées par EPANET **SIMULÉES**.
- **Arnesano et Doukkala :** données agricoles indépendantes (observations et estimations selon les fichiers), pas des observations de Balerma.
- **Acoustique :** 1 000 WAV issus du jeu expérimental correspondant à [Zenodo 18631450](https://doi.org/10.5281/zenodo.18631450), dont bruits avec/sans fuite et bruits ambiants ; pas de mesures acoustiques de Balerma.

Aucun détecteur de fuites entraîné et validé sur un réseau réel, ni système de streaming opérationnel, n'est revendiqué à ce stade. Les documentations, attributions et licences d'origine sont conservées dans les données à extraire.

---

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

## Expérience V2 — paramètres et résultats vérifiés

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

**État V2 vérifié : PASS.** 200 scénarios acceptés, 0 rejetés, 5,384,000 observations simulées. Ces contrôles ne valident pas un détecteur sur des fuites réelles.

<!-- V2_VERIFIED_RESULTS_BEGIN -->
## Résultats de la simulation V2

**État V2 vérifié : PASS.** 200 scénarios acceptés, 0 rejetés, 5,384,000 observations simulées. Ces contrôles ne valident pas un détecteur sur des fuites réelles.

Les mesures propres et bruitées sont deux représentations des mêmes observations. Les chiffres et partitions détaillés sont dans simulation_outputs/verification_v2.json.
<!-- V2_VERIFIED_RESULTS_END -->

<!-- ZENDO_DATASET_BEGIN -->
## Dataset supplémentaire — Zendo_Dataset

- Emplacement : water_management_data/additional_datasets/Zendo_Dataset/ (fichiers extraits, pas un ZIP livré à la place du contenu).
- Audit et catalogue : water_management_data/additional_datasets/Zendo_Dataset_audit/ZENDO_CATALOG.md et dataset_audit.json.
- Archive : Zendo_Dataset.zip ; 6,721,529 octets compressés, 16,122,351 octets extraits.
- Intégrité : 1002 fichiers extraits et vérifiés par SHA-256.
- Source officielle fournie : non confirmée ; vérifier DOI et page de dépôt.
- Nature des données, réseau, localisation, licence : à confirmer à partir de la documentation source. Aucun lien avec Balerma présumé.
- Tables interprétées : 0 ; tables < 2 000 lignes préservées comme sources/auxiliaires : 0.
- Aucun fichier de la simulation V2 ni des sources d'origine n'a été modifié ; le manifeste historique est conservé et le nouveau manifeste est séparé.

### Inventaire des fichiers
| Fichier | Rôle | Taille (octets) |
|---|---|---:|
| Zendo_Dataset/environmental noise/environmental noise/alarm_1-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/alarm_1-NA-noise logger_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/alarm_1-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/dog_1-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/dog_1-NA-noise logger_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/dog_1-NA-noise logger_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/dog_1-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/dog_1-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/dog_2-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/dog_2-NA-noise logger_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/dog_2-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/dog_3-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/dog_3-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/dog_4-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/dog_4-NA-noise logger_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/dog_4-NA-noise logger_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/dog_5-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/dog_5-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/dog_6-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/dog_6-NA-noise logger_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/dog_6-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/dog_7-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/dog_7-NA-noise logger_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/dog_7-NA-noise logger_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/dog_7-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drilling_1-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drilling_1-NA-noise logger_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drilling_1-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drilling_1-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drilling_2-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drilling_2-NA-noise logger_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drilling_2-NA-noise logger_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drilling_3-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drilling_3-NA-noise logger_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drilling_3-NA-noise logger_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drilling_3-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drilling_3-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drilling_4-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drilling_4-NA-noise logger_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drilling_4-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drilling_5-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drilling_5-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drilling_6-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drilling_6-NA-noise logger_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drilling_6-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drilling_6-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drilling_8-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drilling_8-NA-noise logger_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drilling_8-NA-noise logger_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drilling_8-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drum-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drum-NA-noise logger_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/drum-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/engine_1-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/engine_1-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/engine_2-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/engine_2-NA-noise logger_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/engine_2-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/engine_2-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/engine_3-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/engine_3-NA-noise logger_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/engine_3-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/engine_6-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/engine_6-NA-noise logger_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/engine_6-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/engine_6-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/fan motor-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/fan motor-NA-noise logger_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/fan motor-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/fan motor-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/fan_1-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/fan_1-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/fan_1-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/flowing water-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/flowing water-NA-noise logger_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/flowing water-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/gas pipe-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/gas pipe-NA-noise logger_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/gas pipe-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/grass noise-zone 2-noise logger_0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/grass noise-zone 2-noise logger_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/grass noise-zone 2-noise logger_2-3_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/grass noise-zone 2-noise logger_3-4_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/grass noise-zone 2-noise logger_4-5_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/hydrant-NA-noise logger_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/hydrant-NA-noise logger_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/hydrant_89-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/hydrant_89-NA-noise logger_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/hydrant_89-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/hydrant_89-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/hydrant_normal-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/hydrant_normal-NA-noise logger_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/hydrant_normal-NA-noise logger_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/hydrant_normal-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/hydrant_normal-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/music_1-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/music_1-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/rain-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/rain-NA-noise logger_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/rain-NA-noise logger_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/rain-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/rain-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/rain_2-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/rain_2-NA-noise logger_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/rain_2-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/rain_3-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/rain_3-NA-noise logger_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/rain_3-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/unknown_noise-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/unknown_noise-NA-noise logger_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/unknown_noise-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/wind-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/wind-NA-noise logger_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/environmental noise/environmental noise/wind-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/Exploration_Zenodo2026_Balerma_Projet4_1.ipynb | Source code/notebook preserved; never executed | 46717 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.0650 MPa-2.46 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.0650 MPa-2.46 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.0717 MPa-2.09 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.0717 MPa-2.09 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1192 MPa-2.95 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1192 MPa-2.95 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1217 MPa-3.00 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1446 MPa-3.26 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1446 MPa-3.26 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1507 MPa-3.30 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1507 MPa-3.30 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1507 MPa-3.30 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1527 MPa-3.40 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1545 MPa-3.36 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1545 MPa-3.36 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1545 MPa-3.36 ms-noise logger-0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1545 MPa-3.36 ms-noise logger-0-1_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1545 MPa-3.40 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1545 MPa-3.40 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1630 MPa-3.45 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1630 MPa-3.45 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1630 MPa-3.45 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1648 MPa-3.40 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1648 MPa-3.40 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1648 MPa-3.40 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1687 MPa-3.5 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1687 MPa-3.5 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1692 MPa-3.55 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1726 MPa-3.58 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1726 MPa-3.58 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1767 MPa-3.50 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1767 MPa-3.50 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1771 MPa-3.62 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1771 MPa-3.62 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1803 MPa-3.68 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1803 MPa-3.68 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1869 MPa-3.77 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1869 MPa-3.77 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1892 MPa-3.59 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1892 MPa-3.59 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1892 MPa-3.59 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1949 MPa-2.02 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.1949 MPa-2.02 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2095 MPa-3.70 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2095 MPa-3.70 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2233 MPa-3.77 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2233 MPa-3.77 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2233 MPa-3.77 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2242 MPa-3.90 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2242 MPa-3.90 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2242 MPa-3.90 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2269 MPa-3.95 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2269 MPa-3.95 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2269 MPa-3.95 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2283 MPa-3.80 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2283 MPa-3.80 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2283 MPa-3.80 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2320 MPa-3.78 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2320 MPa-3.78 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2320 MPa-3.78 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2339 MPa-4.20 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2339 MPa-4.20 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2339 MPa-4.20 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2349 MPa-4.10 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2349 MPa-4.10 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2349 MPa-4.10 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2377 MPa-3.95 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2377 MPa-3.95 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2405 MPa-4.00 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2405 MPa-4.00 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2405 MPa-4.00 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2425 MPa-3.97 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2425 MPa-3.97 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2425 MPa-3.97 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2425 MPa-4.01 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2425 MPa-4.01 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2425 MPa-4.01 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2428 MPa-3.92 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2428 MPa-3.92 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2428 MPa-3.92 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2437 MPa-3.98 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2437 MPa-3.98 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2464 MPa-4.30 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2495 MPa-4.33 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2495 MPa-4.33 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2495 MPa-4.33 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2580 MPa-4.35 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2630 MPa-4.11 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2630 MPa-4.11 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2630 MPa-4.11 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2672 MPa-4.07 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2672 MPa-4.07 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2672 MPa-4.07 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2688 MPa-4.21 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2688 MPa-4.21 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2688 MPa-4.21 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2688 MPa-4.21 ms-noise logger-0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2742 MPa-4.18 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2742 MPa-4.18 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2742 MPa-4.18 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2755 MPa-4.38 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2755 MPa-4.38 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2761 MPa-4.42 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2761 MPa-4.42 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2817 MPa-4.52 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2866 MPa-4.50 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.2866 MPa-4.50 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3003 MPa-4.65 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3024 MPa-4.58 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3024 MPa-4.58 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3091 MPa-4.64 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3091 MPa-4.64 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3105 MPa-0.44 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3105 MPa-0.44 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3105 MPa-0.44 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3126 MPa-4.85 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3137 MPa-0.4 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3137 MPa-0.4 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3137 MPa-0.42 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3179 MPa-0.51 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3179 MPa-0.51 ms-hydrophone-4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3179 MPa-0.51 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3179 MPa-0.51 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3181 MPa-0.83 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3181 MPa-0.83 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3181 MPa-0.83 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3181 MPa-0.94 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3181 MPa-0.94 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3181 MPa-0.94 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3189 MPa-0.35 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3189 MPa-0.35 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.32 MPa-NA-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.32 MPa-NA-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.32 MPa-NA-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.32 MPa-NA-noise logger-0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3212 MPa-1.23 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3212 MPa-1.23 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3212 MPa-1.23 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3218 MPa-1.15 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3218 MPa-1.15 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3218 MPa-1.15 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3225 MPa-0.57 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3225 MPa-0.57 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3227 MPa-1.13 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3227 MPa-1.13 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3227 MPa-1.13 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3231 MPa-0.10 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3231 MPa-0.10 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3231 MPa-0.10 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3234 MPa-0.31 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3234 MPa-0.31 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3234 MPa-1.20 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3234 MPa-1.20 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3234 MPa-1.20 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3236 MPa-0.66 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3236 MPa-0.66 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3236 MPa-0.66 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3238 MPa-0.45 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3238 MPa-0.45 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3238 MPa-0.45 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3248 MPa-1.05 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3248 MPa-1.05 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3248 MPa-1.05 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3249 MPa-0.01 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3249 MPa-0.01 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3270 MPa-0.05 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3272 MPa-0.59 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3272 MPa-0.59 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3272 MPa-0.59 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3286 MPa-1.34 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3286 MPa-1.34 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3286 MPa-1.34 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3286 MPa-1.40 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3286 MPa-1.40 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3286 MPa-1.40 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3295 MPa-0.95 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3295 MPa-0.95 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3295 MPa-0.95 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3302 MPa-0.13 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3302 MPa-0.13 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3302 MPa-1.27 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3302 MPa-1.27 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3302 MPa-1.27 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3303 MPa-0.25 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3303 MPa-0.25 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3362 MPa-0.7 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3362 MPa-0.7 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3362 MPa-0.7 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3441 MPa-0.22 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-0.3441 MPa-0.22 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-NA-NA-NA-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-NA-NA-NA-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-NA-NA-NA-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 1-0.25 MPa-NA-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 1-0.25 MPa-NA-hydrophone-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 1-0.25 MPa-NA-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 1-0.25 MPa-NA-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 1-0.25 MPa-NA-noise logger-0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 1-0.25 MPa-NA-noise logger-0-1_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 1-0.32 MPa-NA-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 1-0.32 MPa-NA-hydrophone-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 1-0.32 MPa-NA-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 1-0.32 MPa-NA-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 1-0.32 MPa-NA-noise logger-0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 1-0.32 MPa-NA-noise logger-0-1_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.31 MPa-1.16 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.31 MPa-1.16 ms-hydrophone-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.31 MPa-1.16 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.31 MPa-1.16 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.31 MPa-1.16 ms-noise logger-0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.31 MPa-1.16 ms-noise logger-0-1_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.31 MPa-1.16 ms-noise logger-0-1_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.31 MPa-1.16 ms-noise logger-0-1_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3106 MPa-0.77 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3106 MPa-0.77 ms-hydrophone-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3106 MPa-0.77 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3106 MPa-0.77 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3106 MPa-0.77 ms-noise logger-0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3106 MPa-0.77 ms-noise logger-0-1_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3106 MPa-0.77 ms-noise logger-0-1_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3106 MPa-0.77 ms-noise logger-0-1_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3111 MPa-0.15 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3111 MPa-0.15 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3111 MPa-0.15 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.312 MPa-0.9 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.312 MPa-0.9 ms-hydrophone-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.312 MPa-0.9 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.312 MPa-0.9 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.312 MPa-0.9 ms-noise logger-0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.312 MPa-0.9 ms-noise logger-0-1_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.312 MPa-0.9 ms-noise logger-0-1_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.312 MPa-0.9 ms-noise logger-0-1_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3132 MPa-0.8 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3132 MPa-0.8 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3132 MPa-0.8 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.315 MPa-1.34 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.315 MPa-1.34 ms-hydrophone-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.315 MPa-1.34 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.315 MPa-1.34 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.315 MPa-1.34 ms-noise logger-0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.315 MPa-1.34 ms-noise logger-0-1_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.315 MPa-1.34 ms-noise logger-0-1_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3172 MPa-0.95 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3172 MPa-0.95 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3172 MPa-0.95 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3177 MPa-1.15 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3177 MPa-1.15 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3177 MPa-1.15 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3202 MPa-0.15 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3202 MPa-0.15 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3202 MPa-0.15 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3235 MPa-0.5 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3235 MPa-0.5 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3235 MPa-0.5 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3237 MPa-1.35 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3237 MPa-1.35 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3237 MPa-1.35 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3249 MPa-1.33 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3249 MPa-1.33 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3249 MPa-1.33 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3251 MPa-1.26 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3251 MPa-1.26 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3251 MPa-1.26 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.326 MPa-1.08 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.326 MPa-1.08 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.326 MPa-1.08 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3269 MPa-1.40 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3269 MPa-1.40 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-0.3269 MPa-1.40 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-NA-NA-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-NA-NA-hydrophone-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-NA-NA-hydrophone-0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-NA-NA-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-NA-NA-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-NA-NA-noise logger-0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-NA-NA-noise logger-0-1_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-NA-NA-noise logger-0-1_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-NA-NA-noise logger-0-1_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-NA-NA-noise logger-0-1_6.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-NA-NA-noise logger-0-1_7.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/ductile iron-zone 2-NA-NA-noise logger-0-1_8.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/NA-NA-0.1545 MPa-3.36 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/NA-NA-0.3137 MPa-0.42 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/NA-NA-NA-NA-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/NA-NA-NA-NA-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/NA-NA-NA-NA-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/NA-NA-NA-NA-noise logger-0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.0650 MPa-2.46 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.0650 MPa-2.46 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.0717 MPa-2.09 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.0717 MPa-2.09 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1192 MPa-2.95 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1192 MPa-2.95 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1217 MPa-3.00 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1446 MPa-3.26 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1507 MPa-3.30 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1507 MPa-3.30 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1527 MPa-3.40 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1545 MPa-3.36 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1545 MPa-3.36 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1545 MPa-3.36 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1545 MPa-3.36 ms-noise logger-0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1545 MPa-3.36 ms-noise logger-0-1_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1545 MPa-3.40 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1545 MPa-3.40 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1545 MPa-3.40 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1630 MPa-3.45 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1630 MPa-3.45 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1630 MPa-3.45 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1648 MPa-3.40 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1648 MPa-3.40 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1648 MPa-3.40 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1687 MPa-3.5 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1687 MPa-3.5 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1692 MPa-3.55 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1726 MPa-3.58 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1726 MPa-3.58 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1726 MPa-3.58 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1767 MPa-3.50 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1767 MPa-3.50 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1771 MPa-3.62 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1771 MPa-3.62 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1771 MPa-3.62 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1803 MPa-3.68 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1803 MPa-3.68 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1803 MPa-3.68 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1869 MPa-3.77 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1869 MPa-3.77 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1869 MPa-3.77 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1892 MPa-3.59 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1892 MPa-3.59 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1949 MPa-2.02 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.1949 MPa-2.02 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2095 MPa-3.70 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2095 MPa-3.70 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2233 MPa-3.77 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2233 MPa-3.77 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2242 MPa-3.90 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2242 MPa-3.90 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2269 MPa-3.95 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2269 MPa-3.95 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2283 MPa-3.80 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2283 MPa-3.80 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2320 MPa-3.78 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2320 MPa-3.78 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2339 MPa-4.20 ms-hydrophone-2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2339 MPa-4.20 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2339 MPa-4.20 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2349 MPa-4.10 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2349 MPa-4.10 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2349 MPa-4.10 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2377 MPa-3.95 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2405 MPa-4.00 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2405 MPa-4.00 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2425 MPa-3.97 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2425 MPa-3.97 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2425 MPa-4.01 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2425 MPa-4.01 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2428 MPa-3.92 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2428 MPa-3.92 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2437 MPa-3.98 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2464 MPa-4.30 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2495 MPa-4.33 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2495 MPa-4.33 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2495 MPa-4.33 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2580 MPa-4.35 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2630 MPa-4.11 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2630 MPa-4.11 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2672 MPa-4.07 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2672 MPa-4.07 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2688 MPa-4.21 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2742 MPa-4.18 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2742 MPa-4.18 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2755 MPa-4.38 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2755 MPa-4.38 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2761 MPa-4.42 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2761 MPa-4.42 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2817 MPa-4.52 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2866 MPa-4.50 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.2866 MPa-4.50 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3003 MPa-4.65 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3024 MPa-4.58 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3047 MPa-0.73 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3047 MPa-0.73 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.306 MPa-0.68 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.306 MPa-0.68 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3091 MPa-4.64 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3091 MPa-4.64 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3110 MPa-0.5 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3110 MPa-0.5 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3126 MPa-4.85 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3130 MPa-0.38 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3130 MPa-0.38 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3138 MPa-0.69 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3138 MPa-0.69 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3153 MPa-0.57 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3162 MPa-0.5 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.32 MPa-NA-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3202 MPa-0.60 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3202 MPa-0.75 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3210 MPa-0.2 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3217 MPa-0.90 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.322 MPa-0.11 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.322 MPa-0.11 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3223 MPa-1.00 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3223 MPa-1.00 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3223 MPa-1.15 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3223 MPa-1.15 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3235 MPa-0.81 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3235 MPa-0.81 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3244 MPa-0.22 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3244 MPa-0.22 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3244 MPa-0.35 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3249 MPa-1.68 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3249 MPa-1.68 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3249 MPa-1.72 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3249 MPa-1.72 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3256 MPa-0.52 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3256 MPa-0.52 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3265 MPa-1.62 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3265 MPa-1.62 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3267 MPa-0.95 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3267 MPa-0.95 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3272 MPa-1.12 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3272 MPa-1.12 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3280 MPa-1.46 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3280 MPa-1.46 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3302 MPa-1.14 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3302 MPa-1.14 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3302 MPa-1.44 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3302 MPa-1.44 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3334 MPa-0.82 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3334 MPa-0.82 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3334 MPa-0.94 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-0.3334 MPa-0.94 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-NA-NA-NA-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 1-0.25 MPa-NA-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 1-0.25 MPa-NA-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 1-0.25 MPa-NA-noise logger-0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 1-0.32 MPa-NA-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 1-0.32 MPa-NA-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 1-0.32 MPa-NA-noise logger-0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 1-0.32 MPa-NA-noise logger-0-1_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.3034 MPa-1.55 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.3034 MPa-1.55 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.3034 MPa-1.55 ms-noise logger-0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.3034 MPa-1.55 ms-noise logger-0-1_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.305 MPa-1.6 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.305 MPa-1.6 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.305 MPa-1.6 ms-noise logger-0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.3053 MPa-1.6 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.3053 MPa-1.6 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.313 MPa-0.52 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.313 MPa-0.52 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.3171 MPa-0.57 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.3171 MPa-0.57 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.3172 MPa-0.95 ms-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.3172 MPa-0.95 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.3172 MPa-0.95 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.3194 MPa-1.64 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.3194 MPa-1.64 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.32 MPa-1.26 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.32 MPa-1.26 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.322 MPa-1.55 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.322 MPa-1.55 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.3221 MPa-0.08 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.3245 MPa-1.68 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.3245 MPa-1.68 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.326 MPa-0.18 ms-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-0.326 MPa-0.18 ms-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-NA-NA-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-NA-NA-hydrophone-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-NA-NA-hydrophone-0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-NA-NA-hydrophone-0-1_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-NA-NA-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-NA-NA-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-NA-NA-noise logger-0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-NA-NA-noise logger-0-1_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-NA-NA-noise logger-0-1_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-NA-NA-noise logger-0-1_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pe-zone 2-NA-NA-noise logger-0-1_6.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pvc-zone 1-0.25 MPa-NA-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pvc-zone 1-0.25 MPa-NA-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pvc-zone 1-0.25 MPa-NA-noise logger-0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pvc-zone 1-0.32 MPa-NA-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pvc-zone 1-0.32 MPa-NA-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pvc-zone 1-0.32 MPa-NA-noise logger-0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/pvc-zone 1-0.32 MPa-NA-noise logger-0-1_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/steel-zone 1-0.25 MPa-NA-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/steel-zone 1-0.25 MPa-NA-hydrophone-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/steel-zone 1-0.25 MPa-NA-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/steel-zone 1-0.25 MPa-NA-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/steel-zone 1-0.25 MPa-NA-noise logger-0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/steel-zone 1-0.25 MPa-NA-noise logger-0-1_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/steel-zone 1-0.32 MPa-NA-hydrophone-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/steel-zone 1-0.32 MPa-NA-hydrophone-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/steel-zone 1-0.32 MPa-NA-noise logger-0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/steel-zone 1-0.32 MPa-NA-noise logger-0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/steel-zone 1-0.32 MPa-NA-noise logger-0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/leak acoustic data/leak acoustic data/steel-zone 1-0.32 MPa-NA-noise logger-0-1_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/desktop.ini | Source file preserved; specialized format interpretation not confirmed | 31634 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_0-1_10.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_0-1_11.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_0-1_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_0-1_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_0-1_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_0-1_6.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_0-1_7.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_0-1_8.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_0-1_9.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_1-2_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_1-2_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_1-2_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_2-3_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_2-3_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_2-3_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_2-3_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_2-3_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_3-4_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_4-5_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_4-5_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_4-5_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_4-5_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-hydrophone_4-5_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_0-1_10.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_0-1_11.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_0-1_12.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_0-1_13.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_0-1_14.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_0-1_15.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_0-1_16.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_0-1_17.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_0-1_18.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_0-1_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_0-1_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_0-1_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_0-1_6.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_0-1_7.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_0-1_8.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_0-1_9.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_1-2_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_1-2_10.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_1-2_11.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_1-2_12.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_1-2_13.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_1-2_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_1-2_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_1-2_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_1-2_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_1-2_6.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_1-2_7.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_1-2_8.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_1-2_9.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_2-3_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_2-3_10.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_2-3_11.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_2-3_12.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_2-3_13.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_2-3_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_2-3_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_2-3_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_2-3_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_2-3_6.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_2-3_7.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_2-3_8.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_2-3_9.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_3-4_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_3-4_10.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_3-4_11.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_3-4_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_3-4_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_3-4_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_3-4_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_3-4_6.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_3-4_7.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_3-4_8.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_3-4_9.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_4-5_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_4-5_10.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_4-5_11.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_4-5_12.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_4-5_13.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_4-5_14.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_4-5_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_4-5_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_4-5_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_4-5_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_4-5_6.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_4-5_7.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_4-5_8.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-NA-NA-NA-noise logger_4-5_9.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 1-NA-NA-hydrophone_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 1-NA-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 1-NA-NA-noise logger_0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 1-NA-NA-noise logger_0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 1-NA-NA-noise logger_0-1_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 1-NA-NA-noise logger_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 1-NA-NA-noise logger_1-2_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 1-NA-NA-noise logger_1-2_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 1-NA-NA-noise logger_1-2_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 1-NA-NA-noise logger_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 1-NA-NA-noise logger_2-3_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 1-NA-NA-noise logger_2-3_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 1-NA-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-hydrophone_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-hydrophone_0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-hydrophone_0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-hydrophone_0-1_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-hydrophone_0-1_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-hydrophone_0-1_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-hydrophone_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-hydrophone_1-2_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-hydrophone_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-hydrophone_2-3_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-hydrophone_2-3_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-hydrophone_2-3_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-hydrophone_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-hydrophone_3-4_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-hydrophone_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-hydrophone_4-5_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-hydrophone_4-5_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-hydrophone_4-5_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_0-1_10.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_0-1_11.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_0-1_12.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_0-1_13.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_0-1_14.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_0-1_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_0-1_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_0-1_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_0-1_6.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_0-1_7.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_0-1_8.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_0-1_9.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_1-2_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_1-2_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_1-2_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_1-2_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_1-2_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_1-2_6.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_2-3_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_2-3_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_2-3_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_2-3_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_2-3_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_2-3_6.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_2-3_7.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_3-4_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_3-4_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_3-4_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_3-4_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_3-4_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_3-4_6.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_4-5_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_4-5_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_4-5_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_4-5_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/ductile iron-zone 2-NA-NA-noise logger_4-5_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/NA-NA-NA-NA-hydrophone_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/NA-NA-NA-NA-hydrophone_0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/NA-NA-NA-NA-hydrophone_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/NA-NA-NA-NA-hydrophone_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/NA-NA-NA-NA-hydrophone_2-3_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/NA-NA-NA-NA-hydrophone_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/NA-NA-NA-NA-noise logger_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/NA-NA-NA-NA-noise logger_2-3_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/NA-NA-NA-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/NA-NA-NA-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/NA-zone 2-NA-NA-hydrophone_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/NA-zone 2-NA-NA-hydrophone_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/NA-zone 2-NA-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/NA-zone 2-NA-NA-noise logger_0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/NA-zone 2-NA-NA-noise logger_1-2_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/NA-zone 2-NA-NA-noise logger_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/NA-zone 2-NA-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/NA-zone 2-NA-NA-noise logger_3-4_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/NA-zone 2-NA-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/NA-zone 2-NA-NA-noise logger_4-5_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-hydrophone_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-hydrophone_0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-hydrophone_0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-hydrophone_0-1_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-hydrophone_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-hydrophone_1-2_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-hydrophone_1-2_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-hydrophone_1-2_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-hydrophone_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-hydrophone_2-3_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-hydrophone_2-3_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-hydrophone_2-3_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-hydrophone_2-3_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-hydrophone_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-hydrophone_3-4_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-hydrophone_3-4_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-hydrophone_3-4_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-hydrophone_3-4_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-hydrophone_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_0-1_10.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_0-1_11.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_0-1_12.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_0-1_13.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_0-1_14.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_0-1_15.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_0-1_16.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_0-1_17.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_0-1_18.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_0-1_19.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_0-1_20.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_0-1_21.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_0-1_22.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_0-1_23.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_0-1_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_0-1_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_0-1_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_0-1_6.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_0-1_7.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_0-1_8.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_0-1_9.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_1-2_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_1-2_10.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_1-2_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_1-2_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_1-2_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_1-2_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_1-2_6.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_1-2_7.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_1-2_8.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_1-2_9.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_2-3_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_2-3_10.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_2-3_11.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_2-3_12.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_2-3_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_2-3_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_2-3_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_2-3_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_2-3_6.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_2-3_7.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_2-3_8.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_2-3_9.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_3-4_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_3-4_10.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_3-4_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_3-4_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_3-4_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_3-4_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_3-4_6.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_3-4_7.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_3-4_8.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_3-4_9.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_4-5_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_4-5_10.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_4-5_11.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_4-5_12.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_4-5_13.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_4-5_14.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_4-5_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_4-5_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_4-5_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_4-5_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_4-5_6.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_4-5_7.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_4-5_8.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-NA-NA-NA-noise logger_4-5_9.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 1-NA-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 1-NA-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_0-1_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_0-1_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_0-1_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_0-1_6.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_1-2_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_1-2_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_2-3_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_2-3_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_2-3_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_2-3_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_2-3_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_2-3_6.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_3-4_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_3-4_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_3-4_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_3-4_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_3-4_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_3-4_6.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_4-5_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_4-5_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_4-5_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-hydrophone_4-5_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_0-1_10.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_0-1_11.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_0-1_12.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_0-1_13.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_0-1_14.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_0-1_15.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_0-1_16.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_0-1_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_0-1_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_0-1_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_0-1_6.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_0-1_7.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_0-1_8.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_0-1_9.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_1-2_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_1-2_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_1-2_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_1-2_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_1-2_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_1-2_6.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_2-3_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_2-3_10.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_2-3_11.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_2-3_12.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_2-3_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_2-3_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_2-3_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_2-3_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_2-3_6.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_2-3_7.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_2-3_8.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_2-3_9.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_3-4_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_3-4_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_3-4_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_3-4_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_3-4_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_3-4_6.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_4-5_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_4-5_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_4-5_3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_4-5_4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_4-5_5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pe-zone 2-NA-NA-noise logger_4-5_6.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pvc-zone 1-NA-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pvc-zone 1-NA-NA-noise logger_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/pvc-zone 1-NA-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/steel-zone 1-NA-NA-hydrophone_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/steel-zone 1-NA-NA-hydrophone_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/steel-zone 1-NA-NA-noise logger_0-1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/steel-zone 1-NA-NA-noise logger_0-1_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/steel-zone 1-NA-NA-noise logger_0-1_2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/steel-zone 1-NA-NA-noise logger_1-2.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/steel-zone 1-NA-NA-noise logger_2-3.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/steel-zone 1-NA-NA-noise logger_3-4.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/steel-zone 1-NA-NA-noise logger_3-4_1.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |
| Zendo_Dataset/no leak acoustic data/no leak acoustic data/steel-zone 1-NA-NA-noise logger_4-5.wav | Source file preserved; specialized format interpretation not confirmed | 16044 |

### Tables auditables
| Fichier | Table | Lignes hors en-tête supposé | Colonnes |
|---|---|---:|---:|

Le notebook a une section dédiée avec inventaire, dictionnaire de toutes les variables, statistiques, valeurs manquantes, distributions, corrélations et analyse temporelle/spatiale quand les formats le permettent. Les valeurs calculées sont descriptives. Les éventuelles erreurs de lecteur sont indiquées dans l'audit. Ne pas utiliser des identifiants, labels ou séries d'un réseau non vérifié comme mesures Balerma.
Les documents source et droits de redistribution doivent être vérifiés avant diffusion.
<!-- ZENDO_DATASET_END -->
