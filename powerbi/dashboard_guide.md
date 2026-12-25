# Power BI dashboard — Sales Performance

## Import
1. Power BI Desktop → Get Data → SQLite (si le connecteur est disponible) ou Text/CSV.
2. Pour CSV, importer `data/processed/sales_clean.csv`. Pour un modèle étoile, importer les quatre tables depuis `sales_warehouse.db` via SQLite connector/ODBC.
3. Vérifier les types : `order_date` Date, `quantity` Whole number, montants Decimal number.

## Relations (1-to-many, filtre à sens unique dimension → fait)
- `dim_date[date_id]` → `fact_sales[date_id]`
- `dim_customer[customer_id]` → `fact_sales[customer_id]`
- `dim_product[product_id]` → `fact_sales[product_id]`

## Mesures
Copier `measures.dax` dans Modeling → New measure. Marquer `dim_date` comme Date table avec `order_date`.

## Page unique recommandée
- Bandeau KPI : Revenue, Total Orders, Units Sold, Average Order Value.
- Courbe : Revenue par mois (axe `dim_date[order_date]`).
- Barres : Revenue par Category.
- Barres horizontales : Top 5 Product par Revenue.
- Carte ou barres : Revenue par `fact_sales[region]`.
- Slicers : année/mois, catégorie, région, mode de paiement.

Le fichier `.pbix` doit être créé/enregistré dans Power BI Desktop ; le projet fournit les données, le modèle, les mesures et le plan de construction, pas un fichier PBIX préfabriqué.
