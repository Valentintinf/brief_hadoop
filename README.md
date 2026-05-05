# TP Data Lake Vélo Lyon

Projet d'étude autour d'un mini data lake Hadoop pour des données de stations Vélo Lyon.

## Objectif

Construire un pipeline simple :

1. ingestion de données JSON brutes dans HDFS
2. transformations avec Hadoop Streaming en Python
3. préparation des jeux de données pour Hive
4. réponse à des questions métier

## Structure du projet

```text
brief_hadoop/
├── config/
│   └── hadoop/
│       ├── core-site.xml
│       └── hdfs-site.xml
├── data/
│   └── samples/
│       ├── mr1/
│       │   └── input.jsonl
│       └── mr2/
│           └── input.jsonl
├── jobs/
│   ├── mr1/
│   │   ├── mapper.py
│   │   └── reducer.py
│   └── mr2/
│       ├── mapper.py
│       └── reducer.py
├── scripts/
│   ├── bootstrap/
│   │   ├── start-datanode.sh
│   │   └── start-namenode.sh
│   ├── hdfs/
│   │   └── init_data_lake.sh
│   └── jobs/
│       ├── run_mr1_hadoop_demo.sh
│       ├── run_mr2_hadoop_demo.sh
│       ├── test_mr1_local.sh
│       └── test_mr2_local.sh
└── docker-compose.yml
```

## Pourquoi cette structure

- `config/` : configuration technique du cluster
- `data/samples/` : jeux d'essai versionnables
- `jobs/` : logique métier MapReduce, rangée par job
- `scripts/` : scripts d'exploitation, de bootstrap et de tests

L'idée est d'éviter les fichiers Python à la racine et de séparer clairement :
- ce qui est de la configuration
- ce qui est du code
- ce qui est de la donnée de test
- ce qui est de l'automatisation

## Démarrage du cluster

Lancer les conteneurs :

```bash
docker-compose up -d
```

Vérifier l'état :

```bash
docker-compose ps
```

Interface web du NameNode :

- `http://localhost:9870`

## Initialisation HDFS

Une fois le cluster démarré, créer l'arborescence du data lake :

```bash
bash scripts/hdfs/init_data_lake.sh
```

Ce script encapsule le `docker-compose exec` vers le conteneur `namenode`.

## MR1 - Load Factor

Fichiers :

- `jobs/mr1/mapper.py`
- `jobs/mr1/reducer.py`
- `data/samples/mr1/input.jsonl`

Test local :

```bash
bash scripts/jobs/test_mr1_local.sh
```

Démo Hadoop Streaming :

```bash
bash scripts/jobs/run_mr1_hadoop_demo.sh
```

Ce job calcule :

- le `load_factor` par station
- la validité fonctionnelle d'un échantillon
- la moyenne et l'écart-type par station

Sortie attendue sur l'échantillon :

```text
2010    0.045   0.037   3   3
2025    0.900   0.000   1   2
3090    0.500   0.000   1   1
```

## MR2 - Anomalies

Fichiers :

- `jobs/mr2/mapper.py`
- `jobs/mr2/reducer.py`
- `data/samples/mr2/input.jsonl`

Test local :

```bash
bash scripts/jobs/test_mr2_local.sh
```

Démo Hadoop Streaming :

```bash
bash scripts/jobs/run_mr2_hadoop_demo.sh
```

Ce job détecte :

- `NO_UPDATE`
- `FULL_STANDS`
- `ZERO_BIKES`

Sortie attendue sur l'échantillon :

```text
2010    0%      3   ZERO_BIKES
2025    50%     1   FULL_STANDS
3090    50%     1   NO_UPDATE
4040    100%    0   NONE
5050    100%    0   NONE
```

## Spécification fonctionnelle du TP

Le sujet impose à terme :

1. un stockage HDFS en zones `raw`, `processed`, `analytics`
2. 4 jobs Hadoop Streaming Python
3. des tables Hive externes
4. des requêtes métier
5. idéalement une traçabilité Atlas

Les jobs attendus sont :

- `MR1` : calcul du taux de charge des stations
- `MR2` : détection d'anomalies
- `MR3` : agrégats horaire/quartier
- `MR4` : heatmap stratégique d'investissement

## Convention de nommage

On suit ici une convention simple :

- les répertoires portent la responsabilité : `jobs`, `scripts`, `config`, `data`
- chaque job a son propre dossier : `jobs/mr1`, `jobs/mr2`
- les fichiers d'entrée de test sont en `jsonl`
- les scripts shell sont nommés avec un verbe : `start-*`, `test_*`, `init_*`

## Prochaines étapes

- ajouter `MR3` dans `jobs/mr3/`
- ajouter `MR4` dans `jobs/mr4/`
- créer des scripts de lancement Hadoop pour chaque job
- préparer les tables Hive
