# Smart Water Management — Projet Irrigation (Thèmes 4.1 et 4.2)

Ce dépôt regroupe les travaux des deux équipes sur la gestion intelligente de l'eau agricole :

- **`theme 4_1/` — Jumeau numérique des réseaux hydrauliques pour la détection des pertes et l'optimisation :** version V2 du réseau pressurisé Balerma, simulation hydraulique (pressions/débits et fuites), données synthétiques pour le Deep Learning, sources agricoles et acoustiques complémentaires, notebook et métadonnées.
- **`theme 4_2/` — Système intelligent multimodal et adaptatif de phénotypage comportemental hydrique et de prévision de la demande :** notebook et rapport de la seconde équipe, associés aux données agricoles fournies séparément dans la release.

Les deux thèmes conservent leurs données et leurs analyses indépendantes. La documentation technique ci-dessous concerne principalement le thème 4.1.

> **Positionnement scientifique :** aucun détecteur de fuites entraîné et validé sur un réseau réel, ni système de streaming opérationnel, n'est revendiqué à ce stade. Les données hydrauliques **Balerma** sont **simulées** sous EPANET 2.2. Les jeux **Arnesano**, **Doukkala** et **Zenodo 2026 (acoustique)** sont des sources externes indépendantes qui ne sont jamais fusionnées avec Balerma.

---

## 1. Guide de téléchargement et de consultation (sans recalcul)

**Pour le professeur et les membres de l'équipe :** les scripts et notebooks Jupyter des deux thèmes sont organisés dans leurs dossiers respectifs, avec ce README commun à la racine du dépôt GitHub. Les données complètes sont distribuées séparément via GitHub Releases afin d'éviter les limites Git/Git LFS. **Aucun recalcul hydraulique n'est nécessaire** pour consulter les données et les analyses existantes.

### 1.1 Télécharger le dépôt

Ouvrir [smart-water-management](https://github.com/ayoubsacha/smart-water-management), puis **Code → Download ZIP** et décompresser dans un dossier neuf. Ou via Git :

```bash
git clone https://github.com/ayoubsacha/smart-water-management.git
cd smart-water-management
```

### 1.2 Télécharger les données de la release

Ouvrir la [release publique data-complete](https://github.com/ayoubsacha/smart-water-management/releases/tag/data-complete) et télécharger **les cinq archives ZIP du thème 4.1** ainsi que le [manifeste des fichiers et SHA-256](https://github.com/ayoubsacha/smart-water-management/releases/download/data-complete/complete_dataset_manifest.json) :

- [smart-water-all-data-v2-part-01.zip](https://github.com/ayoubsacha/smart-water-management/releases/download/data-complete/smart-water-all-data-v2-part-01.zip)
- [smart-water-all-data-v2-part-02.zip](https://github.com/ayoubsacha/smart-water-management/releases/download/data-complete/smart-water-all-data-v2-part-02.zip)
- [smart-water-all-data-v2-part-03.zip](https://github.com/ayoubsacha/smart-water-management/releases/download/data-complete/smart-water-all-data-v2-part-03.zip)
- [smart-water-all-data-v2-part-04.zip](https://github.com/ayoubsacha/smart-water-management/releases/download/data-complete/smart-water-all-data-v2-part-04.zip)
- [smart-water-all-data-v2-part-05.zip](https://github.com/ayoubsacha/smart-water-management/releases/download/data-complete/smart-water-all-data-v2-part-05.zip)

Les cinq archives du thème 4.1 sont autonomes (~242 Mio au total). **Extraire également la cinquième archive**, et ne pas les confondre avec le ZIP automatique « Source code » de GitHub.

**Thème 4.2 :** télécharger également [water_management_theme2_.zip](https://github.com/ayoubsacha/smart-water-management/releases/download/data-complete/water_management_theme2_.zip), fourni par la seconde équipe (~5,9 Mio). Les six archives sont disponibles dans la même release. Le manifeste SHA-256 cité ci-dessus concerne les données du thème 4.1.

### 1.3 Extraire les archives dans les dossiers correspondants

- **Thème 4.1 :** décompresser chacune des cinq archives `smart-water-all-data-v2-part-*.zip` directement dans `smart-water-management/theme 4_1/`, sans créer de sous-dossier par ZIP. Conserver les chemins internes.
- **Thème 4.2 :** décompresser `water_management_theme2_.zip` dans `smart-water-management/theme 4_2/`, en conservant l'arborescence fournie par la seconde équipe.

Ne pas mélanger les données des deux thèmes.

### 1.4 Ouvrir et consulter les notebooks Jupyter

- **Thème 4.1 :** [Analyse_donnees_irrigation_V2_compact.ipynb](./theme%204_1/Analyse_donnees_irrigation_V2_compact.ipynb), inventaire, qualité des données et EDA (Balerma V2, Arnesano, Doukkala et signaux acoustiques).
- **Thème 4.2 :** [Analyse_Smart_Water_Agriculture_theme_42.ipynb](./theme%204_2/Analyse_Smart_Water_Agriculture_theme_42.ipynb) et [rapport de la seconde équipe](./theme%204_2/Rapport_Smart_Water_Agriculture%281%29_theme42.docx).

```bash
python -m pip install numpy pandas matplotlib jupyter nbconvert
jupyter notebook
```

Depuis l'interface Jupyter, ouvrir le notebook du thème souhaité dans son dossier.

* `rasterio` peut être installé en complément pour l'analyse géospatiale du GeoTIFF Doukkala (thème 4.1).
* Pour le thème 4.1, les résultats et graphiques déjà enregistrés peuvent être consultés sans recalcul. **Run All** permet de recalculer l'EDA après extraction complète des données.

---

## 2. Objectif et périmètre (articulation volets 4.1 et 4.2)

Le projet s'inscrit dans une architecture globale combinant deux volets complémentaires :

- **Volet 4.1 — Réseau pressurisé, suivi hydraulique et fuites :** construction d'un jeu de données simulé rigoureux sur le réseau Balerma (EPANET 2.2) et préparation d'une chaîne de détection/localisation de fuites (séries temporelles BiLSTM et graphe GNN). L'exploration d'un jeu acoustique indépendant (**Zenodo 2026**) prépare également une piste complémentaire de détection de fuites par le son.
- **Volet 4.2 — Phénotypage hydrique et prévision de la demande agricole :** travaux de la seconde équipe, documentés dans `theme 4_2/` et associés à leur propre archive de données. Les jeux **Arnesano** (observations sol/météo, actionneurs, volumes estimés) et **Doukkala** (estimation d'irrigation spatialisée), conservés dans le thème 4.1, fournissent aussi un contexte agronomique pour une éventuelle articulation future entre les deux volets. Ils ne sont pas injectés directement comme mesures de terrain dans Balerma.

---

## 3. Thème 4.1 — Évolution V1 → V2 : pourquoi une nouvelle simulation ?

Nos recherches n'ont pas identifié de jeu de données public réunissant un même réseau d'irrigation réel, sa topologie complète, ses séries temporelles de pression/débit et des incidents de fuite étiquetés. La **V2** a donc été reconstruite de zéro de manière indépendante (sans écraser la V1) pour produire des données exploitables par des modèles de Deep Learning sans biais ni fuite d'information :

| Critère | Approche initiale (V1) | Nouvelle approche (V2 indépendante) |
| :--- | :--- | :--- |
| **Mode de calcul hydraulique** | DDA (*Demand-Driven Analysis*) | **PDA (*Pressure-Driven Analysis*)** pour un comportement réaliste en baisse de pression |
| **Variabilité réseau** | Profils et rugosités figés | **Demandes stochastiques** et **rugosités perturbées** par scénario |
| **Mesures capteurs** | Sorties idéales ou peu réalistes | Double jeu **propre (`X_clean`) / bruité (`X_noisy`)** simulant le bruit SCADA |
| **Diversité des fuites** | Scénarios limités | **Fuites abruptes** (3 segments : `before`, `active`, `after`) et **progressives en rampe** sur 4 paliers (6 segments : `before`, `active_r1..r4`, `after`) |
| **Validation Deep Learning** | Risque de surapprentissage sur mêmes nœuds | **Partitionnement strict par jonction** (disjonction `train` / `val` / `test` vérifiée par `verify_v2.py`) |
| **Reproductibilité** | Scripts bruts | Empreintes SHA-256, `source_manifest.json`, `verification_v2.json` et `REPORT_V2.md` |

---

## 4. Thème 4.1 — Datasets intégrés et sources publiques

| Source | Région / Origine | Nature | Volume et contenu principal | Rôle dans le projet | Licence & lien |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Balerma (V2)** | Almería, Espagne | **Modèle public + simulation EPANET 2.2** | 443 jonctions, 454 conduites, 4 réservoirs (`G_38`, `G_43`, `G_44`, `G_88`). **200 scénarios** (40 normaux + 160 fuites), **40 capteurs virtuels** (24 pressions en `mH2O`, 16 débits signés en `L/s`), 7 jours au pas de 15 min (**673 instants**). | Cœur du volet **4.1** : entraînement et évaluation de modèles temporels et graphes (détection/localisation). | CC BY-NC 4.0 — [Benchmark](https://waterfutures.github.io/WaterBenchmarkHub/benchmarks/network-Balerma.html), [DOI](https://doi.org/10.1029/2005WR004383) |
| **Acoustique (Zenodo 2026)** | Dongguan, Chine | **Enregistrements expérimentaux réels** | **1 000 fichiers WAV** répartis en 3 classes (`leak`, `no_leak`, `environmental_noise`). | Volet **4.1** complémentaire : exploration audio de signatures de fuite (indépendant de Balerma). | Voir fiche source — [Zenodo 18631450](https://doi.org/10.5281/zenodo.18631450) |
| **Arnesano** | Lecce, Italie | **Observations + estimations/inférences** | 11 tables (3 755 083 lignes documentées, recouvrements possibles) : sol, météo locale, états d'actionneurs réels/inférés, volumes estimés. | Contexte agronomique et interface future avec le volet **4.2**. | CC BY 4.0 — [DOI](https://doi.org/10.17632/c837v6p8ph.2) |
| **Doukkala** | Maroc | **Estimation spatiale modélisée** | 1 raster GeoTIFF (2017) d'estimation d'irrigation (unité/agrégation à confirmer). | Contexte spatial et illustration agricole (volet **4.2**). | CC BY 4.0 — [Zenodo 13811232](https://zenodo.org/records/13811232) |

Voir `theme 4_1/water_management_data/catalog.md` et `theme 4_1/water_management_data/dataset_catalog.csv` pour les métadonnées détaillées, limites et attributions d'origine.

---

## 5. Organisation complète du dépôt (après extraction)

```text
smart-water-management/
├── README.md
├── theme 4_1/
│   ├── Analyse_donnees_irrigation_V2_compact.ipynb  # EDA du thème 4.1
│   ├── source_manifest.json                  # Chemins et SHA-256 des sources copiées
│   ├── water_management_data/                # Données publiques originales + catalogue
│   │   ├── network_models/Balerma.inp
│   │   ├── irrigation_demand/
│   │   ├── sensor_data/
│   │   ├── additional_datasets/              # Données externes dont Zenodo 2026 (acoustique)
│   │   ├── catalog.md
│   │   └── dataset_catalog.csv
│   ├── balerma_simulation/                   # Pipeline de génération et vérification V2
│   │   ├── upstream/                         # Scripts initiaux archivés avant garde-fous V2
│   │   ├── model_design.py                   # Conception opérationnelle adaptée V2
│   │   ├── run_simulation.py                 # Exécution EPANET 2.2 par segments
│   │   ├── verify_v2.py                      # Contrôle indépendant des tenseurs et splits
│   │   ├── simulation_config.json            # Configuration de base (entrée)
│   │   ├── epanet_toolkit.py                 # Interface Python vers le solveur
│   │   ├── solver/                           # Bibliothèque EPANET (epanet22.dll) et licences
│   │   ├── PATCH_NOTES.md                    # Détail des correctifs et garde-fous V2
│   │   └── requirements_v2.txt               # Dépendances de reconstruction
│   ├── simulation_outputs/                   # Sorties V2 prêtes à l'emploi
│   │   ├── balerma_dl_dataset.npz            # FICHIER CENTRAL pour le Deep Learning (~39,5 Mo)
│   │   ├── scenario_inputs.npz               # Entrées stochastiques (reproductibilité)
│   │   ├── sensor_metadata.csv               # Dictionnaire des 40 capteurs virtuels
│   │   ├── sensor_readings.csv               # Séries propres (format long CSV)
│   │   ├── sensor_readings_noisy.csv         # Séries bruitées (format long CSV)
│   │   ├── leak_ground_truth.csv             # Résumé événementiel des fuites (vérité terrain)
│   │   ├── node_group_metadata.csv           # Répartition des 443 jonctions en 4 groupes
│   │   ├── demand_patterns.csv               # Profils nominaux de demande
│   │   ├── scenario_quality.csv              # Contrôle qualité par scénario
│   │   ├── ground_truth/                     # Vérité terrain pas à pas (leak_flow_timeseries.csv)
│   │   ├── models/scenarios/                 # Modèles EPANET par segment (S0000 à S0199)
│   │   ├── reports/                          # Rapports natifs .rpt et audit hydraulique global
│   │   ├── run_summary.json                  # Résumé d'exécution et empreintes
│   │   ├── verification_v2.json              # Preuve automatisée des contrôles V2
│   │   └── REPORT_V2.md                      # Synthèse lisible des résultats V2
│   ├── logs/                                 # Journaux bruts (simulation, vérification, notebook)
│   └── build_log.json
└── theme 4_2/
    ├── Analyse_Smart_Water_Agriculture_theme_42.ipynb
    ├── Rapport_Smart_Water_Agriculture(1)_theme42.docx
    └── [Données extraites de water_management_theme2_.zip]
```

---

## 6. Thème 4.1 — Quel fichier utiliser pour entraîner un modèle ?

### Pour le Deep Learning hydraulique (BiLSTM / GNN — Google Colab ou local)
Vous n'avez besoin d'importer **qu'un seul fichier** : **`theme 4_1/simulation_outputs/balerma_dl_dataset.npz`**.

- **Entrées (features) :** `X_clean` ou `X_noisy` de forme `(200, 673, 40)` (scénarios × pas de temps × capteurs), ainsi que la topologie nominale du graphe (`node_features`, `edge_index`, `edge_attr`).
- **Cibles (labels — à ne jamais inclure dans les entrées) :** `y_active`, `y_leak_flow`, `y_node_idx`, `y_group_idx`, `y_is_incipient`.
- **Splits :** utiliser les partitions fournies (`train` / `val` / `test`) qui garantissent l'absence de fuite de données sur les jonctions testées.

Les fichiers `.inp` et `.rpt` dans `theme 4_1/simulation_outputs/models/` et `theme 4_1/simulation_outputs/reports/` servent uniquement à l'audit physique et à la traçabilité.

### Pour le rendu et l'audit scientifique
Consulter directement :
- **`theme 4_1/Analyse_donnees_irrigation_V2_compact.ipynb`** (analyses visuelles et statistiques),
- **`theme 4_1/simulation_outputs/REPORT_V2.md`** (bilan chiffré de la simulation),
- **`theme 4_1/simulation_outputs/verification_v2.json`** (validation automatisée des tenseurs et splits).

---

## 7. Thème 4.1 — Reconstruction optionnelle (développeurs uniquement)

Pour relancer intégralement la simulation ou la vérification :

```bash
cd "theme 4_1"
python -m pip install -r balerma_simulation/requirements_v2.txt
python balerma_simulation/run_simulation.py
python balerma_simulation/verify_v2.py
```

> **Note système :** le pipeline repose par défaut sur la bibliothèque Windows x64 `balerma_simulation/solver/epanet22.dll`. Sous Linux ou macOS, fournir le chemin vers une bibliothèque EPANET 2.2 compilée localement via l'option `--epanet-lib` (si supportée par le lanceur).
