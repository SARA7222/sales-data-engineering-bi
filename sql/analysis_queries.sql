-- 1) Chiffre d'affaires par mois
SELECT d.order_year, d.order_month, ROUND(SUM(f.net_amount),2) AS revenue
FROM fact_sales f JOIN dim_date d ON f.date_id=d.date_id
GROUP BY d.order_year,d.order_month ORDER BY d.order_year,d.order_month;

-- 2) CA par catégorie et région
SELECT p.category, f.region, ROUND(SUM(f.net_amount),2) AS revenue
FROM fact_sales f JOIN dim_product p ON f.product_id=p.product_id
GROUP BY p.category,f.region ORDER BY revenue DESC;

-- 3) Top 5 produits
SELECT p.product_name, SUM(f.quantity) AS units, ROUND(SUM(f.net_amount),2) AS revenue
FROM fact_sales f JOIN dim_product p ON f.product_id=p.product_id
GROUP BY p.product_name ORDER BY revenue DESC LIMIT 5;

-- 4) Total cumulatif mensuel (fonction fenêtre)
WITH monthly AS (
 SELECT d.order_year, d.order_month, SUM(f.net_amount) AS revenue
 FROM fact_sales f JOIN dim_date d ON f.date_id=d.date_id
 GROUP BY d.order_year,d.order_month
)
SELECT *, SUM(revenue) OVER (ORDER BY order_year,order_month) AS cumulative_revenue
FROM monthly;
