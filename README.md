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
