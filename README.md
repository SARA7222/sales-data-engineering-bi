# Projet Pipeline Data Engineering & BI — Sales Analytics

Projet pédagogique de bout en bout : **Excel → Pandas/NumPy → SQL (modèle en étoile) → PySpark → S3 optionnel → Power BI**.

## Cas métier
Analyser les ventes d'une boutique : chiffre d'affaires net, commandes, quantités, produits, catégories, régions et évolution mensuelle. Le fichier `data/raw/sales_raw.xlsx` est un jeu de données synthétique créé pour s'entraîner ; il contient volontairement quelques valeurs manquantes, une ligne dupliquée et une quantité invalide.

## Architecture
1. **Ingestion** : `pandas.read_excel()` lit l'Excel.
2. **Qualité & préparation** : normalisation, conversion de types, `dropna`, `drop_duplicates`, règles métier et calcul vectorisé du montant net.
3. **SQL** : création des dimensions `dim_date`, `dim_customer`, `dim_product` et de la table de faits `fact_sales` dans SQLite.
4. **PySpark** : agrégation mensuelle distribuée ; les transformations sont lazy, `write()` déclenche l'exécution.
5. **AWS S3 (optionnel)** : script d'upload du CSV curated vers un bucket existant.
6. **Power BI** : relations, mesures DAX et plan de dashboard documentés dans `powerbi/`.

## Démarrage local
Python 3.10+ recommandé.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python src/etl_pandas.py
pytest -q
```

Le pipeline crée `data/processed/sales_clean.csv`, un Parquet si `pyarrow` est installé, et `sales_warehouse.db`. Le CSV permet de continuer même si Parquet n'est pas disponible.

## PySpark
Après l'ETL :

```bash
spark-submit spark/aggregate_sales.py
```

Résultat : `data/processed/spark_monthly_revenue/` en Parquet. PySpark nécessite un environnement Java compatible.

## AWS S3 — étape facultative
Créer/configurer toi-même un bucket privé dans AWS, activer le blocage d'accès public et le chiffrement, puis configurer les credentials via AWS CLI/IAM Role. Ne jamais écrire les clés AWS dans le code.

```bash
# Windows PowerShell
$env:S3_BUCKET="nom-de-ton-bucket"
$env:AWS_REGION="eu-west-1"
python src/upload_s3.py
```

Le script envoie `sales_clean.csv` vers `s3://<bucket>/sales/curated/`. Aucun bucket AWS n'est créé par ce dépôt.

## Power BI
Suivre `powerbi/dashboard_guide.md` et copier les mesures de `powerbi/measures.dax`. Le `.pbix` est à créer dans Power BI Desktop.

## SQL
Les requêtes d'analyse sont dans `sql/analysis_queries.sql`. La base SQLite est créée par l'ETL.

## CI
GitHub Actions exécute les tests et l'ETL à chaque push/PR. Aucun déploiement cloud automatique n'est configuré.

## Limites et hypothèses
- Données synthétiques, pas de données d'entreprise.
- `order_id` est considéré unique ; confirmer cette règle dans un vrai contexte.
- Le traitement Pandas/SQLite est adapté à la démonstration locale, pas à un volume massif.
- PySpark illustre le traitement distribué mais l'exécution réelle dépend d'un environnement Spark/Java.
- S3 est optionnel et nécessite un compte AWS, un bucket et des permissions configurés.
- Le dashboard PBIX n'est pas généré automatiquement.

## Structure
```text
data/raw/                 # Excel source
src/                      # ETL Pandas + upload S3
sql/                      # schéma et requêtes
spark/                    # job PySpark
tests/                    # tests unitaires
powerbi/                  # DAX et guide dashboard
docs/                     # questions d'entretien
.github/workflows/        # CI GitHub Actions
```
